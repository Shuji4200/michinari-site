#!/usr/bin/env python3
"""海外企業向けサイト（/japan/）を作る。 python3 tools/japan/build.py
文章はこのファイル、見た目は japan/style.css を直す。japan/*.html は直接編集しない。
ページを増減したら tools/build_site.py も実行して sitemap.xml を更新する。"""
import html, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = ROOT / "japan"
SITE_URL = "https://michinari-inc.jp/japan/"
COMPANY = "MICHINARI Inc."
COMPANY_JA = "株式会社MICHINARI"
FORM = "https://formsubmit.co/ajax/6352b40cd9ae72bd79ac8326445ec889"   # same destination as michinari-inc.jp
JETRO = "https://www.jetro.go.jp/ext_images/_News/releases/2026/f40d8720121d8e2a/survey_v3.pdf"

# セキュリティ設定とアクセス解析は、会社サイトの英語版お問い合わせページと同じものを使う
_src = (ROOT / "en/contact/index.html").read_text(encoding="utf-8")
SHARED = _src[_src.index('<meta http-equiv="Content-Security-Policy"'):_src.index('<meta name="viewport"')].strip() + "\n" + \
    _src[_src.index("<!-- Google tag (gtag.js) -->"):_src.index('<link rel="icon"')].strip()

NAV = [("services.html","Services"),("company-setup.html","Company setup"),("partners.html","Japanese partners")]

def _frame(body):
    # 最初の見出しの帯（.hero / .ph）以外を、枠で囲んだ白い面に入れる
    i = body.index("</section>") + len("</section>")
    return body[:i] + '\n<div class="frame">' + body[i:] + "</div>"

from hdr import switch, GLOBE, BIZ_EN, LANG_ITEMS, JSW_JS  # ヘッダーの切り替え（事業・言語）

def page(name, title, desc, body, lang="en", script=""):
    ja = lang == "ja"
    nav = "".join(f'<a href="{h}"{" aria-current=page" if h==name else ""}>{t}</a>' for h,t in NAV)
    if ja:
        nav = '<a href="./" lang="en">English site</a>'
        nav += '<a href="ja.html" aria-current="page">日本企業の方へ</a>'
    else:
        nav += '<a href="ja.html" lang="ja">日本企業の方へ</a>'
    btn = '<a class="btn" href="ja.html#form">相談する</a>' if ja else '<a class="btn" href="contact.html">Free Japan Check</a>'
    u = SITE_URL + ("" if name == "index.html" else name)
    seo = f'<link rel="canonical" href="{u}"><meta property="og:url" content="{u}"><meta property="og:site_name" content="MICHINARI"><meta property="og:image" content="{SITE_URL}img/og.jpg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image">'
    return f'''<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
{SHARED}
<title>{html.escape(title)}</title>
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="description" content="{html.escape(desc)}">
{seo}
<meta property="og:type" content="website"><meta property="og:title" content="{html.escape(title)}"><meta property="og:description" content="{html.escape(desc)}">
<link rel="icon" href="/favicon.ico" sizes="any"><link rel="icon" type="image/png" href="/favicon-32.png" sizes="32x32"><link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Barlow:wght@500;600;700&family=Barlow+Condensed:wght@700&family=Zen+Kaku+Gothic+New:wght@500;700&display=swap">
<link rel="stylesheet" href="style.css">
</head>
<body class="{"home" if name == "index.html" else "p-" + name[:-5]}">
<header class="hd"><div class="w">
<a class="logo" href="/en/" aria-label="MICHINARI home"><img src="img/logo-wordmark.webp" width="720" height="141" alt="michinari"></a>
{switch("jsw--biz", "Japan market entry", BIZ_EN, "/japan/", "Switch service")}
{switch("jsw--lang", GLOBE + "EN", LANG_ITEMS, "/japan/", "Language")}
<button class="menu" id="menu" aria-expanded="false" aria-controls="nav">{"メニュー" if ja else "Menu"}</button>
<nav id="nav">{nav}{btn}</nav>
</div></header>
<main>
{_frame(body)}
</main>
<footer class="ft"><div class="w">
<div><img src="img/logo-wordmark.webp" width="720" height="141" alt="michinari"><p>{COMPANY_JA if ja else COMPANY}<br>{"〒150-0022 東京都渋谷区恵比寿南3-1-1<br>いちご恵比寿グリーングラス6F" if ja else "6F Ichigo Ebisu Green Glass, 3-1-1 Ebisu-Minami,<br>Shibuya-ku, Tokyo 150-0022, Japan"}</p></div>
<div lang="en"><h3>For overseas companies</h3><a href="services.html">Services</a><a href="company-setup.html">Company setup</a><a href="partners.html">Japanese partners</a><a href="contact.html">Free Japan Check</a></div>
<div lang="en"><h3>MICHINARI</h3><a href="ja.html" lang="ja">日本企業の方へ</a><a href="https://michinari-inc.jp/fdm/" lang="ja" hreflang="ja">FDMについて（日本語）</a><a href="https://michinari-inc.jp/en/">Company website</a><a href="privacy.html">Privacy policy</a><span>© 2026 MICHINARI Inc.</span></div>
</div></footer>
{JSW_JS}
<script>{{const m=document.getElementById('menu'),n=document.getElementById('nav');m.addEventListener('click',()=>{{m.setAttribute('aria-expanded',n.classList.toggle('on'));top()}});
const h=document.querySelector('.hd'),top=()=>h.classList.toggle('on',scrollY>60||n.classList.contains('on'));addEventListener('scroll',top,{{passive:true}});top()}}</script>
<div class="fix" lang="en"><a href="contact.html">Free Japan Check</a><a href="ja.html" lang="ja">日本企業の方へ</a></div>
<script>{{const f=document.querySelector('.fix'),v=new Set();const io=new IntersectionObserver(es=>{{es.forEach(e=>e.isIntersecting?v.add(e.target):v.delete(e.target));f.classList.toggle('off',v.size>0)}});document.querySelectorAll('.hero,.ph,#form,.cta,.ft').forEach(e=>io.observe(e));
const ln=document.querySelector('.line');if(ln&&!matchMedia('(prefers-reduced-motion: reduce)').matches){{ln.classList.add('anim');const o2=new IntersectionObserver(es=>{{if(es[0].isIntersecting){{ln.classList.add('go');o2.disconnect()}}}},{{threshold:.35}});o2.observe(ln)}}}}</script>
{script}
</body>
</html>
'''

CTA = '''<section class="b red cta"><div class="w two"><div><h2>Start with a free Japan Check</h2><p class="lead">Tell us what you sell and who buys it at home. We meet online in English, then send a short written note on what to test first in Japan.</p></div><div class="acts"><a class="btn" href="contact.html">Request a Japan Check</a></div></div></section>'''

ROLES = '''<div class="roles">
<div><h3>You</h3><ul><li>Decide the goal and the budget</li><li>Share your product and home-market data</li><li>Approve every page, ad and message</li></ul></div><span></span>
<div class="us"><h3>MICHINARI</h3><ul><li>One FDM as your contact in English, from test to growth</li><li>Japanese pages, LINE, ads and reporting</li><li>Partner research and outreach in Japanese</li><li>Setup schedule, and joining the calls</li></ul></div><span></span>
<div><h3>Licensed professionals</h3><ul><li>Company registration: judicial scrivener</li><li>Visas and permits: administrative scrivener or lawyer</li><li>Tax and payroll: tax accountant, labour consultant</li></ul></div>
</div>
<p class="direct">You contract with each licensed professional directly and see their fee as it is. We do not prepare registration or visa documents ourselves, and we take no referral fee from them.</p>'''

import sys as _s; _s.path.insert(0, str(pathlib.Path(__file__).parent)); import ja_page
BRIDGE = ja_page._bridge("A line drawing of Tokyo and an overseas city joined by a bridge")
P = {}
P["index.html"] = ("Forward Deployed Marketer (FDM) for Japan | MICHINARI", "A marketer in Japan who works inside your team. MICHINARI tests demand in six weeks, speaks with Japanese buyers and partners, builds what sells, and hands it over to you.", f'''
<section class="hero"><div class="hero__txt">
<p class="tag"><span>Japan market entry</span><span>Forward Deployed Marketer</span></p>
<h1>Your marketer in Japan, working <em>inside</em> your team.</h1>
<p class="lead">MICHINARI is a Forward Deployed Marketer (FDM) for overseas companies. We find out in six weeks if Japan will buy, then do the work of selling here with you.</p>
<div class="acts"><a class="btn" href="contact.html">Request a free Japan Check</a><a class="btn o" href="#test">See the six-week test</a></div></div>
<div class="hero__pics"><figure class="p1"><img src="img/hero-dusk.webp" width="1680" height="944" alt="Central Tokyo in dark blue, with Tokyo Tower in red" fetchpriority="high"></figure>
<figure class="p2"><img src="img/ja-hand.webp" width="1000" height="505" alt="Two business people shaking hands in a meeting room"></figure>
<div class="hero__deco" aria-hidden="true"><i class="tri t1"></i><i class="tri t2"></i></div></div></section>

<section class="b" id="fdm"><div class="w"><p class="kick">FDM</p><h2>What a Forward Deployed Marketer does</h2><p class="lead">An FDM joins your team instead of working from outside it. We sit in your regular meetings, work in your tools, and run the Japan work from start to finish.</p>
<div class="jobs"><div><h3>Listen in Japan</h3><p>We speak with buyers, shops and possible partners in Japanese, and bring you what they said in English.</p></div>
<div><h3>Build and run</h3><p>We make the Japanese page, the ads, the LINE account and the replies, then change them as answers come in.</p></div>
<div><h3>Connect you</h3><p>We contact Japanese companies that fit, join the meetings and keep the follow-up moving.</p></div>
<div><h3>Hand it over</h3><p>Accounts and data stay in your name. When you hire in Japan, we pass on the work with written steps.</p></div></div>
<div class="vs">
<div><h3>Consultant</h3><dl><dt>What you usually get</dt><dd>Research and a plan</dd><dt>Who does the Japan work</dt><dd>You, or someone you hire next</dd></dl></div>
<div><h3>Agency</h3><dl><dt>What you usually get</dt><dd>The ads, website or PR you order</dd><dt>Who does the Japan work</dt><dd>The agency, within that order</dd></dl></div>
<div class="us"><h3>FDM</h3><dl><dt>What you usually get</dt><dd>A teammate who decides with you what to do next</dd><dt>Who does the Japan work</dt><dd>We run it with specialists we choose, and show your team how</dd></dl></div></div></div></section>

<section class="sell" id="sell"><div class="biz"><h2>Selling to businesses</h2><p class="lead">Software, parts, equipment or services bought by Japanese companies.</p>
<ul><li>Sales materials written in Japanese</li><li>Distributor and reseller search</li><li>Trade show preparation and follow-up</li><li>A Japanese speaker in your sales meetings</li></ul></div>
<div class="con"><h2>Selling to consumers</h2><p class="lead">Brands and products bought by people in Japan, online or in shops.</p>
<ul><li>Product pages written in Japanese</li><li>Ads on Google, Instagram and LINE</li><li>A LINE account for questions and repeat orders</li><li>Amazon Japan listings and ads</li></ul></div>
<p class="who"><span>The way we work is the same for both. You stay the seller, and we do the marketing. MICHINARI does not import, hold stock or sell your products.</span><a class="btn o" href="services.html#who-buys">Compare the work</a></p></section>

<section class="b red"><div class="w"><p class="kick">STEPS</p><h2>Three steps, and you can stop after any of them</h2>
<div class="path"><div><b>Free</b><h3>Japan Check</h3><p>One online meeting. We look at your offer, your likely buyers and any licence questions to settle first.</p></div>
<div><b>6<small>weeks</small></b><h3>Japan Test</h3><p>A Japanese page, a small ad budget and a way for people to reply. You get numbers, and a clear recommendation: go, change or stop.</p></div>
<div><b>3<small>months or more</small></b><h3>FDM for Japan</h3><p>We join your team each month. Marketing, partner search and company setup, in the order your test results call for.</p></div></div>
<div class="acts"><a class="btn o" href="services.html">What each step includes</a></div></div></section>

<section class="b navy"><div class="w"><p class="kick">DATA</p><h2>Language, hiring and partners shape the work in Japan</h2>
<div class="stats"><div><b>40.3<small>%</small></b><p>name language and communication as a barrier to doing business</p></div><div><b>38.4<small>%</small></b><p>name labour shortages and difficulty hiring</p></div><div><b>27.3<small>%</small></b><p>work with, or are considering working with, Japanese companies or research bodies</p></div></div>
<p class="src">Source: <a href="{JETRO}">JETRO survey of foreign-affiliated companies in Japan</a>, 1,520 responses, September to October 2025.</p></div></section>

<section class="b" id="test"><div class="w"><p class="kick">6 WEEKS</p><h2>What happens in the six weeks</h2><p class="lead">The test measures interest: enquiries, sign-ups and meeting requests from people in Japan. You keep the page, the accounts and the data.</p>
<div class="weeks"><div class="wk head"><span style="border:0"></span><span>Week 1</span><span>Week 2</span><span>Week 3</span><span>Week 4</span><span>Week 5</span><span>Week 6</span></div>
<div class="wk"><b>Choose the offer</b><i style="grid-column:2/3">Week 1</i><p>Who to reach, what to promise, and what result would count as a yes.</p></div>
<div class="wk"><b>Build in Japanese</b><i style="grid-column:3/5">Weeks 2 to 3</i><p>One page written for Japanese readers, not translated line by line, plus a LINE account when it fits your buyers.</p></div>
<div class="wk"><b>Run small ads</b><i style="grid-column:5/7">Weeks 4 to 5</i><p>Google, Instagram or LINE, chosen by where your buyers are. You set the limit and pay the platforms at cost.</p></div>
<div class="wk"><b>Decide</b><i class="r" style="grid-column:7/8">Week 6</i><p>A report in English: cost per enquiry, what people asked, and what we would do next.</p></div></div>
<p class="src">Six weeks is the standard plan. Products that need permits or label checks take longer to prepare.</p></div></section>

<section class="b cream"><div class="w"><p class="kick">ROLES</p><h2>One contact, with clear roles behind it</h2><p class="lead">In Japan, only licensed professionals may handle company registration and visa paperwork for a fee. So we run the project, and they do the legal work.</p>{ROLES}{BRIDGE}</div></section>

<section class="split"><div><p class="kick">LINE</p><h2>Why LINE comes up in most Japan plans</h2><p class="p">LINE is the messaging app people in Japan use every day. It passed 100 million monthly users in Japan at the end of 2025.</p><p class="p">For many consumer brands and local services, it does the job email does elsewhere: answer a question, send a coupon, book a visit. We connect your Japanese page, your ads and LINE, so interest does not get lost between them.</p><p class="p">For B2B products, email, search and introductions often matter more. We will tell you if LINE is not the right place to spend.</p><p class="src">Source: <a href="https://www.lycorp.co.jp/ja/news/release/020058/">LY Corporation</a> (Japanese), as of December 2025.</p></div><img src="img/biz-promo.webp" width="1000" height="562" alt="Shop counter in Japan with a phone showing a QR code beside the products" loading="lazy"></section>

<section class="split navy"><img src="img/message-portrait.webp" width="1100" height="886" alt="Shuji Kawamoto speaking to an audience at an event" loading="lazy"><div><p class="kick">TEAM</p><h2>Who you will work with</h2><p class="p"><strong>Shuji Kawamoto</strong>, founder of MICHINARI. Started in web marketing at an advertising agency in the Philippines, and has since worked on websites, ads and LINE for companies in Japan.</p><p class="p">MICHINARI is a new and small company. Shuji is your contact in English, from the first call to the final report. Specialists we choose may handle parts of the production, such as design and page building. MICHINARI manages their work and is responsible for what we deliver. We take on only a few overseas projects at a time.</p><p class="p"><a href="https://michinari-inc.jp/en/company/">More about MICHINARI</a></p></div></section>

<section class="b"><div class="w faq"><div><p class="kick">FAQ</p><h2>Questions we expect from you</h2></div><div>
<details open><summary>Do we need a Japanese company before the test?</summary><p>Usually not, because the test measures interest and does not complete sales. If your plan involves importing, selling or a regulated product, a licensed professional should confirm what you need first. We will tell you when that applies.</p></details>
<details><summary>How much does it cost?</summary><p>The Japan Check is free. After it, you get a fixed quote that lists our fee, the ad budget and any professional fees separately. Nothing starts until you accept it.</p></details>
<details><summary>How long is the contract?</summary><p>The Japan Test and partner search are one-off projects. Monthly FDM work has a minimum of three months, then continues month to month.</p></details>
<details><summary>Is an FDM a full-time employee?</summary><p>No. We agree on a set number of hours each month, and work inside your meetings and tools for that time. If you need someone every day, we will tell you when it is time to hire.</p></details>
<details><summary>Can you be our importer or seller in Japan?</summary><p>No. We are a marketing support company. You, or an importer you choose, sell the product and carry the seller’s duties. Some products, such as alcohol, need a licence, so those sales go through a licensed company. We do not introduce buyers or pass on orders for alcohol.</p></details>
<details><summary>Can you guarantee sales or a distributor?</summary><p>No. We agree on the work, the dates and what we will measure, and we report the result as it is.</p></details>
<details><summary>Do you work in languages other than English?</summary><p>We work with you in English and with your customers in Japanese.</p></details></div></div></section>
{CTA}''')

def svc(id_, h, who, get, you, time, note):
    li = "".join(f"<li>{x}</li>" for x in get)
    return f'''<section class="b {'cream' if id_ in ('partners','growth') else ''}" id="{id_}"><div class="w two top"><div><h2>{h}</h2><p class="lead">{who}</p><p class="p"><strong>Timing:</strong> {time}</p><p class="p"><strong>From you:</strong> {you}</p></div><div><h3>What you get</h3><ul class="ul">{li}</ul><p class="src">{note}</p></div></div></section>'''

P["services.html"] = ("Services for entering Japan | MICHINARI", "Japan Test, partner search, company setup coordination and a monthly Forward Deployed Marketer (FDM) for overseas companies. What each includes, how long it takes and what it does not cover.", '''
<section class="ph"><div class="w"><h1>Services, in the order most companies need them</h1><p class="lead">Buy one, or connect them. Every project starts with a free Japan Check and a fixed quote.</p></div></section>
<section class="b" id="who-buys"><div class="w"><h2>Who buys from you changes the work</h2><div class="sc"><table class="stack cmp"><thead><tr><th></th><th>Selling to businesses</th><th>Selling to consumers</th></tr></thead><tbody>
<tr><th>Good fit</th><td data-l="Businesses">Software, parts, equipment, business services</td><td data-l="Consumers">Brand goods, home and lifestyle products, apps</td></tr>
<tr><th>In the Japan Test</th><td data-l="Businesses">One page for a specific type of company, and search ads</td><td data-l="Consumers">One product page, small ads, and LINE when it fits</td></tr>
<tr><th>In the monthly work</th><td data-l="Businesses">Japanese sales materials, partner search, trade shows, joining sales meetings</td><td data-l="Consumers">Ads, LINE replies and messages, Amazon Japan listings, page improvements</td></tr>
<tr><th>What we count</th><td data-l="Businesses">Enquiries, meetings, and companies that asked for a quote</td><td data-l="Consumers">Cost per sign-up or order, repeat orders, questions received</td></tr>
<tr><th>Who sells</th><td data-l="Businesses">You, or your distributor</td><td data-l="Consumers">You, or your importer</td></tr></tbody></table></div>
<p class="src">MICHINARI does not import, hold stock or act as the seller. Products that need a licence in Japan, such as alcohol, are sold through a licensed company.</p></div></section>
''' + svc("test","Japan Test","For companies that want evidence before spending on an entity, an office or a hire.",["One landing page written in Japanese","Ads on one or two platforms, with tracking","A LINE official account, if it fits and your business is eligible","Weekly numbers, and a final report in English","A recommendation: go, change or stop"],"product information, brand files and one person who can approve quickly.","six weeks.","Ad spend is paid by you to the platforms. The test does not include taking payment or shipping goods.")
 + svc("partners","Partner search","For companies that need a distributor, reseller, agency or pilot customer in Japan.",["A profile of the partner you need, agreed first","A checked list of Japanese companies that fit","First contact by email or phone, in Japanese","Online meetings with an English and Japanese speaker in the room","Notes and follow-up after each meeting"],"a one-page offer for partners, including margin or terms.","about eight weeks.","We report who we contacted and what they said. We do not guarantee a deal or negotiate contracts for you.")
 + svc("setup","Company setup coordination","For companies that have decided to open a subsidiary or branch.",["Introductions to licensed professionals who fit your case","One schedule and document list for everyone","A plain-English explanation of each step","Someone to join calls and chase open items","Your website, email and Japanese profiles ready for opening day"],"a decision maker, and time for notarised documents at home.","plan for two to three months for a subsidiary.",'Registration, visa and tax work is done by licensed professionals under their own contract with you. <a href="company-setup.html">Read the setup guide</a>.')
 + svc("growth","FDM for Japan, monthly","For companies with a first result in Japan who are not ready to hire a local marketing team. We join your team for a set number of hours each month.",["A marketer in your regular meetings and work chat","Conversations with Japanese buyers and partners, reported in English","Ads, search, LINE and page improvements, set by priority each month","A monthly meeting in English, with numbers against your target","Japanese copy, banners and replies prepared for you","Briefing and checking of Japanese suppliers","Handover documents for the person you hire later"],"a sales target and access to your enquiry or sales data.","three months minimum, then month to month.","Ad spend and outside production are quoted separately.") + '''
<section class="b"><div class="w"><h2>Which one first?</h2><div class="sc"><table class="stack"><thead><tr><th>Where you are now</th><th>Start with</th><th>Why</th></tr></thead><tbody>
<tr><th>Curious about Japan, no customers yet</th><td data-l="Start with">Japan Test</td><td data-l="Why">You learn the cost of an enquiry before any fixed cost</td></tr>
<tr><th>Japanese companies have already contacted you</th><td data-l="Start with">Partner search</td><td data-l="Why">You can compare them with other candidates</td></tr>
<tr><th>Head office has approved a Japan entity</th><td data-l="Start with">Setup coordination and Japan Test together</td><td data-l="Why">The page and enquiries are ready when registration finishes</td></tr>
<tr><th>Already in Japan, sales are slow</th><td data-l="Start with">FDM for Japan, monthly</td><td data-l="Why">We begin by checking where enquiries drop off</td></tr></tbody></table></div></div></section>''' + CTA)

P["company-setup.html"] = ("Setting up a company in Japan: who does what | MICHINARI", "A short guide for overseas companies: office, branch or subsidiary, the steps to register, the visa rules since October 2025, and which licensed professional handles each part.", f'''
<section class="ph"><div class="w"><h1>Setting up in Japan: who does what</h1><p class="lead">A short guide to the choices, the steps and the professionals involved. General information, checked on December 24, 2026. A licensed professional should confirm your own case.</p></div></section>
<section class="b"><div class="w"><h2>First choice: office, branch or subsidiary</h2><div class="sc"><table class="stack"><thead><tr><th>Form</th><th>Can it sell?</th><th>Registration</th><th>Who carries the liability</th></tr></thead><tbody>
<tr><th>Representative office</th><td data-l="Can it sell?">No. Research, information and publicity only</td><td data-l="Registration">Not required</td><td data-l="Liability">Your head office</td></tr>
<tr><th>Branch office</th><td data-l="Can it sell?">Yes</td><td data-l="Registration">Required</td><td data-l="Liability">Your head office, for all debts</td></tr>
<tr><th>Subsidiary: KK (kabushiki-kaisha)</th><td data-l="Can it sell?">Yes</td><td data-l="Registration">Required, with notarised articles</td><td data-l="Liability">Limited to what shareholders put in</td></tr>
<tr><th>Subsidiary: GK (godo-kaisha)</th><td data-l="Can it sell?">Yes</td><td data-l="Registration">Required</td><td data-l="Liability">Limited to what members put in</td></tr></tbody></table></div>
<p class="src">Source: <a href="https://www.jetro.go.jp/en/invest/setting_up/section1/page1/">JETRO, types of operation in Japan</a>.</p></div></section>
<section class="b cream"><div class="w"><h2>Steps for a subsidiary</h2><p class="lead">JETRO suggests planning two to three months for a KK and about two months for a GK, from the day the company profile is settled.</p>
<ol class="st"><li><h3>Settle the profile</h3><p>Name, purpose, address, capital, directors, and any permits your business needs. We prepare the brief with you.</p></li>
<li><h3>Check prior notices</h3><p>Some industries need a notice under the foreign exchange law before investing. Many others report to the Bank of Japan within 45 days after setup.</p></li>
<li><h3>Prepare documents at home</h3><p>Signature certificates or affidavits for people living abroad. Allow time for your notary.</p></li>
<li><h3>Articles and capital</h3><p>Articles of incorporation are drafted, notarised for a KK, and the capital is paid in.</p></li>
<li><h3>Register</h3><p>A judicial scrivener files with the Legal Affairs Bureau.</p></li>
<li><h3>Tax, bank, social insurance</h3><p>Notices to tax offices, a corporate bank account, and insurance if you hire. Banks run their own checks, so start early.</p></li></ol>
<p class="src">Sources: <a href="https://www.jetro.go.jp/en/invest/setting_up/section1/page3/">JETRO, registration procedures</a>, <a href="https://www.jetro.go.jp/en/invest/setting_up/guide.html">JETRO, setup guide and costs</a>. JETRO puts registration at about ¥250,000 and up, and professional fees at usually ¥200,000 to ¥500,000.</p><p class="p" style="margin-top:16px">For more detail, read <a href="https://markeroad.com/en-company-setup.html">Steps and costs of setting up a company in Japan</a> on MARKETING ROAD JAPAN, our own online guide.</p></div></section>
<section class="b"><div class="w two top"><div><h2>Will someone move to Japan to run it?</h2><p class="p">The Business Manager visa became stricter in October 2025. The main requirements are now:</p><ul class="ul"><li>Capital of at least ¥30 million</li><li>At least one qualifying full-time employee in Japan</li><li>Japanese ability in the team</li><li>Three years of management experience, or a related master’s degree or higher</li><li>A business plan confirmed by a qualified specialist</li></ul><p class="src">Source: <a href="https://www.bakermckenzie.com/en/insight/publications/2026/02/japan-revises-business-manager-visa-requirements">Baker McKenzie, February 2026</a>.</p></div>
<div><h2>If nobody is moving</h2><p class="p">This visa is for people who live in Japan and manage the business. A subsidiary run by someone who already has the right to work here may not need it. Ask an immigration lawyer or administrative scrivener before you choose directors.</p><h3 style="margin-top:32px">Free public help</h3><p class="p"><a href="https://www.jetro.go.jp/en/invest/jetros_support/support.html">JETRO</a> offers free consultations and, for companies that qualify, a temporary office for up to 50 business days. We suggest using it alongside us.</p></div></div></section>
<section class="b cream"><div class="w"><h2>How we fit in</h2>{ROLES}</div></section>{CTA}''')

P["partners.html"] = ("Find Japanese partners | MICHINARI", "We look for distributors, resellers and pilot customers in Japan, contact them in Japanese, join the meetings and report what they said.", f'''
<section class="ph"><div class="w"><h1>Find a Japanese partner, and start working together</h1><p class="lead">An introduction is the easy part. We stay for the questions, the follow-up and the first joint campaign.</p></div></section>
<section class="b"><div class="w"><h2>How the search works</h2><ol class="st">
<li><h3>Agree on the partner</h3><p>Industry, size, region, current product lines, and what would rule a company out.</p></li>
<li><h3>Build and check the list</h3><p>We research candidates in Japanese and note why each one fits. You choose who we contact.</p></li>
<li><h3>Contact in Japanese</h3><p>A short offer written for Japanese readers, sent under your brand with your approval.</p></li>
<li><h3>Meet together</h3><p>We set up online meetings, join them, and help both sides understand each other.</p></li>
<li><h3>Follow up and launch</h3><p>Answers, samples and next dates. When you agree on terms, we can run the first campaign with your partner.</p></li></ol></div></section>
<section class="b cream"><div class="w two top"><div><h2>What we need from you</h2><ul class="ul"><li>What a partner earns: margin, commission or fee</li><li>Minimum order and delivery terms</li><li>Proof that it sells at home</li><li>Who answers technical questions, and how fast</li></ul></div><div><h2>What we do not do</h2><ul class="ul"><li>Promise a signed contract</li><li>Negotiate or draft contracts. Your lawyer does that</li><li>Recruit staff, broker property or raise investment</li><li>Import or resell products, or introduce buyers for alcohol</li><li>Take a hidden fee from the Japanese side</li></ul></div></div></section>
<section class="b"><div class="w two"><div><h2>Try the free routes too</h2><p class="p">JETRO’s <a href="https://www.jetro.go.jp/hungary/services/_548876.html">e-Venue</a> is a free business matching site, and the <a href="https://www.investtokyo.metro.tokyo.lg.jp/en/oursupports/partnership-support.html">Tokyo Metropolitan Government</a> shares matching requests with companies in Tokyo.</p><p class="p">We can write your Japanese listing for them. Paid search makes sense when you need specific companies, or someone to keep the conversation moving.</p></div><img src="img/about-street.webp" width="1400" height="706" alt="Shopping street with small shops in a Japanese town" loading="lazy"></div></section>{CTA}''')

def form(ja):
    t = (dict(sub="[Japan entry site] 日本企業からのご相談", c="会社名", n="お名前", e="メールアドレス", w="ホームページ", wp="ない場合は「なし」", topics="ご相談の内容", d="詳しい内容", dp="扱いたい商品・サービス、販売している地域やお客さまなど", ok="これは営業のご連絡ではありません", s="同意して送信する", pv='送信により<a href="https://michinari-inc.jp/privacy/">プライバシーポリシー</a>に同意したものとします。', o=["海外の商品を扱いたい","海外企業と共同で事業をしたい","海外企業の支援で協力したい（士業・支援会社）","まだ決まっていない"], opt="（任意）", lang="Japanese") if ja else
         dict(sub="[Japan entry site] Japan Check request", c="Company", n="Your name", e="Work email", w="Website", wp="https://", topics="What would you like help with?", d="Tell us about your plan", dp="What you sell, where you sell it now, and when you would like to start in Japan", ok="This is not a sales pitch or a staffing offer", s="Request a Japan Check", pv='By sending, you agree to our <a href="privacy.html">privacy policy</a>.', o=["Japan Test","Partner search","Company setup coordination","FDM for Japan (monthly)","Not sure yet"], opt="(optional)", lang="English"))
    country = "" if ja else '<div><label for="f-country">Country or region</label><input id="f-country" name="Country" autocomplete="country-name" maxlength="80" required></div>'
    cks = "".join(f'<label class="ck"><input type="checkbox" id="t{i}" name="Topic" value="{o}">{o}</label>' for i,o in enumerate(t["o"]))
    return f'''<form id="form" action="{FORM}" method="POST"><input type="hidden" name="_subject" value="{t["sub"]}"><input type="hidden" name="Language" value="{t["lang"]}">
<div class="hp" aria-hidden="true"><label>Leave empty<input name="_honey" tabindex="-1" autocomplete="off"></label></div>
<div><label for="f-company">{t["c"]}</label><input id="f-company" name="Company" autocomplete="organization" maxlength="100" required></div>
<div><label for="f-name">{t["n"]}</label><input id="f-name" name="Name" autocomplete="name" maxlength="100" required></div>
<div><label for="f-email">{t["e"]}</label><input id="f-email" type="email" name="email" autocomplete="email" maxlength="254" required></div>
{country}<div><label for="f-web">{t["w"]}</label><input id="f-web" name="Website" maxlength="300" placeholder="{t["wp"]}" required></div>
<div role="group" aria-labelledby="tl"><span class="lb" id="tl">{t["topics"]}</span>{cks}</div>
<div><label for="f-msg">{t["d"]} <small>{t["opt"]}</small></label><textarea id="f-msg" name="Details" rows="6" maxlength="3000" placeholder="{t["dp"]}"></textarea></div>
<label class="ck"><input type="checkbox" id="nosales" required>{t["ok"]}</label>
<p class="src" style="margin:0">{t["pv"]}</p><div><button class="btn" type="submit">{t["s"]}</button></div><p class="msg" id="msg" role="status" hidden></p></form>'''

def fscript(ja):
    m = (("ありがとうございます。内容を確認のうえ、ご返信します。","送信できませんでした。時間をおいて、もう一度お試しください。","営業のご連絡と判断されたため、送信しませんでした。ご相談の場合は、文章を少し変えてお試しください。","ご相談の内容を1つ以上お選びください。") if ja else
         ("Thank you. We will reply within two business days (Japan time).","Your message was not sent. Please try again in a few minutes.","This looks like a sales message, so it was not sent. If you are asking for help with Japan, please reword it and try again.","Please choose at least one."))
    return f'''<script src="/assets/v5/form-guard.js"></script>
<script>{{const t0=Date.now(),f=document.getElementById('form'),g=document.getElementById('msg'),c=[...f.querySelectorAll('[name=Topic]')];
const v=()=>c[0].setCustomValidity(c.some(x=>x.checked)?'':{m[3]!r});c.forEach(x=>x.addEventListener('change',v));v();
const say=s=>{{g.textContent=s;g.hidden=false}};
f.addEventListener('submit',async e=>{{e.preventDefault();if(f.elements._honey.value||Date.now()-t0<3000)return say({m[1]!r});
if(window.mnFormCheck&&mnFormCheck(f.elements.Details.value,{'ja' if ja else 'en'!r}))return say({m[2]!r});
const b=f.querySelector('button');b.disabled=true;
try{{const r=await fetch(f.action,{{method:'POST',headers:{{Accept:'application/json'}},body:new FormData(f)}}),j=await r.json();if(!r.ok||String(j.success)==='false')throw 0;f.reset();v();say({m[0]!r});if(window.gtag)gtag('event','generate_lead',{{method:'japan_form',form_language:{'ja' if ja else 'en'!r}}})}}catch(_){{say({m[1]!r})}}b.disabled=false}})}}</script>'''

P["contact.html"] = ("Free Japan Check | MICHINARI", "Tell us what you sell. We meet online in English and send a short written note on what to test first in Japan.", f'''
<section class="ph"><div class="w"><h1>Request a free Japan Check</h1><p class="lead">We reply within two business days, Japan time.</p></div></section>
<section class="b"><div class="w two top"><div>{form(False)}</div><div><h2>What happens next</h2><ol class="st" style="border-top-width:0;margin-top:16px"><li style="grid-template-columns:36px 1fr"><p>We read your site and reply with a few questions and possible times.</p></li><li style="grid-template-columns:36px 1fr"><p>We meet online, in English.</p></li><li style="grid-template-columns:36px 1fr"><p>You get a short written note: likely buyers, open licence questions, and what to test first.</p></li><li style="grid-template-columns:36px 1fr"><p>If you want to go on, we send a fixed quote.</p></li></ol></div></div></section>''')

P["ja.html"] = ("海外企業と組みたい日本企業の方へ | MICHINARI", "海外の商品やサービスを扱いたい日本企業と、日本に進出したい海外企業をおつなぎします。日本語でご相談いただけます。", f'''
<section class="ph"><div class="w"><h1>海外の会社と組む機会を、日本語で。</h1><p class="lead">日本で販売先や協力先を探している海外企業と、日本の会社をおつなぎします。打ち合わせの調整から、始めたあとの集客まで一緒に進めます。</p></div></section>
<section class="b"><div class="w"><h2>このような会社とお話ししたいと考えています</h2><div class="rows">
<div><h3>販売店・商社</h3><p>海外の商品を新しく扱い、今のお客さまへの提案を増やしたい会社</p></div>
<div><h3>共同で事業をしたい会社</h3><p>海外の技術やサービスを、自社の事業と組み合わせたい会社</p></div>
<div><h3>司法書士・行政書士・税理士などの専門家</h3><p>英語で、海外企業の設立や税務に対応できる方。お仕事は、お客さまと直接ご契約いただきます。紹介料はいただきません</p></div></div></div></section>
<section class="b cream"><div class="w"><h2>ご相談からの流れ</h2><ol class="st"><li><h3>ご希望を伺う</h3><p>扱いたい商品、地域、取引の条件をオンラインで伺います。</p></li><li><h3>候補をお知らせする</h3><p>条件に合う海外企業が見つかったときに、ご連絡します。すぐにご紹介できない場合もあります。</p></li><li><h3>オンラインで面談する</h3><p>MICHINARIが同席し、日本語と英語のやり取りをお手伝いします。</p></li><li><h3>条件を決める</h3><p>契約は両社で直接結んでいただきます。契約書の確認は弁護士にご依頼ください。</p></li></ol><p class="src">日本企業の方のご登録とご相談は無料です。人材の紹介、不動産の仲介、投資の勧誘は行っていません。</p></div></section>
<section class="b" id="form-area"><div class="w two top"><div><h2>ご相談フォーム</h2><p class="lead">内容を確認のうえ、ご返信します。</p></div><div>{form(True)}</div></div></section>''')

P["privacy.html"] = ("Privacy policy | MICHINARI", "How MICHINARI handles personal information sent through this website.", f'''
<section class="ph"><div class="w"><h1>Privacy policy</h1><p class="lead">How we handle information you send through this website. The <a href="https://michinari-inc.jp/privacy/">Japanese policy</a> is the full version and applies if the two differ.</p></div></section>
<section class="b"><div class="w"><div class="rows" style="margin-top:0">
<div><h3>Who we are</h3><p>MICHINARI. Representative: Shuji Kawamoto. 6F Ichigo Ebisu Green Glass, 3-1-1 Ebisu-Minami, Shibuya-ku, Tokyo 150-0022, Japan.</p></div>
<div><h3>What we collect</h3><p>What you enter in the form: company, name, email, country, website, topics and details. Also what you share with us later in meetings and messages.</p></div>
<div><h3>Why we use it</h3><p>To reply to you, prepare proposals and quotes, provide the services you order, send information about our services (you can stop this at any time), and meet legal duties.</p></div>
<div><h3>Services that process it</h3><p>FormSubmit, a service run by a company in the United States, delivers the form to us by email. We receive and store email with Gmail (Google LLC).</p></div>
<div><h3>Access analysis</h3><p>We use Google Analytics, which uses cookies to show us how the pages are used. We do not use it to identify you. You can turn it off in your browser settings or with the <a href="https://tools.google.com/dlpage/gaoptout">Google opt-out add-on</a>.</p></div>
<div><h3>Sharing with others</h3><p>We do not give your information to third parties without your consent, except where the law requires or allows it. We ask you before introducing you to a Japanese company or a licensed professional.</p></div>
<div><h3>Your requests</h3><p>You can ask to see, correct, stop using or delete your information. Use the <a href="contact.html">contact form</a>. We confirm your identity, then respond as Japanese law requires.</p></div></div>
<p class="src">Set on December 24, 2026.</p></div></section>''')

for n,(t,d,b) in P.items():
    ja = n == "ja.html"
    if ja:
        # 日本企業の方へは別デザイン（tools/japan/ja_page.py・japan/ja.css）
        import sys; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import ja_page
        (OUT/n).write_text(ja_page.build(SHARED, form(True), fscript(True)), encoding="utf-8"); continue
    (OUT/n).write_text(page(n,t,d,b,"en", fscript(False) if n=="contact.html" else ""), encoding="utf-8")
print("built", len(P))
