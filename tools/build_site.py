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
.article .body .nlink{margin-top:16px;background:#f4f6f9;border-radius:8px;padding:12px 16px;font-weight:700}
.article .body .nlink a{color:var(--ink)}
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
    if SHINDAN:
        add('/shindan/', '/shindan/', None, upd)
    if SIM:
        add('/simulator/', '/simulator/', None, upd)
    if SVC and SVC_DATA.get('publish', True):
        add('/service/cmo/', '/service/cmo/', None, SVC_DATA.get('updated', upd))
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
SIM_DATA = json.loads((ROOT / 'content/simulator.json').read_text(encoding='utf-8')) if (ROOT / 'content/simulator.json').exists() else None
SIM = bool(SIM_DATA) and (SIM_DATA.get('publish', True) or PREVIEW)
SVC_DATA = json.loads((ROOT / 'content/service-cmo.json').read_text(encoding='utf-8')) if (ROOT / 'content/service-cmo.json').exists() else None
SVC = bool(SVC_DATA) and (SVC_DATA.get('publish', True) or PREVIEW)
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
<p>{s}（30分・オンライン）で今の状況を伺い、後日、次の2つを1枚にまとめてお送りします。ここまでは無料です。</p>
<ul class="cta-list">
<li>今いちばんの課題は何か</li>
<li>何から、どの順番で手をつけるとよいか</li>
</ul>
<p>その先のご依頼は、内容を見てからで大丈夫です。MICHINARIは、Web支援・新規事業支援・内製化支援・AIによる業務効率化と、社内にマーケティングの責任者がいない会社向けの外部CMOで、戦略から実行、社内への引き継ぎまで一気通貫でご支援します。無理な営業はしません。</p>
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
    if not SIM:  # シミュレーターが未公開なら、そこへの案内を外す
        body = re.sub(r'<div class="mid-cta">(?:(?!</div>).)*?href="/simulator/".*?</div>\n?', '', body, flags=re.S)
        body = re.sub(r'<a href="/simulator/">(.*?)</a>', r'\1', body, flags=re.S)
    if 'class="author"' not in body:
        body += '\n' + AUTHOR_HTML
    if 'class="col-cta"' not in body:
        body += '\n' + CTA_HTML.format(t=e(c.get('cta_title', 'まずは30分、自社の状況を話してみませんか')), s=e(c.get('shindan', '無料診断・相談')))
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
<div class="article-meta" style="margin-top:16px"><time datetime="{d}">{dj}</time>{upd}<span class="cat">{cat}</span><span>河本修司</span></div>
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
   '<div class="sd-cta"><p class="t">この結果をもとに、30分で次の一手を一緒に整理しませんか</p><p>無料相談（オンライン）では、次の3つをお伝えします。</p><ul><li>診断結果の見方と、自社で止まっているところ</li><li>売上の目標に向けて、何から始めるとよいか</li><li>外部に任せる場合の範囲と、おおよその費用</li></ul><p>社内にマーケティングの体制がなく、まるごと任せたい場合もご相談ください。</p>'+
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
               ("診断の結果をもとに相談できますか？", "はい。無料相談（30分・オンライン）で、結果の見方と、自社の場合に何から始めるとよいかをお伝えします。"),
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


# ---------- マーケティング投資シミュレーター（キラーコンテンツ2） ----------
SIM_CSS = """<style>
.sm{max-width:820px;margin:0 auto;padding:16px 0}
.sm-hero{border-radius:14px;padding:28px 26px;background:linear-gradient(135deg,#0E7C86,#1D2352);color:#fff}
.sm-hero .eb{font:500 12px var(--mono);letter-spacing:.14em;opacity:.85}
.sm-hero h1{margin-top:8px;font-size:clamp(22px,3vw,30px);font-weight:900;line-height:1.55;color:#fff}
.sm-hero p{margin-top:10px;line-height:1.9;color:#fff}
.sm-tabs{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-top:20px}
.sm-tabs button{min-height:52px;border-radius:10px;border:1.5px solid var(--line);background:#fff;font-weight:700;font-size:15px;font-family:inherit;cursor:pointer;color:var(--ink);padding:8px 10px;line-height:1.5}
.sm-tabs button[aria-selected="true"]{background:#1D2352;border-color:#1D2352;color:#fff}
.sm-panel{margin-top:16px;border:1px solid var(--line);border-radius:14px;padding:20px;background:#fff}
.sm-panel h2{font-size:18px;font-weight:900;line-height:1.6}
.sm-panel .lead{margin-top:6px;font-size:14.5px;line-height:1.9;color:var(--muted)}
.sm-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:12px;margin-top:14px}
.sm-f label{display:block;font-weight:700;font-size:14px}
.sm-f .in{display:flex;align-items:center;gap:6px;margin-top:6px}
.sm-f input{width:100%;min-height:46px;border:1.5px solid var(--line);border-radius:8px;padding:8px 10px;font-size:17px;font-family:inherit;text-align:right}
.sm-f input:focus{outline:2px solid #0E7C86;border-color:#0E7C86}
.sm-f .u{font-size:14px;color:var(--muted);white-space:nowrap}
.sm-f .h{font-size:12.5px;color:var(--muted);margin-top:4px;line-height:1.6}
.sm-out{margin-top:18px;border-radius:12px;background:#f4f6f9;padding:16px}
.sm-kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px}
.sm-kpi{background:#fff;border-radius:10px;padding:12px 14px;border-top:4px solid var(--c,#1D2352)}
.sm-kpi .k{font-size:12.5px;color:var(--muted);line-height:1.5}
.sm-kpi .v{font:700 26px var(--mono);color:var(--c,#1D2352);margin-top:2px;white-space:nowrap}
.sm-kpi .v small{font:700 13px inherit;font-family:'Noto Sans JP',sans-serif;margin-left:2px}
.sm-fun{margin-top:14px;display:grid;gap:8px;justify-items:center}
.sm-fun div{border-radius:8px;color:#fff;text-align:center;padding:9px 10px;font-weight:700;font-size:14.5px;line-height:1.5}
.sm-msg{margin-top:14px;line-height:1.9;font-size:15px}
.sm-msg b{color:#C2412F}
.sm-bars{margin-top:14px;display:grid;gap:12px}
.sm-bar .l{display:flex;justify-content:space-between;gap:8px;font-weight:700;font-size:14px}
.sm-bar .t{margin-top:5px;height:22px;background:#e6e9ee;border-radius:6px;overflow:hidden}
.sm-bar .f{height:100%;border-radius:6px;transition:width .3s}
.sm-note{margin-top:10px;font-size:12.5px;color:var(--muted);line-height:1.7}
.sm-cta{margin-top:20px;border-radius:12px;background:#1D2352;color:#fff;padding:22px}
.sm-cta p{color:#fff;line-height:1.9;margin-top:4px}
.sm-cta .t{font-weight:900;font-size:18px}
.sm-cta .btns{display:flex;flex-wrap:wrap;gap:10px;margin-top:14px}
.sm-cta .btn-ghost{background:transparent;color:#fff;border-color:#fff}
.sm-rel{margin-top:22px}
.sm-rel h2{font-size:17px;font-weight:900}
.sm-rel ul{margin-top:8px;display:grid;gap:8px}
.sm-rel a{display:block;border:1px solid var(--line);border-radius:8px;padding:12px 14px;background:#fff;font-weight:700;text-decoration:none;color:var(--ink)}
.sm-faq{margin-top:30px}
.sm-faq h2{font-size:19px;font-weight:900;padding-left:14px;border-left:4px solid var(--red)}
.sm-faq details{margin-top:8px;border:1px solid var(--line);border-radius:8px;padding:12px 16px;background:#fff}
.sm-faq summary{font-weight:700;cursor:pointer}
.sm-faq details p{margin-top:8px;font-size:15px;line-height:1.9}
@media (max-width:640px){.sm-hero{padding:22px 18px}.sm-panel{padding:16px}.sm-tabs button{font-size:14px}}
</style>"""

SIM_BODY = """  <section class="panel block"><p class="crumb" style="margin:0 0 8px"><a href="/">TOP</a> / <span>マーケティング投資シミュレーター</span></p>
  <div class="sm">
  <div class="sm-hero"><p class="eb">SIMULATOR</p><h1>マーケティング投資シミュレーター<br>売上目標から、必要な問い合わせ数と投資の回収を計算</h1>
  <p>「月に何件の問い合わせがあれば目標に届くのか」「マーケティングに月いくらまでなら投資できるのか」。自社の数字を入れるだけで、その場で計算できます。社員を採用する場合と外部CMOに任せる場合の、年間コストの比較もできます。</p></div>
  <div class="sm-tabs" role="tablist">
   <button type="button" role="tab" id="t-a" aria-selected="true" aria-controls="p-a">① 必要な問い合わせ数と投資回収</button>
   <button type="button" role="tab" id="t-b" aria-selected="false" aria-controls="p-b">② 社員採用と外部CMOの比較</button>
  </div>
  <div class="sm-panel" id="p-a" role="tabpanel" aria-labelledby="t-a">
   <h2>売上目標から、必要な問い合わせ数と投資の回収を計算</h2>
   <p class="lead">分かる範囲で入れてください。分からない項目は、最初の数字（例）のままで大丈夫です。</p>
   <div class="sm-grid">
    <div class="sm-f"><label for="a-goal">年間で増やしたい売上</label><div class="in"><input id="a-goal" type="number" inputmode="decimal" min="0" value="2400"><span class="u">万円</span></div></div>
    <div class="sm-f"><label for="a-price">受注1件あたりの売上</label><div class="in"><input id="a-price" type="number" inputmode="decimal" min="0" value="100"><span class="u">万円</span></div><p class="h">継続して取引が続く商品は、続く期間の合計で</p></div>
    <div class="sm-f"><label for="a-margin">粗利率</label><div class="in"><input id="a-margin" type="number" inputmode="decimal" min="0" max="100" value="40"><span class="u">%</span></div></div>
    <div class="sm-f"><label for="a-close">成約率（商談 → 受注）</label><div class="in"><input id="a-close" type="number" inputmode="decimal" min="0" max="100" value="25"><span class="u">%</span></div></div>
    <div class="sm-f"><label for="a-meet">商談化率（問い合わせ → 商談）</label><div class="in"><input id="a-meet" type="number" inputmode="decimal" min="0" max="100" value="50"><span class="u">%</span></div></div>
    <div class="sm-f"><label for="a-inv">毎月のマーケティング投資</label><div class="in"><input id="a-inv" type="number" inputmode="decimal" min="0" value="40"><span class="u">万円/月</span></div><p class="h">支援費＋広告費など</p></div>
   </div>
   <div class="sm-out" aria-live="polite">
    <div class="sm-kpis">
     <div class="sm-kpi" style="--c:#1D2352"><p class="k">必要な問い合わせ</p><p class="v" id="o-lead">-</p></div>
     <div class="sm-kpi" style="--c:#0E7C86"><p class="k">必要な商談</p><p class="v" id="o-meet">-</p></div>
     <div class="sm-kpi" style="--c:#C2412F"><p class="k">必要な受注</p><p class="v" id="o-win">-</p></div>
     <div class="sm-kpi" style="--c:#4A4E8C"><p class="k">投資の回収に必要な受注</p><p class="v" id="o-be">-</p></div>
    </div>
    <div class="sm-fun" id="o-fun"></div>
    <p class="sm-msg" id="o-msg"></p>
    <p class="sm-note">※入力した数字をもとにした目安の計算です。実際の成果を約束するものではありません。入力した内容は送信・保存されません。</p>
   </div>
  </div>
  <div class="sm-panel" id="p-b" role="tabpanel" aria-labelledby="t-b" hidden>
   <h2>マーケティング責任者を社員で採用する場合と、外部CMOに任せる場合の比較</h2>
   <p class="lead">採用を考えている年収を入れると、1年目と2年目以降の年間コストを比べられます。</p>
   <div class="sm-grid">
    <div class="sm-f"><label for="b-sal">採用する人の年収</label><div class="in"><input id="b-sal" type="number" inputmode="decimal" min="0" value="600"><span class="u">万円</span></div></div>
    <div class="sm-f"><label for="b-ins">社会保険料（会社負担）</label><div class="in"><input id="b-ins" type="number" inputmode="decimal" min="0" max="100" value="15"><span class="u">%</span></div><p class="h">年収に対する割合の目安</p></div>
    <div class="sm-f"><label for="b-fee">採用費（人材紹介の手数料など）</label><div class="in"><input id="b-fee" type="number" inputmode="decimal" min="0" max="100" value="35"><span class="u">%</span></div><p class="h">年収に対する割合。自社で採用するなら0</p></div>
    <div class="sm-f"><label for="b-cmo">外部CMOの月額</label><div class="in"><input id="b-cmo" type="number" inputmode="decimal" min="0" value="30"><span class="u">万円/月</span></div><p class="h">相場は月10万円台〜50万円以上。初期値は相場の中ほどの例</p></div>
   </div>
   <div class="sm-out" aria-live="polite">
    <div class="sm-kpis">
     <div class="sm-kpi" style="--c:#6f747a"><p class="k">社員採用・1年目</p><p class="v" id="o-y1">-</p></div>
     <div class="sm-kpi" style="--c:#8f9499"><p class="k">社員採用・2年目以降（毎年）</p><p class="v" id="o-y2">-</p></div>
     <div class="sm-kpi" style="--c:#C2412F"><p class="k">外部CMO（年間）</p><p class="v" id="o-cy">-</p></div>
    </div>
    <div class="sm-bars" id="o-bars"></div>
    <p class="sm-msg" id="o-msg2"></p>
    <p class="sm-note">※社会保険料の割合と採用費は一般的な目安です。外部CMOの費用は、広告運用などの実行をどこまで任せるかで変わります。入力した内容は送信・保存されません。</p>
   </div>
  </div>
  <div class="sm-cta"><p class="t">この計算を、自社の実際の数字で一緒にやりませんか</p>
  <p>無料相談（30分・オンライン）では、今の問い合わせ数や受注の数字を伺い、目標に届くための打ち手と、投資をどれくらいで回収できそうかを一緒に整理します。戦略づくりから実行、内製化まで一気通貫でお引き受けしているので、社内にマーケティングの体制がない会社さまもご相談ください。</p>
  <div class="btns"><a class="btn btn-red" href="/#contact">無料相談を申し込む</a><a class="btn btn-ghost" href="https://lin.ee/5DKzvf8P" target="_blank" rel="noopener">公式LINEで相談する</a></div></div>
  __REL__
  <section class="sm-faq"><h2>よくある質問</h2>__FAQ__</section>
  </div></section>
"""

SIM_JS = """<script>
(function(){
function v(id){var x=parseFloat(document.getElementById(id).value);return isFinite(x)&&x>=0?x:0;}
function f1(x){return (Math.round(x*10)/10).toLocaleString('ja-JP');}
function f0(x){return Math.round(x).toLocaleString('ja-JP');}
function man(x){return x>=10000?f1(x/10000)+'<small>億円</small>':f0(x)+'<small>万円</small>';}
var sent={};
function track(t){if(sent[t])return;sent[t]=1;if(typeof gtag==='function')gtag('event','simulator_use',{tab:t});}
function calcA(){
  var goal=v('a-goal'),price=v('a-price'),mg=v('a-margin')/100,cl=v('a-close')/100,mt=v('a-meet')/100,inv=v('a-inv');
  var win=price>0?goal/price/12:0, meet=cl>0?win/cl:0, lead=mt>0?meet/mt:0, gp=price*mg, be=gp>0?inv/gp:0;
  document.getElementById('o-lead').innerHTML=f1(lead)+'<small>件/月</small>';
  document.getElementById('o-meet').innerHTML=f1(meet)+'<small>件/月</small>';
  document.getElementById('o-win').innerHTML=f1(win)+'<small>件/月</small>';
  document.getElementById('o-be').innerHTML=f1(be)+'<small>件/月</small>';
  var mx=Math.max(lead,0.0001);
  document.getElementById('o-fun').innerHTML=[['問い合わせ',lead,'#1D2352'],['商談',meet,'#0E7C86'],['受注',win,'#C2412F']].map(function(r){return '<div style="width:'+Math.max(34,Math.min(100,r[1]/mx*100))+'%;background:'+r[2]+'">'+r[0]+' 月'+f1(r[1])+'件</div>';}).join('');
  var yGp=goal*mg, yInv=inv*12, roi=yInv>0?yGp/yInv:0, msg='';
  if(price<=0||cl<=0||mt<=0){msg='受注1件あたりの売上・成約率・商談化率を入れると計算できます。';}
  else{msg='目標を達成するには、月に約<b>'+f1(lead)+'件</b>の問い合わせが必要です。毎月の投資'+f0(inv)+'万円は、月に<b>'+f1(be)+'件</b>の受注で回収できる計算です。';
    if(yInv>0)msg+=' 目標どおりに売上が増えると、年間の粗利の増加は約'+f0(yGp)+'万円で、年間の投資'+f0(yInv)+'万円の<b>約'+f1(roi)+'倍</b>になります。';}
  document.getElementById('o-msg').innerHTML=msg;
}
function calcB(){
  var s=v('b-sal'),ins=v('b-ins')/100,fee=v('b-fee')/100,c=v('b-cmo');
  var y1=s*(1+ins)+s*fee, y2=s*(1+ins), cy=c*12, mx=Math.max(y1,y2,cy,0.0001);
  document.getElementById('o-y1').innerHTML=man(y1);
  document.getElementById('o-y2').innerHTML=man(y2);
  document.getElementById('o-cy').innerHTML=man(cy);
  document.getElementById('o-bars').innerHTML=[['社員採用・1年目',y1,'#6f747a'],['社員採用・2年目以降',y2,'#8f9499'],['外部CMO（年間）',cy,'#C2412F']].map(function(r){return '<div class="sm-bar"><div class="l"><span>'+r[0]+'</span><span>'+f0(r[1])+'万円</span></div><div class="t"><div class="f" style="width:'+(r[1]/mx*100)+'%;background:'+r[2]+'"></div></div></div>';}).join('');
  var d=y1-cy, msg;
  if(d>0)msg='1年目は、外部CMOのほうが約<b>'+f0(d)+'万円</b>おさえられる計算です。まず外部CMOで成果の出る型をつくり、そのあと社内に担当者を置いて引き継ぐ進め方もできます。';
  else msg='この条件では、社員を採用するほうが費用をおさえられる計算です。社内で判断できる人を育てる前提なら、最初の数か月だけ外部の力を借りる方法もあります。';
  document.getElementById('o-msg2').innerHTML=msg;
}
['a-goal','a-price','a-margin','a-close','a-meet','a-inv'].forEach(function(id){document.getElementById(id).addEventListener('input',function(){calcA();track('roi');});});
['b-sal','b-ins','b-fee','b-cmo'].forEach(function(id){document.getElementById(id).addEventListener('input',function(){calcB();track('hire');});});
var tabs=[['t-a','p-a'],['t-b','p-b']];
tabs.forEach(function(t){document.getElementById(t[0]).addEventListener('click',function(){tabs.forEach(function(u){var on=u[0]===t[0];document.getElementById(u[0]).setAttribute('aria-selected',on?'true':'false');document.getElementById(u[1]).hidden=!on;});});});
calcA();calcB();
})();
</script>"""

SIM_FAQ = [("シミュレーターの結果は正確ですか？", "入力した数字をもとにした目安の計算です。実際の問い合わせ数や受注数は、業種や商品、今の集客の状態によって変わります。自社に合った数字は、無料相談で一緒に確かめることができます。"),
           ("成約率や商談化率が分からない場合は？", "最初に入っている数字（例）のままで計算できます。正確な数字を知るには、まず問い合わせ・商談・受注の数を毎月記録することから始めるのがおすすめです。"),
           ("入力した内容は保存されますか？", "保存されません。計算はすべてお使いの画面の中で行われ、どこにも送信されません。")]


def build_simulator():
    if not SIM:
        return
    d = SIM_DATA; path = '/simulator/'
    pub = set(c['slug'] for c in (COLUMNS if PREVIEW else PUBLISHED))
    titles = {c['slug']: c['title'] for c in COLUMNS_ALL}
    rel = [s_ for s_ in d.get('related', []) if s_ in pub]
    rel_html = ('<section class="sm-rel"><h2>あわせて読みたい</h2><ul>%s</ul></section>' % ''.join(
        '<li><a href="%s">%s →</a></li>' % (col_url({'slug': s_}), e(titles[s_])) for s_ in rel)) if rel else ''
    faq_html = ''.join('<details><summary>%s</summary><p>%s</p></details>' % (e(q), e(a)) for q, a in SIM_FAQ)
    body = SIM_BODY.replace('__REL__', rel_html).replace('__FAQ__', faq_html) + SIM_JS
    objs = [{"@type": "WebPage", "@id": O + path, "url": O + path, "name": d['title'], "description": d['description'],
             "inLanguage": "ja", "isPartOf": {"@id": O + '/#website'}, "publisher": {"@id": ORG_ID}},
            {"@type": "WebApplication", "@id": O + path + '#app', "name": "マーケティング投資シミュレーター", "url": O + path,
             "applicationCategory": "BusinessApplication", "operatingSystem": "Any", "inLanguage": "ja",
             "offers": {"@type": "Offer", "price": "0", "priceCurrency": "JPY"}, "provider": {"@id": ORG_ID}},
            crumbs([('TOP', '/'), ('マーケティング投資シミュレーター', path)]),
            {"@type": "FAQPage", "@id": O + path + '#faq', "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in SIM_FAQ]}]
    write('simulator/index.html', page('ja', d['title'] + '｜MICHINARI（ミチナリ）', d['description'], path, path, None, body, objs,
                                       O + '/images/ogp.jpg', noindex=not d.get('publish', True)).replace('</head>', SIM_CSS + '\n</head>', 1))


# ---------- サービスページ（外部CMO） ----------
def build_service():
    if not SVC:
        return
    d = SVC_DATA; path = '/service/cmo/'
    body = finish_body(d, (ROOT / d['body']).read_text(encoding='utf-8')).replace('\n' + AUTHOR_HTML, '')  # サービスページには「この記事を書いた人」を出さない
    art = """  <section class="panel block"><p class="crumb" style="margin:0 0 8px"><a href="/">TOP</a> / <span>外部CMO</span></p>
  <article class="article">
<p class="role-n" style="margin-top:4px">SERVICE</p>
<h1>{h1}</h1>
<div class="body">
{body}
</div>
<div class="article-foot"><a class="back" href="/column/">コラム一覧</a><a class="back" href="/">TOPへ戻る</a></div>
  </article></section>""".format(h1=e(d['h1']), body=body)
    objs = [{"@type": "Service", "@id": O + path + '#service', "name": "外部CMO（社外マーケティング責任者）", "serviceType": "外部CMO・CMO代行",
             "description": d['description'], "url": O + path, "provider": {"@id": ORG_ID}, "inLanguage": "ja",
             "areaServed": [{"@type": "Country", "name": "日本"}],
             },
            crumbs([('TOP', '/'), ('外部CMO', path)])]
    faq = faq_from(body)
    if faq:
        objs.append({"@type": "FAQPage", "@id": O + path + '#faq', "mainEntity": faq})
    write('service/cmo/index.html', page('ja', d['title'] + '｜MICHINARI（ミチナリ）', d['description'], path, path, None, art, objs,
                                         O + '/images/ogp.jpg', noindex=not d.get('publish', True)).replace('</head>', COL_CSS + '\n</head>', 1))


if __name__ == '__main__':
    ja = build_news('ja'); en = build_news('en')
    build_about('ja'); build_about('en'); build_privacy()
    update_top('ja', ja); update_top('en', en)
    build_columns()
    build_shindan()
    build_simulator()
    build_service()
    sitemap(ja, en)
    print('built: %d ja news, %d en news' % (len(ja), len(en)))
