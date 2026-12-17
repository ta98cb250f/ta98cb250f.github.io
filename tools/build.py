"""YoshiGame のサイト（GitHub Pages）を書き出す。

中身は src/site.json と src/policies/<slug>.txt だけに書き、このスクリプトが HTML を作る（HTML を手で直さない）。
使い方: python3 tools/build.py            … リポジトリの直下に書き出す（公開用）
        python3 tools/build.py --preview <dir> … リンクを …/index.html にした写しを <dir> に書く（マージ前に見るため）
書き出す物: index.html（トップ）・404.html・<slug>/index.html（サポート）・<slug>/privacy-policy/index.html。
プレスキット（<slug>/press-kit/）は各ゲームのリポジトリの道具が書き出すので、ここでは触らない。
絵は assets/games/<slug>/（cover.webp 1600×900・icon.webp 256・screen<N>.webp・logo.webp）。

ポリシーの文の書き方（src/policies/<slug>.txt）:
  # 見出し（ページの題。英語の版と日本語の版で1つずつ）
  ## 小見出し
  - 箇条書き
  それ以外の行は段落。空行で段落を分ける。URL とメールアドレスはリンクになる。
"""
import hashlib
import html
import json
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
S = json.load(open(os.path.join(ROOT, "src", "site.json"), encoding="utf-8"))
e = html.escape
PREVIEW = "--preview" in sys.argv
OUT = sys.argv[sys.argv.index("--preview") + 1] if PREVIEW else ROOT
CSS_VER = hashlib.sha1(open(os.path.join(ROOT, "assets", "site.css"), "rb").read()).hexdigest()[:8]
FONTS = "https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Noto+Sans+JP:wght@400;500;700&display=swap"
APPLE = '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M16.4 12.6c0-2.6 2.1-3.8 2.2-3.9-1.2-1.8-3.1-2-3.7-2-1.6-.2-3.1.9-3.9.9-.8 0-2-.9-3.4-.9-1.7 0-3.3 1-4.2 2.6-1.8 3.1-.5 7.7 1.3 10.2.9 1.2 1.9 2.6 3.2 2.6 1.3-.1 1.8-.8 3.3-.8 1.6 0 2 .8 3.4.8 1.4 0 2.3-1.3 3.1-2.5 1-1.4 1.4-2.8 1.4-2.9 0 0-2.7-1-2.7-4.1zM13.9 5c.7-.9 1.2-2 1-3.2-1 0-2.3.7-3 1.6-.7.8-1.3 2-1.1 3.1 1.2.1 2.3-.6 3.1-1.5z"/></svg>'


def linkify(text):
    out = []
    pos = 0
    for m in re.finditer(r"https?://[^\s）)]+|[\w.+-]+@[\w-]+\.[\w.]+", text):
        out.append(e(text[pos:m.start()]))
        t = m.group(0).rstrip(".,")
        href = t if t.startswith("http") else "mailto:" + t
        out.append(f'<a href="{e(href)}">{e(t)}</a>')
        out.append(e(m.group(0)[len(t):]))
        pos = m.end()
    out.append(e(text[pos:]))
    return "".join(out)


def page(path, title, body, desc="", image="", accent=""):
    canonical = S["base_url"] + "/" + (path[:-len("index.html")] if path.endswith("index.html") else path)
    og_img = S["base_url"] + "/" + image if image else ""
    style = f' style="--accent:{accent}"' if accent else ""
    head = [
        "<!DOCTYPE html>",
        '<html lang="en">',
        "<head>",
        '<meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width, initial-scale=1">',
        f"<title>{e(title)}</title>",
        f'<meta name="description" content="{e(desc)}">' if desc else "",
        f'<link rel="canonical" href="{e(canonical)}">',
        f'<meta property="og:title" content="{e(title)}">',
        f'<meta property="og:description" content="{e(desc)}">' if desc else "",
        f'<meta property="og:image" content="{e(og_img)}">' if og_img else "",
        '<meta name="twitter:card" content="summary_large_image">',
        '<meta name="theme-color" content="#0c0d10">',
        '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>',
        f'<link rel="stylesheet" href="{FONTS}">',
        f'<link rel="stylesheet" href="/assets/site.css?v={CSS_VER}">',
        "</head>",
        f"<body{style}>",
        '<header class="top"><div class="bar">'
        f'<a class="brand" href="/"><img src="/assets/yoshigame_logo_dark.webp" alt="{e(S["name"])}" width="640" height="137"></a>'
        '<nav><a href="/#games">Games</a><a href="/#news">News</a><a href="#contact">Contact</a></nav>'
        "</div></header>",
        "<main>",
    ]
    foot = [
        "</main>",
        '<footer class="foot" id="contact"><div class="wrap">',
        f'<div><img class="flogo" src="/assets/yoshigame_logo_dark.webp" alt="{e(S["name"])}" width="640" height="137">'
        f'<p>{e(S["intro_en"])}<br><span lang="ja">{e(S["intro_ja"])}</span></p></div>',
        '<div><h2>Contact <span class="ja">お問い合わせ</span></h2>'
        f'<p><a class="mail" href="mailto:{e(S["contact"])}">{e(S["contact"])}</a></p>'
        f'<p class="dim">{e(S["contact_note_en"])}<br><span lang="ja">{e(S["contact_note_ja"])}</span></p></div>',
        '<div><h2>Games</h2><ul class="flinks">'
        + "".join(f'<li><a href="/{g["slug"]}/">{e(g["title"])}</a></li>' for g in S["games"])
        + f'<li><a href="{e(S["news"]["url"])}">{e(S["news"]["link_text"])}</a></li></ul></div>',
        f'</div><p class="copy">© {e(S["name"])}</p></footer>',
        "</body>",
        "</html>",
    ]
    text = "\n".join(x for x in head + body + foot if x != "") + "\n"
    # サイトの中のリンクはページからの相対にする（どの場所に置いても開ける）。404.html は深さが決まらないので / のまま。
    if path != "404.html":
        up = "../" * path.count("/")

        def rel(m):
            target = m.group(2)
            if PREVIEW:
                base, _, frag = target.partition("#")
                if base == "" or base.endswith("/"):
                    base += "index.html"
                target = base + ("#" + frag if frag else "")
            return f'{m.group(1)}="{(up + target) or "./"}'
        text = re.sub(r'(href|src|srcset|poster)="/(?!/)([^"]*)', rel, text)
    full = os.path.join(OUT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        f.write(text)


def store_buttons(g):
    rows = []
    for s in g["stores"]:
        icon = APPLE if s["name"] == "App Store" else ""
        top = "Download on the" if s["name"] == "App Store" else "Available at"
        note = f'<span class="snote">{e(s["note_en"])}</span>' if s.get("note_en") else ""
        rows.append(f'<div class="srow"><a class="store" href="{e(s["url"])}">{icon}<span><small>{top}</small>{e(s["name"])}</span></a>'
                    f'<span class="plat">{e(s["label"])}{note}</span></div>')
    return '<div class="stores">' + "".join(rows) + "</div>"


def chips(g):
    plats = []
    for s in g["stores"]:
        for p in re.split(r"[・,]", re.sub(r"\(.*?\)", "", s["label"])):
            p = p.strip()
            if p and p not in plats:
                plats.append(p)
    return '<ul class="chips">' + "".join(f"<li>{e(p)}</li>" for p in plats) + "</ul>"


def title_ja(g):
    return f'<span class="tja" lang="ja">{e(g["title_ja"])}</span>' if g.get("title_ja") else ""


def build_home():
    feat = next((g for g in S["games"] if g.get("featured")), S["games"][0])
    vid = ""
    if feat.get("video"):
        vid = (f'<div class="phone"><video src="/{feat["video"]}" autoplay muted loop playsinline preload="metadata" '
               f'poster="/assets/games/{feat["slug"]}/screen1.webp"></video></div>')
    logo = (f'<h1><img class="glogo" src="/{feat["logo"]}" alt="{e(feat["title"])}"></h1>' if feat.get("logo")
            else f'<h1>{e(feat["title"])}</h1>')
    body = [
        f'<section class="hero" style="--accent:{feat["accent"]}"><img class="bg" src="/{feat["cover"]}" alt="">'
        '<div class="wrap hgrid"><div class="htext">',
        f'<p class="badge">{e(feat["badge_en"])}</p>' if feat.get("badge_en") else "",
        logo,
        f'<p class="lead">{e(feat["short_en"])}</p><p class="lead ja" lang="ja">{e(feat["short_ja"])}</p>',
        store_buttons(feat),
        f'<p class="hlinks"><a class="btn" href="/{feat["slug"]}/">Learn more</a>'
        + (f'<a class="btn ghost" href="/{feat["slug"]}/press-kit/">Press Kit</a>' if feat.get("press_kit") else "")
        + "</p></div>",
        vid,
        "</div></section>",
        '<section class="wrap" id="games"><h2 class="sec">Games <span class="ja">ゲーム</span></h2><div class="cards">',
    ]
    for g in S["games"]:
        body.append(
            f'<a class="card" href="/{g["slug"]}/" style="--accent:{g["accent"]}">'
            f'<div class="cimg"><img src="/{g["cover"]}" alt="" loading="lazy" width="1600" height="900"></div>'
            f'<div class="cbody"><img class="cicon" src="/{g["icon"]}" alt="" loading="lazy" width="256" height="256">'
            f'<p class="genre">{e(g["genre_en"])}</p><h3>{e(g["title"])}{title_ja(g)}</h3>'
            f'<p>{e(g["short_en"])}</p>{chips(g)}<span class="more">Support &amp; details →</span></div></a>')
    body.append("</div></section>")
    n = S["news"]
    body.append(
        f'<section class="wrap" id="news"><div class="news"><div><h2 class="sec">{e(n["label_en"])} <span class="ja">{e(n["label_ja"])}</span></h2>'
        f'<p>{e(n["text_en"])}<br><span lang="ja" class="dim">{e(n["text_ja"])}</span></p></div>'
        f'<a class="btn" href="{e(n["url"])}">Follow on {e(n["link_text"])}</a></div></section>')
    page("index.html", S["name"] + " — Indie games", body, desc=S["intro_en"], image=feat["cover"])


def game_hero(g, small=False):
    return [
        f'<section class="ghero{" small" if small else ""}"><img class="bg" src="/{g["cover"]}" alt="">'
        f'<div class="wrap"><img class="gicon" src="/{g["icon"]}" alt="" width="128" height="128">'
        f'<div><p class="genre">{e(g["genre_en"])} <span lang="ja">· {e(g["genre_ja"])}</span></p>'
        f'<h1>{e(g["title"])}{title_ja(g)}</h1>' + ("" if small else chips(g)) + "</div></div></section>"]


def build_support(g):
    faq = []
    for q in g.get("faq", []):
        faq.append(f'<details><summary>{e(q["q_en"])}<span class="qja" lang="ja">{e(q["q_ja"])}</span></summary>'
                   f'<p>{e(q["a_en"])}</p><p lang="ja" class="dim">{e(q["a_ja"])}</p></details>')
    shots = "".join(f'<img src="/assets/games/{g["slug"]}/screen{i}.webp" alt="" loading="lazy">'
                    for i in range(1, g.get("screens", 0) + 1))
    video = ""
    if g.get("video"):
        video = (f'<video src="/{g["video"]}" controls muted playsinline preload="metadata" '
                 f'poster="/assets/games/{g["slug"]}/screen2.webp"></video>')
    side = [f'<aside class="side"><div class="box"><h2>Get the game</h2>{store_buttons(g)}</div>',
            f'<div class="box"><h2>Contact <span class="ja">お問い合わせ</span></h2><p>{e(g["contact_en"])}<br><span lang="ja" class="dim">{e(g["contact_ja"])}</span></p>'
            f'<p><a class="mail" href="mailto:{e(g["contact"])}">{e(g["contact"])}</a></p>'
            f'<p class="dim small">{e(g["contact_hint_en"])}</p><p class="dim small" lang="ja">{e(g["contact_hint_ja"])}</p></div>',
            f'<div class="box links"><a href="/{g["slug"]}/privacy-policy/">Privacy Policy <span lang="ja">プライバシーポリシー</span><b>→</b></a>'
            + (f'<a href="/{g["slug"]}/press-kit/">Press Kit <span lang="ja">報道向け資料</span><b>→</b></a>' if g.get("press_kit") else "")
            + "</div></aside>"]
    body = game_hero(g) + [
        '<div class="wrap two"><div class="maincol">',
        f'<section><h2 class="sec">About <span class="ja">紹介</span></h2><p class="lead">{e(g["about_en"])}</p><p lang="ja" class="dim">{e(g["about_ja"])}</p></section>',
        f'<section><h2 class="sec">Screenshots <span class="ja">画面</span></h2><div class="shots">{video}{shots}</div></section>' if shots else "",
        f'<section><h2 class="sec">FAQ <span class="ja">よくある質問</span></h2><div class="faq">{"".join(faq)}</div></section>',
        "</div>", *side, "</div>",
    ]
    page(f'{g["slug"]}/index.html', f'{g["title"]} — Support', body, desc=g["short_en"], image=g["cover"], accent=g["accent"])


def render_policy(text):
    out = []
    para = []
    items = []

    def flush():
        if para:
            out.append("<p>" + "<br>".join(linkify(x) for x in para) + "</p>")
            para.clear()
        if items:
            out.append("<ul>" + "".join(f"<li>{linkify(x)}</li>" for x in items) + "</ul>")
            items.clear()

    for line in text.split("\n"):
        line = line.rstrip()
        if not line:
            flush()
        elif line.startswith("## "):
            flush()
            out.append(f"<h3>{e(line[3:])}</h3>")
        elif line.startswith("# "):
            flush()
            ja = bool(re.search(r"[ぁ-んァ-ン一-龥]", line[2:]))
            if out:
                out.append("</section>")
            out.append(f'<section class="doc" id="{"ja" if ja else "en"}"{" lang=\"ja\"" if ja else ""}><h2>{e(line[2:])}</h2>')
        elif line.startswith("- "):
            if para:
                flush()
            items.append(line[2:])
        else:
            if items:
                flush()
            para.append(line)
    flush()
    out.append("</section>")
    return out


def build_policy(g):
    p = os.path.join(ROOT, "src", "policies", g["slug"] + ".txt")
    text = open(p, encoding="utf-8").read()
    body = game_hero(g, small=True) + [
        '<div class="wrap narrow"><p class="tabs"><a href="#en">English</a><a href="#ja" lang="ja">日本語</a></p>',
        *render_policy(text),
        f'<p class="back"><a class="btn ghost" href="/{g["slug"]}/">← {e(g["title"])}</a></p></div>']
    page(f'{g["slug"]}/privacy-policy/index.html', f'Privacy Policy — {g["title"]}', body, image=g["cover"], accent=g["accent"])


def build_404():
    body = ['<div class="wrap narrow"><section class="doc"><h2>Page not found</h2><p>The page you are looking for is not here.</p>'
            '<p lang="ja">お探しのページは見つかりませんでした。</p><p><a class="btn" href="/">YoshiGame</a></p></section></div>']
    page("404.html", "Page not found — " + S["name"], body)


build_home()
for g in S["games"]:
    build_support(g)
    build_policy(g)
build_404()
print("ok:", ", ".join(g["slug"] for g in S["games"]))
