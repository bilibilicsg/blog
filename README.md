# 博客与发布站

纯静态站点，GitHub Pages 托管。文章是 `posts/*.md`，App 列表在 `site.json`。

## 发布文章

方式一（手机）：GitHub → Actions → **发布文章** → Run workflow，填标题/摘要/正文/标签。
方式二：直接新建 `posts/YYYY-MM-DD-英文短名.md`，开头写：

```
---
title: 标题
date: 2026-12-05
summary: 一句话摘要
tags: 发布,漫库
---
正文 Markdown
```

## 发布 App 新版本

改 `site.json` 里对应 app 的 `version` 和 `download`（默认指向 releases/latest 不用改），提交即可。

## 本地预览

```
python3 scripts/build.py
cd dist && python3 -m http.server 8000
```
