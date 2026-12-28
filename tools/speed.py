"""表示を速くする仕上げ。全ページのHTMLに、最後にまとめて同じ処理をかける。

tools/build_site.py の最後に呼ばれる（何度かけても結果は同じ）。
1. Googleフォントを、ページの表示を待たせない読み込み方にする
2. 大きな写真に、スマホ用の小さい版（images/s/）を用意して、画面の幅に合わせて選ばせる
3. 画面の下の方の写真は、近づいてから読み込む
4. フォームの項目名と入力欄をつなぐ（項目名を押しても入力できる、読み上げにも対応）
"""
import hashlib
import os
import re
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
OUT = 'images/s'
WIDTHS = (480, 960)
SKIP = ('tools', 'app-src', 'dashboard', 'academy', 'preview', 'demo', 'yet', 'content', '.git', '.github', 'node_modules')
FONT = re.compile(r'<link (?:rel="stylesheet" href="(https://fonts\.googleapis\.com/css2\?[^"]+)"|href="(https://fonts\.googleapis\.com/css2\?[^"]+)" rel="stylesheet")>')
FONT_DONE = re.compile(r'<link rel="stylesheet" href="(https://fonts\.googleapis\.com/css2\?[^"]+)" media="print" onload="this\.media=\'all\'"><noscript><link rel="stylesheet" href="[^"]+"></noscript>')
IMG = re.compile(r'<img\b[^>]*>')
MINE = re.compile(r' srcset="/images/s/[^"]*" sizes="[^"]*"')
SRC = re.compile(r'\bsrc="(?:https://michinari-inc\.jp)?/(images/[\w.-]+\.webp)"')
LABEL = re.compile(r'<label class="l">(.*?</label>\s*)<(input|textarea|select)\b(?![^>]*\bid=)', re.S)
_cache = {}


def variants(rel):
    """小さい版をつくり、srcset に書く一覧を返す。もとの画像が変わったら名前も変わる。"""
    if rel not in _cache:
        _cache[rel] = ''
        p = ROOT / rel
        if p.exists():
            im = Image.open(p)
            w = im.width
            tag = hashlib.md5(p.read_bytes()).hexdigest()[:6]
            parts = []
            for n in WIDTHS:
                if w < n * 1.2:
                    continue
                name = '%s/%s-%d.%s.webp' % (OUT, p.stem, n, tag)
                if not (ROOT / name).exists():
                    (ROOT / OUT).mkdir(parents=True, exist_ok=True)
                    im.convert('RGBA' if im.mode in ('RGBA', 'LA', 'P') else 'RGB').resize((n, round(im.height * n / w)), Image.LANCZOS).save(ROOT / name, 'WEBP', quality=78, method=6)
                parts.append('/%s %dw' % (name, n))
            if parts:
                _cache[rel] = ', '.join(parts + ['/%s %dw' % (rel, w)])
    return _cache[rel]


def img(m):
    t = MINE.sub('', m.group(0))
    s = SRC.search(t)
    if not s or 'srcset=' in t:
        return t
    v = variants(s.group(1))
    if 'loading=' not in t and not re.search(r'hero-img|logo-wordmark', t):
        t = t.replace('<img', '<img loading="lazy"', 1)
    if not v:
        return t
    if 'logo-wordmark' in t:
        size = '180px'
    elif 'loading="eager"' in t:          # トップの最初の画面に流れる写真
        size = '(max-width:768px) 60vw, 25vw'
    elif 'loading="lazy"' in t and ' width="' in t:   # 実際に表示する幅で選ぶ（対応していないブラウザは後ろの値）。幅の指定がない写真は小さく見積もられてぼやけるので使わない
        size = 'auto, (max-width:768px) 92vw, 50vw'
    else:
        size = '(max-width:768px) 92vw, 800px'
    return t.replace(s.group(0), s.group(0) + ' srcset="%s" sizes="%s"' % (v, size), 1)


def page(s):
    s = FONT_DONE.sub(r'<link rel="stylesheet" href="\1">', s)
    s = FONT.sub(lambda m: '<link rel="stylesheet" href="{0}" media="print" onload="this.media=\'all\'"><noscript><link rel="stylesheet" href="{0}"></noscript>'.format(m.group(1) or m.group(2)), s)
    s = IMG.sub(img, s)
    n = [0]

    def lab(m):
        n[0] += 1
        return '<label class="l" for="f-%d">%s<%s id="f-%d"' % (n[0], m.group(1), m.group(2), n[0])
    return LABEL.sub(lab, s)


def run():
    n = 0
    for dp, dns, fns in os.walk(ROOT):
        rel = os.path.relpath(dp, ROOT)
        if rel.split(os.sep)[0] in SKIP:
            dns[:] = []
            continue
        for fn in fns:
            if fn.endswith('.html'):
                p = Path(dp) / fn
                a = p.read_text(encoding='utf-8')
                b = page(a)
                if a != b:
                    p.write_text(b, encoding='utf-8')
                    n += 1
    used = {x for v in _cache.values() for x in re.findall(r'images/s/[\w.-]+', v)}
    for f in (ROOT / OUT).glob('*.webp'):
        if '%s/%s' % (OUT, f.name) not in used:
            f.unlink()
    print('speed: %d pages, %d small images' % (n, len(used)))


if __name__ == '__main__':
    run()
