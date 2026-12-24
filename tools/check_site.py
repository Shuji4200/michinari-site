#!/usr/bin/env python3
"""公開前の点検。HPが開けなくなる・崩れる原因になるものを見つけたら失敗にする。

  python3 tools/check_site.py

見るもの：独自ドメインの設定(CNAME)、主要ページの有無と途中切れ、
ページ内で使うCSS・JS・画像・サイト内リンクの切れ、JSONの書き間違い、サイト全体の容量。
"""
import json
import re
import subprocess
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urljoin, urlsplit

ROOT = Path(__file__).resolve().parent.parent
DOMAIN = "michinari-inc.jp"
MUST_HAVE = [
    ".nojekyll", "404.html", "robots.txt", "sitemap.xml",
    "index.html", "en/index.html", "contact/index.html", "thanks/index.html",
    "service/index.html", "company/index.html", "column/index.html", "document/index.html",
    "assets/v5/base.css", "assets/v5/sub.css", "assets/v5/main.js",
]
MAX_SITE_MB = 800   # GitHub Pages の上限は1GB
SKIP_DIRS = ("tools/", "app-src/", "content/")   # 元データ。content/ は本文の部品なのでページとしては見ない


class Links(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.urls = []

    def handle_starttag(self, tag, attrs):
        for name, value in attrs:
            if not value:
                continue
            if name in ("href", "src", "poster"):
                self.urls.append(value)
            elif name == "srcset":
                self.urls += [p.split()[0] for p in value.split(",") if p.strip()]


def exists(path, files):
    path = unquote(path).lstrip("/")
    if path in ("", "."):
        return "index.html" in files
    if path.endswith("/"):
        return path + "index.html" in files
    return path in files or path + "/index.html" in files or path + ".html" in files


def main():
    # 公開されるのはGitに入っているファイルだけなので、手元だけのファイルは数えない
    out = subprocess.run(["git", "ls-files", "-z"], cwd=ROOT, capture_output=True, check=True).stdout
    files = {f for f in out.decode().split("\0") if f and (ROOT / f).is_file()}
    errors = []

    cname = (ROOT / "CNAME").read_text().strip() if "CNAME" in files else ""
    if cname != DOMAIN:
        errors.append(f"CNAME が {DOMAIN} ではありません（今の中身: {cname!r}）。このまま公開すると独自ドメインで開けなくなります")
    errors += [f"必要なファイルがありません: {f}" for f in MUST_HAVE if f not in files]

    size = sum((ROOT / f).stat().st_size for f in files) / 1024 / 1024
    if size > MAX_SITE_MB:
        errors.append(f"サイトの容量が {size:.0f}MB です（上限の目安 {MAX_SITE_MB}MB）")

    for f in sorted(files):
        if f.endswith(".json"):
            try:
                json.loads((ROOT / f).read_text(encoding="utf-8"))
            except ValueError as e:
                errors.append(f"JSONが壊れています: {f}（{e}）")

    pages = [f for f in sorted(files) if f.endswith(".html") and not f.startswith(SKIP_DIRS)]
    for page in pages:
        text = (ROOT / page).read_text(encoding="utf-8", errors="replace")
        if re.search(r"^(<{7} |>{7} )", text, re.M):
            errors.append(f"Gitの衝突の印が残っています: {page}")
        # 別ページへ移すだけの短いページ（en.html など）は </html> を省いている
        if "</html>" not in text.lower() and 'http-equiv="refresh"' not in text.lower():
            errors.append(f"ページが途中で切れています（</html> がない）: {page}")
        parser = Links()
        parser.feed(text)
        base = f"https://{DOMAIN}/{page}"
        for url in dict.fromkeys(parser.urls):
            u = urlsplit(urljoin(base, url.strip()))
            if u.scheme in ("http", "https") and u.netloc == DOMAIN and not exists(u.path, files):
                errors.append(f"リンク切れ: {page} → {url}")

    print(f"{len(pages)}ページ、{size:.0f}MB を点検しました")
    for e in errors:
        print("NG", e)
    if errors:
        print(f"問題が {len(errors)} 件あります")
        return 1
    print("問題はありません")
    return 0


if __name__ == "__main__":
    sys.exit(main())
