# MICHINARI HP 英語版（/en/）：トップ・サービス・会社案内・お問い合わせを書き出す
# tools/build_v5.py の最後から呼ばれる（部品 sec・feats・flow・faq・splash・CITY などは build_v5.py のものを使う）。
# 文章はこのファイルで直す。お知らせ（/en/news/）と会社情報（/en/about/）は tools/build_site.py が作る。
import os, re, json, html

EN_SERVICES = [
  # (日本語版のslug, 英語名, 英字見出し, 一言, 画像, 料金の目安, 中身)
  ("fdm", "FDM (Forward Deployed Marketer)", "FDM", "A marketer who works inside your company, builds marketing and AI workflows with your team, and hands them over.", "biz-inhouse.webp",
   "From ¥50,000 / month", ["Start with a monthly review of your numbers and a 60-minute meeting", "Step up to hands-on work and one AI workflow (¥150,000 / month)", "More hours, more workflows and a full handover (¥250,000 / month)", "Minimum contract term of 3 months, then month to month"]),
  ("marketing", "Marketing Support", "MARKETING", "A marketing lead from outside your company, from planning to execution and training.", "v2-cmo.webp",
   "From ¥50,000 / month", ["Set goals and priorities backward from your sales target", "Review proposals and quotes from agencies, neutrally", "Brief your team and vendors so work does not drift", "In-house training so your team can run it later"]),
  ("homepage", "Website Production", "WEBSITE", "Websites built on a proven structure that turns visits into inquiries.", "v2-web.webp",
   "From ¥500,000", ["Clear first message and easy-to-find contact buttons", "Search-friendly structure, speed and SSL", "Analytics set up from day one", "Recruitment pages and blogs available"]),
  ("web-operation", "Website Operation", "OPERATION", "We watch the numbers every month and keep improving your site.", "v2-subsidy.webp",
   "From ¥20,000 / month", ["Updates, maintenance and security", "Monthly report on visits and inquiries", "Improvement proposals and A/B tests", "Content and SEO articles on larger plans"]),
  ("ads", "Web Advertising", "ADVERTISING", "Google, Yahoo! JAPAN, Instagram and more. No minimum spend.", "biz-promo.webp",
   "From 20% of ad spend", ["Campaign design based on your target cost per inquiry", "Ad copy, banners and landing pages", "Weekly tuning and monthly reports", "Minimum contract term of 3 months"]),
  ("line", "LINE Official Account", "LINE", "Japan's most used messaging app, set up to grow sales.", "biz-web.webp",
   "Setup ¥50,000, then from ¥50,000 / month", ["Account setup and rich menu design", "Ways to gain friends online and in store", "Message plans and segment delivery", "Reporting on clicks and conversions"]),
  ("seo", "SEO Articles", "SEO", "Articles planned from what your customers search for, so they find you without paying for ads.", "head-news.webp",
   "From ¥50,000 / month", ["Keyword plan based on search intent", "Article outlines, or full writing (about ¥20,000 per article)", "Monthly fixes based on Search Console", "Links from articles to your services"]),
  ("video", "Short Video", "SHORT VIDEO", "Instagram Reels, TikTok and YouTube Shorts, from planning to editing and posting.", "v2-inhouse.webp",
   "From ¥50,000 / month", ["Content formats that work in your industry", "Scripts, editing and posting (4 or 10 a month)", "Faceless formats available", "Monthly review of views and saves"]),
  ("lp", "Landing Pages", "LANDING PAGE", "A single page built to turn ad clicks into sign-ups.", "biz-cmo.webp",
   "From ¥150,000", ["Structure and copy based on who arrives and why", "Mobile-first design and fast loading", "Forms and tracking set up", "One month of follow-up on the numbers"]),
  ("ai", "AI for Operations", "AI", "Cut the time spent on documents, minutes and customer management with AI.", "v2-dx.webp",
   "From ¥50,000 / month", ["Map your daily tasks and find what AI can take over", "Build simple tools and dashboards", "Train your team to use them", "Ongoing maintenance plan"]),
  ("recruit", "Recruiting Support", "RECRUITING", "Job ads and recruiting pages that lead from applications to interviews and hires.", "head-works.webp",
   "From ¥150,000 / month", ["Job postings written for the people you want", "Job board setup and ongoing tuning (Indeed and others)", "Scheduling interviews and following up to the start date", "Recruiting landing pages and sites"]),
  ("newbiz", "New Business Support", "NEW BUSINESS", "Talk to customers and run small tests to find a model that sells.", "v2-promo.webp",
   "From ¥250,000", ["Customer interviews and market research", "Offer design and pricing", "Small online tests before you invest", "Launch plan and first sales channels"]),
]
EN_SERVICES = [s for s in EN_SERVICES if s[0] not in HIDDEN_SERVICES]  # 非表示のサービスは英語版でも出さない
JA_TO_EN = {"/": "/en/", "/service/": "/en/services/", "/company/": "/en/company/", "/contact/": "/en/contact/"}
EN_OLD_HASH = {"services": "/en/services/", "svc-core": "/en/services/", "svc-after": "/en/services/", "sec-flow": "/en/services/#flow",
               "mega-services": "/en/services/", "about": "/en/company/", "sec-company": "/en/company/", "sec-members": "/en/company/",
               "sec-message": "/en/company/#message", "message": "/en/company/#message", "mvv-mission": "/en/company/#vision",
               "mvv-vision": "/en/company/#vision", "mvv-value": "/en/company/#vision", "purposes": "/en/company/#vision",
               "contact": "/en/contact/", "contact-form": "/en/contact/", "all-news": "/en/news/", "news-logo": "/en/news/2026-11-01-logo/",
               "news-site-open": "/en/news/2026-11-01-site-open/"}


def en_header():
    sv = "".join(f'<li><a href="/en/services/#{s[0]}">{s[1]}</a></li>' for s in EN_SERVICES)
    sv_sm = "".join(f'<a href="/en/services/#{s[0]}">{s[1]}</a>' for s in EN_SERVICES)
    return f'''<header class="hd" id="hd">
  <a class="hd__logo" href="/en/" aria-label="MICHINARI home"><img src="/images/logo-wordmark.webp" alt="michinari" width="720" height="141"></a>
  <nav class="gnav" aria-label="Main menu">
    <ul>
      <li class="has"><a href="/en/services/">Services</a><div class="dd"><ul><li><a href="/en/services/">All services &amp; pricing</a></li>{sv}</ul></div></li>
      <li><a href="/en/company/">Company</a></li>
      <li><a href="/en/company/#message">Message</a></li>
      <li><a href="/en/news/">News</a></li>
    </ul>
    <a class="lng" href="/" lang="ja" hreflang="ja" aria-label="日本語のページへ">JP</a>
    <a class="pb pb--r" href="/en/contact/">CONTACT<i></i></a>
    <button class="burger" id="burger" aria-label="Open menu"><span></span><span></span><span></span></button>
  </nav>
</header>
<div class="drawer" id="drawer">
  <ul>
    <li><a href="/en/">Home<span class="en">HOME</span></a></li>
    <li><a href="/" lang="ja" hreflang="ja">日本語サイト<span class="en">JAPANESE</span></a></li>
  </ul>
  <h5>SERVICES</h5><div class="sm"><a href="/en/services/">All services &amp; pricing</a>{sv_sm}</div>
  <h5>COMPANY</h5><div class="sm"><a href="/en/company/">Company profile</a><a href="/en/company/#vision">Mission, vision &amp; values</a><a href="/en/company/#message">Message from the founder</a><a href="/en/news/">News</a></div>
  <a class="pb pb--r pb--ja" style="margin-top:1.5rem" href="/en/contact/">Book a free consultation<i></i></a>
</div>'''


def en_footer():
    sv = "".join(f'<a href="/en/services/#{s[0]}">{s[1]}</a>' for s in EN_SERVICES)
    return f'''<footer class="ft">
  <div class="wrap ft__g">
    <div>
      <div class="ft__logo"><img src="/images/logo-wordmark.webp" alt="michinari" width="720" height="141"></div>
      <p class="ft__addr">Walking the road together with people, companies and society.<br>MICHINARI Inc.<br>6F Ichigo Ebisu Green Glass, 3-1-1 Ebisu-Minami,<br>Shibuya-ku, Tokyo 150-0022<br>Online meetings, anywhere</p>
      <a class="pb" href="/en/contact/">CONTACT<i></i></a>
    </div>
    <nav class="ft__nav" aria-label="Footer menu">
      <div><h4>Services<span class="en">SERVICES</span></h4><a href="/en/services/">All services &amp; pricing</a>{sv}</div>
      <div><h4>Company<span class="en">COMPANY</span></h4><a href="/en/company/">Company profile</a><a href="/en/company/#vision">Mission, vision &amp; values</a><a href="/en/company/#message">Message from the founder</a><a href="/en/about/">Company information</a></div>
      <div><h4>More<span class="en">CONTENTS</span></h4><a href="/en/news/">News</a><a href="/en/contact/">Contact</a><a href="/japan/">Entering Japan (for overseas companies)</a><a href="/column/" lang="ja">Column (Japanese)</a><a href="/" lang="ja">日本語サイト</a></div>
    </nav>
  </div>
  <div class="wrap ft__btm"><span><a href="/privacy/" lang="ja">Privacy policy (Japanese)</a>　<a href="/en/about/">Company information</a></span><span class="en">© 2026 MICHINARI Inc.</span></div>
</footer>
<div class="fx fx--en" id="fx"><a class="r" href="/en/contact/">Free consultation</a></div>'''


def _og(path):
    # ページごとのリンクプレビュー画像（tools/og/render_og.js が作る）。無ければ共通の画像
    k = path.strip("/").replace("/", "-") or "top"
    f = f"images/og/p-{k}.jpg"
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    f = f if os.path.exists(os.path.join(root, f)) else "images/ogp.jpg"
    import hashlib
    return f + "?v=" + hashlib.md5(open(os.path.join(root, f), "rb").read()).hexdigest()[:8]


def en_page(path, title, desc, body, top=False):
    ja = next((j for j, e2 in JA_TO_EN.items() if e2 == path), None)
    url = ORIGIN + path
    head = [GA4,
            '<link rel="icon" href="/favicon.ico" sizes="any">',
            '<link rel="icon" type="image/png" href="/favicon-32.png" sizes="32x32">',
            '<link rel="apple-touch-icon" href="/apple-touch-icon.png">',
            '<link rel="manifest" href="/site.webmanifest">',
            f'<link rel="canonical" href="{url}">',
            '<meta property="og:type" content="website">',
            '<meta property="og:site_name" content="MICHINARI">',
            f'<meta property="og:title" content="{html.escape(title)}">',
            f'<meta property="og:description" content="{html.escape(desc)}">',
            f'<meta property="og:url" content="{url}">',
            f'<meta property="og:image" content="{ORIGIN}/{_og(path)}">',
            '<meta property="og:locale" content="en_US">',
            '<meta name="twitter:card" content="summary_large_image">',
            f'<meta name="twitter:image" content="{ORIGIN}/{_og(path)}">',
            '<meta name="twitter:site" content="@shuji2000_jp">']
    if top:
        head.append('<!-- SEO:HEAD:BEGIN（tools/build_site.py が生成：hreflang・構造化データ・所有権確認タグ） -->\n<!-- SEO:HEAD:END -->')
        head.append(REDIRECT % json.dumps(EN_OLD_HASH))
        head.append("<script>(function(){var d=document.documentElement,s=0;try{s=sessionStorage.getItem('mc_splash')}catch(_){}d.classList.add(s||matchMedia('(prefers-reduced-motion: reduce)').matches?'no-splash':'splash-on')})();</script>")
    elif ja:
        head.append(f'<link rel="alternate" hreflang="ja" href="{ORIGIN}{ja}">\n<link rel="alternate" hreflang="en" href="{url}">\n<link rel="alternate" hreflang="x-default" href="{ORIGIN}{ja}">')
    out = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
{chr(10).join(head)}
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Barlow:wght@500;600;700&family=Zen+Kaku+Gothic+New:wght@500;700;900&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/v5/base.css">
<link rel="stylesheet" href="/assets/v5/sub.css">
</head>
<body class="en-site">
{en_header()}
<main id="top">
{body}
</main>
{en_footer()}
<script src="/assets/v5/main.js"></script>
</body>
</html>
'''
    out = out.replace('src="img/', 'src="/images/').replace('src="../img/', 'src="/images/').replace('src="../../img/', 'src="/images/')
    full = os.path.join(ROOT, path.lstrip("/"), "index.html")
    os.makedirs(os.path.dirname(full), exist_ok=True)
    open(full, "w", encoding="utf-8").write(out)


def en_hero(crumbs, en, sub, catch="", lead="", btns=True):
    cr = '<a href="/en/">TOP</a>' + "".join(f' / <a href="{u}">{t}</a>' if u else f' / {t}' for t, u in crumbs)
    b = '<div class="ph-btns"><a class="pb pb--r pb--ja" href="/en/contact/">Book a free consultation<i></i></a></div>' if btns else ""
    return f'''<section class="ph-hero">
  <div class="hero__line" aria-hidden="true"><svg id="sky1" viewBox="0 0 1400 360" preserveAspectRatio="xMidYMax slice"></svg></div>
  <div class="pl bob" style="right:6%;top:120px;width:clamp(80px,12vw,180px);height:clamp(80px,12vw,180px);--rot:-16deg" aria-hidden="true">{TRI}</div>
  <div class="pl spin" style="right:22%;bottom:30px;width:clamp(40px,5vw,70px);height:clamp(40px,5vw,70px);--c:#a8271e" aria-hidden="true">{TRI}</div>
  <div class="wrap">
    <p class="crumb">{cr}</p>
    <h1 class="hh"><b>{en[0]}</b>{en[1:]}<span class="hh-ja">{sub}</span></h1>
    {f'<p class="ph-catch">{catch}</p>' if catch else ''}
    {f'<p class="ph-lead">{lead}</p>' if lead else ''}
    {b}
  </div>
</section>'''


def en_cta(title="Start with a free consultation.", text="Tell us where you are now, and we will suggest where to start.<br>Proposals and quotes are free of charge."):
    return f'''<section class="cta">
  <div class="pl bob" style="left:-60px;top:-40px;width:260px;height:260px;--c:#fff;--rot:20deg" aria-hidden="true">{TRI}</div>
  <div class="wrap rv"><p class="en" style="letter-spacing:.14em;font-weight:600">CONTACT</p><h2>{title}</h2><p>{text}</p>
  <div class="btns"><a class="pb pb--ja" href="/en/contact/">Book a free consultation<i></i></a><a class="pb pb--g pb--ja" href="/en/services/">See services &amp; pricing<i></i></a></div></div>
</section>'''


VALUES_EN = [("Work backward", "Start from the sales target, then decide what to do"),
             ("Numbers", "Decide with data, not gut feeling"),
             ("Side by side", "Not just advice: we execute with you"),
             ("Hand over", "Leave the know-how inside your company"),
             ("Efficiency", "Use AI to cut busywork and focus on valuable work")]
vals_en = '<ul class="vals">' + "".join(f"<li><b>{a}</b>{b}</li>" for a, b in VALUES_EN) + "</ul>"

# ======================================================================
#  トップ
# ======================================================================
fv_en = f"""<section class="hero fv" id="fv" aria-label="Main visual">
  <div class="fv__city" aria-hidden="true"><svg id="city" viewBox="0 0 1600 900" preserveAspectRatio="xMidYMid slice">{CITY}</svg></div>
  <div class="fv__back" aria-hidden="true"><i class="b1">{TRI}</i><i class="b2">{TRI}</i><i class="b3">{TRI}</i><i class="b4">{TRI}</i></div>
  <div class="fv__photos" aria-hidden="true"><div class="fp"><div class="fp__set">{fv_set()}</div><div class="fp__set">{fv_set()}</div></div></div>
  <div class="fv__tri" aria-hidden="true">{tri_cols()}</div>
  <div class="fv__word" aria-hidden="true"><div class="fw"><span>{WORD}</span><span>{WORD}</span></div></div>
  <div class="wrap fv__in">
    <p class="fv__tag"><span><i>Be the Light of Japan.</i></span></p>
    <h1 class="hero__ttl"><span><i>People, business, society.</i></span><span><i>Walking the <em>road</em> together.</i></span></h1>
    <p class="hero__lead"><span><i>Marketing support and AI for growing companies in Japan, from strategy to execution.</i></span></p>
    <p class="hero__entxt" lang="ja"><span><i>人、企業、社会と。ともに道を歩む。<br>企業の価値を、選ばれる理由へ。</i></span></p>
    <div class="hero__btns"><a class="pb pb--r pb--ja" href="/en/contact/">Book a free consultation<i></i></a><a class="pb pb--ja only-pc" href="/en/services/">Our services<i></i></a></div>
  </div>
  <p class="fv__scroll en" aria-hidden="true">SCROLL</p>
</section>"""

about_en = f"""<section class="about" id="about">
  <div class="wrap">
    <h2 class="hh about__head rv"><b>V</b>ISION<span class="hh-ja">Vision &amp; values</span></h2>
    <div class="about__g">
      <div class="about__ph rv">
        <figure><img src="/images/about-street.webp" alt="A street in Tokyo"></figure>
        <figure><img src="/images/cta-office.webp" alt="Office"></figure>
      </div>
      <div class="rv d1">
        <p class="about__ttl"><small>MISSION</small>Deliver valuable products and services<br>to the people who need them.</p>
        <div class="about__txt">
          <p>Many companies have products and services they have refined for years, yet the people who need them never hear about them, simply because the message and the channels are not in place. We want to change that, one company at a time.</p>
          <p><b class="vis">VISION</b>Walking the road together with people, companies and society. Each company that grows makes Japan a little brighter.</p></div><div class="about__val"><b class="vis">VALUES</b>{vals_en}
        </div>
        <div class="al">
          <a href="/en/company/"><div><span class="en">COMPANY</span><small>Company profile</small></div><i></i></a>
          <a href="/en/company/#message"><div><span class="en">MESSAGE</span><small>From the founder</small></div><i></i></a>
          <a href="/en/company/#vision"><div><span class="en">PHILOSOPHY</span><small>Mission, vision &amp; values</small></div><i></i></a>
        </div>
      </div>
    </div>
  </div>
</section>"""

str_en = """<section class="str" id="strength">
  <div class="wrap">
    <div class="str__head">
      <h2 class="hh hh--w rv">STRENGTH<span class="hh-ja">What makes us different</span></h2>
      <p class="rv d1">No strategy-only decks, no task-only outsourcing, no "launch and leave". We work with you until your team can keep it going.</p>
    </div>
    <div class="sg">
      <article class="sc rv">
        <div class="sc__no"><small>STRENGTH</small><b>01.</b></div>
        <div class="sc__img"><img src="/images/biz-cmo.webp" alt=""></div>
        <h3>Plan, build and run with <em>one team</em>.</h3>
        <p>The people who plan and the people who build work together, through a single point of contact. Things move faster than juggling separate vendors.</p>
        <a class="pb" href="#business">READ MORE<i></i></a>
      </article>
      <article class="sc rv d1">
        <div class="sc__no"><small>STRENGTH</small><b>02.</b></div>
        <div class="sc__img"><img src="/images/head-services.webp" alt=""></div>
        <h3>Find the bottleneck with <em>numbers</em>.</h3>
        <p>We look at ads, website, LINE and sales figures together, find where customers drop off, and fix it with evidence.</p>
        <a class="pb" href="#business">READ MORE<i></i></a>
      </article>
      <article class="sc rv d2">
        <div class="sc__no"><small>STRENGTH</small><b>03.</b></div>
        <div class="sc__img"><img src="/images/v2-inhouse.webp" alt=""></div>
        <h3>Build it in-house, then <em>hand it over</em>.</h3>
        <p>We run marketing alongside your staff, document the steps, and use AI to cut busywork, so you do not have to rely on outsourcing forever.</p>
        <a class="pb" href="#business">READ MORE<i></i></a>
      </article>
    </div>
  </div>
</section>"""

promise_en = sec(feats([("We set goals in numbers first", "We agree on how many inquiries you need, then work backward from there."),
                        ("We report in numbers every month", "What we did, and what changed, every single month."),
                        ("We decide together every 3 months", "We check the results in numbers and decide with you whether to continue."),
                        ("We leave the know-how with you", "We hand over the steps and the thinking, so your team can run it.")], n=4),
                 "bg-c", "PROMISE", "Our promises")

def bz(i, v, img, alt, name, catch, txt, href):
    return f'''    <article class="bz rv">
      <p class="bz__v">{v}</p>
      <div class="bz__img"><img src="/images/{img}" alt="{alt}"></div>
      <div>
        <p class="bz__no">BUSINESS<b>{i:02d}.</b></p>
        <h3>{name}</h3>
        <p class="bz__catch">{catch}</p>
        <p>{txt}</p>
        <a class="pb pb--c" href="{href}">READ MORE<i></i></a>
      </div>
    </article>
'''

biz_en = ('''<section class="biz" id="business">
  <div class="biz__top">
    <svg id="sky2" viewBox="0 0 1400 260" preserveAspectRatio="xMidYMax slice" aria-hidden="true"></svg>
    <h2 class="hh hh--w">OUR BUSINESS<span class="hh-ja">Services</span></h2>
  </div>
  <div class="wrap">
    <p class="biz__sub">WALK WITH YOU</p>
    <p class="biz__lead">Ask for just one piece, or for everything at once. If you are not sure what you need yet, we will sort it out together in a free consultation.</p>
''' + bz(1, "MARKETING", "v2-cmo.webp", "A marketing meeting", "Marketing Support", "Delegate | from planning to training",
         "We join as your marketing lead, decide goals, budget and priorities, and drive execution with your team and vendors. The goal is a team that can run it without us.", "/en/services/#marketing")
   + bz(2, "WEB", "v2-web.webp", "Working on a website", "Web Marketing", "Grow | from first visit to closed deal",
         "We combine your website, ads, LINE official account and Google Maps into one flow, from being found to inquiry and purchase, and improve it with data.", "/en/services/#homepage")
   + bz(3, "AI", "v2-dx.webp", "Working with AI tools", "AI for Operations", "Reduce | less busywork, more selling",
         "Documents, meeting minutes, replies to inquiries, customer management: we use AI to cut repetitive work so your people can spend the time on sales and proposals.", "/en/services/#ai")
   + bz(4, "GLOBAL", "hero-tokyo.webp", "Tokyo skyline", "Japan Market Entry", "Connect | test, partner and sell in Japan",
         "For overseas companies: test the Japanese market in 6 weeks before setting up a company, then find Japanese partners, set up with licensed specialists, and keep marketing in Japan with the same person.", "/japan/")
   + '''    <p class="biz__other rv"><b>ALL SERVICES</b>Website production, website operation, web advertising, LINE official account and new business support are also available.</p>
    <p class="rv" style="margin-top:30px"><a class="pb pb--c pb--ja" href="/en/services/">All services &amp; pricing<i></i></a></p>
  </div>
</section>''')

news_items = [n for n in json.load(open(os.path.join(ROOT, "content", "news.json"), encoding="utf-8")) if n.get("en", {}).get("title")]
news_items.sort(key=lambda n: n["date"], reverse=True)
cards = ""
for i, n in enumerate(news_items[:4]):
    c = n["en"]; img = (c.get("thumb") or {}).get("img") or "images/ogp.jpg"
    cards += f'<a class="tc rv d{i}" href="/en/news/{n["date"]}-{n["id"]}/"><div class="tc__th"><img src="/{img}" alt=""></div><div class="tc__m"><span>{n["date"].replace("-", ".")}</span><span class="cat">{html.escape(c.get("cat", "News"))}</span></div><h3>{html.escape(c["title"])}</h3></a>'
cards += '<a class="tc rv" href="/column/" lang="ja"><div class="tc__th"><img src="/images/column.webp" alt=""></div><div class="tc__m"><span>COLUMN</span><span class="cat">日本語</span></div><h3>Read our marketing column (in Japanese)</h3></a>'
topics_en = f'''<section class="topics" id="topics">
  <div class="wrap">
    <div class="sec-head">
      <h2 class="hh rv"><b>N</b>EWS<span class="hh-ja">Latest updates</span></h2>
      <a class="pb rv" href="/en/news/">VIEW MORE<i></i></a>
    </div>
    <div class="hs" id="hsTopics">{cards}</div>
    <div class="bar" data-for="hsTopics"><span></span></div>
    <p class="only-sp" style="margin-top:30px"><a class="pb" href="/en/news/">VIEW MORE<i></i></a></p>
  </div>
</section>'''

MSG_EN = ["Products refined over many years. Services your customers have trusted for a long time. Small and mid-sized companies hold a lot of value that has not reached the people who need it yet.",
          "MICHINARI sits down with business owners, sorts out the issues, and uses digital marketing and AI to work from strategy through execution and improvement. Along the way, we leave the knowledge inside your company, so you can keep growing on your own."]
msg_en = f'''<section class="msg" id="message">
  <div class="pl bob" style="right:-120px;top:60px;width:min(60vw,640px);height:min(60vw,640px);--c:#fff;--rot:180deg" aria-hidden="true">{TRI}</div>
  <div class="pl bob" style="left:-160px;bottom:-150px;width:min(36vw,380px);height:min(36vw,380px);--rot:-30deg" aria-hidden="true">{TRI}</div>
  <div class="wrap msg__g">
    <div class="rv">
      <h2 class="hh"><b>M</b>ESSAGE<span class="hh-ja">Our thinking</span></h2>
      <p class="msg__ttl">Turn your value into<br>the <em>reason they choose you</em>.</p>
      <div class="msg__txt">{"".join(f"<p>{p}</p>" for p in MSG_EN)}</div>
      <p class="msg__sign">Shuji Kawamoto, Founder, MICHINARI</p>
      <a class="pb" href="/en/company/#message">READ MORE<i></i></a>
    </div>
    <div class="msg__ph rv d1">
      <figure class="a"><img src="/images/biz-inhouse.webp" alt="A meeting"></figure>
      <figure class="b"><img src="/images/member-kawamoto.webp" alt="Shuji Kawamoto, Founder"></figure>
    </div>
  </div>
</section>'''

ct_en = '''<section class="ct" id="contact">
  <div class="wrap ct__g">
    <div class="rv">
      <p class="ct__en">CONTACT</p>
      <h2 class="ct__ttl">Start with a<br>free consultation.</h2>
      <p class="ct__txt">Tell us where you are now, and we will suggest where to start. It is fine if you do not know what to ask for yet. Proposals are free of charge.</p>
      <a class="pb only-pc" href="#top">TOP<i></i></a>
    </div>
    <div class="tiles rv d1">
      <a class="tile t-red w2" href="/en/contact/"><span class="en">FORM</span><small>Book a free consultation</small><i></i></a>
      <a class="tile" href="/en/services/"><span class="en">SERVICES</span><small>Services &amp; pricing</small><i></i></a>
      <a class="tile" href="/en/news/"><span class="en">NEWS</span><small>Latest updates</small><i></i></a>
      <a class="tile t-navy" href="/en/company/"><span class="en">COMPANY</span><small>Company profile</small><i></i></a>
      <a class="tile t-green" href="/" lang="ja"><span class="en">日本語</span><small>Japanese site</small><i></i></a>
    </div>
  </div>
</section>'''

top_en = splash() + fv_en + "\n" + about_en + "\n" + str_en + "\n" + promise_en + "\n" + biz_en + "\n" + topics_en + "\n" + msg_en + "\n" + ct_en
en_page("/en/", "MICHINARI | Marketing support and AI for growing companies in Japan",
        "MICHINARI is a Tokyo-based team offering marketing support, web marketing, AI for operations and new business support, from strategy to execution.", top_en, top=True)

# ======================================================================
#  サービス
# ======================================================================
blocks = ""
for i, (slug, name, v, one, img, frm, items) in enumerate(EN_SERVICES):
    ul = "".join(f"<li>{x}</li>" for x in items)
    blocks += f'''<article class="esv rv" id="{slug}">
  <div class="esv__img"><img src="/images/{img}" alt=""></div>
  <div class="esv__tx"><p class="esv__no"><span class="en">{v}</span><b>{i + 1:02d}.</b></p><h3>{name}</h3><p class="esv__one">{one}</p><ul>{ul}</ul>
  <p class="esv__from"><small>PRICE</small>{frm}</p><a class="pb pb--ja esv__ja" href="/service/{slug}/" lang="ja">Plans in detail (Japanese)<i></i></a></div>
</article>'''
cards = "".join(f'<a class="rv" href="#{s[0]}"><div class="im"><img src="/images/{s[4]}" alt=""></div><div class="tx"><small>{s[2]}</small><h3>{s[1]}</h3></div></a>' for s in EN_SERVICES)
body = en_hero([("Services", None)], "SERVICES", "Services &amp; pricing", "Plan, build, attract and <em>grow</em>,<br>through one point of contact.",
               "Order just what you need, or combine services. Prices are shown in the details of each service below, excluding 10% consumption tax.")
body += sec(f'<div class="svl">{cards}</div>', "bg-c", "LINEUP", "All services")
body += sec(f'<div class="esvs">{blocks}</div>', "bg-w", "DETAILS", "What is included")
body += sec(flow([("Free consultation", "An online meeting to hear about your situation and goals."), ("Review", "We look at your numbers, website and current proposals."),
                  ("Proposal", "We propose what to do, who does what, and a quote."), ("Start", "Start small. Marketing support begins at ¥50,000 a month."),
                  ("Monthly review", "We review the numbers each month and decide the next move.")]), "bg-c", "FLOW", "How we work", id="flow")
body += sec(faq([("Can I contact you in English?", "Yes. Send your inquiry in English and we will reply in English."),
                 ("Do you work with companies outside Tokyo or outside Japan?", "Yes. Meetings are held online, so location is not a problem. We focus on reaching customers in Japan."),
                 ("Is there a minimum contract period?", "Yes. Monthly services have a minimum term of 3 months, then continue month to month. One-off projects such as website production run until delivery."),
                 ("Are prices fixed?", "The prices shown are starting points. We confirm the exact scope and quote before you decide.")]), "bg-w", "FAQ", "Frequently asked questions")
body += en_cta()
en_page("/en/services/", "Services & pricing | MICHINARI", "Marketing support, website production and operation, web advertising, LINE official account, AI for operations and new business support, with prices.", body)

# ======================================================================
#  会社案内
# ======================================================================
profile = '''<table class="ctbl rv">
<tr><th>Name</th><td>MICHINARI Inc. (株式会社MICHINARI)</td></tr>
<tr><th>Founder</th><td>Shuji Kawamoto (河本 修司)</td></tr>
<tr><th>Capital</th><td>¥1,000,000</td></tr>
<tr><th>Location</th><td>6F Ichigo Ebisu Green Glass, 3-1-1 Ebisu-Minami,<br>Shibuya-ku, Tokyo 150-0022, Japan<br><small>Meetings are held online, so we work with clients anywhere.</small></td></tr>
<tr><th>Business</th><td>Marketing support and in-house team building / Web marketing (website production and operation, web advertising, LINE official account) / AI for operations / New business support</td></tr>
<tr><th>Contact</th><td><a href="/en/contact/">Contact form</a></td></tr>
</table>'''
hist = '''<ul class="hist rv">
<li><time>2026.11</time><p>MICHINARI starts operating and unveils its brand logo</p></li>
<li><time>2026.12</time><p>Launches its column and organizes services: marketing support, web marketing and AI for operations</p></li>
<li><time>2026.12.25</time><p>MICHINARI Inc. incorporated (registration filed with the Legal Affairs Bureau)</p></li>
</ul>'''
mvv = f'''<div class="mvv">
<article class="rv"><p class="lb"><b>M</b>ISSION<small>Why we exist</small></p><div><h3>Deliver valuable products and services<br>to the people who need them.</h3><p>Good products and services often go unnoticed because the message and the channels are not in place. We want fewer companies to be in that position.</p></div></article>
<article class="rv"><p class="lb"><b>V</b>ISION<small>Where we are going</small></p><div><h3>Walking the road together with<br>people, companies and society.</h3><p>Each company that grows makes Japan a little brighter. With "Be the Light of Japan." as our motto, we walk the same road as our clients.</p></div></article>
<article class="rv"><p class="lb"><b>V</b>ALUES<small>What we care about</small></p><div><h3>Five promises</h3>
<ul class="vals2">{"".join(f"<li><b>{a}</b>{b}</li>" for a, b in VALUES_EN)}</ul></div></article>
</div>'''
greet = '''<div class="two"><figure class="ph rv"><img src="/images/member-kawamoto.webp" alt="Shuji Kawamoto, Founder"></figure>
<div class="prose rv d1"><p class="lead">Turn your value into the reason they choose you.</p>
<p>Products refined over many years. Services your customers have trusted for a long time. Small and mid-sized companies hold a lot of value that has not reached the people who need it yet.</p>
<p>To deliver that value, your ads, website and social media should not be separate projects. They need to be connected and pointed at your business goals.</p>
<p>MICHINARI works with business owners to sort out the issues, and uses digital marketing and AI to work from strategy through execution and improvement. Along the way, we leave the knowledge and know-how inside your company, so your team can keep growing on its own.</p>
<p>When the products and services of small and mid-sized companies keep being chosen, those businesses grow and last. That is how we want to help make Japan brighter.</p>
<p class="sign">Shuji Kawamoto<br>Founder, MICHINARI</p></div></div>'''
body = en_hero([("Company", None)], "COMPANY", "Company", "Walking the road <em>together</em>.", "", btns=False)
body += sec(profile, "bg-w", "PROFILE", "Company profile")
body += sec(mvv, "bg-c", "VISION", "Mission, vision &amp; values", id="vision")
body += sec(greet, "bg-w", "MESSAGE", "Message from the founder", id="message")
body += sec(hist, "bg-c", "HISTORY", "History")
body += en_cta()
en_page("/en/company/", "Company | MICHINARI", "Company profile, mission, vision and values, and a message from founder Shuji Kawamoto.", body)

# ======================================================================
#  お問い合わせ
# ======================================================================
opts = "".join(f'<label><input type="checkbox" name="Topic" value="{s[1]}"> {s[1]}</label>' for s in EN_SERVICES) + '<label><input type="checkbox" name="Topic" value="Not sure yet"> Not sure yet</label>'
form = f'''<form class="form rv" id="form" action="{FORM_ACTION}" method="POST">
<input type="hidden" name="_subject" value="[MICHINARI] Free consultation request (English site)">
<input type="hidden" name="Language" value="English">
<div aria-hidden="true" style="position:absolute;left:-9999px;width:1px;height:1px;overflow:hidden"><label>Leave this field empty<input type="text" name="_honey" tabindex="-1" autocomplete="off"></label></div>
<div class="row"><label class="l" for="f-company">Company<span class="req">Required</span></label><input id="f-company" type="text" name="Company" maxlength="100" required placeholder="If you are an individual, write &quot;Individual&quot;"></div>
<div class="row"><label class="l" for="f-name">Name<span class="req">Required</span></label><input id="f-name" type="text" name="Name" maxlength="100" required></div>
<div class="row"><label class="l" for="f-email">Email<span class="req">Required</span></label><input id="f-email" type="email" name="email" maxlength="254" required></div>
<div class="row"><label class="l" for="f-tel">Phone</label><input id="f-tel" type="tel" name="Phone" maxlength="30"></div>
<div class="row"><label class="l" for="f-url">Website<span class="req">Required</span></label><input id="f-url" type="text" name="Website" maxlength="300" required placeholder="https:// (write &quot;None&quot; if you have no website)"></div>
<div class="row"><span class="l">Services you are interested in<span class="req">Required</span><small class="l__s">Choose at least one</small></span><div class="chk">{opts}</div></div>
<div class="row"><label class="l" for="f-msg">Details</label><textarea id="f-msg" name="Details" maxlength="3000" placeholder="Tell us about your situation and what you would like help with"></textarea></div>
<div class="row"><span class="l">Confirmation<span class="req">Required</span></span><div class="chk"><label><input type="checkbox" id="nosales" required> This is not a sales pitch or a staffing offer</label></div></div>
<p class="agree">By sending, you agree to our <a href="/privacy/" target="_blank" rel="noopener" lang="ja">privacy policy (Japanese)</a>.</p>
<p class="sbm"><button class="pb pb--r pb--ja" type="submit">Agree and send<i></i></button></p>
<p class="msg-ok" id="formok">Thank you. We will reply within two business days.</p>
<p class="msg-ng" id="formng" role="alert" hidden>This looks like a sales message, so it was not sent. This form is for clients who want to consult with us. If that is you, please rephrase your message or contact us on <a href="{LINE}" target="_blank" rel="noopener">LINE</a>.</p>
</form>
<script src="/assets/v5/form-guard.js"></script>
<script>
const t0=Date.now();
(()=>{{const cb=[...document.querySelectorAll('#form input[name="Topic"]')];const v=()=>cb[0].setCustomValidity(cb.some(c=>c.checked)?'':'Please choose at least one service.');cb.forEach(c=>c.addEventListener('change',v));v()}})();
document.getElementById('form').addEventListener('submit',async e=>{{e.preventDefault();const f=e.target;if(f.elements._honey.value||Date.now()-t0<3000){{location.href='/en/thanks/';return}}const why=window.mnFormCheck?mnFormCheck(f.elements.Details.value,'en'):'';document.getElementById('formng').hidden=!why;if(why){{if(window.gtag)gtag('event','form_blocked',{{reason:why,form_language:'en'}});return}}const b=f.querySelector('button');b.disabled=true;
try{{const r=await fetch(f.action,{{method:'POST',headers:{{'Accept':'application/json'}},body:new FormData(f)}});const j=await r.json().catch(()=>({{}}));if(!r.ok||String(j.success)==='false')throw 0;try{{sessionStorage.setItem('mn_lead','1')}}catch(_){{}}location.href='/en/thanks/?sent=1';return}}catch(_){{alert('Sorry, the message could not be sent. Please try again later.')}}b.disabled=false}});
</script>'''
body = en_hero([("Contact", None)], "CONTACT", "Contact &amp; free consultation", "Start with a <em>free consultation</em>.",
               "Tell us where you are now, and we will suggest where to start. Proposals and quotes are free of charge.", btns=False)
body += sec(form, "bg-c")
en_page("/en/contact/", "Contact & free consultation | MICHINARI", "Book a free consultation with MICHINARI.", body)

# ---------- Thank-you page ----------
body = en_hero([("Contact", "/en/contact/"), ("Thank you", None)], "THANK YOU", "Your message has been sent",
               "Thank you for <em>contacting us.</em>", "We will read your message and reply by email within two business days.", btns=False)
body += sec(flow([("Reply by email", "We reply within two business days."), ("Free consultation", "An online meeting to hear where you are and where you want to go."), ("Proposal and quote", "We suggest where to start, with a clear price.")])
            + '<div class="ph-btns rv" style="justify-content:center;margin-top:48px"><a class="pb pb--ja" href="/en/">Back to home<i></i></a></div>', "bg-c", "NEXT", "What happens next")
en_page("/en/thanks/", "Thank you | MICHINARI", "Your message has been sent.", body)
_t = os.path.join(ROOT, "en/thanks/index.html")
_h = open(_t, encoding="utf-8").read()
_h = _h.replace('<meta name="viewport"', '<meta name="robots" content="noindex">\n<meta name="viewport"', 1).replace("</main>", "</main>\n" + LEAD_JS % "en", 1)
open(_t, "w", encoding="utf-8").write(_h)
print("built en")
