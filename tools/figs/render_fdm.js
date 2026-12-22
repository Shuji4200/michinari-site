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
.hd>div{background:#fff;border-radius:22px;padding:30px 24px}.hd i{font-style:normal;font-family:Barlow;font-weight:700;font-size:46px;color:#DC3F32;line-height:1;display:block}
.hd b{display:block;font-size:27px;font-weight:900;line-height:1.45;margin:14px 0 10px;word-break:auto-phrase}.hd p{font-size:21px;line-height:1.6;color:#4a5160;font-weight:500}
.hd>div:last-child{background:#0B1423;color:#fff}.hd>div:last-child p{color:#c8ccd5}
.cl{margin-top:34px;display:grid;gap:18px}.cl>div{display:grid;grid-template-columns:330px 1fr 60px 1fr 60px 1fr;align-items:center;background:#fff;border-radius:22px;padding:26px 34px;gap:10px}
.cl h2{font-size:27px;font-weight:900;line-height:1.4}.cl p{text-align:center;font-size:23px;font-weight:700;color:#4a5160}.cl p b{display:block;font-size:46px;font-weight:900;color:#0B1423;font-family:Barlow,'Noto Sans JP';line-height:1.2}.cl p b.r{color:#DC3F32}
.cl u{text-decoration:none;justify-self:center;border-left:22px solid #b9bcc4;border-top:15px solid transparent;border-bottom:15px solid transparent}
.cl .me{background:#0B1423;color:#fff}.cl .me p{color:#c8ccd5}.cl .me p b{color:#fff}.cl .me p b.r{color:#F08A7E}
.b.me .z{background:#DC3F32}.b .v{position:absolute;top:50%;transform:translateY(-50%);white-space:nowrap;font-size:23px}
`;
// スマホ用：縦に並べて文字を大きく（images/column/fdm-*-sp.webp）
const sp = `
body{width:760px;padding:44px 36px}h1{font-size:46px;word-break:auto-phrase}.sub{font-size:27px}
.cols,.st{grid-template-columns:1fr;gap:22px}.c,.s{padding:32px 34px;min-height:0!important}
.c h2{font-size:40px}.c small{font-size:28px}.fl div{font-size:30px}.rs{font-size:28px}.rs b{font-size:36px}
.s .n{font-size:32px}.s .p{font-size:62px}.s .p small{font-size:34px}.s .h{font-size:28px}.s li{font-size:30px}
.nt{font-size:25px}.day>div{grid-template-columns:130px 1fr;gap:4px 22px}.day .t{font-size:38px;grid-row:1/3}.day b{font-size:33px}.day p{font-size:28px}
.hd{grid-template-columns:1fr}.hd>div{display:grid;grid-template-columns:70px 1fr;gap:2px 14px;padding:28px 30px}.hd i{grid-row:1/3;font-size:56px}.hd b{font-size:33px;margin:0}.hd p{font-size:27px}
.cl>div{grid-template-columns:1fr 34px 1fr 34px 1fr;padding:28px 22px;gap:14px 4px}.cl h2{grid-column:1/-1;font-size:33px}.cl p{font-size:25px}.cl p b{font-size:50px}.cl u{border-left-width:16px}
.b{grid-template-columns:1fr;gap:4px;font-size:29px}.b .v{font-size:27px}.bars{gap:18px}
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
};
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1600, height: 900 } });
  for (const [name, h] of Object.entries(pages)) for (const m of [0, 1]) {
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
