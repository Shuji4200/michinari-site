/* お問い合わせフォームの営業・迷惑メッセージよけ。
   営業と判断したら送信せず、フォームの下に案内を出す（相談の方は公式LINEへ）。
   言葉を足し引きするときは下の STRONG / WEAK を直し、node tools/test_form_guard.js で確かめる。 */
(function (root) {
  // 1つでも当てはまれば営業と判断
  var STRONG = [
    /配信停止|配信解除|メール配信の停止/,
    /unsubscribe|opt[\s-]?out/i,
    /s-lnk\.co|spirinc\.com|timerex\.net/i,
    /guest post|backlinks?|domain authority|(seo|web design|link building) (services?|agency|packages?)|(first|1st) page of google/i
  ];
  // 点数の合計が LIMIT 以上なら営業と判断
  var LIMIT = 3;
  var WEAK = [
    [1, /突然の(ご連絡|お問い合わせ|メール)/],
    [2, /お力になれ|お役立ちでき|お役に立て(る|れば)|ご支援ができれば|ご紹介(が)?可能|ご提案させていただ|弊社サービスのご案内/],
    [2, /日程調整(用)?\s*(URL|リンク)|面談予約はこちら/i],
    [2, /成果報酬型|1アポ|営業リスト|無料掲載/],
    [1, /貴社の(開発案件|課題|強み)|御社の(開発案件|課題|強み)/],
    [1, /協業|業務提携|開発パートナー|代理店募集/],
    [2, /要員|人材／案件|案件のご紹介/],
    [2, /\b(we|our (team|company|agency)) (offer|provide|specialize|can help you)\b/i],
    [1, /your (website|site|business)\b/i],
    [1, /rank(ing)?s?\b|traffic|leads\b/i]
  ];
  var JA = /[\u3040-\u30ff\u4e00-\u9fff]/;

  // 戻り値: '' = 送ってよい / 'sales' = 営業 / 'language' = 日本語フォームに外国語だけの文章
  function check(text, lang) {
    text = String(text || '');
    if (!text.trim()) return '';
    if (STRONG.some(function (r) { return r.test(text); })) return 'sales';
    var score = WEAK.reduce(function (n, w) { return n + (w[1].test(text) ? w[0] : 0); }, 0);
    if ((text.match(/https?:\/\//gi) || []).length >= 3) score += 2;
    if (score >= LIMIT) return 'sales';
    if (lang === 'ja' && !JA.test(text)) return 'language';
    return '';
  }
  root.mnFormCheck = check;
  if (typeof module !== 'undefined') module.exports = check;
})(typeof window !== 'undefined' ? window : globalThis);
