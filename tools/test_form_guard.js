// フォームの営業よけの確認： node tools/test_form_guard.js
const check = require('../assets/v5/form-guard.js');
const cases = [
  // 営業（実際に多い型を短く書き直したもの）
  ['sales', 'ja', '突然のご連絡失礼いたします。プロ人材を最短でご紹介可能です。日程調整URL https://example.com 配信停止はこちら https://example.com/u'],
  ['sales', 'ja', '成果報酬型での法人リードの獲得に興味はないでしょうか。突然のご連絡失礼いたします。'],
  ['sales', 'ja', '突然のご連絡で恐縮です。著者を募集しております。https://a.example https://b.example https://c.example'],
  ['sales', 'en', '突然のご連絡失礼いたします。フルスタックエンジニアです。貴社の開発案件でお力になれるのではと考えました。'],
  ['sales', 'ja', '下記案件に対応できる要員はいますでしょうか。協業できればと思います。'],
  ['sales', 'en', 'Hi, we offer affordable packages to improve your website ranking.'],
  ['sales', 'en', 'We sell guest posts and backlinks.'],
  ['language', 'ja', 'Hola, si buscas mejorar el posicionamiento de tu despacho, visita la página enlazada.'],
  // お客さま（止めてはいけない）
  ['', 'ja', ''],
  ['', 'ja', '突然のご連絡失礼いたします。弊社では集客に困っており、貴社のサービスについて伺いたいです。'],
  ['', 'ja', '広告代理店に任せていますが成果が出ません。ホームページは https://example.com と https://example.jp です。'],
  ['', 'ja', '貴社の強みと料金を教えてください。営業担当が少なく、問い合わせを増やしたいです。'],
  ['', 'ja', '成果報酬型の広告運用はできますか？SEOも相談したいです。'],
  ['', 'en', 'We are a US company entering Japan. Can you help us get more traffic and leads for our Japanese site?'],
  ['', 'en', 'We provide dental care in Tokyo and want more English-speaking patients. Is SEO a good place to start?'],
];
let ng = 0;
for (const [want, lang, text] of cases) {
  const got = check(text, lang);
  if (got !== want) { ng++; console.log('NG', { want, got, lang, text }); }
}
console.log(`${cases.length - ng}/${cases.length} OK`);
process.exit(ng ? 1 : 0);
