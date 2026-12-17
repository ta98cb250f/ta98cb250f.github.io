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


def bi(en, ja, tag="span", cls=""):
    """英日の組。表示する方は html の data-lang で決まる（LANG_JS）。JS が無いときは両方出る。"""
    c = f' class="{cls}"' if cls else ""
    return f'<{tag} lang="en"{c}>{en}</{tag}><{tag} lang="ja"{c}>{ja}</{tag}>'


# 言語の決め方：?lang=en|ja（保存する）→ 保存した選択 → 端末の第一言語が ja か地域が JP なら日本語、ほかは英語。
LANG_JS = ("<script>(function(){var d=document.documentElement,s=null,q=null;"
           "try{q=new URLSearchParams(location.search).get('lang')}catch(e){}"
           "try{s=localStorage.getItem('yg-lang')}catch(e){}"
           "if(q==='en'||q==='ja'){s=q;try{localStorage.setItem('yg-lang',q)}catch(e){}}"
           "if(s!=='en'&&s!=='ja'){var l=(navigator.languages&&navigator.languages[0])||navigator.language||'en';"
           "s=/^ja\\b/i.test(l)||/-JP$/i.test(l)?'ja':'en'}d.setAttribute('data-lang',s);d.lang=s})();</script>")
SWITCH_JS = ("<script>document.querySelectorAll('.lang button').forEach(function(b){"
             "function mark(){document.querySelectorAll('.lang button').forEach(function(x){"
             "x.setAttribute('aria-pressed',x.dataset.set===document.documentElement.getAttribute('data-lang'))})}"
             "mark();b.addEventListener('click',function(){var s=b.dataset.set,d=document.documentElement;"
             "d.setAttribute('data-lang',s);d.lang=s;try{localStorage.setItem('yg-lang',s)}catch(e){}mark()})});</script>")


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
        LANG_JS,
        "</head>",
        f"<body{style}>",
        '<header class="top"><div class="bar">'
        f'<a class="brand" href="/"><img src="/assets/yoshigame_logo_dark.webp" alt="{e(S["name"])}" width="640" height="137"></a>'
        '<nav><a href="/#games">' + bi("Games", "ゲーム") + '</a><a href="/#news">' + bi("News", "お知らせ") + '</a>'
        '<a href="#contact">' + bi("Contact", "連絡先") + '</a></nav>'
        '<div class="lang" role="group" aria-label="Language"><button type="button" data-set="en">EN</button>'
        '<button type="button" data-set="ja">日本語</button></div>'
        "</div></header>",
        "<main>",
    ]
    foot = [
        "</main>",
        '<footer class="foot" id="contact"><div class="wrap">',
        f'<div><img class="flogo" src="/assets/yoshigame_logo_dark.webp" alt="{e(S["name"])}" width="640" height="137">'
        + bi(e(S["intro_en"]), e(S["intro_ja"]), "p") + "</div>",
        '<div><h2>' + bi("Contact", "お問い合わせ") + '</h2>'
        + f'<p><a class="mail" href="mailto:{e(S["contact"])}">{e(S["contact"])}</a></p>'
        + bi(e(S["contact_note_en"]), e(S["contact_note_ja"]), "p", "dim") + "</div>",
        '<div><h2>' + bi("Games", "ゲーム") + '</h2><ul class="flinks">'
        + "".join(f'<li><a href="/{g["slug"]}/">{e(g["title"])}</a></li>' for g in S["games"])
        + f'<li><a href="{e(S["news"]["url"])}">{e(S["news"]["link_text"])}</a></li></ul></div>',
        f'</div><p class="copy">© {e(S["name"])}</p></footer>',
        SWITCH_JS,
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
        note = bi(e(s["note_en"]), e(s["note_ja"]), "span", "snote") if s.get("note_en") else ""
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
    return f'<span class="tja">{e(g["title_ja"])}</span>' if g.get("title_ja") else ""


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
        f'<p class="badge">{bi(e(feat["badge_en"]), e(feat["badge_ja"]))}</p>' if feat.get("badge_en") else "",
        logo,
        bi(e(feat["short_en"]), e(feat["short_ja"]), "p", "lead"),
        store_buttons(feat),
        f'<p class="hlinks"><a class="btn" href="/{feat["slug"]}/">{bi("Learn more", "くわしく見る")}</a>'
        + (f'<a class="btn ghost" lang="en" href="/{feat["slug"]}/press-kit/">Press Kit</a>'
           f'<a class="btn ghost" lang="ja" href="/{feat["slug"]}/press-kit/ja.html">報道向け資料</a>' if feat.get("press_kit") else "")
        + "</p></div>",
        vid,
        "</div></section>",
        '<section class="wrap" id="games"><h2 class="sec">' + bi("Games", "ゲーム") + '</h2><div class="cards">',
    ]
    for g in S["games"]:
        body.append(
            f'<a class="card" href="/{g["slug"]}/" style="--accent:{g["accent"]}">'
            f'<div class="cimg"><img src="/{g["cover"]}" alt="" loading="lazy" width="1600" height="900"></div>'
            f'<div class="cbody"><img class="cicon" src="/{g["icon"]}" alt="" loading="lazy" width="256" height="256">'
            f'<p class="genre">{bi(e(g["genre_en"]), e(g["genre_ja"]))}</p><h3>{e(g["title"])}{title_ja(g)}</h3>'
            + bi(e(g["short_en"]), e(g["short_ja"]), "p") + chips(g)
            + f'<span class="more">{bi("Support &amp; details →", "サポートとくわしい情報 →")}</span></div></a>')
    body.append("</div></section>")
    n = S["news"]
    body.append(
        f'<section class="wrap" id="news"><div class="news"><div><h2 class="sec">{bi(e(n["label_en"]), e(n["label_ja"]))}</h2>'
        + bi(e(n["text_en"]), e(n["text_ja"]), "p") + "</div>"
        f'<a class="btn" href="{e(n["url"])}">{bi("Follow on " + e(n["link_text"]), e(n["link_text"]) + " をフォロー")}</a></div></section>')
    page("index.html", S["name"] + " — Indie games", body, desc=S["intro_en"], image=feat["cover"])


def game_hero(g, small=False):
    return [
        f'<section class="ghero{" small" if small else ""}"><img class="bg" src="/{g["cover"]}" alt="">'
        f'<div class="wrap"><img class="gicon" src="/{g["icon"]}" alt="" width="128" height="128">'
        f'<div><p class="genre">{bi(e(g["genre_en"]), e(g["genre_ja"]))}</p>'
        f'<h1>{e(g["title"])}{title_ja(g)}</h1>' + ("" if small else chips(g)) + "</div></div></section>"]


def build_support(g):
    faq = []
    for q in g.get("faq", []):
        faq.append(f'<details><summary>{bi(e(q["q_en"]), e(q["q_ja"]), "span", "q")}</summary>'
                   + bi(e(q["a_en"]), e(q["a_ja"]), "p") + "</details>")
    shots = "".join(f'<img src="/assets/games/{g["slug"]}/screen{i}.webp" alt="" loading="lazy">'
                    for i in range(1, g.get("screens", 0) + 1))
    video = ""
    if g.get("video"):
        video = (f'<video src="/{g["video"]}" controls muted playsinline preload="metadata" '
                 f'poster="/assets/games/{g["slug"]}/screen2.webp"></video>')
    side = [f'<aside class="side"><div class="box"><h2>{bi("Get the game", "ダウンロード")}</h2>{store_buttons(g)}</div>',
            f'<div class="box"><h2>{bi("Contact", "お問い合わせ")}</h2>' + bi(e(g["contact_en"]), e(g["contact_ja"]), "p")
            + f'<p><a class="mail" href="mailto:{e(g["contact"])}">{e(g["contact"])}</a></p>'
            + bi(e(g["contact_hint_en"]), e(g["contact_hint_ja"]), "p", "dim small") + "</div>",
            f'<div class="box links"><a href="/{g["slug"]}/privacy-policy/">{bi("Privacy Policy", "プライバシーポリシー")}<b>→</b></a>'
            + (f'<a lang="en" href="/{g["slug"]}/press-kit/">Press Kit<b>→</b></a>'
               f'<a lang="ja" href="/{g["slug"]}/press-kit/ja.html">報道向け資料<b>→</b></a>' if g.get("press_kit") else "")
            + "</div></aside>"]
    body = game_hero(g) + [
        '<div class="wrap two"><div class="maincol">',
        f'<section><h2 class="sec">{bi("About", "紹介")}</h2>' + bi(e(g["about_en"]), e(g["about_ja"]), "p", "lead") + "</section>",
        f'<section><h2 class="sec">{bi("Screenshots", "画面")}</h2><div class="shots">{video}{shots}</div></section>' if shots else "",
        f'<section><h2 class="sec">{bi("FAQ", "よくある質問")}</h2><div class="faq">{"".join(faq)}</div></section>',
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
            out.append(f'<section class="doc" id="{"ja" if ja else "en"}" lang="{"ja" if ja else "en"}"><h2>{e(line[2:])}</h2>')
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
        '<div class="wrap narrow"><p class="tabs"><a href="#en">English</a><a href="#ja">日本語</a></p>',
        *render_policy(text),
        f'<p class="back"><a class="btn ghost" href="/{g["slug"]}/">← {e(g["title"])}</a></p></div>']
    page(f'{g["slug"]}/privacy-policy/index.html', f'Privacy Policy — {g["title"]}', body, image=g["cover"], accent=g["accent"])


def build_404():
    body = ['<div class="wrap narrow"><section class="doc"><h2>' + bi("Page not found", "ページが見つかりません") + "</h2>"
            + bi("The page you are looking for is not here.", "お探しのページは見つかりませんでした。", "p") + '<p><a class="btn" href="/">YoshiGame</a></p></section></div>']
    page("404.html", "Page not found — " + S["name"], body)


build_home()
for g in S["games"]:
    build_support(g)
    build_policy(g)
build_404()
print("ok:", ", ".join(g["slug"] for g in S["games"]))
