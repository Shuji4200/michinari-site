# 無料資料「AIO・AEO・LLMOとは？ AI検索時代の 見つけてもらい方ガイド」の原稿と見た目。
# python3 tools/docs/build_ai_search_guide.py → tools/docs/ai-search-guide.html
# PDF と見本画像は node tools/docs/render_doc.js ai-search-guide
# 見た目は build_japan_entry_guide.py と同じ部品。数字はすべて出典つき（2026-12-25 確認）。
# 言葉の整理：AIO＝AI検索全体への最適化（GEOとほぼ同じ）、AEO＝質問への答えとして引用される、LLMO＝AIに会社とサービスを正しく理解・紹介してもらう。
# GoogleはAI向けの特別な対策は不要、SEOの基本が土台としている（Google 検索セントラル「AI 機能とウェブサイト」）。
from doc_base import *


DOC_TITLE[0] = "AIO・AEO・LLMOとは？ AI検索時代の見つけてもらい方ガイド"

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


X += """
.w4{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin-top:30px}
.w4>div{background:#fff;border-radius:20px;padding:24px 22px;min-height:330px}
.w4>div.dk{background:#2B323D;color:#fff}
.w4 .ab{font-family:"Barlow";font-weight:700;font-size:46px;color:#DC3F32;line-height:1}
.w4 .fn{font-family:"Barlow";font-weight:600;font-size:14px;color:#6d7480;margin-top:4px}.w4 .dk .fn{color:#c9ccd2}
.w4 b{display:block;font-size:19px;font-weight:900;margin:14px 0 10px;line-height:1.5}
.w4 p{font-size:15px;line-height:1.75}
.w4 .t{margin-top:12px;font-size:13.5px;font-weight:800;color:#3a414c;border-top:1px solid #e3e4dc;padding-top:10px;line-height:1.6}.w4 .dk .t{color:#fff;border-color:#444b57}
.lay{margin-top:28px;display:grid;gap:10px}
.lay>div{border-radius:18px;padding:18px 28px;display:grid;grid-template-columns:260px 1fr;gap:24px;align-items:center;background:#fff}
.lay b{font-size:21px;font-weight:900;color:#2B323D}.lay small{display:block;font-family:"Barlow";font-weight:700;color:#DC3F32;letter-spacing:.1em;font-size:14px}
.lay p{font-size:16px;line-height:1.7}
.lay>div.base{background:#2B323D;color:#fff}.lay>div.base b{color:#fff}.lay>div.base small{color:#F08A7E}
.ck{display:grid;grid-template-columns:1fr 1fr;gap:10px 18px;margin-top:26px}
.ck>div{background:#fff;border-radius:14px;padding:13px 20px 13px 58px;position:relative;font-size:16px;line-height:1.6}
.ck>div::before{content:"";position:absolute;left:20px;top:15px;width:22px;height:22px;border:2.5px solid #DC3F32;border-radius:5px}
.ck b{font-weight:900;color:#2B323D}
"""
SRC_PEW = "出典：Pew Research Center「Google users are less likely to click on links when an AI summary appears in the results」（2025年7月22日。米国の成人900人の2025年3月の閲覧データ、68,879件の検索を分析）"
SRC_GG = "出典：Google 検索セントラル「AI 機能とウェブサイト」（2026年12月確認）"

P.append(f'''<section class="pg cover">
{tri("right:-120px;bottom:-160px;width:560px;height:560px;transform:rotate(-24deg)")}
{tri("right:300px;bottom:-40px;width:180px;height:180px;transform:rotate(14deg)", "#a8271e")}
{tri("right:480px;bottom:120px;width:90px;height:90px;transform:rotate(30deg)", "#F08A7E")}
<div class="num">AI</div>
<span class="tag">FREE GUIDE</span>
<h1><small>検索だけでなく、AIにも見つけてもらう</small>AIO・AEO・LLMOとは？<br>AI検索時代の見つけてもらい方</h1>
<p class="sub">よく聞く3つの言葉のちがいと、今日からできる対策を、図でまとめました。</p>
<div class="chips"><span>言葉のちがい</span><span>土台はSEO</span><span>10のチェック</span><span>測り方</span></div>
<img class="lg" src="../../images/logo-wordmark-white.webp" alt="MICHINARI">
</section>''')

pg("SUMMARY", "この資料で、お伝えしたいこと。", '''<div class="sum">
<div><b>調べ方が変わった</b><p>Googleの検索結果に「AI による概要」が出るようになり、ChatGPTなどのAIに直接たずねる人も増えています。</p></div>
<div><b>言葉は3つ、土台は1つ</b><p>AIO・AEO・LLMOは呼び方こそ違いますが、どれも「SEOの基本」の上に乗っています。裏技はありません。</p></div>
<div><b>選ばれる情報の条件</b><p>AIが答えに使うのは、自社にしかない事実や数字、質問への短い答え、はっきりした会社の情報です。</p></div>
<div><b>まず10個を確かめる</b><p>8ページのチェックで、今のホームページと記事に足りないところが分かります。</p></div>
</div>''')

pg("CHANGE", "AIの答えが出ると、<em>クリックは約半分</em>に。", f'''<div class="g3">
<div class="k"><small>CLICK</small><p class="big">15<small>%</small></p><b>AIの要約が出ない検索</b><p>検索結果のリンクがクリックされた割合</p></div>
<div class="k dk"><small>CLICK</small><p class="big">8<small>%</small></p><b>AIの要約が出た検索</b><p>リンクがクリックされた割合。要約の中のリンクは1%</p></div>
<div class="k"><small>SHARE</small><p class="big">18<small>%</small></p><b>AIの要約が出た検索の割合</b><p>調べた検索全体のうち、AIの要約が出たもの</p></div>
</div>
<p class="note">日本でも、Googleの「AI モード」が2025年9月9日から日本語で使えるようになりました（Google 公式ブログ）。検索で上位に出るだけでなく、AIの答えの中で紹介されるかどうかも、見つけてもらう入口になっています。</p>
<p class="src">{SRC_PEW}。数字は米国の調査で、日本の数字ではありません。</p>''')

pg("WORDS", "3つの言葉は、<em>ねらう場所</em>が少しずつ違う。", '''<div class="w4">
<div><p class="ab">SEO</p><p class="fn">Search Engine Optimization</p><b>検索の結果で、上位に出る</b><p>Googleなどで検索した人に、自社のページを見つけてもらうための取り組み。</p><p class="t">見る数字：順位・表示回数・クリック</p></div>
<div class="dk"><p class="ab">AIO</p><p class="fn">AI Optimization</p><b>AIの検索で、参照される</b><p>Googleの「AI による概要」「AI モード」やChatGPTの検索などで、自社の情報が使われ、紹介されるようにする取り組みの総称。GEOとも呼ばれます。</p><p class="t">見る数字：AIでの引用・紹介・AIからの訪問</p></div>
<div><p class="ab">AEO</p><p class="fn">Answer Engine Optimization</p><b>質問への答えとして、引用される</b><p>「〜とは？」「いくら？」といった質問に、短くはっきり答える形でページを書き、答えの根拠として使われるようにする。</p><p class="t">見る数字：よくある質問・比較表の引用</p></div>
<div><p class="ab">LLMO</p><p class="fn">Large Language Model Optimization</p><b>AIに、会社を正しく知ってもらう</b><p>ChatGPTなどのAIが、会社名・サービス・強みを正しく理解し、たずねられたときに紹介できるようにする。</p><p class="t">見る数字：AIに聞いたときの紹介のされ方</p></div>
</div>
<p class="note">呼び方や範囲は、会社や記事によって少しずつ違います。この資料では、上のように整理しています。</p>''')

pg("BASE", "どれも、<em>SEOの土台</em>の上に乗っている。", f'''<div class="lay">
<div><div><small>LLMO</small><b>AIに正しく知ってもらう</b></div><p>会社名・サービス名・所在地・強みを、どこでも同じ書き方でそろえる。外のサイトでも紹介してもらう。</p></div>
<div><div><small>AEO</small><b>質問に答える形にする</b></div><p>よくある質問、比較表、手順を、見出しと短い答えで書く。</p></div>
<div><div><small>AIO</small><b>AIの検索に使われる</b></div><p>自社にしかない事実・数字・事例を入れ、「この会社に聞けば分かる」と思われる中身にする。</p></div>
<div class="base"><div><small>SEO</small><b>検索に正しく登録される</b></div><p>ページが検索に登録され、読みやすく整理されていること。ここが崩れていると、上の3つは効きません。</p></div>
</div>
<p class="note">Googleは、AIの機能に表示されるために特別な最適化は要らず、これまでのSEOの基本がそのまま当てはまるとしています。</p>
<p class="src">{SRC_GG}</p>''')

pg("GOOGLE", "Googleが言っていること：<em>裏技はいらない</em>。", f'''<div class="g2">
<div class="k"><small>DO</small><b>やること</b><ul><li>体験や専門性にもとづく、独自で役に立つ中身</li><li>見出しと段落で、人が読みやすく整理する</li><li>情報を正確に、新しく保つ</li><li>関係のある画像や動画を入れる</li><li>Googleビジネスプロフィールを整える（お店・地域の会社）</li><li>Search Consoleで結果を確かめる</li></ul></div>
<div class="k dk"><small>DON'T</small><b>要らない・逆効果なこと</b><ul><li>AI向けの特別なファイルや書き方</li><li>AIのために文章を細かく分けて書き直す</li><li>自作自演の口コミや言及を集める</li><li>AIで記事を大量につくって並べる（スパム扱いになる）</li></ul></div>
</div>
<p class="note">「AIOの裏技」をうたうサービスには注意が必要です。まずは、ふつうのSEOの点検から始めるのが近道です。</p>
<p class="src">{SRC_GG}。表は資料用に言いかえています。</p>''')

pg("CHOSEN", "AIに選ばれる情報には、<em>4つの共通点</em>がある。", '''<div class="st" style="grid-template-columns:repeat(4,1fr)">
<div><p class="n">01</p><b>自社にしかない事実</b><p>自社で集めた数字、お客さまの声、実際にやってみた結果。どこにでもある説明の言いかえは、選ばれにくくなります。</p><small>例：問い合わせ100件の内訳</small></div>
<div><p class="n">02</p><b>質問への短い答え</b><p>見出しを質問の形にし、最初の2〜3行で答える。そのあとに理由と例を書きます。</p><small>例：よくある質問・比較表</small></div>
<div><p class="n">03</p><b>はっきりした会社の情報</b><p>誰が書いたか、どんな会社か、どこにあるか。会社名やサービス名の書き方を、どこでもそろえます。</p><small>例：会社概要・筆者の紹介</small></div>
<div><p class="n">04</p><b>外での紹介</b><p>取材記事、プレスリリース、業界のサイトなど、自社の外で名前が出ていること。</p><small>例：調査の発表・寄稿</small></div>
</div>
<p class="note">1〜3は自社のホームページと記事で、4は外への発信で増やします。</p>''')

pg("CHECK", "今日からできる、<em>10のチェック</em>。", '''<div class="ck">
<div><b>検索に登録されているか</b>（Search Consoleで確認）</div>
<div><b>会社名・サービス名</b>の書き方が、どこでも同じか</div>
<div><b>会社概要</b>に、所在地・代表・事業内容があるか</div>
<div><b>記事の筆者</b>と、その経験が書いてあるか</div>
<div>見出しが<b>質問の形</b>になっているか</div>
<div>最初の2〜3行で<b>答え</b>を書いているか</div>
<div><b>よくある質問</b>と<b>比較表</b>があるか</div>
<div><b>自社の数字や事例</b>が1つ以上入っているか</div>
<div>情報が<b>新しい</b>か（日付・料金・制度）</div>
<div><b>Googleビジネスプロフィール</b>が整っているか</div>
</div>
<p class="note">いくつ当てはまりましたか。7つ以上なら土台はできています。足りないところから順に直していきます。</p>''')

pg("MEASURE", "結果は、<em>3つの方法</em>で確かめる。", '''<div class="flowr">
<div><small>01</small><b>Search Console</b><p>検索での表示回数とクリックを見ます。AIの機能での表示を確かめるレポートもあります。</p></div><i></i>
<div><small>02</small><b>アクセス解析（GA4）</b><p>chatgpt.com などAIのサービスから来た訪問を、参照元で分けて数えます。</p></div><i></i>
<div class="dk"><small>03</small><b>AIに聞いてみる</b><p>「〇〇の会社のおすすめは？」のような質問を毎月同じ形で聞き、自社が紹介されるか、内容が正しいかを記録します。</p></div>
</div>
<p class="note">AIの答えは聞くたびに変わります。1回の結果で判断せず、同じ質問を続けて記録して、流れを見ます。</p>''')

pg("MICHINARI", "MICHINARIの<em>SEO記事</em>で、まとめて対応します。", tb(["すること", "中身", "進め方"],
  [["キーワードの設計", "検索する言葉と、AIにたずねられる質問の両方から、書くことを決める", "はじめに"],
   ["記事の構成と執筆", "質問の見出しと短い答え、よくある質問、比較表の形で書く", "毎月"],
   ["一次情報を入れる", "お客さまの数字・事例・声を聞き取り、記事に入れる", "ご希望に合わせて"],
   ["会社の情報をそろえる", "会社概要・筆者紹介・会社名の書き方をそろえる", "ご希望に合わせて"],
   ["AI検索での確認", "AIでの紹介のされ方とAIからの訪問を、毎月確かめて直す", "ご希望に合わせて"]], me=2)
 + '<p class="note">費用は、課題・範囲・期間を伺って個別にお見積りします。今の記事とホームページの点検（無料の初期解析）から始められます。</p>')

pg("FAQ", "よくあるご質問", '''<div class="qa">
<div><b>SEOはもう古いのですか？</b><p>いいえ。AIの検索も、検索に登録されたページをもとに答えをつくります。SEOはこれまで以上に土台になります。</p></div>
<div><b>AIO・LLMOの対策だけ頼めますか？</b><p>中身はSEOと重なるので、記事とあわせて進めます。まずは今の記事とホームページの点検からお受けします。</p></div>
<div><b>AIの答えに必ず出られますか？</b><p>お約束はできません。AIの答えは聞くたびに変わります。出やすくなる形に整え、結果を毎月確かめます。</p></div>
<div><b>どれくらいで変わりますか？</b><p>検索と同じく、数か月はかかります。3〜6か月を目安に続けることをおすすめしています。</p></div>
</div>''')

P.append(last_page("AIにも、お客さまにも見つけてもらう。", "今の記事とホームページを点検し、何から直すとよいかをお伝えします。"))
build("ai-search-guide", "AIO・AEO・LLMOとは？ AI検索時代の見つけてもらい方ガイド", P, X)
