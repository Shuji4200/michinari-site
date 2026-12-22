// FDMの図（コラム・サービスページ・資料で共通）を作る：node tools/figs/render_fdm.js
// /tmp にPNGを出すので、続けて python3 tools/figs/to_webp.py で images/column/*.webp にする
const { chromium } = require('playwright');
const path = require('path');
const css = `
*{margin:0;padding:0;box-sizing:border-box}
body{width:1600px;background:#F3F1EC;font-family:'Noto Sans JP',sans-serif;color:#0B1423;padding:64px 72px;letter-spacing:.02em}
h1{font-size:44px;font-weight:900;line-height:1.4}h1 em{font-style:normal;color:#DC3F32}
.sub{font-size:24px;color:#4a5160;margin-top:8px;font-weight:500}
.cols{display:grid;grid-template-columns:repeat(3,1fr);gap:28px;margin-top:44px}
.c{background:#fff;border-radius:24px;padding:36px 34px}
.c.me{background:#0B1423;color:#fff}
.c h2{font-size:33px;font-weight:900}.c small{display:block;font-size:22px;color:#5b6270;font-weight:500;margin-top:4px}
.c.me small{color:#c8ccd5}
.fl{margin-top:26px;display:grid;gap:14px}
.fl div{border-radius:14px;padding:18px 22px;font-size:25px;font-weight:700;background:#F3F1EC;line-height:1.5}
.c.me .fl div{background:#1d2a40}
.rs{margin-top:24px;font-size:23px;font-weight:700;color:#4a5160}.rs b{display:block;font-size:30px;font-weight:900;color:#0B1423;line-height:1.45}
.c.me .rs{color:#c8ccd5}.c.me .rs b{color:#fff}
.st{display:grid;grid-template-columns:repeat(4,1fr);gap:18px;align-items:end;margin-top:36px}
.s{border-radius:22px;padding:30px 28px;background:#fff;display:flex;flex-direction:column}
.s .n{font-size:23px;font-weight:700;color:#DC3F32}.s .p{font-size:50px;font-weight:900;font-family:Barlow,'Noto Sans JP';line-height:1.25}
.s .p small{font-size:26px;font-weight:800}.s .h{font-size:22px;font-weight:700;color:#4a5160;margin-bottom:14px}
.s li{list-style:none;font-size:23px;line-height:1.55;font-weight:500;padding:7px 0;border-top:1px solid #e2dfd6}
.s.d{background:#0B1423;color:#fff}.s.d .n{color:#F08A7E}.s.d .h{color:#c8ccd5}.s.d li{border-color:#2b3950}
.s.w{background:transparent;border:3px dashed #a9adb6}
.nt{font-size:21px;color:#5b6270;margin-top:26px;font-weight:500}
.day{margin-top:40px;display:grid;gap:14px}
.day>div{display:grid;grid-template-columns:190px 330px 1fr;gap:26px;align-items:center;background:#fff;border-radius:18px;padding:22px 32px}
.day .t{font-family:Barlow;font-weight:700;font-size:34px;color:#DC3F32}.day b{font-size:28px;font-weight:900}.day p{font-size:24px;line-height:1.55;font-weight:500}
.bars{margin-top:34px;display:grid;gap:12px}
.b{display:grid;grid-template-columns:430px 1fr;gap:24px;align-items:center;font-size:24px;font-weight:700}
.b .tr{position:relative;height:44px}
.b .z{position:absolute;top:0;bottom:0;left:0;border-radius:0 10px 10px 0;background:#b9bcc4}
.hd{margin-top:36px;display:grid;grid-template-columns:repeat(5,1fr);gap:18px}
.hd[style]{grid-template-columns:repeat(var(--n),1fr)}.hd strong{font-weight:800;color:#DC3F32}.hd .on strong{color:#F08A7E}
.hd>div{background:#fff;border-radius:22px;padding:30px 24px}.hd i{font-style:normal;font-family:Barlow;font-weight:700;font-size:46px;color:#DC3F32;line-height:1;display:block}
.hd b{display:block;font-size:27px;font-weight:900;line-height:1.45;margin:14px 0 10px;word-break:auto-phrase}.hd p{font-size:21px;line-height:1.6;color:#4a5160;font-weight:500}
.hd>div:last-child{background:#0B1423;color:#fff}.hd>div:last-child p{color:#c8ccd5}
.hd-e>div:last-child{background:#fff;color:#0B1423}.hd-e>div:last-child p{color:#4a5160}.hd-e>div.on{background:#0B1423;color:#fff}.hd-e>div.on p{color:#c8ccd5}
.cl{margin-top:34px;display:grid;gap:18px}.cl>div{display:grid;grid-template-columns:330px 1fr 60px 1fr 60px 1fr;align-items:center;background:#fff;border-radius:22px;padding:26px 34px;gap:10px}
.cl h2{font-size:27px;font-weight:900;line-height:1.4}.cl p{text-align:center;font-size:23px;font-weight:700;color:#4a5160}.cl p b{display:block;font-size:46px;font-weight:900;color:#0B1423;font-family:Barlow,'Noto Sans JP';line-height:1.2}.cl p b.r{color:#DC3F32}
.cl u{text-decoration:none;justify-self:center;border-left:22px solid #b9bcc4;border-top:15px solid transparent;border-bottom:15px solid transparent}
.cl .me{background:#0B1423;color:#fff}.cl .me p{color:#c8ccd5}.cl .me p b{color:#fff}.cl .me p b.r{color:#F08A7E}
.b.me .z{background:#DC3F32}.b .v{position:absolute;top:50%;transform:translateY(-50%);white-space:nowrap;font-size:23px}
.tree{margin-top:40px;display:grid;grid-template-columns:1fr 210px 1fr;gap:0}.tree>div{border-radius:22px;padding:30px 34px;background:#fff}
.tree small{display:block;font-size:22px;font-weight:700;color:#DC3F32}.tree s{display:none;text-decoration:none}.tree b,.tree p{word-break:auto-phrase}.tree b{display:block;font-size:31px;font-weight:900;line-height:1.45}.tree p{font-size:23px;line-height:1.6;font-weight:500;color:#4a5160;margin-top:6px}
.tree .a{background:#0B1423;color:#fff}.tree .a small{color:#F08A7E}.tree .a p{color:#c8ccd5}
.tree i,.tree u{font-style:normal;text-decoration:none;display:flex;align-items:center;justify-content:center;gap:12px;font-size:25px;font-weight:800;color:#0B1423}
.tree i::after,.tree u::after{content:"";border-left:20px solid #DC3F32;border-top:13px solid transparent;border-bottom:13px solid transparent}
.tree u{grid-column:1;height:74px}.tree u::after{border:0;border-top:20px solid #DC3F32;border-left:13px solid transparent;border-right:13px solid transparent}
`;
// スマホ用：縦に並べて文字を大きく（images/column/fdm-*-sp.webp）
const sp = `
body{width:760px;padding:44px 36px}h1{font-size:46px;word-break:auto-phrase}.sub{font-size:27px}
.cols,.st{grid-template-columns:1fr;gap:22px}.c,.s{padding:32px 34px;min-height:0!important}
.c h2{font-size:40px}.c small{font-size:28px}.fl div{font-size:30px}.rs{font-size:28px}.rs b{font-size:36px}
.s .n{font-size:32px}.s .p{font-size:62px}.s .p small{font-size:34px}.s .h{font-size:28px}.s li{font-size:30px}
.nt{font-size:25px}.day>div{grid-template-columns:140px 1fr;gap:4px 22px}.day .t{font-size:33px;white-space:nowrap;grid-row:1/3}.day p,.hd p,.nt,.sub{word-break:auto-phrase}.day b{font-size:33px}.day p{font-size:28px}
.hd,.hd[style]{grid-template-columns:1fr}.hd>div{display:grid;grid-template-columns:70px 1fr;gap:2px 14px;padding:28px 30px}.hd i{grid-row:1/3;font-size:56px}.hd b{font-size:33px;margin:0}.hd p{font-size:27px}
.cl>div{grid-template-columns:1fr 34px 1fr 34px 1fr;padding:28px 22px;gap:14px 4px}.cl h2{grid-column:1/-1;font-size:33px}.cl p{font-size:25px}.cl p b{font-size:50px}.cl u{border-left-width:16px}
.b{grid-template-columns:1fr;gap:4px;font-size:29px}.b .v{font-size:27px}.bars{gap:18px}
.tree{grid-template-columns:1fr}.tree i,.tree u{height:76px;font-size:30px}.tree i::after{border:0;border-top:20px solid #DC3F32;border-left:13px solid transparent;border-right:13px solid transparent}
.tree s{display:inline}.tree span{display:none}.tree i,.tree u{gap:4px}.tree i::after,.tree u::after{margin-left:10px}.tree small{font-size:27px}.tree b{font-size:36px}.tree p{font-size:28px}
`;
const pages = {
'fdm-compare': `<h1>FDMは、<em>作って、社内に渡す</em>ところまで。</h1><p class="sub">マーケティングを外に頼むときの、3つの頼み方</p>
<div class="cols">
<div class="c"><h2>顧問・コンサル</h2><small>助言する</small><div class="fl"><div>会議で相談にのる</div><div>方針や計画をつくる</div><div>実行するのは社内の人</div></div><p class="rs">社内に残るもの<b>計画と考え方</b></p></div>
<div class="c"><h2>広告代理店・運用代行</h2><small>代わりにやる</small><div class="fl"><div>広告や投稿の作業を行う</div><div>毎月の結果を報告する</div><div>実行するのは外の人</div></div><p class="rs">社内に残るもの<b>結果のレポート</b></p></div>
<div class="c me"><h2>FDM</h2><small>現場に入って、一緒につくる</small><div class="fl"><div>仕事の流れを現場で見る</div><div>集客とAIの仕組みをつくる</div><div>社内の人が使えるまで付き添う</div></div><p class="rs">社内に残るもの<b>仕組みと手順書</b></p></div>
</div><p class="nt">一般的な役割をまとめたものです。会社や契約の内容によって変わります。</p>`,
'fdm-steps': `<h1>月5万円から始めて、<em>必要になったら</em>広げる。</h1><p class="sub">MICHINARIのFDMの進め方（料金は税抜の月額）</p>
<div class="st">
<div class="s" style="min-height:400px"><span class="n">はじめる</span><span class="p">5<small>万円</small></span><span class="h">月5時間・オンライン</span><ul><li>集客の数字を見て改善案</li><li>毎月60分の打ち合わせ</li><li>手間の多い仕事の書き出し</li></ul></div>
<div class="s" style="min-height:470px"><span class="n">一緒に進める</span><span class="p">15<small>万円</small></span><span class="h">月12時間・月1回訪問</span><ul><li>集客の改善を一緒に実行</li><li>AIを使った仕組みを1つ</li><li>使い方の手順書</li></ul></div>
<div class="s d" style="min-height:540px"><span class="n">現場に入る</span><span class="p">25<small>万円</small></span><span class="h">月25時間・週1日訪問</span><ul><li>2つ目以降の仕組みづくり</li><li>外注先のとりまとめ</li><li>担当の方への引き継ぎ</li></ul></div>
<div class="s w" style="min-height:400px"><span class="n">見守り</span><span class="p">5<small>万円</small></span><span class="h">引き継いだあと・月5時間</span><ul><li>不具合の対応</li><li>数字の確認</li><li>小さな改善</li></ul></div>
</div><p class="nt">上げるかどうかは、3か月ごとの振り返りで一緒に決めます。月5万円のまま続けることも、途中でやめることもできます。</p>`,
'fdm-day': `<h1>現場に入る日は、<em>見て・作って・渡す</em>。</h1><p class="sub">週1日伺うプランの、ある1日の例</p>
<div class="day">
<div><span class="t">10:00</span><b>数字を一緒に見る</b><p>問い合わせの件数と、どこから来たかを確認します</p></div>
<div><span class="t">10:30</span><b>仕事を横で見る</b><p>返信や見積もりづくりの流れを見て、手間のかかる所を探します</p></div>
<div><span class="t">11:30</span><b>仕組みをつくる</b><p>ひな形やAIへの指示文を、その場で試しながらつくります</p></div>
<div><span class="t">14:00</span><b>使ってもらう</b><p>担当の方に実際に使っていただき、使いにくい所を直します</p></div>
<div><span class="t">15:30</span><b>手順を残す</b><p>やり方を手順書にまとめ、来週までにやることを決めます</p></div>
</div><p class="nt">途中に1時間の休憩をはさみます。時間と内容は、会社の仕事に合わせて変わります。</p>`,
'fdm-calc': `<h1>受注を3件にする方法は、<em>問い合わせを増やす</em>だけではない。</h1><p class="sub">商談から受注になる割合を25%とした計算例（月の件数）</p>
<div class="cl">
<div><h2>今</h2><p>問い合わせ<b>20件</b></p><u></u><p>商談（40%）<b>8件</b></p><u></u><p>受注<b>2件</b></p></div>
<div><h2>問い合わせを増やす</h2><p>問い合わせ<b class="r">30件</b></p><u></u><p>商談（40%）<b>12件</b></p><u></u><p>受注<b>3件</b></p></div>
<div class="me"><h2>問い合わせのあとを直す</h2><p>問い合わせ<b>20件</b></p><u></u><p>商談（60%）<b class="r">12件</b></p><u></u><p>受注<b>3件</b></p></div>
</div><p class="nt">考え方を示すための計算例です。実際の割合は、業種や金額によって変わります。</p>`,
'fdm-handover': `<h1>5つそろったら、<em>社内に渡せた</em>と言える。</h1><p class="sub">支援を始める前に決めておく、引き継ぎの条件</p>
<div class="hd">
<div><i>1</i><b>一人で1か月使えた</b><p>外の人が手を出さずに回った</p></div>
<div><i>2</i><b>別の人もできる</b><p>手順書だけを見て、同じようにできる</p></div>
<div><i>3</i><b>名義が自社にある</b><p>アカウントもデータも自社のもの</p></div>
<div><i>4</i><b>やめる基準がある</b><p>見る数字と、続ける条件が決まっている</p></div>
<div><i>5</i><b>自分たちで直せる</b><p>困ったときの直し方と相談先が分かる</p></div>
</div>`,
'fdm-price': `<h1>いちばん安いプランでも、<em>月5万〜66万円</em>と幅がある。</h1><p class="sub">現場に入る支援と、マーケティングの相談・代行の月額（公開されている料金）</p>
<div class="bars">${[
['キボウの（相談）',5,'5万円'],['dob（代行）',5,'5万円〜'],['Rplus（代行）',10,'11万円（税込）'],['MICHINARI（FDM・はじめる）',5,'5万円',1],['MICHINARI（FDM・現場に入る）',25,'25万円（週1日）',1],
['AuthenticAI（FDE）',20,'20万円（月10時間まで）'],['FDX（FDE・週1日）',30,'30万〜40万円'],['Abin（FDM）',30,'30万円〜'],['JIMOTO（外付けチーム）',30,'30万円〜'],['Round（伴走支援）',40,'約40万円〜'],['ティースリー（FDE）',60,'66万円〜（税込）']]
.map(r=>`<div class="b ${r[3]?'me':''}"><span>${r[0]}</span><div class="tr"><div class="z" style="width:${r[1]/60*60}%"></div><span class="v" style="left:calc(${r[1]/60*60}% + 14px)">${r[2]}</span></div></div>`).join('')}</div>
<p class="nt">2026年12月23日までに各社のページや比較記事で確認した料金です。棒の長さは税抜の目安です。<br>内容と時間がちがうため、金額だけでは比べられません。</p>`,
'fdm-reform-flow': `<h1>お客さまの不安は、<em>場面ごとに変わる</em>。</h1><p class="sub">リフォームの契約までの5つの場面と、お客さまが気にしていること</p>
<div class="hd hd-e">
<div><i>1</i><b>問い合わせ</b><p>いつ返事が来るのか。相談だけでもよいのか</p></div>
<div><i>2</i><b>現地調査</b><p>どんな人が来るのか。強くすすめられないか</p></div>
<div><i>3</i><b>見積もり</b><p>この金額は高いのか。何が入っているのか</p></div>
<div class="on"><i>4</i><b>その後の連絡</b><p>家族と話すと質問が出る。だれに聞けばよいのか</p></div>
<div><i>5</i><b>契約</b><p>追加の費用は出ないか。工事中はどうなるのか</p></div>
</div>`,
'fdm-construction-route': `<h1>仕事の入り方は3つ。<em>割合を少しずつ変える</em>。</h1><p class="sub">建設会社の仕事の入り方と、それぞれの特徴</p>
<div class="cols">
<div class="c"><h2>元請けから</h2><small>下請けとして受ける</small><div class="fl"><div>まとまった仕事が続きやすい</div><div>営業の手間が少ない</div></div><p class="rs">気をつけること<b>条件を相手が決める</b></p></div>
<div class="c"><h2>紹介</h2><small>知り合いやお客さまから</small><div class="fl"><div>信頼がある所から始まる</div><div>費用がかからない</div></div><p class="rs">気をつけること<b>時期と数を選べない</b></p></div>
<div class="c me"><h2>直接の受注</h2><small>発注する会社から依頼が来る</small><div class="fl"><div>工事と金額を自分たちで決める</div><div>次の仕事につなげやすい</div></div><p class="rs">気をつけること<b>見せ方と早い返事がいる</b></p></div>
</div>`,
'fdm-staffing-3days': `<h1>応募から3日間、<em>だれが何をするか</em>を決めておく。</h1><p class="sub">営業時間中に応募が届いたときの例</p>
<div class="day">
<div><span class="t">すぐ</span><b>受付のお知らせ</b><p>自動の返信で、いつまでに連絡するかを伝える</p></div>
<div><span class="t">10分以内</span><b>1回目の電話</b><p>当番の1人がかけ、登録の日時をその場で決める</p></div>
<div><span class="t">直後</span><b>つながらなければ連絡文</b><p>候補の日時を3つ送り、番号だけで返せるようにする</p></div>
<div><span class="t">翌日</span><b>時間を変えて2回目</b><p>昼休みや夕方など、出やすい時間にかける</p></div>
<div><span class="t">3日目</span><b>最後の連絡</b><p>都合のよいときに返せる方法を伝え、いったん区切る</p></div>
</div><p class="nt">時間と回数は目安です。会社の人数や応募の数に合わせて変えてください。</p>`,
'fdm-video-after': `<h1>納品は終わりではなく、<em>次の提案の始まり</em>。</h1><p class="sub">動画を納品したあとの動き方の例</p>
<div class="day">
<div><span class="t">納品の日</span><b>使う場所を決める</b><p>だれに、どこで見せるかを確かめ、次に話す日を決める</p></div>
<div><span class="t">2週間後</span><b>使えているかを聞く</b><p>載せる場所や送り方で困っていれば手伝う</p></div>
<div><span class="t">2か月後</span><b>一緒に数字を見る</b><p>見られた数と、使った場面での反応を確かめる</p></div>
<div><span class="t">半年後</span><b>次を提案する</b><p>短い版への切り分けや、別の場面の動画を案として出す</p></div>
</div>`,
'fdm-factory-path': `<h1>担当者が知りたいことは、<em>場面ごとに違う</em>。</h1><p class="sub">発注する担当者が、検索してから見積もりを頼むまで</p>
<div class="hd hd-e" style="--n:4">
<div><i>1</i><b>探す</b><p>この材料と加工をできる会社はあるか。<br><br><strong>用意するもの</strong><br>得意な加工の1文</p></div>
<div class="on"><i>2</i><b>確かめる</b><p>自分の部品に近いものをつくったことがあるか。<br><br><strong>用意するもの</strong><br>加工事例5件</p></div>
<div><i>3</i><b>図面を送る</b><p>届いたのか。いつ返事が来るのか。<br><br><strong>用意するもの</strong><br>その日の返信</p></div>
<div><i>4</i><b>比べる</b><p>金額の理由は何か。別の方法はないか。<br><br><strong>用意するもの</strong><br>別案つきの見積もり</p></div>
</div>`,
'fdm-ryokan-calc': `<h1>予約サイトの割合が1割変わると、<em>年に60万円</em>変わる。</h1><p class="sub">予約サイト経由の予約。月の宿泊売上500万円、手数料10%とした計算例</p>
<div class="cl">
<div><h2>今</h2><p>予約の割合<b>60%</b></p><u></u><p>その売上<b>300万円</b></p><u></u><p>月の手数料<b>30万円</b></p></div>
<div class="me"><h2>公式の予約が<br>1割増えたとき</h2><p>予約の割合<b class="r">50%</b></p><u></u><p>その売上<b>250万円</b></p><u></u><p>月の手数料<b class="r">25万円</b></p></div>
</div><p class="nt">考え方を示すための計算例です。公式サイトの予約システムの費用は含めていません。手数料の割合は契約によって違います。</p>`,
'fdm-vacant-stage': `<h1>「査定」の前に、<em>3つの段階</em>がある。</h1><p class="sub">空き家の持ち主の気持ちと、不動産会社が用意するもの</p>
<div class="hd hd-e" style="--n:4">
<div><i>1</i><b>まだ何もしていない</b><p>このまま置いておいて大丈夫か。<br><br><strong>用意するもの</strong><br>毎年の費用と手間の説明</p></div>
<div><i>2</i><b>困りごとが出た</b><p>草木、傷み、荷物をどうするか。<br><br><strong>用意するもの</strong><br>片づけの順番と紹介先</p></div>
<div><i>3</i><b>売るか貸すか迷う</b><p>家族とどう話せばよいか。<br><br><strong>用意するもの</strong><br>選べる方法の比較</p></div>
<div class="on"><i>4</i><b>売ると決めた</b><p>いくらで、いつ売れるのか。<br><br><strong>用意するもの</strong><br>理由の分かる査定</p></div>
</div>`,
'fdm-car-timing': `<h1>車検の案内は、<em>3回</em>に分けて届ける。</h1><p class="sub">車検の終わる日から数えた、案内の時期と内容</p>
<div class="day">
<div><span class="t">3か月前</span><b>時期のお知らせ</b><p>車検が近いことと、前回お伝えした所を知らせる</p></div>
<div><span class="t">2か月前</span><b>予約のご案内</b><p>この日から受けられる。代車の空いている日を伝える</p></div>
<div><span class="t">1か月前</span><b>最後の確認</b><p>電話で伺い、ほかで決めた方には案内を止める</p></div>
<div><span class="t">終了後</span><b>次の約束</b><p>「次でよい」とした所を名簿に残し、点検の時期を決める</p></div>
</div><p class="nt">予約をいただいた方には、そのあとの案内を送りません。</p>`,
'fdm-work-month': `<h1>1か月で<em>1つの仕事</em>を直し、使える形で渡す。</h1><p class="sub">月12時間の使い道の例（見積もりのあとの連絡を直す場合）</p>
<div class="day">
<div><span class="t">1週目<br>2時間</span><b>問い合わせを表にする</b><p>直近の10件を並べ、返事のない所に印をつける</p></div>
<div><span class="t">2週目<br>4時間</span><b>訪問して、一緒に試す</b><p>仕事を横で見て、連絡文の下書きをつくり、2件送ってもらう</p></div>
<div><span class="t">3週目<br>4時間</span><b>仕組みにして、直す</b><p>ひな形とAIへの指示文を整え、使いにくい所を直す</p></div>
<div><span class="t">4週目<br>2時間</span><b>手順書にして、話し合う</b><p>1ページの手順書にまとめ、会議で次に直すことを決める</p></div>
</div><p class="nt">残るもの：問い合わせの一覧表、連絡文のひな形、AIへの指示文、手順書</p>`,
'fdm-abm-choice': `<h1>2つの質問で、<em>最初にやること</em>が決まる。</h1><p class="sub">PMFとABMの使い分け（中小企業向けに、MICHINARIが整理したもの）</p>
<div class="tree">
<div><small>質問1</small><b>お客さまは、続いていますか？</b><p>くり返しの注文や、紹介があるか</p></div><i><s>質問1が「</s>いいえ<s>」なら</s></i><div class="a"><small>先にPMF</small><b>続く理由をつくる</b><p>続いた人とやめた人に聞き、商品と伝え方を直す</p></div>
<u><s>質問1が「</s>はい<s>」なら</s></u><span></span><span></span>
<div><small>質問2</small><b>相手の会社は、名前で数えられますか？</b><p>1社との取引が大きく、数が限られるか</p></div><i><s>質問2が「</s>はい<s>」なら</s></i><div class="a"><small>ABM</small><b>20社を決めて、深く入る</b><p>町工場、建設の法人営業、専門商社、人材派遣など</p></div>
<u><s>質問2が「</s>いいえ<s>」なら</s></u><span></span><span></span>
<div class="a"><small>広く集める</small><b>検索・紹介・広告で見つけてもらう</b><p>リフォーム、飲食店、宿、自動車整備など</p></div>
</div>`,
'fdm-abm-order': `<h1>戦略を決めてから、<em>現場の仕事</em>を直す。</h1><p class="sub">FDMで会社に入るときの、3か月の順番</p>
<div class="hd hd-e" style="--n:3">
<div><i>1</i><b>見極める</b><p>続いているお客さまと、決まらなかったお客さまを並べ、選ばれる理由を見つける。<br><br><strong>残るもの</strong><br>戦略シート1枚</p></div>
<div><i>2</i><b>直す</b><p>狙う相手に合わせて、返信、見積もり、提案などから1つを直して試す。<br><br><strong>残るもの</strong><br>ひな形と、AIへの指示文</p></div>
<div class="on"><i>3</i><b>渡す</b><p>始める前と数字を比べ、続ける・広げる・終えるを一緒に決める。<br><br><strong>残るもの</strong><br>手順書と、次にすることの表</p></div>
</div>`,
'fdm-btob-four': `<h1>広告やSNSの前に、<em>4つ</em>を決める。</h1><p class="sub">BtoBの戦略を1枚にまとめるときの項目</p>
<div class="hd hd-e" style="--n:4">
<div><i>1</i><b>だれに</b><p>業種、大きさ、困りごとで、相手を1つにしぼる。<br><br><strong>例</strong><br>従業員20〜100人の食品工場</p></div>
<div><i>2</i><b>どんな価値を</b><p>相手が選ぶ理由を、一文にする。<br><br><strong>例</strong><br>急な故障に、当日中に伺える</p></div>
<div><i>3</i><b>どう届けるか</b><p>知ってから契約までの、階段をつくる。<br><br><strong>例</strong><br>点検表の配布から無料点検へ</p></div>
<div class="on"><i>4</i><b>どの数字を見るか</b><p>契約の目標から、必要な数を逆算する。<br><br><strong>例</strong><br>契約1件に、商談4件</p></div>
</div>`,
'fdm-btob-stairs': `<h1>階段は、<em>契約に近い段</em>からつくる。</h1><p class="sub">設備の保守会社を例にした、契約までの4段</p>
<div class="st">
<div class="s" style="min-height:300px"><span class="n">4番目につくる</span><span class="p" style="font-size:36px;margin-bottom:12px">知ってもらう</span><ul><li>検索、紹介、展示会</li><li>狙う会社への手紙</li></ul></div>
<div class="s" style="min-height:370px"><span class="n">3番目につくる</span><span class="p" style="font-size:36px;margin-bottom:12px">役立つものを渡す</span><ul><li>自分で使える点検表</li><li>故障の前ぶれ一覧</li></ul></div>
<div class="s" style="min-height:440px"><span class="n">2番目につくる</span><span class="p" style="font-size:36px;margin-bottom:12px">小さく試す</span><ul><li>1台だけの無料点検</li><li>結果を1枚の表で渡す</li></ul></div>
<div class="s d" style="min-height:510px"><span class="n">最初につくる</span><span class="p" style="font-size:36px;margin-bottom:12px">契約する</span><ul><li>料金と範囲の表</li><li>社内で説明しやすい提案書</li></ul></div>
</div><p class="nt">先に人を集めても、受け止める段がないと契約につながりません。</p>`,
'fdm-btob-calc': `<h1>契約1件に、<em>いくつ必要か</em>を逆算する。</h1><p class="sub">広く集める場合と、会社を決めて声をかける場合の計算例</p>
<div class="cl">
<div><h2>広く集める</h2><p>サイトの訪問<b>800人</b></p><u></u><p>問い合わせ<b>8件</b></p><u></u><p>契約<b class="r">1件</b></p></div>
<div class="me"><h2>会社を決めて<br>声をかける</h2><p>声をかける<b>20社</b></p><u></u><p>商談<b>4社</b></p><u></u><p>契約<b class="r">1社</b></p></div>
</div><p class="nt">考え方を示すための仮の数字です。割合は業種や商品で変わるので、自社の数字に置きかえてください。</p>`,
};
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1600, height: 900 } });
  const only = process.argv[2]; // 名前の一部で絞り込み
  for (const [name, h] of Object.entries(pages).filter(([n]) => !only || new RegExp(only).test(n))) for (const m of [0, 1]) {
    const k = name + (m ? '-sp' : ''), W = m ? 760 : 1600;
    await p.setViewportSize({ width: W, height: 900 });
    await p.setContent(`<!doctype html><html lang="ja"><head><link href="https://fonts.googleapis.com/css2?family=Barlow:wght@700&family=Noto+Sans+JP:wght@500;700;800;900&display=block" rel="stylesheet"><style>${css}${m ? sp : ''}</style></head><body>${h}</body></html>`, { waitUntil: 'networkidle' });
    await p.evaluate(() => document.fonts.ready);
    const box = await p.evaluate(() => document.body.getBoundingClientRect().height);
    await p.screenshot({ path: path.join('/tmp', k + '.png'), clip: { x: 0, y: 0, width: W, height: Math.ceil(box) }, fullPage: true });
    console.log(k, Math.ceil(box));
  }
  await b.close();
})();
