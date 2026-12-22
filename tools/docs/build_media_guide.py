"""「Web広告・SNS 媒体ユーザー早見表」のPDF用HTMLを作る。
元は Claude のスライド（tools/docs/media-guide/ に deck.css・deck.json・slides/ を置く）。
python3 tools/docs/build_media_guide.py → tools/docs/media-guide.html → node tools/docs/render_doc.js media-guide
"""
import json, re
from pathlib import Path
HERE = Path(__file__).resolve().parent
SRC = HERE / 'media-guide'
ROOT = HERE.parent.parent
css = (SRC / 'deck.css').read_text(encoding='utf-8')
order = json.loads((SRC / 'deck.json').read_text(encoding='utf-8'))['order']
DARK = (ROOT / 'images/logo-wordmark.webp').as_uri()
WHITE = (ROOT / 'images/logo-wordmark-white.webp').as_uri()
pages = []
for i in order:
    h = (SRC / 'slides' / f'{i}.html').read_text(encoding='utf-8')
    h = re.sub(r'<aside>.*?</aside>', '', h, flags=re.S)
    h = re.sub(r'<x-icon[^>]*></x-icon>', '', h)
    h = h.replace('class="pg"', 'class="pgn"')
    dark = 'class="dark' in h
    h = re.sub(r'src="/_blob/[0-9a-f]+"', lambda m: f'src="{WHITE if dark else DARK}"', h)
    pages.append(f'<div class="pg">{h}</div>')
css = css.replace('.foot .pg', '.foot .pgn')
html = f'''<!DOCTYPE html><html lang="ja"><head><meta charset="utf-8"><title>Web広告・SNS 媒体ユーザー早見表</title>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Zen+Kaku+Gothic+New:wght@500;700;900&family=Barlow:wght@500;600;700&display=swap">
<style>{css}
@page {{ size: 1280px 720px; margin: 0; }}
html, body {{ margin: 0; padding: 0; }}
body {{ counter-reset: page; }}
.pg {{ width: 1280px; height: 720px; overflow: hidden; break-after: page; position: relative; }}
.pg > section {{ width: 1920px; height: 1080px; transform: scale(0.666667); transform-origin: 0 0; position: absolute; left: 0; top: 0; }}
.pop {{ animation: none !important; opacity: 1 !important; transform: none !important; }}
.ic:empty, .ci:empty {{ display: none; }}
.cover .cv-logo {{ height: 90px; }}
.ht td, .ht th {{ padding-top: 10px; padding-bottom: 10px; }}
</style></head><body>
{"".join(pages)}
</body></html>'''
(HERE / 'media-guide.html').write_text(html, encoding='utf-8')
print('pages', len(pages))
