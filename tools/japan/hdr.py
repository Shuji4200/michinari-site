"""/japan/ のヘッダーの切り替え（事業・言語）。build.py と ja_page.py から使う。"""

# ヘッダーの切り替え（事業・言語）。ja_page.py からも使う
def switch(cls, label, items, cur_href=None, aria=""):
    li = "".join(f'<li><a href="{h}"{f' lang="{lg}" hreflang="{lg}"' if lg else ""}{" aria-current=\"true\"" if h == cur_href else ""}>{t}</a></li>' for t, h, lg in items)
    return f'<details class="jsw {cls}"><summary aria-label="{aria}">{label}</summary><ul>{li}</ul></details>'

GLOBE = '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.6 2.6 3.8 5.6 3.8 9s-1.2 6.4-3.8 9c-2.6-2.6-3.8-5.6-3.8-9S9.4 5.6 12 3z"/></svg>'
BIZ_EN = [("Japan market entry", "/japan/", None), ("Marketing &amp; FDM", "/en/services/#fdm", None), ("Website production &amp; care", "/en/services/#homepage", None),
          ("AI for operations", "/en/services/#ai", None), ("All services", "/en/services/", None)]
BIZ_JA = [("日本企業の方へ（橋渡し）", "/japan/ja.html", None), ("海外企業の日本進出支援", "/service/global/", None), ("FDM（現場に入るマーケター）", "/service/fdm/", None),
          ("ホームページ制作・運用", "/service/homepage/", None), ("AIで業務改善", "/service/ai/", None), ("サービス一覧", "/service/", None)]
LANG_ITEMS = [("English", "/japan/", "en"), ("日本語", "/japan/ja.html", "ja"), ("한국어", "/ko/", "ko"), ("中文（香港）", "/zh-hk/", "zh-HK")]
JSW_JS = "<script>document.addEventListener('click',e=>document.querySelectorAll('.jsw[open]').forEach(d=>{if(!d.contains(e.target))d.open=false}))</script>"

