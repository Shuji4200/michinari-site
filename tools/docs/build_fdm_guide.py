# 無料資料「FDM（現場に入るマーケター）サービス資料」の原稿と見た目。
# python3 tools/docs/build_fdm_guide.py → tools/docs/fdm-guide.html
# PDF と見本画像は node tools/docs/render_doc.js fdm-guide 。料金は tools/build_v5.py の FDM_PLANS とそろえる。
from doc_base import *

DOC_TITLE[0] = "FDM（現場に入るマーケター）サービス資料"

X = """
.cover h1{font-size:60px}
.g3{display:grid;grid-template-columns:repeat(3,1fr);gap:22px;margin-top:34px}
.k{background:#fff;border-radius:22px;padding:30px 28px}
.k small{font-family:"Barlow";font-weight:700;letter-spacing:.14em;color:#DC3F32;font-size:15px}
.k b{display:block;font-size:24px;font-weight:900;color:#2B323D;margin:8px 0 10px;line-height:1.45}
.k p,.k li{font-size:16.5px;line-height:1.8}.k ul{list-style:none;margin-top:10px}
.k li{border-top:1px solid #e3e4dc;padding:8px 0}
.k.dk{background:#2B323D;color:#fff}.k.dk b{color:#fff}.k.dk small{color:#F08A7E}.k.dk li{border-color:#444b57}
.src{position:absolute;left:80px;right:80px;bottom:58px;font-size:12px;color:#6d7480;line-height:1.6}
.sum{display:grid;gap:12px;margin-top:28px}
.sum>div{background:#fff;border-radius:18px;padding:15px 30px;display:grid;grid-template-columns:200px 1fr;gap:24px;align-items:center}
.sum b{font-size:21px;font-weight:900;color:#DC3F32}.sum p{font-size:18.5px;line-height:1.7;font-weight:500}
.k p.big{font-family:"Barlow";font-weight:700;font-size:70px;line-height:1;color:#DC3F32}.k p.big small{font-size:32px;color:#DC3F32;letter-spacing:0}
.im{margin:0 -6px}.im img{width:100%;height:auto;display:block}
.pg.f{padding:28px 60px;background:#F3F1EC}.pg.f .ft{left:80px;right:80px;bottom:22px}
.pg.f .im{width:1140px;margin:14px auto 0}
.tb{width:100%;border-collapse:collapse;margin-top:28px;background:#fff;border-radius:18px;overflow:hidden}
.tb th,.tb td{padding:14px 20px;font-size:17px;text-align:left;border-bottom:1px solid #e3e4dc;line-height:1.55}
.tb thead th{background:#2B323D;color:#fff;font-size:17px}.tb thead th.me{background:#DC3F32}
.ind{margin-top:22px}.ind th,.ind td{padding:11px 20px}
.tb tbody th{font-weight:800;color:#2B323D;width:190px}.tb.ind tbody th{width:250px}.tb td.me{background:#fdf0ee;font-weight:800}
.ba{display:grid;gap:14px;margin-top:28px}
.ba>div{display:grid;grid-template-columns:200px 1fr 34px 1fr;gap:18px;align-items:center}
.ba b{font-size:20px;font-weight:900;color:#2B323D}
.ba p{background:#fff;border-radius:16px;padding:20px 24px;font-size:16.5px;line-height:1.75;min-height:104px;display:flex;align-items:center}
.ba p.a{background:#2B323D;color:#fff}
.ba i{border-left:20px solid #DC3F32;border-top:13px solid transparent;border-bottom:13px solid transparent}
.ba .h{font-size:14px;font-weight:800;color:#6d7480}
.ckl{display:grid;grid-template-columns:1fr 1fr;gap:12px 18px;margin-top:26px}
.ckl div{background:#fff;border-radius:14px;padding:17px 22px 17px 58px;position:relative;font-size:17.5px;font-weight:700;line-height:1.55}
.ckl div::before{content:"";position:absolute;left:20px;top:20px;width:20px;height:20px;border:2.5px solid #2B323D;border-radius:5px}
.jd{display:grid;grid-template-columns:repeat(3,1fr);gap:16px;margin-top:20px}
.jd div{border-radius:16px;padding:18px 22px;background:#2B323D;color:#fff;font-size:15.5px;line-height:1.7}
.jd b{display:block;font-size:20px;font-weight:900;margin-bottom:4px}.jd div:first-child{background:#DC3F32}
.jd div:last-child{background:#d9dbd2;color:#2B323D}
.pr{display:grid;grid-template-columns:repeat(4,1fr);gap:16px;margin-top:24px}
.pr>div{background:#fff;border-radius:20px;padding:24px 22px}
.pr .n{font-size:17px;font-weight:900;color:#DC3F32}.pr .y{font-family:"Barlow";font-size:38px;font-weight:700;color:#2B323D;line-height:1.2;margin-top:4px;letter-spacing:0}
.pr .y small{font-size:16px;font-family:"Noto Sans JP"}.pr .x{font-size:13px;color:#6d7480}.pr .m{font-size:14.5px;font-weight:800;margin:8px 0 8px}
.pr ul{list-style:none}.pr li{font-size:15px;line-height:1.55;border-top:1px solid #e3e4dc;padding:7px 0}
.nn{list-style:none;margin-top:16px}.nn li{font-size:14px;line-height:1.75;color:#3a414c;padding-left:16px;position:relative}.nn li::before{content:"・";position:absolute;left:0}
.qa{display:grid;grid-template-columns:1fr 1fr;gap:14px;margin-top:26px}
.qa div{background:#fff;border-radius:18px;padding:22px 26px}.qa b{display:block;font-size:18px;font-weight:900;color:#2B323D;line-height:1.5;margin-bottom:6px}
.qa p{font-size:15.5px;line-height:1.75}
"""
P = []
def pg(label, h2, inner, n=0):
    n = len(P) + 1
    P.append(f'<section class="pg">\n{head(label)}\n<h2>{h2}</h2>\n{inner}\n{foot(n)}\n</section>')
def figpg(img, alt, n=0):
    n = len(P) + 1
    P.append(f'<section class="pg f"><div class="im"><img src="../../images/column/{img}.webp" alt="{alt}"></div>{foot(n)}</section>')

P.append(f'''<section class="pg cover">
{tri("right:-120px;bottom:-160px;width:560px;height:560px;transform:rotate(-24deg)")}
{tri("right:300px;bottom:-40px;width:180px;height:180px;transform:rotate(14deg)", "#a8271e")}
{tri("right:480px;bottom:120px;width:90px;height:90px;transform:rotate(30deg)", "#F08A7E")}
<div class="num">FDM</div>
<span class="tag">SERVICE GUIDE</span>
<h1><small>集客とAIの仕組みを、一緒につくって社内に渡す</small>FDM（現場に入る<br>マーケター）サービス資料</h1>
<p class="sub">マーケの担当がいない会社に。月5万円のオンライン支援から。</p>
<div class="chips"><span>FDMとは</span><span>最初の3か月</span><span>料金</span></div>
<img class="lg" src="../../images/logo-wordmark-white.webp" alt="MICHINARI">
</section>''')

pg("SUMMARY", "1分でわかる、<em>FDM</em>。", '''<div class="sum">
<div><b>FDMとは</b><p>会社の現場に入り、集客とAIの仕組みをつくって社内に渡すマーケター</p></div>
<div><b>向いている会社</b><p>マーケティングの担当がいない、または、ほかの仕事と兼任している会社</p></div>
<div><b>最初に直すこと</b><p>届いた問い合わせの返信、見積もり、その後の連絡</p></div>
<div><b>始め方</b><p>月5万円のオンライン支援から。必要になったら月15万円、月25万円へ</p></div>
<div><b>終わり方</b><p>担当の方だけで回せるようになったら、手順書と一緒に引き継ぎ</p></div>
<div><b>契約</b><p>1か月単位。最低契約期間も解約金もなし</p></div>
</div>''')

pg("BACKGROUND", "計画はあるのに、<em>進める人がいない</em>。", '''<p class="lead">従業員10〜299名の会社でマーケティングに関わる200人への調査では、次のような結果が出ています。</p>
<div class="g3">
<div class="k"><small>PEOPLE</small><p class="big">44<small>%</small></p><b>担当がいない・兼任</b><p>「特定の担当者はいない」20.0%と「他の業務と兼任」24.0%の合計</p></div>
<div class="k"><small>RESOURCE</small><p class="big">42<small>%</small></p><b>人手が足りない</b><p>マーケティングの課題として「人員・リソース不足」を挙げた人</p></div>
<div class="k dk"><small>OUTSOURCING</small><p class="big" style="color:#F08A7E">26<small style="color:#F08A7E">%</small></p><b>提案を実行できない</b><p>外注への不満として「現場で実行できる内容ではなかった」を挙げた割合</p></div>
</div>
<p class="src">出典：株式会社PLAN-B「中小企業のマーケティング体制と外注活用の実態調査 2026」（2026年4月7日公表、200人）。外注への不満は複数回答で、母数は公表資料に記載がありません。</p>''')

pg("WHAT IS FDM", "FDMは、<em>現場に入る</em>マーケター。", '''<p class="lead">IT企業で広がった「FDE（お客さまの現場に入るエンジニア）」の考え方を、マーケティングに当てはめた新しい呼び名です。<br>決まった定義はまだないため、MICHINARIでは、次の3つをそろえた支援をFDMと呼んでいます。</p>
<div class="g3">
<div class="k"><small>01 ／ JOIN</small><b>現場に入る</b><p>会議だけでなく、実際の仕事の流れを見ます。困りごとは、働いている方の横で見つかることが多いからです。</p></div>
<div class="k"><small>02 ／ BUILD</small><b>一緒につくる</b><p>計画を渡して終わりにせず、集客の改善と、AIを使った仕組みづくりを、担当の方と一緒に進めます。</p></div>
<div class="k dk"><small>03 ／ HAND OVER</small><b>社内に渡す</b><p>手順書とAIへの指示文を残します。支援が終わっても、社内で続けられる形を目指します。</p></div>
</div>''')
figpg("fdm-compare", "3つの頼み方のちがい", 5)

pg("OUR FDM", "MICHINARIのFDMの、<em>3つの特徴</em>。", '''<p class="lead">マーケティングの担当がいない会社に向けた支援です。</p>
<div class="g3">
<div class="k"><small>01 ／ START</small><b>問い合わせのあとから直す</b><p>広告を増やす前に、届いた問い合わせの返信、見積もり、その後の連絡を見ます。費用をかけずに試せて、取りこぼしが減るからです。</p></div>
<div class="k"><small>02 ／ GOAL</small><b>終わり方を先に決める</b><p>担当の方だけで1か月回せたか、など5つの条件を始める前に決めます。社内に渡すことがゴールです。</p></div>
<div class="k dk"><small>03 ／ PRICE</small><b>月5万円から広げる</b><p>料金と時間をすべて公開しています。必要になったときだけ、訪問のあるプランに広げられます。</p></div>
</div>
<p class="note">問い合わせ自体がまだ少ない場合は、ホームページや広告から先に直します。</p>''')
figpg("fdm-calc", "問い合わせのあとを直す計算例")

pg("WHAT WE DO", "お任せいただけること。", '''<div class="g3">
<div class="k"><small>MARKETING</small><b>集客を立て直す</b><ul><li>問い合わせの数を見えるようにする</li><li>ホームページ・広告・SNSの直す順番を決める</li><li>外注先への依頼内容を整理する</li><li>改善を試して、数字で確かめる</li></ul></div>
<div class="k"><small>AI &amp; WORKFLOW</small><b>AIで手間を減らす</b><ul><li>手間の多い仕事を書き出す</li><li>AIに任せる仕事を1つ選ぶ</li><li>ひな形とAIへの指示文をつくる</li><li>使いながら直す</li></ul></div>
<div class="k dk"><small>HANDOVER</small><b>社内に渡す</b><ul><li>だれでも使える手順書</li><li>AIへの指示文集</li><li>AIに入れてよい情報のルール</li><li>担当の方への説明会</li></ul></div>
</div>
<p class="note">ホームページ制作、広告の運用、記事や動画の制作は、別のプランを組み合わせます。基幹システムなど大きなシステムの開発は行っていません。</p>''')

pg("EXAMPLES", "現場でつくる<em>仕組みの例</em>。", '''<div class="ba">
<div><span></span><span class="h">よくある今のやり方</span><span></span><span class="h">仕組みを入れたあと</span></div>
<div><b>問い合わせへの返信</b><p>届くたびに、一から文章を考えて返信している</p><i></i><p class="a">種類ごとのひな形をもとにAIが下書き。人が確かめて送る</p></div>
<div><b>見積もり・提案書</b><p>過去の書類を探して、毎回つくり直している</p><i></i><p class="a">打ち合わせのメモからAIがたたき台をつくり、人が仕上げる</p></div>
<div><b>毎月の報告</b><p>広告やサイトの数字を、画面から手で写している</p><i></i><p class="a">数字を1か所に集め、変化のあった所をAIがまとめる</p></div>
</div>
<p class="note">仕組みのイメージです。最後の確認は必ず人が行います。どの仕事から始めるかは、かかっている時間と回数を見て決めます。</p>''')
figpg("fdm-steps", "広げ方の4段階", 8)

pg("FIRST 3 MONTHS", "最初の<em>3か月</em>の進め方。", '''<p class="lead">月5万円の「はじめるプラン」の例です。</p>
<div class="g3">
<div class="k"><small>1か月目</small><b>今を知る</b><ul><li>60分の聞き取り</li><li>問い合わせの数と、来た道を確認</li><li>手間の多い仕事を書き出す</li></ul></div>
<div class="k"><small>2か月目</small><b>1つ試す</b><ul><li>いちばん効きそうな改善を1つ選ぶ</li><li>社内か外注先で試していただく</li><li>AIの使い方をチャットで助言</li></ul></div>
<div class="k dk"><small>3か月目</small><b>決める</b><ul><li>試した結果を数字で見る</li><li>次に取り組むことを決める</li><li>続ける・広げる・終えるを選ぶ</li></ul></div>
</div>
<p class="note">ご用意いただくもの：窓口になる担当の方1名、アクセス解析などを見られる権限、毎月60分のお時間。</p>''')
figpg("fdm-day", "現場に入る1日の例", 10)
figpg("fdm-work-month", "1か月12時間の使い道の例")

pg("REAL OUTPUT", "実際に<em>つくって渡すもの</em>。", '''<div class="g3">
<div class="k"><small>01 ／ LIST</small><b>問い合わせの一覧表</b><ul><li>1番：見積もり6日後、連絡なし、返事がない</li><li>2番：見積もり8日後、連絡1回、契約</li><li>3番：見積もり5日後、連絡なし、返事がない</li><li>止まっている所が、ひと目で分かる</li></ul></div>
<div class="k"><small>02 ／ MESSAGE</small><b>連絡文とAIへの指示文</b><ul><li>見積もりの3日後、10日後、1か月後の3通</li><li>「今回しなくてもよい工事」を先に伝える</li><li>AIには「200字以内、金額は書かない、メモにないことは要確認」と指示</li></ul></div>
<div class="k dk"><small>03 ／ MANUAL</small><b>1ページの手順書</b><ul><li>する人と、休みの日に代わる人</li><li>一覧表を見る、下書きをつくる、確かめて送る、記録する</li><li>やめるときと、困ったときの決まり</li><li>毎月見る数字3つ</li></ul></div>
</div>
<p class="note">見積もりのあとの連絡を直す場合の例です。文章の全文は、コラム「FDMは具体的に何をする？」で公開しています。お客さまの名前や連絡先は、AIに入れません。</p>''')

IND = [["リフォーム・工務店", "見積もりを出した10件の、その後", "見積もり後の連絡文と、送る日の表"], ["建設会社", "元請けと直接の仕事の割合", "施工実績3件と、見積もり依頼フォーム"],
       ["人材派遣会社", "応募から最初の電話までの時間", "自動返信、電話の当番表、連絡文"], ["動画制作会社", "納品した会社の、2回目の受注", "納品後の質問表と、次の提案の型"],
       ["町工場・部品加工", "図面が届いてから返事までの日数", "受け取った日の返信と、加工事例5件"], ["旅館・ホテル", "予約サイトと公式サイトの人数", "公式で予約する理由と、宿泊のお礼の文"],
       ["不動産会社（空き家）", "決まらなかった相談の理由", "査定の説明書と、半年後の連絡文"], ["自動車整備工場", "半年以内に車検が来る方の一覧", "2か月前の案内文と、電話で聞くこと"]]
pg("BY INDUSTRY", "業種ごとに、<em>最初の1か月</em>ですること。", '<table class="tb ind"><thead><tr><th>業種</th><th>最初に見るもの</th><th class="me">つくるもの</th></tr></thead><tbody>' + "".join(f"<tr><th>{a}</th><td>{b}</td><td class=me>{c}</td></tr>" for a, b, c in IND) + "</tbody></table>")
figpg("fdm-handover", "引き継ぎの5つの条件")

def tb(headrow, rows):
    return '<table class="tb"><thead><tr>' + "".join(f"<th{' class=me' if i == 1 else ''}>{h}</th>" for i, h in enumerate(headrow)) + "</tr></thead><tbody>" + "".join(f"<tr><th>{r[0]}</th><td class=me>{r[1]}</td><td>{r[2]}</td></tr>" for r in rows) + "</tbody></table>"

# 中身は tools/build_v5.py の FDM_SCOPE・FDM_CARE とそろえる
SCOPE = [["問い合わせ対応", "返信のひな形、一覧表、見積もり後の連絡の決まり", "お客さまの代わりに返信・電話・商談をすること"],
         ["ホームページ", "直す場所と文章の案、制作会社への依頼内容づくり", "更新作業、制作（各プランの料金）"],
         ["広告・SNS・LINE", "数字の確認、改善案、代理店との調整", "配信や投稿の作業、広告費"],
         ["AI", "使う仕事選び、指示文、今ある道具でつくる仕組み", "基幹システムやアプリの開発"],
         ["社内への定着", "手順書、使い方の説明、担当の方の練習", "社員の方の管理や評価"]]
CARE = [["毎月の点検", "仕組みが使われているか、AIの下書きの抜き取り確認", "すべての下書きの確認"],
        ["修正", "ひな形・指示文・手順書の小さな修正", "新しい仕組みづくり、流れが変わるときのつくり直し"],
        ["道具の変更", "AIの種類が変わったときの動作確認と調整", "別の道具への移し替え"],
        ["ご相談", "チャット、月1回30分のオンライン会議", "訪問、研修"],
        ["困ったとき", "平日に受け付け、翌営業日までに最初のお返事", "夜間・休日の対応"]]
pg("TEAM", "窓口は、<em>お互いに1人ずつ</em>。", '''<p class="lead">だれが何をするかを、始める前に決めておきます。</p>
<div class="g3">
<div class="k"><small>YOUR TEAM</small><b>決める方</b><p>社長や役員の方。月1回の会議で、進める順番と費用を決めます。</p><ul><li>時間の目安：月1時間</li></ul></div>
<div class="k"><small>YOUR TEAM</small><b>担当の方 1名</b><p>つくったものを試し、最後に受け取る方。気づいたことをチャットで伝えていただきます。</p><ul><li>時間の目安：週2時間ほど</li></ul></div>
<div class="k dk"><small>MICHINARI</small><b>FDMの責任者</b><p>窓口、設計、仕組みづくり、使い方の説明までを受け持ちます。</p><ul><li>今の代理店や制作会社との調整も行います</li></ul></div>
</div>
<p class="note">今の代理店や制作会社との契約は、そのままで大丈夫です。</p>''')
pg("SCOPE", "考える・つくる・教えるまでが<em>FDM</em>。", tb(["仕事", "FDMに入るもの", "別料金・行わないこと"], SCOPE) + '<p class="note">迷ったときは、担当の方が一人で続けられる形になるかどうかで決めます。</p>')
pg("AFTER HANDOVER", "引き継いだあとの<em>見守り</em>。", tb(["見守りプラン", "月5万円に入るもの", "別見積もり"], CARE) + '<p class="note">引き継いでから1か月は、つくったものの不具合を無料で直します。見守りプランは必要な会社だけのもので、3か月ごとに続けるかを見直します。</p>')

CK = ["マーケティングの担当がいない、または兼任している", "広告やホームページを、別々の会社に頼んでいる", "提案はもらうが、社内で実行が止まってしまう", "問い合わせが月に何件あるか、すぐに答えられない",
      "同じような返信や書類づくりに、毎週時間を取られている", "AIを試したが、一部の人しか使っていない", "将来は、社内で集客を回せるようにしたい", "週に2時間ほど動ける担当の方を1人決められる"]
pg("SELF CHECK", "FDMが向いている会社の<em>チェック</em>。", '<div class="ckl">' + "".join(f"<div>{x}</div>" for x in CK) + '''</div>
<div class="jd"><div><b>5つ以上</b>FDMが合いやすい状態です。まずは月5万円から試せます。</div><div><b>3〜4つ</b>困りごとが1つに絞れるなら、その部分だけの依頼でも足ります。</div><div><b>2つ以下</b>必要な作業だけを代理店や制作会社に頼むほうが、合いそうです。</div></div>
<p class="note" style="margin-top:14px">点数は、相談の前に考えを整理するための目安です。</p>''')

pg("PRICE", "料金（月額・税抜）", '''<div class="pr">
<div><p class="n">はじめる</p><p class="y">50,000<small>円</small></p><p class="x">税込 55,000円</p><p class="m">月5時間まで・オンライン</p><ul><li>集客の数字の確認と改善案</li><li>毎月60分の打ち合わせ</li><li>チャット相談</li><li>提案・見積りの確認</li><li>手間の多い仕事の書き出し</li></ul></div>
<div><p class="n">一緒に進める</p><p class="y">150,000<small>円</small></p><p class="x">税込 165,000円</p><p class="m">月12時間まで・月1回訪問</p><ul><li>左の内容すべて</li><li>集客の改善を一緒に実行</li><li>AIを使った仕組みを1つ</li><li>外注先への依頼の整理</li><li>使い方の説明と手順書</li></ul></div>
<div><p class="n">現場に入る</p><p class="y">250,000<small>円</small></p><p class="x">税込 275,000円</p><p class="m">月25時間まで・週1日訪問</p><ul><li>左の内容すべて</li><li>2つ目以降の仕組みづくり</li><li>外注先・社内の進行のとりまとめ</li><li>社内の会議に参加</li><li>担当の方への引き継ぎ</li></ul></div>
<div style="background:#e4e6dc"><p class="n">見守り</p><p class="y">50,000<small>円</small></p><p class="x">税込 55,000円</p><p class="m">引き継いだあと・月5時間まで</p><ul><li>不具合の対応</li><li>数字の確認</li><li>小さな改善</li></ul></div>
</div>
<ul class="nn"><li>交通費・ツールの利用料・広告費は実費です。遠方の場合は、訪問を月1回にしてオンラインと組み合わせます。</li><li>「現場に入る」は、3か月を一区切りにおすすめしています。週1日伺うため、同時にお受けできるのは2社までです。</li></ul>''')

pg("RULES", "安心して始めるための<em>約束</em>。", '''<div class="rules" style="display:grid;grid-template-columns:1fr 1fr;gap:18px;margin-top:34px">
<div class="k"><small>CONTRACT</small><b>契約は1か月単位</b><p>最低契約期間も解約金もありません。終えるときは、1か月前までにご連絡ください。</p></div>
<div class="k"><small>INFORMATION</small><b>情報の扱いを先に決める</b><p>秘密保持の約束を結び、AIに入れてよい情報と使うツールを、始める前に一覧にします。</p></div>
<div class="k"><small>SCOPE</small><b>やることと時間を先に決める</b><p>対象の仕事と月の時間を書面にします。範囲を超えるときは、始める前にご相談します。</p></div>
<div class="k"><small>HANDOVER</small><b>つくったものは残る</b><p>お客さま専用につくった手順書や指示文は、支援が終わったあともお使いいただけます。</p></div>
</div>''')

QA = [("月5万円のまま続けてもいいですか？", "はい。上のプランへの変更は、必要だと感じたときだけで大丈夫です。"),
      ("今の代理店との契約はそのままでいいですか？", "そのままで大丈夫です。レポートや提案を一緒に確認します。"),
      ("AIに詳しい人がいなくても平気ですか？", "はい。専門用語を使わずに説明し、手順書もお渡しします。"),
      ("地方の会社でも頼めますか？", "はい。訪問を月1回にして、オンラインと組み合わせます。"),
      ("成果はどれくらいで出ますか？", "会社の状況で変わるため、お約束はできません。3か月ごとに数字で確かめ、続けるかを一緒に決めます。"),
      ("補助金は使えますか？", "対象になる制度は時期と条件で変わります。使える前提での計画はおすすめしていません。")]
pg("FAQ", "よくあるご質問", '<div class="qa">' + "".join(f"<div><b>{q}</b><p>{a}</p></div>" for q, a in QA) + "</div>", 14)
P.append(last_page("現場の話から、聞かせてください。", "今の集客と、手間のかかるお仕事を伺い、何から始めるとよいかをお伝えします。"))
build("fdm-guide", "FDM（現場に入るマーケター）サービス資料", P, X)
