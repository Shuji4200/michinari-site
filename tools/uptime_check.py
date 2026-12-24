#!/usr/bin/env python3
"""公開中のHPを外から見て、開けるかどうかを確かめる（.github/workflows/uptime.yml から実行）。

  python3 tools/uptime_check.py

問題があれば内容を標準出力に出して終了コード1。一瞬の通信の乱れで知らせないよう、
だめなときは間をあけて数回やり直し、最後まで直らなかったものだけを問題とする。
"""
import datetime
import os
import socket
import ssl
import sys
import time
import urllib.error
import urllib.request

HOST = os.environ.get("CHECK_HOST", "michinari-inc.jp")
BASE = os.environ.get("CHECK_BASE", f"https://{HOST}")
TRIES = int(os.environ.get("CHECK_TRIES", "4"))
WAIT = int(os.environ.get("CHECK_WAIT", "45"))   # やり直しまでの秒数
CERT_DAYS = 14   # 証明書の残りがこれを切ったら知らせる（通常は期限の約30日前に自動更新される）

# (パス, 本文に必ず入っている文字)。別のページやエラー画面が出ていても気づけるように中身も見る
PAGES = [
    ("/", "MICHINARI"),
    ("/en/", "MICHINARI"),
    ("/service/", "MICHINARI"),
    ("/contact/", 'id="form"'),
    ("/assets/v5/base.css", "{"),
    ("/assets/v5/main.js", "function"),
]


def check_page(path, marker):
    url = BASE + path
    req = urllib.request.Request(url, headers={"User-Agent": "michinari-uptime-check", "Cache-Control": "no-cache"})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            body = r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return f"{url} がエラーを返しています（HTTP {e.code}）"
    except (OSError, ValueError) as e:   # DNS・接続・証明書・時間切れ
        return f"{url} につながりません（{e}）"
    if marker not in body:
        return f"{url} は開けますが、中身がいつものページと違います"
    return None


def check_cert():
    if not BASE.startswith("https://"):
        return None
    try:
        with socket.create_connection((HOST, 443), timeout=20) as s:
            with ssl.create_default_context().wrap_socket(s, server_hostname=HOST) as t:
                end = ssl.cert_time_to_seconds(t.getpeercert()["notAfter"])
    except OSError as e:
        return f"https の証明書を確認できません（{e}）"
    days = int((end - time.time()) / 86400)
    print(f"証明書の残り: {days}日")
    if days < CERT_DAYS:
        return f"https の証明書があと {days} 日で切れます。GitHub の Settings → Pages で自動更新が止まっていないか確認してください"
    return None


def main():
    pending = [(lambda p=p, m=m: check_page(p, m)) for p, m in PAGES] + [check_cert]
    problems = []
    for n in range(1, TRIES + 1):
        results = [(c, c()) for c in pending]
        pending = [c for c, msg in results if msg]
        problems = [msg for _, msg in results if msg]
        if not problems:
            break
        print(f"{n}回目: {len(problems)}件の問題", file=sys.stderr)
        if n < TRIES:
            time.sleep(WAIT)
    now = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9)))
    print(f"確認した時刻: {now:%Y-%m-%d %H:%M}（日本時間）")
    for p in problems:
        print("-", p)
    if not problems:
        print("すべて正常です")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
