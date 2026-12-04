#!/usr/bin/env python3
"""Fetch GitHub contribution calendar & repository metadata into data/contributions.json."""

from __future__ import annotations

import datetime as dt
import json
import os
import re
import urllib.request
from collections import defaultdict
from pathlib import Path

USERNAME = os.environ.get("GITHUB_USERNAME", "vijaysingh0022")
OUT_PATH = Path(__file__).resolve().parent.parent / "data" / "contributions.json"
USER_AGENT = "vijaysingh0022-profile-readme-bot/1.0"


def _http_get(url: str, headers: dict[str, str] | None = None) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, **(headers or {})})
    with urllib.request.urlopen(req, timeout=20) as resp:
        return resp.read().decode("utf-8")


def _http_post_json(url: str, payload: dict, headers: dict[str, str] | None = None) -> dict:
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=data,
        headers={
            "User-Agent": USER_AGENT,
            "Content-Type": "application/json",
            **(headers or {}),
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def fetch_via_graphql(username: str, token: str) -> list[dict]:
    query = """
    query($login: String!) {
      user(login: $login) {
        contributionsCollection {
          contributionCalendar {
            weeks {
              contributionDays {
                date
                contributionCount
                contributionLevel
              }
            }
          }
        }
      }
    }
    """
    level_map = {
        "NONE": 0,
        "FIRST_QUARTILE": 1,
        "SECOND_QUARTILE": 2,
        "THIRD_QUARTILE": 3,
        "FOURTH_QUARTILE": 4,
    }
    res = _http_post_json(
        "https://api.github.com/graphql",
        {"query": query, "variables": {"login": username}},
        headers={"Authorization": f"Bearer {token}"},
    )
    weeks = res["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    days: list[dict] = []
    for week in weeks:
        for d in week["contributionDays"]:
            days.append(
                {
                    "date": d["date"],
                    "count": int(d["contributionCount"]),
                    "level": level_map.get(d["contributionLevel"], 0),
                }
            )
    days.sort(key=lambda x: x["date"])
    return days


def fetch_via_html(username: str) -> list[dict]:
    html = _http_get(f"https://github.com/users/{username}/contributions")
    td_pattern = re.compile(
        r'<td[^>]*data-date="(\d{4}-\d{2}-\d{2})"[^>]*id="([^"]+)"[^>]*data-level="(\d)"[^>]*>'
    )
    tip_pattern = re.compile(
        r'<tool-tip[^>]*for="([^"]+)"[^>]*>(.*?)</tool-tip>',
        re.DOTALL,
    )
    tips: dict[str, int] = {}
    for cell_id, text in tip_pattern.findall(html):
        m = re.match(r"\s*(\d+)\s+contribution", text)
        tips[cell_id] = int(m.group(1)) if m else 0

    days: list[dict] = []
    for date_str, cell_id, level_str in td_pattern.findall(html):
        days.append(
            {
                "date": date_str,
                "count": tips.get(cell_id, 0),
                "level": int(level_str),
            }
        )
    days.sort(key=lambda x: x["date"])
    return days


def fetch_repos(username: str, token: str | None = None) -> dict[str, dict]:
    headers = {"Authorization": f"Bearer {token}"} if token else {}
    raw = json.loads(_http_get(f"https://api.github.com/users/{username}/repos?per_page=100", headers))
    repos: dict[str, dict] = {}
    for r in raw:
        repos[r["name"]] = {
            "name": r["name"],
            "description": r.get("description") or "",
            "html_url": r["html_url"],
            "homepage": r.get("homepage") or "",
            "language": r.get("language") or "Code",
            "stars": int(r.get("stargazers_count", 0)),
            "forks": int(r.get("forks_count", 0)),
            "pushed_at": r.get("pushed_at") or "",
        }
    return repos


def compute_stats(days: list[dict]) -> dict:
    total = sum(d["count"] for d in days)
    active_days = sum(1 for d in days if d["count"] > 0)

    longest_streak = 0
    running = 0
    for d in days:
        if d["count"] > 0:
            running += 1
            if running > longest_streak:
                longest_streak = running
        else:
            running = 0

    current_streak = 0
    # Allow today to be 0 if yesterday had contributions
    idx = len(days) - 1
    if idx >= 0 and days[idx]["count"] == 0:
        idx -= 1
    while idx >= 0 and days[idx]["count"] > 0:
        current_streak += 1
        idx -= 1

    busiest = max(days, key=lambda d: (d["count"], d["date"])) if days else {"date": "", "count": 0}
    busiest_weekday = ""
    if busiest["date"]:
        busiest_weekday = dt.date.fromisoformat(busiest["date"]).strftime("%A")

    # Aggregate last 12 months
    monthly_totals: dict[tuple[int, int], int] = defaultdict(int)
    for d in days:
        parsed = dt.date.fromisoformat(d["date"])
        monthly_totals[(parsed.year, parsed.month)] += d["count"]

    if days:
        end_date = dt.date.fromisoformat(days[-1]["date"])
    else:
        end_date = dt.date.today()

    months_list: list[dict] = []
    y, m = end_date.year, end_date.month
    for _ in range(12):
        months_list.append(
            {
                "year": y,
                "month": m,
                "label": dt.date(y, m, 1).strftime("%b"),
                "count": monthly_totals.get((y, m), 0),
            }
        )
        m -= 1
        if m == 0:
            m = 12
            y -= 1
    months_list.reverse()

    # Group into weeks starting Sunday (weekday: Sun=0..Sat=6)
    weeks: list[list[dict | None]] = []
    current_week: list[dict | None] = [None] * 7
    for d in days:
        parsed = dt.date.fromisoformat(d["date"])
        sun_idx = (parsed.weekday() + 1) % 7
        if sun_idx == 0 and any(x is not None for x in current_week):
            weeks.append(current_week)
            current_week = [None] * 7
        current_week[sun_idx] = d
    if any(x is not None for x in current_week):
        weeks.append(current_week)

    return {
        "total_contributions": total,
        "current_streak": current_streak,
        "longest_streak": longest_streak,
        "active_days": active_days,
        "busiest_day": {
            "date": busiest["date"],
            "count": busiest["count"],
            "weekday": busiest_weekday,
        },
        "monthly": months_list,
        "weeks": weeks,
    }


def main() -> None:
    token = os.environ.get("GITHUB_TOKEN") or None
    if token:
        try:
            days = fetch_via_graphql(USERNAME, token)
        except Exception as exc:
            print(f"GraphQL fetch failed ({exc}); falling back to public HTML.")
            days = fetch_via_html(USERNAME)
    else:
        days = fetch_via_html(USERNAME)

    repos = fetch_repos(USERNAME, token)
    stats = compute_stats(days)

    payload = {
        "username": USERNAME,
        "updated_at": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        **stats,
        "repos": repos,
    }

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(
        f"Wrote {OUT_PATH}: {stats['total_contributions']} contributions, "
        f"{stats['active_days']} active days, {len(stats['weeks'])} weeks."
    )


if __name__ == "__main__":
    main()
