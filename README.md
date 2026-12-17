# ta98cb250f.github.io

YoshiGame のサイト（GitHub Pages、main の直下をそのまま公開）。2026-12-17 に Google サイト（https://sites.google.com/view/yoshigame832/ ）から移した。

## ページ

| URL | 中身 | 元 |
|---|---|---|
| `/` | トップ（ゲームの一覧・お知らせ・連絡先） | `src/site.json` |
| `/<slug>/` | ゲームのサポート（紹介・ストア・連絡先・よくある質問） | `src/site.json` の `games` |
| `/<slug>/privacy-policy/` | プライバシーポリシー（英日） | `src/policies/<slug>.txt` |
| `/<slug>/press-kit/` | 報道向け資料（英 `index.html`・日 `ja.html`・ZIP） | 各ゲームのリポジトリの道具が書き出す（新聞社なら `tools/store/presskit.py`） |
| `/app-ads.txt` | AdMob の販売者の宣言（pub ID はアカウント単位で全ゲーム共通） | 手で置く |

## 直し方

1. `src/site.json` か `src/policies/<slug>.txt` を直す（HTML は手で直さない）。
2. `python3 tools/build.py` で HTML を書き出し直す（Python 3 だけで動く）。
3. コミットして main に入れると公開される（Actions は使わない）。

ポリシーの文を変えたら、文の中の「Last updated / 最終更新日」も直す。

## ゲームを足す

1. `src/site.json` の `games` に1つ足す（`slug` は URL になる。英小文字とハイフン）。
2. `src/policies/<slug>.txt` を置く（書き方は `tools/build.py` の先頭）。
3. プレスキットがあれば `press_kit: true` にし、`<slug>/press-kit/` に書き出す。
4. `python3 tools/build.py`。
5. App Store Connect の「サポート URL」「マーケティング URL」「プライバシーポリシー URL」に `https://ta98cb250f.github.io/<slug>/`・同・`…/<slug>/privacy-policy/` を入れる。AdMob は app-ads.txt をマーケティング URL のホストの直下で探す（https://support.google.com/admob/answer/9363762 ）。

## 絵の差し替え

各ゲームの絵は `assets/games/<slug>/` に置く。名前を変えずに差し替えれば、ページはそのまま新しい絵を使う。

| ファイル | 大きさ | 使う所 |
|---|---|---|
| `cover.webp` | 1600×900（16:9） | トップのカード・ゲームのページの見出しの背景・SNS の共有の絵 |
| `icon.webp` | 256×256 | カードとゲームのページのアイコン |
| `screen<N>.webp` | 縦長、幅 560 ほど | ゲームのページの「Screenshots」（`site.json` の `screens` に枚数） |
| `logo.webp` | 横 1000 ほど、透明 | トップの大きな見出し（`featured` のゲームだけ） |

2026-12-17 の汐見 OS・満ち潮の館の絵は App Store のアイコンとスクリーンショットから作った仮のもの（`cover.webp` は画面を並べた合成）。キーアートがあれば差し替える。トップの大きな見出しは `featured: true` のゲーム（今は The Paper Never Lies）で、`video` があれば電話の形の枠で流す。

## 重さの決まり

- 画像はページに出す縮小を WebP、押して開く大きな版を JPG（透明のあるロゴは PNG）にする。動画は H.264 で詰め直す。
- 1ファイル 100 MB を超えると GitHub が受け付けない。公開するサイトは 1 GB まで（https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits ）。プレスキットは 1 作 60 MB ほど。
