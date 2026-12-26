"""韓国語（/ko/）と中国語・香港（/zh-hk/）のページを、英語版のページから作る。
あわせて、全ページのヘッダーの言語ボタン（EN / JP）を4言語の切り替えにし、
hreflang とサイトマップに ko・zh-HK を足す。

tools/build_site.py の最後に呼ばれる（build_v5.py → build_site.py の順で実行）。
訳は tools/i18n/tr.py（英語版の文言の番号 → 韓国語・中国語）。英語版の文言を変えたら、
  python3 tools/i18n/build_i18n.py --extract
で番号表（en_strings.json）を作り直し、出てきた「訳のない英文」を tr.py に足す。
"""
import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).parent))
from tr import T, EXTRA  # noqa: E402

O = 'https://michinari-inc.jp'
PAGES = ['', 'services/', 'company/', 'about/', 'contact/', 'thanks/']
# (hreflang, html lang, フォルダ, 表示名, ボタンの短い表記, og:locale, フォームに書く言語名)
LANGS = [
    ('ja', 'ja', '', '日本語', 'JP', 'ja_JP', None),
    ('en', 'en', 'en/', 'English', 'EN', 'en_US', None),
    ('ko', 'ko', 'ko/', '한국어', 'KO', 'ko_KR', 'Korean'),
    ('zh-HK', 'zh-HK', 'zh-hk/', '中文（香港）', '中文', 'zh_HK', 'Chinese (Hong Kong)'),
]
NEW = [l for l in LANGS if l[6]]
TOPS = {l[0]: '/' + l[2] for l in LANGS}
SKIP_TAGS = re.compile(r'(<script\b.*?</script>|<style\b.*?</style>|<!--.*?-->)', re.S)
ATTR = re.compile(r'\b(content|alt|aria-label|placeholder|title)="([^"]*)"')
TEXT = re.compile(r'>([^<]+)<')
EN_LINK = re.compile(r'(["\'])((?:https://michinari-inc\.jp)?)/en/((?:services/|company/|about/|contact/|thanks/)?)((?:#[^"\']*)?)\1')


def en_strings():
    return json.loads((ROOT / 'tools/i18n/en_strings.json').read_text(encoding='utf-8'))


def table(k):
    """英文 → 訳（k=0 韓国語, 1 中国語）"""
    u = en_strings()
    m = {u[i]: v[k] for i, v in T.items() if i < len(u) and v[k]}
    m.update({e: v[k] for e, v in EXTRA.items()})
    return m


def tr_text(seg, m, missing):
    def t(mo):
        raw = mo.group(1)
        key = html.unescape(raw).strip()
        if not key or key not in m:
            if re.search(r'[a-z]{3,} [a-z]{3,}', key):
                missing.add(key)
            return mo.group(0)
        lead = raw[:len(raw) - len(raw.lstrip())]
        tail = raw[len(raw.rstrip()):]
        return '>' + lead + html.escape(m[key], quote=False) + tail + '<'

    def a(mo):
        key = html.unescape(mo.group(2)).strip()
        if key in m:
            return '%s="%s"' % (mo.group(1), html.escape(m[key]))
        return mo.group(0)
    seg = TEXT.sub(t, seg)
    return ATTR.sub(a, seg)


def translate(s, lang, missing):
    code, hl, folder, _, _, loc, lname = lang
    m = table(0 if code == 'ko' else 1)
    # 1) リンク（hreflang の行は後でまとめて作り直すので触らない）
    lines = s.split('\n')
    for i, ln in enumerate(lines):
        if '<link rel="alternate"' in ln:
            continue
        lines[i] = EN_LINK.sub(lambda mo: '%s%s/%s%s%s%s' % (mo.group(1), mo.group(2), folder, mo.group(3), mo.group(4), mo.group(1)), ln)
    s = '\n'.join(lines)
    # 見出しの Company（会社案内）と、フォームの Company（会社名）を分ける
    s = s.replace('for="f-company">Company<', 'for="f-company">%s<' % ('회사명' if code == 'ko' else '公司名稱'))
    # 2) 文言（script・style・コメントの中は訳さない）
    parts = SKIP_TAGS.split(s)
    s = ''.join(p if SKIP_TAGS.fullmatch(p) else tr_text(p, m, missing) for p in parts)
    s = s.replace("'Please choose at least one service.'", "'%s'" % m['Please choose at least one service.'])
    # 強調（<em>）で分かれた見出しの、言語ごとの語順・すき間
    fix = {'ko': [('함께 <em>길</em> 을 걷습니다.', '함께 <em>길</em>을 걷습니다.')],
           'zh-HK': [('一同 <em>道路</em> 上前行。', '<em>一同</em>前行。')]}
    fix['ko'] += [('먼저 <em>무료 상담</em>.', '먼저 <em>무료 상담</em>부터.')]
    fix['zh-HK'] += [('先由 <em>免費諮詢</em>.', '先由<em>免費諮詢</em>開始。'), ('一同 <em>前行</em>.', '<em>一同</em>前行。')]
    for a, b in fix.get(code, []):
        s = s.replace(a, b)
    # 英語の語順のために残る小さな切れ端（the・カンマ・ピリオド）
    s = s.replace('<br>the <em>', '<br><em>').replace('</em>,<br>', '</em><br>')
    if code == 'zh-HK':
        s = re.sub(r'([\u3000-\u30ff\u4e00-\u9fff\uff00-\uffef]) <em>', r'\1<em>', s)
        s = s.replace('</em>.<', '</em>。<')
    # 3) 言語の印
    s = s.replace('<html lang="en">', '<html lang="%s">' % hl, 1)
    s = s.replace('content="en_US"', 'content="%s"' % loc)
    s = s.replace('name="Language" value="English"', 'name="Language" value="%s"' % lname)
    s = s.replace('(English site)', '(%s site)' % lname)
    return s


# ---------- 全ページ共通：hreflang・言語の切り替え ----------
HL_BLOCK = re.compile(r'(?:<link rel="alternate" hreflang="[^"]+" href="[^"]+">\n?)+')


def alternates(s):
    return dict(re.findall(r'<link rel="alternate" hreflang="([^"]+)" href="https://michinari-inc\.jp([^"]*)">', s))


def page_key(path):
    """/en/services/ → 'services/'（4言語そろったページなら）"""
    for l in LANGS[1:]:
        f = '/' + l[2]
        if path.startswith(f) and path[len(f):] in PAGES:
            return path[len(f):]
    return None


def fix_hreflang(s):
    alt = alternates(s)
    k = page_key(alt.get('en', ''))
    if k is None:
        return s, alt
    new = dict(alt)
    for l in NEW:
        new[l[0]] = '/' + l[2] + k
    order = ['ja', 'en', 'ko', 'zh-HK', 'x-default']
    block = ''.join('<link rel="alternate" hreflang="%s" href="%s%s">\n' % (h, O, new[h]) for h in order if h in new)
    s = HL_BLOCK.sub(lambda mo: block, s, count=1)
    return s, new


def switcher(cur, alt):
    hrefs = {l[0]: alt.get(l[0], TOPS[l[0]]) for l in LANGS}
    lab = next(l for l in LANGS if l[1] == cur)
    items = ''.join(
        '<li><a class="lsw__a" href="%s" lang="%s" hreflang="%s"%s>%s</a></li>' % (hrefs[l[0]], l[1], l[0], ' aria-current="true"' if l[1] == cur else '', l[3])
        for l in LANGS)
    return ('<!--lsw--><details class="lsw"><summary class="lng" aria-label="Language / 言語">'
            '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.6 2.6 3.8 5.6 3.8 9s-1.2 6.4-3.8 9c-2.6-2.6-3.8-5.6-3.8-9S9.4 5.6 12 3z"/></svg>'
            '%s</summary><ul class="lsw__m">%s</ul></details><!--/lsw-->') % (lab[4], items)


def drawer_langs(cur, alt, row):
    """スマホのメニュー：「Language」を押すと4言語が出る"""
    hrefs = {l[0]: alt.get(l[0], TOPS[l[0]]) for l in LANGS}
    lab = next(l for l in LANGS if l[1] == cur)
    def items(cls):
        return ''.join('<li><a class="%s" href="%s" lang="%s" hreflang="%s"%s>%s</a></li>' % (
            cls, hrefs[l[0]], l[1], l[0], ' aria-current="true"' if l[1] == cur else '', l[3]) for l in LANGS)
    if row:   # 新しいドロワー（日本語）：大項目に「Language」、押すと言語のパネル
        li = '<!--ldw--><li><button type="button" data-dw="lg"><span class="dw__lgb">Language<small>言語・%s</small></span></button></li><!--/ldw-->' % lab[3]
        panel = ('<!--ldp--><div class="dw__p" id="dw-lg" data-lv="1" aria-hidden="true"><button class="dw__back" type="button" data-dw="top">メニュートップ</button>'
                 '<p class="dw__h"><b>Language</b><span>言語を選ぶ</span></p><ul class="dw__l">%s</ul></div><!--/ldp-->') % items('dw__lga')
        return li, panel
    # 英語・韓国語・中国語のメニュー：「Language」を押すと下に開く
    return ('<!--ldw--><li class="dw__lgo"><details><summary>Language<span class="en">%s</span></summary><ul>%s</ul></details></li><!--/ldw-->'
            % (lab[3], items('dw__lga'))), ''


LNG_A = re.compile(r'<!--lsw-->.*?<!--/lsw-->|<a class="lng" [^>]*>[^<]*</a>', re.S)
DW_JA = re.compile(r'<!--ldw-->.*?<!--/ldw-->|<li><a href="/en/" lang="en" hreflang="en">English</a></li>', re.S)
DW_EN = re.compile(r'<!--ldw-->.*?<!--/ldw-->|<li><a href="/" lang="ja" hreflang="ja">日本語サイト<span class="en">JAPANESE</span></a></li>', re.S)


# 日本語版のページ → 英語版などの同じページ（hreflang がまだ無い日本語のページに足す）
JA_PAGES = {'/': '', '/service/': 'services/', '/company/': 'company/', '/about/': 'about/', '/contact/': 'contact/'}


def add_ja_hreflang(s):
    if '<link rel="alternate" hreflang=' in s:
        return s
    mo = re.search(r'<link rel="canonical" href="https://michinari-inc\.jp([^"]*)">', s)
    if not mo or mo.group(1) not in JA_PAGES or not s.startswith(('<!DOCTYPE html>\n<html lang="ja"', '<!doctype html>\n<html lang="ja"')):
        return s
    k = JA_PAGES[mo.group(1)]
    alt = {'ja': mo.group(1), 'en': '/en/' + k}
    block = ''.join('<link rel="alternate" hreflang="%s" href="%s%s">\n' % (h, O, alt[h]) for h in ['ja', 'en']) + \
        '<link rel="alternate" hreflang="x-default" href="%s%s">\n' % (O, mo.group(1))
    return s.replace(mo.group(0), mo.group(0) + '\n' + block.rstrip('\n'), 1)


def fix_page(s):
    s = add_ja_hreflang(s)
    s, alt = fix_hreflang(s)
    mo = re.search(r'<html lang="([^"]+)"', s)
    cur = mo.group(1) if mo else 'ja'
    if cur not in [l[1] for l in LANGS]:
        cur = 'ja'
    # 前回入れた切り替えは一度もとのボタンに戻してから入れ直す（何度実行しても同じになる）
    s = re.sub(r'<!--lsw-->.*?<!--/lsw-->', '<a class="lng" href="/">JP</a>', s, flags=re.S)
    s = re.sub(r'<!--ldp-->.*?<!--/ldp-->', '', s, flags=re.S)
    new_dw = 'class="dw__p' in s
    li, panel = drawer_langs(cur, alt, new_dw)
    s = (DW_JA if new_dw else DW_EN).sub(lambda m: li, s, count=1)
    if panel:
        s = s.replace('<div class="dw__p" id="dw-sv" ', panel + '<div class="dw__p" id="dw-sv" ', 1)
    s = LNG_A.sub(lambda m: switcher(cur, alt), s, count=1)
    return s


def fix_sitemap():
    p = ROOT / 'sitemap.xml'
    s = p.read_text(encoding='utf-8')
    blocks = re.findall(r'  <url>.*?</url>\n', s, re.S)
    out = []
    for b in blocks:
        en = re.search(r'hreflang="en" href="https://michinari-inc\.jp([^"]*)"', b)
        k = page_key(en.group(1)) if en else None
        if k is None:
            out.append(b)
            continue
        def alt_lines(b):
            add = ''.join('    <xhtml:link rel="alternate" hreflang="%s" href="%s/%s%s"/>\n' % (l[0], O, l[2], k) for l in NEW)
            return re.sub(r'(    <xhtml:link rel="alternate" hreflang="en"[^\n]*\n)', lambda m: m.group(1) + add, b, count=1)
        b = alt_lines(b)
        out.append(b)
        if '/en/' + k in re.search(r'<loc>([^<]*)</loc>', b).group(1):
            for l in NEW:
                if k == 'thanks/':
                    continue
                out.append(re.sub(r'<loc>[^<]*</loc>', '<loc>%s/%s%s</loc>' % (O, l[2], k), b, count=1))
    head, _, _ = s.partition('  <url>')
    p.write_text(head + ''.join(out) + '</urlset>\n', encoding='utf-8')


def build():
    missing = set()
    n = 0
    for lang in NEW:
        for k in PAGES:
            src = ROOT / 'en' / k / 'index.html'
            if not src.exists():
                continue
            dst = ROOT / lang[2] / k / 'index.html'
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_text(translate(src.read_text(encoding='utf-8'), lang, missing), encoding='utf-8')
            n += 1
    m = 0
    for f in ROOT.rglob('*.html'):
        rel = f.relative_to(ROOT).as_posix()
        if rel.startswith(('tools/', 'node_modules/', '.git/', 'japan/')):
            continue
        s = f.read_text(encoding='utf-8')
        if 'class="lng"' not in s and '<link rel="alternate"' not in s:
            continue
        t = fix_page(s)
        if t != s:
            f.write_text(t, encoding='utf-8')
            m += 1
    if (ROOT / 'sitemap.xml').exists():
        fix_sitemap()
    if missing:
        print('i18n: 訳のない英文 %d 件（tools/i18n/tr.py に足す）:' % len(missing))
        for x in sorted(missing):
            print('  -', x[:100])
    print('i18n: %d pages (ko, zh-hk), language switcher on %d pages' % (n, m))


def extract():
    """英語版6ページの文言を番号表 en_strings.json に書き出す（既存の番号は変えず、新しい文を後ろに足す）"""
    u = en_strings()
    seen = set(u)
    for k in PAGES:
        s = (ROOT / 'en' / k / 'index.html').read_text(encoding='utf-8')
        for p in SKIP_TAGS.split(s):
            if SKIP_TAGS.fullmatch(p):
                continue
            for x in [html.unescape(t).strip() for t in TEXT.findall(p)] + [html.unescape(v).strip() for _, v in ATTR.findall(p)]:
                if x and x not in seen:
                    seen.add(x)
                    u.append(x)
    (ROOT / 'tools/i18n/en_strings.json').write_text(json.dumps(u, ensure_ascii=False, indent=0), encoding='utf-8')
    print('en_strings.json: %d strings' % len(u))


if __name__ == '__main__':
    extract() if '--extract' in sys.argv else build()
