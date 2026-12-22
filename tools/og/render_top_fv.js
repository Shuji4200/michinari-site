// トップのリンクプレビュー：本物のファーストビュー（線画の街・写真・三角・キャッチ）を撮って 1200×630 に
// 使い方：ローカルでサイトを配信した状態で node tools/og/render_top_fv.js [http://localhost:8765]
const {chromium} = require('playwright');
const path = require('path');
const ROOT = path.resolve(__dirname, '..', '..');
const base = process.argv[2] || 'http://localhost:8765';
(async () => {
  const b = await chromium.launch();
  for (const [u, outs] of [['/', ['images/og/p-top.jpg', 'images/ogp.jpg']], ['/en/', ['images/og/p-en.jpg']]]) {
    // 1600×840（1200×630と同じ比率）で撮って縮める
    const c = await b.newContext({viewport: {width: 1600, height: 840}, deviceScaleFactor: 0.75});
    await c.addInitScript(() => { try { sessionStorage.setItem('mc_splash', '1') } catch (e) {} });
    await c.route(/googletagmanager|google-analytics/, r => r.abort());
    const p = await c.newPage();
    await p.goto(base + u, {waitUntil: 'networkidle'});
    await p.waitForTimeout(6000); // 線画・写真・文字の動きが終わるまで待つ
    await p.addStyleTag({content: `
      .hd,.fvdl,.hero__btns,.fv__scroll,.sbar,.fx{display:none!important}
      .oglogo{position:absolute;left:4.5rem;top:2.6rem;z-index:9;height:2.4rem;width:auto}
      .fv__in{padding-top:9.5rem!important}
      .hero__entxt{display:none!important}
      .fv__photos{right:-4rem!important}
      .ogurl{position:absolute;left:4.5rem;bottom:2.2rem;z-index:9;font-family:Barlow,sans-serif;font-weight:600;letter-spacing:.16em;font-size:1.15rem;color:#2B323D}`});
    await p.evaluate(() => { const d = document.createElement('div'); d.className = 'ogurl'; d.textContent = 'michinari-inc.jp'; document.querySelector('.fv').appendChild(d); const l = document.createElement('img'); l.className = 'oglogo'; l.src = '/images/logo-wordmark.webp'; document.querySelector('.fv').appendChild(l); scrollTo(0, 0) });
    await p.waitForTimeout(800);
    for (const o of outs) await p.screenshot({path: path.join(ROOT, o), type: 'jpeg', quality: 88, clip: {x: 0, y: 0, width: 1600, height: 840}});
    console.log(u, outs.join(' '));
    await c.close();
  }
  await b.close();
})();
