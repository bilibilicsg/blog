#!/usr/bin/env python3
"""厨神根的个人主页生成器：posts/*.md + site.json -> dist/"""
import html, json, re, shutil
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
SITE = json.loads((ROOT / "site.json").read_text(encoding="utf-8"))
ACCENT = SITE["theme"].get("accent", "#ff7a45")
ACCENT2 = SITE["theme"].get("accent2", "#ffb86b")
DEFAULT_THEME = SITE["theme"].get("default", "dark")

def inline(text):
    t = html.escape(text, quote=False)
    t = re.sub(r"`([^`]+)`", r"<code>\1</code>", t)
    t = re.sub(r"!\[([^\]]*)\]\(([^)\s]+)\)", r'<img alt="\1" src="\2" loading="lazy">', t)
    t = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", r'<a href="\2" target="_blank" rel="noopener">\1</a>', t)
    t = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<em>\1</em>", t)
    return t.replace("\n", "<br>")

def render_md(src):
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
            out.append('<pre><code>%s</code></pre>' % html.escape("\n".join(buf))); continue
        m = re.match(r"^(#{1,4})\s+(.*)$", line)
        if m:
            lv = len(m.group(1)); out.append("<h%d>%s</h%d>" % (lv, inline(m.group(2)), lv)); i += 1; continue
        if re.match(r"^\s*([-*_])\s*(\1\s*){2,}$", line):
            out.append("<hr>"); i += 1; continue
        if line.startswith(">"):
            buf = []
            while i < len(lines) and lines[i].startswith(">"):
                buf.append(lines[i].lstrip("> ").rstrip()); i += 1
            out.append("<blockquote>%s</blockquote>" % render_md("\n".join(buf))); continue
        if re.match(r"^\s*[-*+]\s+", line):
            items = []
            while i < len(lines) and re.match(r"^\s*[-*+]\s+", lines[i]):
                items.append("<li>%s</li>" % inline(re.sub(r"^\s*[-*+]\s+", "", lines[i]))); i += 1
            out.append("<ul>%s</ul>" % "".join(items)); continue
        if re.match(r"^\s*\d+\.\s+", line):
            items = []
            while i < len(lines) and re.match(r"^\s*\d+\.\s+", lines[i]):
                items.append("<li>%s</li>" % inline(re.sub(r"^\s*\d+\.\s+", "", lines[i]))); i += 1
            out.append("<ol>%s</ol>" % "".join(items)); continue
        buf = []
        while i < len(lines) and lines[i].strip() and not re.match(r"^(#{1,4}\s|```|>|\s*[-*+]\s|\s*\d+\.\s)", lines[i]):
            buf.append(lines[i].rstrip()); i += 1
        out.append("<p>%s</p>" % inline("\n".join(buf)))
    return "\n".join(out)

def parse_post(path):
    raw = path.read_text(encoding="utf-8")
    meta, body = {}, raw
    m = re.match(r"^---\n(.*?)\n---\n?(.*)$", raw, re.S)
    if m:
        for ln in m.group(1).splitlines():
            if ":" in ln:
                k, v = ln.split(":", 1); meta[k.strip()] = v.strip()
        body = m.group(2)
    slug = re.sub(r"^\d{4}-\d{2}-\d{2}-?", "", path.stem)
    return {
        "slug": slug, "title": meta.get("title") or slug.replace("-", " "),
        "date": meta.get("date") or path.stem[:10],
        "summary": meta.get("summary", ""),
        "tags": [t.strip() for t in meta.get("tags", "").split(",") if t.strip()],
        "body": render_md(body),
    }

CSS = """
:root{--accent:__ACCENT__;--accent2:__ACCENT2__;--bg:#0d0b14;--fg:#f2eef7;--muted:#a79fb6;
--glass:rgba(255,255,255,.065);--glass2:rgba(255,255,255,.1);--line:rgba(255,255,255,.12);
--shadow:0 20px 60px rgba(0,0,0,.35)}
html[data-theme=light]{--bg:#f4f1f8;--fg:#1d1a26;--muted:#6b6478;--glass:rgba(255,255,255,.62);
--glass2:rgba(255,255,255,.78);--line:rgba(20,10,40,.1);--shadow:0 20px 50px rgba(60,40,90,.15)}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
body{margin:0;background:var(--bg);color:var(--fg);font:16px/1.75 -apple-system,BlinkMacSystemFont,"Segoe UI","PingFang SC","Noto Sans CJK SC",sans-serif;overflow-x:hidden}
a{color:var(--accent2);text-decoration:none}a:hover{color:var(--accent)}
.bg{position:fixed;inset:0;z-index:-2;overflow:hidden;background:var(--bg)}
.bg .img{position:absolute;inset:0;background-position:center;background-size:cover;opacity:__BGOPACITY__;filter:blur(__BGBLUR__px) saturate(1.1)}
.bg .grad{position:absolute;inset:0;background:__GRADIENT__;transition:background .4s}
.bg video{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;opacity:.45}
.bg .veil{position:absolute;inset:0;background:linear-gradient(180deg,rgba(8,6,14,.55),rgba(8,6,14,.25) 40%,var(--bg) 96%)}
html[data-theme=light] .bg .veil{background:linear-gradient(180deg,rgba(255,255,255,.5),rgba(255,255,255,.2) 40%,var(--bg) 96%)}
.blob{position:absolute;border-radius:50%;filter:blur(70px);opacity:.5;animation:float 18s ease-in-out infinite}
.b1{width:420px;height:420px;background:#ff7a45;top:-120px;left:-80px}
.b2{width:380px;height:380px;background:#8a5cf6;top:20%;right:-120px;animation-delay:-6s}
.b3{width:320px;height:320px;background:#ff4f81;bottom:-100px;left:30%;animation-delay:-12s}
@keyframes float{0%,100%{transform:translate3d(0,0,0) scale(1)}50%{transform:translate3d(30px,-40px,0) scale(1.12)}}
.danmaku{position:fixed;inset:0;z-index:-1;pointer-events:none;overflow:hidden}
.danmaku span{position:absolute;white-space:nowrap;font-size:13px;color:rgba(255,255,255,.22);animation:drift linear infinite}
html[data-theme=light] .danmaku span{color:rgba(40,20,70,.18)}
@keyframes drift{from{transform:translateX(100vw)}to{transform:translateX(-110%)}}
.wrap{max-width:1080px;margin:0 auto;padding:0 22px}
.glass{background:var(--glass);border:1px solid var(--line);border-radius:20px;backdrop-filter:blur(18px) saturate(1.2);-webkit-backdrop-filter:blur(18px) saturate(1.2);box-shadow:var(--shadow)}
header.nav{position:sticky;top:14px;z-index:20;margin:14px auto 0}
header.nav .bar{display:flex;align-items:center;gap:12px;padding:10px 14px;border-radius:18px;max-width:1040px;margin:0 auto}
header.nav img{width:34px;height:34px;border-radius:50%;border:1px solid var(--line)}
header.nav .name{font-weight:700;letter-spacing:.5px}
header.nav nav{margin-left:auto;display:flex;gap:6px;flex-wrap:wrap}
header.nav nav a{padding:7px 13px;border-radius:11px;color:var(--muted);font-size:14px;transition:.2s}
header.nav nav a:hover,header.nav nav a.on{background:var(--glass2);color:var(--fg)}
.iconbtn{width:36px;height:36px;border-radius:11px;border:1px solid var(--line);background:var(--glass2);color:var(--fg);cursor:pointer;font-size:15px;display:grid;place-items:center}
.hero{padding:64px 0 8px;display:grid;grid-template-columns:1.25fr .75fr;gap:22px;align-items:stretch}
.profile{padding:28px;display:flex;gap:22px;align-items:center;position:relative;overflow:hidden}
.profile::after{content:"";position:absolute;inset:auto -20% -60% auto;width:280px;height:280px;background:radial-gradient(circle,var(--accent) 0%,transparent 70%);opacity:.25;filter:blur(20px)}
.profile img.avatar{width:104px;height:104px;border-radius:26px;border:1px solid var(--line);box-shadow:0 12px 30px rgba(0,0,0,.35);flex:none}
.profile h1{margin:0 0 4px;font-size:32px;letter-spacing:-.5px}
.profile .sub{color:var(--muted);font-size:14px;display:flex;gap:10px;flex-wrap:wrap;align-items:center}
.profile .type{margin:10px 0 0;font-size:15px;color:var(--fg);opacity:.9;min-height:1.7em}
.profile .type .cur{display:inline-block;width:2px;height:1em;background:var(--accent);vertical-align:-2px;animation:blink 1s steps(1) infinite}
@keyframes blink{50%{opacity:0}}
.stats{padding:22px;display:grid;grid-template-columns:1fr 1fr;gap:12px;align-content:center}
.stat{padding:14px;border-radius:14px;background:var(--glass2);border:1px solid var(--line)}
.stat b{display:block;font-size:24px;letter-spacing:-.5px}
.stat span{font-size:12.5px;color:var(--muted)}
.section{margin:44px 0}
.section h2{font-size:15px;letter-spacing:2px;text-transform:uppercase;color:var(--muted);display:flex;align-items:center;gap:12px;margin:0 0 18px}
.section h2::after{content:"";flex:1;height:1px;background:var(--line)}
.cards{display:grid;grid-template-columns:repeat(auto-fill,minmax(280px,1fr));gap:16px}
.card{padding:22px;border-radius:18px;transition:transform .25s,box-shadow .25s}
.card:hover{transform:translateY(-4px)}
.app .top{display:flex;align-items:center;gap:10px;flex-wrap:wrap}
.app h3{margin:0;font-size:20px}
.pill{font-size:12px;padding:3px 10px;border-radius:999px;border:1px solid var(--line);color:var(--muted)}
.pill.hot{color:#2a1005;background:linear-gradient(135deg,var(--accent),var(--accent2));border:0;font-weight:600}
.app p{color:var(--muted);font-size:14.5px;margin:10px 0}
.app ul{margin:10px 0 0;padding-left:18px;color:var(--muted);font-size:13.5px;display:grid;gap:5px}
.btns{display:flex;gap:10px;flex-wrap:wrap;margin-top:16px}
.btn{display:inline-flex;align-items:center;gap:6px;padding:9px 16px;border-radius:11px;background:linear-gradient(135deg,var(--accent),var(--accent2));color:#2a1005;font-weight:600;font-size:14px;transition:.2s}
.btn:hover{filter:brightness(1.08);transform:translateY(-1px)}
.btn.ghost{background:var(--glass2);border:1px solid var(--line);color:var(--fg);font-weight:500}
.post-item{padding:20px 22px;border-radius:16px;display:flex;gap:16px;align-items:flex-start;margin-bottom:10px;transition:transform .2s}
.post-item:hover{transform:translateX(4px)}
.post-item .date{font-size:12.5px;color:var(--muted);font-variant-numeric:tabular-nums;min-width:86px;padding-top:4px}
.post-item h3{margin:0 0 6px;font-size:17.5px}
.post-item h3 a{color:var(--fg)}
.post-item p{margin:0;color:var(--muted);font-size:14px}
.tags{display:flex;gap:7px;flex-wrap:wrap;margin-top:9px}
.tag{font-size:11.5px;color:var(--muted);border:1px solid var(--line);padding:1px 8px;border-radius:999px}
.about{padding:26px;font-size:15.5px}
.about p{margin:0 0 12px}
.about p:last-child{margin:0}
footer{margin:50px 0 120px;color:var(--muted);font-size:13px}
footer .wrap{display:flex;gap:14px;flex-wrap:wrap;align-items:center}
footer .sp{margin-left:auto}
article.post{padding:44px 0 10px}
article.post h1{font-size:clamp(28px,5vw,40px);line-height:1.25;margin:0 0 12px;letter-spacing:-.5px}
article.post .meta{color:var(--muted);font-size:14px;margin-bottom:26px}
article.post .body{font-size:17px}
article.post .body h2{font-size:24px;margin:38px 0 12px}
article.post .body h3{font-size:19px;margin:28px 0 10px}
article.post .body p{margin:0 0 18px}
article.post .body ul,article.post .body ol{padding-left:22px;margin:0 0 18px}
article.post .body li{margin:6px 0}
article.post .body blockquote{margin:24px 0;padding:4px 18px;border-left:3px solid var(--accent);color:var(--muted);background:var(--glass);border-radius:0 12px 12px 0}
article.post .body pre{background:rgba(0,0,0,.35);border:1px solid var(--line);border-radius:12px;padding:16px;overflow:auto;font-size:13.5px}
article.post .body code{background:rgba(255,255,255,.1);padding:.15em .4em;border-radius:5px;font-size:.9em}
article.post .body pre code{background:none;padding:0}
article.post .body img{max-width:100%;border-radius:14px}
.back{display:inline-block;margin:6px 0 26px;color:var(--muted);font-size:14px}
.player{position:fixed;right:18px;bottom:18px;z-index:30;width:320px;max-width:calc(100vw - 36px);padding:12px;display:flex;gap:12px;align-items:center;border-radius:16px}
.cover{width:46px;height:46px;border-radius:12px;flex:none;background:linear-gradient(135deg,var(--accent),#8a5cf6);display:grid;place-items:center;font-size:20px;color:#fff;overflow:hidden}
.player .info{min-width:0;flex:1}
.player .t{font-size:13.5px;font-weight:600;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.player .a{font-size:11.5px;color:var(--muted);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.player .bar2{height:3px;background:var(--line);border-radius:3px;margin-top:7px;cursor:pointer;overflow:hidden}
.player .bar2 i{display:block;height:100%;width:0;background:linear-gradient(90deg,var(--accent),var(--accent2));border-radius:3px}
.player button{border:1px solid var(--line);background:var(--glass2);color:var(--fg);width:34px;height:34px;border-radius:50%;cursor:pointer;display:grid;place-items:center;font-size:13px;flex:none}
.player button.play{width:40px;height:40px;background:linear-gradient(135deg,var(--accent),var(--accent2));color:#2a1005;border:0}
.music-hint{position:fixed;right:18px;bottom:96px;z-index:31;padding:9px 14px;border-radius:999px;font-size:13px;cursor:pointer;display:none;animation:pop .3s ease}
@keyframes pop{from{transform:translateY(6px);opacity:0}}
.reveal{opacity:0;transform:translateY(14px);transition:opacity .6s,transform .6s}
.reveal.in{opacity:1;transform:none}
@media(max-width:820px){.hero{grid-template-columns:1fr;padding-top:40px}.profile{flex-direction:column;text-align:center;align-items:center}.profile .sub{justify-content:center}.stats{grid-template-columns:1fr 1fr}.player{width:auto;left:12px;right:12px}.post-item{flex-direction:column;gap:4px}}
@media(prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}
"""

JS = """
(function(){
  var root=document.documentElement;
  try{var t=localStorage.getItem('cks-theme');if(t)root.setAttribute('data-theme',t);}catch(e){}
  var btn=document.getElementById('themeBtn');
  if(btn)btn.addEventListener('click',function(){
    var next=root.getAttribute('data-theme')==='light'?'dark':'light';
    root.setAttribute('data-theme',next);
    try{localStorage.setItem('cks-theme',next);}catch(e){}
    btn.textContent=next==='light'?'☾':'☀';
  });
  // 打字机
  var el=document.querySelector('.type[data-text]');
  if(el){var full=el.getAttribute('data-text'),i=0;var span=document.createElement('span');var cur=document.createElement('span');cur.className='cur';
    function tick(){if(i<=full.length){span.textContent=full.slice(0,i);el.textContent='';el.appendChild(span);el.appendChild(cur);i++;setTimeout(tick,90);}}
    tick();}
  // 滚动显现
  if('IntersectionObserver' in window){var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target);}});},{threshold:.08});
    document.querySelectorAll('.reveal').forEach(function(n){io.observe(n);});}
  else{document.querySelectorAll('.reveal').forEach(function(n){n.classList.add('in');});}
  // 音乐
  var data=window.__MUSIC__; if(!data||!data.playlist||!data.playlist.length)return;
  var audio=new Audio(); audio.loop=!!data.loop; audio.volume=data.volume||.45;
  var idx=0,playing=false;
  var $=function(id){return document.getElementById(id);};
  var tEl=$('mTitle'),aEl=$('mArtist'),bar=$('mBar'),playBtn=$('mPlay'),hint=$('mHint');
  function load(i){idx=(i+data.playlist.length)%data.playlist.length;var s=data.playlist[idx];audio.src=s.src;tEl.textContent=s.title;aEl.textContent=s.artist||'';try{audio.load();}catch(e){}}
  function setIcon(){playBtn.textContent=playing?'❚❚':'▶';}
  function showHint(){if(hint)hint.style.display='block';}
  function hideHint(){if(hint)hint.style.display='none';}
  function toggle(){
    if(playing){audio.pause();playing=false;setIcon();return;}
    var p=audio.play();
    if(p&&p.then){p.then(function(){playing=true;hideHint();setIcon();}).catch(function(){showHint();});}
    else{playing=true;setIcon();}
  }
  playBtn.addEventListener('click',toggle);
  $('mNext').addEventListener('click',function(){load(idx+1);if(playing){audio.play();}});
  audio.addEventListener('timeupdate',function(){if(audio.duration)bar.style.width=(audio.currentTime/audio.duration*100)+'%';});
  audio.addEventListener('ended',function(){load(idx+1);audio.play();});
  bar.parentNode.addEventListener('click',function(e){var r=e.currentTarget.getBoundingClientRect();if(audio.duration)audio.currentTime=(e.clientX-r.left)/r.width*audio.duration;});
  if(hint)hint.addEventListener('click',toggle);
  load(0);
  if(data.autoplay){setTimeout(function(){var p=audio.play();if(p&&p.then){p.then(function(){playing=true;setIcon();}).catch(function(){showHint();});}},700);}
})();
"""

def pill(text, hot=False):
    return '<span class="pill%s">%s</span>' % (' hot' if hot else '', html.escape(text))

def post_card(p):
    tags = "".join('<span class="tag">%s</span>' % html.escape(t) for t in p["tags"])
    return ('<div class="glass post-item reveal"><div class="date">%s</div><div><h3><a href="post/%s.html">%s</a></h3>'
            '<p>%s</p>%s</div></div>') % (
        html.escape(p["date"]), p["slug"], html.escape(p["title"]),
        html.escape(p["summary"]), ('<div class="tags">%s</div>' % tags) if tags else '')

def page(title, body, active=""):
    nav = [("index.html", "首页"), ("posts.html", "文章"), ("publish.html", "发布")]
    navhtml = "".join('<a href="%s"%s>%s</a>' % (u, ' class="on"' if u == active else '', t) for u, t in nav)
    socials = "".join('<a href="%s" target="_blank" rel="noopener">%s</a>' % (html.escape(s["url"]), html.escape(s["label"])) for s in SITE.get("socials", []))
    bg = SITE.get("background", {})
    danmaku = "".join('<span style="top:%d%%;animation-duration:%ds;animation-delay:-%ds">%s</span>' % (
        8 + (i * 17) % 80, 22 + (i * 7) % 18, (i * 5) % 20, html.escape(t)) for i, t in enumerate(bg.get("danmaku", [])))
    img_style = "background-image:url('%s')" % html.escape(bg["image"]) if bg.get("image") else ""
    grad = bg.get("gradient") or "linear-gradient(135deg,#1b1030,#2a1436 45%,#3a1726)"
    music_json = json.dumps(SITE.get("music", {}), ensure_ascii=False)
    css = (CSS.replace("__ACCENT__", ACCENT).replace("__ACCENT2__", ACCENT2)
              .replace("__BGOPACITY__", str(bg.get("imageOpacity", 0.55)))
              .replace("__BGBLUR__", str(bg.get("blur", 0)))
              .replace("__GRADIENT__", grad))
    return """<!doctype html><html lang="zh-CN" data-theme="%s"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>%s</title><meta name="description" content="%s">
<meta property="og:title" content="%s"><meta property="og:site_name" content="%s">
<meta name="theme-color" content="%s">
<link rel="stylesheet" href="style.css"><link rel="icon" href="assets/avatar.svg">
<link rel="alternate" type="application/atom+xml" title="RSS" href="atom.xml">
</head><body>
<div class="bg"><div class="img" style="%s"></div><div class="grad"></div><div class="veil"></div>%s
<div class="blob b1"></div><div class="blob b2"></div><div class="blob b3"></div></div>
<div class="danmaku">%s</div>
<header class="nav wrap"><div class="bar glass"><img src="%s" alt="avatar"><span class="name">%s</span>
<nav>%s%s</nav><button class="iconbtn" id="themeBtn" title="切换主题">%s</button></div></header>
%s
<footer><div class="wrap"><span>© %s %s</span><span class="sp">%s</span></div></footer>
<div class="glass player" id="player"><div class="cover">♪</div><div class="info"><div class="t" id="mTitle">背景音乐</div>
<div class="a" id="mArtist"></div><div class="bar2" id="mBarWrap"><i id="mBar"></i></div></div>
<button id="mPlay" title="播放/暂停">▶</button><button id="mNext" title="下一首">⏭</button></div>
<div class="music-hint glass" id="mHint">♪ 点我播放背景音乐</div>
<script>window.__MUSIC__=%s;%s</script></body></html>""" % (
        DEFAULT_THEME, html.escape(title), html.escape(SITE.get("description", "")),
        html.escape(title), html.escape(SITE["title"]), ACCENT,
        img_style, ('<video autoplay muted loop playsinline src="%s"></video>' % html.escape(SITE.get("background", {}).get("video", ""))) if SITE.get("background", {}).get("video") else '',
        danmaku, html.escape(SITE.get("avatar", "")), html.escape(SITE["title"]),
        navhtml, "", "☀" if DEFAULT_THEME == "dark" else "☾",
        body, date.today().year, html.escape(SITE["author"]), socials,
        music_json, JS)

def build():
    posts = sorted([parse_post(p) for p in (ROOT / "posts").glob("*.md")], key=lambda p: p["date"], reverse=True)
    if DIST.exists(): shutil.rmtree(DIST)
    (DIST / "post").mkdir(parents=True)
    (DIST / "style.css").write_text(CSS.replace("__ACCENT__", ACCENT).replace("__ACCENT2__", ACCENT2)
        .replace("__BGOPACITY__", str(SITE.get("background", {}).get("imageOpacity", .55)))
        .replace("__BGBLUR__", str(SITE.get("background", {}).get("blur", 0)))
        .replace("__GRADIENT__", SITE.get("background", {}).get("gradient", "")), encoding="utf-8")
    shutil.copytree(ROOT / "assets", DIST / "assets", dirs_exist_ok=True)

    app_cards = ""
    for a in SITE["apps"]:
        hl = "".join("<li>%s</li>" % html.escape(x) for x in a.get("highlights", []))
        app_cards += ('<div class="glass card app reveal"><div class="top"><h3>%s</h3>%s%s%s</div>'
                      '<p>%s</p><ul>%s</ul><div class="btns"><a class="btn" href="%s">下载 %s ↓</a>'
                      '<a class="btn ghost" href="%s">源码</a></div></div>') % (
            html.escape(a["name"]), pill(a.get("version", ""), True), pill(a.get("status", "")), pill(a.get("platform", "")),
            html.escape(a.get("tagline", "")), hl, html.escape(a["download"]), html.escape(a["name"]), html.escape(a.get("repo", "#")))

    latest = "".join(post_card(p) for p in posts[:4]) or '<p style="color:var(--muted)">还没有文章。</p>'
    about = "".join("<p>%s</p>" % inline(par) for par in SITE.get("about", "").split("\n\n") if par.strip())
    hero = """<section class="hero wrap"><div class="glass profile reveal">
<img class="avatar" src="%s" alt="%s"><div><h1>%s</h1>
<div class="sub"><span>%s</span><span>·</span><span>%s</span></div>
<p class="type" data-text="%s"></p>
<div class="btns"><a class="btn" href="posts.html">读文章</a><a class="btn ghost" href="publish.html">发布</a></div></div></div>
<div class="glass stats reveal"><div class="stat"><b>%d</b><span>篇文章</span></div><div class="stat"><b>%d</b><span>个应用</span></div>
<div class="stat"><b>%s</b><span>开始记录</span></div><div class="stat"><b>%s</b><span>在线音乐</span></div></div></section>""" % (
        html.escape(SITE.get("avatar", "")), html.escape(SITE["title"]), html.escape(SITE["title"]),
        html.escape(SITE.get("location", "China")), html.escape(SITE.get("tagline", "")[:40]),
        html.escape(SITE.get("tagline", "")), len(posts), len(SITE["apps"]),
        html.escape(SITE.get("since", "")), "♪" if SITE.get("music", {}).get("playlist") else "—")

    index_body = hero + """<main class="wrap">
<section class="section"><h2>最近写的</h2>%s<p style="margin-top:14px"><a href="posts.html">全部文章 →</a></p></section>
<section class="section"><h2>应用</h2><div class="cards">%s</div></section>
<section class="section"><h2>关于</h2><div class="glass about reveal">%s</div></section>
</main>""" % (latest, app_cards, about)

    (DIST / "index.html").write_text(page(SITE["title"], index_body, "index.html"), encoding="utf-8")
    all_cards = "".join(post_card(p) for p in posts) or '<p style="color:var(--muted)">还没有文章。</p>'
    (DIST / "posts.html").write_text(page("文章 · " + SITE["title"],
        '<main class="wrap"><h1 style="margin:28px 0 22px;font-size:26px">全部文章</h1>%s</main>' % all_cards, "posts.html"), encoding="utf-8")

    for p in posts:
        tags = "".join('<span class="tag">%s</span>' % html.escape(t) for t in p["tags"])
        body = '<main class="wrap"><article class="post"><a class="back" href="../posts.html">← 返回</a>' \
               '<h1>%s</h1><div class="meta">%s%s</div><div class="body">%s</div></article></main>' % (
            html.escape(p["title"]), p["date"], (" · " + tags) if tags else "", p["body"])
        (DIST / "post" / (p["slug"] + ".html")).write_text(page(p["title"] + " · " + SITE["title"], body), encoding="utf-8")

    publish = """<main class="wrap"><article class="post"><a class="back" href="index.html">← 首页</a>
<h1>发布</h1><div class="meta">手机就能发，站点会自动构建上线。</div><div class="body">
<p>站点是纯静态的，GitHub Actions 负责构建和部署，提交后约一分钟生效。</p>
<h2>写文章</h2>
<p>打开 <a href="https://github.com/bilibilicsg/blog/actions/workflows/deploy.yml">「部署博客」工作流</a> → Run workflow → 填标题、摘要、正文（Markdown）、标签。也可以直接在 <code>posts/</code> 新建 <code>YYYY-MM-DD-短名.md</code>。</p>
<pre><code>---
title: 标题
date: 2026-12-05
summary: 一句话摘要
tags: 随笔
---
正文</code></pre>
<h2>换背景 / 音乐</h2>
<p>改 <code>site.json</code> 即可，改完提交自动生效：</p>
<ul><li><code>background.gradient</code>：CSS 渐变；<code>background.image</code>：图片地址（如 assets/bg.jpg）；<code>background.video</code> 预留给视频背景。</li>
<li><code>background.danmaku</code>：背景漂浮的文字。</li>
<li><code>music.playlist</code>：数组，每项 <code>{title, artist, src}</code>，把音频放 <code>assets/music/</code>。</li>
<li><code>theme.accent</code> / <code>accent2</code>：主题色；<code>theme.default</code>：dark 或 light。</li></ul>
<p>自动播放可能被浏览器拦截（正常现象），此时右下角会出现「♪ 点我播放背景音乐」，点一下即可。</p>
</div></article></main>"""
    (DIST / "publish.html").write_text(page("发布 · " + SITE["title"], publish, "publish.html"), encoding="utf-8")

    entries = "".join('<entry><title>%s</title><id>https://bilibilicsg.github.io/blog/post/%s.html</id>'
        '<link href="https://bilibilicsg.github.io/blog/post/%s.html"/><updated>%sT00:00:00+08:00</updated>'
        '<summary>%s</summary><content type="html">%s</content></entry>' % (
            html.escape(p["title"]), p["slug"], p["slug"], p["date"], html.escape(p["summary"]), html.escape(p["body"])) for p in posts)
    atom = '<?xml version="1.0" encoding="utf-8"?><feed xmlns="http://www.w3.org/2005/Atom"><title>%s</title>' \
           '<link href="https://bilibilicsg.github.io/blog/atom.xml" rel="self"/>' \
           '<updated>%sT00:00:00+08:00</updated><id>https://bilibilicsg.github.io/blog/</id>%s</feed>' % (
        html.escape(SITE["title"]), posts[0]["date"] if posts else date.today().isoformat(), entries)
    (DIST / "atom.xml").write_text(atom, encoding="utf-8")
    (DIST / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
        + "".join("<url><loc>https://bilibilicsg.github.io/blog/%s</loc></url>" % u for u in ["", "posts.html", "publish.html"] + ["post/%s.html" % p["slug"] for p in posts])
        + "</urlset>", encoding="utf-8")
    (DIST / ".nojekyll").write_text("", encoding="utf-8")
    print("built", len(posts), "posts ->", DIST)

if __name__ == "__main__":
    build()
