"""日本企業の方へ（/japan/ja.html）。tools/japan/build.py から呼ぶ。見た目は japan/ja.css。
型（クリーム地の斜めストライプ・枠で囲んだ白い面・大きな英字見出し・番号つきの色ブロック・丸いボタン）だけを参考にし、
文章・写真・線画はすべて自作。色はMICHINARIの紺と赤。"""
import html, re
from hdr import switch, GLOBE, BIZ_JA, LANG_ITEMS, JSW_JS


def _bridge(label="東京と海外の街を橋がつなぐ線画"):
    # 線画：左に東京（タワーだけ赤）、中央に橋、右に海外の街
    s = []
    def L(d, c="n"):
        x = re.search(r"-?\d+(\.\d+)?", d[1:]) if d[0] in "Mm" else None
        x0 = float(re.match(r"M\s*(-?[\d.]+)", d).group(1)) if d.startswith("M") else 0
        s.append(f'<path class="{c}" d="{d}" pathLength="1" style="--d:{x0/1200*2.2:.2f}s"/>')
    # 地面
    L("M0 238H1200")
    # 東京側のビル
    for x, w, h in [(10, 46, 92), (60, 34, 128), (98, 52, 70), (232, 40, 110), (276, 58, 84), (338, 30, 140)]:
        L(f"M{x} 238V{238-h}H{x+w}V238")
        for yy in range(238 - h + 14, 230, 16):
            L(f"M{x+8} {yy}H{x+w-8}", "t")
    # 東京タワー
    L("M168 238L190 60L212 238M178 150H202M173 190H207M184 104H196M190 60V30M179 238L190 150L201 238", "r")
    L("M182 120L198 150M198 120L182 150M176 170L204 210M204 170L176 210", "rt")
    # 橋（主塔・ケーブル・桁）
    L("M380 200H820")
    L("M380 212H820", "t")
    for x in (470, 730):
        L(f"M{x-8} 238V96M{x+8} 238V96M{x-8} 120H{x+8}M{x-8} 160H{x+8}")
    L("M380 196Q425 120 462 98M478 98Q600 200 722 98M738 98Q775 120 820 196")
    for x in range(490, 720, 20):
        y = 98 + (200 - 98) * (1 - ((x - 600) / 122) ** 2) * 0.98
        L(f"M{x} {y:.0f}V200", "t")
    for x in range(392, 462, 14):
        L(f"M{x} {196-(x-380)*0.95:.0f}V200", "t")
    for x in range(746, 820, 14):
        L(f"M{x} {98+(x-738)*1.19:.0f}V200", "t")
    # 波
    L("M400 226q10-6 20 0t20 0t20 0M560 230q10-6 20 0t20 0t20 0M700 226q10-6 20 0t20 0t20 0", "t")
    # 海外の街（時計台・ドーム・ビル）
    L("M850 238V140H880V238M850 140L865 112L880 140")
    s.append('<circle class="n" cx="865" cy="158" r="8" pathLength="1" style="--d:1.6s"/>')
    L("M900 238V170H970V238M900 170Q935 118 970 170M935 132V116")
    for x, w, h in [(990, 44, 150), (1040, 60, 96), (1108, 38, 124), (1152, 44, 74)]:
        L(f"M{x} 238V{238-h}H{x+w}V238")
        for yy in range(238 - h + 14, 230, 16):
            L(f"M{x+8} {yy}H{x+w-8}", "t")
    # 鳥と雲
    L("M560 40q8-8 16 0q8-8 16 0M620 62q6-6 12 0q6-6 12 0", "t")
    L("M250 50h60a14 14 0 0 0-28-10a12 12 0 0 0-24 6", "t")
    L("M960 60h70a16 16 0 0 0-32-12a14 14 0 0 0-28 8", "t")
    return '<svg class="line" viewBox="0 0 1200 250" role="img" aria-label="' + label + '">' + "".join(s) + "</svg>"


TRI = '<i class="tri" aria-hidden="true"></i>'


def build(shared, form_html, script):
    body = f'''
<section class="hero">
  <div class="hero__txt">
    <p class="tag"><span>海外の良いものを、</span><span>日本の会社へ。</span></p>
    <h1>海外企業と<br><em>日本企業</em>の<br>橋渡しをします。</h1>
    <p class="hero__lead">日本で売り先や協力先を探している海外企業と、新しい商品・技術を探している日本の会社をおつなぎします。英語でのやり取りから、始めたあとの集客まで一緒に進めます。</p>
    <p class="hero__en" lang="en">We connect overseas companies with Japanese partners, and help the business grow after the first meeting.</p>
    <div class="acts"><a class="pill" href="#form">ご相談はこちら<b></b></a><a class="pill pill--line" href="./" lang="en">For overseas companies<b></b></a></div>
  </div>
  <div class="hero__pics">
    <figure class="p1"><img src="img/ja-tokyo.webp" width="1400" height="787" alt="東京タワーが見える東京の街並み" fetchpriority="high"></figure>
    <figure class="p2"><img src="img/ja-hand.webp" width="1000" height="505" alt="会議室で握手をする2人のビジネスパーソン"></figure>
    <div class="hero__deco" aria-hidden="true"><i class="tri t1"></i><i class="tri t2"></i></div>
  </div>
</section>

<div class="frame">

<section class="sec msg">
  <p class="big" aria-hidden="true">MESSAGE</p>
  <div class="msg__in">
    <h2 class="hh">言葉と商習慣の<br>「つなぎ目」を、<br>まるごと引き受ける。</h2>
    <div class="msg__txt">
      <p>海外には、日本で売りたい商品やサービスを持つ会社がたくさんあります。日本にも、新しい商品や技術を探している会社があります。</p>
      <p>それでも話が進まないのは、多くの場合「つなぎ目」で止まるからです。英語でのやり取り、日本の商習慣の説明、資料の用意、最初の面談の段取り。</p>
      <p>MICHINARIは、その間に立ちます。紹介して終わりではなく、取引が始まったあとの売り方や集客まで、マーケティングの会社として一緒に考えます。</p>
    </div>
  </div>
  {_bridge()}
</section>

<section class="sec navy">
  <p class="big big--w" aria-hidden="true">FOR YOU</p>
  <p class="sub">こんな会社とお話ししたいと考えています</p>
  <div class="biz">
    <article><figure><img src="img/ja-goods.webp" width="1000" height="562" alt="棚に雑貨や食品が並ぶお店" loading="lazy"></figure><div><p class="no">01.</p><h3>販売店・商社</h3><p class="en" lang="en">Distributors &amp; trading companies</p><p>海外の商品を新しく扱い、今のお客さまへの提案を増やしたい会社。</p></div></article>
    <article class="rev"><figure><img src="img/ja-meet.webp" width="1000" height="562" alt="会議室で画面を見ながら話し合うチーム" loading="lazy"></figure><div><p class="no">02.</p><h3>一緒に事業をつくりたい会社</h3><p class="en" lang="en">Business partners</p><p>海外の技術やサービスを、自社の事業と組み合わせたい会社。代理店や共同での販売も含みます。</p></div></article>
    <article><figure><img src="img/ja-desk.webp" width="1000" height="562" alt="ノートパソコンで資料を確認する様子" loading="lazy"></figure><div><p class="no">03.</p><h3>司法書士・行政書士・<wbr>税理士などの<wbr>専門家</h3><p class="en" lang="en">Licensed professionals</p><p>英語で、海外企業の会社設立や税務に対応できる方。お仕事はお客さまと直接ご契約いただきます。紹介料はいただきません。</p></div></article>
  </div>
</section>

<section class="sec red">
  <p class="big big--w" aria-hidden="true">SUPPORT</p>
  <p class="sub">MICHINARIができること</p>
  <div class="cards">
    <div class="card"><p class="cno">SUPPORT<b>01.</b></p><h3>合いそうな相手を探す</h3><p>扱いたい商品や地域、取引の条件を伺い、条件に合う海外企業が見つかったときにお知らせします。</p></div>
    <div class="card"><p class="cno">SUPPORT<b>02.</b></p><h3>英語での面談に同席する</h3><p>オンラインの面談にMICHINARIが同席し、日本語と英語のやり取りをお手伝いします。資料の日本語化もご相談ください。</p></div>
    <div class="card"><p class="cno">SUPPORT<b>03.</b></p><h3>始める前の確認を手伝う</h3><p>価格の決め方、最低発注数、納期、問い合わせ窓口など、話し合っておくことを一緒に整理します。</p></div>
    <div class="card"><p class="cno">SUPPORT<b>04.</b></p><h3>始めたあとの集客まで</h3><p>ホームページ、広告、LINEなど、日本で売るための集客をMICHINARIのマーケティング支援で続けて手伝えます。</p></div>
  </div>
</section>

<section class="sec flow">
  <p class="big" aria-hidden="true">FLOW</p>
  <p class="sub sub--n">ご相談からの流れ</p>
  <ol class="steps">
    <li><span class="sn">STEP<b>01</b></span><h3>ご希望を伺う</h3><p>扱いたい商品、地域、取引の条件をオンラインで伺います。</p></li>
    <li><span class="sn">STEP<b>02</b></span><h3>候補をお知らせする</h3><p>条件に合う海外企業が見つかったときにご連絡します。すぐにご紹介できない場合もあります。</p></li>
    <li><span class="sn">STEP<b>03</b></span><h3>オンラインで面談する</h3><p>MICHINARIが同席し、日本語と英語のやり取りをお手伝いします。</p></li>
    <li><span class="sn">STEP<b>04</b></span><h3>条件を決める</h3><p>契約は両社で直接結んでいただきます。契約書の確認は弁護士にご依頼ください。</p></li>
  </ol>
  <div class="note">
    <div><h3>ご負担について</h3><p>日本企業の方のご登録とご相談は無料です。</p></div>
    <div><h3>行っていないこと</h3><p>契約の交渉や契約書の作成、人材の紹介、不動産の仲介、投資の勧誘、お酒の買い手の紹介や注文の取り次ぎは行っていません。</p></div>
  </div>
</section>

<section class="sec about">
  <figure><img src="img/ja-street.webp" width="1200" height="605" alt="小さなお店が並ぶ日本の商店街" loading="lazy"></figure>
  <div>
    <p class="big big--s" aria-hidden="true">ABOUT US</p>
    <h2 class="hh hh--s">AIとWebで、<br>マーケティングを<wbr>支援する会社です。</h2>
    <p>株式会社MICHINARIは、東京・恵比寿のマーケティング支援の会社です。現場に入って集客の仕組みをつくり、社内に残すことを大切にしています。海外企業との橋渡しも、その延長として「売れるところまで」一緒に進めます。</p>
    <a class="pill" href="https://michinari-inc.jp/company/">会社について<b></b></a>
  </div>
</section>

<section class="sec contact" id="form">
  <p class="big" aria-hidden="true">CONTACT</p>
  <div class="contact__in">
    <div><h2 class="hh hh--s">ご相談フォーム</h2><p>扱いたい商品やサービス、お考えの地域などを、わかる範囲でお書きください。内容を確認のうえ、ご返信します。</p></div>
    <div class="formbox">{form_html}</div>
  </div>
</section>

</div>'''
    return f'''<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="utf-8">
{shared}
<title>海外企業と日本企業の橋渡し｜日本企業の方へ｜MICHINARI</title>
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="description" content="日本で売り先や協力先を探している海外企業と、日本の会社の橋渡しをします。英語での面談の同席から、始めたあとの集客まで。日本企業の方のご相談は無料です。">
<link rel="canonical" href="https://michinari-inc.jp/japan/ja.html"><meta property="og:url" content="https://michinari-inc.jp/japan/ja.html"><meta property="og:site_name" content="MICHINARI"><meta property="og:image" content="https://michinari-inc.jp/japan/img/og.jpg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image">
<meta property="og:type" content="website"><meta property="og:title" content="海外企業と日本企業の橋渡し｜MICHINARI"><meta property="og:description" content="日本で売り先や協力先を探している海外企業と、日本の会社の橋渡しをします。">
<link rel="icon" href="/favicon.ico" sizes="any"><link rel="icon" type="image/png" href="/favicon-32.png" sizes="32x32"><link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Barlow:wght@600;700&family=Zen+Kaku+Gothic+New:wght@500;700;900&display=swap">
<link rel="stylesheet" href="ja.css">
</head>
<body class="ja">
<header class="jh"><div class="jh__l"><a class="jh__logo" href="/" aria-label="MICHINARI トップ"><img src="img/logo-wordmark.webp" width="720" height="141" alt="michinari"></a>
{switch("jsw--biz", "日本企業の方へ", BIZ_JA, "/japan/ja.html", "事業を切り替える")}</div>
<nav class="jh__nav" id="nav">{switch("jsw--lang", GLOBE + "JP", LANG_ITEMS, "/japan/ja.html", "Language / 言語")}<a href="#form" class="jh__cta">ご相談</a><a href="./" lang="en">English</a><a href="https://michinari-inc.jp/">会社サイト</a></nav></header>
<main>
{body}
</main>
{JSW_JS}
<footer class="jf"><div class="jf__in">
<img src="img/logo-wordmark.webp" width="720" height="141" alt="michinari">
<p>株式会社MICHINARI<br>〒150-0022 東京都渋谷区恵比寿南3-1-1<br>いちご恵比寿グリーングラス6F</p>
<a class="pill" href="#form">ご相談<b></b></a>
<ul><li><a href="./" lang="en">For overseas companies（英語）</a></li><li><a href="https://michinari-inc.jp/">会社サイト</a></li><li><a href="https://michinari-inc.jp/fdm/">FDMについて</a></li><li><a href="https://michinari-inc.jp/about/">会社情報</a></li><li><a href="https://michinari-inc.jp/privacy/">プライバシーポリシー</a></li></ul>
<small>© 2026 MICHINARI Inc.</small></div></footer>
<div class="fix"><a href="#form">ご相談はこちら</a><a href="./" lang="en">English</a></div>
<script>{{const f=document.querySelector('.fix'),v=new Set();const io=new IntersectionObserver(es=>{{es.forEach(e=>e.isIntersecting?v.add(e.target):v.delete(e.target));f.classList.toggle('off',v.size>0)}});document.querySelectorAll('.hero,#form,.jf').forEach(e=>io.observe(e));
const ln=document.querySelector('.line');if(ln&&!matchMedia('(prefers-reduced-motion: reduce)').matches&&'IntersectionObserver' in window){{ln.classList.add('anim');const o2=new IntersectionObserver(es=>{{if(es[0].isIntersecting){{ln.classList.add('go');o2.disconnect()}}}},{{threshold:.35}});o2.observe(ln)}}}}</script>
{script}
</body>
</html>
'''
