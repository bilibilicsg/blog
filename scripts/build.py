#!/usr/bin/env python3
"""零依赖静态博客生成器：posts/*.md + site.json -> dist/"""
import html, json, re, shutil
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"

CSS = """
:root{--bg:#0b0c0e;--card:#14161a;--line:#24272d;--fg:#e9ebee;--muted:#9aa0a6;--accent:#ff6b35;--accent2:#ffb08a}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
body{margin:0;background:var(--bg);color:var(--fg);font:16px/1.75 -apple-system,BlinkMacSystemFont,"Segoe UI","PingFang SC","Noto Sans CJK SC",sans-serif;-webkit-font-smoothing:antialiased}
a{color:var(--accent2);text-decoration:none}a:hover{color:var(--accent)}
.wrap{max-width:860px;margin:0 auto;padding:0 20px}
header.site{position:sticky;top:0;z-index:9;background:rgba(11,12,14,.82);backdrop-filter:blur(12px);border-bottom:1px solid var(--line)}
header.site .wrap{display:flex;align-items:center;gap:18px;height:60px}
.brand{font-weight:700;font-size:17px;color:var(--fg);letter-spacing:.3px}
.brand i{color:var(--accent);font-style:normal}
header.site nav{margin-left:auto;display:flex;gap:16px;font-size:14px;color:var(--muted)}
header.site nav a{color:var(--muted)}header.site nav a:hover{color:var(--fg)}
.hero{padding:72px 0 40px}
.hero h1{font-size:clamp(30px,6vw,46px);line-height:1.2;margin:0 0 14px;letter-spacing:-.5px}
.hero h1 span{color:var(--accent)}
.hero p{color:var(--muted);font-size:17px;margin:0;max-width:38em}
.section{margin:44px 0}
.section h2{font-size:20px;margin:0 0 18px;display:flex;align-items:center;gap:10px}
.section h2::after{content:"";flex:1;height:1px;background:var(--line)}
.cards{display:grid;gap:16px}
.app{background:linear-gradient(160deg,#171a1f,#121418);border:1px solid var(--line);border-radius:18px;padding:22px;display:grid;gap:14px}
.app .top{display:flex;align-items:center;gap:12px;flex-wrap:wrap}
.app h3{margin:0;font-size:21px}
.badge{font-size:12px;padding:3px 9px;border-radius:999px;border:1px solid var(--line);color:var(--muted)}
.badge.hot{color:var(--accent);border-color:rgba(255,107,53,.4);background:rgba(255,107,53,.08)}
.app p{margin:0;color:var(--muted)}
.app ul{margin:0;padding-left:18px;color:var(--muted);font-size:14px;display:grid;gap:4px}
.btns{display:flex;gap:12px;flex-wrap:wrap;margin-top:4px}
.btn{display:inline-flex;align-items:center;gap:6px;padding:10px 18px;border-radius:12px;background:var(--accent);color:#160b05;font-weight:600;font-size:14px}
.btn:hover{background:var(--accent2);color:#160b05}
.btn.ghost{background:transparent;border:1px solid var(--line);color:var(--fg)}
.post-list{display:grid;gap:2px}
.post-item{padding:18px 0;border-bottom:1px solid var(--line)}
.post-item time{font-size:13px;color:var(--muted);font-variant-numeric:tabular-nums}
.post-item h3{margin:4px 0 6px;font-size:18px}
.post-item h3 a{color:var(--fg)}
.post-item h3 a:hover{color:var(--accent)}
.post-item p{margin:0;color:var(--muted);font-size:14px}
.tags{display:flex;gap:8px;flex-wrap:wrap;margin-top:8px}
.tag{font-size:12px;color:var(--muted);border:1px solid var(--line);padding:2px 8px;border-radius:999px}
article.post{padding:44px 0 20px}
article.post h1{font-size:clamp(26px,5vw,38px);line-height:1.25;margin:0 0 10px;letter-spacing:-.3px}
article.post .meta{color:var(--muted);font-size:14px;margin-bottom:28px}
article.post .body{font-size:17px}
article.post .body h2{font-size:24px;margin:40px 0 12px}
article.post .body h3{font-size:19px;margin:30px 0 10px}
article.post .body p{margin:0 0 18px}
article.post .body ul,article.post .body ol{padding-left:22px;margin:0 0 18px}
article.post .body li{margin:6px 0}
article.post .body blockquote{margin:24px 0;padding:2px 18px;border-left:3px solid var(--accent);color:var(--muted);background:#101216;border-radius:0 10px 10px 0}
article.post .body pre{background:#0e1013;border:1px solid var(--line);border-radius:12px;padding:16px;overflow:auto;font-size:13.5px;line-height:1.6}
article.post .body code{background:#1a1d22;padding:.15em .4em;border-radius:5px;font-size:.9em}
article.post .body pre code{background:none;padding:0}
article.post .body a{border-bottom:1px solid rgba(255,176,138,.35)}
.back{display:inline-block;margin:10px 0 30px;color:var(--muted);font-size:14px}
footer.site{border-top:1px solid var(--line);margin-top:60px;padding:26px 0 40px;color:var(--muted);font-size:13px}
footer.site .wrap{display:flex;gap:14px;flex-wrap:wrap;align-items:center}
footer.site .sp{margin-left:auto}
.empty{color:var(--muted);padding:14px 0}
@media(max-width:560px){.hero{padding:48px 0 26px}header.site nav{gap:12px}header.site nav a:first-child{display:none}}
""".strip()

def inline(text: str) -> str:
    text = html.escape(text, quote=False)
    text = re.sub(r"`([^`]+)`", r"<code>\1</code>", text)
    text = re.sub(r"!\[([^\]]*)\]\(([^)\s]+)\)", r'<img alt="\1" src="\2" style="max-width:100%;border-radius:12px">', text)
    text = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", r'<a href="\2">\1</a>', text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<em>\1</em>", text)
    text = re.sub(r"~~([^~]+)~~", r"<del>\1</del>", text)
    return text.replace("\n", "<br>")

def render_md(src: str) -> str:
    out, lines, i = [], src.split("\n"), 0
    while i < len(lines):
        line = lines[i].rstrip()
        if not line.strip():
            i += 1; continue
        if line.startswith("```"):
            lang = line[3:].strip(); i += 1; buf = []
            while i < len(lines) and not lines[i].startswith("```"):
                buf.append(lines[i]); i += 1
            i += 1
            out.append(f'<pre><code class="lang-{html.escape(lang)}">{html.escape(chr(10).join(buf))}</code></pre>'); continue
        m = re.match(r"^(#{1,4})\s+(.*)$", line)
        if m:
            lv = len(m.group(1)); out.append(f"<h{lv}>{inline(m.group(2))}</h{lv}>"); i += 1; continue
        if re.match(r"^\s*([-*_])\s*(\1\s*){2,}$", line):
            out.append("<hr>"); i += 1; continue
        if line.startswith(">"):
            buf = []
            while i < len(lines) and lines[i].startswith(">"):
                buf.append(lines[i].lstrip("> ").rstrip()); i += 1
            out.append(f"<blockquote>{render_md(chr(10).join(buf))}</blockquote>"); continue
        if re.match(r"^\s*[-*+]\s+", line):
            items = []
            while i < len(lines) and re.match(r"^\s*[-*+]\s+", lines[i]):
                items.append(f"<li>{inline(re.sub(r'^\s*[-*+]\s+', '', lines[i]))}</li>"); i += 1
            out.append(f"<ul>{''.join(items)}</ul>"); continue
        if re.match(r"^\s*\d+\.\s+", line):
            items = []
            while i < len(lines) and re.match(r"^\s*\d+\.\s+", lines[i]):
                items.append(f"<li>{inline(re.sub(r'^\s*\d+\.\s+', '', lines[i]))}</li>"); i += 1
            out.append(f"<ol>{''.join(items)}</ol>"); continue
        buf = []
        while i < len(lines) and lines[i].strip() and not re.match(r"^(#{1,4}\s|```|>|\s*[-*+]\s|\s*\d+\.\s)", lines[i]):
            buf.append(lines[i].rstrip()); i += 1
        out.append(f"<p>{inline(chr(10).join(buf))}</p>")
    return "\n".join(out)

def parse_post(path: Path) -> dict:
    raw = path.read_text(encoding="utf-8")
    meta, body = {}, raw
    m = re.match(r"^---\n(.*?)\n---\n?(.*)$", raw, re.S)
    if m:
        for ln in m.group(1).splitlines():
            if ":" in ln:
                k, v = ln.split(":", 1); meta[k.strip()] = v.strip()
        body = m.group(2)
    slug = path.stem
    slug = re.sub(r"^\d{4}-\d{2}-\d{2}-?", "", slug)
    title = meta.get("title") or slug.replace("-", " ")
    date_s = meta.get("date") or path.stem[:10]
    return {
        "slug": slug, "title": title, "date": date_s,
        "summary": meta.get("summary", ""),
        "tags": [t.strip() for t in meta.get("tags", "").split(",") if t.strip()],
        "body": render_md(body),
    }

def page(title, body, site, active=""):
    links = "".join(f'<a href="{html.escape(l["url"])}">{html.escape(l["label"])}</a>' for l in site["links"] if l["url"] not in ("atom.xml",))
    nav = f'<a href="index.html">首页</a><a href="posts.html">文章</a><a href="publish.html">发布</a><a href="{links and "atom.xml" or "atom.xml"}">RSS</a>'
    return f"""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="description" content="{html.escape(site.get('description',''))}">
<meta property="og:title" content="{html.escape(title)}"><meta property="og:site_name" content="{html.escape(site['title'])}">
<title>{html.escape(title)}</title><link rel="stylesheet" href="style.css"><link rel="alternate" type="application/atom+xml" title="RSS" href="atom.xml">
</head><body>
<header class="site"><div class="wrap"><a class="brand" href="index.html">{html.escape(site['title'])[:1]}<i>{html.escape(site['title'])[1:]}</i></a>
<nav>{nav}</nav></div></header>
{body}
<footer class="site"><div class="wrap"><span>© {date.today().year} {html.escape(site['author'])}</span><span class="sp">用 <a href="https://pages.github.com">GitHub Pages</a> 托管</span></div></footer>
</body></html>"""

def post_card(p):
    tags = "".join(f'<span class="tag">{html.escape(t)}</span>' for t in p["tags"])
    return f"""<div class="post-item"><time>{html.escape(p['date'])}</time>
<h3><a href="post/{p['slug']}.html">{html.escape(p['title'])}</a></h3>
<p>{html.escape(p['summary'])}</p>{f'<div class="tags">{tags}</div>' if tags else ''}</div>"""

def build():
    site = json.loads((ROOT / "site.json").read_text(encoding="utf-8"))
    posts = sorted([parse_post(p) for p in (ROOT / "posts").glob("*.md")], key=lambda p: p["date"], reverse=True)
    if DIST.exists(): shutil.rmtree(DIST)
    (DIST / "post").mkdir(parents=True)
    (DIST / "style.css").write_text(CSS, encoding="utf-8")

    app_cards = ""
    for a in site["apps"]:
        hl = "".join(f"<li>{html.escape(x)}</li>" for x in a.get("highlights", []))
        app_cards += f"""<div class="app"><div class="top"><h3>{html.escape(a['name'])}</h3>
<span class="badge hot">{html.escape(a.get('version',''))}</span><span class="badge">{html.escape(a.get('status',''))}</span><span class="badge">{html.escape(a.get('platform',''))}</span></div>
<p>{html.escape(a.get('tagline',''))}</p><ul>{hl}</ul>
<div class="btns"><a class="btn" href="{html.escape(a['download'])}">下载 {html.escape(a['name'])} ↓</a>
<a class="btn ghost" href="{html.escape(a.get('repo','#'))}">源码</a><a class="btn ghost" href="publish.html">发布说明</a></div></div>"""

    hero = f"""<section class="hero wrap"><h1>{html.escape(site['tagline']).replace('App', '<span>App</span>')}</h1>
<p>{html.escape(site.get('description',''))}</p></section>"""
    latest = "".join(post_card(p) for p in posts[:5]) or '<p class="empty">还没有文章。</p>'
    index_body = f"""{hero}<main class="wrap">
<section class="section"><h2>应用</h2><div class="cards">{app_cards}</div></section>
<section class="section"><h2>最新文章</h2><div class="post-list">{latest}</div>
{f'<p style="margin-top:14px"><a href="posts.html">全部文章 →</a></p>' if len(posts)>5 else ''}</section>
</main>"""
    (DIST / "index.html").write_text(page(site["title"], index_body, site), encoding="utf-8")

    all_cards = "".join(post_card(p) for p in posts) or '<p class="empty">还没有文章。</p>'
    (DIST / "posts.html").write_text(page(f"文章 · {site['title']}", f'<main class="wrap"><section class="section"><h2>全部文章</h2><div class="post-list">{all_cards}</div></section></main>', site), encoding="utf-8")

    for p in posts:
        tags = "".join(f'<span class="tag">{html.escape(t)}</span>' for t in p["tags"])
        body = f"""<main class="wrap"><article class="post"><a class="back" href="../posts.html">← 返回文章</a>
<h1>{html.escape(p['title'])}</h1><div class="meta">发布于 {html.escape(p['date'])}{f' · {tags}' if tags else ''}</div>
<div class="body">{p['body']}</div></article></main>"""
        (DIST / "post" / f"{p['slug']}.html").write_text(page(f"{p['title']} · {site['title']}", body, site), encoding="utf-8")

    publish_body = """<main class="wrap"><article class="post"><a class="back" href="index.html">← 首页</a>
<h1>发布文章</h1><div class="meta">手机也能发，不用电脑。</div>
<div class="body">
<p>这个站点是纯静态的，文章发布后由 GitHub Actions 自动构建上线（约 1 分钟）。</p>
<h2>方式一：表单发布（推荐手机用）</h2>
<p>打开 <a href="https://github.com/bilibilicsg/blog/actions/workflows/publish.yml">「发布文章」工作流</a> → 点 <strong>Run workflow</strong> → 填标题、摘要、正文（Markdown）、标签 → 运行。稍等一分钟刷新首页即可看到。</p>
<h2>方式二：直接写 Markdown</h2>
<p>在仓库 <code>posts/</code> 下新建 <code>YYYY-MM-DD-短名.md</code>，开头写元信息：</p>
<pre><code>---
title: 标题
date: 2026-12-05
summary: 一句话摘要
tags: 发布,漫库
---
正文（Markdown）</code></pre>
<h2>发布 App 新版本</h2>
<p>改 <code>site.json</code> 里对应应用的 <code>version</code>；下载按钮默认指向 GitHub Releases 的 latest，发新 Release 就会自动指向新包，不需要改链接。</p>
</div></article></main>"""
    (DIST / "publish.html").write_text(page(f"发布 · {site['title']}", publish_body, site), encoding="utf-8")

    entries = "".join(f"""<entry><title>{html.escape(p['title'])}</title>
<id>https://bilibilicsg.github.io/blog/post/{p['slug']}.html</id>
<link href="https://bilibilicsg.github.io/blog/post/{p['slug']}.html"/>
<updated>{p['date']}T00:00:00+08:00</updated><summary>{html.escape(p['summary'])}</summary>
<content type="html">{html.escape(p['body'])}</content></entry>""" for p in posts)
    atom = f"""<?xml version="1.0" encoding="utf-8"?><feed xmlns="http://www.w3.org/2005/Atom">
<title>{html.escape(site['title'])}</title><link href="https://bilibilicsg.github.io/blog/atom.xml" rel="self"/>
<updated>{posts[0]['date'] if posts else date.today().isoformat()}T00:00:00+08:00</updated><id>https://bilibilicsg.github.io/blog/</id>
{entries}</feed>"""
    (DIST / "atom.xml").write_text(atom, encoding="utf-8")
    (DIST / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
        + "".join(f"<url><loc>https://bilibilicsg.github.io/blog/{u}</loc></url>" for u in ["", "posts.html", "publish.html"] + [f"post/{p['slug']}.html" for p in posts])
        + "</urlset>", encoding="utf-8")
    (DIST / ".nojekyll").write_text("", encoding="utf-8")
    print(f"built {len(posts)} posts -> {DIST}")

if __name__ == "__main__":
    build()
