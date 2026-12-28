# 無料資料「売上につながる 集客・AI活用 チェックリスト」の原稿と見た目（トップの資料バナーで案内する資料）。
# python3 tools/docs/build_growth_checklist.py → tools/docs/growth-checklist.html
# PDF と表紙画像は node tools/docs/render_doc.js growth-checklist で作る。
# 料金を変えたときは HELP も直す（build_v5.py の SERVICES と同じ数字）。
from doc_base import *

DOC_TITLE[0] = "売上につながる 集客・AI活用 チェックリスト"

CHAPTERS = [
    ("A", "GOAL", "目標を決める", "目標があいまいだと、広告もホームページも、良し悪しを判断できません。", [
        ("1年後の売上の目標を、数字で言える", "「伸ばしたい」ではなく「年間3,000万円」のように決めます。"),
        ("目標に届くために、月に何件の受注が必要か分かる", "売上の目標を、1件あたりの金額で割ると出ます。"),
        ("その受注のために、月に何件の問い合わせが必要か分かる", "問い合わせ10件で受注2件なら、月4件の受注に20件の問い合わせが要ります。"),
        ("いちばん来てほしいお客さまを、ひとことで言える", "業種・立場・困りごとまで決めると、伝える言葉と場所が決まります。"),
        ("やることの順番と、やらないことが決まっている", "全部を同時に進めると、時間もお金も足りなくなります。"),
    ]),
    ("B", "REACH", "見つけてもらう", "お客さまがいる場所で、見つけてもらえているかを確かめます。", [
        ("お客さまが何で自社を知ったかを、聞くか記録している", "検索・紹介・SNSなど、入口が分かると力の入れ先が決まります。"),
        ("お客さまの困りごとを題材にした、記事やページがある", "サービス名を知らない人は、困りごとの言葉で探します。"),
        ("Googleビジネスプロフィールの情報が、今と合っている", "社名や地域で検索されたときに出る、無料の案内板です。"),
        ("広告にかけた費用と、そこから来た問い合わせの数が分かる", "広告を出していない場合は「できている」にしてかまいません。"),
        ("SNSや公式LINEは、だれに何を届けるかを決めてから使っている", "数を増やすより、お客さまがよく使うものを1つ続けます。"),
    ]),
    ("C", "WEBSITE", "ホームページで伝える", "見に来た人が「ここに相談しよう」と思えるかを確かめます。", [
        ("最初の画面で「何の会社か」「どんな困りごとを解決するか」が分かる", "会社を知らない人に見せて、ひとことで説明してもらうと確かめられます。"),
        ("ほかの会社ではなく自社を選ぶ理由が、3つ以内で書いてある", "多すぎると覚えてもらえません。しぼって書きます。"),
        ("サービスの内容・料金の目安・進め方が書いてある", "問い合わせる前の不安を減らせます。"),
        ("スマホで読みやすく、どのページからもすぐに問い合わせできる", "自分のスマホで、問い合わせるところまで試してみます。"),
        ("この半年の間に、内容を見直した", "古い情報が残っていると、今も営業しているか不安になります。"),
    ]),
    ("D", "FOLLOW", "問い合わせを受注につなげる", "広告を増やす前に見たい章です。届いた問い合わせを、取りこぼしていないかを確かめます。", [
        ("問い合わせに、いつまでに返信するかを決めている", "「1営業日以内」のように決めて、社内で共有します。"),
        ("だれが返信しても同じ内容になる、ひな形がある", "よくある問い合わせから3種類ほど用意すると、返信が早くなります。"),
        ("電話・メール・LINEの問い合わせを、1か所で見られる", "表計算の一覧で十分です。日付・相手・担当・次にすることを書きます。"),
        ("見積もりを出したあとに、いつ連絡するかを決めている", "返事を待つだけにせず、出した日に次の連絡日を書いておきます。"),
        ("受注できなかった理由を、記録している", "金額・時期・内容など、理由がたまると直す所が見えてきます。"),
    ]),
    ("E", "AI", "AIで手間を減らす", "空いた時間を、お客さまと向き合う仕事に回せているかを確かめます。", [
        ("くり返している仕事を、書き出してある", "毎日・毎週やっていて、手順が決まっている仕事がAIの候補です。"),
        ("文章の下書きや議事録づくりに、AIを使っている", "まちがえてもすぐ直せる仕事から始めると安心です。"),
        ("うまくいったAIへの指示文を、社内で共有している", "一人だけが使える状態から、だれでも使える状態にします。"),
        ("AIに入れてはいけない情報を、決めてある", "お客さまの名前や連絡先、社外秘の情報などを先に決めます。"),
        ("AIが作ったものを、人が確かめてから使っている", "AIは事実とちがうことも書きます。数字と固有名詞は必ず見ます。"),
    ]),
    ("F", "TEAM", "数字を見て、社内で続ける", "一度きりで終わらず、社内で続けられる形になっているかを確かめます。", [
        ("問い合わせ・商談・受注の数を、毎月記録している", "この3つがあれば、どこで減っているかが分かります。"),
        ("月に1回、数字を見て次にやることを決めている", "短い時間でかまいません。先に日にちを決めておきます。"),
        ("集客の担当が、兼任でもよいので1人決まっている", "担当がいないと、忙しい月に止まってしまいます。"),
        ("やり方が書いてあり、担当が休んでもほかの人が進められる", "1つの仕事につき、1ページの手順書で足ります。"),
        ("広告やホームページの管理用アカウントを、自社で持っている", "外注先の名義だけだと、会社を変えるときに引き継げないことがあります。"),
    ]),
]

pages = []
pages.append(f'''<section class="pg cover">
{tri("right:-120px;bottom:-160px;width:560px;height:560px;transform:rotate(-24deg)")}
{tri("right:300px;bottom:-40px;width:180px;height:180px;transform:rotate(14deg)", "#a8271e")}
{tri("right:480px;bottom:120px;width:90px;height:90px;transform:rotate(30deg)", "#F08A7E")}
<div class="num">30</div>
<span class="tag">FREE CHECKLIST</span>
<h1><small>30の質問で、次にやることが決まる</small>売上につながる<br>集客・AI活用 チェックリスト</h1>
<p class="sub">はい・いいえで答えるだけ。所要時間はおよそ20分です。</p>
<div class="chips"><span>目標</span><span>集客</span><span>ホームページ</span><span>問い合わせ対応</span><span>AI</span><span>数字と体制</span></div>
<img class="lg" src="../../images/logo-wordmark-white.webp" alt="MICHINARI">
</section>''')

pages.append(f'''<section class="pg">
{head("HOW TO USE")}
<h2>使い方は、<em>3つ</em>だけ。</h2>
<p class="lead">自社の集客・問い合わせ・ふだんの仕事を思い出しながら進めてください。</p>
<div class="steps">
<div><small>STEP 01</small><b>チェックする</b><p>30の項目を読み、できていれば□に印をつけます。迷ったら、印はつけずに進みます。</p></div>
<div><small>STEP 02</small><b>章ごとに数える</b><p>印の数を、章ごとに数えます。合計より、どの章が少ないかを見るのが大事です。</p></div>
<div><small>STEP 03</small><b>1つ選んで始める</b><p>「最初の一歩」のページから、今週できることを1つ選びます。</p></div>
</div>
<p class="note">※ 経営者と現場の方が別々につけて見比べると、見え方のちがいに気づけます。</p>
{tri("right:-60px;bottom:-70px;width:200px;height:200px;transform:rotate(-20deg)")}
{foot(2)}
</section>''')

cells = "".join(f'<div><div class="k">{k}</div><div class="e">{e}</div><b>{t}</b></div>' for (k, e, _, _, _), t in
                zip(CHAPTERS, ["目標を<br>決める", "見つけて<br>もらう", "ホームページ<br>で伝える", "問い合わせを<br>受注に", "AIで手間を<br>減らす", "数字を見て<br>続ける"]))
pages.append(f'''<section class="pg">
{head("OVERVIEW")}
<h2>売上までの道は、<em>6つ</em>に分けられます。</h2>
<p class="lead">ホームページや広告だけを直しても、ほかの所で止まっていると売上にはつながりません。<br>どこで止まっているかを、6つの章で確かめます。</p>
<div class="map">{cells}</div>
<div class="flow"><span>目標を決める</span><i></i><span>社内で続ける</span></div>
{foot(3)}
</section>''')

n = 0
for idx, (k, e, t, d, items) in enumerate(CHAPTERS):
    lis = ""
    for q, h in items:
        n += 1
        lis += f'<li><span class="bx"></span><span class="n">{n:02d}</span><div><b>{q}</b><span>{h}</span></div></li>'
    pages.append(f'''<section class="pg ch">
<div class="top"><div class="k">{k}</div><div><div class="e">CHAPTER {idx+1} ／ {e}</div><h2>{t}</h2><p>{d}</p></div></div>
<div class="cnt">この章のチェック<u></u>／ 5</div>
<ol class="ck">{lis}</ol>
{foot(4 + idx)}
</section>''')

pages.append(f'''<section class="pg">
{head("SCORE")}
<h2>印の<em>少ない章</em>が、伸びしろです。</h2>
<div class="score">
<div><div class="r">4–5<small>個</small></div><b>今のまま続ける</b><p>土台はできています。ほかの章を先に進め、この章は月に1回の見直しで十分です。</p></div>
<div><div class="r">2–3<small>個</small></div><b>足りない所だけ足す</b><p>印のつかなかった項目を1つ選び、今月中に終わらせます。</p></div>
<div><div class="r">0–1<small>個</small></div><b>最初に手をつける</b><p>ここで止まっている可能性があります。次のページの「最初の一歩」から始めます。</p></div>
</div>
<div class="tally">{"".join(f'<span>{c[0]}<u></u>/5</span>' for c in CHAPTERS)}<span class="t">合計<u></u>/ 30</span></div>
<p class="note">点数の分け方は、考えを整理するための目安です。少ない章がいくつもあるときは、A、D、C、B、E、Fの順をおすすめします。</p>
{foot(10)}
</section>''')

# (章, 最初の一歩, 支援名, 料金)
HELP = [
    ("A", "目標を決める", "売上の目標を、月の問い合わせ数まで計算する", "外部CMO・事業成長支援", "月額30万円〜（目安）"),
    ("D", "問い合わせを受注に", "よくある問い合わせの返信のひな形を1つ作る", "FDM（伴走型マーケティング）", "個別お見積り"),
    ("C", "ホームページで伝える", "最初の画面を知人に見せ、何の会社か聞く", "ホームページ制作・運用", "制作30万円〜／運用 月2万円〜"),
    ("B", "見つけてもらう", "新しいお客さま10人に、知ったきっかけを聞く", "SEO記事・公式LINE・Web広告", "月5万円〜（Web広告は広告費の20%〜）"),
    ("E", "AIで手間を減らす", "1週間の仕事を書き出し、くり返しに印をつける", "AI活用・業務変革支援（AX）", "個別お見積り"),
    ("F", "数字を見て続ける", "来月の「数字を見る時間」を予定に入れる", "FDM（伴走型マーケティング）", "個別お見積り"),
]
rows = "".join(f'<div class="hr"><i>{k}</i><b>{t}</b><span>{s}</span><strong>{h}<small>{p}</small></strong></div>' for k, t, s, h, p in HELP)
pages.append(f'''<section class="pg">
{head("FIRST STEP")}
<h2>章ごとの<em>最初の一歩</em>と、お手伝いできること。</h2>
<div class="help"><div class="hr hh"><i></i><b>少なかった章</b><span>今週、自社でできること</span><strong>一緒に進めたいとき</strong></div>{rows}</div>
<p class="note" style="margin-top:10px">料金は税抜、2026年12月時点です。広告費などの実費は別にかかります。</p>
{foot(11)}
</section>''')

pages.append(last_page("印の少ない章から、<br>一緒に進めませんか。", "チェックの結果をそのままお聞かせください。何から始めるとよいかをお伝えします。"))

CSS2 = """
.help{margin-top:16px;display:grid;gap:7px}
.hr{display:grid;grid-template-columns:44px 220px 1fr 380px;gap:0 18px;align-items:center;background:#fff;border-radius:14px;padding:0 24px;height:58px}
.hr i{font-style:normal;font-family:"Barlow";font-weight:700;font-size:34px;color:#DC3F32}
.hr b{font-size:17px;font-weight:800;color:#2B323D}
.hr span{font-size:15.5px;font-weight:500}
.hr strong{font-size:16px;font-weight:800;color:#2B323D;border-left:2px solid #e3e4db;padding-left:22px;line-height:1.45}
.hr strong small{display:block;font-size:13.5px;color:#DC3F32;font-weight:700}
.hh{background:none;height:26px}.hh b,.hh span,.hh strong{font-size:14px;font-weight:700;color:#6d7480;border:0}
"""
build("growth-checklist", DOC_TITLE[0], pages, CSS2)
