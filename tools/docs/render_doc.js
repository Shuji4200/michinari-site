// 無料資料のPDFと見本画像を作る：node tools/docs/render_doc.js [slug ...]（省略で全部）
// 先に python3 tools/docs/build_*.py で tools/docs/<slug>.html を作っておく。
// 出力：document/<slug>/<pdf> と pNN.jpg（p01が表紙、ほかは資料ページに出す見本）
const { chromium } = require('playwright');
const path = require('path');
const fs = require('fs');
const DOCS = {
  'growth-checklist': { pdf: 'michinari-growth-checklist.pdf', shots: [1, 3, 5, 7, 8, 10, 11] },
  'hp-checklist': { pdf: 'michinari-hp-checklist.pdf', shots: [1, 3, 4, 5, 7, 10, 11] },
  'marketing-3months': { pdf: 'michinari-marketing-3months-guide.pdf', shots: [1, 3, 4, 6, 8, 9, 11] },
  'ai-task-sheet': { pdf: 'michinari-ai-task-sheet.pdf', shots: [1, 3, 4, 5, 6, 7, 9] },
  'fdm-guide': { pdf: 'michinari-fdm-guide.pdf', shots: [1, 4, 5, 12, 16, 17, 18] },
  'japan-entry-guide': { pdf: 'michinari-japan-entry-guide.pdf', shots: [1, 3, 5, 6, 8, 11, 12] },
  'ai-search-guide': { pdf: 'michinari-ai-search-guide.pdf', shots: [1, 3, 4, 5, 6, 7, 8, 9, 10] },
  'btob-strategy-sheet': { pdf: 'michinari-btob-strategy-sheet.pdf', shots: [1, 4, 5, 7, 9, 12, 13] },
  'media-guide': { pdf: 'michinari-media-guide-2026.pdf', shots: [1, 3, 4, 5, 7, 9, 10], w: 1920, h: 1080 },
};
(async () => {
  const root = path.resolve(__dirname, '..', '..');
  const slugs = process.argv.slice(2).length ? process.argv.slice(2) : Object.keys(DOCS);
  const b = await chromium.launch();
  for (const slug of slugs) {
    const d = DOCS[slug];
    const out = path.join(root, 'document', slug);
    fs.mkdirSync(out, { recursive: true });
    const p = await b.newPage({ viewport: { width: d.w || 1280, height: d.h || 720 }, deviceScaleFactor: 1 });
    await p.goto('file://' + path.join(__dirname, slug + '.html'), { waitUntil: 'networkidle' });
    await p.evaluate(() => document.fonts.ready);
    await p.pdf({ path: path.join(out, d.pdf), width: (d.w || 1280) + 'px', height: (d.h || 720) + 'px', printBackground: true });
    const els = await p.$$('.pg');
    for (let i = 0; i < els.length; i++) {
      const nn = String(i + 1).padStart(2, '0');
      await els[i].screenshot({ path: `/tmp/doc_${slug}_p${nn}.png` });
      if (d.shots.includes(i + 1)) await els[i].screenshot({ path: path.join(out, `p${nn}.jpg`), type: 'jpeg', quality: 82 });
    }
    await p.close();
    console.log(slug, 'pages', els.length);
  }
  await b.close();
})();
