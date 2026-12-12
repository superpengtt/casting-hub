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
      --prep-bg: #eef2ff;
      --prep-text: #3730a3;
      --prep-border: #c7d2fe;
      --urgent-bg: #fef2f2;
      --urgent-text: #b91c1c;
      --urgent-border: #fecaca;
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
      --prep-bg: rgba(129, 140, 248, 0.18);
      --prep-text: #a5b4fc;
      --prep-border: rgba(129, 140, 248, 0.38);
      --urgent-bg: rgba(239, 68, 68, 0.18);
      --urgent-text: #fca5a5;
      --urgent-border: rgba(239, 68, 68, 0.38);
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
      padding: 28px 20px 80px;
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
      cursor: pointer;
      transition: border-color 0.15s ease, transform 0.15s ease;
    }
    .stat-card:hover {
      border-color: var(--border-strong);
      transform: translateY(-1px);
    }
    .stat-label { font-size: 12px; color: var(--text-muted); font-weight: 500; }
    .stat-value { font-size: 26px; font-weight: 700; letter-spacing: -0.02em; margin-top: 4px; }
    .stat-sub { font-size: 12px; color: var(--text-muted); margin-top: 2px; }

    /* Workflow Status Tabs */
    .workflow-tabs {
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
      margin-bottom: 16px;
      padding: 6px;
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      box-shadow: var(--shadow-sm);
    }
    .workflow-tab {
      display: inline-flex;
      align-items: center;
      gap: 7px;
      padding: 9px 14px;
      border-radius: 10px;
      border: 1px solid transparent;
      background: transparent;
      color: var(--text-secondary);
      font-size: 13.5px;
      font-weight: 500;
      cursor: pointer;
      transition: all 0.15s ease;
    }
    .workflow-tab:hover {
      background: var(--surface-subtle);
      color: var(--text);
    }
    .workflow-tab.active {
      background: var(--accent);
      color: #fff;
      font-weight: 600;
    }
    [data-theme="dark"] .workflow-tab.active {
      color: #0b1220;
    }
    .tab-count {
      display: inline-flex;
      align-items: center;
      justify-content: center;
      min-width: 20px;
      height: 20px;
      padding: 0 6px;
      border-radius: 999px;
      font-size: 11.5px;
      font-weight: 600;
      background: var(--surface-subtle);
      color: var(--text-secondary);
    }
    .workflow-tab.active .tab-count {
      background: rgba(255, 255, 255, 0.22);
      color: inherit;
    }

    /* Filter Bar */
    .filter-panel {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      padding: 16px;
      margin-bottom: 20px;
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
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 8px;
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
    .card.status-preparing {
      border-left: 4px solid #4f46e5;
    }
    .card.status-applied {
      border-left: 4px solid #10b981;
    }
    .card.status-skipped {
      opacity: 0.72;
    }

    .card-top-row {
      display: flex;
      justify-content: space-between;
      align-items: flex-start;
      gap: 8px;
      flex-wrap: wrap;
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
    .badge-preparing { background: var(--prep-bg); color: var(--prep-text); border-color: var(--prep-border); }
    .badge-applied { background: var(--high-bg); color: var(--high-text); border-color: var(--high-border); }
    .badge-skipped { background: var(--con-bg); color: var(--con-text); }

    /* Deadline Pill */
    .deadline-pill {
      display: inline-flex;
      align-items: center;
      gap: 5px;
      padding: 4px 10px;
      border-radius: 8px;
      font-size: 12px;
      font-weight: 600;
      border: 1px solid var(--border);
      background: var(--surface-subtle);
      color: var(--text-secondary);
      white-space: nowrap;
    }
    .deadline-urgent {
      background: var(--urgent-bg);
      color: var(--urgent-text);
      border-color: var(--urgent-border);
    }
    .deadline-soon {
      background: var(--rec-bg);
      color: var(--rec-text);
      border-color: var(--rec-border);
    }
    .deadline-passed {
      background: var(--con-bg);
      color: var(--text-muted);
      text-decoration: line-through;
    }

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
      gap: 10px 14px;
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

    /* Per-card Workflow Bar */
    .workflow-bar {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
      padding-top: 12px;
      border-top: 1px solid var(--border);
      flex-wrap: wrap;
    }
    .status-select {
      padding: 6px 10px;
      border-radius: 8px;
      border: 1px solid var(--border-strong);
      background: var(--bg);
      color: var(--text);
      font-size: 12.5px;
      font-weight: 600;
      cursor: pointer;
    }
    .status-select.st-preparing {
      background: var(--prep-bg);
      color: var(--prep-text);
      border-color: var(--prep-border);
    }
    .status-select.st-applied {
      background: var(--high-bg);
      color: var(--high-text);
      border-color: var(--high-border);
    }
    .status-select.st-skipped {
      background: var(--con-bg);
      color: var(--text-muted);
    }

    .card-actions-group {
      display: flex;
      align-items: center;
      gap: 6px;
      flex-wrap: wrap;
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

    .empty-state {
      grid-column: 1 / -1;
      text-align: center;
      padding: 48px 20px;
      background: var(--surface);
      border: 1px dashed var(--border-strong);
      border-radius: var(--radius);
      color: var(--text-muted);
    }

    /* Toast */
    .toast {
      position: fixed;
      bottom: 24px;
      left: 50%;
      transform: translateX(-50%) translateY(20px);
      background: #18181b;
      color: #f4f4f5;
      padding: 10px 16px;
      border-radius: 12px;
      box-shadow: 0 10px 30px rgba(0, 0, 0, 0.28);
      display: flex;
      align-items: center;
      gap: 12px;
      font-size: 13.5px;
      opacity: 0;
      pointer-events: none;
      transition: all 0.2s ease;
      z-index: 60;
    }
    .toast.show {
      opacity: 1;
      pointer-events: auto;
      transform: translateX(-50%) translateY(0);
    }
    .toast-undo {
      background: transparent;
      border: 1px solid rgba(255, 255, 255, 0.28);
      color: #93c5fd;
      padding: 3px 10px;
      border-radius: 6px;
      font-size: 12.5px;
      font-weight: 600;
      cursor: pointer;
    }
    .toast-undo:hover { background: rgba(255, 255, 255, 0.1); }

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
      .container { padding: 18px 14px 64px; }
      .spotlight-banner { padding: 16px; }
      .workflow-tab { padding: 7px 11px; font-size: 12.5px; }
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
      <div class="stat-card" data-jump-tab="todo">
        <div class="stat-label">待处理（未投递）</div>
        <div class="stat-value" id="statTodo">0</div>
        <div class="stat-sub" id="statHighTodo">其中高匹配 0 条</div>
      </div>
      <div class="stat-card" data-jump-tab="preparing">
        <div class="stat-label">🎬 准备试镜 / 投递中</div>
        <div class="stat-value" id="statPreparing" style="color: var(--prep-text);">0</div>
        <div class="stat-sub">录 Self-Tape / 草稿中</div>
      </div>
      <div class="stat-card" data-jump-tab="applied">
        <div class="stat-label">✓ 已完成投递</div>
        <div class="stat-value" id="statApplied" style="color: var(--high-text);">0</div>
        <div class="stat-sub" id="statSaved">已收藏 0 条</div>
      </div>
      <div class="stat-card" data-jump-tab="urgent">
        <div class="stat-label">⏰ 3 天内截止</div>
        <div class="stat-value" id="statUrgent" style="color: var(--urgent-text);">0</div>
        <div class="stat-sub">未投递或准备中紧迫项</div>
      </div>
    </section>

    <!-- Workflow Status Tabs -->
    <nav class="workflow-tabs" id="workflowTabs" aria-label="投递状态分组">
      <button class="workflow-tab active" data-tab="todo" type="button">未投递 <span class="tab-count" id="countTodo">0</span></button>
      <button class="workflow-tab" data-tab="preparing" type="button">🎬 准备试镜 / 投递中 <span class="tab-count" id="countPreparing">0</span></button>
      <button class="workflow-tab" data-tab="applied" type="button">✓ 已完成投递 <span class="tab-count" id="countApplied">0</span></button>
      <button class="workflow-tab" data-tab="saved" type="button">★ 已收藏 <span class="tab-count" id="countSaved">0</span></button>
      <button class="workflow-tab" data-tab="skipped" type="button">暂不投递 <span class="tab-count" id="countSkipped">0</span></button>
      <button class="workflow-tab" data-tab="all" type="button">全部有效 <span class="tab-count" id="countAll">0</span></button>
      <button class="workflow-tab" data-tab="expired" type="button">已过期 <span class="tab-count" id="countExpired">0</span></button>
    </nav>

    <section class="filter-panel">
      <div class="filter-row">
        <input type="search" id="searchInput" class="search-input" placeholder="搜索项目名、角色、地点、标签或简介…" />
        <select id="locationFilter" class="select-control" aria-label="地点筛选">
          <option value="all">全部地点</option>
          <option value="London">仅看 London</option>
          <option value="UK">UK（含伦敦）</option>
          <option value="Europe">Europe</option>
        </select>
        <select id="sortOrder" class="select-control" aria-label="排序方式">
          <option value="deadline_asc">按截止日期（最紧迫优先）</option>
          <option value="default">按匹配度优先</option>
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
      <span>提示：切换状态后项目会自动归入对应分组，所有状态保存在本地浏览器</span>
    </div>

    <main class="cards-grid" id="cardsGrid"></main>

    <footer>
      Casting Hub · Hosted on GitHub Pages (<code>superpengtt/casting-hub</code>) · Powered by Gmail Daily Sync
    </footer>
  </div>

  <!-- Toast with Undo -->
  <div class="toast" id="toast" role="status" aria-live="polite">
    <span id="toastText"></span>
    <button class="toast-undo" id="toastUndoBtn" type="button" style="display:none;">撤销</button>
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

    const STORAGE_APPLIED_OLD = "casting_hub_applied_v1";
    const STORAGE_STATUS = "casting_hub_status_v2";
    const STORAGE_SAVED = "casting_hub_saved_v1";
    const STORAGE_THEME = "casting_hub_theme_v1";

    const STATUS_LABELS = {
      todo: "未投递",
      preparing: "🎬 准备试镜 / 投递中",
      applied: "✓ 已完成投递",
      skipped: "暂不投递"
    };

    function loadStatusMap() {
      let map = {};
      try { map = JSON.parse(localStorage.getItem(STORAGE_STATUS) || "{}"); } catch { map = {}; }
      // One-time migration from v1 appliedSet
      try {
        const oldApplied = JSON.parse(localStorage.getItem(STORAGE_APPLIED_OLD) || "[]");
        if (Array.isArray(oldApplied) && oldApplied.length) {
          let migrated = false;
          for (const id of oldApplied) {
            if (!map[id]) { map[id] = "applied"; migrated = true; }
          }
          if (migrated) localStorage.setItem(STORAGE_STATUS, JSON.stringify(map));
        }
      } catch {}
      return map;
    }

    function saveStatusMap(map) {
      try { localStorage.setItem(STORAGE_STATUS, JSON.stringify(map)); } catch {}
    }

    function loadSet(key) {
      try { return new Set(JSON.parse(localStorage.getItem(key) || "[]")); }
      catch { return new Set(); }
    }
    function saveSet(key, set) {
      try { localStorage.setItem(key, JSON.stringify([...set])); } catch {}
    }

    const statusMap = loadStatusMap();
    const savedSet = loadSet(STORAGE_SAVED);

    const getUserStatus = (id) => statusMap[id] || "todo";

    const state = {
      tab: "todo",
      search: "",
      tier: "all",
      category: "all",
      location: "all",
      sort: "deadline_asc",
      urgentOnly: false
    };

    const esc = (s) => String(s ?? "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");

    function getDaysLeft(deadlineStr) {
      if (!deadlineStr) return null;
      const m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(deadlineStr.trim());
      if (!m) return null;
      const now = new Date();
      const todayUtc = Date.UTC(now.getFullYear(), now.getMonth(), now.getDate());
      const targetUtc = Date.UTC(Number(m[1]), Number(m[2]) - 1, Number(m[3]));
      return Math.round((targetUtc - todayUtc) / 86400000);
    }

    function isCastingExpired(item) {
      if (item.status === "expired") return true;
      const days = getDaysLeft(item.deadline);
      return days !== null && days < 0;
    }

    function renderDeadlinePill(deadlineStr) {
      if (!deadlineStr) {
        return `<span class="deadline-pill">⏰ 截止时间见原页</span>`;
      }
      const days = getDaysLeft(deadlineStr);
      if (days === null) {
        return `<span class="deadline-pill">⏰ 截止 ${esc(deadlineStr)}</span>`;
      }
      if (days < 0) {
        return `<span class="deadline-pill deadline-passed">⏰ 已截止 (${esc(deadlineStr)})</span>`;
      }
      if (days === 0) {
        return `<span class="deadline-pill deadline-urgent">🔥 今天截止 (${esc(deadlineStr)})</span>`;
      }
      if (days <= 3) {
        return `<span class="deadline-pill deadline-urgent">⏰ 截止 ${esc(deadlineStr)} · 剩 ${days} 天</span>`;
      }
      if (days <= 7) {
        return `<span class="deadline-pill deadline-soon">⏰ 截止 ${esc(deadlineStr)} · 剩 ${days} 天</span>`;
      }
      return `<span class="deadline-pill">⏰ 截止 ${esc(deadlineStr)} · 剩 ${days} 天</span>`;
    }

    let toastTimer = null;
    let lastUndo = null;
    function showToast(msg, undoFn = null) {
      const el = document.getElementById("toast");
      const textEl = document.getElementById("toastText");
      const undoBtn = document.getElementById("toastUndoBtn");
      textEl.textContent = msg;
      lastUndo = undoFn;
      undoBtn.style.display = undoFn ? "inline-block" : "none";
      el.classList.add("show");
      if (toastTimer) clearTimeout(toastTimer);
      toastTimer = setTimeout(() => {
        el.classList.remove("show");
        lastUndo = null;
      }, 3600);
    }
    document.getElementById("toastUndoBtn").addEventListener("click", () => {
      if (lastUndo) {
        lastUndo();
        lastUndo = null;
        document.getElementById("toast").classList.remove("show");
      }
    });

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

      const all = CASTING_DATA.castings || [];
      const active = all.filter(c => !isCastingExpired(c));
      const expired = all.filter(c => isCastingExpired(c));

      const todoList = active.filter(c => getUserStatus(c.id) === "todo");
      const prepList = active.filter(c => getUserStatus(c.id) === "preparing");
      const appliedList = active.filter(c => getUserStatus(c.id) === "applied");
      const skippedList = active.filter(c => getUserStatus(c.id) === "skipped");
      const savedList = active.filter(c => savedSet.has(c.id));
      const urgentList = active.filter(c => {
        const st = getUserStatus(c.id);
        if (st !== "todo" && st !== "preparing") return false;
        const d = getDaysLeft(c.deadline);
        return d !== null && d >= 0 && d <= 3;
      });

      document.getElementById("statTodo").textContent = todoList.length;
      document.getElementById("statHighTodo").textContent = `其中高匹配 ${todoList.filter(c => c.tier === "high").length} 条`;
      document.getElementById("statPreparing").textContent = prepList.length;
      document.getElementById("statApplied").textContent = appliedList.length;
      document.getElementById("statSaved").textContent = `已收藏 ${savedList.length} 条`;
      document.getElementById("statUrgent").textContent = urgentList.length;

      document.getElementById("countTodo").textContent = todoList.length;
      document.getElementById("countPreparing").textContent = prepList.length;
      document.getElementById("countApplied").textContent = appliedList.length;
      document.getElementById("countSaved").textContent = savedList.length;
      document.getElementById("countSkipped").textContent = skippedList.length;
      document.getElementById("countAll").textContent = active.length;
      document.getElementById("countExpired").textContent = expired.length;
    }

    function setActiveTab(tabName, urgentOnly = false) {
      state.tab = tabName;
      state.urgentOnly = urgentOnly;
      document.querySelectorAll("#workflowTabs .workflow-tab").forEach(btn => {
        btn.classList.toggle("active", btn.dataset.tab === tabName);
      });
      renderCards();
    }

    function filterCastings() {
      const q = state.search.trim().toLowerCase();
      const filtered = (CASTING_DATA.castings || []).filter(item => {
        const expired = isCastingExpired(item);
        const st = getUserStatus(item.id);

        if (state.tab === "expired") {
          if (!expired) return false;
        } else {
          if (expired) return false;
          if (state.tab === "todo" && st !== "todo") return false;
          if (state.tab === "preparing" && st !== "preparing") return false;
          if (state.tab === "applied" && st !== "applied") return false;
          if (state.tab === "skipped" && st !== "skipped") return false;
          if (state.tab === "saved" && !savedSet.has(item.id)) return false;
        }

        if (state.urgentOnly) {
          if (st !== "todo" && st !== "preparing") return false;
          const d = getDaysLeft(item.deadline);
          if (d === null || d < 0 || d > 3) return false;
        }

        if (state.tier !== "all" && item.tier !== state.tier) return false;
        if (state.category !== "all" && item.category !== state.category) return false;

        if (state.location === "London" && item.location_tier !== "London") return false;
        if (state.location === "UK" && !["London", "UK"].includes(item.location_tier)) return false;
        if (state.location === "Europe" && item.location_tier !== "Europe") return false;

        if (q) {
          const hay = [
            item.title, item.role, item.category, item.location,
            item.pay, item.deadline, item.match_reason, item.summary, ...(item.tags || [])
          ].join(" ").toLowerCase();
          if (!hay.includes(q)) return false;
        }
        return true;
      });

      if (state.sort === "deadline_asc") {
        filtered.sort((a, b) => {
          const da = getDaysLeft(a.deadline);
          const db = getDaysLeft(b.deadline);
          const va = da === null ? 9999 : da;
          const vb = db === null ? 9999 : db;
          if (va !== vb) return va - vb;
          const rank = { high: 0, recommended: 1, consider: 2 };
          return (rank[a.tier] ?? 9) - (rank[b.tier] ?? 9);
        });
      }
      return filtered;
    }

    function renderCards() {
      const items = filterCastings();
      const grid = document.getElementById("cardsGrid");
      const tabNames = {
        todo: "未投递",
        preparing: "准备试镜 / 投递中",
        applied: "已完成投递",
        saved: "已收藏",
        skipped: "暂不投递",
        all: "全部有效",
        expired: "已过期"
      };
      const extraLabel = state.urgentOnly ? " · 仅看 3 天内截止" : "";
      document.getElementById("resultsCount").textContent =
        `当前分组「${tabNames[state.tab] || state.tab}${extraLabel}」：显示 ${items.length} 个角色`;

      if (!items.length) {
        const emptyHints = {
          todo: "太棒了！当前筛选条件下「未投递」列表已清空。",
          preparing: "暂无正在准备试镜视频或投递中的项目。可以在卡片下方将状态切换为「🎬 准备试镜 / 投递中」。",
          applied: "还没有标记为「已完成投递」的项目。",
          saved: "还没有收藏任何项目，点击卡片上的「☆」即可收藏。",
          skipped: "暂无「暂不投递」的项目。",
          expired: "暂无已过期的选角通告。"
        };
        grid.innerHTML = `<div class="empty-state">${emptyHints[state.tab] || "当前筛选条件下暂无匹配的选角通告。"}</div>`;
        return;
      }

      grid.innerHTML = items.map(item => {
        const st = getUserStatus(item.id);
        const isSaved = savedSet.has(item.id);
        const tierClass = item.tier === "high" ? "badge-high" : item.tier === "recommended" ? "badge-recommended" : "badge-consider";
        const tagsHtml = (item.tags || []).map(t => `<span class="tag">${esc(t)}</span>`).join("");

        let statusBadge = "";
        if (st === "preparing") statusBadge = `<span class="badge badge-preparing">🎬 准备试镜中</span>`;
        else if (st === "applied") statusBadge = `<span class="badge badge-applied">✓ 已完成投递</span>`;
        else if (st === "skipped") statusBadge = `<span class="badge badge-skipped">暂不投递</span>`;

        return `
          <article class="card status-${esc(st)}">
            <div class="card-top-row">
              <div class="card-badges">
                <span class="badge ${tierClass}">${esc(item.tier_label || item.tier)}</span>
                ${item.status === "new" ? `<span class="badge badge-new">NEW</span>` : ""}
                ${item.pay_type === "paid" ? `<span class="badge badge-paid">有偿</span>` : ""}
                ${statusBadge}
              </div>
              ${renderDeadlinePill(item.deadline)}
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
            <div class="workflow-bar">
              <div class="card-actions-group">
                <select class="status-select st-${esc(st)}" data-status-select data-id="${esc(item.id)}" aria-label="切换项目状态">
                  <option value="todo" ${st === "todo" ? "selected" : ""}>○ 未投递</option>
                  <option value="preparing" ${st === "preparing" ? "selected" : ""}>🎬 准备试镜 / 投递中</option>
                  <option value="applied" ${st === "applied" ? "selected" : ""}>✓ 已完成投递</option>
                  <option value="skipped" ${st === "skipped" ? "selected" : ""}>✕ 暂不投递</option>
                </select>
                <button class="btn btn-sm ${isSaved ? "btn-saved" : ""}" data-action="save" data-id="${esc(item.id)}" type="button" title="收藏">
                  ${isSaved ? "★" : "☆"}
                </button>
              </div>
              <div class="card-actions-group">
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

    document.getElementById("workflowTabs").addEventListener("click", (e) => {
      const btn = e.target.closest("button[data-tab]");
      if (!btn) return;
      setActiveTab(btn.dataset.tab, false);
    });

    document.querySelectorAll(".stat-card[data-jump-tab]").forEach(card => {
      card.addEventListener("click", () => {
        const target = card.dataset.jumpTab;
        if (target === "urgent") {
          setActiveTab("all", true);
        } else {
          setActiveTab(target, false);
        }
      });
    });

    document.getElementById("cardsGrid").addEventListener("change", (e) => {
      const sel = e.target.closest("select[data-status-select]");
      if (!sel) return;
      const id = sel.dataset.id;
      const prevStatus = getUserStatus(id);
      const nextStatus = sel.value;
      if (nextStatus === "todo") delete statusMap[id];
      else statusMap[id] = nextStatus;
      saveStatusMap(statusMap);
      renderHeaderAndStats();
      renderCards();
      showToast(`状态已更新为「${STATUS_LABELS[nextStatus]}」`, () => {
        if (prevStatus === "todo") delete statusMap[id];
        else statusMap[id] = prevStatus;
        saveStatusMap(statusMap);
        renderHeaderAndStats();
        renderCards();
      });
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
      if (action === "save") {
        savedSet.has(id) ? savedSet.delete(id) : savedSet.add(id);
        saveSet(STORAGE_SAVED, savedSet);
        renderHeaderAndStats();
        renderCards();
      }
    });

    document.getElementById("searchInput").addEventListener("input", (e) => {
      state.search = e.target.value;
      renderCards();
    });
    document.getElementById("locationFilter").addEventListener("change", (e) => {
      state.location = e.target.value;
      renderCards();
    });
    document.getElementById("sortOrder").addEventListener("change", (e) => {
      state.sort = e.target.value;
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
