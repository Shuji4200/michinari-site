# 無料資料「マーケ担当がいない会社の 最初の3か月ガイド」の原稿と見た目。
# python3 tools/docs/build_marketing_3months.py → tools/docs/marketing-3months.html
# PDF と見本画像は node tools/docs/render_doc.js marketing-3months
from doc_base import *

DOC_TITLE[0] = "マーケ担当がいない会社の 最初の3か月ガイド"

X = """
.steps>div{min-height:300px}.steps p{font-size:17px}
.tl{display:grid;grid-template-columns:repeat(3,1fr);gap:20px;margin-top:40px}
.tl>div{background:#fff;border-radius:22px;padding:30px 28px;position:relative}
.tl>div:nth-child(2){background:#2B323D;color:#fff}
.tl .m{font-family:"Barlow";font-weight:700;font-size:15px;letter-spacing:.16em;color:#DC3F32}
.tl b{display:block;font-size:28px;font-weight:900;margin:6px 0 4px}
.tl .w{font-size:14px;color:#6d7480;font-weight:700}
.tl>div:nth-child(2) .w{color:#c9ccd2}
.tl ul{list-style:none;margin-top:16px}
.tl li{font-size:15px;line-height:1.7;padding:7px 0 7px 22px;position:relative;border-top:1px solid #e3e4dc}
.tl>div:nth-child(2) li{border-color:#444b57}
.tl li::before{content:"";position:absolute;left:2px;top:15px;width:9px;height:9px;border-radius:50%;background:#DC3F32}
.calc{display:flex;align-items:stretch;gap:10px;margin-top:34px}
.calc>div{flex:1;background:#fff;border-radius:18px;padding:22px 18px;text-align:center}
.calc>div.r{background:#DC3F32;color:#fff}
.calc small{display:block;font-size:13px;font-weight:700;color:#6d7480}
.calc .r small{color:#ffe1dd}
.calc b{display:block;font-family:"Barlow";font-size:36px;font-weight:700;margin-top:6px;color:#2B323D}
.calc .r b{color:#fff}
.calc b span{font-family:"Noto Sans JP";font-size:16px;margin-left:3px}
.calc i{align-self:center;font-style:normal;font-family:"Barlow";font-weight:700;font-size:26px;color:#DC3F32}
.calc em{display:block;font-style:normal;font-size:12.5px;margin-top:6px;color:#6d7480;line-height:1.5}
.calc .r em{color:#ffe1dd}
.memo{margin-top:22px;background:#2B323D;color:#fff;border-radius:16px;padding:18px 26px;font-size:15.5px;line-height:1.8}
.memo b{color:#F08A7E}
.tb{width:100%;border-collapse:separate;border-spacing:0 8px;margin-top:22px}
.tb th,.tb td{background:#fff;padding:13px 18px;font-size:15px;text-align:left;line-height:1.6}
.tb th{font-weight:800;color:#2B323D;white-space:nowrap}
.tb thead th{background:#2B323D;color:#fff;font-size:13px;letter-spacing:.08em;padding:10px 18px}
.tb tr>*:first-child{border-radius:12px 0 0 12px}.tb tr>*:last-child{border-radius:0 12px 12px 0}
.tb td.c{text-align:center;font-family:"Barlow";font-weight:700;color:#DC3F32;font-size:18px}
.rules{display:grid;grid-template-columns:repeat(2,1fr);gap:16px;margin-top:34px}
.rules>div{background:#fff;border-radius:18px;padding:24px 26px;display:grid;grid-template-columns:56px 1fr;gap:4px 16px;align-items:start}
.rules .n{grid-row:1/3;font-family:"Barlow";font-weight:700;font-size:42px;line-height:1;color:#DC3F32}
.rules b{font-size:19px;font-weight:800;color:#2B323D}
.rules p{font-size:14.5px;line-height:1.75}
.agenda{display:grid;grid-template-columns:1.1fr 1fr;gap:22px;margin-top:34px}
.agenda>div{background:#fff;border-radius:22px;padding:28px 30px}
.agenda>div:last-child{background:#2B323D;color:#fff}
.agenda h3{font-size:20px;font-weight:900;margin-bottom:12px}
.agenda h3 small{font-family:"Barlow";font-weight:600;letter-spacing:.14em;color:#DC3F32;font-size:13px;display:block}
.agenda ol{list-style:none;counter-reset:a}
.agenda li{counter-increment:a;display:grid;grid-template-columns:34px 1fr 62px;gap:10px;align-items:center;padding:9px 0;border-top:1px solid #e3e4dc;font-size:15px}
.agenda>div:last-child li{border-color:#444b57}
.agenda li::before{content:counter(a,decimal-leading-zero);font-family:"Barlow";font-weight:700;color:#DC3F32}
.agenda li span{font-family:"Barlow";font-weight:700;font-size:14px;text-align:right;color:#6d7480}
.agenda>div:last-child li span{color:#c9ccd2}
.roles{display:grid;grid-template-columns:repeat(3,1fr);gap:18px;margin-top:34px}
.roles>div{background:#fff;border-radius:22px;padding:26px 26px}
.roles>div:nth-child(3){background:#2B323D;color:#fff}
.roles small{font-family:"Barlow";font-weight:600;letter-spacing:.16em;color:#DC3F32;font-size:13px}
.roles b{display:block;font-size:22px;font-weight:900;margin:4px 0 12px}
.roles ul{list-style:none}
.roles li{font-size:14.5px;line-height:1.7;padding:6px 0 6px 18px;position:relative;border-top:1px solid #e3e4dc}
.roles>div:nth-child(3) li{border-color:#444b57}
.roles li::before{content:"";position:absolute;left:0;top:14px;width:8px;height:2px;background:#DC3F32}
.qa{display:grid;gap:10px;margin-top:26px}
.qa>div{background:#fff;border-radius:14px;display:grid;grid-template-columns:330px 1fr;gap:20px;padding:16px 24px;align-items:center}
.qa b{font-size:16.5px;font-weight:800;color:#2B323D;position:relative;padding-left:30px}
.qa b::before{content:"×";position:absolute;left:0;top:-2px;font-family:"Barlow";font-size:22px;color:#DC3F32}
.qa p{font-size:14.5px;line-height:1.7}
"""

pages = []
pages.append(f'''<section class="pg cover">
{tri("right:-120px;bottom:-160px;width:560px;height:560px;transform:rotate(-24deg)")}
{tri("right:300px;bottom:-40px;width:180px;height:180px;transform:rotate(14deg)", "#a8271e")}
{tri("right:480px;bottom:120px;width:90px;height:90px;transform:rotate(30deg)", "#F08A7E")}
<div class="num">90</div>
<span class="tag">FREE GUIDE</span>
<h1><small>専任がいなくても、週2時間で回る形をつくる</small>マーケ担当がいない会社の<br>最初の3か月ガイド</h1>
<p class="sub">何から始めて、何をやらないか。3か月の順番と進め方をまとめました。</p>
<div class="chips"><span>1か月目 決める・計る</span><span>2か月目 1つ試す</span><span>3か月目 仕組みにする</span></div>
<img class="lg" src="../../images/logo-wordmark-white.webp" alt="MICHINARI">
</section>''')

pages.append(f'''<section class="pg">
{head("INTRODUCTION")}
<h2>はじめに決める、<em>3つの約束</em>。</h2>
<p class="lead">マーケティングの担当がいない会社がつまずくのは、知識が足りないからではありません。<br>やることが増えすぎて、続かないからです。</p>
<div class="steps">
<div><small>RULE 01</small><b>増やす前に、減らす</b><p>あれもこれも始めない。3か月で試すのは、1つの方法だけにします。</p></div>
<div><small>RULE 02</small><b>数字を先に決める</b><p>「頑張る」ではなく「月に何件」。目標が数字なら、足りない分が見えます。</p></div>
<div><small>RULE 03</small><b>社内に残す</b><p>やり方と記録を残し、担当が変わっても続く形にします。</p></div>
</div>
{tri("right:-60px;bottom:-70px;width:200px;height:200px;transform:rotate(-20deg)")}
{foot(2)}
</section>''')

pages.append(f'''<section class="pg">
{head("ROADMAP")}
<h2>3か月の<em>全体の地図</em>。</h2>
<p class="lead">1か月目で土台をつくり、2か月目で1つ試し、3か月目で回る形にします。</p>
<div class="tl">
<div><span class="m">MONTH 1</span><b>決める・計る</b><span class="w">1〜4週目</span><ul><li>売上の目標から、必要な問い合わせ数を出す</li><li>今の数字を5つだけ計る</li><li>やらないことを決める</li></ul></div>
<div><span class="m">MONTH 2</span><b>1つ試す</b><span class="w">5〜8週目</span><ul><li>試す方法を1つに絞る</li><li>4週間、毎週同じ曜日に記録する</li><li>変えるのは1回に1か所だけ</li></ul></div>
<div><span class="m">MONTH 3</span><b>仕組みにする</b><span class="w">9〜12週目</span><ul><li>週30分の定例をつくる</li><li>社内・外注・AIの役割を分ける</li><li>次の3か月の計画を立てる</li></ul></div>
</div>
{foot(3)}
</section>''')

pages.append(f'''<section class="pg">
{head("MONTH 1 ／ WEEK 1–2")}
<h2>売上の目標を、<em>問い合わせの数</em>に直す。</h2>
<p class="lead">ゴールから逆算すると、毎月いくつの問い合わせが必要かが分かります。</p>
<div class="calc">
<div><small>売上の目標（月）</small><b>300<span>万円</span></b><em>今期いくら<br>上乗せしたいか</em></div><i>÷</i>
<div><small>1件の平均単価</small><b>50<span>万円</span></b><em>受注1件あたりの<br>売上</em></div><i>=</i>
<div><small>必要な受注</small><b>6<span>件</span></b><em>成約率 30% なら</em></div><i>→</i>
<div><small>必要な商談</small><b>20<span>件</span></b><em>商談になる割合<br>50% なら</em></div><i>→</i>
<div class="r"><small>必要な問い合わせ</small><b>40<span>件</span></b><em>これが毎月の目標</em></div>
</div>
<p class="memo"><b>数字は例です。</b>自社の単価と割合を入れてください。割合が分からなければ、まずは仮の数字で計算し、1か月目の後半で計って直します。</p>
{foot(4)}
</section>''')

pages.append(f'''<section class="pg">
{head("MONTH 1 ／ WEEK 3–4")}
<h2>今を<em>5つの数字</em>で計る。</h2>
<p class="lead">最初から細かく計る必要はありません。毎月この5つだけ、同じ表に書き残します。</p>
<table class="tb"><thead><tr><th>数字</th><th>どこで分かるか</th><th>見るときのポイント</th></tr></thead><tbody>
<tr><th>① ホームページの訪問数</th><td>Googleアナリティクス</td><td>月ごとの増減を見る。1日単位では見ない</td></tr>
<tr><th>② 問い合わせの数</th><td>フォームの通知メール・電話・LINE</td><td>どこから来たか（検索・紹介・SNSなど）も一緒に残す</td></tr>
<tr><th>③ 商談の数</th><td>カレンダー・営業の記録</td><td>問い合わせのうち、何割が商談になったか</td></tr>
<tr><th>④ 受注の数</th><td>見積書・請求書</td><td>商談のうち、何割が受注になったか</td></tr>
<tr><th>⑤ 1件の平均単価</th><td>請求書の合計 ÷ 件数</td><td>3か月の平均で見る</td></tr>
</tbody></table>
{foot(5)}
</section>''')

pages.append(f'''<section class="pg">
{head("MONTH 2 ／ WEEK 5")}
<h2>試す方法を、<em>1つだけ</em>選ぶ。</h2>
<p class="lead">今の数字で、いちばん足りないところに効く方法を選びます。迷ったら「早く・安く試せるもの」から。</p>
<table class="tb"><thead><tr><th>方法</th><th>こんなときに</th><th>早さ</th><th>費用</th><th>続けやすさ</th></tr></thead><tbody>
<tr><th>ホームページを直す</th><td>訪問はあるのに、問い合わせが少ない</td><td class="c">◎</td><td class="c">○</td><td class="c">◎</td></tr>
<tr><th>Web広告</th><td>とにかく早く、問い合わせの数を増やしたい</td><td class="c">◎</td><td class="c">△</td><td class="c">○</td></tr>
<tr><th>SEO記事</th><td>時間をかけて、広告費に頼らない集客をつくりたい</td><td class="c">△</td><td class="c">○</td><td class="c">○</td></tr>
<tr><th>紹介・LINE</th><td>今のお客さまとの関係が強く、紹介が生まれやすい</td><td class="c">○</td><td class="c">◎</td><td class="c">◎</td></tr>
</tbody></table>
{foot(6)}
</section>''')

pages.append(f'''<section class="pg">
{head("MONTH 2 ／ WEEK 5–8")}
<h2>4週間、<em>同じルール</em>で試す。</h2>
<p class="lead">試し方を決めておくと、うまくいってもいかなくても、次に何をすればよいかが分かります。</p>
<div class="rules">
<div><span class="n">01</span><b>期間は4週間と決める</b><p>1週目で判断しない。4週間は同じやり方を続けます。</p></div>
<div><span class="n">02</span><b>変えるのは1か所だけ</b><p>同時にいくつも変えると、何が効いたか分からなくなります。</p></div>
<div><span class="n">03</span><b>毎週同じ曜日に記録する</b><p>5つの数字を、同じ表に書くだけ。10分で終わります。</p></div>
<div><span class="n">04</span><b>結果を3つに分ける</b><p>続ける・直して続ける・やめる。やめるのも立派な結果です。</p></div>
</div>
{foot(7)}
</section>''')

pages.append(f'''<section class="pg">
{head("MONTH 3 ／ WEEK 9–12")}
<h2>週30分の<em>定例</em>で、回る形にする。</h2>
<p class="lead">担当がいなくても、決まった時間に決まったことを話すだけで、マーケティングは続きます。</p>
<div class="agenda">
<div><h3><small>WEEKLY</small>毎週の定例（30分）</h3><ol><li>先週の5つの数字を見る<span>5分</span></li><li>うまくいったこと・いかなかったこと<span>10分</span></li><li>今週やることを3つまで決める<span>10分</span></li><li>誰が・いつまでに、を決める<span>5分</span></li></ol></div>
<div><h3><small>MONTHLY</small>毎月の振り返り（60分）</h3><ol><li>目標の問い合わせ数と比べる<span>15分</span></li><li>試している方法を続けるか決める<span>20分</span></li><li>来月の予算と時間を決める<span>15分</span></li><li>記録を残して共有する<span>10分</span></li></ol></div>
</div>
{foot(8)}
</section>''')

pages.append(f'''<section class="pg">
{head("ROLES")}
<h2>社内・外注・AIで、<em>役割を分ける</em>。</h2>
<p class="lead">全部を社内でやろうとしないこと。決めることは社内、手を動かすことは外とAIに。</p>
<div class="roles">
<div><small>INHOUSE</small><b>社内でやること</b><ul><li>目標と予算を決める</li><li>お客さまの声を集める</li><li>商談と受注</li><li>続けるか・やめるかの判断</li></ul></div>
<div><small>PARTNER</small><b>外に頼むこと</b><ul><li>ホームページの設計と制作</li><li>広告の設定と運用</li><li>数字の読み方と改善の提案</li><li>社内に残す手順づくり</li></ul></div>
<div><small>AI</small><b>AIに任せること</b><ul><li>記事や投稿の下書き</li><li>議事録と記録のまとめ</li><li>問い合わせへの返信の下書き</li><li>数字の集計と表づくり</li></ul></div>
</div>
{foot(9)}
</section>''')

QA = [("いきなり全部のSNSを始める", "続かずに止まるのがいちばんもったいない。1つに絞って、4週間続けます。"),
      ("目標を「認知を広げる」にする", "数字にできない目標は、うまくいったか判断できません。問い合わせの数で決めます。"),
      ("1週間で結果を判断する", "数字はぶれます。最低でも4週間は同じやり方で見ます。"),
      ("ホームページを直さずに広告を出す", "受け皿が整っていないと、広告費が問い合わせにつながりません。"),
      ("外注に丸投げする", "目標と判断は社内に残します。外注は手を動かす役割として使います。")]
qa = "".join(f'<div><b>{a}</b><p>{b}</p></div>' for a, b in QA)
pages.append(f'''<section class="pg">
{head("PITFALLS")}
<h2>よくある<em>つまずき</em>5つ。</h2>
<div class="qa">{qa}</div>
{foot(10)}
</section>''')

CK = ["売上の目標から、毎月の問い合わせ数を出した", "5つの数字を、毎月同じ表に記録している", "試す方法を1つに絞り、4週間続けた",
      "続ける・直す・やめるを、数字で決めた", "週30分の定例が、予定に入っている", "社内・外注・AIの役割が決まっている",
      "やり方と記録が、社内に残っている", "次の3か月の目標と方法が決まっている"]
ck = "".join(f'<li><span class="bx"></span><span class="n">{i+1:02d}</span><div><b>{t}</b></div></li>' for i, t in enumerate(CK))
pages.append(f'''<section class="pg ch">
<div class="top"><div class="k">✓</div><div><div class="e">CHECK ／ 3か月後</div><h2>3か月後の、<em>できたことチェック</em>。</h2><p>6つ以上できていれば、マーケティングが社内で回り始めています。</p></div></div>
<ol class="ck" style="grid-template-columns:1fr 1fr">{ck}</ol>
{foot(11)}
</section>''')

pages.append(last_page("3か月の計画づくりから、<br>MICHINARIがご一緒します。", "マーケティングの担当がいなくても、売上の目標から逆算して、何を・どの順番で進めるかを一緒に決めます。"))

X += """
.tl li{font-size:17px;padding:10px 0 10px 22px}.tl li::before{top:19px}.tl>div{padding:34px 30px 30px}
.tb th,.tb td{font-size:16.5px;padding:16px 20px}
.rules>div{padding:30px 30px}.rules b{font-size:21px}.rules p{font-size:16px}
.agenda li{font-size:17px;padding:13px 0}.agenda h3{font-size:22px}
.roles li{font-size:16.5px;padding:9px 0 9px 18px}.roles li::before{top:20px}.roles b{font-size:24px}
.qa>div{padding:20px 26px}.qa b{font-size:18px}.qa p{font-size:16px}
.calc{margin-top:44px}.calc>div{padding:30px 18px}.calc b{font-size:42px}.calc small{font-size:14px}.calc em{font-size:13.5px}.memo{margin-top:30px;font-size:17px}
"""

build("marketing-3months", "マーケ担当がいない会社の 最初の3か月ガイド", pages, X)
