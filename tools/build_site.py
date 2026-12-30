#!/usr/bin/env python3
"""MICHINARI HP の静的ページ生成スクリプト。

content/news.json（お知らせ）と content/site.json（会社・代表の情報）から、次を作り直します。
  - /news/ と /news/<slug>/（日本語）、/en/news/ と /en/news/<slug>/（英語）
  - /about/・/en/about/（会社情報）、/privacy/（プライバシーポリシー）
  - assets/site.css・assets/site-en.css（index.html の <style> をそのまま書き出したもの）
  - images/og/news-<slug>.jpg（SNSで共有したときの画像 1200x630）
  - index.html・en/index.html の NEWS 配列と、<head> の hreflang・構造化データ
  - sitemap.xml

使い方：リポジトリのルートで  python3 tools/build_site.py
"""
import json, os, re, html, datetime, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = json.loads((ROOT / 'content/site.json').read_text(encoding='utf-8'))
NEWS = json.loads((ROOT / 'content/news.json').read_text(encoding='utf-8'))
NEWS.sort(key=lambda n: n['date'], reverse=True)
O = SITE['origin'].rstrip('/')
GA4 = """<!-- Google tag (gtag.js) -->
<script async src="https://www.googletagmanager.com/gtag/js?id=G-S1H3SGD2XF"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){dataLayer.push(arguments);}
  gtag('js', new Date());

  // 自分（社内）のアクセス、自動操作のブラウザ、本番以外（github.ioのプレビュー）は数えない。?mn_internal=1 で開くとその端末は以後数えない（?mn_internal=0 で戻す）
  (function(){try{var k='mn_internal',q=location.search;if(/[?&]mn_internal=1/.test(q))localStorage.setItem(k,'1');if(/[?&]mn_internal=0/.test(q))localStorage.removeItem(k);if(localStorage.getItem(k)==='1'||navigator.webdriver||location.hostname!=='michinari-inc.jp')window['ga-disable-G-S1H3SGD2XF']=true;}catch(e){}})();
  gtag('config', 'G-S1H3SGD2XF');
</script>"""
ORG_ID = O + '/#organization'
PERSON_ID = O + '/#person'
e = lambda s: html.escape(str(s), quote=True)


def write(rel, text):
    p = ROOT / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding='utf-8')


def jd(d):  # 2026-11-01 -> 2026.11.01
    return d.replace('-', '.')


def iso(d):
    return d + 'T09:00:00+09:00'


def news_url(n, lang):
    return ('/news/' if lang == 'ja' else '/en/news/') + n['slug'] + '/'


# ---------- 構造化データ ----------
def org_person(lang):
    org = SITE['org']; per = SITE['person']; same = [u for u in SITE['sameAs'] if u]
    o = {"@type": "Organization", "@id": ORG_ID, "name": org['name'], "alternateName": org['alternateName'],
         "url": O + '/', "logo": {"@type": "ImageObject", "url": org['logo']},
         "description": org['description_ja' if lang == 'ja' else 'description_en'],
         "founder": {"@id": PERSON_ID}}
    if org.get('legalName_ja'): o["legalName"] = org['legalName_ja' if lang == 'ja' else 'legalName_en']
    if org.get('knowsAbout'): o["knowsAbout"] = org['knowsAbout']
    if same: o["sameAs"] = same
    if org.get('foundingDate'): o["foundingDate"] = org['foundingDate']
    if org.get('email'): o["email"] = org['email']
    addr = org.get('address_ja' if lang == 'ja' else 'address_en')
    if org.get('streetAddress_ja'):
        k = 'ja' if lang == 'ja' else 'en'
        o["address"] = {"@type": "PostalAddress", "postalCode": org['postalCode'], "addressRegion": org['addressRegion_' + k],
                        "addressLocality": org['addressLocality_' + k], "streetAddress": org['streetAddress_' + k], "addressCountry": "JP"}
    elif addr: o["address"] = {"@type": "PostalAddress", "addressLocality": addr, "addressCountry": "JP"}
    p = {"@type": "Person", "@id": PERSON_ID,
         "name": per['name'] if lang == 'ja' else per['alternateName'],
         "alternateName": per['alternateName'] if lang == 'ja' else per['name'],
         "jobTitle": per['jobTitle_ja' if lang == 'ja' else 'jobTitle_en'], "worksFor": {"@id": ORG_ID}}
    if same: p["sameAs"] = same
    return [o, p]


def ld(objs):
    return '<script type="application/ld+json">\n' + json.dumps({"@context": "https://schema.org", "@graph": objs}, ensure_ascii=False, indent=2) + '\n</script>'


def crumbs(items):
    return {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": O + u} for i, (n, u) in enumerate(items)]}


def verification():
    v = SITE.get('verification', {}); out = []
    if v.get('google'): out.append('<meta name="google-site-verification" content="%s">' % e(v['google']))
    if v.get('bing'): out.append('<meta name="msvalidate.01" content="%s">' % e(v['bing']))
    return '\n'.join(out)


def hreflang(ja, en):
    out = []
    if ja: out.append('<link rel="alternate" hreflang="ja" href="%s">' % (O + ja))
    if en: out.append('<link rel="alternate" hreflang="en" href="%s">' % (O + en))
    out.append('<link rel="alternate" hreflang="x-default" href="%s">' % (O + (ja or en)))
    return '\n'.join(out)


# ---------- index.html からの共通部品 ----------
def read_top(lang):
    # 日本語のトップは tools/build_v5.py で作る新デザイン。コラム等のヘッダー・フッター・CSSは旧トップ（tools/legacy_top.html）から取る
    return (ROOT / ('tools/legacy_top.html' if lang == 'ja' else 'tools/legacy_top_en.html')).read_text(encoding='utf-8')


# 旧トップ（1ページ型）の #リンク → 新しいページ（tools/build_v5.py の OLD_HASH と同じ）
OLD_HASH = {"services": "/service/", "service-cmo": "/service/marketing/", "service-web": "/service/homepage/",
            "service-dx": "/service/ai/", "service-newbiz": "/service/newbiz/", "about": "/company/",
            "members": "/company/", "message": "/company/greeting/", "philosophy": "/company/vision/",
            "flow": "/service/", "contact": "/contact/"}


def relink_ja(s):
    s = re.sub(r'href="/#top"', 'href="/"', s)
    return re.sub(r'href="/#([a-z-]+)"', lambda m: 'href="%s"' % OLD_HASH.get(m.group(1), '/#' + m.group(1)), s)


def extract(lang):
    s = read_top(lang)
    css = re.search(r'<style>\n(.*?)</style>', s, re.S).group(1)
    write('assets/site.css' if lang == 'ja' else 'assets/site-en.css', '/* index.html の <style> から tools/build_site.py が書き出したもの。直接編集しないでください */\n' + css)
    header = re.search(r'<header class="site-header">.*?</header>', s, re.S).group(0)
    footer = re.search(r'<footer class="site-footer shell">.*?</footer>', s, re.S).group(0)
    return header, footer


def absolutize(frag, lang):
    base = '/' if lang == 'ja' else '/en/'
    frag = re.sub(r'href="#top"', 'href="%s"' % base, frag)
    frag = re.sub(r'href="#([^"]+)"', lambda m: 'href="%s#%s"' % (base, m.group(1)), frag)
    frag = re.sub(r'src="(?:\.\./)?images/', 'src="/images/', frag)
    return frag


def chrome(lang, ja_url, en_url, nav=None):
    header, footer = extract(lang)
    header = absolutize(header, lang); footer = absolutize(footer, lang)
    sw = ('<div class="lang-sw" aria-label="%s">' % ('言語の切り替え' if lang == 'ja' else 'Language')) + \
         ('<a href="%s" data-lang="ja" %slang="ja">JP</a><span aria-hidden="true">/</span>' % (ja_url or '/', 'aria-current="true" ' if lang == 'ja' else '')) + \
         ('<a href="%s" data-lang="en" %slang="en">EN</a></div>' % (en_url or '/en/', 'aria-current="true" ' if lang == 'en' else ''))
    header = re.sub(r'<div class="lang-sw".*?</div>', sw, header, count=1, flags=re.S)
    if nav:
        header = header.replace('data-nav="%s"' % nav, 'data-nav="%s" aria-current="page"' % nav, 1)
    return header, footer


SCRIPT = """<script>
(function(){var btn=document.getElementById('menu-btn'),nav=document.getElementById('gnav');if(!btn||!nav)return;
  var L=document.documentElement.lang==='en'?['Menu','Close']:['メニュー','閉じる'];
  function close(){nav.classList.remove('open');btn.setAttribute('aria-expanded','false');btn.textContent=L[0];}
  btn.addEventListener('click',function(){var o=!nav.classList.contains('open');nav.classList.toggle('open',o);btn.setAttribute('aria-expanded',String(o));btn.textContent=o?L[1]:L[0];});
  document.addEventListener('keydown',function(e){if(e.key==='Escape'&&nav.classList.contains('open')){close();btn.focus();}});
})();
/* アクセス解析（GA4）は assets/v5/main.js にまとめた（二重計測を防ぐ） */
</script>"""

EXTRA_CSS = """<style>
/* 静的ページ用の小さな追加（見た目は index.html と同じ） */
.static-main{padding-top:8px}
.legal h2{margin-top:36px;font-size:19px;font-weight:900;padding-left:14px;border-left:4px solid var(--red)}
.legal p,.legal li{font-size:15.5px;line-height:2}
.legal p{margin-top:12px}
.legal ul,.legal ol{margin-top:10px;padding-left:1.4em}
.legal ul{list-style:disc}.legal ol{list-style:decimal}
.legal .todo{background:#fff4d6;border-radius:4px;padding:0 4px}
.news-list .nthumb img{width:100%;height:100%;object-fit:cover}
.article .body .nlink{margin-top:16px;background:#f4f6f9;border-radius:8px;padding:12px 16px;font-weight:700}
.article .body .nlink a{color:var(--ink)}
</style>"""


def page(lang, title, desc, path, ja_url, en_url, body, ld_objs, og_image, og_type='website', nav=None, published=None, noindex=False):
    header, footer = chrome(lang, ja_url, en_url, nav)
    css = '/assets/site.css' if lang == 'ja' else '/assets/site-en.css'
    meta_pub = ''
    if published:
        meta_pub = '\n<meta property="article:published_time" content="%s">' % iso(published)
    out = """<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
{ga4}
<title>{title}</title>
<link rel="icon" href="/favicon.ico" sizes="any">
<link rel="icon" type="image/png" href="/favicon-32.png" sizes="32x32">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="manifest" href="/site.webmanifest">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="description" content="{desc}">{robots}
<link rel="canonical" href="{url}">
{hreflang}
<meta property="og:type" content="{og_type}">
<meta property="og:site_name" content="MICHINARI">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{og_image}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:locale" content="{locale}">{meta_pub}
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:site" content="@shuji2000_jp">
<meta name="twitter:title" content="{title}">
<meta name="twitter:description" content="{desc}">
<meta name="twitter:image" content="{og_image}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500&display=swap">
<link rel="stylesheet" href="{css}">
{extra}
{ld}
</head>
<body>
{header}

<main class="shell static-main"><div class="inner stack">
{body}
</div></main>

{footer}
{script}
</body>
</html>
""".format(lang=lang, ga4=GA4, title=e(title), desc=e(desc), url=O + path, hreflang=hreflang(ja_url, en_url),
           og_type=og_type, og_image=og_image, locale='ja_JP' if lang == 'ja' else 'en_US', meta_pub=meta_pub,
           css=css, extra=EXTRA_CSS, ld=ld(ld_objs), header=header, body=body, footer=footer, script=SCRIPT,
           robots='\n<meta name="robots" content="noindex">' if noindex else '')
    if lang == 'ja':
        out = relink_ja(v5_skin(out, path))
    else:
        out = relink_en(v5_skin(out, path, 'en'))
    return out


# ---------- 日本語ページを新デザイン（tools/build_v5.py のトップと同じヘッダー・フッター・色）にそろえる ----------
SECTION_EN = [('/column/', 'COLUMN', 'コラム'), ('/news/', 'NEWS', 'お知らせ'), ('/about/', 'COMPANY', '会社情報'),
              ('/privacy/', 'PRIVACY', 'プライバシーポリシー'), ('/shindan/', 'CHECK', '無料診断')]
TRI = '<svg viewBox="0 0 100 100"><path d="M22 12 L88 50 L22 88 Z"/></svg>'


SECTION_EN_EN = [('/en/news/', 'NEWS', 'News'), ('/en/about/', 'COMPANY', 'Company information')]
# 旧英語トップ（1ページ型）の #リンク → 新しい英語ページ（tools/build_v5_en.py の EN_OLD_HASH と同じ考え方）
EN_HASH = {"top": "/en/", "services": "/en/services/", "contact": "/en/contact/", "contact-form": "/en/contact/",
           "about": "/en/company/", "sec-company": "/en/company/", "sec-message": "/en/company/#message", "all-news": "/en/news/"}


def relink_en(s):
    return re.sub(r'href="/en/#([a-z-]+)"', lambda m: 'href="%s"' % EN_HASH.get(m.group(1), '/en/'), s)


def v5_chrome(lang='ja'):
    s = (ROOT / ('index.html' if lang == 'ja' else 'en/index.html')).read_text(encoding='utf-8')
    b = re.search(r'<body[^>]*>', s)
    head = s[b.end():s.index('<main id="top">')]
    foot = s[s.index('</main>') + len('</main>'):s.index('<script src="/assets/v5/main.js">')]
    return head.strip(), foot.strip()


def v5_skin(out, path, lang='ja'):
    top = ROOT / ('index.html' if lang == 'ja' else 'en/index.html')
    if not top.exists() or 'class="hd"' not in top.read_text(encoding='utf-8'):
        return out
    head, foot = v5_chrome(lang)
    en, ja = next(((e2, j) for pre, e2, j in (SECTION_EN if lang == 'ja' else SECTION_EN_EN) if path.startswith(pre)), ('MICHINARI', ''))
    # 一覧ページ（お知らせ・コラム・会社情報など）は帯の見出しと本文の見出しが同じになるので、本文側を消して帯を h1 にする
    lst = path in [pre for pre, _, _ in (SECTION_EN if lang == 'ja' else SECTION_EN_EN)]
    if lst:
        out = re.sub(r'<h1[^>]*>.*?</h1>', '', out, count=1, flags=re.S)
    tag = 'h1' if lst else 'p'
    hero = ('<section class="ph-hero ph-hero--s">\n'
            '  <div class="hero__line" aria-hidden="true"><svg id="sky1" viewBox="0 0 1400 360" preserveAspectRatio="xMidYMax slice"></svg></div>\n'
            '  <div class="pl bob" style="right:6%%;top:110px;width:clamp(70px,10vw,150px);height:clamp(70px,10vw,150px);--rot:-16deg" aria-hidden="true">%s</div>\n'
            '  <div class="wrap"><%s class="hh"><b>%s</b>%s<span class="hh-ja">%s</span></%s></div>\n</section>') % (TRI, tag, en[0], en[1:], ja, tag)
    out = re.sub(r'<body>.*?<main class="shell static-main">', lambda m: '<body class="v5%s">\n' % ('' if lang == 'ja' else ' en-site') + head + '\n<main id="top">\n' + hero + '\n<section class="sec bg-c lg"><div class="wrap"><div class="shell static-main">', out, count=1, flags=re.S)
    out = re.sub(r'</main>.*?(<script>)', lambda m: '</div></div></section>\n</main>\n' + foot + '\n<script src="/assets/v5/main.js"></script>\n' + m.group(1), out, count=1, flags=re.S)
    css = '/assets/site.css' if lang == 'ja' else '/assets/site-en.css'
    out = out.replace('<link rel="stylesheet" href="%s">' % css,
                      '<link rel="stylesheet" href="%s">\n' % css +
                      '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Barlow:wght@500;600;700&family=Zen+Kaku+Gothic+New:wght@500;700;900&display=swap">\n'
                      '<link rel="stylesheet" href="/assets/v5/base.css">\n<link rel="stylesheet" href="/assets/v5/sub.css">\n<link rel="stylesheet" href="/assets/v5/legacy.css">', 1)
    return out


# ---------- お知らせ ----------
def thumb_html(t, cat, lang, big=False):
    t = t or {}; cls = 'nthumb' + (' big' if big else '')
    if t.get('img'):
        lbl = '<span class="lbl">%s</span>' % e(t['label']) if t.get('label') else ''
        return '<div class="%s is-img%s"><img src="/%s" alt="" loading="lazy">%s</div>' % (cls, ' sq' if t.get('square') else '', t['img'], lbl)
    return '<div class="%s is-def"><img class="mk" src="/images/logo-wordmark.webp" alt=""><span>News Release</span></div>' % cls


def cat_class(c):
    return {'レポート': 'cat c-report', '代表コラム': 'cat c-col', '実績紹介': 'cat c-works', 'Report': 'cat c-report', 'Founder’s Column': 'cat c-col'}.get(c, 'cat')


def body_html(blocks):
    out = []
    for b in blocks:
        k, v = b[0], b[1]
        if k == 'h': out.append('<h2>%s</h2>' % e(v))
        elif k == 'ul': out.append('<ul>%s</ul>' % ''.join('<li>%s</li>' % e(x) for x in v))
        elif k == 'memo': out.append('<p class="memo">%s</p>' % e(v))
        elif k == 'img': out.append('<p class="nfig"><img src="%s" alt="%s" width="%d" height="%d" loading="lazy"></p>' % (e(v[0]), e(v[1]), v[2], v[3]))
        elif k == 'link': out.append('<p class="nlink"><a href="%s">%s →</a></p>' % (e(v[1]), e(v[0])))
        else: out.append('<p>%s</p>' % e(v))
    return '\n'.join(out)


def og_image(n):
    """お知らせのサムネイルから 1200x630 のJPEGを作る（なければサイト共通のOGP）"""
    t = (n.get('ja') or {}).get('thumb') or {}
    src = ROOT / t['img'] if t.get('img') else None
    if not src or not src.exists():
        return O + '/images/ogp.jpg'
    out = 'images/og/news-%s.jpg' % n['slug']
    try:
        from PIL import Image
        im = Image.open(src).convert('RGB')
        W, H = 1200, 630
        if t.get('square'):
            canvas = Image.new('RGB', (W, H), (255, 255, 255))
            im.thumbnail((H, H)); canvas.paste(im, ((W - im.width) // 2, (H - im.height) // 2))
        else:
            r = max(W / im.width, H / im.height)
            im = im.resize((round(im.width * r), round(im.height * r)))
            l, tp = (im.width - W) // 2, (im.height - H) // 2
            canvas = im.crop((l, tp, l + W, tp + H))
        (ROOT / out).parent.mkdir(parents=True, exist_ok=True)
        canvas.save(ROOT / out, 'JPEG', quality=85)
    except ImportError:
        if not (ROOT / out).exists():
            return O + '/images/ogp.jpg'
    return O + '/' + out


T = {
    'ja': dict(top='TOP', news='お知らせ', list_lead='MICHINARI（ミチナリ）からのお知らせ、実務に役立つレポート、<br>代表・河本修司のコラムを掲載しています。',
               back='お知らせ一覧へ戻る', cta='この内容について相談する', list_title='お知らせ一覧｜MICHINARI（ミチナリ）',
               list_desc='MICHINARI（ミチナリ）代表・河本修司（Shuji Kawamoto）からのお知らせ一覧。サービスや活動の最新情報、Webマーケティングに関するレポートやコラムを掲載しています。',
               head_alt='窓辺のデスクに置かれたノートPCとコーヒー', suffix='｜MICHINARI（ミチナリ）', contact='/#contact'),
    'en': dict(top='TOP', news='News', list_lead='News, practical reports and columns by our founder, Shuji Kawamoto (河本修司).',
               back='Back to all news', cta='Talk to us about this', list_title='News | MICHINARI (ミチナリ)',
               list_desc='News from MICHINARI (ミチナリ), led by founder Shuji Kawamoto (河本修司): updates on our services and activities, plus reports and columns on digital marketing.',
               head_alt='A laptop and coffee on a desk by the window', suffix=' | MICHINARI (ミチナリ)', contact='/en/contact/'),
}


def news_item_li(n, lang):
    c = n[lang]
    return ('<li><a href="%s">%s<div class="nmain"><div class="nmeta"><time datetime="%s">%s</time><span class="%s">%s</span></div>'
            '<span class="t">%s</span></div></a></li>') % (news_url(n, lang), thumb_html(c.get('thumb'), c.get('cat'), lang), n['date'], jd(n['date']),
                                                         cat_class(c['cat']), e(c['cat']), e(c['title']))


def build_news(lang):
    t = T[lang]; items = [n for n in NEWS if n.get(lang) and n[lang].get('title')]
    home = '/' if lang == 'ja' else '/en/'
    list_path = home + 'news/'
    # 一覧
    body = """  <div class="ax-top bleed">
    <section class="ax-head">
      <div class="ax-wrap ax-head-in">
        <div><p class="crumb"><a href="{home}">{top}</a> / {news}</p><h1>{news}<span>/</span><small>News</small></h1></div>
        <p>{lead}</p>
      </div>
    </section>
    <div class="ax-photo"><img src="/images/head-news.webp" width="1600" height="800" alt="{alt}" loading="lazy"></div>
  </div>
  <section class="panel block">
    <ul class="news-list">
{lis}
    </ul>
  </section>""".format(home=home, top=t['top'], news=t['news'], lead=t['list_lead'], alt=t['head_alt'],
                       lis='\n'.join('      ' + news_item_li(n, lang) for n in items))
    objs = [{"@type": "CollectionPage", "@id": O + list_path, "url": O + list_path, "name": t['list_title'],
             "inLanguage": lang, "isPartOf": {"@id": O + '/#website'},
             "mainEntity": {"@type": "ItemList", "itemListElement": [
                 {"@type": "ListItem", "position": i + 1, "url": O + news_url(n, lang)} for i, n in enumerate(items)]}},
            crumbs([(t['top'], home), (t['news'], list_path)])]
    write(list_path.lstrip('/') + 'index.html',
          page(lang, t['list_title'], t['list_desc'], list_path, '/news/', '/en/news/', body, objs, O + '/images/ogp.jpg', nav='news'))
    # 個別
    for n in items:
        c = n[lang]; path = news_url(n, lang); img = og_image(n)
        other = 'en' if lang == 'ja' else 'ja'
        ja_u = news_url(n, 'ja') if n.get('ja', {}).get('title') else None
        en_u = news_url(n, 'en') if n.get('en', {}).get('title') else None
        art = """  <section class="panel block"><p class="crumb" style="margin:0 0 8px"><a href="{home}">{top}</a> / <a href="{lp}">{news}</a> / <span>{title}</span></p>
  <article class="article">
{thumb}
<div class="article-meta"><time datetime="{iso}">{date}</time><span class="{cc}">{cat}</span></div>
<h1>{title}</h1>
<div class="body">
{body}
</div>
<div class="article-foot"><a class="back" href="{lp}">{back}</a><a class="btn btn-orange" href="{contact}">{cta}</a></div>
  </article></section>""".format(home=home, top=t['top'], lp=list_path, news=t['news'], title=e(c['title']),
                                 thumb=thumb_html(c.get('thumb'), c['cat'], lang, True), iso=iso(n['date']), date=jd(n['date']),
                                 cc=cat_class(c['cat']), cat=e(c['cat']), body=body_html(c['body']), back=t['back'],
                                 contact=t['contact'], cta=t['cta'])
        objs = [{"@type": "NewsArticle", "@id": O + path + '#article', "mainEntityOfPage": O + path, "headline": c['title'][:110],
                 "description": c['description'], "image": [img], "datePublished": iso(n['date']),
                 "dateModified": iso(n.get('updated') or n['date']), "inLanguage": lang,
                 "author": {"@type": "Person", "@id": PERSON_ID, "name": SITE['person']['name'] if lang == 'ja' else SITE['person']['alternateName'], "url": O + home},
                 "publisher": {"@type": "Organization", "@id": ORG_ID, "name": SITE['org']['name'],
                               "logo": {"@type": "ImageObject", "url": SITE['org']['logo']}}},
                crumbs([(t['top'], home), (t['news'], list_path), (c['title'], path)])]
        write(path.lstrip('/') + 'index.html',
              page(lang, c['title'] + t['suffix'], c['description'], path, ja_u, en_u, art, objs, img,
                   og_type='article', nav='news', published=n['date']))
    return items


# ---------- 会社情報・プライバシーポリシー ----------
def fmt_date_ja(iso):
    y, m, d = (int(x) for x in iso.split('-'))
    return '%d年%d月%d日' % (y, m, d)


def fmt_date_en(iso):
    import datetime
    return datetime.date(*(int(x) for x in iso.split('-'))).strftime('%B %-d, %Y')


def todo(s):
    return '<span class="todo">%s</span>' % s


def build_about(lang):
    org = SITE['org']; home = '/' if lang == 'ja' else '/en/'
    path = home + 'about/'
    if lang == 'ja':
        rows = [('名称', '株式会社MICHINARI（ミチナリ）'), ('代表者', '代表取締役　河本修司（Shuji Kawamoto）'), ('設立', '2026年12月25日（同日、法務局へ設立の登記を申請）'), ('資本金', '100万円'),
                ('事業内容', '<ul><li>マーケティング支援・内製化支援（担当者の育成を含む）</li><li>Web集客支援（ホームページ・広告・LINEの制作と運用）</li><li>AIによる業務改善</li><li>新規事業支援</li></ul>'),
                ('所在地', e(org['address_ja']) if org.get('address_ja') else todo('【所在地：公開する範囲を記入】')),
                ('対応地域', '東京・広島・福岡を中心に、全国に対応（打ち合わせはオンラインでも行います）'),
                ('開業（個人事業）', fmt_date_ja(org['soleStartDate']) if org.get('soleStartDate') else todo('【開業年月を記入】')),
                ('お問い合わせ', '<a href="/#contact">お問い合わせフォーム</a>／<a href="https://lin.ee/5DKzvf8P" target="_blank" rel="noopener">公式LINE ↗</a>' + (('／<a href="mailto:%s">%s</a>' % (e(org['email']), e(org['email']))) if org.get('email') else '')),
                ('関連リンク', '<a href="https://note.com/shuji2000_jp" target="_blank" rel="noopener">note ↗</a>／<a href="https://x.com/shuji2000_jp" target="_blank" rel="noopener">X ↗</a>／<a href="https://www.threads.com/@michinari_cmo" target="_blank" rel="noopener">Threads ↗</a>')]
        title = '会社情報｜MICHINARI（ミチナリ）'
        desc = '株式会社MICHINARI（ミチナリ）の会社情報。代表・河本修司（Shuji Kawamoto）。マーケティング支援、Web集客支援（ホームページ・広告・LINE）、AIによる業務改善、新規事業支援を行っています。'
        h1, sm, lead, crumb = '会社情報', 'Company', '株式会社MICHINARI（ミチナリ）代表取締役・河本修司（Shuji Kawamoto）', 'TOP'
    else:
        rows = [('Company name', 'MICHINARI Inc. (株式会社MICHINARI)'), ('Representative', 'Shuji Kawamoto (河本修司), Representative Director'), ('Incorporated', 'December 25, 2026 (registration filed with the Legal Affairs Bureau the same day)'), ('Capital', '¥1,000,000'),
                ('Services', '<ul><li>Marketing support and in-house team building</li><li>Web marketing (website production and operation, web advertising, LINE official account)</li><li>AI for operations</li><li>New business support</li></ul>'),
                ('Location', e(org['address_en']) if org.get('address_en') else todo('[Location: enter what you want to publish]')),
                ('Service area', 'Tokyo, Hiroshima and Fukuoka, and anywhere in Japan (meetings online as well)'),
                ('Started (sole proprietorship)', fmt_date_en(org['soleStartDate']) if org.get('soleStartDate') else todo('[Enter month and year]')),
                ('Contact', '<a href="/en/contact/">Contact form</a>' + ((' / <a href="mailto:%s">%s</a>' % (e(org['email']), e(org['email']))) if org.get('email') else ''))]
        title = 'Company information | MICHINARI (ミチナリ)'
        desc = 'Company information for MICHINARI Inc. (株式会社MICHINARI), led by Shuji Kawamoto (河本修司): marketing support, web marketing, AI for operations and new business support.'
        h1, sm, lead, crumb = 'Company information', 'About', 'MICHINARI Inc. — Representative Director: Shuji Kawamoto (河本修司)', 'TOP'
    dl = '\n'.join('        <div><dt>%s</dt><dd>%s</dd></div>' % r for r in rows)
    body = """  <div class="ax-top bleed">
    <section class="ax-head">
      <div class="ax-wrap ax-head-in">
        <div><p class="crumb"><a href="{home}">{crumb}</a> / {h1}</p><h1>{h1}<span>/</span><small>{sm}</small></h1></div>
        <p>{lead}</p>
      </div>
    </section>
  </div>
  <section class="ax-sec bleed" id="sec-company">
    <div class="ax-wrap">
      <dl class="ax-table">
{dl}
      </dl>
    </div>
  </section>""".format(home=home, crumb=crumb, h1=h1, sm=sm, lead=lead, dl=dl)
    objs = org_person(lang) + [{"@type": "AboutPage", "@id": O + path, "url": O + path, "name": title, "inLanguage": lang,
                                "about": {"@id": ORG_ID}}, crumbs([('TOP', home), (h1, path)])]
    write(path.lstrip('/') + 'index.html', page(lang, title, desc, path, '/about/', '/en/about/', body, objs, O + '/images/ogp.jpg', nav='about'))


def build_privacy():
    org = SITE['org']; path = '/privacy/'
    addr = e(org['address_ja']) if org.get('address_ja') else todo('【所在地を記入】')
    contact = ('メール：<a href="mailto:%s">%s</a>' % (e(org['email']), e(org['email']))) if org.get('email') else '公式LINE：<a href="https://lin.ee/5DKzvf8P" target="_blank" rel="noopener">https://lin.ee/5DKzvf8P</a>'
    body = """  <div class="ax-top bleed">
    <section class="ax-head">
      <div class="ax-wrap ax-head-in">
        <div><p class="crumb"><a href="/">TOP</a> / プライバシーポリシー</p><h1>プライバシーポリシー<span>/</span><small>Privacy Policy</small></h1></div>
        <p>株式会社MICHINARI（ミチナリ）における個人情報の取り扱いについて</p>
      </div>
    </section>
  </div>
  <section class="panel block"><div class="article legal">
<p>株式会社MICHINARI（ミチナリ）（以下「当社」）は、個人情報の保護に関する法律（以下「個人情報保護法」）その他の関係法令を守り、お客さまの個人情報を次のとおり取り扱います。</p>

<h2>1. 事業者の名称・代表者・所在地</h2>
<p>名称：株式会社MICHINARI（ミチナリ）<br>代表者：代表取締役　河本修司（Shuji Kawamoto）<br>所在地：{addr}</p>

<h2>2. 取得する個人情報</h2>
<p>当社は、次の個人情報を取得します。</p>
<ul>
<li>お問い合わせフォームでご入力いただく情報：会社名・屋号、お名前、メールアドレス、電話番号、ホームページURL、ご相談の種類、ご相談内容、当社を知ったきっかけ</li>
<li>お役立ち資料のダウンロード時にご入力いただく情報：会社名、ホームページURL、担当者名、役職、メールアドレス、興味を持ったきっかけ、知りたいこと、ダウンロードした資料</li>
<li>公式LINEアカウントでのやりとりで取得する情報：LINEの表示名、メッセージの内容</li>
<li>打ち合わせやメールなど、ご相談・お取引の中でご提供いただく情報</li>
<li>当サイトの閲覧時に自動で送信される情報：Cookie、閲覧したページ、ブラウザや端末の種類、おおよその地域など（詳しくは「5. Cookieとアクセス解析」をご覧ください）</li>
</ul>

<h2>3. 利用目的</h2>
<p>取得した個人情報は、次の目的の範囲で利用します。</p>
<ol>
<li>お問い合わせ・ご相談への回答、打ち合わせ日程のご連絡</li>
<li>ご提案資料・お見積もりの作成と、ご契約に関するご連絡</li>
<li>ご契約いただいたサービスの提供と、それに伴うご連絡</li>
<li>ダウンロードいただいた資料に関するご連絡</li>
<li>当社のサービスやセミナー・相談会などのご案内（ご希望されない場合は停止します）</li>
<li>当サイトとサービスの改善、利用状況の分析</li>
<li>法令にもとづく対応</li>
</ol>

<h2>4. 外部サービスの利用（業務の委託）</h2>
<p>当社は、上記の利用目的のために、次の外部サービスを利用しています。各サービスの提供者に対しては、個人情報の安全な管理が行われるよう、必要な確認を行います。</p>
<ul>
<li>お問い合わせフォームの送信：FormSubmit（formsubmit.co）。フォームに入力された内容は、このサービスを経由して当社にメールで届きます。{fs}</li>
<li>お役立ち資料のダウンロードの記録：Googleスプレッドシート（Google LLC）。資料のダウンロード時に入力された内容（会社名・ホームページURL・担当者名・役職・メールアドレス・興味を持ったきっかけ等）を、当社が管理するスプレッドシートに記録します。</li>
<li>公式LINEアカウント：LINEヤフー株式会社が提供するLINE公式アカウント</li>
<li>メールの受信・保管：{mail}</li>
</ul>

<h2>5. Cookieとアクセス解析（Googleアナリティクス）</h2>
<p>当サイトでは、利用状況を把握し、サイトを改善するために、Google LLCが提供するアクセス解析ツール「Googleアナリティクス（GA4）」を使用しています。Googleアナリティクスは、Cookieを使って閲覧の情報を収集します。収集されるデータは匿名で、個人を特定するものではありません。</p>
<p>データの取り扱いについては、<a href="https://policies.google.com/technologies/partner-sites?hl=ja" target="_blank" rel="noopener">Googleのポリシー ↗</a>をご覧ください。データの収集を止めたい場合は、ブラウザの設定でCookieを無効にするか、<a href="https://tools.google.com/dlpage/gaoptout?hl=ja" target="_blank" rel="noopener">Googleアナリティクス オプトアウト アドオン ↗</a>をご利用ください。</p>

<h2>6. 第三者への提供</h2>
<p>当社は、次の場合を除き、ご本人の同意なく個人情報を第三者に提供しません。</p>
<ul>
<li>法令にもとづく場合</li>
<li>人の生命・身体・財産の保護のために必要で、ご本人の同意を得ることが難しい場合</li>
<li>公衆衛生の向上や児童の健全な育成のために特に必要で、ご本人の同意を得ることが難しい場合</li>
<li>国の機関や地方公共団体などが法令で定める事務を行うことに協力する必要があり、ご本人の同意を得ることで支障が出るおそれがある場合</li>
<li>利用目的の達成に必要な範囲で、個人情報の取り扱いを委託する場合（「4. 外部サービスの利用」）</li>
</ul>
<p>なお、ご支援にあたり当社のチームメンバー（業務委託先）と情報を共有する場合は、事前にお客さまにお知らせします。</p>

<h2>7. 安全管理</h2>
<p>当社は、個人情報への不正アクセス、紛失、漏えいなどを防ぐため、アクセスできる人の限定、パスワードの管理、端末のセキュリティ対策など、必要かつ適切な措置をとります。</p>

<h2>8. 開示・訂正・利用停止などのご請求</h2>
<p>ご本人から、保有する個人情報の利用目的の通知、開示、訂正・追加・削除、利用の停止・消去、第三者提供の停止、第三者提供記録の開示を求められた場合は、ご本人であることを確認したうえで、法令にもとづき遅滞なく対応します。</p>
<p>ご請求は、下記の窓口までご連絡ください。手数料をいただく場合は、事前に金額をお知らせします。</p>

<h2>9. お問い合わせ窓口</h2>
<p>株式会社MICHINARI（ミチナリ） 個人情報のお問い合わせ窓口<br>担当：河本修司<br>{contact}<br>お問い合わせフォーム：<a href="/#contact">https://michinari-inc.jp/#contact</a></p>

<h2>10. このポリシーの変更</h2>
<p>当社は、法令の変更やサービス内容の変更にあわせて、このポリシーを変更することがあります。変更した場合は、このページでお知らせします。</p>

<p style="margin-top:32px">制定日：2026年12月2日<br>最終改定日：2026年12月23日</p>
  </div></section>""".format(addr=addr, contact=contact,
                             fs='FormSubmitは、米国の事業者が提供するサービスです。',
                             mail='Gmail（Google LLC）',
                             )
    objs = [{"@type": "WebPage", "@id": O + path, "url": O + path, "name": 'プライバシーポリシー｜MICHINARI（ミチナリ）', "inLanguage": 'ja',
             "publisher": {"@id": ORG_ID}}, crumbs([('TOP', '/'), ('プライバシーポリシー', path)])]
    write('privacy/index.html', page('ja', 'プライバシーポリシー｜MICHINARI（ミチナリ）',
                                     'MICHINARI（ミチナリ）代表・河本修司（Shuji Kawamoto）のプライバシーポリシー。お問い合わせフォームで取得する情報、Googleアナリティクス（GA4）でのCookie利用、利用目的、第三者提供、開示請求の窓口について。',
                                     path, '/privacy/', None, body, objs, O + '/images/ogp.jpg'))


# ---------- index.html の更新 ----------
def update_top(lang, items):
    p = ROOT / ('index.html' if lang == 'ja' else 'en/index.html')
    s = p.read_text(encoding='utf-8')
    arr = []
    for n in items:
        c = n[lang]; th = dict(c.get('thumb') or {})
        if th.get('img') and lang == 'en': th['img'] = '../' + th['img']
        body = [['p', b[1][0]] if b[0] == 'link' else b for b in c['body']]
        arr.append({"id": n['id'], "date": jd(n['date']), "cat": c['cat'], "thumb": th, "title": c['title'], "body": body, "url": news_url(n, lang)})
    js = 'var NEWS = ' + json.dumps(arr, ensure_ascii=False, indent=2) + ';'
    s = re.sub(r'(/\* NEWS:BEGIN[^\n]*\*/\n).*?(\n/\* NEWS:END \*/)', lambda m: m.group(1) + js + m.group(2), s, count=1, flags=re.S)
    home = '/' if lang == 'ja' else '/en/'
    website = {"@type": "WebSite", "@id": O + '/#website', "url": O + '/', "name": "MICHINARI（ミチナリ）",
               "alternateName": ["MICHINARI", "ミチナリ"], "inLanguage": ["ja", "en"], "publisher": {"@id": ORG_ID}}
    head = '\n'.join(x for x in [hreflang('/', '/en/'), verification(), ld(org_person(lang) + [website])] if x)
    s = re.sub(r'(<!-- SEO:HEAD:BEGIN[^\n]*-->\n).*?(<!-- SEO:HEAD:END -->)', lambda m: m.group(1) + head + '\n' + m.group(2), s, count=1, flags=re.S)
    p.write_text(s, encoding='utf-8')


# ---------- sitemap ----------
def sitemap(items_ja, items_en):
    upd = SITE['updated']
    entries = [('/', '/en/', upd), ('/en/', '/en/', upd)]
    def pair(ja, en, d):
        return (ja, en, d)
    urls = []
    def add(loc, ja, en, d):
        urls.append((loc, ja, en, d))
    add('/', '/', '/en/', upd); add('/en/', '/', '/en/', upd)
    latest_ja = max([n['updated'] if n.get('updated') else n['date'] for n in items_ja] or [upd])
    add('/news/', '/news/', '/en/news/', latest_ja); add('/en/news/', '/news/', '/en/news/', latest_ja)
    for n in items_ja:
        en_ok = any(x['slug'] == n['slug'] for x in items_en)
        d = n.get('updated') or n['date']
        add(news_url(n, 'ja'), news_url(n, 'ja'), news_url(n, 'en') if en_ok else None, d)
        if en_ok: add(news_url(n, 'en'), news_url(n, 'ja'), news_url(n, 'en'), d)
    add('/about/', '/about/', '/en/about/', upd); add('/en/about/', '/about/', '/en/about/', upd)
    add('/privacy/', '/privacy/', None, upd)
    # tools/build_v5.py で作るページ（サービス・会社情報・資料・お問い合わせ）
    v5 = ['/service/'] + ['/service/%s/' % p.parent.name for p in sorted((ROOT / 'service').glob('*/index.html'))] + \
         ['/service/reasons/%s/' % p.parent.name for p in sorted((ROOT / 'service/reasons').glob('*/index.html'))] + \
         ['/company/'] + ['/company/%s/' % p.parent.name for p in sorted((ROOT / 'company').glob('*/index.html'))] + \
         ['/document/'] + ['/document/%s/' % p.parent.name for p in sorted((ROOT / 'document').glob('*/index.html'))] + ['/contact/'] + ['/fdm/', '/fdm/shisaku/', '/works/']
    for u in v5:
        f = ROOT / u.strip('/') / 'index.html'
        if f.exists() and 'name="robots" content="noindex"' not in f.read_text(encoding='utf-8'):  # 非表示のサービス等は載せない
            add(u, u, None, upd)
    # 海外企業向けサイト（tools/japan/build.py で作る）
    for f in sorted((ROOT / 'japan').glob('*.html'), key=lambda f: (f.name != 'index.html', f.name)):
        u = '/japan/' + ('' if f.name == 'index.html' else f.name)
        add(u, None, None, SITE.get('japan_updated', upd))
    if SHINDAN:
        add('/shindan/', '/shindan/', None, upd)
    if COLUMNS:
        add('/column/', '/column/', None, max(c.get('updated') or c['date'] for c in COLUMNS))
        for c in COLUMNS:
            add(col_url(c), col_url(c), None, c.get('updated') or c['date'])
    out = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">']
    for loc, ja, en, d in urls:
        out.append('  <url>\n    <loc>%s</loc>\n    <lastmod>%s</lastmod>' % (O + loc, d))
        if ja and en:
            out.append('    <xhtml:link rel="alternate" hreflang="ja" href="%s"/>' % (O + ja))
            out.append('    <xhtml:link rel="alternate" hreflang="en" href="%s"/>' % (O + en))
            out.append('    <xhtml:link rel="alternate" hreflang="x-default" href="%s"/>' % (O + ja))
        out.append('  </url>')
    out.append('</urlset>')
    write('sitemap.xml', '\n'.join(out) + '\n')


# ---------- コラム（SEO記事） ----------
COLUMNS_ALL = json.loads((ROOT / 'content/columns.json').read_text(encoding='utf-8')) if (ROOT / 'content/columns.json').exists() else []
PREVIEW = os.environ.get('PREVIEW') == '1'   # PREVIEW=1 のときだけ下書き（publish:false）も書き出す（確認用・コミットしない）
COLUMNS = [c for c in COLUMNS_ALL if c.get('publish', True) or PREVIEW]
COLUMNS.sort(key=lambda c: c['date'], reverse=True)
PUBLISHED = [c for c in COLUMNS_ALL if c.get('publish', True)]
SHINDAN_DATA = json.loads((ROOT / 'content/shindan.json').read_text(encoding='utf-8')) if (ROOT / 'content/shindan.json').exists() else None
SHINDAN = bool(SHINDAN_DATA) and (SHINDAN_DATA.get('publish', True) or PREVIEW)
COL_CSS = """<style>
/* コラム記事 */
.article .hero-img{width:100%;aspect-ratio:1200/630;object-fit:cover;border-radius:10px;display:block}
.article .updated{color:var(--muted)}
.article .body h3{margin-top:22px;font-size:17px;font-weight:900}
.article .col-lead{background:#f4f6f9;border-radius:10px;padding:18px 22px}
.article .col-lead p{margin-top:0}
.article .toc{margin-top:24px;border:1px solid var(--line);border-radius:10px;padding:16px 22px}
.article .toc-title{margin:0!important;font-weight:900;font-size:15px!important}
.article .toc ol{margin-top:8px;padding-left:1.4em;list-style:decimal;display:grid;gap:4px}
.article .toc li{padding-left:0}.article .toc li::before{display:none}
.article .toc a{font-size:15px}
.article .roles{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:12px;margin-top:16px}
.article .role{border:1px solid var(--line);border-top:4px solid var(--red);border-radius:8px;padding:14px 16px;background:#fff}
.article .role h3{margin-top:4px}
.article .role p{font-size:14.5px;line-height:1.9;margin-top:6px}
.article .role .role-n{font:500 13px var(--mono);color:var(--red);margin:0}
.article .tbl-wrap{margin-top:16px;overflow-x:auto}
.article .col-table{width:100%;border-collapse:collapse;font-size:14.5px;line-height:1.7;min-width:520px}
.article .col-table caption{text-align:left;font-weight:900;font-size:14px;margin-bottom:6px}
.article .col-table th,.article .col-table td{border:1px solid var(--line);padding:10px 12px;vertical-align:top;text-align:left}
.article .col-table thead th{background:#1d2352;color:#fff;font-weight:700}
.article .col-table tbody th{background:#f4f6f9;font-weight:700;white-space:nowrap}
.article .note{font-size:13.5px!important;color:var(--muted)}
.article .fit{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:12px;margin-top:16px}
.article .fit-col{border-radius:8px;padding:14px 18px}
.article .fit-col.good{background:#eef7f7}.article .fit-col.bad{background:#fbf1ef}
.article .fit-col h3{margin-top:0}
.article .steps{margin-top:14px;padding-left:1.4em;list-style:decimal;display:grid;gap:8px}
.article .steps li{padding-left:2px;line-height:1.9}.article .steps li::before{display:none}
.article .faq{margin-top:14px;display:grid;gap:8px}
.article .faq details{border:1px solid var(--line);border-radius:8px;padding:12px 16px;background:#fff}
.article .faq summary{font-weight:700;cursor:pointer}
.article .faq details p{margin-top:8px;font-size:15px}
.article .author{margin-top:36px;display:flex;gap:16px;align-items:flex-start;border:1px solid var(--line);border-radius:10px;padding:18px}
.article .author img{width:96px;height:96px;border-radius:50%;object-fit:cover;flex:none}
.article .author p{margin-top:2px!important}
.article .author-role{font:500 12px var(--mono)!important;color:var(--muted)}
.article .author-name{font-weight:900;font-size:15.5px!important}
.article .author-bio{font-size:14px!important;line-height:1.9!important}
.article .col-cta{margin-top:28px;background:#1d2352;color:#fff;border-radius:12px;padding:24px}
.article .col-cta p{color:#fff;margin-top:6px}
.article .col-cta-t{font-weight:900;font-size:18px!important;margin-top:0!important}
.article .col-cta-btns{display:flex;flex-wrap:wrap;gap:10px;margin-top:16px}
.article .col-cta .btn-ghost{background:transparent;color:#fff;border-color:#fff}
.col-list{display:grid;gap:16px}
.col-card a{display:grid;grid-template-columns:240px 1fr;gap:18px;text-decoration:none;color:inherit;align-items:center}
.col-card img{width:100%;aspect-ratio:1200/630;object-fit:cover;border-radius:8px}
.col-card .t{font-weight:900;font-size:17px;line-height:1.6}
.col-card .d{font-size:14px;color:var(--muted);margin-top:6px;line-height:1.8}
.article .col-fig{margin:18px 0 0}
.article .col-fig img{width:100%;height:auto;display:block;border-radius:10px;border:1px solid var(--line)}
.article .col-fig figcaption{margin-top:6px;font-size:13px;color:var(--muted);line-height:1.7}
.article .mid-cta{margin-top:28px;border:2px solid var(--red);border-radius:12px;padding:18px 22px;background:#fff}
.article .mid-cta p{margin-top:4px}
.article .mid-cta-t{font-weight:900;font-size:16.5px!important;margin-top:0!important}
.article .mid-cta .btn{margin-top:12px;flex:none}
.article .col-cta .cta-list{margin-top:10px}
.article .col-cta .cta-list li{color:#fff}
.article .col-cta .cta-list li::before{background:#fff}
.article .fit-col p{font-size:15px;line-height:1.95;margin-top:8px}
.article .fig{margin:22px 0 0;background:#fff;border:1px solid var(--line);border-radius:12px;padding:16px 14px 12px}
.article .fig{overflow-x:auto}.article .fig svg{width:100%;height:auto;display:block}
.article .fig .fig-sp{display:none}
@media (max-width:640px){.article .fig .fig-pc{display:none}.article .fig .fig-sp{display:block;max-width:360px;margin:0 auto}.article .fig{padding:14px 10px 10px}}
.article .fig figcaption{margin-top:8px;font-size:13.5px;color:var(--muted);text-align:center;line-height:1.7}
.article .mid-link{margin-top:14px!important;font-size:14.5px!important;background:#f4f6f9;border-radius:8px;padding:10px 14px}
.article .related{margin-top:32px}
.article .related-t{font-weight:900;font-size:16px!important}
.article .related ul{margin-top:10px;display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:12px}
.article .related li{padding:0}.article .related li::before{display:none}
.article .related a{display:block;text-decoration:none;color:inherit;border:1px solid var(--line);border-radius:10px;overflow:hidden;background:#fff;height:100%}
.article .related img{width:100%;aspect-ratio:1200/630;object-fit:cover;display:block}
.article .related span{display:block;padding:10px 12px;font-weight:700;font-size:14px;line-height:1.7}
.article .shindan-bn{margin-top:24px;border-radius:12px;padding:20px 22px;background:linear-gradient(135deg,#0E7C86,#1D2352);color:#fff}
.article .shindan-bn p{color:#fff;margin-top:4px}
.article .shindan-bn-e{font:500 12px var(--mono)!important;letter-spacing:.12em;opacity:.8;margin-top:0!important}
.article .shindan-bn-t{font-weight:900;font-size:18px!important}
.article .shindan-bn .btn{margin-top:12px;flex:none;background:#fff;color:#1D2352}
/* 図解の部品（HTMLなのでスマホでも文字が小さくならない） */
.article .dg{margin-top:20px;border:1px solid var(--line);border-radius:12px;padding:18px 16px;background:#fff}
.article .dg-cap{margin-top:10px!important;font-size:13.5px!important;color:var(--muted);text-align:center;line-height:1.7!important}
.article .dg-flow{display:flex;gap:6px;margin:0;padding:0;list-style:none}
.article .dg-flow li{flex:1;position:relative;padding:14px 22px 14px 26px;color:#fff;background:var(--c,#1D2352);clip-path:polygon(0 0,calc(100% - 16px) 0,100% 50%,calc(100% - 16px) 100%,0 100%,16px 50%);line-height:1.6}
.article .dg-flow li:first-child{clip-path:polygon(0 0,calc(100% - 16px) 0,100% 50%,calc(100% - 16px) 100%,0 100%);padding-left:16px}
.article .dg-flow li::before{display:none}
.article .dg-flow b{display:block;font-size:15.5px}
.article .dg-flow small{display:block;font-size:12.5px;opacity:.9;margin-top:2px;line-height:1.6}
.article .dgb-wrap{display:grid;gap:12px}
.article .dgb-row .lbl{display:flex;justify-content:space-between;gap:8px;font-size:14px;font-weight:700}
.article .dgb-row .lbl span{white-space:nowrap}.article .dgb-row .lbl em{font-style:normal;color:var(--c,#1D2352);text-align:right}
.article .dgb-row .track{margin-top:6px;height:22px;background:#eef0f3;border-radius:6px;overflow:hidden}
.article .dgb-row .fill{height:100%;width:var(--w,50%);background:var(--c,#1D2352);border-radius:6px}
.article .dg-vs{display:grid;grid-template-columns:1fr auto 1fr;gap:10px;align-items:stretch}
.article .dg-vs .side{border-radius:10px;padding:14px 16px;background:#f4f6f9}
.article .dg-vs .side.hl{background:#eef7f7;border:2px solid #0E7C86}
.article .dg-vs .side h3{margin-top:0!important;font-size:16px}
.article .dg-vs .side p{font-size:14px!important;line-height:1.85!important;margin-top:6px!important}
.article .dg-vs .vs{align-self:center;font:900 15px var(--mono);color:#C2412F}
.article .dg-stack{display:grid;gap:8px;justify-items:center}
.article .dg-stack .st{width:var(--w,100%);background:var(--c,#1D2352);color:#fff;border-radius:8px;padding:10px 12px;text-align:center;font-weight:700;font-size:15px;line-height:1.5}
.article .dg-stack .st small{display:block;font-weight:400;font-size:12.5px;opacity:.9}
.article .dg-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px}
.article .dg-grid .cell{border-radius:10px;padding:12px 14px;background:#f4f6f9;border-top:4px solid var(--c,#1D2352)}
.article .dg-grid .cell b{display:block;font-size:15px;color:var(--c,#1D2352)}
.article .dg-grid .cell span{display:block;font-size:13.5px;line-height:1.75;margin-top:4px}
/* コンサル型の図解（図1・図2…の番号つき。白地・紺・赤は1か所。文字は少なく、アイコンと記号で見せる） */
.article{counter-reset:zk}
.article .zk{margin:26px 0 0;border:1px solid #d9d6cf;border-radius:14px;padding:20px 20px 18px;background:#fff;color:#0B1423;word-break:keep-all;overflow-wrap:anywhere;line-break:strict;text-wrap:pretty}
.article .zk-t{counter-increment:zk;display:flex;gap:10px;align-items:baseline;font-weight:900;font-size:17px;line-height:1.55;margin:0 0 18px;padding-bottom:12px;border-bottom:2px solid #0B1423}
.article .zk-t::before{content:"図" counter(zk);flex:none;font:700 12.5px var(--mono);letter-spacing:.06em;color:#fff;background:#0B1423;border-radius:4px;padding:3px 8px;transform:translateY(-2px)}
.article .zk .nw{white-space:nowrap}
.article .zk-note{margin:14px 0 0!important;font-size:12.5px!important;line-height:1.7!important;color:#5b6170}
.article .zk ul,.article .zk ol{margin:0;padding:0;list-style:none}.article .zk li{padding:0}.article .zk li::before{display:none}
.article .zk .ic{display:inline-flex;align-items:center;justify-content:center;flex:none;width:44px;height:44px;border-radius:50%;background:#F3F0E8;color:#0B1423}
.article .zk .ic svg{width:24px;height:24px;fill:none;stroke:currentColor;stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round}
.article .zk .hl .ic,.article .zk .ic.hl{background:#DC3F32;color:#fff}
.article .zk .badge{display:inline-block;font:700 11px var(--mono);letter-spacing:.06em;color:#fff;background:#DC3F32;border-radius:999px;padding:2px 9px;margin-bottom:6px}
/* 2×2 */
.article .zk-mx{display:grid;grid-template-columns:76px 1fr 1fr;gap:8px}
.article .zk-mx .ax{font-size:11.5px;font-weight:700;line-height:1.4;color:#8a8f9b;display:flex;align-items:flex-end;padding:0 2px 4px}
.article .zk-mx .xh,.article .zk-mx .yh{background:#0B1423;color:#fff;border-radius:8px;font-size:13px;font-weight:900;line-height:1.4;display:flex;align-items:center;justify-content:center;text-align:center;padding:8px 6px}
.article .zk-mx .q{border:1px solid #e3e0d8;border-radius:10px;padding:14px 12px;background:#F7F5F0;display:flex;flex-direction:column;align-items:center;text-align:center;gap:8px;min-height:150px;justify-content:center}
.article .zk-mx .q.hl{background:#fff;border:3px solid #DC3F32}
.article .zk-mx .q b{font-size:15px;line-height:1.45}
.article .zk-mx .q.hl b{color:#DC3F32}
.article .zk-mx .q span{font-size:12.5px;line-height:1.6;color:#454b59}
/* ツリー */
.article .zk-tree{display:grid;grid-template-columns:150px 1fr;column-gap:30px;align-items:center}
.article .zk-tree .root{background:#0B1423;color:#fff;border-radius:12px;padding:16px 10px;text-align:center;font-weight:900;font-size:16px;line-height:1.45;position:relative;display:flex;flex-direction:column;align-items:center;gap:8px}
.article .zk-tree .root .ic{background:#fff}
.article .zk-tree .root::after{content:"";position:absolute;right:-16px;top:50%;width:16px;border-top:2px solid #0B1423}
.article .zk-tree .br{display:grid;gap:10px}
.article .zk-tree .br>li{position:relative;display:flex;align-items:center;gap:12px;border:2px solid #0B1423;border-radius:12px;padding:10px 14px;background:#fff}
.article .zk-tree .br>li::before{display:block!important;content:"";position:absolute;left:-16px;top:50%;width:14px;border-top:2px solid #0B1423}
.article .zk-tree .br>li::after{content:"";position:absolute;left:-16px;top:-7px;bottom:-7px;border-left:2px solid #0B1423}
.article .zk-tree .br>li:first-child::after{top:50%}.article .zk-tree .br>li:last-child::after{bottom:50%}
.article .zk-tree .br>li.hl{border-color:#DC3F32;border-width:3px}
.article .zk-tree .br b{display:block;font-size:15px;line-height:1.45}
.article .zk-tree .br>li.hl b{color:#DC3F32}
.article .zk-tree .br span{display:block;font-size:13px;line-height:1.6;color:#454b59;margin-top:2px}
/* 3つの輪 */
.article .zk-tri{position:relative;width:min(100%,440px);aspect-ratio:1/0.95;margin:0 auto}
.article .zk-tri .ring{position:absolute;left:19%;top:13%;width:62%;aspect-ratio:1;border:2px dashed #0B1423;border-radius:50%}
.article .zk-tri .c{position:absolute;left:50%;top:46%;transform:translate(-50%,-50%);width:32%;aspect-ratio:1;border-radius:50%;background:#0B1423;color:#fff;display:flex;align-items:center;justify-content:center;text-align:center;font-weight:900;font-size:clamp(12.5px,3.4vw,16px);line-height:1.4;padding:6px}
.article .zk-tri .n{position:absolute;width:31%;aspect-ratio:1;border-radius:50%;background:#fff;border:2px solid #0B1423;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;font-weight:900;font-size:clamp(11.5px,3.1vw,14.5px);line-height:1.35;padding:6px;gap:4px;transform:translate(-50%,-50%)}
.article .zk-tri .n .ic{width:34px;height:34px}.article .zk-tri .n .ic svg{width:19px;height:19px}
.article .zk-tri .n1{left:50%;top:14%}.article .zk-tri .n2{left:19%;top:72%}.article .zk-tri .n3{left:81%;top:72%}
.article .zk-tri .n.hl{border:3px solid #DC3F32;color:#DC3F32}
.article .zk-legend{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin-top:6px!important}
.article .zk-legend li{font-size:12.5px;line-height:1.6;background:#F7F5F0;border-radius:8px;padding:8px 10px!important;color:#454b59}
.article .zk-legend b{display:block;font-weight:900;color:#0B1423;font-size:13px}
/* くらべる（×と○） */
.article .zk-cmp{display:grid;grid-template-columns:1fr 44px 1fr;align-items:stretch}
.article .zk-cmp .s{border:2px solid #b9bcc4;border-radius:12px;overflow:hidden;background:#F7F5F0}
.article .zk-cmp .s h4{margin:0;background:#8a8f9b;color:#fff;padding:10px 12px;font-size:15px;line-height:1.45;display:flex;align-items:center;justify-content:center;gap:8px}
.article .zk-cmp .s.good{border-color:#DC3F32;background:#fff}.article .zk-cmp .s.good h4{background:#DC3F32}
.article .zk-cmp .s.navy{border-color:#0B1423;background:#fff}.article .zk-cmp .s.navy h4{background:#0B1423}
.article .zk-cmp .s ul{padding:12px 14px!important;display:grid;gap:8px}
.article .zk-cmp .s li{display:flex;gap:10px;align-items:flex-start;font-size:14px;line-height:1.6;font-weight:700}
.article .zk-cmp .s li i{flex:none;width:22px;height:22px;border-radius:50%;display:flex;align-items:center;justify-content:center;font:900 13px/1 var(--mono);font-style:normal;margin-top:1px;background:#8a8f9b;color:#fff}
.article .zk-cmp .s.good li i{background:#DC3F32}.article .zk-cmp .s.navy li i{background:#0B1423}
.article .zk-cmp .mid{align-self:center;justify-self:center;width:36px;height:36px;border-radius:50%;background:#0B1423;color:#fff;display:flex;align-items:center;justify-content:center;font-weight:900;font-size:17px}
/* 式（丸いトークン） */
.article .zk-eq{display:flex;flex-wrap:wrap;align-items:center;justify-content:center;gap:10px 8px}
.article .zk-eq .t{width:118px;min-height:118px;border-radius:50%;border:2px solid #0B1423;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;padding:8px;gap:4px;background:#fff}
.article .zk-eq .t .ic{width:34px;height:34px}.article .zk-eq .t .ic svg{width:19px;height:19px}
.article .zk-eq .t b{font-size:13.5px;line-height:1.35}
.article .zk-eq .t small{font-size:11px;line-height:1.4;color:#5b6170}
.article .zk-eq .t.ans{background:#0B1423;color:#fff;border-color:#0B1423}.article .zk-eq .t.ans small{color:#cfd3dc}.article .zk-eq .t.ans .ic{background:#fff;color:#0B1423}
.article .zk-eq .t.hl{border:3px solid #DC3F32}.article .zk-eq .t.hl b{color:#DC3F32}
.article .zk-eq .op{font:900 24px var(--mono);color:#0B1423}
/* 階段 */
.article .zk-st{display:grid;grid-template-columns:repeat(var(--n,4),1fr);gap:0;align-items:end;border-bottom:3px solid #0B1423}
.article .zk-st li{display:flex;flex-direction:column;align-items:center;text-align:center;gap:6px;padding:12px 8px;background:#F3F0E8;border-top:3px solid #0B1423;border-right:2px solid #fff;height:calc(120px + var(--i)*46px);justify-content:flex-start}
.article .zk-st li em{font:900 26px/1 var(--mono);font-style:normal;color:#0B1423}
.article .zk-st li b{font-size:14px;line-height:1.4}
.article .zk-st li span{font-size:12px;line-height:1.55;color:#454b59}
.article .zk-st li.hl{background:#0B1423;color:#fff}.article .zk-st li.hl em{color:#fff}.article .zk-st li.hl span{color:#cfd3dc}
.article .zk-st li>div{display:flex;flex-direction:column;gap:4px}
.article .zk-st li b,.article .zk-st li span{display:block}
.article .zk-st .goal{font:700 10.5px var(--mono);letter-spacing:.1em;background:#DC3F32;color:#fff;border-radius:999px;padding:2px 9px}
/* 手順（横の矢羽根） */
.article .zk-pr{display:grid;grid-template-columns:repeat(var(--n,4),1fr);gap:4px}
.article .zk-pr li{display:flex;flex-direction:column}
.article .zk-pr .k{background:#0B1423;color:#fff;font-weight:900;font-size:15px;line-height:1.4;padding:12px 22px 12px 14px;clip-path:polygon(0 0,calc(100% - 14px) 0,100% 50%,calc(100% - 14px) 100%,0 100%,14px 50%);display:flex;align-items:center;gap:8px;min-height:62px}
.article .zk-pr li:first-child .k{clip-path:polygon(0 0,calc(100% - 14px) 0,100% 50%,calc(100% - 14px) 100%,0 100%)}
.article .zk-pr .k em{font:900 22px/1 var(--mono);font-style:normal;opacity:.55}
.article .zk-pr li.hl .k{background:#DC3F32}
.article .zk-pr .v{margin:8px 4px 0;font-size:12.5px;line-height:1.6;color:#454b59;border-top:2px dotted #b9bcc4;padding-top:8px}
.article .zk-pr .v b{display:block;color:#0B1423;font-size:13px}
.article .zk-pr li.hl .v b{color:#DC3F32}
/* 横棒（大きな数字） */
.article .zk-bar{display:grid;gap:12px}
.article .zk-bar li{display:grid;grid-template-columns:86px 1fr;gap:4px 12px;align-items:center}
.article .zk-bar li strong{grid-row:1/3;white-space:nowrap;font:900 24px/1 var(--mono);color:#0B1423;text-align:right}
.article .zk-bar li strong small{font-size:13px;margin-left:1px}
.article .zk-bar li span{font-size:13.5px;font-weight:700;line-height:1.4}
.article .zk-bar .tr{height:14px;background:#EFEDE7;border-radius:999px;overflow:hidden}
.article .zk-bar .tr i{display:block;height:100%;width:var(--w);background:#0B1423;border-radius:999px}
.article .zk-bar li.hl strong,.article .zk-bar li.hl span{color:#DC3F32}.article .zk-bar li.hl .tr i{background:#DC3F32}
@media (max-width:640px){
.article .zk{padding:16px 12px}.article .zk-t{font-size:15.5px}
.article .zk-tree{grid-template-columns:1fr;row-gap:16px}
.article .zk-tree .root{flex-direction:row;justify-content:center}
.article .zk-tree .root::after{right:auto;left:50%;top:100%;width:0;height:16px;border-top:0;border-left:2px solid #0B1423}
.article .zk-tree .br>li::before,.article .zk-tree .br>li::after{display:none!important}
.article .zk-mx{grid-template-columns:1fr 1fr;gap:6px}.article .zk-mx .ax{display:none}.article .zk-mx .yh{grid-column:1/-1;justify-content:flex-start;padding:5px 10px;margin-top:4px}.article .zk-mx .yh::before{content:"▼ ";font-size:10px;margin-right:2px}
.article .zk-mx .xh,.article .zk-mx .yh{font-size:11.5px;padding:6px 3px}
.article .zk-mx .q{padding:10px 6px;min-height:128px;gap:6px}.article .zk-mx .q b{font-size:13px}.article .zk-mx .q span{font-size:11.5px}
.article .zk-mx .q .ic{width:36px;height:36px}.article .zk-mx .q .ic svg{width:20px;height:20px}
.article .zk-legend{grid-template-columns:1fr}
.article .zk-cmp{grid-template-columns:1fr}.article .zk-cmp .mid{transform:rotate(90deg);margin:8px 0}
.article .zk-st{grid-template-columns:1fr;border-bottom:0;gap:6px}
.article .zk-st li{height:auto;flex-direction:row;text-align:left;margin-left:calc(var(--i)*16px);border:2px solid #0B1423;border-radius:10px;align-items:center;gap:12px}
.article .zk-st li>div{flex:1}.article .zk-st .goal{order:9}
.article .zk-pr{grid-template-columns:1fr;gap:8px}
.article .zk-pr li{display:grid;grid-template-columns:118px 1fr;gap:10px}
.article .zk-pr .k,.article .zk-pr li:first-child .k{clip-path:polygon(0 0,100% 0,100% calc(100% - 10px),50% 100%,0 calc(100% - 10px));padding:10px 8px 18px;justify-content:center;font-size:14px}
.article .zk-pr .v{margin:0;border-top:0;border-bottom:2px dotted #b9bcc4;padding:4px 0 8px}
.article .zk-eq .t{width:96px;min-height:96px}.article .zk-eq .t b{font-size:12.5px}.article .zk-eq .t small{display:none}
.article .zk-bar li{grid-template-columns:70px 1fr}.article .zk-bar li strong{font-size:20px}
}
@media (max-width:640px){
.article .dg-flow{flex-direction:column;gap:4px}
.article .dg-flow li,.article .dg-flow li:first-child{clip-path:polygon(0 0,100% 0,100% calc(100% - 12px),50% 100%,0 calc(100% - 12px));padding:12px 16px 22px;text-align:center}
.article .dg-flow li:last-child{clip-path:none;padding-bottom:12px;border-radius:0 0 8px 8px}
.article .dg-vs{grid-template-columns:1fr}.article .dg-vs .vs{justify-self:center}.article .dg-vs .vs.arr{transform:rotate(90deg)}
.article .dg-stack .st{width:100%!important}
}
@media (max-width:640px){.col-card a{grid-template-columns:1fr}.article .author{flex-direction:column}}
</style>"""


AUTHOR_HTML = """<aside class="author" aria-label="この記事を書いた人">
<img src="/images/member-kawamoto.webp" alt="河本修司" width="96" height="96">
<div>
<p class="author-role">この記事を書いた人</p>
<p class="author-name">河本修司（Shuji Kawamoto）｜MICHINARI（ミチナリ）代表</p>
<p class="author-bio">理学療法士として病院に勤めたあと、未経験からWebマーケティングの道へ。広告会社ではアプリの広告運用を担当し、月最大950万円の予算を運用したほか、新人研修も担当しました。現在は中小企業の外部マーケティング責任者として、戦略づくりから広告・ホームページ・LINEの運用、社内で回せる体制づくりまでを支援しています。</p>
</div>
</aside>"""

CTA_HTML = """<div class="col-cta">
<p class="col-cta-t">{t}</p>
<p>{s}（オンライン）で今の状況を伺い、後日、次の2つを1枚にまとめてお送りします。ここまでは無料です。</p>
<ul class="cta-list">
<li>今いちばんの課題は何か</li>
<li>何から、どの順番で手をつけるとよいか</li>
</ul>
<p>その先のご依頼は、内容を見てからで大丈夫です。MICHINARIは、マーケティング支援・内製化支援、Web集客支援、AIによる業務改善、新規事業支援で、戦略から実行、社内への引き継ぎまで一気通貫でご支援します。無理な営業はしません。</p>
<div class="col-cta-btns"><a class="btn btn-red" href="https://lin.ee/5DKzvf8P" target="_blank" rel="noopener">公式LINEで申し込む</a><a class="btn btn-ghost" href="/#contact">お問い合わせフォームで申し込む</a></div>
</div>"""


def finish_body(c, body):
    """本文の仕上げ：まだ公開していない記事へのリンクは文字だけにする／書き手と相談の枠を足す"""
    live = set(x['slug'] for x in (COLUMNS if PREVIEW else PUBLISHED))
    def fix(m):
        slug = m.group(2)
        return m.group(0) if slug in live else m.group(3)
    # 「関連記事への案内」の段落は、リンク先が未公開なら段落ごと消す
    def drop(m):
        slugs = re.findall(r'href="/column/([a-z0-9-]+)/', m.group(0))
        return m.group(0) if all(x in live for x in slugs) else ''
    body = re.sub(r'<p class="mid-link">.*?</p>\n?', drop, body, flags=re.S)
    body = re.sub(r'<a href="(/column/([a-z0-9-]+)/)(?:#[^"]*)?"[^>]*>(.*?)</a>', fix, body, flags=re.S)
    if not (ROOT / 'content/simulator.json').exists():  # シミュレーターが未公開なら、そこへの案内を外す
        body = re.sub(r'<div class="mid-cta">(?:(?!</div>).)*?href="/simulator/".*?</div>\n?', '', body, flags=re.S)
        body = re.sub(r'<a href="/simulator/">(.*?)</a>', r'\1', body, flags=re.S)
    if not SHINDAN:  # 無料診断が非公開なら、そこへの案内を外す
        body = re.sub(r'<div class="mid-cta">(?:(?!</div>).)*?href="/shindan/".*?</div>\n?', '', body, flags=re.S)
        body = re.sub(r'<a href="/shindan/">(.*?)</a>', r'\1', body, flags=re.S)
    if 'class="author"' not in body:
        body += '\n' + AUTHOR_HTML
    if 'class="col-cta"' not in body:
        body += '\n' + CTA_HTML.format(t=e(c.get('cta_title', 'まずは、自社の状況を話してみませんか')), s=e(c.get('shindan', '無料診断・相談')))
    return body


def related_html(c):
    """関連記事：related に書いた記事を優先し、足りない分は同じカテゴリ→新しい順で、公開済みから最大3本"""
    pool = [x for x in (COLUMNS if PREVIEW else PUBLISHED) if x['slug'] != c['slug']]
    pick = [x for s_ in c.get('related', []) for x in pool if x['slug'] == s_]
    for x in sorted(pool, key=lambda x: (x['cat'] != c['cat'], x['date']), reverse=False):
        if len(pick) >= 3: break
        if x not in pick: pick.append(x)
    if not pick:
        return ''
    lis = ''.join('<li><a href="%s"><img src="/%s" alt="" loading="lazy" width="1200" height="630"><span>%s</span></a></li>' % (col_url(x), x['image'], e(x['title'])) for x in pick[:3])
    return '<section class="related" aria-label="関連記事"><p class="related-t">あわせて読みたい</p><ul>%s</ul></section>' % lis


def shindan_banner():
    if not SHINDAN:
        return ''
    return ('<aside class="shindan-bn"><p class="shindan-bn-e">FREE CHECK</p><p class="shindan-bn-t">自社のWeb集客、どこで止まっている？</p>'
            '<p>10問・約3分の無料診断で、戦略・集客・商談化・体制の4つの点数と、次にやるべきことが分かります。</p>'
            '<a class="btn btn-red btn-sm" href="/shindan/">無料で診断する</a></aside>')


def col_url(c):
    return '/column/' + c['slug'] + '/'


def col_og(c):
    # タイトル入りの画像（tools/og/render_og.js が作る）があればそれを使う
    if (ROOT / ('images/og/c/column-%s.jpg' % c['slug'])).exists():
        return O + '/images/og/c/column-%s.jpg' % c['slug']
    src = ROOT / c['image']; out = 'images/og/column-%s.jpg' % c['slug']
    try:
        from PIL import Image
        im = Image.open(src).convert('RGB'); W, H = 1200, 630
        r = max(W / im.width, H / im.height)
        im = im.resize((round(im.width * r), round(im.height * r)))
        l, tp = (im.width - W) // 2, (im.height - H) // 2
        (ROOT / out).parent.mkdir(parents=True, exist_ok=True)
        im.crop((l, tp, l + W, tp + H)).save(ROOT / out, 'JPEG', quality=85)
        return O + '/' + out
    except Exception:
        return O + '/images/ogp.jpg'


def faq_from(body):
    qs = []
    for q, a in re.findall(r'<details><summary>(.*?)</summary><p>(.*?)</p></details>', body, flags=re.S):
        qs.append({"@type": "Question", "name": html.unescape(re.sub('<[^>]+>', '', q)),
                   "acceptedAnswer": {"@type": "Answer", "text": html.unescape(re.sub('<[^>]+>', '', a))}})
    return qs


def build_columns():
    if not COLUMNS:
        return []
    lp = '/column/'
    cards = []
    for c in COLUMNS:
        path = col_url(c); img = col_og(c)
        body = finish_body(c, (ROOT / c['body']).read_text(encoding='utf-8'))
        upd = c.get('updated') or c['date']
        upd_html = '<span class="updated">更新 <time datetime="%s">%s</time></span>' % (upd, jd(upd)) if upd != c['date'] else ''
        art = """  <section class="panel block"><p class="crumb" style="margin:0 0 8px"><a href="/">TOP</a> / <a href="{lp}">コラム</a> / <span>{title}</span></p>
  <article class="article">
<img class="hero-img" src="/{img}" width="1200" height="630" alt="{alt}">
<div class="article-meta" style="margin-top:16px"><time datetime="{d}">{dj}</time>{upd}<span class="cat">{cat}</span></div>
<h1>{title}</h1>
<div class="body">
{body}
</div>
{extra}
<div class="article-foot"><a class="back" href="{lp}">コラム一覧へ戻る</a><a class="back" href="/news/">お知らせ一覧</a></div>
  </article></section>""".format(lp=lp, title=e(c['title']), img=c['image'], alt=e(c.get('image_alt', '')), d=c['date'], dj=jd(c['date']),
                                 upd=upd_html, cat=e(c['cat']), body=body, extra=related_html(c) + shindan_banner())
        objs = [{"@type": "BlogPosting", "@id": O + path + '#article', "mainEntityOfPage": O + path, "headline": c['title'][:110],
                 "description": c['description'], "image": [img], "datePublished": iso(c['date']), "dateModified": iso(upd),
                 "inLanguage": "ja", "keywords": c.get('keywords', []), "articleSection": c['cat'],
                 "author": {"@type": "Person", "@id": PERSON_ID, "name": SITE['person']['name'], "jobTitle": "MICHINARI 代表", "url": O + '/about/'},
                 "publisher": {"@type": "Organization", "@id": ORG_ID, "name": SITE['org']['name'],
                               "logo": {"@type": "ImageObject", "url": SITE['org']['logo']}}},
                crumbs([('TOP', '/'), ('コラム', lp), (c['title'], path)])]
        faq = faq_from(body)
        if faq:
            objs.append({"@type": "FAQPage", "@id": O + path + '#faq', "mainEntity": faq})
        write(path.lstrip('/') + 'index.html',
              page('ja', c['title'] + '｜MICHINARI（ミチナリ）', c['description'], path, path, None, art, objs, img,
                   og_type='article', published=c['date'], noindex=not c.get('publish', True)).replace('</head>', COL_CSS + '\n</head>', 1))
        cards.append('<li class="col-card"><a href="%s"><img src="/%s" alt="" loading="lazy" width="1200" height="630"><div><div class="article-meta"><time datetime="%s">%s</time><span class="cat">%s</span></div><p class="t">%s</p><p class="d">%s</p></div></a></li>'
                     % (path, c['image'], c['date'], jd(c['date']), e(c['cat']), e(c['title']), e(c['description'])))
    body = """  <section class="panel block"><p class="crumb" style="margin:0 0 8px"><a href="/">TOP</a> / <span>コラム</span></p>
  <h1 style="font-size:clamp(24px,3vw,32px);font-weight:900">コラム</h1>
  <p style="margin-top:10px">中小企業のWebマーケティング、マーケティング支援・内製化、AI活用について、支援の現場で見てきたことをまとめています。</p>
  <div class="mrb"><a class="mrb__im" href="https://markeroad.com/" tabindex="-1" aria-hidden="true"><img src="/images/news-markeroad.webp" alt="" width="1200" height="630" loading="lazy"></a>
      <div class="mrb__b"><p class="mrb__k">まだ頼むか決めていない方へ</p><h2>何から直すか、<br>60秒で確かめる</h2><p>MICHINARIが運営する「MARKETING ROAD」で、8つの質問に答えると、最初に直す所が1つ分かります。手順の記事とひな形も、会員登録なしで無料です。</p><a class="pb pb--ja" href="https://markeroad.com/check.html">無料で60秒診断する<i></i></a><a class="mrb__tx" href="https://markeroad.com/">MARKETING ROADの記事を見る</a><small>別のサイト（markeroad.com）が開きます</small></div>
      <div class="mrb__ask"><p><b>困りごとが決まっている方へ</b>オンラインで状況を伺い、課題と手をつける順番を1枚にまとめてお送りします。ここまで無料です。</p><div class="mrb__bt"><a class="pb pb--r pb--ja" href="/contact/">無料で相談する<i></i></a><a class="pb pb--ja mrb__ln" href="https://lin.ee/5DKzvf8P" target="_blank" rel="noopener">LINEで気軽に聞く<i></i></a></div></div></div>
  <ul class="col-list" style="margin-top:24px">
{cards}
  </ul></section>""".format(cards='\n'.join(cards))
    objs = [{"@type": "CollectionPage", "@id": O + lp, "url": O + lp, "name": "コラム｜MICHINARI（ミチナリ）", "inLanguage": "ja",
             "isPartOf": {"@id": O + '/#website'},
             "mainEntity": {"@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": O + col_url(c)} for i, c in enumerate(COLUMNS)]}},
            crumbs([('TOP', '/'), ('コラム', lp)])]
    write('column/index.html', page('ja', 'コラム｜MICHINARI（ミチナリ）',
          'MICHINARI（ミチナリ）代表・河本修司のコラム。中小企業のWebマーケティング、マーケティング支援・内製化、AI活用について、支援の現場から解説します。',
          lp, lp, None, body, objs, O + '/images/ogp.jpg').replace('</head>', COL_CSS + '\n</head>', 1))
    return COLUMNS


# ---------- 無料診断（キラーコンテンツ） ----------
SHINDAN_CSS = """<style>
.sd{max-width:780px;margin:0 auto;padding:16px 0}
.sd-hero{border-radius:14px;padding:28px 26px;background:linear-gradient(135deg,#1D2352,#0E7C86);color:#fff}
.sd-hero .eb{font:500 12px var(--mono);letter-spacing:.14em;opacity:.85}
.sd-hero h1{margin-top:8px;font-size:clamp(22px,3vw,30px);font-weight:900;line-height:1.55;color:#fff}
.sd-hero p{margin-top:10px;line-height:1.9;color:#fff}
.sd-hero .tags{display:flex;flex-wrap:wrap;gap:8px;margin-top:14px}
.sd-hero .tags span{background:rgba(255,255,255,.16);border-radius:999px;padding:4px 12px;font-size:13px}
.sd-prog{margin-top:22px;display:flex;align-items:center;gap:10px;font:500 13px var(--mono);color:var(--muted);background:#fff;padding:8px 0}
.sd-prog .bar{flex:1;height:8px;background:#eef0f3;border-radius:99px;overflow:hidden}
.sd-prog .bar i{display:block;height:100%;width:0;background:#C2412F;transition:width .3s}
.sd-q{margin-top:14px;border:1px solid var(--line);border-radius:12px;padding:18px;background:#fff}
.sd-q .no{font:500 12px var(--mono);color:#C2412F}
.sd-q .sd-cn{font-size:12px;color:var(--muted);margin-left:8px;border:1px solid var(--line);border-radius:99px;padding:1px 8px}
.sd-q h2{margin-top:6px;font-size:17px;font-weight:900;line-height:1.7}
.sd-q .ch{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin-top:12px}
.sd-q button{min-height:48px;border-radius:10px;border:1.5px solid var(--line);background:#fff;font-weight:700;font-size:15px;font-family:inherit;cursor:pointer;color:var(--ink)}
.sd-q button[aria-pressed="true"]{background:#1D2352;border-color:#1D2352;color:#fff}
.sd-submit{margin-top:22px;text-align:center}
.sd-submit .btn{max-width:360px;margin:0 auto}
.sd-submit .btn[disabled]{opacity:.45;cursor:not-allowed}
.sd-note{margin-top:8px;font-size:13px;color:var(--muted)}
.sd-res{margin-top:26px;border-radius:14px;border:2px solid #1D2352;padding:22px;background:#fff}
.sd-res .eb{font:500 12px var(--mono);letter-spacing:.14em;color:#C2412F}
.sd-res .score{display:flex;align-items:baseline;gap:10px;margin-top:6px}
.sd-res .score b{font:700 44px var(--mono);color:#1D2352}
.sd-res .lv{font-weight:900;font-size:19px;margin-top:4px;line-height:1.6}
.sd-res .lvd{margin-top:6px;line-height:1.9}
.sd-cats{margin-top:16px;display:grid;gap:12px}
.sd-cat .lbl{display:flex;justify-content:space-between;font-weight:700;font-size:14.5px}
.sd-cat .track{margin-top:5px;height:14px;background:#eef0f3;border-radius:99px;overflow:hidden}
.sd-cat .fill{height:100%;border-radius:99px}
.sd-adv{margin-top:18px;display:grid;gap:10px}
.sd-adv .a{border-radius:10px;padding:14px 16px;background:#f4f6f9;border-left:5px solid var(--c)}
.sd-adv .a h3{font-size:15.5px;font-weight:900}
.sd-adv .a p{margin-top:6px;font-size:14.5px;line-height:1.9}
.sd-adv .a a{display:inline-block;margin-top:6px;font-size:14px;font-weight:700}
.sd-cta{margin-top:20px;border-radius:12px;background:#1D2352;color:#fff;padding:22px}
.sd-cta p{color:#fff;line-height:1.9;margin-top:4px}
.sd-cta .t{font-weight:900;font-size:18px}
.sd-cta ul{margin-top:8px;padding-left:1.2em;list-style:disc}
.sd-cta li{color:#fff;line-height:1.9;font-size:14.5px}
.sd-cta .btns{display:flex;flex-wrap:wrap;gap:10px;margin-top:14px}
.sd-cta .btn-ghost{background:transparent;color:#fff;border-color:#fff}
.sd-retry{margin-top:12px;text-align:center}
.sd-retry button{background:none;border:0;color:var(--muted);text-decoration:underline;font:inherit;cursor:pointer}
.sd-faq{margin-top:34px}
.sd-faq h2{font-size:19px;font-weight:900;padding-left:14px;border-left:4px solid var(--red)}
.sd-faq details{margin-top:8px;border:1px solid var(--line);border-radius:8px;padding:12px 16px;background:#fff}
.sd-faq summary{font-weight:700;cursor:pointer}
.sd-faq details p{margin-top:8px;font-size:15px;line-height:1.9}
@media (max-width:640px){.sd-q .ch{grid-template-columns:1fr}.sd-hero{padding:22px 18px}}
</style>"""

SHINDAN_JS = """<script>
(function(){
var CATS=__CATS__;
var N=__N__,ans={},started=false;
var qs=document.querySelectorAll('.sd-q'),go=document.getElementById('sd-go');
function upd(){var c=Object.keys(ans).length;document.getElementById('sd-count').textContent=c+' / '+N;document.getElementById('sd-bar').style.width=(c/N*100)+'%';go.disabled=c<N;document.getElementById('sd-left').textContent=c<N?'残り '+(N-c)+' 問です':'すべて回答しました';}
function esc(s){return String(s).replace(/[&<>"]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];});}
qs.forEach(function(q){q.querySelectorAll('button').forEach(function(b){b.addEventListener('click',function(){
  q.querySelectorAll('button').forEach(function(x){x.setAttribute('aria-pressed','false');});b.setAttribute('aria-pressed','true');
  ans[q.dataset.i]={cat:q.dataset.cat,v:+b.dataset.v};
  if(!started&&typeof gtag==='function'){gtag('event','shindan_start');started=true;}
  upd();
  var nx=q.nextElementSibling;if(nx&&!ans[nx.dataset.i])nx.scrollIntoView({behavior:'smooth',block:'center'});
});});});
go.addEventListener('click',function(){
  var sc={},mx={},tot=0;
  qs.forEach(function(q){mx[q.dataset.cat]=(mx[q.dataset.cat]||0)+2;sc[q.dataset.cat]=sc[q.dataset.cat]||0;});
  Object.keys(ans).forEach(function(i){var a=ans[i];sc[a.cat]+=a.v;tot+=a.v;});
  var pct=Math.round(tot/(N*2)*100);
  var lv=pct>=75?['集客の仕組みが回り始めています','土台はできています。数字をもとに、伸びている施策へ予算を寄せる判断を続けることで、さらに成果が安定します。']:
         pct>=45?['土台はあるものの、つながっていない部分があります','いくつかの施策は動いていますが、戦略・集客・商談化・体制のどこかで流れが止まっています。点数の低いところから手をつけるのが近道です。']:
                 ['集客の立て直しから始めると、成果が変わりやすい状態です','今は、施策の前に「何を、どの順番でやるか」を決めることがいちばん効きます。ひとつずつ整えれば、問い合わせの流れは変えられます。'];
  var keys=Object.keys(CATS);
  var order=keys.map(function(k){return [k,sc[k]/mx[k]];}).sort(function(a,b){return a[1]-b[1];});
  var bars=keys.map(function(k){var r=sc[k]/mx[k];return '<div class="sd-cat"><div class="lbl"><span>'+CATS[k].name+'</span><span>'+sc[k]+' / '+mx[k]+'</span></div><div class="track"><div class="fill" style="width:'+Math.round(r*100)+'%;background:'+CATS[k].color+'"></div></div></div>';}).join('');
  var adv=order.slice(0,2).map(function(o,idx){var k=o[0],r=o[1],c=CATS[k],t=r<0.4?c.low:(r<0.75?c.mid:c.high);
    return '<div class="a" style="--c:'+c.color+'"><h3>'+(idx===0?'まず見直したいところ：':'次に見直したいところ：')+c.name+'</h3><p>'+esc(t)+'</p>'+(c.link?'<a href="'+c.link+'">関連記事：'+esc(c.link_t)+' →</a>':'')+'</div>';}).join('');
  var r=document.getElementById('sd-result');
  r.innerHTML='<div class="sd-res"><p class="eb">RESULT</p><div class="score"><b>'+pct+'</b><span>点 / 100点</span></div><p class="lv">'+lv[0]+'</p><p class="lvd">'+lv[1]+'</p>'+
   '<div class="sd-cats">'+bars+'</div><div class="sd-adv">'+adv+'</div>'+
   '<div class="sd-cta"><p class="t">この結果をもとに、無料相談で次の一手を一緒に整理しませんか</p><p>無料相談（オンライン）では、次の3つをお伝えします。</p><ul><li>診断結果の見方と、自社で止まっているところ</li><li>売上の目標に向けて、何から始めるとよいか</li><li>外部に任せる場合の範囲と、おおよその費用</li></ul><p>社内にマーケティングの体制がなく、まるごと任せたい場合もご相談ください。</p>'+
   '<div class="btns"><a class="btn btn-red" href="/#contact">無料相談を申し込む</a><a class="btn btn-ghost" href="https://lin.ee/5DKzvf8P" target="_blank" rel="noopener">公式LINEで結果を相談する</a></div></div>'+
   '<div class="sd-retry"><button type="button" id="sd-again">もう一度診断する</button></div></div>';
  r.hidden=false;r.scrollIntoView({behavior:'smooth',block:'start'});
  if(typeof gtag==='function')gtag('event','shindan_complete',{score:pct,weakest:CATS[order[0][0]].name});
  document.getElementById('sd-again').addEventListener('click',function(){ans={};document.querySelectorAll('.sd-q button').forEach(function(x){x.setAttribute('aria-pressed','false');});r.hidden=true;upd();window.scrollTo({top:0,behavior:'smooth'});});
});
})();
</script>"""

SHINDAN_Q = ('<div class="sd-q" data-i="{i}" data-cat="{cat}"><p><span class="no">Q{no}</span><span class="sd-cn">{cn}</span></p><h2>{q}</h2>'
             '<div class="ch" role="group" aria-label="Q{n1} の回答"><button type="button" data-v="2" aria-pressed="false">はい</button>'
             '<button type="button" data-v="1" aria-pressed="false">一部できている</button><button type="button" data-v="0" aria-pressed="false">いいえ</button></div></div>')

SHINDAN_FAQ = [("診断に料金はかかりますか？", "かかりません。登録も不要で、結果はその場で表示されます。回答内容が送信・保存されることもありません。"),
               ("診断の結果をもとに相談できますか？", "はい。無料相談（オンライン）で、結果の見方と、自社の場合に何から始めるとよいかをお伝えします。"),
               ("どんな会社向けの診断ですか？", "主に年商数億〜数十億円の中小企業で、Web集客やマーケティングの体制に課題を感じている会社を想定しています。")]


def build_shindan():
    if not SHINDAN:
        return
    d = SHINDAN_DATA; path = '/shindan/'
    pub = set(c['slug'] for c in (COLUMNS if PREVIEW else PUBLISHED))
    titles = {c['slug']: c['title'] for c in COLUMNS_ALL}
    cats = {}
    for k, v in d['categories'].items():
        ln = next((x for x in v.get('links', []) if x in pub), None)
        cats[k] = {'name': v['name'], 'color': v['color'], 'low': v['low'], 'mid': v['mid'], 'high': v['high'],
                   'link': col_url({'slug': ln}) if ln else '', 'link_t': titles.get(ln, '')}
    qs = ''.join(SHINDAN_Q.format(i=i, cat=q['cat'], no='%02d' % (i + 1), cn=e(d['categories'][q['cat']]['name']), q=e(q['q']), n1=i + 1)
                 for i, q in enumerate(d['questions']))
    faq_html = ''.join('<details><summary>%s</summary><p>%s</p></details>' % (e(q), e(a)) for q, a in SHINDAN_FAQ)
    n = len(d['questions'])
    body = ('  <section class="panel block"><p class="crumb" style="margin:0 0 8px"><a href="/">TOP</a> / <span>Web集客 無料診断</span></p>\n'
            '  <div class="sd">\n'
            '  <div class="sd-hero"><p class="eb">FREE CHECK</p><h1>Web集客 無料診断<br>10問・3分で、集客がどこで止まっているか分かる</h1>\n'
            '  <p>「広告やホームページにお金をかけているのに、問い合わせが増えない」。その原因が、戦略・集客・商談化・体制のどこにあるのかを、10問の質問で確かめられます。</p>\n'
            '  <div class="tags"><span>登録不要</span><span>約3分</span><span>結果はその場で表示</span></div></div>\n'
            '  <div class="sd-prog" aria-hidden="true"><span id="sd-count">0 / %d</span><span class="bar"><i id="sd-bar"></i></span></div>\n'
            '  <div id="sd-qs">%s</div>\n'
            '  <div class="sd-submit"><button type="button" class="btn btn-red" id="sd-go" disabled>結果を見る</button><p class="sd-note" id="sd-left">すべての質問に答えると、結果が表示されます</p></div>\n'
            '  <div id="sd-result" hidden></div>\n'
            '  <section class="sd-faq"><h2>よくある質問</h2>%s</section>\n'
            '  </div></section>\n') % (n, qs, faq_html)
    body += SHINDAN_JS.replace('__CATS__', json.dumps(cats, ensure_ascii=False)).replace('__N__', str(n))
    objs = [{"@type": "WebPage", "@id": O + path, "url": O + path, "name": d['title'], "description": d['description'],
             "inLanguage": "ja", "isPartOf": {"@id": O + '/#website'}, "publisher": {"@id": ORG_ID}},
            crumbs([('TOP', '/'), ('Web集客 無料診断', path)]),
            {"@type": "FAQPage", "@id": O + path + '#faq', "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in SHINDAN_FAQ]}]
    write('shindan/index.html', page('ja', d['title'] + '｜MICHINARI（ミチナリ）', d['description'], path, path, None, body, objs,
                                     O + '/images/ogp.jpg', noindex=not d.get('publish', True)).replace('</head>', SHINDAN_CSS + '\n</head>', 1))


# ---------- セキュリティ：全ページの<head>に、読み込み先の制限・リファラー・他サイトへの埋め込み防止を入れる ----------
# GitHub Pages はレスポンスヘッダーを設定できないので、<meta> と小さなスクリプトで代わりにする。
# 新しく外部のサービス（動画・地図など）を使うときは CSP に追加すること。
CSP = ("default-src 'self'; "
       "script-src 'self' 'unsafe-inline' https://www.googletagmanager.com; "
       "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; "
       "font-src 'self' https://fonts.gstatic.com data:; "
       "img-src 'self' data: https:; "
       "connect-src 'self' https://formsubmit.co https://script.google.com https://script.googleusercontent.com https://*.google-analytics.com https://*.analytics.google.com https://www.googletagmanager.com; "
       "frame-src 'none'; object-src 'none'; base-uri 'self'; "
       "form-action 'self' https://formsubmit.co; upgrade-insecure-requests")
SEC_HEAD = ('<meta http-equiv="Content-Security-Policy" content="%s">\n'
            '<meta name="referrer" content="strict-origin-when-cross-origin">\n'
            '<script>if(window.top!==window.self){document.documentElement.style.display="none";try{window.top.location=window.self.location}catch(e){}}</script>') % CSP
SEC_SKIP = ('tools', 'app-src', 'dashboard', 'academy', 'preview', '.git', '.github', 'node_modules')


def harden():
    n = 0
    for dp, dns, fns in os.walk(ROOT):
        rel = os.path.relpath(dp, ROOT)
        if rel.split(os.sep)[0] in SEC_SKIP:
            dns[:] = []
            continue
        for fn in fns:
            if not fn.endswith('.html'):
                continue
            p = os.path.join(dp, fn)
            s = open(p, encoding='utf-8').read()
            if '<meta charset="utf-8">' not in s or 'http-equiv="refresh"' in s:
                continue
            s = re.sub(r'<meta http-equiv="Content-Security-Policy"[^>]*>\n<meta name="referrer"[^>]*>\n<script>if\(window\.top!==window\.self\).*?</script>\n', '', s, flags=re.S)
            s = s.replace('<meta charset="utf-8">', '<meta charset="utf-8">\n' + SEC_HEAD, 1)
            open(p, 'w', encoding='utf-8').write(s)
            n += 1
    return n


if __name__ == '__main__':
    ja = build_news('ja'); en = build_news('en')
    build_about('ja'); build_about('en'); build_privacy()
    update_top('ja', ja); update_top('en', en)
    build_columns()
    build_shindan()
    sitemap(ja, en)
    print('built: %d ja news, %d en news, hardened %d pages' % (len(ja), len(en), harden()))
    # 韓国語・中国語（香港）のページと4言語の切り替え（英語版から作る）
    sys.path.insert(0, str(ROOT / 'tools/i18n'))
    import build_i18n
    build_i18n.build()
    # 表示を速くする仕上げ（フォント・写真の大きさ・フォームの項目名）。必ず最後に
    sys.path.insert(0, str(ROOT / 'tools'))
    import speed
    speed.run()
