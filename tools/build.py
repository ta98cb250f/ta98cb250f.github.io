"""YoshiGame のサイト（GitHub Pages）を書き出す。

中身は src/site.json と src/policies/<slug>.txt だけに書き、このスクリプトが HTML を作る（HTML を手で直さない）。
使い方: python3 tools/build.py
書き出す物: index.html（トップ）・404.html・<slug>/index.html（サポート）・<slug>/privacy-policy/index.html。
プレスキット（<slug>/press-kit/）は各ゲームのリポジトリの道具が書き出すので、ここでは触らない。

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
# --preview <dir>: リンクを …/index.html にした写しを <dir> に書く（マージ前に見るため。公開には使わない）
PREVIEW = "--preview" in sys.argv
OUT = sys.argv[sys.argv.index("--preview") + 1] if PREVIEW else ROOT
CSS_VER = hashlib.sha1(open(os.path.join(ROOT, "assets", "site.css"), "rb").read()).hexdigest()[:8]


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


def page(path, title, body, lang="en", desc=""):
    canonical = S["base_url"] + "/" + (path[:-len("index.html")] if path.endswith("index.html") else path)
    head = [
        "<!DOCTYPE html>",
        f'<html lang="{lang}">',
        "<head>",
        '<meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width, initial-scale=1">',
        f"<title>{e(title)}</title>",
        f'<meta name="description" content="{e(desc)}">' if desc else "",
        f'<link rel="canonical" href="{e(canonical)}">',
        f'<link rel="stylesheet" href="/assets/site.css?v={CSS_VER}">',
        "</head>",
        "<body>",
        '<header class="site"><a class="brand" href="/"><picture>'
        '<source srcset="/assets/yoshigame_logo_dark.webp" media="(prefers-color-scheme: dark)">'
        f'<img src="/assets/yoshigame_logo_light.webp" alt="{e(S["name"])}" width="640" height="137"></picture></a>'
        '<nav><a href="/">Home</a>'
        + "".join(f'<a href="/{g["slug"]}/">{e(g["title"])}</a>' for g in S["games"])
        + "</nav></header>",
        '<main>',
    ]
    foot = [
        "</main>",
        '<footer class="site">',
        '<h2>お問い合わせ <span class="en">Contact</span></h2>',
        f'<p><a href="mailto:{e(S["contact"])}">{e(S["contact"])}</a></p>',
        f'<p>{e(S["contact_note_en"])}<br>{e(S["contact_note_ja"])}</p>',
        f'<p class="copy">© {e(S["name"])}</p>',
        "</footer>",
        "</body>",
        "</html>",
    ]
    text = "\n".join(x for x in head + body + foot if x != "") + "\n"
    # サイトの中のリンクはページからの相対にする（どの場所に置いても開ける）。404.html は深さが決まらないので / のまま。
    if path != "404.html":
        up = "../" * path.count("/")

        def rel(m):
            target = m.group(2)
            if PREVIEW and (target == "" or target.endswith("/")):
                target += "index.html"
            return f'{m.group(1)}="{(up + target) or "./"}'
        text = re.sub(r'(href|src|srcset)="/(?!/)([^"]*)', rel, text)
    full = os.path.join(OUT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        f.write(text)


def stores(g, cls="stores"):
    rows = []
    for s in g["stores"]:
        note = ""
        if s.get("note_en"):
            note = f' <span class="note">{e(s["note_en"])} / {e(s["note_ja"])}</span>'
        rows.append(f'<li><span class="label">{e(s["label"])}</span> <a class="store" href="{e(s["url"])}">{e(s["name"])}</a>{note}</li>')
    return f'<ul class="{cls}">' + "".join(rows) + "</ul>"


def game_title(g, tag="h2", link=None):
    ja = f' <span class="ja">（{e(g["title_ja"])}）</span>' if g.get("title_ja") else ""
    t = f'<a href="{link}">{e(g["title"])}</a>' if link else e(g["title"])
    return f"<{tag}>{t}{ja}</{tag}>"


def game_links(g):
    links = [f'<a href="/{g["slug"]}/">Support</a>', f'<a href="/{g["slug"]}/privacy-policy/">Privacy Policy</a>']
    if g.get("press_kit"):
        links.append(f'<a href="/{g["slug"]}/press-kit/">Press Kit</a>')
    return '<p class="links">' + " · ".join(links) + "</p>"


def build_home():
    n = S["news"]
    body = [
        f'<section class="intro"><p>{e(S["intro_en"])}</p><p lang="ja">{e(S["intro_ja"])}</p></section>',
        f'<section class="news"><h2>{e(n["label_en"])} <span class="ja">（{e(n["label_ja"])}）</span></h2>'
        f'<p>{e(n["text_en"])} <span lang="ja">（{e(n["text_ja"])}）</span>: <a href="{e(n["url"])}">{e(n["link_text"])}</a></p></section>',
        '<section class="games">',
    ]
    for g in S["games"]:
        body.append('<article class="game">' + game_title(g, "h2", f'/{g["slug"]}/') + stores(g)
                    + f'<p>{e(g["short_en"])}</p><p lang="ja">{e(g["short_ja"])}</p>' + game_links(g) + "</article>")
    body.append("</section>")
    page("index.html", S["name"], body, desc=S["intro_en"])


def build_support(g):
    faq = []
    for q in g.get("faq", []):
        faq.append(f'<div class="qa"><p class="q">Q. {e(q["q_en"])}</p><p class="a">A. {e(q["a_en"])}</p>'
                   f'<p class="q" lang="ja">Q. {e(q["q_ja"])}</p><p class="a" lang="ja">A. {e(q["a_ja"])}</p></div>')
    mail = f'<p class="mail"><a href="mailto:{e(g["contact"])}">{e(g["contact"])}</a></p>'
    body = [
        '<article class="doc">',
        game_title(g, "h1"),
        stores(g),
        f'<p>{e(g["about_en"])}</p><p lang="ja">{e(g["about_ja"])}</p>',
        '<h2>Contact <span class="ja">（お問い合わせ）</span></h2>',
        f'<p>{e(g["contact_en"])}</p>{mail}<p>{e(g["contact_hint_en"])}</p>',
        f'<p lang="ja">{e(g["contact_ja"])}</p>{mail}<p lang="ja">{e(g["contact_hint_ja"])}</p>',
        '<h2>Frequently asked questions <span class="ja">（よくある質問）</span></h2>',
        *faq,
        '<h2>Privacy Policy <span class="ja">（プライバシーポリシー）</span></h2>',
        f'<p>See the <a href="/{g["slug"]}/privacy-policy/">Privacy Policy</a> page.</p>'
        f'<p lang="ja"><a href="/{g["slug"]}/privacy-policy/">プライバシーポリシー</a>のページをご覧ください。</p>',
    ]
    if g.get("press_kit"):
        body += ['<h2>Press Kit <span class="ja">（報道向け資料）</span></h2>',
                 f'<p><a href="/{g["slug"]}/press-kit/">Press Kit (English)</a> · <a href="/{g["slug"]}/press-kit/ja.html">報道向け資料（日本語）</a></p>']
    body.append("</article>")
    page(f'{g["slug"]}/index.html', f'{g["title"]} — Support', body, desc=g["short_en"])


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
            out.append(f"<h2>{e(line[3:])}</h2>")
        elif line.startswith("# "):
            flush()
            ja = bool(re.search(r"[ぁ-んァ-ン一-龥]", line[2:]))
            if out:
                out.append("</section>")
            out.append(f'<section{" lang=\"ja\"" if ja else ""}><h1>{e(line[2:])}</h1>')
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
    body = ['<article class="doc policy">', *render_policy(text),
            f'<p class="back"><a href="/{g["slug"]}/">← {e(g["title"])} Support</a></p>', "</article>"]
    page(f'{g["slug"]}/privacy-policy/index.html', f'Privacy Policy — {g["title"]}', body)


def build_404():
    body = ['<article class="doc"><h1>Page not found</h1><p>The page you are looking for is not here.</p>'
            '<p lang="ja">お探しのページは見つかりませんでした。</p><p><a href="/">YoshiGame</a></p></article>']
    page("404.html", "Page not found — " + S["name"], body)


build_home()
for g in S["games"]:
    build_support(g)
    build_policy(g)
build_404()
print("ok:", ", ".join(g["slug"] for g in S["games"]))
