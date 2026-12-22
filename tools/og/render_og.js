// リンクプレビュー（OGP）画像を作る：node tools/og/render_og.js [出力パスの一部で絞り込み]
// 中身は tools/og/cards.json（python3 tools/build_v5.py が書き出す）。1200×630 のJPEG。
const {chromium} = require('playwright');
const fs = require('fs'), path = require('path');
const ROOT = path.resolve(__dirname, '..', '..');
const cards = JSON.parse(fs.readFileSync(path.join(__dirname, 'cards.json'), 'utf8'));
const only = process.argv[2];
const url = p => 'file://' + path.join(ROOT, p);
const css = `
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1200px;height:630px;overflow:hidden}
body{background:#F3F1EC;font-family:'Noto Sans JP',sans-serif;color:#0B1423;position:relative}
.grid{position:absolute;inset:0;background-image:linear-gradient(rgba(220,63,50,.10) 1px,transparent 1px),linear-gradient(90deg,rgba(220,63,50,.10) 1px,transparent 1px);background-size:48px 48px;mask-image:linear-gradient(90deg,transparent 0,#000 55%)}
.band{position:absolute;left:0;bottom:0;width:100%;height:10px;background:#DC3F32}
.tri{position:absolute;width:0;height:0}
.t1{right:470px;top:56px;border-left:34px solid transparent;border-right:34px solid transparent;border-top:58px solid #DC3F32;transform:rotate(-18deg)}
.t2{right:26px;bottom:34px;border-left:46px solid transparent;border-right:46px solid transparent;border-bottom:78px solid #DC3F32;transform:rotate(14deg)}
.t3{display:none}
.ph{position:absolute;right:56px;top:72px;width:470px;height:470px;border-radius:30px;overflow:hidden;box-shadow:0 20px 50px rgba(11,20,35,.18)}
.ph img{width:100%;height:100%;object-fit:cover}
.doc .ph{top:118px;height:300px;width:520px;right:40px;border-radius:14px;transform:rotate(-3deg);border:1px solid #e5e2da}
.doc .ph2{position:absolute;right:70px;top:150px;width:520px;height:300px;border-radius:14px;background:#0B1423;transform:rotate(4deg)}
.free{position:absolute;right:470px;top:390px;width:116px;height:116px;border-radius:50%;background:#DC3F32;color:#fff;display:grid;place-items:center;font-weight:900;font-size:30px;line-height:1.1;text-align:center;box-shadow:0 10px 24px rgba(220,63,50,.35);z-index:3}
.free small{display:block;font-size:15px;font-family:Barlow;letter-spacing:.1em}
.tx{position:absolute;left:64px;top:56px;width:590px;height:520px;display:flex;flex-direction:column}
.logo{height:34px;width:auto;align-self:flex-start}
.lb{align-self:flex-start;margin-top:40px;background:#DC3F32;color:#fff;font-family:Barlow,'Noto Sans JP';font-weight:600;letter-spacing:.12em;font-size:19px;padding:7px 18px;border-radius:6px}
h1{margin-top:22px;font-weight:900;line-height:1.3;letter-spacing:.04em;font-size:64px;word-break:auto-phrase}
h1 em{font-style:normal;color:#DC3F32}
.sub{word-break:auto-phrase;margin-top:20px;font-size:22px;font-weight:700;line-height:1.7;color:#2B323D;letter-spacing:.04em}
.pr{margin-top:auto;display:flex;align-items:baseline;gap:12px}
.pr small{font-size:18px;font-weight:700;color:#2B323D}
.pr b{font-family:'Noto Sans JP';font-size:46px;font-weight:900;color:#DC3F32}
.url{margin-top:auto;font-family:Barlow;font-weight:600;letter-spacing:.14em;font-size:18px;color:#2B323D}
.pr + .url{margin-top:8px}
.doc .tx{width:520px}.col .tx{width:600px}.col .ph{width:450px;height:486px;top:72px;right:48px}
.col h1{font-size:46px;line-height:1.45}
`;
const tpl = c => `<!doctype html><html lang="${c.lang}"><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+JP:wght@500;700;900&family=Barlow:wght@600&display=block" rel="stylesheet">
<style>${css}</style></head><body class="${c.doc ? 'doc' : c.col ? 'col' : ''}">
<div class="grid"></div><div class="tri t3"></div>
${c.doc ? '<div class="ph2"></div>' : ''}<div class="ph"><img src="${url(c.img)}"></div>
<div class="tri t1"></div><div class="tri t2"></div>
${c.doc ? '<div class="free"><div>無料<small>PDF</small></div></div>' : ''}
<div class="tx"><img class="logo" src="${url('images/logo-wordmark.webp')}">
<span class="lb">${c.label}</span><h1>${c.title}</h1>${c.sub ? `<p class="sub">${c.sub}</p>` : ''}
${c.price ? `<p class="pr"><small>料金</small><b>${c.price}</b></p>` : ''}<p class="url">michinari-inc.jp</p></div>
<div class="band"></div></body></html>`;
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({viewport: {width: 1200, height: 630}});
  for (const c of cards) {
    if (only && !c.out.includes(only)) continue;
    const tmp = path.join(require('os').tmpdir(), 'michinari_og_card.html');
    fs.writeFileSync(tmp, tpl(c));
    await p.goto('file://' + tmp, {waitUntil: 'networkidle'});
    await p.evaluate(() => document.fonts.ready);
    // 見出しが長いときは文字を小さくして収める
    await p.evaluate(() => {
      const tx = document.querySelector('.tx'), h = document.querySelector('h1');
      const col = document.body.classList.contains('col');
      // 改行（br）の数＝行数に収める（サービス名など1行のものは2行まで）。コラムは3行まで
      const br = h.querySelectorAll('br').length;
      const maxLines = col ? 3 : br ? br + 1 : 1;
      let s = parseFloat(getComputedStyle(h).fontSize);
      const lines = () => Math.round(h.getBoundingClientRect().height / parseFloat(getComputedStyle(h).lineHeight));
      while ((tx.scrollHeight > tx.clientHeight + 1 || lines() > maxLines) && s > 28) { s -= 2; h.style.fontSize = s + 'px'; }
    });
    const out = path.join(ROOT, c.out);
    fs.mkdirSync(path.dirname(out), {recursive: true});
    await p.screenshot({path: out, type: 'jpeg', quality: 86});
    console.log(c.out);
  }
  await b.close();
})();
