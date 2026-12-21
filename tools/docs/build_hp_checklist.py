# 無料資料「問い合わせが来るホームページ チェックリスト」の原稿と見た目。
# python3 tools/docs/build_hp_checklist.py → tools/docs/hp_checklist.html
# PDF と表紙画像は node tools/docs/render_doc.js で作る（document/hp-checklist/ に出力）。
import os

HERE = os.path.dirname(os.path.abspath(__file__))

CHAPTERS = [
    ("A", "GOAL", "ゴールを決める", "何を、何件増やしたいのかが決まっていないと、直す場所も決まりません。", [
        ("ホームページで増やしたいもの（問い合わせ・資料請求・採用の応募など）を1つに決めている", "目的が複数あると、どのページも中途半端になります。いちばん増やしたいものを1つ決めます。"),
        ("月に何件ほしいかを、数字で決めている", "「増やしたい」ではなく「月5件」のように決めると、足りない分が見えます。"),
        ("誰に向けたホームページか（業種・立場・悩み）を、ひとことで言える", "相手が決まると、書く言葉と載せる情報が決まります。"),
        ("問い合わせ1件が、おおよそいくらの売上につながるか分かる", "1件の価値が分かると、ホームページにかけてよい費用も決まります。"),
        ("年に1回以上、目標と結果を見比べて見直している", "事業が変われば、ホームページの役目も変わります。"),
    ]),
    ("B", "MESSAGE", "最初の画面で伝える", "訪れた人の多くは、最初の画面だけを見て「読むかどうか」を決めます。", [
        ("最初の画面で「何の会社か」「誰の、どんな困りごとを解決するか」が3秒で分かる", "社名や雰囲気の写真だけでは伝わりません。言葉で書きます。"),
        ("キャッチコピーが、他社の名前に入れ替えても通じる言葉になっていない", "「お客さまに寄り添う」などは、どの会社にも当てはまります。"),
        ("サービスごとに「対象・内容・料金の目安・期間」が書いてある", "料金の目安がないと、比べる候補から外されやすくなります。"),
        ("専門用語を、お客さまがふだん使う言葉に言い換えている", "自社の言葉ではなく、お客さまが検索や相談で使う言葉に合わせます。"),
        ("スマホで見ても、文字が小さすぎず、画面が横にずれない", "閲覧の多くはスマホです。必ず自分のスマホで確かめます。"),
    ]),
    ("C", "TRUST", "選ばれる理由を見せる", "比べられたときに「ここにしよう」と思える材料があるかを確かめます。", [
        ("他社ではなく自社を選ぶ理由が、3つ以内で書いてある", "多すぎる強みは覚えてもらえません。絞って書きます。"),
        ("代表や担当者の顔・名前・経歴が見える", "誰が対応するのかが見えると、問い合わせの不安が減ります。"),
        ("お客さまの声・事例・数字など、強みの根拠が載っている", "載せられない場合は、進め方やお約束を具体的に書いて補います。"),
        ("会社概要（所在地・連絡先・代表者・設立）がすぐに見つかる", "取引前に必ず見られるページです。フッターからも行けるようにします。"),
        ("お知らせやブログが、半年以上止まっていない", "更新が止まっていると「今も営業しているか」が不安になります。"),
    ]),
    ("D", "ACTION", "問い合わせの入口を整える", "読んで納得した人が、迷わず連絡できるかを確かめます。いちばん効果が出やすい章です。", [
        ("どのページからも、問い合わせボタンが1回で押せる", "スマホでは画面の下に固定しておくと、押される回数が増えます。"),
        ("フォームの入力項目が、必要なものだけになっている（目安は7項目以内）", "最初の連絡で聞かなくてよいことは、あとで聞きます。"),
        ("電話・LINE・フォームなど、相手が選べる連絡方法がある", "人によって連絡しやすい方法は違います。"),
        ("「無料相談」「資料ダウンロード」など、いきなり依頼しなくてよい入口がある", "まだ検討中の人も、つながる入口をつくります。"),
        ("送ったあとに「いつ・誰から・どう連絡が来るか」を伝えている", "返事の見通しがあると、他社に流れにくくなります。"),
    ]),
    ("E", "FIND", "見つけてもらう", "良いホームページでも、見つけてもらえなければ問い合わせは来ません。", [
        ("ページごとに、題名（タイトル）と説明文が設定されている", "検索結果に出る文章です。ページの中身に合わせて書きます。"),
        ("お客さまが検索しそうな言葉で書いた、記事やページがある", "「サービス名」より「困りごと」で探す人のほうが多いです。"),
        ("Googleビジネスプロフィールを登録して、情報を最新にしている", "地図や社名で検索されたときに表示されます。"),
        ("スマホで開いて、3秒ほどで表示される", "表示が遅いと、読まれる前に閉じられてしまいます。"),
        ("SNS・名刺・チラシ・メールの署名から、ホームページへの道がある", "持っている接点すべてを、ホームページにつなぎます。"),
    ]),
    ("F", "MEASURE", "数字で直し続ける", "公開した日がスタートです。数字を見て、少しずつ直していきます。", [
        ("Googleアナリティクスなどで、訪問した人の数を見られる", "まずは「何人が来ているか」を知るところから始めます。"),
        ("問い合わせ（フォームの送信）を、件数として計測している", "訪問数だけでは、ホームページの成果は分かりません。"),
        ("どこから来た人が問い合わせたのかが分かる", "効いている集客の方法に、力を寄せられます。"),
        ("月に1回、数字を見て直す日を決めている", "決まった日に見ると、続けられます。"),
        ("フォームがちゃんと届くか、定期的にテスト送信している", "気づかないうちに届かなくなっていることがあります。"),
    ]),
]

TRI = '<svg viewBox="0 0 100 100"><path d="M22 12 L88 50 L22 88 Z"/></svg>'

CSS = """
@page{size:1280px 720px;margin:0}
*{box-sizing:border-box;margin:0;padding:0}
html,body{background:#fff}
body{font-family:"Noto Sans JP",sans-serif;color:#1d2430;-webkit-font-smoothing:antialiased;letter-spacing:.04em}
.en{font-family:"Barlow",sans-serif}
.pg{width:1280px;height:720px;position:relative;overflow:hidden;background:#EFF0E8;page-break-after:always;padding:64px 80px}
.pg:last-child{page-break-after:auto}
.tri{position:absolute}.tri svg{width:100%;height:100%;overflow:visible}.tri path{fill:var(--c,#DC3F32);stroke:var(--c,#DC3F32);stroke-width:14;stroke-linejoin:round}
.hd{display:flex;align-items:center;justify-content:space-between;margin-bottom:34px}
.hd .lb{font-family:"Barlow";font-weight:600;letter-spacing:.16em;font-size:15px;color:#DC3F32}
.hd .lg{height:22px}
.ft{position:absolute;left:80px;right:80px;bottom:30px;display:flex;justify-content:space-between;font-size:11px;color:#6d7480;font-family:"Barlow";letter-spacing:.12em}
h2{font-size:38px;font-weight:800;line-height:1.4;color:#2B323D}
h2 em{font-style:normal;color:#DC3F32}
.lead{font-size:17px;line-height:1.9;margin-top:14px;color:#3a414c;font-weight:500}
/* 表紙 */
.cover{background:#2B323D;color:#fff;padding:80px 90px}
.cover .tag{display:inline-block;background:#DC3F32;color:#fff;font-family:"Barlow";font-weight:600;letter-spacing:.16em;font-size:16px;padding:8px 18px;border-radius:8px}
.cover h1{font-size:64px;font-weight:900;line-height:1.35;margin-top:34px;letter-spacing:.02em}
.cover h1 small{display:block;font-size:30px;font-weight:700;margin-bottom:6px;color:#F2B8B0}
.cover .sub{font-size:21px;margin-top:26px;font-weight:500;color:#e6e7e0}
.cover .chips{display:flex;gap:12px;margin-top:40px}
.cover .chips span{border:1.5px solid rgba(255,255,255,.5);border-radius:999px;padding:8px 20px;font-size:15px;font-weight:700}
.cover .lg{position:absolute;left:90px;bottom:60px;height:30px}
.cover .num{position:absolute;right:70px;top:70px;font-family:"Barlow";font-weight:700;font-size:240px;line-height:.8;color:rgba(255,255,255,.07)}
/* 使い方 */
.steps{display:grid;grid-template-columns:repeat(3,1fr);gap:26px;margin-top:44px}
.steps>div{background:#fff;border-radius:22px;padding:34px 30px;min-height:250px}
.steps small{font-family:"Barlow";font-weight:600;color:#DC3F32;letter-spacing:.16em;font-size:15px}
.steps b{display:block;font-size:25px;margin:10px 0 12px;font-weight:800;color:#2B323D}
.steps p{font-size:16px;line-height:1.9}
.note{margin-top:28px;font-size:15px;color:#6d7480}
/* 全体図 */
.map{display:grid;grid-template-columns:repeat(6,1fr);gap:14px;margin-top:46px}
.map>div{background:#fff;border-radius:20px;padding:26px 18px 24px;text-align:center;position:relative}
.map>div:nth-child(4){background:#2B323D;color:#fff}
.map .k{font-family:"Barlow";font-weight:700;font-size:56px;line-height:1;color:#DC3F32}
.map .e{font-family:"Barlow";font-weight:600;letter-spacing:.14em;font-size:12px;color:#6d7480;margin-top:6px}
.map>div:nth-child(4) .e{color:#F2B8B0}
.map b{display:block;font-size:18px;margin-top:12px;line-height:1.5}
.flow{margin-top:30px;display:flex;align-items:center;gap:14px;font-size:15px;font-weight:700;color:#2B323D}
.flow i{flex:1;height:3px;background:linear-gradient(90deg,#DC3F32,#2B323D);border-radius:3px;position:relative}
.flow i::after{content:"";position:absolute;right:-2px;top:-6px;border-left:12px solid #2B323D;border-top:7.5px solid transparent;border-bottom:7.5px solid transparent}
/* 各章 */
.ch .top{display:flex;align-items:flex-end;gap:26px;margin-bottom:26px}
.ch .k{font-family:"Barlow";font-weight:700;font-size:120px;line-height:.78;color:#DC3F32}
.ch .top h2{font-size:34px}
.ch .top p{font-size:15px;color:#3a414c;margin-top:6px;line-height:1.7}
.ch .top .e{font-family:"Barlow";font-weight:600;letter-spacing:.16em;font-size:14px;color:#6d7480}
ol.ck{list-style:none;display:grid;gap:11px}
ol.ck li{background:#fff;border-radius:14px;display:grid;grid-template-columns:34px 44px 1fr;align-items:center;gap:0 14px;padding:15px 26px}
ol.ck .bx{width:26px;height:26px;border:2.5px solid #2B323D;border-radius:6px}
ol.ck .n{font-family:"Barlow";font-weight:700;font-size:22px;color:#DC3F32}
ol.ck b{display:block;font-size:19px;font-weight:700;line-height:1.5;color:#1d2430}
ol.ck div span{display:block;font-size:14.5px;color:#6d7480;line-height:1.6;margin-top:3px;font-weight:500}
.cnt{position:absolute;right:80px;top:64px;background:#2B323D;color:#fff;border-radius:999px;padding:8px 22px;font-size:14px;font-weight:700}
.cnt u{text-decoration:none;display:inline-block;width:46px;border-bottom:2px solid #fff;margin:0 6px}
/* 採点 */
.score{display:grid;grid-template-columns:repeat(3,1fr);gap:22px;margin-top:40px}
.score>div{border-radius:22px;padding:34px 30px;background:#fff}
.score>div:first-child{background:#2B323D;color:#fff}
.score .r{font-family:"Barlow";font-weight:700;font-size:46px;color:#DC3F32;line-height:1}
.score .r small{font-size:20px;margin-left:4px}
.score b{display:block;font-size:24px;margin:16px 0 12px;font-weight:800}
.score p{font-size:15.5px;line-height:1.9}
.tally{display:flex;gap:10px;margin-top:26px;align-items:center}
.tally span{background:#fff;border-radius:12px;padding:12px 18px;font-size:15px;font-weight:700;color:#2B323D;font-family:"Barlow"}
.tally span u{text-decoration:none;display:inline-block;width:34px;border-bottom:2px solid #2B323D;margin:0 4px}
.tally span.t{background:#DC3F32;color:#fff;margin-left:auto}.tally span.t u{border-color:#fff;width:46px}
/* 直す順番 */
.ord{display:flex;gap:12px;margin-top:40px;align-items:stretch}
.ord>div{flex:1;background:#fff;border-radius:20px;padding:26px 20px;position:relative}
.ord>div:first-child{background:#DC3F32;color:#fff}
.ord small{font-family:"Barlow";font-weight:600;letter-spacing:.14em;font-size:13px;opacity:.7}
.ord b{display:block;font-size:20px;font-weight:800;margin:6px 0 8px;line-height:1.45}
.ord p{font-size:14px;line-height:1.8}
/* 最後 */
.last{background:#2B323D;color:#fff}
.last h2{color:#fff}
.last .lead{color:#e6e7e0}
.offer{display:grid;grid-template-columns:repeat(3,1fr);gap:20px;margin-top:40px}
.offer>div{background:#fff;color:#1d2430;border-radius:22px;padding:30px 28px}
.offer small{font-family:"Barlow";font-weight:600;letter-spacing:.16em;color:#DC3F32;font-size:13px}
.offer b{display:block;font-size:22px;font-weight:800;margin:8px 0 10px;color:#2B323D}
.offer p{font-size:15px;line-height:1.85}
.url{margin-top:36px;display:flex;gap:30px;align-items:center;font-size:17px;font-weight:700}
.url span{background:#DC3F32;border-radius:999px;padding:12px 30px;font-family:"Barlow";letter-spacing:.06em;font-size:20px}
.last .lg{height:26px;position:absolute;right:80px;bottom:44px}
"""


def tri(style, c=None):
    cc = f";--c:{c}" if c else ""
    return f'<div class="tri" style="{style}{cc}">{TRI}</div>'


def foot(n):
    return f'<div class="ft"><span>MICHINARI ｜ 問い合わせが来るホームページ チェックリスト</span><span>{n:02d}</span></div>'


def head(label):
    return f'<div class="hd"><span class="lb">{label}</span><img class="lg" src="../../images/logo-wordmark.webp" alt=""></div>'


pages = []
# 1 表紙
pages.append(f'''<section class="pg cover">
{tri("right:-120px;bottom:-160px;width:560px;height:560px;transform:rotate(-24deg)")}
{tri("right:300px;bottom:-40px;width:180px;height:180px;transform:rotate(14deg)", "#a8271e")}
{tri("right:480px;bottom:120px;width:90px;height:90px;transform:rotate(30deg)", "#F08A7E")}
<div class="num">30</div>
<span class="tag">FREE CHECKLIST</span>
<h1><small>30の質問で、今のホームページを見直す</small>問い合わせが来る<br>ホームページ チェックリスト</h1>
<p class="sub">はい・いいえで答えるだけ。所要時間はおよそ20分です。</p>
<div class="chips"><span>ゴール</span><span>伝わる</span><span>信頼</span><span>入口</span><span>見つかる</span><span>計測</span></div>
<img class="lg" src="../../images/logo-wordmark-white.webp" alt="MICHINARI">
</section>''')

# 2 使い方
pages.append(f'''<section class="pg">
{head("HOW TO USE")}
<h2>使い方は、<em>3つ</em>だけ。</h2>
<p class="lead">自社のホームページを、スマホとパソコンの両方で開きながら進めてください。</p>
<div class="steps">
<div><small>STEP 01</small><b>チェックする</b><p>30の項目を読み、できていれば□に印をつけます。迷ったら「できていない」にします。</p></div>
<div><small>STEP 02</small><b>数える</b><p>印の数を、章ごとと合計で数えます。最後のページで、合計点の見方を確かめます。</p></div>
<div><small>STEP 03</small><b>少ない章から直す</b><p>印の少ない章が、伸びしろです。「直す順番」のページを見て、手をつける場所を決めます。</p></div>
</div>
<p class="note">※ 社内の複数人でつけて見比べると、自社では気づきにくい点が見えてきます。</p>
{tri("right:-60px;bottom:-70px;width:200px;height:200px;transform:rotate(-20deg)")}
{foot(2)}
</section>''')

# 3 全体図
cells = "".join(f'<div><div class="k">{k}</div><div class="e">{e}</div><b>{t}</b></div>' for k, e, t, _, _ in CHAPTERS)
pages.append(f'''<section class="pg">
{head("OVERVIEW")}
<h2>ホームページは、<em>6つの段</em>でできています。</h2>
<p class="lead">ゴールを決め、伝え、信じてもらい、連絡してもらう。そのうえで、見つけてもらい、数字で直す。<br>どこか1つが欠けると、問い合わせは止まります。</p>
<div class="map">{cells}</div>
<div class="flow"><span>見つける・読む</span><i></i><span>問い合わせる</span></div>
{foot(3)}
</section>''')

# 4-9 各章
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

# 10 採点
pages.append(f'''<section class="pg">
{head("SCORE")}
<h2>合計の数で、<em>今の状態</em>が分かります。</h2>
<div class="score">
<div><div class="r">25–30<small>個</small></div><b>土台はできています</b><p>次は、見つけてもらう数を増やす段階です。E・Fの章を中心に、記事や広告で人を集め、数字を見ながら直していきます。</p></div>
<div><div class="r">18–24<small>個</small></div><b>あと一歩の状態です</b><p>人は来ているのに、問い合わせにつながっていない可能性があります。Dの入口とBの最初の画面から直すと、変化が出やすいです。</p></div>
<div><div class="r">0–17<small>個</small></div><b>見直しどきです</b><p>部分的に直すより、Aのゴール決めから組み立て直したほうが早いこともあります。まずは目標の件数を決めてください。</p></div>
</div>
<div class="tally">{"".join(f'<span>{c[0]}<u></u>/5</span>' for c in CHAPTERS)}<span class="t">合計<u></u>/ 30</span></div>
{foot(10)}
</section>''')

# 11 直す順番
ORD = [("FIRST", "A ゴール", "まず、増やしたいものと件数を決めます。ここが決まらないと、直す場所も決まりません。"),
       ("02", "D 入口", "出口に近いところから直すと、早く効きます。ボタンとフォームを整えます。"),
       ("03", "B 最初の画面", "最初の3秒で伝わるように、言葉を直します。"),
       ("04", "C 選ばれる理由", "比べられても選ばれる材料を足します。"),
       ("05", "F 計測", "直した結果が分かるように、数を取ります。"),
       ("06", "E 見つかる", "受け皿が整ってから、人を集めます。")]
od = "".join(f'<div><small>{a}</small><b>{b}</b><p>{c}</p></div>' for a, b, c in ORD)
pages.append(f'''<section class="pg">
{head("PRIORITY")}
<h2>直すのは、<em>ゴールを決めて、出口から</em>。</h2>
<p class="lead">人を集める前に、来た人が問い合わせできる状態をつくります。集客にお金をかけるのは、そのあとです。</p>
<div class="ord">{od}</div>
{foot(11)}
</section>''')

# 12 次の一歩
pages.append(f'''<section class="pg last">
{tri("right:-140px;top:-160px;width:520px;height:520px;transform:rotate(60deg)", "#DC3F32")}
<div class="hd"><span class="lb" style="color:#F08A7E">NEXT STEP</span></div>
<h2>チェックして迷ったら、<br>MICHINARIにご相談ください。</h2>
<p class="lead">売上の目標から逆算して、何を・どの順番で直すかを一緒に決めます。</p>
<div class="offer">
<div><small>FREE</small><b>無料初期解析</b><p>今のホームページと数字を拝見し、直す場所と費用の見積もりを3営業日でお出しします。</p></div>
<div><small>FREE</small><b>無料相談</b><p>オンラインで、今のお悩みを伺います。売り込みはしません。</p></div>
<div><small>LINE</small><b>LINEで相談</b><p>まずは気軽に聞いてみたい方は、公式LINEからどうぞ。</p></div>
</div>
<div class="url"><span>michinari-inc.jp</span>お問い合わせページから、お申し込みいただけます。</div>
<img class="lg" src="../../images/logo-wordmark-white.webp" alt="MICHINARI">
</section>''')

html = f'''<!doctype html><html lang="ja"><head><meta charset="utf-8"><title>問い合わせが来るホームページ チェックリスト｜MICHINARI</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Barlow:wght@600;700&family=Noto+Sans+JP:wght@500;700;800;900&display=block" rel="stylesheet">
<style>{CSS}</style></head><body>
{"".join(pages)}
</body></html>'''
open(os.path.join(HERE, "hp_checklist.html"), "w", encoding="utf-8").write(html)
print("pages", len(pages))
