#!/usr/bin/env python3
"""Render animated (or STATIC=1) SVG portfolio cards for vijaysingh0022's GitHub README."""

from __future__ import annotations

import base64
import datetime as dt
import html
import io
import json
import os
import tempfile
from pathlib import Path

from fontTools import subset as ft_subset
from PIL import Image, ImageEnhance, ImageOps

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "data" / "contributions.json"
FONTS_DIR = ROOT / "fonts"
ASSETS_DIR = ROOT / "assets"

STATIC_MODE = os.environ.get("STATIC", "0").strip().lower() in {"1", "true", "yes"}

# Editorial palette: clean white canvas, black typography, blue/red/yellow accents
PALETTE = {
    "bg": "#FFFFFF",
    "surface": "#FAFAFA",
    "surface_alt": "#F4F4F5",
    "border": "#E4E4E7",
    "border_strong": "#D4D4D8",
    "ink": "#0A0A0A",
    "ink_muted": "#52525B",
    "ink_subtle": "#71717A",
    "blue": "#2563EB",
    "blue_soft": "#EFF6FF",
    "red": "#DC2626",
    "red_soft": "#FEF2F2",
    "yellow": "#EAB308",
    "yellow_ink": "#A16207",
    "yellow_soft": "#FEFCE8",
    # Brand Blue contribution scale
    "contrib": [
        "#F4F4F5",  # level 0
        "#DBEAFE",  # level 1
        "#93C5FD",  # level 2
        "#3B82F6",  # level 3
        "#1D4ED8",  # level 4
    ],
}

FONT_FILES = {
    "Instrument Serif": FONTS_DIR / "InstrumentSerif-Regular.ttf",
    "Plus Jakarta Sans": FONTS_DIR / "PlusJakartaSans.ttf",
    "JetBrains Mono": FONTS_DIR / "JetBrainsMono.ttf",
}


def subset_font_b64(ttf_path: Path, text: str) -> str:
    """Subset a TTF font to the glyphs in `text` and return a base64 WOFF string."""
    unique_chars = "".join(sorted(set(text + "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789 .,:;/-_·@#&()[]+★→")))
    with tempfile.NamedTemporaryFile(suffix=".woff", delete=False) as tmp:
        out_path = Path(tmp.name)
    try:
        args = [
            str(ttf_path),
            f"--text={unique_chars}",
            "--flavor=woff",
            f"--output-file={out_path}",
            "--no-hinting",
            "--desubroutinize",
        ]
        ft_subset.main(args)
        data = out_path.read_bytes()
        return base64.b64encode(data).decode("ascii")
    finally:
        if out_path.exists():
            out_path.unlink()


def build_font_css(text_corpus: str) -> str:
    """Build @font-face rules with base64 WOFF data URIs for all 3 font families."""
    rules: list[str] = []
    for family, path in FONT_FILES.items():
        if not path.exists():
            continue
        b64 = subset_font_b64(path, text_corpus)
        weight = "100 900" if "[" in path.name else "400"
        rules.append(
            f"@font-face {{\n"
            f"  font-family: '{family}';\n"
            f"  src: url('data:font/woff;base64,{b64}') format('woff');\n"
            f"  font-weight: {weight};\n"
            f"  font-style: normal;\n"
            f"}}"
        )
    return "\n".join(rules)


def esc(value: object) -> str:
    return html.escape(str(value), quote=True)


def wrap_svg(width: int, height: int, css: str, body: str, title: str) -> str:
    reduced_motion = (
        ""
        if STATIC_MODE
        else """
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after {
    animation: none !important;
    transition: none !important;
    opacity: 1 !important;
    transform: none !important;
  }
}"""
    )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" aria-label="{esc(title)}">\n'
        f"  <title>{esc(title)}</title>\n"
        f"  <style>\n{css}\n{reduced_motion}\n  </style>\n"
        f"{body}\n"
        f"</svg>\n"
    )


def anim_style(name: str, duration: float, delay: float, extra: str = "") -> str:
    if STATIC_MODE:
        return ""
    return f"opacity: 0; animation: {name} {duration:.2f}s cubic-bezier(0.22, 1, 0.36, 1) {delay:.2f}s forwards; {extra}"


def kf(css_block: str) -> str:
    return "" if STATIC_MODE else css_block


def render_hero(data: dict, font_css: str) -> str:
    w, h = 840, 240
    name = "Vijay Singh"
    handle = f"@{data.get('username', 'vijaysingh0022')}"
    bio = "Full-stack developer & data builder crafting AI learning tools and analytics."
    meta = "INDIA  ·  CSE  ·  PYTHON  ·  JAVASCRIPT"

    css = f"""{font_css}
.serif {{ font-family: 'Instrument Serif', Georgia, serif; }}
.sans {{ font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif; }}
.mono {{ font-family: 'JetBrains Mono', ui-monospace, monospace; }}
{kf('''@keyframes fadeUp {
  from { opacity: 0; transform: translateY(10px); }
  to { opacity: 1; transform: translateY(0); }
}
@keyframes shutterReveal {
  0% { transform: translateY(0%); }
  100% { transform: translateY(-105%); }
}
@keyframes photoKenBurns {
  0% { transform: scale(1.09) translate(0px, 0px); }
  50% { transform: scale(1.02) translate(-2px, -3px); }
  100% { transform: scale(1.09) translate(0px, 0px); }
}
@keyframes sheenSweep {
  0% { transform: translateX(-190px) skewX(-20deg); opacity: 0; }
  18% { opacity: 0.45; }
  50% { transform: translateX(230px) skewX(-20deg); opacity: 0; }
  100% { transform: translateX(230px) skewX(-20deg); opacity: 0; }
}
@keyframes cornerPulse {
  0%, 100% { opacity: 0.35; }
  50% { opacity: 1; }
}''')}"""

    smil_dot = ""
    if not STATIC_MODE:
        smil_dot = (
            '<animate attributeName="opacity" values="1;0.35;1" dur="2.4s" '
            'begin="0.6s" repeatCount="indefinite" />'
        )

    hero_photo_style = (
        ""
        if STATIC_MODE
        else "transform-box: fill-box; transform-origin: center; animation: photoKenBurns 11s ease-in-out 0.2s infinite;"
    )
    hero_sheen = (
        ""
        if STATIC_MODE
        else (
            '<rect x="668" y="64" width="60" height="152" fill="url(#photo-sheen-grad)" '
            'style="animation: sheenSweep 4.2s ease-in-out 0.8s infinite;" />'
            '<rect x="668" y="64" width="140" height="152" fill="#0A0A0A" '
            'style="animation: shutterReveal 0.85s cubic-bezier(0.77, 0, 0.175, 1) 0.15s forwards;" />'
        )
    )
    hero_corners = (
        ""
        if STATIC_MODE
        else (
            '<path d="M663 76 L663 59 L680 59" fill="none" stroke="' + PALETTE["blue"] + '" stroke-width="2" stroke-linecap="round" style="animation: cornerPulse 2.8s ease-in-out 0.3s infinite;" />'
            '<path d="M813 204 L813 221 L796 221" fill="none" stroke="' + PALETTE["red"] + '" stroke-width="2" stroke-linecap="round" style="animation: cornerPulse 2.8s ease-in-out 1.1s infinite;" />'
        )
    )

    body = f"""  <!-- Top editorial tri-colour accent bar -->
  <defs>
    <clipPath id="hero-card-clip">
      <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="16" />
    </clipPath>
    <pattern id="hero-dot-grid" width="20" height="20" patternUnits="userSpaceOnUse">
      <circle cx="2" cy="2" r="0.85" fill="{PALETTE['border']}" />
    </pattern>
  </defs>
  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="16" fill="{PALETTE['bg']}" stroke="{PALETTE['border']}" />
  <rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="15" fill="url(#hero-dot-grid)" opacity="0.55" />
  <g clip-path="url(#hero-card-clip)">
    <rect x="0" y="0" width="280" height="4" fill="{PALETTE['blue']}" />
    <rect x="280" y="0" width="280" height="4" fill="{PALETTE['red']}" />
    <rect x="560" y="0" width="280" height="4" fill="{PALETTE['yellow']}" />
  </g>
  <!-- Top editorial bar -->
  <g style="{anim_style('fadeUp', 0.45, 0.00)}">
    <rect x="32" y="26" width="146" height="24" rx="12" fill="{PALETTE['ink']}" />
    <circle cx="46" cy="38" r="3.5" fill="{PALETTE['blue']}">{smil_dot}</circle>
    <text x="56" y="42" class="mono" font-size="11" font-weight="600" fill="{PALETTE['bg']}">{esc(handle)}</text>

    <text x="748" y="42" text-anchor="end" class="mono" font-size="10" font-weight="600" fill="{PALETTE['ink_subtle']}" letter-spacing="0.8">PORTFOLIO · 2026</text>
    <!-- Primary accent triad -->
    <circle cx="766" cy="38" r="4.5" fill="{PALETTE['blue']}" />
    <circle cx="782" cy="38" r="4.5" fill="{PALETTE['red']}" />
    <circle cx="798" cy="38" r="4.5" fill="{PALETTE['yellow']}" />
  </g>

  <!-- Left: Name, bio, metadata -->
  <g style="{anim_style('fadeUp', 0.55, 0.08)}">
    <text x="32" y="114" class="serif" font-size="56" fill="{PALETTE['ink']}" letter-spacing="-0.5">{esc(name)}</text>
  </g>
  <g style="{anim_style('fadeUp', 0.55, 0.16)}">
    <text x="32" y="150" class="sans" font-size="15.5" font-weight="500" fill="{PALETTE['ink_muted']}">{esc(bio)}</text>
    <line x1="32" y1="176" x2="620" y2="176" stroke="{PALETTE['border']}" stroke-width="1" />
    <text x="32" y="202" class="mono" font-size="11" font-weight="500" fill="{PALETTE['ink_subtle']}" letter-spacing="0.8">{esc(meta)}</text>
  </g>

  <!-- Right: Full HD Animated Portrait Photo -->
  <defs>
    <clipPath id="hero-portrait-clip">
      <rect x="668" y="64" width="140" height="152" rx="16" />
    </clipPath>
    <linearGradient id="photo-sheen-grad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0" />
      <stop offset="50%" stop-color="#FFFFFF" stop-opacity="0.55" />
      <stop offset="100%" stop-color="#FFFFFF" stop-opacity="0" />
    </linearGradient>
  </defs>
  <g style="{anim_style('fadeUp', 0.55, 0.20)}">
    {hero_corners}
    <rect x="667.5" y="63.5" width="141" height="153" rx="16.5" fill="{PALETTE['surface']}" stroke="{PALETTE['border']}" />
    <g clip-path="url(#hero-portrait-clip)">
      <image href="data:image/jpeg;base64,{encode_full_photo_b64(ROOT / 'profile.jpg')}" x="668" y="64" width="140" height="152" preserveAspectRatio="xMidYMin slice" style="{hero_photo_style}" />
      {hero_sheen}
    </g>
  </g>"""

    return wrap_svg(w, h, css, body, f"{name} — GitHub Portfolio Hero")


def encode_full_photo_b64(img_path: Path) -> str:
    """Strip only black letterbox bars from profile.jpg and return high-quality base64 JPEG."""
    if not img_path.exists():
        return ""
    with Image.open(img_path) as im:
        rgb = im.convert("RGB")
        gray = rgb.convert("L")
        w, h = gray.size
        top = 0
        for y in range(h):
            if max(gray.getpixel((x, y)) for x in range(0, w, 10)) > 15:
                top = y
                break
        bottom = h
        for y in range(h - 1, -1, -1):
            if max(gray.getpixel((x, y)) for x in range(0, w, 10)) > 15:
                bottom = y + 1
                break
        cropped = rgb.crop((0, top, w, bottom))
        cropped = ImageEnhance.Sharpness(cropped).enhance(1.12)
        buf = io.BytesIO()
        cropped.save(buf, format="JPEG", quality=95, subsampling=0)
        return base64.b64encode(buf.getvalue()).decode("ascii")


def render_portrait_card(data: dict, font_css: str) -> str:
    """Render a dedicated full-photo HD portrait card (assets/portrait.svg)."""
    w, h = 840, 460
    handle = f"@{data.get('username', 'vijaysingh0022')}"
    photo_b64 = encode_full_photo_b64(ROOT / "profile.jpg")
    css = f"""{font_css}
.serif {{ font-family: 'Instrument Serif', Georgia, serif; }}
.sans {{ font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif; }}
.mono {{ font-family: 'JetBrains Mono', ui-monospace, monospace; }}
{kf('''@keyframes fadeUp {
  from { opacity: 0; transform: translateY(8px); }
  to { opacity: 1; transform: translateY(0); }
}
@keyframes shutterReveal {
  0% { transform: translateY(0%); }
  100% { transform: translateY(-105%); }
}
@keyframes photoKenBurns {
  0% { transform: scale(1.07) translate(0px, 0px); }
  50% { transform: scale(1.01) translate(-3px, -4px); }
  100% { transform: scale(1.07) translate(0px, 0px); }
}
@keyframes sheenSweep {
  0% { transform: translateX(-270px) skewX(-20deg); opacity: 0; }
  18% { opacity: 0.45; }
  50% { transform: translateX(310px) skewX(-20deg); opacity: 0; }
  100% { transform: translateX(310px) skewX(-20deg); opacity: 0; }
}
@keyframes scanGlide {
  0% { transform: translateY(0px); opacity: 0; }
  15% { opacity: 0.9; }
  85% { opacity: 0.9; }
  100% { transform: translateY(398px); opacity: 0; }
}
@keyframes cornerPulse {
  0%, 100% { opacity: 0.35; }
  50% { opacity: 1; }
}''')}"""

    full_photo_style = (
        ""
        if STATIC_MODE
        else "transform-box: fill-box; transform-origin: center; animation: photoKenBurns 12s ease-in-out 0.15s infinite;"
    )
    full_sheen = (
        ""
        if STATIC_MODE
        else (
            '<rect x="28" y="30" width="84" height="400" fill="url(#full-sheen-grad)" '
            'style="animation: sheenSweep 4.6s ease-in-out 1.0s infinite;" />'
            '<rect x="28" y="30" width="224" height="3" fill="url(#scan-triad-grad)" '
            'style="animation: scanGlide 3.4s cubic-bezier(0.4, 0, 0.2, 1) 0.9s infinite;" />'
            '<rect x="28" y="30" width="224" height="400" fill="#0A0A0A" '
            'style="animation: shutterReveal 0.9s cubic-bezier(0.77, 0, 0.175, 1) 0.18s forwards;" />'
        )
    )
    full_corners = (
        ""
        if STATIC_MODE
        else (
            '<path d="M22 46 L22 24 L44 24" fill="none" stroke="' + PALETTE["blue"] + '" stroke-width="2.5" stroke-linecap="round" style="animation: cornerPulse 2.6s ease-in-out 0.2s infinite;" />'
            '<path d="M258 46 L258 24 L236 24" fill="none" stroke="' + PALETTE["yellow"] + '" stroke-width="2.5" stroke-linecap="round" style="animation: cornerPulse 2.6s ease-in-out 0.9s infinite;" />'
            '<path d="M258 414 L258 436 L236 436" fill="none" stroke="' + PALETTE["red"] + '" stroke-width="2.5" stroke-linecap="round" style="animation: cornerPulse 2.6s ease-in-out 1.6s infinite;" />'
        )
    )
    smil_accent = (
        ""
        if STATIC_MODE
        else '<animate attributeName="height" values="28;38;28" dur="3.2s" repeatCount="indefinite" />'
    )

    body = f"""  <defs>
    <clipPath id="full-portrait-clip">
      <rect x="28" y="30" width="224" height="400" rx="16" />
    </clipPath>
    <linearGradient id="full-sheen-grad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0" />
      <stop offset="50%" stop-color="#FFFFFF" stop-opacity="0.50" />
      <stop offset="100%" stop-color="#FFFFFF" stop-opacity="0" />
    </linearGradient>
    <linearGradient id="scan-triad-grad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{PALETTE['blue']}" stop-opacity="0.85" />
      <stop offset="50%" stop-color="{PALETTE['red']}" stop-opacity="0.85" />
      <stop offset="100%" stop-color="{PALETTE['yellow']}" stop-opacity="0.85" />
    </linearGradient>
  </defs>
  <defs>
    <pattern id="hero-dot-grid" width="20" height="20" patternUnits="userSpaceOnUse">
      <circle cx="2" cy="2" r="0.85" fill="{PALETTE['border']}" />
    </pattern>
  </defs>
  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="16" fill="{PALETTE['bg']}" stroke="{PALETTE['border']}" />
  <rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="15" fill="url(#hero-dot-grid)" opacity="0.55" />
  <g style="{anim_style('fadeUp', 0.50, 0.12)}">
    {full_corners}
    <rect x="27.5" y="29.5" width="225" height="401" rx="16.5" fill="{PALETTE['surface']}" stroke="{PALETTE['border']}" />
    <g clip-path="url(#full-portrait-clip)">
      <image href="data:image/jpeg;base64,{photo_b64}" x="28" y="30" width="224" height="400" preserveAspectRatio="xMidYMid meet" style="{full_photo_style}" />
      {full_sheen}
    </g>
  </g>
  <g style="{anim_style('fadeUp', 0.50, 0.22)}">
    <rect x="292" y="48" width="4" height="28" rx="2" fill="{PALETTE['blue']}">{smil_accent}</rect>
    <text x="308" y="60" class="mono" font-size="10.5" font-weight="600" fill="{PALETTE['ink_subtle']}" letter-spacing="0.9">PORTRAIT · VIJAY SINGH</text>
    <text x="308" y="76" class="mono" font-size="10" fill="{PALETTE['ink_subtle']}">{esc(handle)} · INDIA</text>

    <text x="292" y="154" class="serif" font-size="52" fill="{PALETTE['ink']}">Vijay Singh</text>
    <text x="292" y="192" class="sans" font-size="15.5" font-weight="500" fill="{PALETTE['ink_muted']}">Building AI learning platforms, data analytics pipelines,</text>
    <text x="292" y="216" class="sans" font-size="15.5" font-weight="500" fill="{PALETTE['ink_muted']}">and clean web tools from concept to production.</text>

    <line x1="292" y1="256" x2="804" y2="256" stroke="{PALETTE['border']}" stroke-width="1" />

    <text x="292" y="290" class="mono" font-size="11" font-weight="600" fill="{PALETTE['ink_subtle']}" letter-spacing="0.8">FOCUS AREAS</text>
    <text x="292" y="316" class="sans" font-size="14" font-weight="600" fill="{PALETTE['ink']}">Full-Stack Engineering  ·  Data Analytics  ·  AI Tooling</text>

    <rect x="292" y="364" width="124" height="28" rx="14" fill="{PALETTE['blue_soft']}" />
    <circle cx="308" cy="378" r="3.5" fill="{PALETTE['blue']}" />
    <text x="318" y="382" class="mono" font-size="10.5" font-weight="600" fill="{PALETTE['ink']}">PYTHON &amp; JS</text>

    <rect x="426" y="364" width="126" height="28" rx="14" fill="{PALETTE['red_soft']}" />
    <circle cx="442" cy="378" r="3.5" fill="{PALETTE['red']}" />
    <text x="452" y="382" class="mono" font-size="10.5" font-weight="600" fill="{PALETTE['ink']}">AI PLATFORMS</text>

    <rect x="562" y="364" width="124" height="28" rx="14" fill="{PALETTE['yellow_soft']}" />
    <circle cx="578" cy="378" r="3.5" fill="{PALETTE['yellow']}" />
    <text x="588" y="382" class="mono" font-size="10.5" font-weight="600" fill="{PALETTE['ink']}">OPEN TO BUILD</text>
  </g>"""

    return wrap_svg(w, h, css, body, "Vijay Singh — Full HD Portrait")


def render_tile(
    index_label: str,
    eyebrow: str,
    title: str,
    subtitle: str,
    accent_hex: str,
    soft_hex: str,
    delay: float,
    font_css: str,
) -> str:
    w, h = 270, 132
    css = f"""{font_css}
.serif {{ font-family: 'Instrument Serif', Georgia, serif; }}
.sans {{ font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif; }}
.mono {{ font-family: 'JetBrains Mono', ui-monospace, monospace; }}
{kf('''@keyframes fadeUp {
  from { opacity: 0; transform: translateY(8px); }
  to { opacity: 1; transform: translateY(0); }
}''')}"""

    smil_arrow = ""
    if not STATIC_MODE:
        smil_arrow = (
            '<animateTransform attributeName="transform" type="translate" '
            'values="0 0;3 0;0 0" dur="2.6s" begin="1.2s" repeatCount="indefinite" />'
        )

    body = f"""  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="14" fill="{PALETTE['bg']}" stroke="{PALETTE['border']}" />
  <rect x="16" y="16" width="36" height="4" rx="2" fill="{accent_hex}" />
  <g style="{anim_style('fadeUp', 0.45, delay)}">
    <text x="252" y="54" text-anchor="end" class="serif" font-size="44" fill="{PALETTE['surface_alt']}">{esc(index_label)}</text>
    <text x="16" y="42" class="mono" font-size="10.5" font-weight="600" fill="{PALETTE['ink_subtle']}" letter-spacing="0.8">{esc(index_label)} / {esc(eyebrow)}</text>
    <text x="16" y="76" class="serif" font-size="28" fill="{PALETTE['ink']}">{esc(title)}</text>
    <text x="16" y="106" class="sans" font-size="12.5" font-weight="500" fill="{PALETTE['ink_muted']}">{esc(subtitle)}</text>
    <g>
      <circle cx="240" cy="102" r="13" fill="{PALETTE['ink']}" />
      <text x="240" y="106" text-anchor="middle" class="mono" font-size="12" font-weight="600" fill="{PALETTE['bg']}">→{smil_arrow}</text>
    </g>
  </g>"""
    return wrap_svg(w, h, css, body, f"{eyebrow}: {title}")


def render_monthly_chart(data: dict, font_css: str) -> str:
    w, h = 840, 286
    monthly: list[dict] = data.get("monthly", [])
    longest = int(data.get("longest_streak", 0))
    current = int(data.get("current_streak", 0))
    active_days = int(data.get("active_days", 0))
    busiest = data.get("busiest_day", {})
    busiest_count = int(busiest.get("count", 0))
    busiest_date = busiest.get("date", "")
    if busiest_date:
        busiest_label = dt.date.fromisoformat(busiest_date).strftime("%b %d")
    else:
        busiest_label = "—"

    max_count = max([int(m["count"]) for m in monthly] + [1])

    css = f"""{font_css}
.serif {{ font-family: 'Instrument Serif', Georgia, serif; }}
.sans {{ font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif; }}
.mono {{ font-family: 'JetBrains Mono', ui-monospace, monospace; }}
{kf('''@keyframes fadeUp {
  from { opacity: 0; transform: translateY(8px); }
  to { opacity: 1; transform: translateY(0); }
}
@keyframes growBar {
  from { transform: scaleY(0); opacity: 0.2; }
  to { transform: scaleY(1); opacity: 1; }
}
@keyframes drawTrend {
  from { stroke-dashoffset: 1200; }
  to { stroke-dashoffset: 0; }
}''')}"""

    chart_x = 36
    chart_y = 128
    chart_w = 768
    chart_h = 112
    bar_slot = chart_w / max(len(monthly), 1)
    bar_w = 34

    bars_svg: list[str] = []
    # Subtle horizontal guide lines
    for frac in (0.0, 0.5, 1.0):
        gy = chart_y + chart_h * (1.0 - frac)
        bars_svg.append(
            f'<line x1="{chart_x}" y1="{gy:.1f}" x2="{chart_x + chart_w}" y2="{gy:.1f}" '
            f'stroke="{PALETTE["border"]}" stroke-width="1" stroke-dasharray="{"3 3" if frac > 0 else "none"}" />'
        )

    trend_points: list[tuple[float, float, int]] = []
    for idx, item in enumerate(monthly):
        count = int(item["count"])
        cx = chart_x + idx * bar_slot + bar_slot / 2
        bx = cx - bar_w / 2
        bh = (count / max_count) * (chart_h - 14) if count > 0 else 4
        by = chart_y + chart_h - bh
        trend_points.append((cx, by, count))
        is_peak = count > 0 and count == max_count
        fill = PALETTE["red"] if is_peak else (PALETTE["blue"] if count > 0 else PALETTE["surface_alt"])
        bar_delay = 0.62 + idx * 0.03

        if STATIC_MODE:
            bar_style = ""
        else:
            bar_style = (
                f"transform-box: fill-box; transform-origin: bottom; "
                f"opacity: 0; animation: growBar 0.45s cubic-bezier(0.22, 1, 0.36, 1) {bar_delay:.2f}s forwards;"
            )

        bars_svg.append(
            f'<rect x="{bx:.1f}" y="{by:.1f}" width="{bar_w}" height="{bh:.1f}" rx="5" '
            f'fill="{fill}" style="{bar_style}" />'
        )
        if count > 0:
            bars_svg.append(
                f'<text x="{cx:.1f}" y="{by - 10:.1f}" text-anchor="middle" class="mono" '
                f'font-size="10.5" font-weight="600" fill="{PALETTE["ink"]}" '
                f'style="{anim_style("fadeUp", 0.35, bar_delay + 0.1)}">{count}</text>'
            )
        bars_svg.append(
            f'<text x="{cx:.1f}" y="{chart_y + chart_h + 20}" text-anchor="middle" class="mono" '
            f'font-size="10.5" fill="{PALETTE["ink_subtle"]}">{esc(item["label"])}</text>'
        )

    # Smooth trendline overlay across monthly points
    if trend_points:
        path_d = f"M {trend_points[0][0]:.1f} {trend_points[0][1]:.1f}"
        for px, py, _ in trend_points[1:]:
            path_d += f" L {px:.1f} {py:.1f}"
        trend_style = (
            ""
            if STATIC_MODE
            else "stroke-dasharray: 1200; stroke-dashoffset: 1200; animation: drawTrend 1.1s ease-out 0.85s forwards;"
        )
        bars_svg.append(
            f'<path d="{path_d}" fill="none" stroke="{PALETTE["ink"]}" stroke-width="1.75" '
            f'stroke-linecap="round" stroke-linejoin="round" opacity="0.75" style="{trend_style}" />'
        )
        for px, py, cnt in trend_points:
            if cnt > 0:
                bars_svg.append(
                    f'<circle cx="{px:.1f}" cy="{py:.1f}" r="3.5" fill="{PALETTE["bg"]}" '
                    f'stroke="{PALETTE["ink"]}" stroke-width="2" style="{anim_style("fadeUp", 0.3, 1.05)}" />'
                )

    body = f"""  <defs>
    <pattern id="hero-dot-grid" width="20" height="20" patternUnits="userSpaceOnUse">
      <circle cx="2" cy="2" r="0.85" fill="{PALETTE['border']}" />
    </pattern>
  </defs>
  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="16" fill="{PALETTE['bg']}" stroke="{PALETTE['border']}" />
  <rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="15" fill="url(#hero-dot-grid)" opacity="0.55" />
  <g style="{anim_style('fadeUp', 0.45, 0.52)}">
    <text x="32" y="48" class="serif" font-size="30" fill="{PALETTE['ink']}">Contributions per Month</text>
    <rect x="32" y="58" width="196" height="20" rx="10" fill="{PALETTE['ink']}" />
    <text x="130" y="71" text-anchor="middle" class="mono" font-size="9.5" font-weight="600" fill="{PALETTE['bg']}" letter-spacing="0.6">12-MONTH CADENCE · {data.get('total_contributions', 0)} TOTAL</text>

    <!-- Stat pill 1: Streak (Yellow) -->
    <rect x="404" y="24" width="128" height="58" rx="10" fill="{PALETTE['surface']}" stroke="{PALETTE['border']}" />
    <rect x="416" y="24" width="32" height="3" rx="1.5" fill="{PALETTE['yellow']}" />
    <text x="416" y="42" class="mono" font-size="9.5" font-weight="600" fill="{PALETTE['ink_subtle']}">STREAK</text>
    <text x="416" y="68" class="sans" font-size="18" font-weight="700" fill="{PALETTE['ink']}">{longest}d <tspan class="mono" font-size="10.5" font-weight="500" fill="{PALETTE['ink_subtle']}">({current}d now)</tspan></text>

    <!-- Stat pill 2: Active Days (Blue) -->
    <rect x="542" y="24" width="126" height="58" rx="10" fill="{PALETTE['surface']}" stroke="{PALETTE['border']}" />
    <rect x="554" y="24" width="32" height="3" rx="1.5" fill="{PALETTE['blue']}" />
    <text x="554" y="42" class="mono" font-size="9.5" font-weight="600" fill="{PALETTE['ink_subtle']}">ACTIVE DAYS</text>
    <text x="554" y="68" class="sans" font-size="18" font-weight="700" fill="{PALETTE['ink']}">{active_days} <tspan class="mono" font-size="10.5" font-weight="500" fill="{PALETTE['ink_subtle']}">days</tspan></text>

    <!-- Stat pill 3: Busiest Day (Red) -->
    <rect x="678" y="24" width="130" height="58" rx="10" fill="{PALETTE['surface']}" stroke="{PALETTE['border']}" />
    <rect x="690" y="24" width="32" height="3" rx="1.5" fill="{PALETTE['red']}" />
    <text x="690" y="42" class="mono" font-size="9.5" font-weight="600" fill="{PALETTE['ink_subtle']}">BUSIEST DAY</text>
    <text x="690" y="68" class="sans" font-size="18" font-weight="700" fill="{PALETTE['ink']}">{busiest_count} <tspan class="mono" font-size="10.5" font-weight="500" fill="{PALETTE['ink_subtle']}">{esc(busiest_label)}</tspan></text>
  </g>

  {''.join(bars_svg)}"""

    return wrap_svg(w, h, css, body, "Contributions per Month & Activity Stats")


def render_repo_card(
    index: str,
    repo_name: str,
    display_title: str,
    description: str,
    language: str,
    stars: int,
    tag: str,
    accent_hex: str,
    soft_hex: str,
    delay: float,
    font_css: str,
) -> str:
    w, h = 840, 148
    css = f"""{font_css}
.serif {{ font-family: 'Instrument Serif', Georgia, serif; }}
.sans {{ font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif; }}
.mono {{ font-family: 'JetBrains Mono', ui-monospace, monospace; }}
{kf('''@keyframes fadeUp {
  from { opacity: 0; transform: translateY(8px); }
  to { opacity: 1; transform: translateY(0); }
}''')}"""

    body = f"""  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="14" fill="{PALETTE['bg']}" stroke="{PALETTE['border']}" />
  <rect x="18" y="22" width="4" height="{h - 44}" rx="2" fill="{accent_hex}" />
  <g style="{anim_style('fadeUp', 0.45, delay)}">
    <text x="646" y="108" text-anchor="end" class="serif" font-size="88" fill="{PALETTE['surface_alt']}">{esc(index)}</text>
    <text x="38" y="38" class="mono" font-size="10.5" font-weight="600" fill="{PALETTE['ink_subtle']}" letter-spacing="0.8">FEATURED · {esc(index)} · {esc(repo_name)}</text>
    <text x="38" y="70" class="serif" font-size="28" fill="{PALETTE['ink']}">{esc(display_title)}</text>
    <text x="38" y="96" class="sans" font-size="13.5" font-weight="500" fill="{PALETTE['ink_muted']}">{esc(description)}</text>

    <!-- Bottom pills -->
    <rect x="38" y="110" width="96" height="22" rx="11" fill="{soft_hex}" />
    <circle cx="51" cy="121" r="3.5" fill="{accent_hex}" />
    <text x="61" y="125" class="mono" font-size="10.5" font-weight="600" fill="{PALETTE['ink']}">{esc(language)}</text>

    <rect x="142" y="110" width="66" height="22" rx="11" fill="{PALETTE['surface_alt']}" />
    <text x="175" y="125" text-anchor="middle" class="mono" font-size="10.5" font-weight="600" fill="{PALETTE['ink']}">★ {stars}</text>

    <rect x="216" y="110" width="110" height="22" rx="11" fill="{PALETTE['surface_alt']}" />
    <text x="271" y="125" text-anchor="middle" class="mono" font-size="10.5" font-weight="500" fill="{PALETTE['ink_subtle']}">{esc(tag)}</text>

    <rect x="692" y="54" width="118" height="32" rx="16" fill="{PALETTE['ink']}" />
    <circle cx="708" cy="70" r="3" fill="{accent_hex}" />
    <text x="758" y="74" text-anchor="middle" class="mono" font-size="10.5" font-weight="600" fill="{PALETTE['bg']}">VIEW REPO →</text>
  </g>"""

    return wrap_svg(w, h, css, body, f"Featured Repository: {repo_name}")


def render_contribution_graph(data: dict, font_css: str) -> str:
    w, h = 840, 214
    weeks: list[list[dict | None]] = data.get("weeks", [])
    total = int(data.get("total_contributions", 0))

    css = f"""{font_css}
.serif {{ font-family: 'Instrument Serif', Georgia, serif; }}
.sans {{ font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif; }}
.mono {{ font-family: 'JetBrains Mono', ui-monospace, monospace; }}
{kf('''@keyframes fadeUp {
  from { opacity: 0; transform: translateY(8px); }
  to { opacity: 1; transform: translateY(0); }
}
@keyframes popCell {
  from { opacity: 0; transform: scale(0.5); }
  to { opacity: 1; transform: scale(1); }
}''')}"""

    start_x = 56
    start_y = 82
    cell = 11
    gap = 3.2
    step = cell + gap

    cells_svg: list[str] = []
    month_labels: list[str] = []
    last_month = None
    last_label_x = -100.0

    for w_idx, week in enumerate(weeks[-53:]):
        x = start_x + w_idx * step
        # Month label on first day of week if month changes and has enough spacing
        first_day = next((d for d in week if d is not None), None)
        if first_day:
            m = dt.date.fromisoformat(first_day["date"]).strftime("%b")
            if m != last_month and (x - last_label_x) >= 32:
                month_labels.append(
                    f'<text x="{x:.1f}" y="{start_y - 10}" class="mono" font-size="10" fill="{PALETTE["ink_subtle"]}">{esc(m)}</text>'
                )
                last_label_x = x
            last_month = m

        for d_idx, day in enumerate(week):
            if day is None:
                continue
            y = start_y + d_idx * step
            level = max(0, min(4, int(day.get("level", 0))))
            fill = PALETTE["contrib"][level]
            cell_delay = 1.15 + w_idx * 0.012
            if STATIC_MODE:
                c_style = ""
            else:
                c_style = (
                    f"transform-box: fill-box; transform-origin: center; "
                    f"opacity: 0; animation: popCell 0.30s ease-out {cell_delay:.2f}s forwards;"
                )
            cells_svg.append(
                f'<rect x="{x:.1f}" y="{y:.1f}" width="{cell}" height="{cell}" rx="2.5" '
                f'fill="{fill}" style="{c_style}" />'
            )

    day_labels = ""
    for d_idx, label in [(1, "Mon"), (3, "Wed"), (5, "Fri")]:
        ly = start_y + d_idx * step + 9
        day_labels += f'<text x="32" y="{ly:.1f}" class="mono" font-size="9.5" fill="{PALETTE["ink_subtle"]}">{label}</text>\n'

    legend_x = 678
    legend_svg = f'<text x="{legend_x}" y="44" class="mono" font-size="10" fill="{PALETTE["ink_subtle"]}">Less</text>'
    for i, c in enumerate(PALETTE["contrib"]):
        lx = legend_x + 32 + i * 14
        legend_svg += f'<rect x="{lx}" y="35" width="11" height="11" rx="2.5" fill="{c}" />'
    legend_svg += f'<text x="{legend_x + 106}" y="44" class="mono" font-size="10" fill="{PALETTE["ink_subtle"]}">More</text>'

    body = f"""  <defs>
    <pattern id="hero-dot-grid" width="20" height="20" patternUnits="userSpaceOnUse">
      <circle cx="2" cy="2" r="0.85" fill="{PALETTE['border']}" />
    </pattern>
  </defs>
  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="16" fill="{PALETTE['bg']}" stroke="{PALETTE['border']}" />
  <rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="15" fill="url(#hero-dot-grid)" opacity="0.55" />
  <g style="{anim_style('fadeUp', 0.45, 1.10)}">
    <text x="32" y="46" class="serif" font-size="28" fill="{PALETTE['ink']}">Contribution Graph</text>
    <text x="236" y="45" class="mono" font-size="11" fill="{PALETTE['ink_subtle']}">· {total} contributions in the last year</text>
    {legend_svg}
  </g>
  {day_labels}
  {''.join(month_labels)}
  {''.join(cells_svg)}"""

    return wrap_svg(w, h, css, body, "GitHub Contribution Graph")


def main() -> None:
    data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    repos_data = data.get("repos", {})

    featured = [
        {
            "filename": "repo-student-platform.svg",
            "index": "01",
            "name": "student-platform",
            "title": "LearnX — AI Student Growth Platform",
            "description": "AI-powered diagnostic assessment, skill gap analysis, personalized roadmaps, and 24/7 academic tutoring.",
            "tag": "AI / EdTech",
            "accent": PALETTE["blue"],
            "soft": PALETTE["blue_soft"],
            "delay": 0.78,
        },
        {
            "filename": "repo-smart-qr-code.svg",
            "index": "02",
            "name": "smart-qr-code",
            "title": "QRForge — Smart QR Generator & Scanner",
            "description": "Dynamic QR generator and camera/image scanner with custom dot patterns, logos, and local scan analytics.",
            "tag": "Web Tool",
            "accent": PALETTE["red"],
            "soft": PALETTE["red_soft"],
            "delay": 0.90,
        },
        {
            "filename": "repo-logistics-data-analytics.svg",
            "index": "03",
            "name": "logistics-data-analytics",
            "title": "Logistics Data Analytics & Optimization",
            "description": "End-to-end analytics pipeline: EDA, KPI modeling, regression delivery prediction, and K-Means route clustering.",
            "tag": "Data / ML",
            "accent": PALETTE["yellow"],
            "soft": PALETTE["yellow_soft"],
            "delay": 1.02,
        },
    ]

    # Build a combined corpus of all rendered text for clean font subsetting
    corpus = (
        "Vijay Singh Full-stack developer & data builder crafting AI learning tools and analytics. "
        "INDIA CSE PYTHON JAVASCRIPT PORTRAIT MONOCHROME ASCII GRID PURE SVG PROJECTS FEATURED ANALYTICS "
        "Contributions per Month STREAK ACTIVE DAYS BUSIEST DAY Contribution Graph Less More Mon Wed Fri "
        "LearnX QRForge Logistics Data Analytics Optimization VIEW REPO "
        "@%#*+=-:. Rendered directly from profile.jpg into a high-contrast matrix with embedded JetBrains Mono."
    )
    font_css = build_font_css(corpus)

    ASSETS_DIR.mkdir(parents=True, exist_ok=True)

    (ASSETS_DIR / "hero.svg").write_text(render_hero(data, font_css), encoding="utf-8")
    (ASSETS_DIR / "portrait.svg").write_text(render_portrait_card(data, font_css), encoding="utf-8")

    (ASSETS_DIR / "tile-1.svg").write_text(
        render_tile("01", "PROJECTS", "4 Repositories", "Explore all codebases", PALETTE["blue"], PALETTE["blue_soft"], 0.22, font_css),
        encoding="utf-8",
    )
    (ASSETS_DIR / "tile-2.svg").write_text(
        render_tile("02", "FEATURED", "LearnX AI", "Adaptive CSE platform", PALETTE["red"], PALETTE["red_soft"], 0.32, font_css),
        encoding="utf-8",
    )
    (ASSETS_DIR / "tile-3.svg").write_text(
        render_tile("03", "TOOLING", "QRForge & ML", "Analytics & web tools", PALETTE["yellow"], PALETTE["yellow_soft"], 0.42, font_css),
        encoding="utf-8",
    )

    (ASSETS_DIR / "monthly-chart.svg").write_text(render_monthly_chart(data, font_css), encoding="utf-8")

    for item in featured:
        meta = repos_data.get(item["name"], {})
        lang = meta.get("language") or "Code"
        stars = int(meta.get("stars", 0))
        svg = render_repo_card(
            index=item["index"],
            repo_name=item["name"],
            display_title=item["title"],
            description=item["description"],
            language=lang,
            stars=stars,
            tag=item["tag"],
            accent_hex=item["accent"],
            soft_hex=item["soft"],
            delay=item["delay"],
            font_css=font_css,
        )
        (ASSETS_DIR / item["filename"]).write_text(svg, encoding="utf-8")

    (ASSETS_DIR / "contribution-graph.svg").write_text(render_contribution_graph(data, font_css), encoding="utf-8")

    mode_label = "STATIC=1" if STATIC_MODE else "animated"
    print(f"Rendered 9 SVG cards into {ASSETS_DIR} ({mode_label}).")


if __name__ == "__main__":
    main()
