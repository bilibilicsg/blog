# 厨神根的个人主页

玻璃拟态（Glassmorphism）风格纯静态站点，GitHub Pages 托管，零依赖构建。

- 首页：个人卡片、打字机签名、文章、应用、关于
- 文章：`posts/*.md`（Markdown）
- 背景：CSS 渐变 / 图片 / 视频，可配漂浮弹幕文字
- 音乐：右下角播放器，自动播放（被浏览器拦截时点提示）
- 主题：深色 / 浅色切换，强调色可配

## 改外观（site.json）

| 字段 | 作用 |
| --- | --- |
| `title` / `tagline` / `avatar` / `location` / `since` | 首页个人信息 |
| `theme.accent` / `accent2` / `default` | 主题色与默认深浅色 |
| `background.gradient` | CSS 渐变背景，直接写 linear-gradient(...) |
| `background.image` | 背景图路径/URL（如 `assets/bg.jpg`），`imageOpacity` 透明度、`blur` 模糊 |
| `background.video` | 视频背景路径/URL（自动静音循环） |
| `background.danmaku` | 背景漂浮的文字数组 |
| `music.playlist` | `[{title, artist, src}]`，音频放 `assets/music/`；`autoplay`/`volume`/`loop` |
| `about` | 关于我，空行分段 |
| `apps` | 应用卡片（version/download/repo/highlights） |

## 写文章

Actions → 「部署博客」→ Run workflow，填标题/摘要/正文/标签；或直接新建 `posts/YYYY-MM-DD-短名.md`：

```
---
title: 标题
date: 2026-12-05
summary: 一句话摘要
tags: 随笔,开发
---
正文 Markdown
```

## 本地预览

```
python3 scripts/build.py && cd dist && python3 -m http.server 8000
```
