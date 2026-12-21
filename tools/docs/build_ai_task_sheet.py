# 無料資料「AIで減らせる業務 書き出しシート」の原稿と見た目（書き込んで使うワークシート）。
# python3 tools/docs/build_ai_task_sheet.py → tools/docs/ai-task-sheet.html
# PDF と見本画像は node tools/docs/render_doc.js ai-task-sheet
from doc_base import *

DOC_TITLE[0] = "AIで減らせる業務 書き出しシート"

X = """
.steps>div{min-height:290px}.steps p{font-size:17px}
.two{display:grid;grid-template-columns:1fr 1fr;gap:22px;margin-top:34px}
.two>div{background:#fff;border-radius:22px;padding:30px 32px}
.two>div:last-child{background:#2B323D;color:#fff}
.two h3{font-size:22px;font-weight:900;margin-bottom:10px}
.two h3 small{display:block;font-family:"Barlow";font-weight:600;letter-spacing:.16em;color:#DC3F32;font-size:13px}
.two ul{list-style:none}
.two li{font-size:16.5px;line-height:1.7;padding:10px 0 10px 26px;position:relative;border-top:1px solid #e3e4dc}
.two>div:last-child li{border-color:#444b57}
.two li::before{content:"○";position:absolute;left:0;top:9px;color:#DC3F32;font-weight:900}
.two>div:last-child li::before{content:"△";color:#F08A7E}
.ws{width:100%;border-collapse:collapse;margin-top:20px;background:#fff;border-radius:14px;overflow:hidden}
.ws th{background:#2B323D;color:#fff;font-size:13.5px;font-weight:700;padding:11px 12px;text-align:left;letter-spacing:.04em}
.ws td{border-bottom:1px solid #e3e4dc;border-right:1px solid #eef0ea;height:42px;padding:6px 12px;font-size:15px;color:#2B323D}
.ws td:last-child{border-right:0}
.ws td.n{width:44px;font-family:"Barlow";font-weight:700;color:#DC3F32;text-align:center}
.ws td.u{color:#9aa0a8;font-size:12.5px;text-align:right}
.ws.ex td{color:#1d2430;font-weight:500}
.ws .mk{display:inline-block;background:#DC3F32;color:#fff;border-radius:999px;font-size:12px;font-weight:700;padding:2px 10px}
.ws .mk.g{background:#9aa0a8}.ws .mk.n{background:#2B323D}
.hint{margin-top:14px;font-size:14px;color:#6d7480}
.quad{display:grid;grid-template-columns:60px 1fr 1fr;grid-template-rows:200px 200px 30px;gap:12px;margin-top:26px}
.quad .ax{font-size:13.5px;font-weight:800;color:#6d7480;display:flex;align-items:center;justify-content:center;text-align:center}
.quad .ay{writing-mode:vertical-rl;text-orientation:upright;letter-spacing:.1em}
.quad .q{background:#fff;border-radius:20px;padding:24px 26px;position:relative}
.quad .q small{font-family:"Barlow";font-weight:700;letter-spacing:.14em;font-size:13px;color:#DC3F32}
.quad .q b{display:block;font-size:22px;font-weight:900;margin:4px 0 8px;color:#2B323D}
.quad .q p{font-size:15px;line-height:1.75}
.quad .q.top{background:#DC3F32;color:#fff}.quad .q.top b,.quad .q.top small{color:#fff}
.quad .q.dk{background:#2B323D;color:#fff}.quad .q.dk b{color:#fff}.quad .q.dk small{color:#F08A7E}
.ten{display:grid;grid-template-columns:1fr 1fr;gap:10px 16px;margin-top:26px}
.ten>div{background:#fff;border-radius:14px;padding:14px 20px;display:grid;grid-template-columns:40px 1fr;gap:2px 10px;align-items:start}
.ten .n{grid-row:1/3;font-family:"Barlow";font-weight:700;font-size:26px;color:#DC3F32;line-height:1.1}
.ten>div{padding:17px 22px}.ten b{font-size:18px;font-weight:800;color:#2B323D}
.ten p{font-size:15px;line-height:1.6;color:#3a414c}
.rules{display:grid;grid-template-columns:repeat(2,1fr);gap:16px;margin-top:34px}
.rules>div{background:#fff;border-radius:18px;padding:28px 30px;display:grid;grid-template-columns:56px 1fr;gap:4px 16px;align-items:start}
.rules .n{grid-row:1/3;font-family:"Barlow";font-weight:700;font-size:42px;line-height:1;color:#DC3F32}
.rules b{font-size:21px;font-weight:800;color:#2B323D}
.rules p{font-size:16px;line-height:1.75}
.plan{display:grid;grid-template-columns:repeat(2,1fr);gap:14px;margin-top:26px}
.plan>div{background:#fff;border-radius:16px;padding:16px 22px 20px}
.plan>div.w{grid-column:1/3}
.plan small{font-size:13px;font-weight:800;color:#DC3F32}
.plan .ln{height:38px;border-bottom:1.5px dashed #c9ccc2}
.plan .bf{display:flex;gap:16px;align-items:flex-end;margin-top:6px}
.plan .bf span{font-size:14px;font-weight:700;color:#6d7480}
.plan .bf i{flex:1;height:34px;border-bottom:1.5px dashed #c9ccc2}
.plan .ck{display:flex;gap:28px;margin-top:12px;font-size:16px;font-weight:700}
.plan .ck span::before{content:"";display:inline-block;width:18px;height:18px;border:2.5px solid #2B323D;border-radius:5px;vertical-align:-3px;margin-right:8px}
"""

pages = []
pages.append(f'''<section class="pg cover">
{tri("right:-120px;bottom:-160px;width:560px;height:560px;transform:rotate(-24deg)")}
{tri("right:300px;bottom:-40px;width:180px;height:180px;transform:rotate(14deg)", "#a8271e")}
{tri("right:480px;bottom:120px;width:90px;height:90px;transform:rotate(30deg)", "#F08A7E")}
<div class="num">AI</div>
<span class="tag">FREE WORKSHEET</span>
<h1><small>書き出して、仕分けて、1つ試す</small>AIで減らせる業務<br>書き出しシート</h1>
<p class="sub">社内の業務を書き出して、AIに任せられるところを見つけるためのシートです。</p>
<div class="chips"><span>書き出す</span><span>仕分ける</span><span>1つ試す</span></div>
<img class="lg" src="../../images/logo-wordmark-white.webp" alt="MICHINARI">
</section>''')

pages.append(f'''<section class="pg">
{head("HOW TO USE")}
<h2>使い方は、<em>3つ</em>だけ。</h2>
<p class="lead">印刷して手で書いても、画面を見ながら表計算ソフトに写しても使えます。所要時間は30分ほどです。</p>
<div class="steps">
<div><small>STEP 01</small><b>書き出す</b><p>1週間にやっている業務を、思いつくまま書き出します。小さな作業ほど書き残してください。</p></div>
<div><small>STEP 02</small><b>仕分ける</b><p>「時間がかかる」と「やり方が決まっている」の2つで仕分けて、AIに任せる候補を選びます。</p></div>
<div><small>STEP 03</small><b>1つ試す</b><p>候補の中から1つだけ選び、2週間試します。結果を時間で比べて、続けるか決めます。</p></div>
</div>
{tri("right:-60px;bottom:-70px;width:200px;height:200px;transform:rotate(-20deg)")}
{foot(2)}
</section>''')

pages.append(f'''<section class="pg">
{head("BASICS")}
<h2>AIが<em>得意なこと</em>・苦手なこと。</h2>
<p class="lead">AIは「下書き」と「まとめ」が得意です。最後の判断と確認は、人がします。</p>
<div class="two">
<div><h3><small>GOOD</small>得意なこと</h3><ul><li>文章の下書き（メール・提案書・記事・投稿）</li><li>長い文章や会議の記録を、短くまとめる</li><li>決まった形の表や書類に、情報を整える</li><li>アイデアや案を、たくさん出す</li><li>言い換え・敬語の直し・翻訳</li></ul></div>
<div><h3><small>CAREFUL</small>苦手・注意が要ること</h3><ul><li>最新の情報や、社内だけの事情を正しく知ること</li><li>数字や事実の正しさを保証すること</li><li>お客さまや社員の気持ちに配慮した最終判断</li><li>責任をともなう決定（契約・金額・採用の可否）</li><li>個人情報や秘密情報の扱い</li></ul></div>
</div>
{foot(3)}
</section>''')

rows = "".join(f'<tr><td class="n">{i+1:02d}</td><td></td><td></td><td class="u">分</td><td class="u">時間</td><td></td></tr>' for i in range(8))
pages.append(f'''<section class="pg">
{head("STEP 01 ／ WORKSHEET")}
<h2>1週間の業務を<em>書き出す</em>。</h2>
<table class="ws"><thead><tr><th></th><th style="width:30%">業務の名前</th><th style="width:16%">回数（週）</th><th style="width:14%">1回の時間</th><th style="width:14%">月の合計</th><th>やり方は決まっている？（はい・いいえ）</th></tr></thead><tbody>{rows}</tbody></table>
<p class="hint">※ 月の合計 ＝ 回数（週）× 1回の時間 × 4。書き切れない場合は、このページを複数枚使ってください。</p>
{foot(4)}
</section>''')

EX = [("会議の議事録づくり", "3回", "40", "8.0", "はい", "AI"), ("見積書・提案書のたたき台", "4回", "60", "16.0", "はい", "AI"),
      ("問い合わせへの返信", "15回", "10", "10.0", "はい", "AI"), ("日報・週報のまとめ", "5回", "20", "6.7", "はい", "AI"),
      ("SNS・ブログの投稿文", "3回", "45", "9.0", "いいえ", "半分"), ("お客さまとの打ち合わせ", "6回", "60", "24.0", "いいえ", "人"),
      ("売上の集計と報告", "1回", "120", "8.0", "はい", "AI"), ("採用の面接", "2回", "60", "8.0", "いいえ", "人")]
mk = {"AI": '<span class="mk">AIに任せる</span>', "半分": '<span class="mk g">下書きだけAI</span>', "人": '<span class="mk n">人がやる</span>'}
ex = "".join(f'<tr><td class="n">{i+1:02d}</td><td>{a}</td><td>{b}</td><td>{c}分</td><td>{d}時間</td><td>{e}　{mk[f]}</td></tr>' for i, (a, b, c, d, e, f) in enumerate(EX))
pages.append(f'''<section class="pg">
{head("EXAMPLE")}
<h2>記入例：<em>月に約50時間</em>がAIの候補に。</h2>
<table class="ws ex"><thead><tr><th></th><th style="width:30%">業務の名前</th><th style="width:16%">回数（週）</th><th style="width:14%">1回の時間</th><th style="width:14%">月の合計</th><th>やり方は決まっている？ → 仕分け</th></tr></thead><tbody>{ex}</tbody></table>
<p class="hint">※ 数字は記入の例です。「AIに任せる」の合計（8＋16＋10＋6.7＋8）で、月に約49時間がAIの候補になります。</p>
{foot(5)}
</section>''')

pages.append(f'''<section class="pg">
{head("STEP 02 ／ SORT")}
<h2>2つの軸で、<em>仕分ける</em>。</h2>
<div class="quad">
<div class="ax ay">時間がかかる</div>
<div class="q top"><small>FIRST</small><b>まず任せる</b><p>時間がかかり、やり方も決まっている業務。いちばん効果が大きい場所です。例：議事録、見積書のたたき台、集計</p></div>
<div class="q dk"><small>HALF</small><b>下書きだけ任せる</b><p>時間はかかるが、毎回考えることが違う業務。AIに下書きさせ、人が仕上げます。例：提案書、記事</p></div>
<div class="ax ay">時間は短い</div>
<div class="q"><small>LATER</small><b>まとめて任せる</b><p>1回は短いが、やり方が決まっている業務。回数が多ければ候補にします。例：定型メールの返信</p></div>
<div class="q"><small>KEEP</small><b>人がやる</b><p>短く、毎回判断が要る業務。無理にAIを使わず、そのまま人がやります。例：面談、最終の判断</p></div>
<div></div><div class="ax">← やり方が決まっている</div><div class="ax">毎回考えることが違う →</div>
</div>
{foot(6)}
</section>''')

TEN = [("議事録", "録音や文字起こしから、決まったこと・宿題・期限をまとめる"), ("見積書・提案書", "過去の書類を元に、たたき台をつくる"),
       ("問い合わせの返信", "よくある質問への返信文を下書きする"), ("日報・週報", "箇条書きのメモを、読みやすい報告にまとめる"),
       ("記事・投稿", "見出しと構成、下書きをつくる"), ("売上・数字の集計", "表の整理や、集計の手順づくりを手伝わせる"),
       ("社内マニュアル", "手順のメモを、誰でも読めるマニュアルにする"), ("求人原稿", "仕事内容のメモから、求人の文章を下書きする"),
       ("メールの言い換え", "伝えにくい内容を、ていねいな文章に直す"), ("調べものの下調べ", "論点を洗い出し、何を調べるべきかを整理する")]
ten = "".join(f'<div><span class="n">{i+1:02d}</span><b>{a}</b><p>{b}</p></div>' for i, (a, b) in enumerate(TEN))
pages.append(f'''<section class="pg">
{head("IDEAS")}
<h2>よく減らせる<em>業務10</em>。</h2>
<div class="ten">{ten}</div>
{foot(7)}
</section>''')

pages.append(f'''<section class="pg">
{head("RULES")}
<h2>試す前に決める、<em>4つのルール</em>。</h2>
<p class="lead">AIを安心して使うために、社内で最低限のルールを決めてから始めます。</p>
<div class="rules">
<div><span class="n">01</span><b>個人情報は入れない</b><p>お客さまの名前・連絡先・社員の情報は、伏せ字にしてから使います。</p></div>
<div><span class="n">02</span><b>最後は人が確認する</b><p>AIの文章や数字は、そのまま外に出さず、必ず人が読んでから使います。</p></div>
<div><span class="n">03</span><b>使ってよい道具を決める</b><p>会社として使うAIの道具と、使う人を決めておきます。</p></div>
<div><span class="n">04</span><b>うまくいった指示を残す</b><p>よく使う頼み方は、社内で共有して誰でも使えるようにします。</p></div>
</div>
{foot(8)}
</section>''')

pages.append(f'''<section class="pg">
{head("STEP 03 ／ PLAN")}
<h2>1つだけ選んで、<em>2週間試す</em>。</h2>
<div class="plan">
<div><small>試す業務</small><div class="ln"></div></div>
<div><small>使うAIの道具</small><div class="ln"></div></div>
<div><small>担当する人</small><div class="ln"></div></div>
<div><small>試す期間</small><div class="bf"><i></i><span>月</span><i></i><span>日 〜</span><i></i><span>月</span><i></i><span>日</span></div></div>
<div><small>今の時間（1回あたり）</small><div class="bf"><i></i><span>分</span></div></div>
<div><small>2週間後の時間（1回あたり）</small><div class="bf"><i></i><span>分</span></div></div>
<div class="w"><small>2週間後の判断</small><div class="ck"><span>このまま続ける</span><span>やり方を直して続ける</span><span>やめて、次の業務を試す</span></div></div>
</div>
{foot(9)}
</section>''')

pages.append(last_page("AIで減らした時間を、<br>売上につながる仕事へ。", "MICHINARIは、AIによる業務改善と社内で使いこなすための仕組みづくりを支援します。"))

build("ai-task-sheet", "AIで減らせる業務 書き出しシート", pages, X)
