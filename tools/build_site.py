#!/usr/bin/env python3
"""MICHINARI HP の静的ページ生成スクリプト。

content/news.json（お知らせ）と content/site.json（会社・代表の情報）から、次を作り直します。
  - /news/ と /news/<slug>/（日本語）、/en/news/ と /en/news/<slug>/（英語）
  - /about/・/en/about/（事業者情報）、/privacy/（プライバシーポリシー）
  - assets/site.css・assets/site-en.css（index.html の <style> をそのまま書き出したもの）
  - images/og/news-<slug>.jpg（SNSで共有したときの画像 1200x630）
  - index.html・en/index.html の NEWS 配列と、<head> の hreflang・構造化データ
  - sitemap.xml

使い方：リポジトリのルートで  python3 tools/build_site.py
"""
import json, os, re, html, datetime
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
    if same: o["sameAs"] = same
    if org.get('foundingDate'): o["foundingDate"] = org['foundingDate']
    if org.get('email'): o["email"] = org['email']
    addr = org.get('address_ja' if lang == 'ja' else 'address_en')
    if addr: o["address"] = {"@type": "PostalAddress", "addressLocality": addr, "addressCountry": "JP"}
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
    return (ROOT / ('index.html' if lang == 'ja' else 'en/index.html')).read_text(encoding='utf-8')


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
/* アクセス解析（GA4）：LINEボタンのクリックを計測 */
document.addEventListener('click',function(e){
  var a=e.target.closest&&e.target.closest('a[href*="lin.ee"]');
  if(!a||typeof gtag!=='function')return;
  var s=a.closest('section[id],footer,header');
  gtag('event','line_click',{link_location:s?(s.id||s.tagName.toLowerCase()):'other'});
});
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
</style>"""


def page(lang, title, desc, path, ja_url, en_url, body, ld_objs, og_image, og_type='website', nav=None, published=None, noindex=False):
    header, footer = chrome(lang, ja_url, en_url, nav)
    css = '/assets/site.css' if lang == 'ja' else '/assets/site-en.css'
    meta_pub = ''
    if published:
        meta_pub = '\n<meta property="article:published_time" content="%s">' % iso(published)
    return """<!doctype html>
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
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Lexend:wght@500;600;700&family=DM+Mono:wght@400;500&family=Noto+Sans+JP:wght@400;500;700;900&display=swap">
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
               head_alt='A laptop and coffee on a desk by the window', suffix=' | MICHINARI (ミチナリ)', contact='/en/#contact'),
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


# ---------- 事業者情報・プライバシーポリシー ----------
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
        rows = [('屋号', 'MICHINARI（ミチナリ）'), ('代表者', '河本修司（Shuji Kawamoto）'),
                ('事業内容', '<ul><li>CMO代行（外部CMO・社外マーケティング責任者）</li><li>ブランディング</li><li>Web集客（広告・ホームページ・SNS・LINEの運用）</li><li>GA4の設定・アクセス解析</li><li>Webマーケティング研修（担当者育成・内製化）</li></ul>'),
                ('所在地', e(org['address_ja']) if org.get('address_ja') else todo('【所在地：公開する範囲を記入】')),
                ('対応地域', '東京・広島・福岡を中心に、全国に対応（打ち合わせはオンラインでも行います）'),
                ('開業', fmt_date_ja(org['foundingDate']) if org.get('foundingDate') else todo('【開業年月を記入】')),
                ('お問い合わせ', '<a href="/#contact">お問い合わせフォーム</a>／<a href="https://lin.ee/5DKzvf8P" target="_blank" rel="noopener">公式LINE ↗</a>' + (('／<a href="mailto:%s">%s</a>' % (e(org['email']), e(org['email']))) if org.get('email') else '')),
                ('関連リンク', '<a href="https://note.com/shuji2000_jp" target="_blank" rel="noopener">note ↗</a>／<a href="https://x.com/shuji2000_jp" target="_blank" rel="noopener">X ↗</a>／<a href="https://www.threads.com/@michinari_cmo" target="_blank" rel="noopener">Threads ↗</a>')]
        title = '事業者情報｜MICHINARI（ミチナリ）'
        desc = 'MICHINARI（ミチナリ）の事業者情報。代表・河本修司（Shuji Kawamoto）。中小企業向けのCMO代行、ブランディング、Web集客、GA4設定、Webマーケティング研修を行っています。'
        h1, sm, lead, crumb = '事業者情報', 'Company', 'MICHINARI（ミチナリ）代表・河本修司（Shuji Kawamoto）', 'TOP'
    else:
        rows = [('Business name', 'MICHINARI (ミチナリ)'), ('Representative', 'Shuji Kawamoto (河本修司), Founder &amp; Representative'),
                ('Services', '<ul><li>Outside CMO (fractional marketing lead)</li><li>Branding</li><li>Digital marketing (ads, websites, social media and LINE)</li><li>GA4 setup and analytics</li><li>Digital marketing training (in-house team building)</li></ul>'),
                ('Location', e(org['address_en']) if org.get('address_en') else todo('[Location: enter what you want to publish]')),
                ('Service area', 'Tokyo, Hiroshima and Fukuoka, and anywhere in Japan (meetings online as well)'),
                ('Founded', fmt_date_en(org['foundingDate']) if org.get('foundingDate') else todo('[Enter month and year]')),
                ('Contact', '<a href="/en/#contact">Contact form</a> / <a href="https://lin.ee/5DKzvf8P" target="_blank" rel="noopener">LINE ↗</a>' + ((' / <a href="mailto:%s">%s</a>' % (e(org['email']), e(org['email']))) if org.get('email') else ''))]
        title = 'Company | MICHINARI (ミチナリ)'
        desc = 'Company information for MICHINARI (ミチナリ), led by founder Shuji Kawamoto (河本修司): outside CMO, branding, digital marketing, GA4 setup and marketing training.'
        h1, sm, lead, crumb = 'Company', 'About', 'MICHINARI (ミチナリ) — Founder &amp; Representative: Shuji Kawamoto (河本修司)', 'TOP'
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
        <p>MICHINARI（ミチナリ）における個人情報の取り扱いについて</p>
      </div>
    </section>
  </div>
  <section class="panel block"><div class="article legal">
<p>MICHINARI（ミチナリ）（以下「当方」）は、個人情報の保護に関する法律（以下「個人情報保護法」）その他の関係法令を守り、お客さまの個人情報を次のとおり取り扱います。</p>

<h2>1. 事業者の名称・代表者・所在地</h2>
<p>屋号：MICHINARI（ミチナリ）<br>代表者：河本修司（Shuji Kawamoto）<br>所在地：{addr}</p>

<h2>2. 取得する個人情報</h2>
<p>当方は、次の個人情報を取得します。</p>
<ul>
<li>お問い合わせフォームでご入力いただく情報：会社名・屋号、お名前、メールアドレス、電話番号、ホームページURL、ご相談の種類、ご相談内容、当方を知ったきっかけ</li>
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
<li>当方のサービスやセミナー・相談会などのご案内（ご希望されない場合は停止します）</li>
<li>当サイトとサービスの改善、利用状況の分析</li>
<li>法令にもとづく対応</li>
</ol>

<h2>4. 外部サービスの利用（業務の委託）</h2>
<p>当方は、上記の利用目的のために、次の外部サービスを利用しています。各サービスの提供者に対しては、個人情報の安全な管理が行われるよう、必要な確認を行います。</p>
<ul>
<li>お問い合わせフォームの送信：FormSubmit（formsubmit.co）。フォームに入力された内容は、このサービスを経由して当方にメールで届きます。{fs}</li>
<li>公式LINEアカウント：LINEヤフー株式会社が提供するLINE公式アカウント</li>
<li>メールの受信・保管：{mail}</li>
</ul>

<h2>5. Cookieとアクセス解析（Googleアナリティクス）</h2>
<p>当サイトでは、利用状況を把握し、サイトを改善するために、Google LLCが提供するアクセス解析ツール「Googleアナリティクス（GA4）」を使用しています。Googleアナリティクスは、Cookieを使って閲覧の情報を収集します。収集されるデータは匿名で、個人を特定するものではありません。</p>
<p>データの取り扱いについては、<a href="https://policies.google.com/technologies/partner-sites?hl=ja" target="_blank" rel="noopener">Googleのポリシー ↗</a>をご覧ください。データの収集を止めたい場合は、ブラウザの設定でCookieを無効にするか、<a href="https://tools.google.com/dlpage/gaoptout?hl=ja" target="_blank" rel="noopener">Googleアナリティクス オプトアウト アドオン ↗</a>をご利用ください。</p>

<h2>6. 第三者への提供</h2>
<p>当方は、次の場合を除き、ご本人の同意なく個人情報を第三者に提供しません。</p>
<ul>
<li>法令にもとづく場合</li>
<li>人の生命・身体・財産の保護のために必要で、ご本人の同意を得ることが難しい場合</li>
<li>公衆衛生の向上や児童の健全な育成のために特に必要で、ご本人の同意を得ることが難しい場合</li>
<li>国の機関や地方公共団体などが法令で定める事務を行うことに協力する必要があり、ご本人の同意を得ることで支障が出るおそれがある場合</li>
<li>利用目的の達成に必要な範囲で、個人情報の取り扱いを委託する場合（「4. 外部サービスの利用」）</li>
</ul>
<p>なお、ご支援にあたり当方のチームメンバー（業務委託先）と情報を共有する場合は、事前にお客さまにお知らせします。{team}</p>

<h2>7. 安全管理</h2>
<p>当方は、個人情報への不正アクセス、紛失、漏えいなどを防ぐため、アクセスできる人の限定、パスワードの管理、端末のセキュリティ対策など、必要かつ適切な措置をとります。</p>

<h2>8. 開示・訂正・利用停止などのご請求</h2>
<p>ご本人から、保有する個人情報の利用目的の通知、開示、訂正・追加・削除、利用の停止・消去、第三者提供の停止、第三者提供記録の開示を求められた場合は、ご本人であることを確認したうえで、法令にもとづき遅滞なく対応します。</p>
<p>ご請求は、下記の窓口までご連絡ください。手数料は{fee}です。</p>

<h2>9. お問い合わせ窓口</h2>
<p>MICHINARI（ミチナリ） 個人情報のお問い合わせ窓口<br>担当：河本修司<br>{contact}<br>お問い合わせフォーム：<a href="/#contact">https://michinari-inc.jp/#contact</a></p>

<h2>10. このポリシーの変更</h2>
<p>当方は、法令の変更やサービス内容の変更にあわせて、このポリシーを変更することがあります。変更した場合は、このページでお知らせします。</p>

<p style="margin-top:32px">制定日：{date}<br>最終改定日：{date}</p>
  </div></section>""".format(addr=addr, contact=contact, date=todo('【2026年◯月◯日】'),
                             fs=todo('【要確認】FormSubmitは米国の事業者が提供するサービスです。外国にある第三者への提供（個人情報保護法第28条）にあたるか、フォームの同意文とあわせて確認してください。'),
                             mail=todo('【例：Google（Gmail）など、使っているサービスを記入】'),
                             team=todo('【要確認】チームで支援する場合の共有方法と表現'), fee=todo('【無料／◯円：どちらか記入】'))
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
        arr.append({"id": n['id'], "date": jd(n['date']), "cat": c['cat'], "thumb": th, "title": c['title'], "body": c['body'], "url": news_url(n, lang)})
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
COLUMNS = json.loads((ROOT / 'content/columns.json').read_text(encoding='utf-8')) if (ROOT / 'content/columns.json').exists() else []
COLUMNS.sort(key=lambda c: c['date'], reverse=True)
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
@media (max-width:640px){.col-card a{grid-template-columns:1fr}.article .author{flex-direction:column}}
</style>"""


def col_url(c):
    return '/column/' + c['slug'] + '/'


def col_og(c):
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
        body = (ROOT / c['body']).read_text(encoding='utf-8')
        upd = c.get('updated') or c['date']
        upd_html = '<span class="updated">更新 <time datetime="%s">%s</time></span>' % (upd, jd(upd)) if upd != c['date'] else ''
        art = """  <section class="panel block"><p class="crumb" style="margin:0 0 8px"><a href="/">TOP</a> / <a href="{lp}">コラム</a> / <span>{title}</span></p>
  <article class="article">
<img class="hero-img" src="/{img}" width="1200" height="630" alt="{alt}">
<div class="article-meta" style="margin-top:16px"><time datetime="{d}">{dj}</time>{upd}<span class="cat">{cat}</span><span>河本修司</span></div>
<h1>{title}</h1>
<div class="body">
{body}
</div>
<div class="article-foot"><a class="back" href="{lp}">コラム一覧へ戻る</a><a class="back" href="/news/">お知らせ一覧</a></div>
  </article></section>""".format(lp=lp, title=e(c['title']), img=c['image'], alt=e(c.get('image_alt', '')), d=c['date'], dj=jd(c['date']),
                                 upd=upd_html, cat=e(c['cat']), body=body)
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
                   og_type='article', published=c['date']).replace('</head>', COL_CSS + '\n</head>', 1))
        cards.append('<li class="col-card"><a href="%s"><img src="/%s" alt="" loading="lazy" width="1200" height="630"><div><div class="article-meta"><time datetime="%s">%s</time><span class="cat">%s</span></div><p class="t">%s</p><p class="d">%s</p></div></a></li>'
                     % (path, c['image'], c['date'], jd(c['date']), e(c['cat']), e(c['title']), e(c['description'])))
    body = """  <section class="panel block"><p class="crumb" style="margin:0 0 8px"><a href="/">TOP</a> / <span>コラム</span></p>
  <h1 style="font-size:clamp(24px,3vw,32px);font-weight:900">コラム</h1>
  <p style="margin-top:10px">中小企業のWebマーケティング、外部CMO、内製化、AI活用について、支援の現場で見てきたことをまとめています。</p>
  <ul class="col-list" style="margin-top:24px">
{cards}
  </ul></section>""".format(cards='\n'.join(cards))
    objs = [{"@type": "CollectionPage", "@id": O + lp, "url": O + lp, "name": "コラム｜MICHINARI（ミチナリ）", "inLanguage": "ja",
             "isPartOf": {"@id": O + '/#website'},
             "mainEntity": {"@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": O + col_url(c)} for i, c in enumerate(COLUMNS)]}},
            crumbs([('TOP', '/'), ('コラム', lp)])]
    write('column/index.html', page('ja', 'コラム｜MICHINARI（ミチナリ）',
          'MICHINARI（ミチナリ）代表・河本修司のコラム。中小企業のWebマーケティング、外部CMO、内製化、AI活用について、支援の現場から解説します。',
          lp, lp, None, body, objs, O + '/images/ogp.jpg').replace('</head>', COL_CSS + '\n</head>', 1))
    return COLUMNS


if __name__ == '__main__':
    ja = build_news('ja'); en = build_news('en')
    build_about('ja'); build_about('en'); build_privacy()
    update_top('ja', ja); update_top('en', en)
    build_columns()
    sitemap(ja, en)
    print('built: %d ja news, %d en news' % (len(ja), len(en)))
