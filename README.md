# Casting Hub — Fred Sheng 每日选角雷达

Fred Sheng 专属的 Gmail 每日选角聚合与筛选系统，自动同步最新选角通告并发布至 GitHub Pages。

- **在线面板 (GitHub Pages)**：https://superpengtt.github.io/casting-hub/
- **更新频率**：每日 08:00 (Europe/London) 自动同步 Gmail 选角邮件并推送更新

## 目录结构

```text
casting-hub/
├── profile.json                 # 演员档案与选角筛选规则
├── data/
│   └── castings.json            # 结构化选角数据库与同步日志
├── scripts/
│   ├── fetch_emails.py          # 从 Gmail 拉取并去重近期选角邮件
│   └── generate_dashboard.py    # 生成 docs/index.html 静态面板
└── docs/
    ├── .nojekyll
    ├── index.html               # GitHub Pages 静态站点入口
    └── castings.json            # 公开选角数据快照
```

## 本地使用

```bash
# 1. 拉取并去重近 2 天 Gmail 选角邮件（不提交原始邮件到仓库）
python3 scripts/fetch_emails.py --days 2 --max 40

# 2. 更新 data/castings.json 后重新生成 GitHub Pages 静态站点
python3 scripts/generate_dashboard.py
```