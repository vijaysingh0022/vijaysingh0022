const GITHUB_USERNAME = "vijaysingh0022";

const LANG_COLORS = {
  JavaScript: "#f1e05a",
  Python: "#3572A5",
  HTML: "#e34c26",
  CSS: "#563d7c",
  Code: "#64748b",
};

const HEATMAP_COLORS = ["#ebedf0", "#9be9a8", "#40c463", "#30a14e", "#216e39"];

const REPO_FALLBACK_DESC = {
  "student-platform":
    "LearnX — AI-powered diagnostic assessment, skill gap analysis, personalized roadmaps, and 24/7 academic tutoring platform for CSE students.",
  "smart-qr-code":
    "QRForge — Dynamic QR code generator and camera/image scanner with custom dot patterns, logos, and local analytics.",
  "logistics-data-analytics":
    "End-to-end logistics data analytics pipeline: EDA, KPI modeling, regression delivery prediction, and K-Means route clustering.",
  "Expense-Tracker-App":
    "Personal expense tracking application for logging and managing daily spending and budgets.",
};

let allRepos = [];

function renderRepos(repos) {
  const grid = document.getElementById("repos-grid");
  if (!grid) return;

  if (!repos.length) {
    grid.innerHTML = `<p style="color:#64748b;font-size:13.5px;">No repositories match your filter.</p>`;
    return;
  }

  grid.innerHTML = repos
    .map((repo) => {
      const lang = repo.language || "Code";
      const color = LANG_COLORS[lang] || LANG_COLORS.Code;
      const desc = repo.description || REPO_FALLBACK_DESC[repo.name] || "Public GitHub repository.";
      return `
        <article class="repo-card">
          <div>
            <div class="repo-top">
              <a href="${repo.html_url}" target="_blank" rel="noopener" class="repo-name">
                <svg viewBox="0 0 16 16" width="15" height="15" fill="currentColor"><path d="M2 2.5A2.5 2.5 0 0 1 4.5 0h8.75a.75.75 0 0 1 .75.75v12.5a.75.75 0 0 1-.75.75h-2.5a.75.75 0 0 1 0-1.5h1.75v-2h-8a1 1 0 0 0-.714 1.7.75.75 0 1 1-1.072 1.05A2.495 2.495 0 0 1 2 11.5Zm10.5-1h-8a1 1 0 0 0-1 1v6.708A2.486 2.486 0 0 1 4.5 9h8Z"></path></svg>
                ${repo.name}
              </a>
              <span class="repo-visibility">Public</span>
            </div>
            <p class="repo-desc" style="margin-top:8px;">${desc}</p>
          </div>
          <div class="repo-footer">
            <div class="repo-tags">
              <span class="lang-dot-wrap">
                <span class="lang-dot" style="background:${color};"></span>
                ${lang}
              </span>
            </div>
            <div class="repo-metrics">
              <span title="Stars">★ ${repo.stars ?? 0}</span>
              <span title="Forks">⑂ ${repo.forks ?? 0}</span>
            </div>
          </div>
        </article>
      `;
    })
    .join("");
}

function renderHeatmap(weeks) {
  const wrap = document.getElementById("heatmap-wrap");
  const tip = document.getElementById("heatmap-hover-tip");
  if (!wrap || !weeks || !weeks.length) return;

  const cell = 11;
  const gap = 3;
  const step = cell + gap;
  const startX = 30;
  const startY = 20;
  const width = startX + weeks.length * step + 6;
  const height = startY + 7 * step + 4;

  let monthLabels = "";
  let lastMonth = "";
  let lastLabelX = -100;

  let cells = "";
  weeks.forEach((week, wIdx) => {
    const x = startX + wIdx * step;
    const firstDay = week.find((d) => d !== null);
    if (firstDay) {
      const dateObj = new Date(firstDay.date + "T00:00:00");
      const m = dateObj.toLocaleString("en-US", { month: "short" });
      if (m !== lastMonth && x - lastLabelX >= 32) {
        monthLabels += `<text x="${x}" y="12" font-size="10" fill="#64748b" font-family="Inter, sans-serif">${m}</text>`;
        lastLabelX = x;
      }
      lastMonth = m;
    }

    week.forEach((day, dIdx) => {
      if (!day) return;
      const y = startY + dIdx * step;
      const lvl = Math.max(0, Math.min(4, day.level || 0));
      const fill = HEATMAP_COLORS[lvl];
      cells += `<rect class="heatmap-cell" x="${x}" y="${y}" width="${cell}" height="${cell}" rx="2" fill="${fill}" data-date="${day.date}" data-count="${day.count}"></rect>`;
    });
  });

  const dayLabels = [
    { idx: 1, label: "Mon" },
    { idx: 3, label: "Wed" },
    { idx: 5, label: "Fri" },
  ]
    .map(
      (d) =>
        `<text x="0" y="${startY + d.idx * step + 9}" font-size="10" fill="#64748b" font-family="Inter, sans-serif">${d.label}</text>`
    )
    .join("");

  wrap.innerHTML = `<svg viewBox="0 0 ${width} ${height}" role="img" aria-label="GitHub Contribution Heatmap">${dayLabels}${monthLabels}${cells}</svg>`;

  wrap.querySelectorAll(".heatmap-cell").forEach((el) => {
    el.addEventListener("mouseenter", () => {
      const count = Number(el.dataset.count);
      const date = el.dataset.date;
      if (tip) {
        tip.textContent = `${count} contribution${count === 1 ? "" : "s"} on ${date}`;
      }
    });
  });
}

function renderLanguages(languages) {
  const bar = document.getElementById("lang-bar");
  const list = document.getElementById("lang-list");
  if (!bar || !list || !languages || !languages.length) return;

  bar.innerHTML = languages
    .map((l) => {
      const color = LANG_COLORS[l.language] || LANG_COLORS.Code;
      return `<div style="width:${Math.max(l.percent, 1.5)}%;background:${color};" title="${l.language}: ${l.percent}%"></div>`;
    })
    .join("");

  list.innerHTML = languages
    .map((l) => {
      const color = LANG_COLORS[l.language] || LANG_COLORS.Code;
      return `
        <li>
          <span class="lang-dot-wrap">
            <span class="lang-dot" style="background:${color};"></span>
            ${l.language}
          </span>
          <strong>${l.percent}%</strong>
        </li>
      `;
    })
    .join("");
}

function renderTrophies(data, totalStars, repoCount) {
  const grid = document.getElementById("trophies-grid");
  if (!grid) return;

  const totalContribs = data.total_contributions || 0;
  const busiestCount = data.busiest_day?.count || 0;

  const badges = [
    { color: "#7c3aed", icon: "⚡", title: "Active Builder", sub: `${totalContribs} Contributions` },
    { color: "#2563eb", icon: "📦", title: "Repository Creator", sub: `${repoCount} Public Repos` },
    { color: "#eab308", icon: "★", title: "Star Earner", sub: `${totalStars} Stars Earned` },
    { color: "#dc2626", icon: "🔥", title: "Peak Day", sub: `${busiestCount} in 1 Day` },
    { color: "#16a34a", icon: "</>", title: "Open Source", sub: "MIT / Public Code" },
  ];

  grid.innerHTML = badges
    .map(
      (b) => `
      <div class="trophy-item">
        <svg viewBox="0 0 64 64" width="52" height="52" aria-hidden="true">
          <polygon points="32,3 58,18 58,46 32,61 6,46 6,18" fill="${b.color}18" stroke="${b.color}" stroke-width="3" />
          <text x="32" y="38" text-anchor="middle" font-size="20" font-weight="700" fill="${b.color}">${b.icon}</text>
        </svg>
        <div>
          <div class="trophy-title">${b.title}</div>
          <div class="trophy-sub">${b.sub}</div>
        </div>
      </div>
    `
    )
    .join("");
}

async function initPortfolio() {
  try {
    const res = await fetch("data/contributions.json");
    const data = await res.json();

    const reposMap = data.repos || {};
    const order = ["student-platform", "smart-qr-code", "logistics-data-analytics", "Expense-Tracker-App"];
    allRepos = order
      .filter((name) => reposMap[name])
      .map((name) => reposMap[name]);
    Object.values(reposMap).forEach((r) => {
      if (!order.includes(r.name)) allRepos.push(r);
    });

    const totalStars = allRepos.reduce((sum, r) => sum + (r.stars || 0), 0);
    const repoCount = allRepos.length;

    document.getElementById("nav-repo-count").textContent = repoCount;
    document.getElementById("nav-star-count").textContent = totalStars;
    document.getElementById("hl-repos").textContent = repoCount;
    document.getElementById("hl-stars").textContent = totalStars;
    document.getElementById("hl-contribs").textContent = data.total_contributions ?? 0;
    document.getElementById("hl-active").textContent = data.active_days ?? 0;

    document.getElementById("contrib-total-text").textContent = data.total_contributions ?? 0;
    document.getElementById("stat-total").textContent = data.total_contributions ?? 0;
    document.getElementById("stat-current-streak").textContent = `${data.current_streak ?? 0} days`;
    document.getElementById("stat-longest-streak").textContent = `${data.longest_streak ?? 0} day${(data.longest_streak ?? 0) === 1 ? "" : "s"}`;
    document.getElementById("stat-repos").textContent = repoCount;
    document.getElementById("stat-stars").textContent = totalStars;

    renderRepos(allRepos);
    renderHeatmap(data.weeks);
    renderLanguages(data.languages);
    renderTrophies(data, totalStars, repoCount);
  } catch (err) {
    console.error("Failed to load portfolio data:", err);
  }
}

document.addEventListener("DOMContentLoaded", () => {
  initPortfolio();

  const searchToggle = document.getElementById("search-toggle");
  const searchBox = document.getElementById("search-box");
  const searchInput = document.getElementById("repo-search");

  searchToggle?.addEventListener("click", () => {
    searchBox?.classList.toggle("open");
    if (searchBox?.classList.contains("open")) {
      searchInput?.focus();
    }
  });

  searchInput?.addEventListener("input", (e) => {
    const q = e.target.value.trim().toLowerCase();
    if (!q) {
      renderRepos(allRepos);
      return;
    }
    const filtered = allRepos.filter(
      (r) =>
        r.name.toLowerCase().includes(q) ||
        (r.description || "").toLowerCase().includes(q) ||
        (r.language || "").toLowerCase().includes(q)
    );
    renderRepos(filtered);
  });

  const mobileBtn = document.getElementById("mobile-menu-btn");
  const navTabs = document.querySelector(".nav-tabs");
  mobileBtn?.addEventListener("click", () => {
    navTabs?.classList.toggle("open");
  });

  document.querySelectorAll(".nav-tab").forEach((tab) => {
    tab.addEventListener("click", () => {
      document.querySelectorAll(".nav-tab").forEach((t) => t.classList.remove("active"));
      tab.classList.add("active");
      navTabs?.classList.remove("open");
    });
  });
});
