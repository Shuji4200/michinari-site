/* お役立ち資料：入力フォーム → メール通知（FormSubmit）＋管理シート（Apps Script）→ ダウンロード
   設定は <form id="dlform" data-mail="..." data-sheet="..." data-pdf="..." data-doc="..."> で渡す（tools/build_v5.py）。
   GA4: doc_form_start（入力開始）, doc_download（送信してダウンロード）, generate_lead（method: doc_download） */
(function () {
  var f = document.getElementById('dlform'); if (!f) return;
  var KEY = 'mn_doclead', KEEP = ['会社名', 'ホームページURL', '担当者名', '役職', 'email', '興味を持ったきっかけ'];
  var send = function (n, p) { if (typeof window.gtag === 'function') gtag('event', n, p || {}); };
  var t0 = Date.now(), started = false, doc = f.dataset.doc;
  // 前に入力した内容を入れておく（同じブラウザだけ。2つ目の資料から入力の手間を減らす）
  try { var saved = JSON.parse(localStorage.getItem(KEY) || '{}'); KEEP.forEach(function (k) { if (saved[k] && f.elements[k]) f.elements[k].value = saved[k]; }); } catch (e) {}
  f.addEventListener('focusin', function (e) { if (started || (e.target.name || '').charAt(0) === '_') return; started = true; send('doc_form_start', { doc_name: doc }); });
  var done = function () {
    f.hidden = true;
    var ok = document.getElementById('dlok'); ok.hidden = false;
    ok.scrollIntoView({ behavior: 'smooth', block: 'center' });
    var a = document.getElementById('dlget'); try { a.click(); } catch (e) {}
  };
  f.addEventListener('submit', function (e) {
    e.preventDefault();
    if (f.elements._honey.value || Date.now() - t0 < 3000) { done(); return; }
    var b = f.querySelector('button'); b.disabled = true;
    try { var s = {}; KEEP.forEach(function (k) { s[k] = f.elements[k].value; }); localStorage.setItem(KEY, JSON.stringify(s)); } catch (e) {}
    var fd = new FormData(f), jobs = [];
    // 1) メール通知（FormSubmit → 本人のGmail）
    jobs.push(fetch(f.dataset.mail, { method: 'POST', headers: { 'Accept': 'application/json' }, body: fd }).catch(function () {}));
    // 2) 管理シートへ記録（Apps Script のウェブアプリ。URLが未設定なら飛ばす）
    if (f.dataset.sheet) {
      var q = new URLSearchParams(); fd.forEach(function (v, k) { if (k.charAt(0) !== '_') q.append(k, v); });
      jobs.push(fetch(f.dataset.sheet, { method: 'POST', mode: 'no-cors', body: q }).catch(function () {}));
    }
    send('doc_download', { doc_name: doc, method: 'form' });
    send('generate_lead', { method: 'doc_download', doc_name: doc, form_language: 'ja' });
    // 通知が遅くても、ダウンロードは待たせない（最大4秒）
    Promise.race([Promise.all(jobs), new Promise(function (r) { setTimeout(r, 4000); })]).then(done);
  });
})();
