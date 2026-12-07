# pages/*.html（ヘッダ: title/desc/out/scripts/noindex）に共通ヘッダー・フッターを付けてルートに出力する
# 使い方: python3 tools/build.py pages/*.html
import sys
SITE_URL = "https://ryuya-dot.github.io/hoshiyomi/"  # 公開URL（OGP画像の絶対URLに使用）
HEAD = '''<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
{robots}<meta name="google-site-verification" content="HLnWpJHIAFNxmXaUss-exoX6UPS7iSgAkhCmbdildZg" />
<title>{title}</title>
<meta name="description" content="{desc}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:type" content="website">
<meta property="og:image" content="{site}assets/ogp.png">
<meta property="og:url" content="{site}{out}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'><text y='.9em' font-size='90'>🔮</text></svg>">
<link rel="stylesheet" href="assets/style.css">
<script src="assets/js/config.js"></script>
<script src="assets/js/common.js"></script>
{scripts}
</head>
<body>
<header class="site"><div class="wrap">
  <a class="logo" href="index.html">🔮 <span data-site-name></span></a>
  <nav class="nav">
    <a href="horoscope.html">星座占い</a>
    <a href="tarot.html">タロット</a>
    <a href="numerology.html">数秘術・相性</a>
    <a href="learn.html">読みもの</a>
  </nav>
</div></header>
<main><div class="wrap">
'''
FOOT = '''
</div></main>
<footer class="site"><div class="wrap">
  <p><a href="https://www.threads.com/@hoshiyomi_noir" target="_blank" rel="noopener">🐈‍⬛ Threads @hoshiyomi_noir</a></p>
  <p><a href="index.html">トップ</a><a href="privacy.html">プライバシーポリシー・運営者情報</a></p>
  <p>占い結果はエンターテインメントとしてお楽しみください。<br>&copy; <span id="year"></span> <span data-site-name></span></p>
</div></footer>
</body>
</html>
'''
import re, pathlib
for src in sys.argv[1:]:
    t = pathlib.Path(src).read_text()
    meta, body = t.split("\n---\n", 1)
    kv = {k.strip(): v.strip() for k, v in (l.split(":", 1) for l in meta.strip().splitlines())}
    scripts = "\n".join(f'<script src="assets/js/{s}"></script>' for s in kv.get("scripts","").split() if s)
    out = HEAD.format(title=kv["title"], desc=kv["desc"], scripts=scripts, site=SITE_URL, robots=('<meta name="robots" content="noindex, nofollow">\n' if kv.get("noindex") else ""), out=("" if kv["out"]=="index.html" else kv["out"])) + body.strip("\n") + FOOT
    pathlib.Path(kv["out"]).write_text(out)
    print("wrote", kv["out"])
