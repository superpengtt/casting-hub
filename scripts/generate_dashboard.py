#!/usr/bin/env python3
"""Generate standalone GitHub Pages Casting Hub (docs/index.html) from data/castings.json & profile.json."""

import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "data" / "castings.json"
PROFILE_PATH = ROOT / "profile.json"
DOCS_DIR = ROOT / "docs"
OUT_HTML = DOCS_DIR / "index.html"
OUT_JSON = DOCS_DIR / "castings.json"

HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Casting Hub — Fred Sheng 每日选角雷达</title>
  <meta name="description" content="Fred Sheng 专属每日选角聚合面板，自动同步 Gmail 选角通告并按演员档案智能分级。" />
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Noto+Sans+SC:wght@400;500;600;700&display=swap" rel="stylesheet" />
  <style>
    :root {
      --bg: #f6f5f1;
      --surface: #ffffff;
      --surface-subtle: #f1efe9;
      --border: #e5e1d8;
      --border-strong: #d3cec2;
      --text: #18181b;
      --text-secondary: #52525b;
      --text-muted: #71717a;
      --accent: #1e3a5f;
      --accent-hover: #162c49;
      --accent-soft: #eaf0f7;
      --high-bg: #ecfdf5;
      --high-text: #065f46;
      --high-border: #a7f3d0;
      --rec-bg: #fffbeb;
      --rec-text: #92400e;
      --rec-border: #fde68a;
      --con-bg: #f4f4f5;
      --con-text: #3f3f46;
      --con-border: #e4e4e7;
      --new-bg: #eff6ff;
      --new-text: #1d4ed8;
      --paid-bg: #fef3c7;
      --paid-text: #92400e;
      --spotlight-bg: linear-gradient(135deg, #1b2845 0%, #274060 100%);
      --shadow-sm: 0 1px 2px rgba(24, 24, 27, 0.05);
      --shadow-md: 0 6px 20px rgba(24, 24, 27, 0.07);
      --radius: 14px;
    }

    [data-theme="dark"] {
      --bg: #111215;
      --surface: #191b20;
      --surface-subtle: #22252c;
      --border: #2b2f38;
      --border-strong: #3c424f;
      --text: #f4f4f5;
      --text-secondary: #c4c4cc;
      --text-muted: #8e92a0;
      --accent: #60a5fa;
      --accent-hover: #3b82f6;
      --accent-soft: rgba(96, 165, 250, 0.14);
      --high-bg: rgba(16, 185, 129, 0.15);
      --high-text: #6ee7b7;
      --high-border: rgba(16, 185, 129, 0.35);
      --rec-bg: rgba(245, 158, 11, 0.15);
      --rec-text: #fcd34d;
      --rec-border: rgba(245, 158, 11, 0.35);
      --con-bg: rgba(161, 161, 170, 0.15);
      --con-text: #d4d4d8;
      --con-border: rgba(161, 161, 170, 0.3);
      --new-bg: rgba(59, 130, 246, 0.18);
      --new-text: #93c5fd;
      --paid-bg: rgba(245, 158, 11, 0.18);
      --paid-text: #fde68a;
      --spotlight-bg: linear-gradient(135deg, #1d2d44 0%, #0f172a 100%);
      --shadow-sm: 0 1px 2px rgba(0, 0, 0, 0.25);
      --shadow-md: 0 8px 24px rgba(0, 0, 0, 0.35);
    }

    * { box-sizing: border-box; margin: 0; padding: 0; }
    body {
      font-family: "Inter", "Noto Sans SC", -apple-system, BlinkMacSystemFont, sans-serif;
      background: var(--bg);
      color: var(--text);
      line-height: 1.6;
      -webkit-font-smoothing: antialiased;
    }

    .container {
      max-width: 1120px;
      margin: 0 auto;
      padding: 28px 20px 64px;
    }

    /* Header */
    .topbar {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 16px;
      margin-bottom: 24px;
    }
    .brand {
      display: flex;
      align-items: center;
      gap: 14px;
    }
    .brand-mark {
      width: 44px;
      height: 44px;
      border-radius: 12px;
      background: var(--accent);
      color: #fff;
      display: grid;
      place-items: center;
      font-weight: 700;
      font-size: 18px;
      letter-spacing: -0.02em;
      flex-shrink: 0;
    }
    [data-theme="dark"] .brand-mark { color: #0b1220; }
    .brand h1 {
      font-size: 22px;
      font-weight: 700;
      letter-spacing: -0.02em;
      line-height: 1.25;
    }
    .brand-sub {
      font-size: 13px;
      color: var(--text-muted);
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 8px;
      margin-top: 2px;
    }
    .sync-dot {
      width: 7px;
      height: 7px;
      border-radius: 50%;
      background: #10b981;
      display: inline-block;
    }

    .topbar-actions {
      display: flex;
      align-items: center;
      gap: 8px;
      flex-wrap: wrap;
    }
    .btn {
      display: inline-flex;
      align-items: center;
      justify-content: center;
      gap: 6px;
      padding: 8px 14px;
      border-radius: 10px;
      border: 1px solid var(--border);
      background: var(--surface);
      color: var(--text);
      font-size: 13px;
      font-weight: 500;
      cursor: pointer;
      text-decoration: none;
      transition: all 0.15s ease;
    }
    .btn:hover {
      border-color: var(--border-strong);
      background: var(--surface-subtle);
    }
    .btn-primary {
      background: var(--accent);
      border-color: var(--accent);
      color: #fff;
    }
    [data-theme="dark"] .btn-primary { color: #0b1220; font-weight: 600; }
    .btn-primary:hover {
      background: var(--accent-hover);
      border-color: var(--accent-hover);
    }

    /* Spotlight Banner */
    .spotlight-banner {
      background: var(--spotlight-bg);
      color: #f8fafc;
      border-radius: var(--radius);
      padding: 20px 24px;
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 16px;
      margin-bottom: 20px;
      box-shadow: var(--shadow-md);
    }
    .spotlight-left {
      display: flex;
      align-items: center;
      gap: 16px;
    }
    .spotlight-count {
      min-width: 56px;
      height: 56px;
      border-radius: 12px;
      background: rgba(255, 255, 255, 0.14);
      border: 1px solid rgba(255, 255, 255, 0.22);
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      line-height: 1.1;
    }
    .spotlight-count strong { font-size: 22px; font-weight: 700; }
    .spotlight-count span { font-size: 10px; opacity: 0.85; text-transform: uppercase; letter-spacing: 0.04em; }
    .spotlight-info h2 { font-size: 16px; font-weight: 600; margin-bottom: 2px; }
    .spotlight-info p { font-size: 13px; color: rgba(248, 250, 252, 0.8); }
    .btn-spotlight {
      background: #ffffff;
      color: #1b2845;
      border: none;
      font-weight: 600;
      padding: 10px 18px;
    }
    .btn-spotlight:hover { background: #e2e8f0; }

    /* KPI Strip */
    .stats-grid {
      display: grid;
      grid-template-columns: repeat(4, minmax(0, 1fr));
      gap: 12px;
      margin-bottom: 20px;
    }
    .stat-card {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      padding: 16px 18px;
      box-shadow: var(--shadow-sm);
    }
    .stat-label { font-size: 12px; color: var(--text-muted); font-weight: 500; }
    .stat-value { font-size: 26px; font-weight: 700; letter-spacing: -0.02em; margin-top: 4px; }
    .stat-sub { font-size: 12px; color: var(--text-muted); margin-top: 2px; }

    /* Filter Bar */
    .filter-panel {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      padding: 16px;
      margin-bottom: 22px;
      box-shadow: var(--shadow-sm);
      display: flex;
      flex-direction: column;
      gap: 12px;
    }
    .filter-row {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 8px;
    }
    .search-input {
      flex: 1 1 240px;
      padding: 9px 14px;
      border-radius: 10px;
      border: 1px solid var(--border);
      background: var(--bg);
      color: var(--text);
      font-size: 14px;
      outline: none;
    }
    .search-input:focus { border-color: var(--accent); }
    .select-control {
      padding: 9px 12px;
      border-radius: 10px;
      border: 1px solid var(--border);
      background: var(--bg);
      color: var(--text);
      font-size: 13px;
      cursor: pointer;
    }
    .pill-group {
      display: flex;
      flex-wrap: wrap;
      gap: 6px;
    }
    .pill {
      padding: 6px 12px;
      border-radius: 999px;
      border: 1px solid var(--border);
      background: transparent;
      color: var(--text-secondary);
      font-size: 12.5px;
      font-weight: 500;
      cursor: pointer;
      transition: all 0.15s ease;
    }
    .pill:hover { background: var(--surface-subtle); }
    .pill.active {
      background: var(--accent);
      border-color: var(--accent);
      color: #fff;
    }
    [data-theme="dark"] .pill.active { color: #0b1220; font-weight: 600; }

    /* Section Header */
    .results-meta {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 14px;
      font-size: 13px;
      color: var(--text-muted);
    }

    /* Cards Grid */
    .cards-grid {
      display: grid;
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: 16px;
    }
    .card {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      padding: 20px;
      box-shadow: var(--shadow-sm);
      display: flex;
      flex-direction: column;
      gap: 12px;
      transition: transform 0.15s ease, box-shadow 0.15s ease, border-color 0.15s ease;
    }
    .card:hover {
      transform: translateY(-2px);
      box-shadow: var(--shadow-md);
      border-color: var(--border-strong);
    }
    .card.is-applied {
      opacity: 0.72;
    }
    .card-badges {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 6px;
    }
    .badge {
      display: inline-flex;
      align-items: center;
      gap: 4px;
      padding: 3px 9px;
      border-radius: 999px;
      font-size: 11.5px;
      font-weight: 600;
      border: 1px solid transparent;
    }
    .badge-high { background: var(--high-bg); color: var(--high-text); border-color: var(--high-border); }
    .badge-recommended { background: var(--rec-bg); color: var(--rec-text); border-color: var(--rec-border); }
    .badge-consider { background: var(--con-bg); color: var(--con-text); border-color: var(--con-border); }
    .badge-new { background: var(--new-bg); color: var(--new-text); }
    .badge-paid { background: var(--paid-bg); color: var(--paid-text); }
    .badge-applied { background: var(--high-bg); color: var(--high-text); }

    .card-title {
      font-size: 17px;
      font-weight: 700;
      line-height: 1.35;
      color: var(--text);
    }
    .card-project {
      font-size: 13.5px;
      color: var(--text-secondary);
      margin-top: 2px;
    }

    .meta-row {
      display: flex;
      flex-wrap: wrap;
      gap: 12px;
      font-size: 12.5px;
      color: var(--text-muted);
    }
    .meta-item { display: inline-flex; align-items: center; gap: 4px; }

    .reason-box {
      background: var(--surface-subtle);
      border-left: 3px solid var(--accent);
      border-radius: 0 8px 8px 0;
      padding: 10px 12px;
      font-size: 13px;
      color: var(--text);
    }
    .reason-box strong { color: var(--accent); font-weight: 600; }

    .card-summary {
      font-size: 13.5px;
      color: var(--text-secondary);
      flex-grow: 1;
    }

    .tags-row {
      display: flex;
      flex-wrap: wrap;
      gap: 6px;
    }
    .tag {
      font-size: 11.5px;
      color: var(--text-muted);
      background: var(--bg);
      border: 1px solid var(--border);
      padding: 2px 8px;
      border-radius: 6px;
    }

    .card-footer {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
      padding-top: 12px;
      border-top: 1px solid var(--border);
      flex-wrap: wrap;
    }
    .card-actions-left {
      display: flex;
      align-items: center;
      gap: 6px;
    }
    .btn-sm {
      padding: 6px 11px;
      font-size: 12.5px;
      border-radius: 8px;
    }
    .btn-saved {
      border-color: #f59e0b;
      color: #b45309;
      background: var(--rec-bg);
    }
    [data-theme="dark"] .btn-saved { color: #fcd34d; }
    .btn-applied-active {
      border-color: #10b981;
      color: #065f46;
      background: var(--high-bg);
    }
    [data-theme="dark"] .btn-applied-active { color: #6ee7b7; }

    .empty-state {
      grid-column: 1 / -1;
      text-align: center;
      padding: 48px 20px;
      background: var(--surface);
      border: 1px dashed var(--border-strong);
      border-radius: var(--radius);
      color: var(--text-muted);
    }

    /* Modal */
    .modal-backdrop {
      position: fixed;
      inset: 0;
      background: rgba(15, 23, 42, 0.52);
      display: none;
      align-items: center;
      justify-content: center;
      padding: 20px;
      z-index: 50;
    }
    .modal-backdrop.open { display: flex; }
    .modal {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 16px;
      max-width: 640px;
      width: 100%;
      max-height: 85vh;
      overflow-y: auto;
      padding: 24px;
      box-shadow: 0 20px 50px rgba(0, 0, 0, 0.25);
    }
    .modal-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 16px;
      padding-bottom: 12px;
      border-bottom: 1px solid var(--border);
    }
    .modal-header h3 { font-size: 17px; font-weight: 700; }
    .kv-list { display: grid; grid-template-columns: 110px 1fr; gap: 8px 12px; font-size: 13.5px; }
    .kv-label { color: var(--text-muted); font-weight: 500; }
    .log-item {
      padding: 12px 14px;
      border: 1px solid var(--border);
      border-radius: 10px;
      margin-bottom: 10px;
      background: var(--bg);
      font-size: 13px;
    }
    .log-item-head {
      display: flex;
      justify-content: space-between;
      font-weight: 600;
      margin-bottom: 4px;
    }

    footer {
      margin-top: 40px;
      text-align: center;
      font-size: 12.5px;
      color: var(--text-muted);
    }

    @media (max-width: 860px) {
      .stats-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
      .cards-grid { grid-template-columns: 1fr; }
    }
    @media (max-width: 520px) {
      .container { padding: 18px 14px 48px; }
      .spotlight-banner { padding: 16px; }
    }
  </style>
</head>
<body>
  <div class="container">
    <header class="topbar">
      <div class="brand">
        <div class="brand-mark">CH</div>
        <div>
          <h1>Fred Sheng · Casting Hub</h1>
          <div class="brand-sub">
            <span><span class="sync-dot"></span> 最近同步：<strong id="lastSyncText">—</strong></span>
            <span>·</span>
            <span>每日 08:00 UK 自动更新</span>
          </div>
        </div>
      </div>
      <div class="topbar-actions">
        <button class="btn" id="openProfileBtn" type="button">演员档案与规则</button>
        <button class="btn" id="openLogsBtn" type="button">同步日志</button>
        <button class="btn" id="themeToggleBtn" type="button">深色模式</button>
      </div>
    </header>

    <section class="spotlight-banner" id="spotlightBanner">
      <div class="spotlight-left">
        <div class="spotlight-count">
          <strong id="spotlightCount">—</strong>
          <span>Roles</span>
        </div>
        <div class="spotlight-info">
          <h2>Spotlight Link 今日匹配更新 <span id="spotlightDate" style="font-weight:400;opacity:.8;font-size:13px;"></span></h2>
          <p id="spotlightNote">受 Spotlight 保密条款限制，请点击右侧按钮登录查看完整 Breakdown 与投递。</p>
        </div>
      </div>
      <a id="spotlightUrl" class="btn btn-spotlight" href="https://app.spotlight.com/jobs" target="_blank" rel="noopener noreferrer">打开 Spotlight Link ↗</a>
    </section>

    <section class="stats-grid">
      <div class="stat-card">
        <div class="stat-label">有效选角通告</div>
        <div class="stat-value" id="statTotal">0</div>
        <div class="stat-sub" id="statNew">最新 0 条</div>
      </div>
      <div class="stat-card">
        <div class="stat-label">高匹配推荐</div>
        <div class="stat-value" id="statHigh" style="color: var(--high-text);">0</div>
        <div class="stat-sub">优先建议投递</div>
      </div>
      <div class="stat-card">
        <div class="stat-label">有偿项目</div>
        <div class="stat-value" id="statPaid">0</div>
        <div class="stat-sub">伦敦 / 英国优先</div>
      </div>
      <div class="stat-card">
        <div class="stat-label">我的投递进度</div>
        <div class="stat-value" id="statApplied">0</div>
        <div class="stat-sub" id="statSaved">已收藏 0 条（本地保存）</div>
      </div>
    </section>

    <section class="filter-panel">
      <div class="filter-row">
        <input type="search" id="searchInput" class="search-input" placeholder="搜索项目名、角色、地点、标签或简介…" />
        <select id="locationFilter" class="select-control" aria-label="地点筛选">
          <option value="all">全部地点</option>
          <option value="London">仅看 London</option>
          <option value="UK">UK（含伦敦）</option>
          <option value="Europe">Europe</option>
        </select>
        <select id="trackingFilter" class="select-control" aria-label="投递状态筛选">
          <option value="active_all">全部有效</option>
          <option value="new">仅看今日最新 (NEW)</option>
          <option value="unapplied">未投递</option>
          <option value="applied">已投递</option>
          <option value="saved">已收藏 ★</option>
          <option value="expired">已过期</option>
        </select>
      </div>
      <div class="filter-row" style="justify-content: space-between;">
        <div class="pill-group" id="tierPills">
          <button class="pill active" data-tier="all" type="button">全部等级</button>
          <button class="pill" data-tier="high" type="button">高匹配</button>
          <button class="pill" data-tier="recommended" type="button">推荐关注</button>
          <button class="pill" data-tier="consider" type="button">备选</button>
        </div>
        <div class="pill-group" id="categoryPills">
          <button class="pill active" data-cat="all" type="button">全部类型</button>
          <button class="pill" data-cat="戏剧/影视" type="button">戏剧/影视</button>
          <button class="pill" data-cat="商业广告" type="button">商业广告</button>
          <button class="pill" data-cat="学生作品" type="button">学生作品</button>
          <button class="pill" data-cat="配音" type="button">配音</button>
          <button class="pill" data-cat="模特" type="button">模特</button>
        </div>
      </div>
    </section>

    <div class="results-meta">
      <span id="resultsCount">显示 0 个角色</span>
      <span>提示：收藏与“已投递”标记自动保存在当前浏览器本地</span>
    </div>

    <main class="cards-grid" id="cardsGrid"></main>

    <footer>
      Casting Hub · Hosted on GitHub Pages (<code>superpengtt/casting-hub</code>) · Powered by Gmail Daily Sync
    </footer>
  </div>

  <!-- Profile Modal -->
  <div class="modal-backdrop" id="profileModal" role="dialog" aria-modal="true">
    <div class="modal">
      <div class="modal-header">
        <h3>演员档案与自动筛选规则</h3>
        <button class="btn btn-sm" data-close-modal type="button">关闭</button>
      </div>
      <div class="kv-list" id="profileContent"></div>
    </div>
  </div>

  <!-- Sync Logs Modal -->
  <div class="modal-backdrop" id="logsModal" role="dialog" aria-modal="true">
    <div class="modal">
      <div class="modal-header">
        <h3>每日同步与过滤日志</h3>
        <button class="btn btn-sm" data-close-modal type="button">关闭</button>
      </div>
      <div id="logsContent"></div>
    </div>
  </div>

  <script>
    const CASTING_DATA = __CASTING_DATA_JSON__;
    const PROFILE_DATA = __PROFILE_DATA_JSON__;

    const STORAGE_APPLIED = "casting_hub_applied_v1";
    const STORAGE_SAVED = "casting_hub_saved_v1";
    const STORAGE_THEME = "casting_hub_theme_v1";

    const loadSet = (key) => {
      try { return new Set(JSON.parse(localStorage.getItem(key) || "[]")); }
      catch { return new Set(); }
    };
    const saveSet = (key, set) => {
      try { localStorage.setItem(key, JSON.stringify([...set])); } catch {}
    };

    const appliedSet = loadSet(STORAGE_APPLIED);
    const savedSet = loadSet(STORAGE_SAVED);

    const state = {
      search: "",
      tier: "all",
      category: "all",
      location: "all",
      tracking: "active_all"
    };

    const esc = (s) => String(s ?? "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");

    function initTheme() {
      const saved = localStorage.getItem(STORAGE_THEME);
      if (saved === "dark" || (!saved && window.matchMedia("(prefers-color-scheme: dark)").matches)) {
        document.documentElement.setAttribute("data-theme", "dark");
      }
      updateThemeBtn();
    }
    function updateThemeBtn() {
      const isDark = document.documentElement.getAttribute("data-theme") === "dark";
      document.getElementById("themeToggleBtn").textContent = isDark ? "浅色模式" : "深色模式";
    }
    document.getElementById("themeToggleBtn").addEventListener("click", () => {
      const isDark = document.documentElement.getAttribute("data-theme") === "dark";
      if (isDark) {
        document.documentElement.removeAttribute("data-theme");
        localStorage.setItem(STORAGE_THEME, "light");
      } else {
        document.documentElement.setAttribute("data-theme", "dark");
        localStorage.setItem(STORAGE_THEME, "dark");
      }
      updateThemeBtn();
    });

    function renderHeaderAndStats() {
      document.getElementById("lastSyncText").textContent = CASTING_DATA.last_sync || "—";

      const sp = CASTING_DATA.spotlight_digest || {};
      document.getElementById("spotlightCount").textContent = sp.matched_count ?? "0";
      document.getElementById("spotlightDate").textContent = sp.date ? `(${sp.date})` : "";
      if (sp.note) document.getElementById("spotlightNote").textContent = sp.note;
      if (sp.url) document.getElementById("spotlightUrl").href = sp.url;

      const active = (CASTING_DATA.castings || []).filter(c => c.status !== "expired");
      const newCount = active.filter(c => c.status === "new").length;
      const highCount = active.filter(c => c.tier === "high").length;
      const paidCount = active.filter(c => c.pay_type === "paid").length;
      const activeIds = new Set(active.map(c => c.id));
      const appliedActive = [...appliedSet].filter(id => activeIds.has(id)).length;
      const savedActive = [...savedSet].filter(id => activeIds.has(id)).length;

      document.getElementById("statTotal").textContent = active.length;
      document.getElementById("statNew").textContent = `今日新增 ${newCount} 条`;
      document.getElementById("statHigh").textContent = highCount;
      document.getElementById("statPaid").textContent = paidCount;
      document.getElementById("statApplied").textContent = appliedActive;
      document.getElementById("statSaved").textContent = `已收藏 ${savedActive} 条（本地保存）`;
    }

    function filterCastings() {
      const q = state.search.trim().toLowerCase();
      return (CASTING_DATA.castings || []).filter(item => {
        if (state.tracking === "expired") {
          if (item.status !== "expired") return false;
        } else {
          if (item.status === "expired") return false;
        }
        if (state.tracking === "new" && item.status !== "new") return false;
        if (state.tracking === "applied" && !appliedSet.has(item.id)) return false;
        if (state.tracking === "unapplied" && appliedSet.has(item.id)) return false;
        if (state.tracking === "saved" && !savedSet.has(item.id)) return false;

        if (state.tier !== "all" && item.tier !== state.tier) return false;
        if (state.category !== "all" && item.category !== state.category) return false;

        if (state.location === "London" && item.location_tier !== "London") return false;
        if (state.location === "UK" && !["London", "UK"].includes(item.location_tier)) return false;
        if (state.location === "Europe" && item.location_tier !== "Europe") return false;

        if (q) {
          const hay = [
            item.title, item.role, item.category, item.location,
            item.pay, item.match_reason, item.summary, ...(item.tags || [])
          ].join(" ").toLowerCase();
          if (!hay.includes(q)) return false;
        }
        return true;
      });
    }

    function renderCards() {
      const items = filterCastings();
      const grid = document.getElementById("cardsGrid");
      document.getElementById("resultsCount").textContent = `显示 ${items.length} 个角色`;

      if (!items.length) {
        grid.innerHTML = `<div class="empty-state">当前筛选条件下暂无匹配的选角通告，试试切换筛选条件或清空搜索关键词。</div>`;
        return;
      }

      grid.innerHTML = items.map(item => {
        const isApplied = appliedSet.has(item.id);
        const isSaved = savedSet.has(item.id);
        const tierClass = item.tier === "high" ? "badge-high" : item.tier === "recommended" ? "badge-recommended" : "badge-consider";
        const tagsHtml = (item.tags || []).map(t => `<span class="tag">${esc(t)}</span>`).join("");

        return `
          <article class="card ${isApplied ? "is-applied" : ""}">
            <div class="card-badges">
              <span class="badge ${tierClass}">${esc(item.tier_label || item.tier)}</span>
              ${item.status === "new" ? `<span class="badge badge-new">NEW</span>` : ""}
              ${item.pay_type === "paid" ? `<span class="badge badge-paid">有偿</span>` : ""}
              ${isApplied ? `<span class="badge badge-applied">✓ 已投递</span>` : ""}
            </div>
            <div>
              <h2 class="card-title">${esc(item.role)}</h2>
              <div class="card-project">${esc(item.title)}</div>
            </div>
            <div class="meta-row">
              <span class="meta-item">📍 ${esc(item.location)}</span>
              <span class="meta-item">🎬 ${esc(item.category)}</span>
              <span class="meta-item">💷 ${esc(item.pay)}</span>
              <span class="meta-item">🗓 ${esc(item.date_found)} · ${esc(item.platform)}</span>
            </div>
            <div class="reason-box">
              <strong>匹配理由：</strong>${esc(item.match_reason)}
            </div>
            <p class="card-summary">${esc(item.summary)}</p>
            <div class="tags-row">${tagsHtml}</div>
            <div class="card-footer">
              <div class="card-actions-left">
                <button class="btn btn-sm ${isApplied ? "btn-applied-active" : ""}" data-action="apply" data-id="${esc(item.id)}" type="button">
                  ${isApplied ? "✓ 已投递" : "标记已投递"}
                </button>
                <button class="btn btn-sm ${isSaved ? "btn-saved" : ""}" data-action="save" data-id="${esc(item.id)}" type="button">
                  ${isSaved ? "★ 已收藏" : "☆ 收藏"}
                </button>
              </div>
              <div class="card-actions-left">
                <button class="btn btn-sm" data-action="copy" data-url="${esc(item.apply_url)}" type="button" title="复制投递链接">复制链接</button>
                <a class="btn btn-sm btn-primary" data-external-link href="${esc(item.apply_url)}" target="_blank" rel="noopener noreferrer">前往投递 ↗</a>
              </div>
            </div>
          </article>
        `;
      }).join("");
    }

    function openInNewTab(e, linkEl) {
      const url = linkEl.getAttribute("href");
      if (!url) return;
      const win = window.open(url, "_blank");
      if (win) {
        try { win.opener = null; } catch {}
        e.preventDefault();
      }
    }

    document.getElementById("spotlightUrl").addEventListener("click", (e) => {
      openInNewTab(e, e.currentTarget);
    });

    document.getElementById("cardsGrid").addEventListener("click", (e) => {
      const extLink = e.target.closest("a[data-external-link]");
      if (extLink) {
        openInNewTab(e, extLink);
        return;
      }
      const btn = e.target.closest("button[data-action]");
      if (!btn) return;
      const action = btn.dataset.action;
      if (action === "copy") {
        const url = btn.dataset.url || "";
        if (navigator.clipboard && url) {
          navigator.clipboard.writeText(url).then(() => {
            const orig = btn.textContent;
            btn.textContent = "已复制 ✓";
            setTimeout(() => { btn.textContent = orig; }, 1500);
          }).catch(() => {});
        }
        return;
      }
      const id = btn.dataset.id;
      if (action === "apply") {
        appliedSet.has(id) ? appliedSet.delete(id) : appliedSet.add(id);
        saveSet(STORAGE_APPLIED, appliedSet);
      } else if (action === "save") {
        savedSet.has(id) ? savedSet.delete(id) : savedSet.add(id);
        saveSet(STORAGE_SAVED, savedSet);
      }
      renderHeaderAndStats();
      renderCards();
    });

    document.getElementById("searchInput").addEventListener("input", (e) => {
      state.search = e.target.value;
      renderCards();
    });
    document.getElementById("locationFilter").addEventListener("change", (e) => {
      state.location = e.target.value;
      renderCards();
    });
    document.getElementById("trackingFilter").addEventListener("change", (e) => {
      state.tracking = e.target.value;
      renderCards();
    });
    document.getElementById("tierPills").addEventListener("click", (e) => {
      const pill = e.target.closest(".pill");
      if (!pill) return;
      document.querySelectorAll("#tierPills .pill").forEach(p => p.classList.remove("active"));
      pill.classList.add("active");
      state.tier = pill.dataset.tier;
      renderCards();
    });
    document.getElementById("categoryPills").addEventListener("click", (e) => {
      const pill = e.target.closest(".pill");
      if (!pill) return;
      document.querySelectorAll("#categoryPills .pill").forEach(p => p.classList.remove("active"));
      pill.classList.add("active");
      state.category = pill.dataset.cat;
      renderCards();
    });

    // Modals
    function renderModals() {
      const a = PROFILE_DATA.actor || {};
      const c = PROFILE_DATA.criteria || {};
      const rows = [
        ["演员姓名", `${a.name} (${a.gender})`],
        ["视觉年龄", `${a.playing_age}（实际 ${a.actual_age} 岁）`],
        ["外貌特征", `${a.ethnicity} · ${a.height} · ${a.hair} · ${a.eyes} eyes`],
        ["声音与声乐", `${(a.voice_styles || []).join(" / ")} · 音域 ${a.vocal_range}`],
        ["专业训练", a.training],
        ["常驻地点", a.location],
        ["地点优先级", (c.location_priority || []).join(" > ")],
        ["薪酬标准", c.pay_priority],
        ["语言与口音", c.language_accent],
        ["族裔规则", c.ethnicity_rule],
        ["技能规则", c.skills_rule]
      ];
      document.getElementById("profileContent").innerHTML = rows
        .map(([k, v]) => `<div class="kv-label">${esc(k)}</div><div>${esc(v)}</div>`)
        .join("");

      const logs = CASTING_DATA.sync_logs || [];
      document.getElementById("logsContent").innerHTML = logs.length
        ? logs.map(l => `
          <div class="log-item">
            <div class="log-item-head">
              <span>${esc(l.time_uk || l.date)}</span>
              <span>新增 ${esc(l.added)} 条 · Spotlight ${esc(l.spotlight_count)}</span>
            </div>
            <div style="color:var(--text-secondary);margin-bottom:4px;">
              扫描邮件：${esc(l.scanned_raw ?? "-")} 封（去重后 ${esc(l.scanned_unique ?? "-")} 封）
            </div>
            <div style="color:var(--text-muted);">${esc(l.excluded_summary || "")}</div>
          </div>
        `).join("")
        : `<p style="color:var(--text-muted);font-size:13.5px;">暂无同步记录。</p>`;
    }

    const openModal = (id) => document.getElementById(id).classList.add("open");
    const closeModals = () => document.querySelectorAll(".modal-backdrop").forEach(m => m.classList.remove("open"));
    document.getElementById("openProfileBtn").addEventListener("click", () => openModal("profileModal"));
    document.getElementById("openLogsBtn").addEventListener("click", () => openModal("logsModal"));
    document.querySelectorAll("[data-close-modal]").forEach(b => b.addEventListener("click", closeModals));
    document.querySelectorAll(".modal-backdrop").forEach(bg => {
      bg.addEventListener("click", (e) => { if (e.target === bg) closeModals(); });
    });

    initTheme();
    renderHeaderAndStats();
    renderCards();
    renderModals();
  </script>
</body>
</html>
"""


def main() -> None:
    castings_data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    profile_data = json.loads(PROFILE_PATH.read_text(encoding="utf-8"))

    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    (DOCS_DIR / ".nojekyll").write_text("", encoding="utf-8")

    # Escape </script> defensively when embedding JSON inside <script>
    castings_json = json.dumps(castings_data, ensure_ascii=False).replace("</", "<\\/")
    profile_json = json.dumps(profile_data, ensure_ascii=False).replace("</", "<\\/")

    html = (
        HTML_TEMPLATE
        .replace("__CASTING_DATA_JSON__", castings_json)
        .replace("__PROFILE_DATA_JSON__", profile_json)
    )
    OUT_HTML.write_text(html, encoding="utf-8")
    shutil.copyfile(DATA_PATH, OUT_JSON)
    print(f"Generated {OUT_HTML} ({len(html):,} bytes) and {OUT_JSON}")


if __name__ == "__main__":
    main()
