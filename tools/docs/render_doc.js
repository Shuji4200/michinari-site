// 無料資料のPDFと表紙画像を作る：node tools/docs/render_doc.js
// 出力：document/hp-checklist/michinari-hp-checklist.pdf と p01・p03・p04・p05・p07・p10・p11.jpg（ページの見本、p01が表紙）
const { chromium } = require('playwright');
const path = require('path');
const fs = require('fs');
(async () => {
  const root = path.resolve(__dirname, '..', '..');
  const src = 'file://' + path.join(__dirname, 'hp_checklist.html');
  const out = path.join(root, 'document', 'hp-checklist');
  fs.mkdirSync(out, { recursive: true });
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1280, height: 720 }, deviceScaleFactor: 1 });
  await p.goto(src, { waitUntil: 'networkidle' });
  await p.evaluate(() => document.fonts.ready);
  await p.pdf({ path: path.join(out, 'michinari-hp-checklist.pdf'), width: '1280px', height: '720px', printBackground: true });
  const n = await p.$$eval('.pg', e => e.length);
  for (let i = 0; i < n; i++) {
    const el = (await p.$$('.pg'))[i];
    const nn = String(i + 1).padStart(2, '0');
    await el.screenshot({ path: `/tmp/doc_p${nn}.png` });
    if ([1, 3, 4, 5, 7, 10, 11].includes(i + 1)) await el.screenshot({ path: path.join(out, `p${nn}.jpg`), type: 'jpeg', quality: 82 });
  }
  await b.close();
  console.log('pages', n);
})();
