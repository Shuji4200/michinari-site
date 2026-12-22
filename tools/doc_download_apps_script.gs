/**
 * MICHINARI 資料ダウンロード → スプレッドシートに記録する Apps Script（ウェブアプリ）
 * 置き場所：スプレッドシート「MICHINARI_資料ダウンロード管理」の 拡張機能 → Apps Script
 * デプロイ：デプロイ → 新しいデプロイ → 種類「ウェブアプリ」／次のユーザーとして実行「自分」／アクセスできるユーザー「全員」
 * 出てきた「ウェブアプリのURL」を tools/build_v5.py の DOC_SHEET_URL に入れて再ビルドする。
 * メール通知はHP側（FormSubmit）が送るので、ここでは送らない。
 */
var SHEET_NAME = 'ダウンロード一覧';
var FIELDS = ['資料名', '会社名', 'ホームページURL', '担当者名', '役職', 'email', '興味を持ったきっかけ', '知りたいこと', 'ページ'];

function doPost(e) {
  var p = (e && e.parameter) || {};
  if (p._honey) return out_('ok');                 // ロボット対策の罠の欄
  if (!p['資料名'] || !p['email']) return out_('ng');
  var lock = LockService.getScriptLock();
  lock.waitLock(10000);
  try {
    var sh = SpreadsheetApp.getActive().getSheetByName(SHEET_NAME);
    var row = [new Date()];
    FIELDS.forEach(function (k) {
      var v = String(p[k] || '').slice(0, 500);
      if (/^[=+\-@]/.test(v)) v = "'" + v;         // 数式として動かないように
      row.push(v);
    });
    row.push('未対応', '');
    sh.appendRow(row);
  } finally {
    lock.releaseLock();
  }
  return out_('ok');
}

function doGet() { return out_('MICHINARI doc download endpoint'); }

function out_(s) { return ContentService.createTextOutput(s).setMimeType(ContentService.MimeType.TEXT); }
