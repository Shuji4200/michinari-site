# 無料資料「海外企業の日本進出支援 サービス資料」の原稿と見た目。
# python3 tools/docs/build_japan_entry_guide.py → tools/docs/japan-entry-guide.html
# PDF と見本画像は node tools/docs/render_doc.js japan-entry-guide
# 中身は tools/build_v5.py の SV["global"] と、競合調査（UDX・JHR・YKBridge など、2026-12-24）の型にそろえる。料金はお見積り（本人未決定）。
from doc_base import *

DOC_TITLE[0] = "海外企業の日本進出支援 サービス資料"

X = """
.cover h1{font-size:56px}
.g3{display:grid;grid-template-columns:repeat(3,1fr);gap:22px;margin-top:34px}
.g2{display:grid;grid-template-columns:1fr 1fr;gap:18px;margin-top:30px}
.k{background:#fff;border-radius:22px;padding:28px 28px}
.k small{font-family:"Barlow";font-weight:700;letter-spacing:.14em;color:#DC3F32;font-size:15px}
.k b{display:block;font-size:23px;font-weight:900;color:#2B323D;margin:8px 0 10px;line-height:1.45}
.k p,.k li{font-size:16px;line-height:1.8}.k ul{list-style:none;margin-top:8px}
.k li{border-top:1px solid #e3e4dc;padding:7px 0}
.k.dk{background:#2B323D;color:#fff}.k.dk b{color:#fff}.k.dk small{color:#F08A7E}.k.dk li{border-color:#444b57}
.k p.big{font-family:"Barlow";font-weight:700;font-size:66px;line-height:1;color:#DC3F32}.k p.big small{font-size:30px;color:#DC3F32;letter-spacing:0}
.src{position:absolute;left:80px;right:80px;bottom:58px;font-size:12px;color:#6d7480;line-height:1.6}
.sum{display:grid;gap:11px;margin-top:26px}
.sum>div{background:#fff;border-radius:18px;padding:14px 30px;display:grid;grid-template-columns:200px 1fr;gap:24px;align-items:center}
.sum b{font-size:20px;font-weight:900;color:#DC3F32}.sum p{font-size:18px;line-height:1.65;font-weight:500}
.st{display:grid;grid-template-columns:repeat(5,1fr);gap:12px;margin-top:34px}
.st>div{background:#fff;border-radius:18px;padding:22px 18px;position:relative;min-height:300px}
.st>div:nth-child(2){background:#2B323D;color:#fff}
.st .n{font-family:"Barlow";font-weight:700;font-size:40px;color:#DC3F32;line-height:1}
.st b{display:block;font-size:19px;font-weight:900;margin:10px 0 8px;line-height:1.45}
.st p{font-size:14.5px;line-height:1.75}
.st small{display:block;margin-top:10px;font-size:13px;font-weight:800;color:#6d7480}.st>div:nth-child(2) small{color:#c9ccd2}
.wk{display:grid;gap:10px;margin-top:26px}
.wk>div{display:grid;grid-template-columns:150px 1fr 300px;gap:20px;align-items:center;background:#fff;border-radius:16px;padding:16px 26px}
.wk .w{font-family:"Barlow";font-weight:700;font-size:20px;color:#DC3F32;letter-spacing:.06em}
.wk b{font-size:18px;font-weight:900;color:#2B323D;display:block}.wk p{font-size:15px;line-height:1.7}
.wk .o{font-size:14px;font-weight:700;color:#3a414c;border-left:3px solid #DC3F32;padding-left:14px;line-height:1.6}
.wk>div.last{background:#2B323D;color:#fff}.wk>div.last b{color:#fff}.wk>div.last .o{color:#fff}
.tb{width:100%;border-collapse:collapse;margin-top:26px;background:#fff;border-radius:18px;overflow:hidden}
.tb th,.tb td{padding:13px 20px;font-size:16px;text-align:left;border-bottom:1px solid #e3e4dc;line-height:1.55;vertical-align:top}
.tb thead th{background:#2B323D;color:#fff;font-size:16px}.tb thead th.me{background:#DC3F32}
.tb tbody th{font-weight:800;color:#2B323D;width:200px}.tb td.me{background:#fdf0ee;font-weight:800}
.pr{display:grid;grid-template-columns:repeat(3,1fr);gap:18px;margin-top:26px}
.pr>div{background:#fff;border-radius:20px;padding:24px 24px}
.pr>div.pop{background:#2B323D;color:#fff}
.pr .n{font-size:18px;font-weight:900;color:#DC3F32}.pr .y{font-size:26px;font-weight:900;color:#2B323D;margin-top:6px}
.pr .pop .y{color:#fff}.pr .m{font-size:14.5px;font-weight:800;margin:6px 0 10px;color:#6d7480}.pr .pop .m{color:#c9ccd2}
.pr ul{list-style:none}.pr li{font-size:15px;line-height:1.55;border-top:1px solid #e3e4dc;padding:7px 0}.pr .pop li{border-color:#444b57}
.nn{list-style:none;margin-top:16px}.nn li{font-size:14px;line-height:1.75;color:#3a414c;padding-left:16px;position:relative}.nn li::before{content:"・";position:absolute;left:0}
.qa{display:grid;grid-template-columns:1fr 1fr;gap:14px;margin-top:26px}
.qa div{background:#fff;border-radius:18px;padding:20px 26px}.qa b{display:block;font-size:18px;font-weight:900;color:#2B323D;line-height:1.5;margin-bottom:6px}
.qa p{font-size:15.5px;line-height:1.75}
.note{margin-top:18px;font-size:15px;color:#3a414c;line-height:1.8}
.flowr{display:flex;align-items:stretch;gap:10px;margin-top:30px}
.flowr>div{flex:1;background:#fff;border-radius:18px;padding:22px 20px}
.flowr>i{align-self:center;border-left:18px solid #DC3F32;border-top:12px solid transparent;border-bottom:12px solid transparent}
.flowr small{font-family:"Barlow";font-weight:700;letter-spacing:.12em;color:#DC3F32;font-size:13px}
.flowr b{display:block;font-size:20px;font-weight:900;color:#2B323D;margin:6px 0 8px}.flowr p{font-size:14.5px;line-height:1.75}
.flowr>div.dk{background:#2B323D;color:#fff}.flowr>div.dk b{color:#fff}.flowr>div.dk small{color:#F08A7E}
"""
P = []
def pg(label, h2, inner):
    n = len(P) + 1
    P.append(f'<section class="pg">\n{head(label)}\n<h2>{h2}</h2>\n{inner}\n{foot(n)}\n</section>')
def tb(headrow, rows, me=None):
    me = me if me is not None else len(headrow) - 1
    h = "".join(f"<th{' class=me' if i == me else ''}>{x}</th>" for i, x in enumerate(headrow))
    b = "".join("<tr><th>" + r[0] + "</th>" + "".join(f"<td{' class=me' if i + 1 == me else ''}>{c}</td>" for i, c in enumerate(r[1:])) + "</tr>" for r in rows)
    return f'<table class="tb"><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table>'

P.append(f'''<section class="pg cover">
{tri("right:-120px;bottom:-160px;width:560px;height:560px;transform:rotate(-24deg)")}
{tri("right:300px;bottom:-40px;width:180px;height:180px;transform:rotate(14deg)", "#a8271e")}
{tri("right:480px;bottom:120px;width:90px;height:90px;transform:rotate(30deg)", "#F08A7E")}
<div class="num">JAPAN</div>
<span class="tag">SERVICE GUIDE</span>
<h1><small>会社をつくる前に、日本で売れるかを確かめる</small>海外企業の<br>日本進出支援 サービス資料</h1>
<p class="sub">6週間のテストから、協力先探し・設立の段取り・日本での集客まで。英語で相談、日本語で実行。</p>
<div class="chips"><span>6週間のテスト</span><span>協力先探し</span><span>設立の段取り</span><span>日本での集客</span></div>
<img class="lg" src="../../images/logo-wordmark-white.webp" alt="MICHINARI">
</section>''')

pg("SUMMARY", "1分でわかる、<em>日本進出支援</em>。", '''<div class="sum">
<div><b>だれ向けか</b><p>日本で売りたい、日本の会社と組みたいと考えている海外の企業</p></div>
<div><b>最初にすること</b><p>会社や人に投資する前に、6週間、日本で小さく試して反応を確かめる</p></div>
<div><b>そのあと</b><p>日本の販売先・協力先を探し、会社設立の段取りを進め、日本での集客を続ける</p></div>
<div><b>だれが進めるか</b><p>同じ担当が、テストから集客まで続けて受け持つ（FDM：現場に入るマーケター）</p></div>
<div><b>設立の書類</b><p>登記・ビザ・税務の書類は、提携する司法書士・行政書士・税理士が担当</p></div>
<div><b>言葉</b><p>ご相談とご報告は英語でも日本語でも。日本の会社とのやり取りは日本語で行います</p></div>
</div>''')

pg("MARKET", "日本で事業を広げたい会社は、<em>半分を超えます</em>。", '''<p class="lead">日本にある外資系企業への調査では、半分以上が日本の事業を強化・拡大すると答えています。困りごとの上位は「言葉」と「人」です。</p>
<div class="g3">
<div class="k"><small>EXPAND</small><p class="big">56.9<small>%</small></p><b>日本の事業を強化・拡大</b><p>今後1〜2年の日本での事業の方針</p></div>
<div class="k"><small>LANGUAGE</small><p class="big">40.3<small>%</small></p><b>言葉・やり取りの壁</b><p>日本でのビジネスで困っていること</p></div>
<div class="k dk"><small>PEOPLE</small><p class="big" style="color:#F08A7E">38.4<small style="color:#F08A7E">%</small></p><b>人手不足・採用の難しさ</b><p>日本でのビジネスで困っていること</p></div>
</div>
<p class="src">出典：日本貿易振興機構（JETRO）「外資系企業ビジネス実態アンケート」（2025年9〜10月、回答1,520社）。すでに日本に拠点がある会社への調査で、これから進出する会社の数字ではありません。</p>''')

pg("PROBLEM", "日本進出でつまずくのは、<em>言葉・人・売り先</em>。", '''<div class="g3">
<div class="k"><small>01 ／ LANGUAGE</small><b>日本語で伝わらない</b><p>翻訳したページや広告では、日本のお客さまに響きません。問い合わせへの返信も日本語で必要です。</p></div>
<div class="k"><small>02 ／ PEOPLE</small><b>任せられる人がいない</b><p>日本のマーケティング担当を雇うには時間とお金がかかります。売れるか分からない段階では決めにくいものです。</p></div>
<div class="k dk"><small>03 ／ PARTNERS</small><b>売り先・協力先がない</b><p>日本の会社とのつながりがなく、販売先や代理店、協力してくれる会社をどう探せばよいか分かりません。</p></div>
</div>
<p class="note">同じ調査では、日本企業と組む目的の1位が「国内での共同マーケティング・販路開拓」（48.5%）でした。紹介とマーケティングは、セットで求められています。</p>''')

pg("APPROACH", "先に試して、<em>同じ担当が最後まで</em>。", '''<p class="lead">お試しだけ、紹介だけで終わらせず、テストをした担当がそのまま日本での仕事を続けます。</p>
<div class="st">
<div><p class="n">01</p><b>6週間で試す</b><p>日本語のページ・広告・LINEで、日本のお客さまの反応を確かめます。</p><small>JAPAN TEST</small></div>
<div><p class="n">02</p><b>続けるかを決める</b><p>数字と聞き取りの結果をご報告し、進む・直す・やめるを一緒に決めます。</p><small>REVIEW</small></div>
<div><p class="n">03</p><b>協力先を探す</b><p>販売先・代理店・協力してくれる日本の会社の候補を探し、打診と面談を進めます。</p><small>PARTNER SEARCH</small></div>
<div><p class="n">04</p><b>設立の段取り</b><p>会社をつくる場合は、提携する専門家と一緒に段取りを進めます。</p><small>SETUP</small></div>
<div><p class="n">05</p><b>日本で集客を続ける</b><p>日本のマーケティング担当として月ごとに入り、いずれ日本の担当者に引き継ぎます。</p><small>FDM</small></div>
</div>''')

pg("JAPAN TEST", "最初の<em>6週間</em>で、すること。", '''<div class="wk">
<div><span class="w">WEEK 1–2</span><div><b>市場と競合を確かめ、日本語のページをつくる</b><p>日本で似た商品を売っている会社、価格、お客さまの言葉を調べ、日本向けの1枚のページを用意します。</p></div><span class="o">日本向けのページ1枚と、競合の一覧</span></div>
<div><span class="w">WEEK 3–4</span><div><b>広告とLINEで、反応を見る</b><p>少ない広告費で日本のお客さまに届け、問い合わせや登録の数を見ます。あわせて想定するお客さまに話を聞きます。</p></div><span class="o">反応の数字と、聞き取りのメモ</span></div>
<div><span class="w">WEEK 5</span><div><b>協力先の候補に声をかける</b><p>販売先や代理店になりそうな日本の会社を挙げ、何社かに打診します。</p></div><span class="o">協力先の候補リスト</span></div>
<div class="last"><span class="w">WEEK 6</span><div><b>結果をご報告し、次を決める</b><p>数字・聞き取り・打診の結果をまとめ、進む・直す・やめるを一緒に決めます。</p></div><span class="o">報告書と、次の3か月の計画</span></div>
</div>
<p class="note">広告費は別にかかります。商品や業界によって、期間と中身を調整します。</p>''')

pg("PARTNER SEARCH", "日本の<em>協力先</em>を、手を動かして探す。", '''<div class="flowr">
<div><small>LIST</small><b>候補を挙げる</b><p>業界・地域・規模から、組めそうな日本の会社を一覧にします。</p></div><i></i>
<div><small>APPROACH</small><b>日本語で打診する</b><p>相手に合わせた日本語の案内をつくり、連絡します。</p></div><i></i>
<div><small>MEETING</small><b>面談に同席する</b><p>打ち合わせの調整と、通訳を兼ねた同席をします。</p></div><i></i>
<div class="dk"><small>FOLLOW</small><b>始めたあとも続ける</b><p>組んだあとの共同の集客まで、同じ担当が進めます。</p></div>
</div>
<p class="note">JETROや自治体の無料のマッチングも、使えるものは一緒に使います。日本の会社をご紹介した際に、紹介料をいただく・お支払いすることはありません。</p>''')

pg("SETUP", "会社の設立は、<em>専門家と役割を分けて</em>。", tb(["こと", "提携する専門家", "MICHINARI"],
    [["会社の登記", "司法書士が書類をつくり、申請します", "段取りと日程の管理、必要なものの整理"],
     ["在留資格（ビザ）", "行政書士が書類をつくり、申請します", "専門家へのつなぎと、進み具合の確認"],
     ["税務・会計", "税理士が届出と記帳を受け持ちます", "日本での事業の数字の見方のご説明"],
     ["事務所・口座", "それぞれの会社とのお手続き", "候補の整理と、日本語でのやり取りのお手伝い"]], me=2)
    + '<p class="note">登記やビザの書類はMICHINARIでは作りません。専門家への費用は、専門家に直接お支払いいただきます。</p>')

pg("MARKETING", "日本のお客さまに、<em>日本のやり方で</em>届ける。", tb(["手段", "日本での使われ方", "MICHINARIがすること"],
    [["公式LINE", "日本で多くの人が毎日使う連絡手段。お店や会社とのやり取りにも使われる", "友だち集め、配信、問い合わせの受け口づくり"],
     ["Web広告", "Google・Yahoo!・Instagram・LINEなど、相手によって使い分ける", "少ない費用で試し、効いたものに広げる"],
     ["ホームページ・LP", "日本では会社の信頼を確かめるために、まずホームページを見る人が多い", "日本語のページづくりと、問い合わせまでの流れ"],
     ["SNS・ショート動画", "Instagram・TikTok・Xなどで、商品を知ってもらう", "日本向けの企画と、反応の確認"]], me=-1)
    + '<p class="note">日本向けの中身は、翻訳ではなく、日本のお客さまの言葉で書き直します。</p>')

pg("TEAM", "窓口は、<em>お互いに1人ずつ</em>。", '''<div class="g3">
<div class="k"><small>YOUR TEAM</small><b>決める方</b><p>本社の責任者の方。報告を受け、進める・やめるを決めます。</p><ul><li>月1回のオンライン会議（英語可）</li></ul></div>
<div class="k"><small>YOUR TEAM</small><b>日本の担当の方</b><p>日本法人や代理店の方がいれば、その方と一緒に進め、最後に引き継ぎます。</p><ul><li>まだいない場合は、MICHINARIが代わりを受け持ちます</li></ul></div>
<div class="k dk"><small>MICHINARI</small><b>日本のマーケティング担当</b><p>テストから集客、協力先とのやり取りまでを受け持ちます。</p><ul><li>設立の書類は提携する専門家が担当</li></ul></div>
</div>''')

pg("DIFFERENCE", "ほかの進め方との<em>ちがい</em>。", tb(["", "設立が中心の会社", "マーケティングの代理店", "MICHINARI"],
    [["会社をつくる前に試す", "ふつうは設立から", "ページや広告は作る", "6週間のテストから始める"],
     ["日本の協力先探し", "紹介があることも", "ふつうは対象外", "打診・面談・その後の集客まで"],
     ["会社の設立", "書類まで受ける", "対象外", "専門家と役割を分けて段取り"],
     ["日本での集客", "助言が中心", "作業を受ける", "同じ担当が続け、引き継ぐ"]])
    + '<p class="note">ほかの会社の内容は、2026年12月時点の公開情報をもとにした一般的な傾向です。</p>')

pg("PRICE", "料金は、<em>内容に合わせてお見積り</em>。", '''<div class="pr">
<div><p class="n">Japan Test</p><p class="y">お見積り</p><p class="m">6週間</p><ul><li>市場・競合の確認</li><li>日本向けのページ1枚</li><li>広告・LINEでの反応の確認</li><li>聞き取りと協力先の打診</li><li>結果の報告と次の計画</li></ul></div>
<div class="pop"><p class="n">日本のマーケティング担当</p><p class="y">お見積り</p><p class="m">月額・最低3か月</p><ul><li>日本での集客の計画と実行</li><li>公式LINE・広告・ページの改善</li><li>協力先とのやり取り</li><li>月1回のご報告（英語可）</li><li>日本の担当者への引き継ぎ</li></ul></div>
<div><p class="n">Partner Search</p><p class="y">お見積り</p><p class="m">1回ごと</p><ul><li>協力先の候補リスト</li><li>日本語での打診</li><li>面談の調整と同席</li><li>組んだあとの進め方の整理</li></ul></div>
</div>
<ul class="nn"><li>広告費、専門家（司法書士・行政書士・税理士）への費用、翻訳が必要な書類の費用は別です。</li><li>まずは無料のオンライン相談（英語・日本語）で、商品と今の状況を伺い、お見積りをお出しします。</li></ul>''')

QA = [("英語で相談できますか？", "はい。ご相談とご報告は英語でも日本語でもお受けします。日本の会社とのやり取りは日本語で行います。"),
      ("まだ日本に会社がなくても頼めますか？", "はい。会社をつくる前に試すことをおすすめしています。"),
      ("会社の設立の書類もつくってもらえますか？", "いいえ。登記やビザの書類は、提携する司法書士・行政書士がつくります。MICHINARIは段取りと進行を受け持ちます。"),
      ("日本の会社を紹介するだけでも頼めますか？", "はい。ただし紹介料はいただかず、打診や面談の調整などの作業として、お見積りします。"),
      ("どんな業界に向いていますか？", "会社向けの商品・サービス、日本の消費者向けの商品のどちらもご相談いただけます。"),
      ("日本の会社の方も相談できますか？", "はい。海外の会社と組みたい日本の会社の方からのご相談もお受けしています。")]
pg("FAQ", "よくあるご質問", '<div class="qa">' + "".join(f"<div><b>{q}</b><p>{a}</p></div>" for q, a in QA) + "</div>")
P.append(last_page("日本で試すところから、始めませんか。", "商品と今の状況を伺い、6週間のテストで何を確かめるかを一緒に決めます。英語でも日本語でもご相談いただけます。"))
build("japan-entry-guide", "海外企業の日本進出支援 サービス資料", P, X)
