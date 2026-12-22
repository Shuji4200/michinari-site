# 無料資料「狙う会社を決める BtoB戦略シート」の原稿と見た目。
# python3 tools/docs/build_btob_strategy_sheet.py → tools/docs/btob-strategy-sheet.html
# PDF と見本画像は node tools/docs/render_doc.js btob-strategy-sheet
from doc_base import *

DOC_TITLE[0] = "狙う会社を決める BtoB戦略シート"

X = """
.hd{margin-bottom:22px}h2{font-size:34px}.lead{font-size:16.5px;margin-top:8px;line-height:1.8}
.steps>div{min-height:270px}
.sh{display:grid;grid-template-columns:repeat(3,1fr);gap:16px;margin-top:30px}
.sh>div{background:#fff;border-radius:18px;padding:24px 26px}
.sh i{font-style:normal;font-family:"Barlow";font-weight:700;font-size:38px;line-height:1;color:#DC3F32}
.sh b{display:block;font-size:21px;font-weight:800;color:#2B323D;margin:8px 0 6px}
.sh p{font-size:15px;line-height:1.75}
.sh small{display:block;margin-top:8px;font-size:13.5px;color:#6d7480;font-weight:700}
.tb{width:100%;border-collapse:separate;border-spacing:0 7px;margin-top:18px;table-layout:fixed}
.tb th,.tb td{background:#fff;padding:12px 18px;font-size:16px;text-align:left;line-height:1.55;font-weight:500}
.tb th{font-weight:800;color:#2B323D}
.tb thead th{background:#2B323D;color:#fff;font-size:14px;padding:9px 18px}
.tb tr>*:first-child{border-radius:12px 0 0 12px}.tb tr>*:last-child{border-radius:0 12px 12px 0}
.tb .ex>*{background:#F8E3DF}.tb .e td{height:44px}
.tb .c{text-align:center}
.tree{display:grid;grid-template-columns:1fr 130px 1fr;margin-top:18px}
.tree>div{background:#fff;border-radius:18px;padding:13px 26px}
.tree small{font-size:14px;font-weight:700;color:#DC3F32}.tree b{display:block;font-size:22px;font-weight:800;line-height:1.5;color:#2B323D}
.tree p{font-size:15px;line-height:1.7;margin-top:4px}
.tree .a{background:#2B323D;color:#fff}.tree .a b{color:#fff}.tree .a small{color:#F08A7E}
.tree i,.tree u{font-style:normal;text-decoration:none;font-size:17px;font-weight:800;display:flex;align-items:center;justify-content:center;gap:10px}
.tree i::after,.tree u::after{content:"";border-left:14px solid #DC3F32;border-top:9px solid transparent;border-bottom:9px solid transparent}
.tree u{height:36px}.tree u::after{border:0;border-top:14px solid #DC3F32;border-left:9px solid transparent;border-right:9px solid transparent}
.qs{display:grid;grid-template-columns:1fr 1fr;gap:14px;margin-top:22px}
.qs>div{background:#fff;border-radius:16px;padding:16px 24px;height:136px}
.qs b{font-size:18px;font-weight:800;color:#2B323D;display:block;line-height:1.5}.qs b i{font-style:normal;font-family:"Barlow";color:#DC3F32;font-size:24px;margin-right:12px}
.qs p{font-size:14px;color:#6d7480;margin-top:4px}
.one{display:grid;grid-template-columns:1fr 1fr;gap:14px;margin-top:18px}
.one>div{background:#fff;border-radius:16px;padding:15px 22px;height:142px}.one .w{grid-column:1/-1;height:84px}
.one b{font-size:16px;font-weight:800;color:#2B323D}.one span{font-size:13.5px;color:#6d7480;margin-left:10px}
.one p{font-size:15.5px;line-height:1.75;margin-top:6px;color:#B5342A;font-weight:500}
.one--b>div{height:154px}.one--b .w{height:70px}
.val{background:#fff;border-radius:20px;padding:26px 34px;margin-top:20px;font-size:21px;font-weight:700;line-height:2.35;color:#2B323D}
.val u{text-decoration:none;display:inline-block;border-bottom:2px solid #2B323D;margin:0 8px;text-align:center;font-size:13px;color:#6d7480;line-height:1.6;vertical-align:baseline}
.exm{background:#2B323D;color:#fff;border-radius:16px;padding:18px 28px;margin-top:14px;font-size:17px;line-height:1.8}.exm b{color:#F08A7E;margin-right:12px}
.calc{display:grid;grid-template-columns:170px 1fr 30px 1fr 30px 1fr 30px 1fr;align-items:center;gap:8px;margin-top:14px}
.calc h3{font-size:18px;font-weight:800;color:#2B323D;line-height:1.5}
.calc div{background:#fff;border-radius:16px;padding:16px 12px;text-align:center;height:112px}
.calc small{display:block;font-size:14px;font-weight:700;color:#6d7480}.calc b{display:block;font-family:"Barlow";font-size:38px;font-weight:700;color:#2B323D;line-height:1.35}
.calc b span{font-family:"Noto Sans JP";font-size:16px;margin-left:3px}
.calc .r{background:#DC3F32}.calc .r small,.calc .r b{color:#fff}
.calc s{text-decoration:none;justify-self:center;border-left:14px solid #DC3F32;border-top:9px solid transparent;border-bottom:9px solid transparent}
.src{position:absolute;left:80px;right:80px;bottom:58px;font-size:13px;color:#6d7480;line-height:1.7}
"""

n = 0
pages = []


def page(label, title, body):
    global n
    n = len(pages) + 1
    pages.append(f'<section class="pg">\n{head(label)}\n<h2>{title}</h2>\n{body}\n{foot(n)}\n</section>')


def table(widths, heads, rows, blank=0):
    cols = "".join(f'<col style="width:{w}%">' for w in widths)
    th = "".join(f"<th>{h}</th>" for h in heads)
    body = "".join(f'<tr class="{c}"><th>{r[0]}</th>' + "".join(f"<td>{x}</td>" for x in r[1:]) + "</tr>" for c, r in rows)
    body += ('<tr class="e">' + "<td></td>" * len(heads) + "</tr>") * blank
    return f'<table class="tb"><colgroup>{cols}</colgroup><thead><tr>{th}</tr></thead><tbody>{body}</tbody></table>'


pages.append(f'''<section class="pg cover">
{tri("right:-120px;bottom:-160px;width:560px;height:560px;transform:rotate(-24deg)")}
{tri("right:300px;bottom:-40px;width:180px;height:180px;transform:rotate(14deg)", "#a8271e")}
{tri("right:480px;bottom:120px;width:90px;height:90px;transform:rotate(30deg)", "#F08A7E")}
<div class="num">20</div>
<span class="tag">FREE WORKSHEET</span>
<h1><small>広告や営業の前に、半日で書ける</small>狙う会社を決める<br>BtoB戦略シート</h1>
<p class="sub">今のお客さまから、次に声をかける20社と、伝えることを決めます。</p>
<div class="chips"><span>書き込めるシート6枚</span><span>記入例つき</span><span>90日の計画表</span></div>
<img class="lg" src="../../images/logo-wordmark-white.webp" alt="MICHINARI">
</section>''')

page("HOW TO USE", "このシートの<em>使い方</em>。", '''<p class="lead">BtoBとは、会社が会社に売る取引のことです。社長と、お客さまとよく話す方の2人で書くのがおすすめです。</p>
<div class="steps">
<div><small>STEP 01</small><b>印刷して、順番に書く</b><p>シート1から6まで、上から埋めます。分からないところは空けたままで進めてください。</p></div>
<div><small>STEP 02</small><b>半分の出来で止める</b><p>はじめから正しく書く必要はありません。半日と決めて、いったん終わりにします。</p></div>
<div><small>STEP 03</small><b>お客さまの声で直す</b><p>実際に話を聞き、声をかけてみて、ちがっていたところを書きかえます。</p></div>
</div>
<p class="src">参考：株式会社才流『BtoBマーケティングガイドブック』（第一版、2024年10月）。同書の考え方を参考に、文章・表・図はMICHINARIがつくりました。</p>''')

SHEETS = [("続いているお客さま", "選ばれている理由を、事実から見つける", "30分"), ("お客さまへの質問", "思い込みと、本当の理由をくらべる", "1社20分"),
          ("会社選びの点数表", "次に声をかける20社に、順番をつける", "60分"), ("1社1枚シート", "だれに、何を伝えるかを会社ごとに決める", "1社60分まで"),
          ("価値の一文", "自社が選ばれる理由を、短い言葉にする", "30分"), ("数字の逆算", "契約の目標から、必要な数を計算する", "20分")]
page("CONTENTS", "6枚のシートで、<em>だれに・何を・いくつ</em>を決める。", '<p class="lead">書き終わると、最後の90日計画にまとまります。</p><div class="sh">'
     + "".join(f"<div><i>{i + 1}</i><b>{t}</b><p>{d}</p><small>目安 {m}</small></div>" for i, (t, d, m) in enumerate(SHEETS)) + "</div>")

page("BEFORE YOU START", "書く前に、<em>2つの質問</em>に答える。", '''<p class="lead">答えによって、使うシートが変わります。いちばん売上の大きい商品で考えてください。</p>
<div class="tree">
<div><small>質問1</small><b>お客さまは、続いていますか？</b><p>くり返しの注文や、紹介があるか</p></div><i>いいえ</i><div class="a"><small>先に、続く理由をつくる（PMF）</small><b>シート1・2・5</b><p>声をかける会社は、まだ増やしません</p></div>
<u>はい</u><span></span><span></span>
<div><small>質問2</small><b>相手の会社は、名前で数えられますか？</b><p>1社との取引が大きく、数が限られるか</p></div><i>はい</i><div class="a"><small>会社を決めて、深く入る（ABM）</small><b>シート1から6まで全部</b><p>町工場、専門商社、人材派遣など</p></div>
<u>いいえ</u><span></span><span></span>
<div class="a"><small>広く集める</small><b>シート1・2・5・6</b><p>リフォーム、飲食店、宿など、個人のお客さまが中心の会社</p></div>
</div>''')

page("SHEET 1", "続いているお客さまを、<em>並べる</em>。", '<p class="lead">直近1年ほどで、続いている会社と、決まらなかった相談を、合わせて6件ほど書きます。同じ言葉が2回出たら、丸をつけます。</p>'
     + table([20, 18, 24, 26, 12], ["会社名", "業種・人数", "頼んだきっかけ", "決まった・決まらなかった理由", "紹介"],
             [("ex", ["例）A社", "食品工場・60人", "冷蔵設備が夜に止まった", "当日に来てくれた", "1件"])], 6)
     + '<p class="note" style="margin-top:12px">丸がついた言葉から見えた、いちばん合う相手：＿＿＿＿＿＿＿＿＿＿＿＿＿＿＿＿＿＿＿＿＿＿＿＿</p>')

QS = [("頼もうと思ったとき、何に困っていましたか？", "きっかけが分かります"), ("ほかに、どんな方法や会社と比べましたか？", "本当の競争相手が分かります"),
      ("最後に決めた理由は何でしたか？", "伝えるべき強みが分かります"), ("いちばん助かったことは何ですか？", "続いている理由が分かります"),
      ("明日から使えなくなったら、どれくらい困りますか？", "とても困る ・ 少し困る ・ 困らない"), ("ほかの会社にすすめるなら、どう説明しますか？", "そのまま使える言葉が見つかります")]
page("SHEET 2", "お客さまに、<em>6つだけ</em>聞く。", '<p class="lead">20分ほどの電話で十分です。売り込みはせず、出てきた言葉をそのまま書きます。</p><div class="qs">'
     + "".join(f"<div><b><i>{i + 1}</i>{q}</b><p>{h}</p></div>" for i, (q, h) in enumerate(QS)) + "</div>")

page("SHEET 3", "次に声をかける会社に、<em>点数</em>をつける。", '<p class="lead">1つ2点、合計10点です。7点以上から進め、4点以下はいったん外します。区切りは目安です。</p>'
     + table([22, 28, 26, 24], ["見ること", "2点", "1点", "0点"],
             [("", ["お客さまとの共通点", "業種も大きさも近い", "どちらかが近い", "どちらもちがう"]), ("", ["困りごと", "公開情報から見える", "たぶんありそう", "分からない"]),
              ("", ["取引の大きさ", "続けて頼まれそう", "1回は頼まれそう", "見えない"]), ("", ["決める人への道", "紹介できる人がいる", "直接話せる場がある", "代表の連絡先だけ"]),
              ("", ["自社の強み", "同じ仕事の経験がある", "近い経験がある", "初めての仕事"])])
     + '<p class="note" style="margin-top:14px">次のページの一覧に、20社分の点数を書きます。連絡を断られた会社には、もう送らないようにします。</p>')

half = lambda a: ('<table class="tb l20"><colgroup><col style="width:12%"><col style="width:42%"><col style="width:15%"><col style="width:31%"></colgroup><thead><tr><th>No</th><th>会社名</th><th>点数</th><th>連絡した日・返事</th></tr></thead><tbody>'
                  + "".join(f"<tr><th>{i}</th><td></td><td></td><td></td></tr>" for i in range(a, a + 10)) + "</tbody></table>")
page("SHEET 3 ／ LIST", "声をかける<em>20社の一覧</em>。", '<p class="lead">業界団体の名簿、展示会の出展者、求人情報などから、シート1で見つけた相手に近い会社を探します。</p><div class="two">' + half(1) + half(11) + "</div>")

page("SHEET 4", "会社ごとに、<em>1枚</em>にまとめる。", '''<p class="lead">1社に使う時間は、1時間までと決めます。赤い文字は記入例です。次のページの白紙を、会社の数だけ印刷してお使いください。</p>
<div class="one">
<div class="w"><b>会社名・点数</b><p>D食品株式会社　8点</p></div>
<div><b>今、困っていそうなこと</b><span>どこを見てそう思ったか</span><p>夜間の設備担当を募集している。人手が足りず、夜の故障に困っていそう（求人情報から）</p></div>
<div><b>会って話したい人</b><span>決める人・使う人・つないでくれる人</span><p>決める人：工場長　使う人：設備担当の方<br>つないでくれる人：取引のあるB社の社長</p></div>
<div><b>それぞれに伝えること</b><span>売上や費用・手間が減ること</span><p>工場長：止まったときの損失を減らせる<br>設備担当：夜の呼び出しを代わりに受けられる</p></div>
<div><b>最初に送る一言と、次にすること</b><p>「夜間の体制づくりでお困りでしたら、点検表をお使いください」<br>1月20日に電話する</p></div>
</div>''')

BOX = [("今、困っていそうなこと", "どこを見てそう思ったか"), ("会って話したい人", "決める人・使う人・つないでくれる人"), ("それぞれに伝えること", "売上や費用・手間が減ること"), ("最初に送る一言と、次にすること", "日付も書く")]
page("SHEET 4 ／ BLANK", "1社1枚シート<em>（白紙）</em>", '<div class="one one--b"><div class="w"><b>会社名・点数</b></div>' + "".join(f"<div><b>{b}</b><span>{x}</span></div>" for b, x in BOX)
     + '<div class="w"><b>結果と理由</b><span>契約 ・ 見送り ・ 返事なし</span></div></div>')

page("SHEET 5", "選ばれる理由を、<em>一文</em>にする。", f'''<p class="lead">シート2で聞いた言葉を使います。実際にできることだけを書いてください。</p>
<div class="val"><u style="width:260px">だれ</u>が、<u style="width:420px">どんなとき</u>に困っている<br><u style="width:330px">困りごと</u>を、<u style="width:350px">自社だけのやり方</u>で解決します。</div>
<div class="exm"><b>記入例</b>夜も設備を動かす食品工場が、急な故障で出荷が止まりそうなとき、車で1時間以内の拠点から、当日中に伺って直します。</div>
''' + table([34, 66], ["伝わりにくい言葉", "直した例"], [("", ["高品質なサービス", "点検のたびに、写真つきの記録をお渡しします"]), ("", ["迅速に対応します", "平日17時までのご連絡なら、その日のうちにお返事します"])]))


BL = "&nbsp;"


def calc(title, cells):
    out = f"<h3>{title}</h3>"
    for i, (l, v, u) in enumerate(cells):
        out += ("<s></s>" if i else "") + f'<div class="{"r" if i == 3 and v != BL else ""}"><small>{l}</small><b>{v}<span>{u}</span></b></div>'
    return f'<div class="calc">{out}</div>'


page("SHEET 6", "契約の目標から、<em>必要な数</em>を逆算する。", '<p class="lead">左から順に計算します。割合が分からないときは、仮の数字で始めて、3か月後に入れかえます。</p>'
     + calc("記入例<br>広く集める", [("増やしたい売上（年）", "600", "万円"), ("契約（1件200万円）", "3", "件"), ("商談（25%が契約）", "12", "件"), ("問い合わせ（50%が商談）", "24", "件")])
     + calc("記入例<br>会社を決める", [("増やしたい売上（年）", "600", "万円"), ("契約（1件200万円）", "3", "件"), ("商談（25%が契約）", "12", "件"), ("声をかける（20%が商談）", "60", "社")])
     + calc("自社の数字", [("増やしたい売上（年）", BL, ""), ("契約", BL, ""), ("商談", BL, ""), ("問い合わせ・声をかける", BL, "")])
     + '<p class="note" style="margin-top:20px">1件の契約に使ってよい金額：＿＿＿＿万円　（1件の契約で1年に残る利益より、小さくします）</p><p class="note" style="margin-top:6px">金額と割合はすべて例です。60社のように数が多いときは、20社ずつ3回に分けて進めます。</p>')

page("90 DAYS", "<em>90日</em>の計画にする。", '<p class="lead">20社は一度に連絡せず、返事を見ながら進めます。やめる目安も、始める前に決めておきます。</p>'
     + table([15, 41, 26, 18], ["時期", "すること", "確かめること", "担当・日付"],
             [("", ["1〜2週目", "お客さま5社に話を聞き、シート1・2・5を書く", "同じ理由が3社以上から出たか", ""]), ("", ["3〜4週目", "20社に点数をつけ、上の5社をシート4にまとめる", "7点以上が5社あるか", ""]),
              ("", ["5〜8週目", "5社に連絡し、返事を見て一言を直す。次の5社へ", "2社以上から返事があるか", ""]), ("", ["9〜12週目", "残りの10社に連絡し、商談と小さなお試しを進める", "契約か、次の約束があるか", ""]),
              ("", ["最後の週", "シート6の数字を入れかえ、次の90日を決める", "続ける・変える・やめる", ""])])
     + '<div class="exm"><b>やめる・変える目安</b>10社に連絡して返事が1社もなければ、数を増やす前に「だれに」と「最初の一言」を見直します。</div>')

pages.append(last_page("書いたシートを見ながら、<br>一緒に整理しませんか。", "途中まででも大丈夫です。だれに、何を、どの順番で届けるかを決め、最初に直す仕事を一緒に選びます。"))

X += """
.two{display:grid;grid-template-columns:1fr 1fr;gap:26px}
.l20{border-spacing:0 5px}.l20 th,.l20 td{height:36px;padding:0 14px;font-size:14px}.l20 thead th{height:32px;padding:0 14px}
.l20 td{border-left:1.5px solid #EFF0E8}
.tb .e td{border-left:1.5px solid #EFF0E8}
"""

build("btob-strategy-sheet", DOC_TITLE[0], pages, X)
