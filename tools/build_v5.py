# MICHINARI HP（2026-12 リニューアル）：トップ・サービス・会社情報・お役立ち資料・お問い合わせを書き出す
# 使い方：リポジトリのルートで  python3 tools/build_v5.py && python3 tools/build_site.py
# 文章・料金はこのファイル、トップの中身は tools/v5/top_main.html、見た目は assets/v5/ で直す。
# コラム・お知らせ・会社情報・プライバシーは今まで通り tools/build_site.py（ヘッダー等は tools/legacy_top.html から）
import os, re, html, json
from urllib.parse import urljoin

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
LINE = "https://lin.ee/5DKzvf8P"
FORM_ACTION = "https://formsubmit.co/ajax/6352b40cd9ae72bd79ac8326445ec889"
# 資料ダウンロードの記録先（スプレッドシート「MICHINARI_資料ダウンロード管理」の Apps Script ウェブアプリのURL）。
# 空のあいだはメール通知だけ。作り方は tools/doc_download_apps_script.gs の先頭。
DOC_SHEET_URL = ""

def yen(n):  # 税抜 -> "150,000" と税込
    return f"{n:,}", f"{round(n*1.1):,}"

# ---------------- サービス一覧（ナビ・フッターにも使う） ----------------
SERVICES = [
  # (slug, 名前, 英字, グループ, 一言, 画像, 「〜から」表示)
  ("fdm",           "FDM（現場に入るマーケター）", "FDM",      "現場でつくる",  "会社の中に入り、集客とAIの仕組みを一緒につくって、社内に渡す",     "biz-inhouse.webp", "お見積り"),
  ("marketing",     "マーケティング支援", "MARKETING",     "考える・決める", "社外のマーケティング責任者として、外から計画と判断を支える", "v2-cmo.webp",     "お見積り"),
  ("homepage",      "ホームページ制作・運用", "WEBSITE",     "つくる・守る",  "問い合わせにつながる「型」でつくり、公開後の保守運用まで",             "v2-web.webp",     "30万円〜"),
  ("web-operation", "ホームページ運用",   "OPERATION",     "育てる",       "数字を見て直し続け、問い合わせを増やす",                       "v2-subsidy.webp", "月2万円〜"),
  ("ads",           "Web広告",            "ADVERTISING",   "集める",       "Google・Yahoo!・Instagramなど。最低出稿額なし",       "biz-promo.webp",  "お見積り"),
  ("line",          "公式LINE運用",       "LINE",          "つなぐ",       "友だち集めから配信・分析まで、売上につながるLINEに",           "biz-web.webp",    "お見積り"),
  ("seo",           "AIO/AEO対策",        "AIO/AEO",       "AIに選ばれる", "ChatGPTやGoogleのAI検索で答えに選ばれる記事を、設計から執筆・改善まで（土台はSEO）",           "head-news.webp",  "お見積り"),
  ("video",         "ショート動画",       "SHORT VIDEO",   "知ってもらう", "Instagram・TikTok・YouTubeショートの企画から制作まで",         "v2-inhouse.webp", "お見積り"),
  ("lp",            "LP制作",             "LANDING PAGE",  "申し込んでもらう", "広告やキャンペーンの受け皿になる、1枚の申し込みページ",     "biz-cmo.webp",    "15万円〜"),
  ("ai",            "AI活用・業務変革支援（AX）",   "AI / AX",       "変える",       "資料・議事録・顧客管理の手間をAIで減らす",                     "v2-dx.webp",      "お見積り"),
  ("recruit",       "採用支援",           "RECRUITING",    "採る",         "求人媒体の運用と採用サイトで、応募から面接・着座まで",         "head-works.webp", "お見積り"),
  ("global",        "海外企業の日本進出支援", "JAPAN ENTRY", "つなぐ", "会社をつくる前に日本で小さく試し、協力先探し・設立の段取り・集客まで続けて進める", "hero-tokyo.webp", "お見積り"),
  ("newbiz",        "新規事業支援",       "NEW BUSINESS",  "ひろげる",     "お客さまへのヒアリングと小さなテストで、売れる形を確かめる",   "v2-promo.webp",   "お見積り"),
]

# 一時的に表に出さないサービス（2026-12-22 本人依頼で採用支援を非表示）。
# 一覧・メニュー・フォーム・料金一覧から外し、ページは残すが検索に出さない（noindex・サイトマップ外）。戻すときはここから消す。
HIDDEN_SERVICES = {"recruit", "web-operation"}  # ホームページ運用は12/26に制作ページへまとめた（/service/homepage/#operation）
SERVICES_ALL = SERVICES
SERVICES = [s for s in SERVICES_ALL if s[0] not in HIDDEN_SERVICES]
# 4つの事業と、その中のサービス（トップのOUR BUSINESSと同じ並び）
BIZ_GROUPS = [("01", "FDM", "FDM（伴走型マーケティング）", ["fdm", "marketing", "newbiz"]),
              ("02", "AI / AX", "AI導入・業務変革（AX）", ["ai"]),
              ("03", "MARKETING", "マーケティング支援", ["seo", "ads", "homepage", "lp", "line", "video"]),
              ("04", "GLOBAL", "グローバル事業", ["global"]),
              ("05", "IP", "IP事業（準備中）", [])]
# サービスのページを持たない事業の行き先（海外は /japan/ のサイト）。IP事業は準備中なのでリンクなし
BIZ_LINKS = {"04": [("English Site（海外企業の方へ）", "japan/index.html", "English site", "海外企業の方向けの、英語のご案内です", "hero-city.webp"),
                    ("日本企業の海外連携支援", "japan/ja.html", "Partner", "日本で販売先や協力先を探す海外企業と、日本の会社をおつなぎします", "about-street.webp")]}
SV_BY = {s[0]: s for s in SERVICES}
# サービスのメニュー：5本柱・3列（12/26 本人の指示）。項目は (名前, URL, [(下の段の名前, URL)])、URLが None は押せない（準備中）
SV_PILLARS = [
  [("FDM", "伴走型マーケティング", [("FDM（Forward Deployed Marketer）", "/service/fdm/", []), ("外部CMO・事業成長支援", "/service/marketing/", []), ("新規事業支援", "/service/newbiz/", [])]),
   ("AI / AX", "AI導入・業務変革", [("AI活用・業務変革支援（AX）", "/service/ai/", []), ("AIマーケティング内製化支援", "/service/ai/#inhouse", [])])],
  [("MARKETING", "マーケティング支援", [("デジタルマーケティング支援", "/service/shisaku/#find", [("SEO・AIO/LLMO", "/service/seo/"), ("Web広告", "/service/ads/")]),
                                       ("PR・インフルエンサー支援", "/service/shisaku/#find", []),
                                       ("Web制作・CRM運用", "/service/shisaku/#lead", [("ホームページ制作・運用", "/service/homepage/"), ("LP制作", "/service/lp/"), ("公式LINE運用", "/service/line/"), ("ショート動画", "/service/video/")]),
                                       ("支援施策一覧を見る", "/service/shisaku/", [])])],
  [("GLOBAL", "グローバル事業", [("海外企業の日本進出支援", "/service/global/", []), ("日本企業の海外連携支援", "/japan/ja.html", []), ("English Site", "/japan/", [])]),
   ("IP", "IP事業", [("IP事業 — Coming Soon", None, [])])],
]
# 会社案内の6項目（12/26 本人の指示で9→6に。会社の信用を示す場所）。(キー, 名前, 英字, URL)
COMPANY = [
  ("about",    "会社概要",         "PROFILE",  "/about/"),
  ("vision",   "企業理念",         "PHILOSOPHY", "/company/vision/"),
  ("greeting", "代表メッセージ",   "MESSAGE",  "/company/greeting/"),
  ("business", "事業内容",         "BUSINESS", "/company/business/"),
  ("strength", "MICHINARIの強み",  "STRENGTH", "/company/strength/"),
  ("news",     "お知らせ",         "NEWS",     "/news/"),
]
# サービス案内の「選ばれる理由」（会社案内から移した3ページ）
REASONS = [
  ("target", "私たちのお客さま",       "OUR CLIENTS", "/service/reasons/target/"),
]
# 会社案内から移したページの古いURL → 新しい場所
MOVED = {"company/difference": "/company/strength/#difference", "company/method": "/company/strength/#method",
         "company/target": "/service/reasons/target/", "company/price": "/service/reasons/", "company/online": "/service/reasons/"}
DROPPED = {"price", "online"}   # 12/26 本人「オンライン・適正価格のページはいらない」（古いURLは選ばれる理由へ送る）

TRI = '<svg viewBox="0 0 100 100"><path d="M22 12 L88 50 L22 88 Z"/></svg>'

# 5つのバリュー（ベイスと同じく、線のアイコン＋ひとこと）
VAL_ICON = {'逆算': '<path d="M6 34h8V24h8V14h8V6h8"/><path d="M34 6h4v4"/><circle cx="8" cy="9" r="3"/><path d="M11 9h10"/><path d="M18 6l3 3-3 3"/>', '数字': '<path d="M6 36h32"/><rect x="9" y="22" width="5" height="12" rx="1"/><rect x="19.5" y="15" width="5" height="19" rx="1"/><rect x="30" y="8" width="5" height="26" rx="1"/>', '現場に入る': '<circle cx="14" cy="9" r="4"/><circle cx="29" cy="9" r="4"/><path d="M8 36l3-12 4 3 3 9"/><path d="M14 18v6"/><path d="M23 36l3-12 4 3 3 9"/><path d="M29 18v6"/><path d="M18 22h7"/>', '手渡す': '<path d="M4 28h8l6 4h10a3 3 0 0 0 0-6h-8"/><path d="M12 24l6-3h6"/><rect x="20" y="6" width="14" height="12" rx="2"/><path d="M24 10h6M24 14h4"/>', 'AIで減らす': '<path d="M22 4l-10 18h9l-3 14 12-20h-9z"/>'}
VALS = [('逆算', '売上の目標から、やることを決める'), ('数字', '感覚ではなく、数字で判断する'), ('現場に入る', '中に入って、一緒につくる'), ('手渡す', 'ノウハウを社内に残す'), ('AIで減らす', 'AIで手間を減らし、価値ある仕事に時間を使う')]
def val_ic(k):
    return f'<svg class="vic" viewBox="0 0 40 40" aria-hidden="true">{VAL_ICON[k]}</svg>'

def rel(depth):
    return "/"  # 本番では絶対パス

# メガメニュー（大項目にマウスを乗せると、横に広いパネルで中項目が並ぶ）
DOC_MENU = [("growth-checklist", "集客・AI活用 チェックリスト", "集客・AI"), ("fdm-guide", "FDM サービス資料", "サービス資料"),
            ("btob-strategy-sheet", "狙う会社を決める BtoB戦略シート", "戦略づくり"), ("hp-checklist", "問い合わせが来るHP チェックリスト", "HP改善"),
            ("marketing-3months", "最初の3か月ガイド", "進め方"), ("ai-task-sheet", "AIで減らせる業務 書き出しシート", "AI活用"),
            ("media-guide", "Web広告・SNS 媒体ユーザー早見表", "広告・SNS"), ("ai-search-guide", "AI検索（AIO・AEO・LLMO）ガイド", "集客の基本"),
            ("japan-entry-guide", "日本進出支援 サービス資料", "サービス資料")]

def mega(en, ja, top, items):
    li = "".join(f'<li><a href="{u}">{"<small>" + c + "</small>" if c else ""}<span>{t}</span></a></li>' for t, u, c in items)
    return (f'<div class="mega"><div class="mega__in"><a class="mega__h" href="{top}"><b>{en}</b><span>{ja}</span></a>'
            f'<ul class="mega__g">{li}</ul></div></div>')

def mega_cols(en, ja, top, cols):
    # cols = [[(英字, 日本語, [(名前, URL)]), ...], ...]：列ごとに、カテゴリの見出しとその中のサービス
    def grp(g):
        def one(it):
            t, u = it[0], it[1]
            subs = it[2] if len(it) > 2 else []
            if u is None:
                return f'<li class="mega__soon"><span>{t}</span></li>'
            sub = ('<ul class="mega__s">' + "".join(f'<li><a href="{su}">{st}</a></li>' for st, su in subs) + '</ul>') if subs else ""
            return f'<li><a href="{u}"><span>{t}</span></a>{sub}</li>'
        li = "".join(one(it) for it in g[2])
        return f'<div class="mega__cat"><p class="mega__ch"><b>{g[0]}</b><span>{g[1]}</span></p><ul class="mega__g mega__g--1">{li}</ul></div>'
    body = "".join('<div class="mega__col">' + "".join(grp(g) for g in c) + "</div>" for c in cols)
    return (f'<div class="mega"><div class="mega__in"><a class="mega__h" href="{top}"><b>{en}</b><span>{ja}</span></a>'
            f'<div class="mega__cols">{body}</div></div></div>')

def header(d):
    r = rel(d)
    sv = "".join(f'<li class="dd__g">{g[2]}</li>' + "".join(f'<li><a href="{r}service/{k}/index.html">{SV_BY[k][1]}</a></li>' for k in g[3] if k in SV_BY)
                 + "".join(f'<li><a href="{r}{u}">{t}</a></li>' for t, u, *_ in BIZ_LINKS.get(g[0], []))
                 + (f'<li><a href="{r}service/ip/index.html">IP事業について</a></li>' if g[1] == "IP" else "") for g in BIZ_GROUPS)
    co = "".join(f'<li><a href="{c[3]}">{c[1]}</a></li>' for c in COMPANY)
    sv_sm = "".join(f'<a href="{r}service/{s[0]}/index.html">{s[1]}</a>' for s in SERVICES)
    co_sm = "".join(f'<a href="{c[3]}">{c[1]}</a>' for c in COMPANY)
    m_sv = [("サービス一覧", f"{r}service/index.html", "")]
    for g in BIZ_GROUPS:
        m_sv += [(SV_BY[k][1], f"{r}service/{k}/index.html", g[1]) for k in g[3] if k in SV_BY]
        m_sv += [({"japan/index.html": "英語のサイト（海外企業の方へ）"}.get(u, t), f"{r}{u}", g[1]) for t, u, *_ in BIZ_LINKS.get(g[0], [])]
        if g[1] == "IP": m_sv.append(("IP事業について", f"{r}service/ip/index.html", "IP"))
    def _sv(keys): return [(SV_BY[k][1], f"{r}service/{k}/index.html") for k in keys if k in SV_BY]
    sv_cols = SV_PILLARS
    m_co = [(c[1], c[3], "") for c in COMPANY]
    m_fdm = [("FDMとは", f"{r}fdm/index.html", ""), ("FDMの施策一覧", f"{r}fdm/shisaku/index.html", ""), ("FDMのサービス・料金", f"{r}service/fdm/index.html", ""),
             ("FDM サービス資料（無料）", f"{r}document/fdm-guide/index.html", "")]
    m_doc = [("資料一覧", f"{r}document/index.html", "")] + [(t, f"{r}document/{k}/index.html", c) for k, t, c in DOC_MENU]
    # スマホのメニュー：最初は大項目の一覧、押すとその中の一覧に切り替わる（「← メニュートップ」で戻る）
    def _dl(items):
        out = ""
        for it in items:
            t, u = it[0], it[1]
            if u is None:
                out += f'<li class="dw__soon"><span>{t}</span></li>'
                continue
            out += f'<li><a href="{u}">{t}</a></li>'
            out += "".join(f'<li class="dw__s"><a href="{su}">{st}</a></li>' for st, su in (it[2] if len(it) > 2 else []))
        return out
    def _sub(pid, en, ja, top_t, top_u, body, back=("top", "メニュートップ"), lv=1):
        head = f'<li><a href="{top_u}">{top_t}</a></li>' if top_t else ""
        return (f'<div class="dw__p" id="dw-{pid}" data-lv="{lv}" aria-hidden="true"><button class="dw__back" type="button" data-dw="{back[0]}">{back[1]}</button>'
                f'<p class="dw__h"><b>{en}</b><span>{ja}</span></p><ul class="dw__l">{head}{body}</ul></div>')
    # サービスはもう1段：マーケティング・WEB・AIなどを押すと、その中のサービスが出る
    sv_groups = [g for c in sv_cols for g in c]
    _ttl = lambda e: e if len(e) <= 2 else e.title()
    sv_body = "".join(f'<li><button type="button" data-dw="sv{i}"><span class="dw__cat"><em>{_ttl(g[0])}</em>{g[1]}</span></button></li>' for i, g in enumerate(sv_groups))
    sv_panels = "".join(_sub(f"sv{i}", _ttl(g[0]), g[1], "", "", _dl(g[2]), back=("sv", "サービス"), lv=2) for i, g in enumerate(sv_groups))
    drawer_html = (
        '<div class="dw__p is-on" id="dw-top" data-lv="0"><p class="dw__h"><b>Menu</b><span>メニュー</span></p><ul class="dw__l">'
        '<li><button type="button" data-dw="sv">サービス</button></li><li><button type="button" data-dw="co">会社案内</button></li>'
        '<li><button type="button" data-dw="fdm">FDMとは</button></li><li><button type="button" data-dw="doc">お役立ち資料</button></li>'
        f'<li><a href="https://michinari-inc.jp/column/">コラム</a></li><li><a href="https://michinari-inc.jp/news/">お知らせ</a></li>'
        f'<li><a href="/en/" lang="en" hreflang="en">English</a></li></ul>'
        f'<div class="dw__cta"><a class="pb pb--r pb--ja" href="{r}contact/index.html">無料相談を申し込む<i></i></a>'
        f'<a class="pb pb--g pb--ja" href="{LINE}" target="_blank" rel="noopener">LINEで相談する<i></i></a></div></div>'
        + _sub("sv", "Service", "サービス", "サービス一覧", f"{r}service/index.html", sv_body) + sv_panels
        + _sub("co", "Company", "会社案内", "会社案内トップ", f"{r}company/index.html", _dl([(t, u) for t, u, _ in m_co[1:]]))
        + _sub("fdm", "FDM", "現場に入るマーケター", "FDMとは", f"{r}fdm/index.html", _dl([(t, u) for t, u, _ in m_fdm[1:]]))
        + _sub("doc", "Document", "お役立ち資料（無料）", "資料一覧", f"{r}document/index.html", _dl([(t, u) for t, u, _ in m_doc[1:]])))
    return f'''<header class="hd" id="hd">
  <a class="hd__logo" href="{r}index.html" aria-label="MICHINARI トップ"><img src="{r}img/logo-wordmark.webp" alt="michinari" width="720" height="141"></a>
  <nav class="gnav" aria-label="メインメニュー">
    <ul>
      <li class="mm"><a href="{r}service/index.html">サービス</a>{mega_cols("Service", "サービス", f"{r}service/index.html", sv_cols)}</li>
      <li class="mm"><a href="{r}company/index.html">会社案内</a>{mega("Company", "会社案内", f"{r}company/index.html", m_co)}</li>
      <li class="mm"><a href="{r}fdm/index.html">FDMとは</a>{mega("FDM", "現場に入るマーケター", f"{r}fdm/index.html", m_fdm)}</li>
      <li><a href="https://michinari-inc.jp/column/">コラム</a></li>
      <li><a href="https://michinari-inc.jp/news/">お知らせ</a></li>
      <li class="mm"><a href="{r}document/index.html">お役立ち資料</a>{mega("Document", "お役立ち資料（無料）", f"{r}document/index.html", m_doc)}</li>
    </ul>
    <a class="lng" href="/en/" lang="en" hreflang="en" aria-label="English site">EN</a>
    <a class="pb pb--r" href="{r}contact/index.html">CONTACT<i></i></a>
    <button class="burger" id="burger" aria-label="メニューを開く"><span></span><span></span><span></span></button>
  </nav>
</header>
<div class="drawer" id="drawer">{drawer_html}</div>'''

def footer(d):
    r = rel(d)
    sv = "".join(f'<a href="{r}service/{s[0]}/index.html">{s[1]}</a>' for s in SERVICES)
    co = "".join(f'<a href="{c[3]}">{c[1]}</a>' for c in COMPANY)
    return f'''<footer class="ft">
  <div class="wrap ft__g">
    <div>
      <div class="ft__logo"><img src="{r}img/logo-wordmark.webp" alt="michinari" width="720" height="141"></div>
      <p class="ft__addr">人、企業、社会と。ともに道を歩む。<br>株式会社MICHINARI<br>〒150-0022 東京都渋谷区恵比寿南3-1-1<br>いちご恵比寿グリーングラス6F<br>オンラインで全国対応</p>
      <a class="pb" href="{r}contact/index.html">CONTACT<i></i></a>
    </div>
    <nav class="ft__nav" aria-label="フッターメニュー">
      <div><h4>サービス<span class="en">SERVICE</span></h4><a href="{r}service/index.html">サービス一覧</a>{sv}</div>
      <div><h4>会社案内<span class="en">COMPANY</span></h4>{co}</div>
      <div><h4>コンテンツ<span class="en">CONTENTS</span></h4><a href="{r}fdm/index.html">FDMとは</a><a href="{r}fdm/shisaku/index.html">FDMの施策一覧</a><a href="https://michinari-inc.jp/column/">コラム</a><a href="https://michinari-inc.jp/news/">お知らせ</a><a href="{r}document/index.html">お役立ち資料</a><a href="{r}service/terms/index.html">ご契約の条件</a><a href="{r}contact/index.html">お問い合わせ</a><a href="{LINE}" target="_blank" rel="noopener">公式LINE</a><a href="/en/" lang="en">English</a></div>
    </nav>
  </div>
  <div class="wrap ft__btm"><span><a href="https://michinari-inc.jp/privacy/">プライバシーポリシー</a>　<a href="https://michinari-inc.jp/about/">会社情報</a></span><span class="en">© 2026 MICHINARI Inc.</span></div>
</footer>
<div class="fx" id="fx"><a class="l" href="{LINE}" target="_blank" rel="noopener">LINEで相談</a><a class="r" href="{r}contact/index.html">無料相談</a></div>'''

def page(d, title, desc, body, top=False):
    r = rel(d)
    return f'''<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Barlow:wght@500;600;700&family=Zen+Kaku+Gothic+New:wght@500;700;900&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{r}assets/base.css">
<link rel="stylesheet" href="{r}assets/sub.css">
</head>
<body>
{header(d)}
<main id="top">
{body}
</main>
{footer(d)}
{'' if 'お問い合わせ' in title else f'<div class="sbar" aria-label="ご相談の窓口"><a class="sbar__f" href="{r}contact/index.html">無料相談を申し込む</a><a class="sbar__l" href="{LINE}" target="_blank" rel="noopener">LINEで相談</a></div>'}
<script src="{r}assets/main.js"></script>
</body>
</html>
'''

def ph_hero(d, crumbs, en, ja, catch="", lead="", btns=True):
    r = rel(d)
    cr = '<a href="' + r + 'index.html">TOP</a>' + "".join(f' / <a href="{u}">{t}</a>' if u else f' / {t}' for t, u in crumbs)
    first, rest = en[0], en[1:]
    b = f'<div class="ph-btns"><a class="pb pb--r pb--ja" href="{r}contact/index.html">無料相談を申し込む<i></i></a><a class="pb pb--g pb--ja" href="{LINE}" target="_blank" rel="noopener">LINEで相談する<i></i></a></div>' if btns else ""
    return f'''<section class="ph-hero">
  <div class="hero__line" aria-hidden="true"><svg id="sky1" viewBox="0 0 1400 360" preserveAspectRatio="xMidYMax slice"></svg></div>
  <div class="pl bob" style="right:6%;top:120px;width:clamp(80px,12vw,180px);height:clamp(80px,12vw,180px);--rot:-16deg" aria-hidden="true">{TRI}</div>
  <div class="pl spin" style="right:22%;bottom:30px;width:clamp(40px,5vw,70px);height:clamp(40px,5vw,70px);--c:#a8271e" aria-hidden="true">{TRI}</div>
  <div class="wrap">
    <p class="crumb">{cr}</p>
    <h1 class="hh"><b>{first}</b>{rest}<span class="hh-ja">{ja}</span></h1>
    {f'<p class="ph-catch">{catch}</p>' if catch else ''}
    {f'<p class="ph-lead">{lead}</p>' if lead else ''}
    {b}
  </div>
</section>'''

def sec(inner, cls="bg-w", en=None, ja=None, sub=None, white=False, id=""):
    head = ""
    if en:
        head = f'<div class="sec-t rv"><h2 class="hh{" hh--w" if white else ""}"><b>{en[0]}</b>{en[1:]}<span class="hh-ja">{ja}</span></h2>{f"<p>{sub}</p>" if sub else ""}</div>'
    return f'<section class="sec {cls}"{f" id={chr(34)}{id}{chr(34)}" if id else ""}><div class="wrap">{head}{inner}</div></section>'

def worries(items, ans):
    li = "".join(f'<li class="rv">{t}{f"<small>{s}</small>" if s else ""}</li>' for t, s in items)
    return f'<ul class="wr">{li}</ul><p class="wr-ans rv">{ans}</p>'

def feats(items, n=3):
    out = []
    for i, it in enumerate(items):
        t, p = it[0], it[1]
        ul = "".join(f"<li>{x}</li>" for x in (it[2] if len(it) > 2 else []))
        out.append(f'<article class="rv d{i%3}"><span class="no">{i+1:02d}.</span><h3>{t}</h3><p>{p}</p>{f"<ul>{ul}</ul>" if ul else ""}</article>')
    return f'<div class="fc" style="--n:{n}">{"".join(out)}</div>'

def compare(cols, rows):
    th = "".join(f'<th class="{"me" if i==0 else ""}">{c}</th>' for i, c in enumerate(cols))
    tr = "".join("<tr><th>" + r[0] + "</th>" + "".join(f'<td class="{"me" if i==0 else ""}">{v}</td>' for i, v in enumerate(r[1:])) + "</tr>" for r in rows)
    return f'<div class="cmp-wrap rv"><table class="cmp"><thead><tr><th></th>{th}</tr></thead><tbody>{tr}</tbody></table></div>'

def flow(items):
    li = "".join(f"<li class=\"rv\"><b>{t}</b><p>{p}</p></li>" for t, p in items)
    return f'<ol class="flow" style="--n:{min(len(items),5)}">{li}</ol>'

def prices(plans, notes=(), n=None):
    out = []
    for p in plans:
        ex, inc = yen(p["yen"]) if isinstance(p.get("yen"), int) else (None, None)
        price = f'<p class="yen">{ex}<small>円{p.get("per","")}</small></p><p class="tax">（税込 {inc}円{p.get("per","")}）</p>' if ex else f'<p class="yen" style="font-size:24px">{p.get("label","お見積り")}</p><p class="tax">{p.get("taxnote","")}</p>'
        meta = "".join(f"<span>{m}</span>" for m in p.get("meta", []))
        ul = "".join(f'<li class="{"no" if x.startswith("-") else ""}">{x.lstrip("-")}</li>' for x in p.get("items", []))
        out.append(f'<div class="pc rv{" pop" if p.get("pop") else ""}">{"<span class=badge>おすすめ</span>" if p.get("pop") else ""}<p class="nm">{p["name"]}</p><p class="tg">{p.get("tag","")}</p>{price}{f"<div class=meta>{meta}</div>" if meta else ""}<ul>{ul}</ul></div>')
    nt = "".join(f"<li>{x}</li>" for x in notes)
    return f'<div class="price" style="--n:{n or len(plans)}">{"".join(out)}</div>{f"<ul class=p-note>{nt}</ul>" if nt else ""}'

def ptable(title, rows):
    tr = "".join(f"<tr><th>{a}</th><td>{b}</td></tr>" for a, b in rows)
    return f'<div class="price-sub rv"><h3>{title}</h3><table class="ptable">{tr}</table></div>'

def faq(items):
    return '<div class="faq">' + "".join(f'<details class="rv"><summary>{q}</summary><p>{a}</p></details>' for q, a in items) + "</div>"

def cta(d, title="まずは、無料相談から。", text="今の状況を伺い、MICHINARIで何ができるか、何から始めるとよいかをその場でお伝えします。<br>ご提案とお見積りまでは無料で、契約の義務はありません。"):
    r = rel(d)
    return f'''<section class="cta">
  <div class="pl bob" style="left:-60px;top:-40px;width:260px;height:260px;--c:#fff;--rot:20deg" aria-hidden="true">{TRI}</div>
  <div class="wrap rv"><p class="en" style="letter-spacing:.14em;font-weight:600">CONTACT</p><h2>{title}</h2><p>{text}</p>
  <div class="btns"><a class="pb pb--ja" href="{r}contact/index.html">無料相談を申し込む<i></i></a><a class="pb pb--g pb--ja" href="{LINE}" target="_blank" rel="noopener">LINEで相談する<i></i></a></div></div>
</section>'''

GA4 = """<!-- Google tag (gtag.js) -->
<script async src="https://www.googletagmanager.com/gtag/js?id=G-S1H3SGD2XF"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){dataLayer.push(arguments);}
  gtag('js', new Date());

  // 自分（社内）のアクセス、自動操作のブラウザ、本番以外（github.ioのプレビュー）は数えない。?mn_internal=1 で開くとその端末は以後数えない（?mn_internal=0 で戻す）
  (function(){try{var k='mn_internal',q=location.search;if(/[?&]mn_internal=1/.test(q))localStorage.setItem(k,'1');if(/[?&]mn_internal=0/.test(q))localStorage.removeItem(k);if(localStorage.getItem(k)==='1'||navigator.webdriver||location.hostname!=='michinari-inc.jp')window['ga-disable-G-S1H3SGD2XF']=true;}catch(e){}})();
  gtag('config', 'G-S1H3SGD2XF');
</script>"""
ORIGIN = "https://michinari-inc.jp"
# 旧トップ（1ページ型）の #リンク → 新しいページ
OLD_HASH = {"services": "/service/", "service-cmo": "/service/marketing/", "service-web": "/service/homepage/",
            "service-dx": "/service/ai/", "service-newbiz": "/service/newbiz/", "about": "/company/",
            "members": "/company/", "message": "/company/greeting/", "philosophy": "/company/vision/",
            "flow": "/service/", "contact": "/contact/"}
REDIRECT = "<script>(function(){var m=%s,h=location.hash.slice(1);if(m[h])location.replace(m[h]);})();</script>"


# ---------- 検索結果に出る説明文（title・description）を上書き ----------
# ---------- リンクプレビュー（OGP画像）----------
# ページごとの画像は images/og/p-<url>.jpg。カードの中身は tools/og/cards.json に書き出し、
# node tools/og/render_og.js で画像を作る（作ったあともう一度ビルドすると各ページに反映）。
def og_key(url):
    return url.strip("/").replace("/", "-") or "top"
def og_image_for(url):
    f = f"images/og/p-{og_key(url)}.jpg"
    f = f if os.path.exists(os.path.join(ROOT, f)) else "images/ogp.jpg"
    # 画像を作り直したらURLも変わるように（LINE・Xなどの古い画像の覚え直し対策）
    import hashlib
    return f + "?v=" + hashlib.md5(open(os.path.join(ROOT, f), "rb").read()).hexdigest()[:8]
OG_PAGES = {
  "/": ("Be the Light of Japan.", "人、企業、社会と。<br>ともに<em>道</em>を<em>歩む</em>。", "売上から逆算するWeb集客と、社内で回せる体制づくりを支援。", "v2-cmo.webp"),
  "/service/": ("SERVICE", "サービス一覧", "マーケティング支援・ホームページ制作・Web広告・AIなどを、必要な分だけ。", "biz-web.webp"),
  "/service/terms/": ("TERMS", "ご契約の条件", "月額のサービスは、最低契約期間3か月から。", "v2-subsidy.webp"),
  "/company/": ("COMPANY", "会社案内", "人、企業、社会と。ともに道を歩む。", "head-philosophy.webp"),
  "/company/vision/": ("PHILOSOPHY", "企業理念", "AIとデジタルマーケティングで、価値ある商品やサービスを、必要としている人へ届ける。", "head-philosophy.webp"),
  "/company/greeting/": ("MESSAGE", "代表メッセージ", "企業の価値を、選ばれる理由へ。", "v2-inhouse.webp"),
  "/company/strength/": ("STRENGTH", "MICHINARIの強み", "売上の目標から逆算し、成果に責任を持つ。", "biz-cmo.webp"),
  "/company/business/": ("BUSINESS", "事業内容", "AIとWebで、事業成長の仕組みをつくる。", "biz-web.webp"),
  "/service/reasons/": ("REASONS", "選ばれる理由", "MICHINARIが選ばれる理由。", "v2-subsidy.webp"),
  "/service/reasons/target/": ("OUR CLIENTS", "私たちのお客さま", "マーケティングの担当がいない、これから成長したい会社へ。", "biz-inhouse.webp"),
  "/service/ip/": ("IP｜COMING SOON", "IP事業（準備中）", "新しい事業を準備しています。", "about-street.webp"),
  "/contact/": ("CONTACT", "まずは、<br>無料相談から。", "今の状況を伺い、何から始めるとよいかをお伝えします。", "v2-cta.webp"),
  "/document/": ("DOCUMENT", "お役立ち資料<em>（無料）</em>", "かんたんな入力だけで、すぐにダウンロードできます。", "head-news.webp"),
  "/en/": ("Be the Light of Japan.", "Walk the path<br>with <em>people</em>, <em>companies</em><br>and society.", "Marketing support, web marketing and AI for growing companies in Japan.", "v2-cmo.webp"),
  "/en/services/": ("SERVICES", "Services &amp; Pricing", "Marketing support, websites, ads, LINE and AI — month by month.", "biz-web.webp"),
  "/en/company/": ("COMPANY", "About MICHINARI", "Walk the path with people, companies and society.", "head-philosophy.webp"),
  "/en/contact/": ("CONTACT", "Start with a<br>free consultation.", "Tell us where you are now. We reply in English.", "v2-cta.webp"),
}
def dump_og_cards():
    cards = []
    for u, (lb, t, sub, img) in OG_PAGES.items():
        if u in ("/", "/en/"):
            continue  # トップ（日・英）は本物のファーストビューを撮る：node tools/og/render_top_fv.js
        cards.append({"out": f"images/og/p-{og_key(u)}.jpg", "label": lb, "title": t, "sub": sub, "img": f"images/{img}", "lang": "en" if u.startswith("/en/") else "ja"})
    for slug, name, en, grp, one, img, frm in SERVICES:
        cards.append({"out": f"images/og/p-service-{slug}.jpg", "label": en, "title": name, "sub": one, "price": frm, "img": f"images/{img}", "lang": "ja"})
    for d in DOCS:
        cards.append({"out": f"images/og/p-document-{d['slug']}.jpg", "label": "無料PDF・" + d["en"], "title": d["title_br"], "sub": d["card"], "img": f"document/{d['slug']}/p01.jpg", "doc": True, "lang": "ja"})
    cols = [c for c in json.load(open(os.path.join(ROOT, "content", "columns.json"), encoding="utf-8")) if c.get("publish", True)]
    for c in cols:
        cards.append({"out": f"images/og/c/column-{c['slug']}.jpg", "label": "COLUMN・" + c["cat"], "title": re.sub(r"【[^】]*】", "", c["title"]), "sub": "", "img": c["image"], "col": True, "lang": "ja"})
    os.makedirs(os.path.join(HERE, "og"), exist_ok=True)
    json.dump(cards, open(os.path.join(HERE, "og", "cards.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# 検索結果に出すタイトル（お客さまが検索する言葉を前に）
SVC_TITLE = {
  "marketing": "マーケティング支援｜社外の責任者が計画と判断を支える｜料金・進め方",
  "homepage": "問い合わせが来るホームページ制作｜料金・進め方",
  "web-operation": "ホームページ運用・改善｜数字を見て問い合わせを増やす｜料金",
  "ads": "Web広告の運用代行（Google・Yahoo!・Instagram）｜料金・進め方",
  "line": "公式LINEの運用代行｜友だち集めから配信・分析まで｜料金",
  "seo": "AIO/AEO対策（AI検索対策）｜ChatGPT・GoogleのAIに選ばれる記事の設計から執筆まで（SEOも土台から）｜料金",
  "video": "ショート動画の制作（Instagram・TikTok・YouTubeショート）｜料金",
  "lp": "LP制作｜広告の受け皿になる申し込みページ｜料金・進め方",
  "ai": "AI活用・業務変革支援（AX）｜業務の見直しとAIマーケティングの内製化",
  "newbiz": "新規事業支援｜ヒアリングと小さなテストで売れる形を確かめる｜料金",
  "global": "海外企業の日本進出支援｜6週間のテストから協力先探し・設立・集客まで",
}
def _svc_meta():
    out = {}
    for slug, name, en, grp, one, img, frm in SERVICES_ALL:
        price = "課題・支援体制に応じて個別にお見積り" if frm == "お見積り" else f"{frm}（税抜）"
        out[f"/service/{slug}/"] = (f"{SVC_TITLE[slug]}｜MICHINARI" if slug in SVC_TITLE else f"{name}の内容と費用｜MICHINARI", f"{one}。費用は{price}。オンラインで全国対応しています。まずは無料相談からお気軽にどうぞ。")
    return out
META = {
  "/service/": ("サービス一覧｜FDM・マーケティング支援・HP制作・Web広告・AI｜MICHINARI",
                "MICHINARIのサービスの一覧です。FDM（現場に入るマーケター）、マーケティング支援、ホームページ制作・運用、Web広告、公式LINE、SEO記事、ショート動画、LP制作、AI活用・業務変革支援（AX）、新規事業支援、海外企業の日本進出支援を、5つの柱でご紹介します。具体的な手法は支援施策一覧にまとめています。"),
  "/company/": ("会社案内｜MICHINARI（ミチナリ）",
                "MICHINARI（ミチナリ）の会社案内です。会社概要・沿革のほか、ミッション・ビジョン、代表あいさつ、ほかの会社とのちがい、売上から逆算する進め方をご紹介します。"),
  "/company/vision/": ("ミッション・ビジョン・バリュー｜MICHINARI",
                "MICHINARIのミッションは、AIとデジタルマーケティングで、価値ある商品やサービスを必要としている人へ届けること。「人、企業、社会と。ともに道を歩む。」を掲げ、逆算・数字・現場に入る・手渡す・AIで減らすの5つを大切にしています。"),
  "/company/greeting/": ("代表ご挨拶｜MICHINARI",
                "MICHINARI代表 河本修司のごあいさつです。企業の価値を選ばれる理由に変えるために、なぜマーケティング支援を始めたのか、どんな会社と一緒に歩みたいのかをお伝えします。"),
  "/company/difference/": ("ほかの会社とのちがい｜MICHINARI",
                "制作会社や広告代理店とMICHINARIのちがいをご紹介します。作る・売るだけでなく、売上の目標から逆算して成果に責任を持ち、ノウハウを社内に残すところまで伴走します。"),
  "/company/method/": ("MICHINARI流 逆算メソッド｜売上目標から施策を決める進め方",
                "売上の目標から、必要な商談数・問い合わせ数・アクセス数を逆算し、いちばん効く一手から始めるMICHINARIの進め方をご紹介します。"),
  "/service/reasons/target/": ("私たちのお客さまは誰か｜MICHINARI",
                "MICHINARIがお手伝いしているのは、マーケティングの担当がいない、これから成長したい会社です。どんな状況の会社に向いているかをご紹介します。"),
  "/service/reasons/price/": ("適正価格でご提供できる理由｜MICHINARI",
                "品質は下げずにムダなコストを下げる。オンラインでの進行やAIの活用など、MICHINARIが適正な価格でサービスをご提供できる理由をご紹介します。"),
  "/service/reasons/online/": ("オンラインで進めるメリット｜全国対応｜MICHINARI",
                "打ち合わせはオンラインで全国対応。移動の時間とコストをなくし、早く・安く・しっかり進められるオンライン支援のメリットをご紹介します。"),
  "/service/terms/": ("ご契約の条件｜月額は最低3か月から｜MICHINARI",
                "MICHINARIのご契約の条件です。月額のサービスは最低契約期間3か月で、4か月目からは1か月ごとの更新です。解約の連絡期限、お支払い、料金に含まないものをまとめています。"),
  "/document/": ("お役立ち資料（無料）｜MICHINARI",
                "マーケティングやWeb集客、AIによる業務改善に役立つ資料を無料でご用意しています。社内での検討にお使いください。"),
  "/document/marketing-3months/": ("マーケ担当がいない会社の 最初の3か月ガイド（無料PDF）｜MICHINARI",
                "マーケティングの担当がいない会社が、最初の3か月でやることと、やらないことをまとめた無料ガイドです。目標の立て方、5つの数字、毎週の短い定例まで。かんたんな入力のあと、すぐにダウンロードできます。"),
  "/document/btob-strategy-sheet/": ("狙う会社を決める BtoB戦略シート（無料PDF）｜MICHINARI",
                "BtoBの会社が、今のお客さまから次に声をかける20社と伝えることを決めるための無料ワークシートです。会社選びの点数表、1社1枚シート、数字の逆算、90日の計画表つき。かんたんな入力のあと、すぐにダウンロードできます。"),
  "/document/ai-task-sheet/": ("AIで減らせる業務 書き出しシート（無料PDF）｜MICHINARI",
                "社内の業務を書き出して仕分けるだけで、AIに任せられる業務が見つかる無料のワークシートです。記入例・よく減らせる業務10・2週間で試す計画シートつき。かんたんな入力のあと、すぐにダウンロードできます。"),
  "/document/fdm-guide/": ("FDM（現場に入るマーケター）サービス資料（無料PDF）｜MICHINARI",
                "FDM（Forward Deployed Marketer）とは何か、代理店や顧問とのちがい、最初の3か月の進め方、向いている会社のチェック、支援の段階と費用をまとめた無料のサービス資料です。かんたんな入力のあと、すぐにダウンロードできます。"),
  "/document/growth-checklist/": ("売上につながる 集客・AI活用 チェックリスト（無料PDF）｜MICHINARI",
                "30の質問に答えるだけで、集客・ホームページ・問い合わせ対応・AI活用のどこから手をつけるとよいかが分かる無料のチェックリストです。かんたんな入力のあと、PDFをすぐにダウンロードできます。"),
  "/document/hp-checklist/": ("問い合わせが来るホームページ チェックリスト（無料PDF）｜MICHINARI",
                "30の質問に答えるだけで、ホームページのどこを直せば問い合わせが増えるかが分かる無料のチェックリストです。かんたんな入力のあと、PDFをすぐにダウンロードできます。"),
  "/works/": ("制作例｜ショッピングサイトのデモ｜MICHINARI",
                "MICHINARIが作ったショッピングサイトのデモをご覧いただけます。商品の比較、30秒診断、カートから購入手続きまでの流れを、実際に動かして確かめられます。架空のお店で作った制作例です。"),
  "/contact/": ("お問い合わせ・無料相談｜MICHINARI",
                "MICHINARIへのお問い合わせ・無料相談のお申し込みはこちら。フォームまたは公式LINEから受け付けています。今の状況を伺い、何から始めるとよいかをお伝えします。"),
}
META.update(_svc_meta())
META["/service/fdm/"] = ("FDM（現場に入るマーケター）｜マーケの担当がいない会社の現場に入る｜MICHINARI",
                "マーケティングの担当がいない会社の現場に入るFDM（Forward Deployed Marketer）。届いた問い合わせの返信や見積もりから直し、集客とAIの仕組みを一緒につくって社内に渡します。費用は課題と支援体制に応じて個別にお見積りします。")
NOINDEX = {"/thanks/", "/404.html"} | {f"/service/{k}/" for k in HIDDEN_SERVICES}

def _txt(s):
    return html.unescape(re.sub(r"<[^>]+>", "", s)).strip()

def page_ld(url, content, desc):
    """下層ページの構造化データ（パンくず・ページの種類・サービス・FAQ）"""
    if url == "/" or url in NOINDEX:
        return None
    org = {"@id": ORIGIN + "/#organization"}
    g = []
    m = re.search(r'<p class="crumb">(.*?)</p>', content, re.S)
    if m:
        items, pos = [], 1
        for href, t in re.findall(r'<a href="([^"]+)">(.*?)</a>', m.group(1)):
            items.append({"@type": "ListItem", "position": pos, "name": "ホーム" if t == "TOP" else _txt(t), "item": re.sub(r"index\.html$", "", urljoin(ORIGIN + url, href))}); pos += 1
        last = _txt(m.group(1).split("/")[-1])
        if last and not last.startswith("<"):
            items.append({"@type": "ListItem", "position": pos, "name": last, "item": ORIGIN + url})
        g.append({"@type": "BreadcrumbList", "@id": ORIGIN + url + "#breadcrumb", "itemListElement": items})
    h1 = re.search(r'<span class="hh-ja">(.*?)</span>', content)
    name = _txt(h1.group(1)) if h1 else ""
    kind = "ContactPage" if url == "/contact/" else "AboutPage" if url.startswith("/company/") else "CollectionPage" if url == "/service/" else "WebPage"
    wp = {"@type": kind, "@id": ORIGIN + url + "#webpage", "url": ORIGIN + url, "name": name, "description": desc,
          "inLanguage": "ja", "isPartOf": {"@id": ORIGIN + "/#website"}, "about": org, "publisher": org}
    if m: wp["breadcrumb"] = {"@id": ORIGIN + url + "#breadcrumb"}
    g.append(wp)
    if url.startswith("/service/") and url != "/service/":
        offers = []
        for nm, yn, per in re.findall(r'<p class="nm">(.*?)</p>.*?<p class="yen">([\d,]+)<small>円([^<]*)</small>', content, re.S):
            offers.append({"@type": "Offer", "name": _txt(nm), "price": yn.replace(",", ""), "priceCurrency": "JPY",
                           "priceSpecification": {"@type": "UnitPriceSpecification", "price": yn.replace(",", ""), "priceCurrency": "JPY", "valueAddedTaxIncluded": False,
                                                  **({"unitText": "月"} if "月" in per else {})}})
        sv = {"@type": "Service", "@id": ORIGIN + url + "#service", "name": name, "serviceType": name, "description": desc, "url": ORIGIN + url,
              "provider": org, "areaServed": {"@type": "Country", "name": "日本"}, "availableChannel": {"@type": "ServiceChannel", "serviceUrl": ORIGIN + "/contact/"}}
        if offers: sv["offers"] = offers
        g.append(sv)
    if url == "/service/":
        g.append({"@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": s[1], "url": f"{ORIGIN}/service/{s[0]}/"} for i, s in enumerate(SERVICES)]})
    g.extend(globals().get("EXTRA_LD", {}).get(url, []))
    qa = re.findall(r'<details class="rv"><summary>(.*?)</summary><p>(.*?)</p></details>', content, re.S)
    if qa:
        g.append({"@type": "FAQPage", "@id": ORIGIN + url + "#faq", "mainEntity": [{"@type": "Question", "name": _txt(q), "acceptedAnswer": {"@type": "Answer", "text": _txt(a)}} for q, a in qa]})
    return {"@context": "https://schema.org", "@graph": g}


def write(path, content):
    import json
    url = "/" + path[:-len("index.html")] if path.endswith("index.html") else "/" + path
    # 画像・CSS・リンクを本番の置き場所に合わせる
    content = re.sub(r'(?:\.\./)+img/', '/images/', content)
    content = content.replace('"/img/', '"/images/')
    content = content.replace('"img/', '"/images/')
    content = content.replace('/assets/base.css', '/assets/v5/base.css').replace('/assets/sub.css', '/assets/v5/sub.css').replace('/assets/main.js', '/assets/v5/main.js')
    content = content.replace('https://michinari-inc.jp/', '/')
    content = re.sub(r'href="(/?(?:[a-z][\w/-]*/)?)index\.html"', lambda m: 'href="%s"' % (m.group(1) or '/'), content)
    if url in META:
        content = re.sub(r'<title>.*?</title>', lambda _: '<title>%s</title>' % html.escape(META[url][0]), content, count=1)
        content = re.sub(r'<meta name="description" content="[^"]*">', lambda _: '<meta name="description" content="%s">' % html.escape(META[url][1]), content, count=1)
    m = re.search(r'<title>(.*?)</title>', content); title = m.group(1) if m else 'MICHINARI'
    m = re.search(r'<meta name="description" content="([^"]*)">', content); desc = html.unescape(m.group(1)) if m else ''
    head = [GA4,
            '<link rel="icon" href="/favicon.ico" sizes="any">',
            '<link rel="icon" type="image/png" href="/favicon-32.png" sizes="32x32">',
            '<link rel="apple-touch-icon" href="/apple-touch-icon.png">',
            '<link rel="manifest" href="/site.webmanifest">',
            '<link rel="canonical" href="%s%s">' % (ORIGIN, url),
            '<meta property="og:type" content="website">',
            '<meta property="og:site_name" content="MICHINARI">',
            '<meta property="og:title" content="%s">' % title,
            '<meta property="og:description" content="%s">' % html.escape(desc),
            '<meta property="og:url" content="%s%s">' % (ORIGIN, url),
            '<meta property="og:image" content="%s/%s">' % (ORIGIN, og_image_for(url)),
            '<meta property="og:locale" content="ja_JP">',
            '<meta name="twitter:card" content="summary_large_image">',
            '<meta name="twitter:image" content="%s/%s">' % (ORIGIN, og_image_for(url)),
            '<meta name="twitter:site" content="@shuji2000_jp">']
    if url in NOINDEX:
        head.insert(1, '<meta name="robots" content="noindex">')
    ld = page_ld(url, content, desc)
    if ld:
        head.append('<script type="application/ld+json">%s</script>' % json.dumps(ld, ensure_ascii=False).replace("</", "<\\/"))
    if url == "/":
        # tools/build_site.py が hreflang・構造化データをこの間に書き込む
        head.append('<!-- SEO:HEAD:BEGIN（tools/build_site.py が生成：hreflang・構造化データ・所有権確認タグ） -->\n<!-- SEO:HEAD:END -->')
        head.append(REDIRECT % json.dumps(OLD_HASH))
        head.append("<script>(function(){var d=document.documentElement,s=0;try{s=sessionStorage.getItem('mc_splash')}catch(_){}d.classList.add(s||matchMedia('(prefers-reduced-motion: reduce)').matches?'no-splash':'splash-on')})();</script>")
    content = content.replace('<link rel="preconnect"', "\n".join(head) + '\n<link rel="preconnect"', 1)
    full = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    open(full, "w", encoding="utf-8").write(content)

# ======================================================================
#  サービス詳細
# ======================================================================
# FDM・マーケティング支援で共通の3段階（2026-12-23 本人決定。初月無料は終了）
FDM_PLANS = [
  dict(name="はじめるプラン", tag="まず相談相手がほしい・何から直すか決めたい", yen=50000, per="/月", meta=["手に入るもの：戦略シート1枚"],
       items=["戦略シート1枚（狙う相手・直す順番・数字の目標）", "毎月の数字レポートと改善案", "毎月の打ち合わせ（60分）", "チャットでの相談"]),
  dict(name="一緒に進めるプラン", tag="やることは決まったが、手が足りない", yen=150000, per="/月", meta=["手に入るもの：AIの仕組み1つ＋手順書"],
       items=["はじめるプランの内容すべて", "AIを使った仕組みを1つつくって渡す（例：問い合わせへの返信の下書き、見積もり後の連絡文）", "手順書とAIへの指示文集", "外注先への依頼内容の整理"]),
  dict(name="現場に入るプラン", tag="仕組みを広げて、社内で回せるようにしたい", yen=250000, per="/月", meta=["手に入るもの：社内で回せる仕組み"],
       items=["一緒に進めるプランの内容すべて", "仕組みづくりを続けて進める（同時に進めるのは1つまで。終わったら次へ）", "社内のマーケティング会議への参加と進行のとりまとめ", "担当の方への引き継ぎ完了まで"]),
]
FDM_NOTES = ["表示は税抜価格です。最低契約期間は3か月で、4か月目からは1か月ごとの更新です（終了は1か月前までにご連絡ください）。",
             "「現場に入るプラン」は、引き継ぎまで進めるため3か月を一区切りにおすすめしています。一社ずつ丁寧に進めるため、同時にお受けできるのは2社までです。",
             "ツールの利用料・広告費・交通費などは実費です。",
             "ホームページ制作、広告の運用、記事や動画の制作は、各サービスのプランを組み合わせます。"]
FDM_NOTES_PAGE = FDM_NOTES + ["料金は、作業の時間ではなく、手に入るもので決めています。AIで作業を短くできるぶん、時間ではなく「何が社内に残るか」でお約束します。"]
# マーケティング支援は「外から見て決める右腕」。料金の段階はFDMと同じで、プランの名前と中身を役割に合わせる
MKT_PLANS = [
  dict(name="相談プラン", tag="まず相談相手がほしい・何から直すか決めたい", yen=50000, per="/月", meta=["月5時間まで"],
       items=["集客の数字の確認と改善案（月1回）", "毎月の打ち合わせ（60分）", "チャットでの相談", "提案・見積りの確認", "-制作・配信などの実作業"]),
  dict(name="とりまとめプラン", tag="外注先が多く、全体を見る人がいない", yen=150000, per="/月", meta=["月12時間まで"],
       items=["相談プランの内容すべて", "毎月追う数字と、やることの順番づくり", "外注先への依頼内容の整理", "代理店・制作会社との打ち合わせに同席", "社内への説明と手順書"]),
  dict(name="責任者プラン", tag="マーケティングの責任者を任せたい", yen=250000, per="/月", meta=["月25時間まで"],
       items=["とりまとめプランの内容すべて", "社内のマーケティング会議の進行", "外注先・社内の進行のとりまとめ", "予算の配分と見直しの提案", "担当の方の育成"]),
]
MKT_NOTES = [FDM_NOTES[0], "「責任者プラン」は時間をしっかり取るため、同時にお受けできるのは2社までです。",
             FDM_NOTES[2], FDM_NOTES[3], "会社の中に入って仕組みを一緒につくり、社内に渡すところまで任せたい場合は、FDMをご覧ください。"]
# 支援の範囲と見守りの中身（tools/docs/build_fdm_guide.py の SCOPE・CARE とそろえる）
FDM_SCOPE = [["問い合わせ対応", "返信のひな形、一覧表、見積もり後の連絡の決まり", "お客さまの代わりに返信・電話・商談をすること"],
             ["ホームページ", "直す場所と文章の案、制作会社への依頼内容づくり", "更新作業、制作（別途お見積り）"],
             ["広告・SNS・LINE", "数字の確認、改善案、代理店との調整", "配信や投稿の作業、広告費"],
             ["AI", "使う仕事選び、指示文、今ある道具でつくる仕組み", "基幹システムやアプリの開発"],
             ["社内への定着", "手順書、使い方の説明、担当の方の練習", "社員の方の管理や評価"]]
FDM_CARE = [["毎月の点検", "仕組みが使われているか、AIの下書きの抜き取り確認", "すべての下書きの確認"],
            ["修正", "ひな形・指示文・手順書の小さな修正", "新しい仕組みづくり、仕事の流れが変わるときのつくり直し"],
            ["道具の変更", "AIの種類が変わったときの動作確認と調整", "別の道具への移し替え"],
            ["ご相談", "チャット、月1回の会議", "研修"],
            ["困ったとき", "チャットで受け付け、なるべく早く最初のお返事", "夜間・休日の対応"]]
# 業種ごとに最初の1か月ですること（tools/docs/build_fdm_guide.py の IND とそろえる）
FDM_IND = [["リフォーム・工務店", "見積もりを出した10件の、その後", "見積もり後の連絡文と、送る日の表"], ["建設会社", "元請けと直接の仕事の割合", "施工実績3件と、見積もり依頼フォーム"],
           ["人材派遣会社", "応募から最初の電話までの時間", "自動返信、電話の当番表、連絡文"], ["動画制作会社", "納品した会社の、2回目の受注", "納品後の質問表と、次の提案の型"],
           ["町工場・部品加工", "図面が届いてから返事までの日数", "受け取った日の返信と、加工事例5件"], ["旅館・ホテル", "予約サイトと公式サイトの人数", "公式で予約する理由と、宿泊のお礼の文"],
           ["不動産会社（空き家）", "決まらなかった相談の理由", "査定の説明書と、半年後の連絡文"], ["自動車整備工場", "半年以内に車検が来る方の一覧", "2か月前の案内文と、電話で聞くこと"]]
SV = {}

def sctable(head, rows):
    # スマホでは1行ずつカードにする（data-h が見出しになる）
    return ('<table class="sct rv"><thead><tr>' + "".join(f'<th scope="col">{h}</th>' for h in head) + "</tr></thead><tbody>"
            + "".join(f'<tr><th scope="row">{r[0]}</th>' + "".join(f'<td data-h="{head[i + 1]}">{x}</td>' for i, x in enumerate(r[1:])) + "</tr>" for r in rows) + "</tbody></table>")

def fig(name, alt, w, h, cap=""):
    return f'<figure class="svfig rv"><picture><source media="(max-width:640px)" srcset="/images/column/{name}-sp.webp"><img src="/images/column/{name}.webp" alt="{alt}" width="{w}" height="{h}" loading="lazy"></picture>{f"<figcaption>{cap}</figcaption>" if cap else ""}</figure>'

# HTMLの図解（tools/v5/diagrams.py）
exec(open(os.path.join(HERE, "v5", "diagrams.py"), encoding="utf-8").read())

# FDMの2つの入り口（日本企業用）：最初に見るもの・つくるもの・社内に渡すもの
FDM_ENTRY = [("企業に売る（BtoB）", "今のお客さまと、商談が止まっている所", "狙う会社のリスト、提案資料、展示会の準備、商談後の連絡文", "会社ごとの進み具合の表と、連絡の手順書"),
             ("消費者に売る（BtoC）", "問い合わせの数と、見積もりのあとの連絡", "ホームページ・地図検索・広告・LINEの改善、連絡文のひな形", "毎月の数字の表と、返信・連絡の手順書")]

def fdm_entry():
    hd = ["入り口", "最初に見るもの", "つくるもの", "社内に渡すもの"]
    rows = "".join(f'<tr id="entry-{i}"><th><span class="enr"><span class="eno">{i}</span><span>{t}</span></span></th>' + "".join(f'<td data-h="{h}">{x}</td>' for h, x in zip(hd[1:], xs)) + '</tr>'
                   for i, (t, *xs) in enumerate(FDM_ENTRY, 1))
    return (DIAG["fdm-iriguchi"]
            + '<table class="sct sct--e rv"><thead><tr>' + "".join(f"<th>{h}</th>" for h in hd) + f'</tr></thead><tbody>{rows}</tbody></table>'
            + '<p class="rv fdm-links"><a class="pb pb--ja" href="/column/btob-strategy/">企業に売る会社の戦略<i></i></a><a class="pb pb--ja" href="/column/reform-followup/">リフォーム・工務店の進め方<i></i></a></p>'
            + '<p class="fdm-ovs rv">海外の会社が日本で売るための支援は、専用のページでご案内しています。<a href="/service/global/">海外企業の日本進出支援</a></p>')

# 無料相談でわかること（料金の下に置き、無料相談へつなぐ）
FREE_TALK = ('<div class="ftalk rv"><p class="ftalk__en">FREE CONSULTATION</p><h3>まずは無料相談で、<em>何ができるか</em>を聞いてみてください。</h3>'
  '<ol><li><b>伺うこと</b>今の集客の数字と、手間のかかっている仕事</li><li><b>その場でお伝えすること</b>どこから直すと効くか、MICHINARIで何ができるか</li><li><b>そのあと</b>ご提案とお見積りまで無料。契約の義務はありません</li></ol>'
  '<p class="ftalk__btn"><a class="pb pb--r pb--ja" href="/contact/index.html">無料相談を申し込む<i></i></a><a class="pb pb--g pb--ja" href="' + LINE + '" target="_blank" rel="noopener">LINEで相談する<i></i></a></p><p class="ftalk__nt">オンラインで伺います。どのプランが合うかも、相談の中で一緒に決めます。</p></div>')
SV["fdm"] = dict(
  who=("bg-w", "WHO YOU SELL TO", "企業向けも、消費者向けも", fdm_entry()),
  catch="マーケの担当がいない会社に、<br><em>現場に入るマーケター</em>を。",
  lead="広告を増やす前に、届いた問い合わせの返信・見積もり・その後の連絡から直します。集客とAIの仕組みを一緒につくり、担当の方だけで回せるようになったら引き継ぎます。FDM（Forward Deployed Marketer）の支援を、小さく始めて必要な分だけ広げられます。",
  worries=[("問い合わせは来るのに、返信や見積もりが追いつかない", "気づいたら、ほかの会社に決まっている"),
           ("提案はもらうが、社内に実行する人がいない", "いつも計画で止まってしまう"),
           ("AIを使いたいが、どの仕事から始めればいいか分からない", "試した人だけが使って、広がらない")],
  ans="現場を見て、<em>使える形になるまで</em>一緒に進めます。",
  intro=("bg-c", "WHAT IS FDM", "FDMとは", fig("fdm-compare", "顧問・コンサル、広告代理店・運用代行、FDMの3つの頼み方のちがい。FDMは仕組みと手順書が社内に残る", 1600, 865)
         + '<p class="svtx rv">FDMは、IT企業で広がった「FDE（お客さまの現場に入るエンジニア）」の考え方を、マーケティングに当てはめた新しい呼び名です。決まった定義はまだないため、MICHINARIでは<b>「現場に入る・一緒につくる・社内に渡す」</b>の3つをそろえた支援をFDMと呼んでいます。くわしくは<a href="/fdm/">コラム「FDMとは？」</a>にまとめました。</p>'
         + DIAG["fdm-nayami"]
         + '<h3 class="svh3 rv" style="margin-top:3rem"><span>先</span>作業の前に、戦略を1枚にまとめます</h3>' + fig("fdm-abm-order", "3か月の順番。1か月目に見極めて戦略シート1枚、2か月目に仕事を1つ直してひな形とAIへの指示文、3か月目に手順書を渡す", 1600, 606)
         + '<p class="svtx rv">最初の1か月で、今のお客さまが続いている理由を確かめます。まだ続いていなければ、商品と伝え方から直します。続いていて、相手の会社を名前で数えられるなら、狙う会社を決めて深く入ります。個人のお客さまが中心なら、検索や紹介で広く集めます。決め方は<a href="/column/abm-pmf/">コラム「PMFとABMのちがいと使い分け」</a>で紹介しています。最初の1か月は戦略づくりまでをご一緒し、その後のひな形づくりは、会議で確認しながら社内で進めていただきます。</p>'),
  feats=[("集客を立て直す", "問い合わせの数字を一緒に見て、ホームページ・広告・SNSのどこから直すかを決め、実行まで進めます。", ["問い合わせの数の見える化", "直す順番の決定", "外注先への依頼の整理"]),
         ("AIで手間を減らす", "返信、見積もりの下書き、毎月の報告など、くり返しの仕事を見つけて、AIを使った仕組みに変えます。", ["問い合わせへの返信の下書き", "見積もり・提案書のたたき台", "毎月の報告書づくり"]),
         ("社内に渡す", "担当の方が一人で使えるように、手順書とAIへの指示文を残し、使いながら引き継ぎます。", ["だれでも使える手順書", "AIへの指示文集", "情報の扱い方のルール"])],
  cmp=(["MICHINARIのFDM", "顧問・コンサル", "広告代理店"],
       [["関わり方", "現場に入り、一緒につくる", "会議で助言する", "広告などの作業を代わりに行う"], ["実行", "◯", "△", "◯"], ["社内の仕事の見直し", "◯", "△", "×"], ["社内への引き継ぎ", "◯", "△", "×"], ["社内に残るもの", "仕組みと手順書", "計画と考え方", "結果のレポート"]]),
  extra=("bg-c", "OUR FDM", "3つの特徴と、実際にすること", '<h3 class="svh3 rv"><span>1</span>問い合わせのあとから直す</h3>' + DIAG["fdm-toiawase"] + fig("fdm-calc", "計算例。問い合わせ20件のうち商談に進む割合が40%なら受注2件。60%に上げると受注3件。40%のまま3件にするには問い合わせが30件必要", 1600, 783)
         + '<p class="svtx rv">届いた問い合わせを受注につなげるほうが、広告費をかけずに早く試せます。返信のひな形やAIへの指示文は<a href="/column/inquiry-response/">コラム</a>でも公開しています。問い合わせ自体が少ない場合は、ホームページや広告から直します。</p>'
         + '<h3 class="svh3 rv"><span>2</span>終わり方を、始める前に決める</h3>' + DIAG["fdm-hikitsugi"] + fig("fdm-handover", "社内に渡せたと言える5つの条件。一人で1か月使えた、別の人もできる、名義が自社にある、やめる基準がある、自分たちで直せる", 1600, 545)
         + '<p class="svtx rv">ずっと頼り続けていただくためではなく、社内に渡すための支援です。5つの条件の確かめ方は<a href="/column/fdm-handover/">コラム</a>にまとめました。</p>'
         + '<h3 class="svh3 rv"><span>3</span>小さく始めて、必要な分だけ広げる</h3><p class="svtx rv">最初は数字を見て、どの施策から始めるかを決めるところから。仕組みづくり、現場での引き継ぎと、必要になったときだけ支援の範囲を広げます。</p>'
         + fig("fdm-day", "現場に入る1日の例。10時に数字を見る、10時半に仕事を横で見る、11時半に仕組みをつくる、14時に使ってもらう、15時半に手順を残す", 1600, 810)
         + '<h3 class="svh3 rv"><span>例</span>業種ごとに、最初にすること</h3>'
         + sctable(["業種", "最初に見るもの", "つくるもの"], FDM_IND)
         + '<p class="svtx rv">問い合わせの表、連絡文、AIへの指示文、手順書の実物は、<a href="/column/fdm-work-example/">コラム「FDMは具体的に何をする？」</a>で公開しています。</p>'),
  extra2=("bg-w", "SCOPE & CARE", "支援の範囲と、引き継いだあと", '<h3 class="svh3 rv"><span>1</span>考える・つくる・教えるまでがFDMです</h3>'
         + sctable(["仕事", "FDMに入るもの", "別料金・行わないこと"], FDM_SCOPE)
         + '<h3 class="svh3 rv"><span>2</span>窓口は、お互いに1人ずつ</h3><p class="svtx rv">お客さまには、つくったものを最後に受け取る担当の方を1人決めていただきます。MICHINARIは責任者が窓口になり、やり取りはチャットと月1回の会議で進めます。今の代理店や制作会社との契約は、そのままで大丈夫です。</p>'
         + '<h3 class="svh3 rv"><span>3</span>引き継いだあとも、動き続けるように</h3><p class="svtx rv">引き継いでから1か月は、つくったものの不具合を無料で直します。担当の方だけで回せるようになったら、そこで終えて大丈夫です。</p>'
         + '<p class="svtx rv" style="margin-top:2.5rem"><b>業種別の進め方：</b><a href="/column/reform-followup/">リフォーム会社・工務店</a>、<a href="/column/construction-direct-orders/">建設会社</a>、<a href="/column/staffing-application-response/">人材派遣会社</a>、<a href="/column/video-production-orders/">動画制作会社</a>、<a href="/column/factory-inquiry/">町工場・部品加工</a>、<a href="/column/ryokan-direct-booking/">旅館・ホテル</a>、<a href="/column/vacant-house-consultation/">不動産会社</a>、<a href="/column/car-inspection-repeat/">自動車整備工場</a>のコラムで、直す順番とひな形を紹介しています。</p>'),
  flow=[("無料相談", "オンラインで、集客の状況と手間のかかる仕事を伺います。"), ("数字と仕事の確認", "最初の1か月で、問い合わせの数字と仕事の流れを確認します。"), ("改善を試す", "効きそうなところから1つずつ試します。"), ("3か月の振り返り", "数字を見て、続ける・広げる・終えるを一緒に決めます。"), ("引き継ぎ", "担当の方だけで回せる形にして、引き継ぎます。")],
  plans=FDM_PLANS, notes=FDM_NOTES_PAGE,
  after=FREE_TALK + '<p class="rv" style="text-align:center;margin-top:2.5rem;display:flex;gap:.875rem;justify-content:center;flex-wrap:wrap"><a class="pb pb--ja" href="/document/fdm-guide/index.html">FDMのサービス資料を見る<i></i></a><a class="pb pb--ja" href="/fdm/shisaku/index.html">FDMの施策一覧を見る<i></i></a><a class="pb pb--ja" href="/fdm/index.html">FDMとは（くわしい解説）<i></i></a></p>',
  faq=[("ほかのFDMの会社とは、何がちがいますか？", "マーケティングの担当がいない会社に向けて、問い合わせのあとの返信や見積もりから直すこと、引き継ぎの条件を先に決めること、小さく始めて必要な分だけ広げられることが特徴です。大きなシステムの開発や常駐が必要な場合は、ほかの会社が合います。国内8社の比較はコラム「FDMの会社を比較」にまとめています。"),
       ("FDMとは何の略ですか？", "Forward Deployed Marketer（フォワード・デプロイド・マーケター）の略です。会社の現場に入り、集客やAIの仕組みを一緒につくって、社内に渡すマーケターを指します。"),
       ("FDEとのちがいは何ですか？", "FDEはお客さまの現場でシステムをつくるエンジニア、FDMは現場で集客とマーケティングの仕組みをつくるマーケターです。MICHINARIのFDMは、大きなシステムの開発は行いません。"),
       ("マーケティング支援とは何がちがいますか？", "マーケティング支援は外から全体を見て、計画と判断を支える役割です。FDMは会社の中に入り、問い合わせ対応やAIの仕組みを一緒につくって、社内に渡すところまで受け持ちます。"),
       ("小さく始めて、あとから広げられますか？", "はい。最初は範囲をしぼって始め、支援の範囲は3か月ごとの振り返りで必要だと感じたときだけ広げます。"),
       ("AIに詳しい人が社内にいなくても大丈夫ですか？", "はい。今の仕事を伺うところから始め、専門用語を使わずに説明します。使い方の手順書もお渡しします。"),
       ("社内では何を用意すればいいですか？", "窓口になる担当の方を1人決めていただき、アクセス解析などを見られるようにしてください。現場に入るプランでは、担当の方に週2時間ほどお時間をいただきます。"),
       ("企業向けの商売でも、個人のお客さま向けでも頼めますか？", "はい。どちらも対応します。企業向けは狙う会社選びと商談後の連絡、個人向けは検索・広告・LINEと見積もり後の連絡を中心に進めます。"),
       ("地方の会社でも頼めますか？", "はい。全国からご依頼いただけます。進め方はご相談のうえで決めます。")])

SV["marketing"] = dict(
  catch="社外の<em>マーケティング責任者</em>として、<br>計画と判断を支える。",
  lead="制作会社でも広告代理店でもない、中立な立場の「右腕」です。外から全体を見て、代理店や制作会社の提案を見きわめ、やることの順番を決め、社内外のメンバーへの指示まで整えます。中に入って仕組みを一緒につくる場合はFDMが合います。",
  worries=[("代理店や制作会社の提案が、妥当なのか判断できない", "見積りや施策の良し悪しを相談できる人がいない"),
           ("広告・HP・SNSを別々に頼んでいて、全体を見る人がいない", "それぞれが自分の担当だけを見ている"),
           ("社内にマーケティングが分かる人がいない", "担当が替わるたびに、やり方が引き継がれない")],
  ans="その悩み、<em>社外の責任者</em>が一緒に整理します。",
  feats=[("提案・見積りの見きわめ", "代理店や制作会社からの提案・見積り・レポートを、中立な立場で確認し、聞くべきことをお伝えします。"),
         ("やることの順番を決める", "売上の目標から逆算し、毎月追う数字と、いちばん効く打ち手から順番を決めます。"),
         ("社内外への指示を整える", "社内の担当者や外注先への依頼内容を、ずれが出ない形にまとめます。"),
         ("社内の勉強会", "会議の時間を使って、数字の見方や考え方を担当の方にお伝えします。")],
  cmp=(["MICHINARI", "制作会社", "広告代理店"],
       [["立場", "今の契約のまま確認（乗り換えは前提にしない）", "制作を受注したい", "広告費を増やしたい"],
        ["提案・見積りの確認", "◯", "△", "△"],
        ["社内の育成", "◯", "×", "×"],
        ["外注先への指示づくり", "◯", "△", "△"],
        ["実行（制作・配信）", "一緒に進める（制作は別プラン）", "◯", "◯"]]),
  flow=[("無料相談", "オンラインで今の状況とお悩みを伺います。"), ("現状の確認", "数字や提案書を拝見し、課題を整理します。"), ("ご提案", "やることと役割分担、プランをご提案します。"), ("開始", "支援の範囲を決めて始めます。"), ("振り返り・伴走", "毎月の打ち合わせで改善を進め、3か月ごとにプランを見直します。")],
  plans=MKT_PLANS, notes=MKT_NOTES,
  after='<p class="rv" style="text-align:center;margin-top:2.5rem"><a class="pb pb--ja" href="/service/fdm/index.html">中に入って一緒につくる「FDM」を見る<i></i></a></p>',
  faq=[("FDMとは何がちがいますか？", "マーケティング支援は、外から全体を見て、計画と判断を支える役割です。FDMは会社の中に入り、問い合わせ対応やAIの仕組みを一緒につくって、社内に渡すところまで受け持ちます。"),
       ("社内にWebが分かる人がいなくても大丈夫ですか？", "はい。いない会社ほどお役に立てます。専門用語を使わずに、決めることと順番をお伝えします。"),
       ("今の代理店との契約はそのままでいいですか？", "そのままで大丈夫です。提案やレポートを一緒に確認し、必要なときだけ見直しをご提案します。"),
       ("最低契約期間はありますか？", "はい。3か月です。4か月目からは1か月ごとの更新で、終了したい月の1か月前までにご連絡いただければ終えられます。")])

# マーケティング支援：PRとデジタル広告を、お客さまの動き（認知〜リピート）にそって組み合わせる図（12/29 本人の依頼。型だけ参考、言葉と色は自社）
MK_FUNNEL = (
  '<div class="mfun rv">'
  '<div class="mfun__side mfun__side--l"><p class="mfun__h"><small>PR・CONTENT</small>戦略PR</p><ul>'
  + "".join(f"<li>{x}</li>" for x in ["プレスリリース", "PR・イベント", "インフルエンサー", "オウンドメディア", "SNS・アフィリエイト", "SEO・AIO・MEO対策"])
  + '</ul></div>'
  '<div class="mfun__mid" aria-label="お客さまの動き">'
  '<div class="mfun__top">' + "".join(f'<p class="mfun__s mfun__s{i}">{x}</p>' for i, x in enumerate(["接触・認知", "興味・関心", "検索", "問い合わせ<br>申込"])) + '</div>'
  '<div class="mfun__bot">' + "".join(f'<p class="mfun__s mfun__b{i}">{x}</p>' for i, x in enumerate(["シェア", "リピート"])) + '</div>'
  '</div>'
  '<div class="mfun__side mfun__side--r"><p class="mfun__h"><small>DIGITAL ADS</small>デジタル広告</p><ul>'
  + "".join(f"<li>{x}</li>" for x in ["コネクテッドTV<small>（TVer・ABEMAなど）</small>", "タクシー広告", "YouTube広告", "SNS広告", "ディスプレイ広告", "検索連動型広告"])
  + '</ul></div></div>'
  '<p class="svtx rv" style="text-align:center;margin-top:2rem">知ってもらう段階から、検索・申込、その後のシェアやリピートまで。<br class="only-pc">PRと広告を別々に頼むのではなく、お客さまの動きにそって一つの計画にまとめます。</p>')
SV["marketing"]["intro"] = ("bg-w", "PR × DIGITAL ADS", "PRとデジタル広告を、お客さまの動きでつなぐ", MK_FUNNEL)

SV["homepage"] = dict(
  catch="センスではなく<em>データと戦略</em>で、<br>問い合わせにつながるホームページを。",
  lead="問い合わせが来るホームページには「型」があります。見た目のよさだけでなく、5秒で伝わる言葉、迷わない導線、計測の設定まで、成果から逆算してつくります。公開したあとも、保守運用で止まらないように守ります。",
  worries=[("ホームページはあるのに、問い合わせがほとんど来ない", "見た目は悪くないのに、反応がない"),
           ("どこを直せばいいのか分からない", "作った会社に聞いても、はっきりした答えがない"),
           ("作って終わりで、更新も計測もできていない", "アクセス数や問い合わせ数を見ていない")],
  ans="成果が出るホームページには<em>「型」</em>があります。",
  intro=("bg-w", "STRUCTURE", "問い合わせにつながる3つの「型」", DIAG["hp-katachi"]),
  feats=[("見える「型」", "5秒で伝わる最初の一言、ヘッダーの問い合わせボタン、サービスごとの説明、入力しやすいフォームなど、見て分かる部分を整えます。",
          ["最初の一言（キャッチ）", "問い合わせボタンの位置", "入力しやすいフォーム"]),
         ("見えない「型」", "ページ同士のつながり、検索されやすい作り、スマホでの表示速度、セキュリティ、計測の設定など、見えない部分も整えます。",
          ["検索されやすい作り", "表示速度とSSL", "Googleアナリティクスの設定"]),
         ("公開してからの「型」", "公開して終わりにせず、数字を見て直していく仕組みまでつくります。運用プランとセットにできます。",
          ["毎月の数字のレポート", "改善の提案", "更新しやすい仕組み"])],
  flow=[("無料相談", "目的・ターゲット・今の課題を伺います。"), ("ご提案・お見積り", "ページ構成と費用、スケジュールをご提案します。"), ("設計", "伝える内容と導線、ページ構成を決めます。"), ("デザイン・制作", "デザインを確認いただきながら制作します。"), ("公開・運用", "公開後は数字を見て改善を続けます。")],
  extra2=("bg-w", "OPERATION", "公開したあとの保守運用", '<div id="operation"></div><p class="svtx rv">つくって終わりにしないために、公開後は月2万円からの保守運用をご用意しています。ほかの会社がつくったホームページでも、WordPressなど一般的な仕組みであればお受けできます。</p>'
         + sctable(["保守運用（月2万円〜）", "入るもの", "別のご相談"], [["守る", "セキュリティ更新の見守り", "サーバーの引っ越し"], ["直す", "不具合時の優先対応、簡単な文章の修正（月1回）", "ページの追加・つくり直し"], ["見る", "毎月のアクセスレポート", "数字を見ての改善の実行（FDMで承ります）"]])),
  table=("公開後の保守運用", [("保守運用（セキュリティ更新の見守り・不具合時の対応・簡単な修正 月1回・毎月のアクセスレポート）", "<b>20,000</b>円〜/月（税込22,000円〜）")]),
  plans=[dict(name="ライト", tag="まずは会社の紹介ページを", yen=300000, per="〜", meta=["5ページまで", "約8週"],
              items=["会社・事業の紹介", "文章はお客さまにご用意いただき、当社で読みやすく整えます", "お問い合わせフォーム", "スマホ対応", "計測の設定", "補助金の活用もご相談可"]),
         dict(name="スタンダード", tag="問い合わせを増やしたい・広告を出したい", yen=500000, per="〜", pop=True, meta=["8ページまで", "約12週"],
              items=["ライトの内容すべて", "文章づくり（お話を伺ってつくります）", "サービスごとのページ", "問い合わせまでの導線設計", "一部ページの更新機能", "広告用ページとしても使える作り"]),
         dict(name="プロ", tag="採用ページや検索対策もまとめて", label="個別お見積り", meta=["9ページ以上"],
              items=["スタンダードの内容すべて", "採用ページ", "コラム（ブログ）機能", "検索対策を意識した設計", "大きなサイトの設計・公開後の運用設計"])],
  notes=["表示は税抜価格のお見積り例です。ページ数や機能により変わります。", "サーバー・ドメイン・SSLの費用は別途です。", "公開後の保守運用は月2万円〜です（最低契約期間は3か月、4か月目からは1か月ごとの更新）。"],
  faq=[("費用はどれくらいかかりますか？", "制作費は30万円〜（税抜）が目安です。ページ数や機能、文章づくりの有無を伺って、無料でお見積りします。"),
       ("文章や写真がなくても頼めますか？", "はい。ヒアリングをもとに文章をつくり、写真の撮り方や素材選びもご相談に乗ります。"),
       ("今のホームページの一部だけ直すこともできますか？", "できます。保守運用のプランで、数字を見ながら少しずつ直す進め方もあります。"),
       ("公開後に自分たちで更新できますか？", "スタンダード以上は、お知らせなどを社内で更新できる仕組みにします。"),
       ("遠方でも頼めますか？", "はい。打ち合わせはオンラインで行い、全国からご依頼いただけます。")])

SV["web-operation"] = dict(
  catch="作ったホームページを、<br><em>問い合わせが増える</em>ホームページへ。",
  lead="ホームページは「管理」と「運用」がちがいます。止まらないように守る管理に加えて、数字を見て直し続ける運用で、問い合わせを増やします。",
  worries=[("問い合わせが少ない・質が低い", "来ても売り込みばかり"),
           ("アクセス数が増えない", "検索で見つけてもらえていない"),
           ("何をすれば良くなるのか分からない", "効果を測る方法がない")],
  ans="まずは<em>無料の現状分析</em>から始めます。",
  feats=[("アクセスを増やす", "検索やGoogleマップで見つけてもらうための見直しをします。"),
         ("サイト内の流れを整える", "見てほしいページへ、迷わず進める流れに直します。"),
         ("問い合わせ率を上げる", "ボタンの位置や言葉、フォームの項目を見直し、問い合わせまでの取りこぼしを減らします。")],
  flow=[("無料相談", "今のホームページの状況を伺います。"), ("無料の現状分析", "アクセス解析などの数字から課題を洗い出します。"), ("ご提案", "直す順番とプランをご提案します。"), ("運用開始", "毎月の数字をもとに改善します。"), ("振り返り", "成果を確認し、次の打ち手を決めます。")],
  plans=[dict(name="安心メンテ", tag="止まらないように守る", yen=20000, per="/月",
              items=["セキュリティ更新の見守り", "不具合時の優先対応", "簡単な文章修正（月1回）", "毎月のアクセスレポート"]),
         dict(name="PDCAサポート", tag="数字を見て改善を提案", yen=50000, per="/月",
              items=["安心メンテの内容すべて", "数字の分析", "改善のご提案"]),
         dict(name="問い合わせ改善", tag="一緒に問い合わせを増やす", yen=150000, per="/月", pop=True,
              items=["PDCAサポートの内容すべて", "ヒートマップ分析", "改善の実行サポート", "毎月の振り返り会"]),
         dict(name="マーケ統括", tag="Web全体をまとめて任せる", yen=250000, per="/月",
              items=["問い合わせ改善の内容すべて", "外注先の管理", "社内のマーケティング会議に参加"])],
  notes=["表示は税抜価格です。サイトの状態や目的により変わります。", "無料の現状分析のあと、小さな範囲から始めることもできます。", "最低契約期間は3か月です。4か月目からは1か月ごとの更新です。"],
  faq=[("ほかの会社が作ったホームページでも大丈夫ですか？", "はい。WordPressなど一般的な仕組みであれば対応できます。"),
       ("成果が出るまでどれくらいかかりますか？", "内容によりますが、3〜6か月を目安にしてください。"),
       ("無料の現状分析だけでもいいですか？", "はい。分析だけで終わっても費用はかかりません。")])

SV["ads"] = dict(
  catch="広告運用とクリエイティブを<em>まとめて</em>。<br>最低出稿額なし。",
  lead="広告の配信だけでなく、バナーや広告用ページ（LP）づくり、数字の分析までまとめて担当します。まずは無料で効果のシミュレーションをお出しします。",
  worries=[("広告費をかけているのに、問い合わせが増えない", ""), ("代理店のレポートを見ても、良いのか悪いのか分からない", ""), ("バナーやLPを作る人と、運用する人がバラバラ", "")],
  ans="広告の前に、<em>売れる流れ</em>ができているかを確かめます。",
  feats=[("広告の設計", "目標の数字から逆算し、どの媒体にいくら使うかを決めます。"), ("データにもとづくクリエイティブ", "反応をくらべながら、バナーや広告文を改善します。"), ("LPまでまとめて改善", "広告のあとに見るページまで見直し、問い合わせ率を上げます。")],
  cmp=(["MICHINARI", "一般的な広告代理店", "一般的な制作会社"],
       [["広告の運用", "◯", "◯", "×"], ["バナー・LPの制作", "◯", "△", "◯"], ["数字にもとづく改善提案", "◯", "△", "×"], ["レポートの頻度", "毎週", "毎月", "なし"], ["最低出稿額", "なし", "あることが多い", "—"], ["最低契約期間", "3か月", "会社による（1〜6か月など）", "—"]]),
  flow=[("無料相談", "目標とご予算を伺います。"), ("効果シミュレーション", "無料で見込みの数字をお出しします。"), ("準備", "計測設定とバナー・広告文を用意します。"), ("配信開始", "配信しながら毎週数字を確認します。"), ("改善", "反応を見て、広告とLPを改善します。")],
  plans=[dict(name="運用プラン", tag="広告の配信と週次レポート", label="広告費の20%", taxnote="または月4万円の高い方（税抜）",
              items=["素材の確認と配信設定", "週次の進捗レポート", "バナーの比較データ", "-ヒートマップ分析", "-毎月の振り返り会"]),
         dict(name="運用＋改善", tag="LPの改善レポートつき", yen=50000, per="/月＋運用費",
              items=["運用プランの内容すべて", "ヒートマップ分析", "LP改善レポート（メール）", "-毎月の振り返り会"]),
         dict(name="運用＋コンサル", tag="毎月の振り返りで一緒に改善", yen=150000, per="/月＋運用費", pop=True,
              items=["運用＋改善の内容すべて", "LP改善の資料（社内共有用）", "毎月の振り返り会"])],
  notes=["表示は税抜価格です。広告費は別途、媒体へのお支払いです。", "最低出稿額はありません。最低契約期間は3か月です。"],
  faq=[("広告費はいくらから始められますか？", "最低出稿額はありません。目標の数字から、無理のない金額をご提案します。"),
       ("今の代理店から乗り換えられますか？", "はい。アカウントをそのまま引き継いで運用することもできます。"),
       ("最低契約期間はありますか？", "3か月です。4か月目からは、1週間前までのご連絡で終えられます。")])

SV["line"] = dict(
  catch="友だちを集めて、配信して、<br><em>売上につながる</em>公式LINEに。",
  lead="メールより読まれやすい公式LINEを、友だち集めから配信・分析まで運用します。予約・来店・問い合わせにつながる使い方をご提案します。",
  worries=[("公式LINEを作ったけれど、友だちが増えない", ""), ("何を配信すればいいか分からない", ""), ("配信しても、売上につながっているか分からない", "")],
  ans="配信の前に、<em>友だち集めと目標</em>から決めます。",
  feats=[("初期設定", "アカウントの設定、リッチメニュー、プロフィール、あいさつ文を整えます。"), ("配信の設計と制作", "目標から逆算して、毎月の配信内容と画像をつくります。"), ("分析と改善", "友だちの増え方と配信の反応を毎月まとめ、次の月の計画を立てます。")],
  flow=[("無料相談", "今の使い方と目標を伺います。"), ("初期設定", "アカウントとメニューを整えます。"), ("友だち集め", "店頭・HP・SNSからの集め方をつくります。"), ("配信", "毎月の計画に沿って配信します。"), ("レポート", "反応を見て、次の月の計画を立てます。")],
  plans=[dict(name="立ち上げ", tag="最初の設定をまとめて整える", yen=50000, per="（1回）",
              items=["アカウント・プロフィールの設定", "リッチメニュー・あいさつ文", "Lステップなど配信ツールの初期設定", "友だち集めの導線づくり（HP・店頭・SNS）"]),
         dict(name="おまかせプラン", tag="配信と分析まで任せたい", yen=50000, per="/月", pop=True,
              items=["目標と配信の計画づくり", "画像制作と配信（月4回まで）", "友だち・配信の分析", "毎月のレポートと改善提案", "社内担当者へのレクチャー"])],
  notes=["表示は税抜価格です。", "すでに公式LINEをお持ちの場合は、立ち上げを省いておまかせプランから始められます。", "LINE・配信ツールの月額利用料は別途です。", "最低契約期間は3か月です。4か月目からは、1週間前までのご連絡で終えられます。"],
  faq=[("まだ公式LINEを作っていません。", "アカウントの作成から対応します。"), ("どんな業種に向いていますか？", "店舗・サロン・飲食・住宅・スクールなど、お客さまとくり返しやりとりする業種に特に向いています。"), ("最低契約期間はありますか？", "3か月です。4か月目からは1か月ごとの更新です。")])

SV["ai"] = dict(
  catch="毎日くり返す作業を<em>AIで減らし</em>、<br>営業・提案に時間を使う。",
  lead="資料作成、議事録、問い合わせへの返信、顧客情報の整理など、毎日の作業をAIとクラウドツールで減らします。MICHINARI自身も経営・営業・マーケティングの管理にAIを使っています。",
  worries=[("提案書や報告書をつくるのに、毎回時間がかかる", ""), ("顧客情報や案件の状況が、人やExcelごとにバラバラ", ""), ("AIを使いたいが、どの業務から始めればいいか分からない", "")],
  ans="まずは<em>業務の書き出し</em>から一緒に始めます。",
  intro=("bg-w", "BEFORE / AFTER", "AIで、仕事の流れはこう変わります", DIAG["ai-nagare"]),
  extra=("bg-c", "IN-HOUSE", "AIマーケティング内製化支援", '<div id="inhouse"></div><p class="svtx rv">記事・広告文・SNS投稿・メール配信・毎月のレポートなど、マーケティングのくり返しの仕事を、社内の担当の方がAIで回せるようにします。外注に頼り続けるのではなく、指示文（プロンプト）・ひな形・確認の手順を社内に残します。</p>'
         + sctable(["進め方", "すること", "社内に残るもの"], [["1. 書き出す", "マーケティングの作業と、かかっている時間を書き出す", "作業の一覧と優先順位"], ["2. つくる", "効果の大きい作業から、AIの指示文とひな形をつくる", "指示文集・ひな形"], ["3. 使ってもらう", "担当の方に実際に使ってもらい、つまずく所を直す", "手順書・確認のルール"], ["4. 引き継ぐ", "一人で1か月回せたら引き継ぎ", "続ける・やめるの基準"]])),
  feats=[("業務の棚卸し", "今の業務を書き出し、AIやツールに任せられるところと順番を決めます。"), ("作業を減らす仕組み", "ひな形とAIで、資料や議事録の下書きまで自動でつくれるようにします。"), ("社内への定着", "情報の扱い方などのルールと手順をつくり、社内で使い続けられるようにします。")],
  flow=[("無料相談", "困っている作業を伺います。"), ("業務の棚卸し", "業務を書き出し、効果の大きい順に並べます。"), ("仕組みづくり", "AIとツールで作業を減らす仕組みをつくります。"), ("社内に定着", "使い方の説明とルールづくりをします。"), ("見直し", "使われ方を見て改善します。")],
  plans=[dict(name="内製化支援", tag="3か月で社内に仕組みをつくる", yen=150000, per="/月", pop=True, meta=["3か月"],
              items=["業務の棚卸しと優先順位づけ", "AI・ツールの仕組みづくり", "社内向けの使い方説明会", "利用ルール・手順書の作成"]),
         dict(name="運用・保守", tag="つくった仕組みを守り、育てる", yen=50000, per="/月",
              items=["ダッシュボード・仕組みの保守", "不具合時の対応", "毎月の利用状況の確認", "小さな改善の実施"])],
  notes=["表示は税抜価格です。", "まずは無料の業務診断（オンライン）で、AIで減らせる作業を整理します。", "対象の業務や人数により変わります。診断のあとにお見積りします。"],
  faq=[("社内にITに詳しい人がいなくても大丈夫ですか？", "はい。専門用語を使わずに説明し、使い方の手順書もお渡しします。"), ("情報の扱いが心配です。", "社外に出してよい情報・いけない情報のルールづくりから一緒に行います。")])

SV["global"] = dict(
  catch="日本で売れるかを、<br><em>会社をつくる前に</em>確かめる。",
  lead="日本に進出したい海外企業のチームに入り、日本語のページ・広告・公式LINEで小さく試すところから、日本の協力先探し、会社設立の段取り、日本での集客まで、同じ担当が続けて進めます。ご相談は英語でも日本語でもお受けします。",
  worries=[("日本で売れるか分からないまま、会社や人に投資するのが不安", ""), ("日本語のページや広告、問い合わせへの返信を任せられる人がいない", ""), ("日本の販売先や協力してくれる会社の見つけ方が分からない", "")],
  ans="まず<em>6週間</em>、日本で小さく試します。",
  feats=[("6週間で試す（Japan Test）", "日本向けのページを1枚つくり、少ない広告費と公式LINEで、日本のお客さまの反応と声を確かめます。"),
         ("協力先を探す（Partner Search）", "販売先・代理店・協力してくれる日本の会社の候補を挙げ、日本語で打診し、面談の調整と同席まで行います。"),
         ("設立の段取り", "会社をつくる場合は、提携する司法書士・行政書士・税理士と役割を分け、段取りと日程を管理します。"),
         ("日本での集客を続ける", "日本のマーケティング担当として月ごとに入り、公式LINE・広告・ページを育て、いずれ日本の担当者に引き継ぎます。")],
  cmp=(["MICHINARI", "設立が中心の会社", "マーケティングの代理店"],
       [["会社をつくる前に試す", "6週間のテストから", "ふつうは設立から", "ページや広告は作る"],
        ["日本の協力先探し", "打診・面談・その後の集客まで", "紹介があることも", "ふつうは対象外"],
        ["会社の設立", "専門家と役割を分けて段取り", "書類まで受ける", "対象外"],
        ["日本での集客", "同じ担当が続け、引き継ぐ", "助言が中心", "作業を受ける"]]),
  flow=[("無料相談", "英語・日本語で、商品と状況を伺います。"), ("6週間のテスト", "ページ・広告・LINEで反応を確かめます。"), ("結果の報告", "進む・直す・やめるを一緒に決めます。"), ("協力先探し・設立", "日本の会社への打診と、専門家との段取り。"), ("日本での集客", "月ごとに入り、日本の担当者に引き継ぎます。")],
  plans=[dict(name="Japan Test", tag="6週間で、日本の反応を確かめる", label="お見積り", taxnote="広告費は別", meta=["6週間"],
              items=["市場・競合の確認", "日本向けのページ1枚", "広告・公式LINEでの反応の確認", "想定するお客さまへの聞き取り", "結果の報告と次の3か月の計画"]),
         dict(name="日本のマーケティング担当", tag="日本での集客を、同じ担当が続ける", label="お見積り", taxnote="月額・最低3か月", pop=True,
              items=["日本での集客の計画と実行", "公式LINE・広告・ページの改善", "協力先とのやり取り", "月1回のご報告（英語可）", "日本の担当者への引き継ぎ"]),
         dict(name="Partner Search", tag="日本の協力先を探す", label="お見積り", taxnote="1回ごと",
              items=["協力先の候補リスト", "日本語での打診", "面談の調整と同席", "組んだあとの進め方の整理"])],
  notes=["内容と期間に合わせてお見積りします。まずは無料のオンライン相談（英語・日本語）で、商品と今の状況を伺います。", "登記・在留資格（ビザ）・税務の書類は、提携する司法書士・行政書士・税理士が担当します。専門家への費用は、専門家に直接お支払いいただきます。", "日本の会社をご紹介した際に、紹介料をいただく・お支払いすることはありません。"],
  after='<p style="margin-top:28px;text-align:center"><a class="pb pb--c pb--ja" href="/japan/">英語のサイトを見る（for overseas companies）<i></i></a></p><p style="margin-top:14px;text-align:center"><a class="pb pb--c pb--ja" href="/document/japan-entry-guide/">サービス資料を見る<i></i></a></p>',
  faq=[("英語で相談できますか？", "はい。ご相談とご報告は英語でも日本語でもお受けします。日本の会社とのやり取りは日本語で行います。"),
       ("まだ日本に会社がなくても頼めますか？", "はい。会社をつくる前に、日本で小さく試すことをおすすめしています。"),
       ("会社の設立の書類もつくってもらえますか？", "いいえ。登記やビザの書類は、提携する司法書士・行政書士がつくります。MICHINARIは段取りと進行を受け持ちます。"),
       ("日本の会社の側から相談できますか？", "はい。海外の会社と組みたい日本の会社の方は、<a href=\"/japan/ja.html\">日本企業の方へ</a>のページからご相談ください。")])

SV["newbiz"] = dict(
  catch="今の事業に<em>一本足す</em>。<br>小さく試して、売れる形を確かめる。",
  lead="いきなり大きく投資するのではなく、お客さまへのヒアリングと小さなテストで、売れるかどうかを確かめてから広げます。",
  worries=[("新しい商品・サービスを考えているが、売れるか不安", ""), ("アイデアはあるが、何から手をつければいいか分からない", ""), ("作ってみたものの、思ったより反応がない", "")],
  ans="作る前に、<em>お客さまに聞く</em>ことから始めます。",
  feats=[("お客さまへのヒアリング", "想定するお客さまに話を聞き、本当に困っていることを確かめます。"), ("小さなテスト", "簡単なページや広告で反応を見て、売れる形を探ります。"), ("続けるかの判断", "数字をもとに、続ける・直す・やめるを一緒に判断します。")],
  flow=[("無料相談", "事業のアイデアと状況を伺います。"), ("ヒアリング設計", "誰に何を聞くかを決めます。"), ("小さなテスト", "ページや広告で反応を確かめます。"), ("判断", "続ける・直す・やめるを決めます。"), ("本格展開", "集客と仕組みづくりに進みます。")],
  plans=[dict(name="設計スプリント", tag="1か月で、売れるかを確かめる", yen=250000, per="（1か月）",
              items=["お客さまへのヒアリングの設計と実施", "商品・料金・売り方のたたき台", "テスト用ページ・広告の用意", "続ける・直す・やめるの判断材料"]),
         dict(name="伴走プラン", tag="立ち上げから軌道に乗るまで", yen=250000, per="/月", pop=True, meta=["6か月"],
              items=["設計スプリントの内容", "集客の仕組みづくりと実行", "毎月の数字の振り返り会", "社内の担当者への引き継ぎ"])],
  notes=["表示は税抜価格です。", "まずは無料の新規事業診断（オンライン）で、アイデアと今の事業の強みを整理します。", "期間や範囲に合わせて、マーケティング支援の月額プランと組み合わせることもできます。"],
  faq=[("アイデアの段階でも相談できますか？", "はい。むしろ早い段階でのご相談をおすすめしています。")])

SV["seo"] = dict(
  catch="AIに聞かれたとき、<br><em>答えに選ばれる会社</em>へ。",
  lead="ChatGPTやGoogleの「AI による概要」「AIモード」で質問されたとき、答えの中で御社の情報が使われ、紹介されるように、記事とホームページを整えます（AIO・AEO）。土台はSEOなので、ふつうのGoogle検索でも見つけてもらえます。狙う質問の設計から、執筆、公開後の確認と改善まで行います。",
  worries=[("ChatGPTで業界のことを聞いても、自社の名前が出てこない", "AIの答えにどう載るのか分からない"),
           ("コラムを書いているのに、検索で表示されない", "何を書けばいいかが決まっていない"),
           ("記事は読まれても、問い合わせにつながらない", "記事からサービスへの流れがない"),
           ],
  ans="書く前に、<em>狙う質問と順番</em>を決めます。",
  feats=[("狙う質問の設計", "お客さまが検索する言葉と、AIに聞く質問の両方から、狙うテーマと書く順番を決めます。"),
         ("答えになる記事の執筆", "見出しのすぐ後に答えを書き、数字・事例・会社の情報をそろえて、AIが引用しやすい形で書きます。"),
         ("AIでの紹介のされ方を確かめる", "AI検索での紹介のされ方とサーチコンソールの数字を毎月見て、記事を直します。")],
  intro=("bg-w", "AIO / AEO", "AIO・AEOとは（AI検索への対策）", '<p class="svtx rv"><b>AIO（AI最適化）</b>は、ChatGPTやGoogleのAI検索などの答えの中で、自社の情報が使われるように整える取り組みです。<b>AEO（回答エンジン最適化）</b>は、そのうち「質問への答え」として引用されることを狙う取り組みです。どちらも土台はSEOで、MICHINARIでは記事とホームページをあわせて整えます。</p>' + DIAG["seo-ai-words"] + DIAG["seo-ai-base"]
         + '<p class="rv" style="text-align:center;margin-top:2rem"><a class="pb pb--ja" href="/document/ai-search-guide/index.html">AIO・AEO・LLMOの解説資料を見る（無料）<i></i></a></p>'
         + '<p class="rv" style="text-align:center;margin-top:.875rem"><a class="pb pb--c pb--ja" href="/column/aio-aeo-llmo/">記事で読む：AIO・AEO・LLMOとは？<i></i></a></p>'),
  flow=[("無料の初期解析", "サーチコンソールの閲覧権限をいただき、今の状態を調べます。"), ("キーワード設計", "狙う言葉と書く順番を決めます。"), ("構成・執筆", "記事の構成をつくり、書きます。"), ("公開", "記事からサービスへの流れも整えます。"), ("改善", "毎月の数字を見て、記事を直します。")],
  plans=[dict(name="お試しプラン", tag="まずは月1本から", yen=50000, per="/月",
              items=["キーワードの設計（検索とAIへの質問）", "記事の構成と執筆（月1本）", "公開後の数字の確認", "-一次情報の聞き取り", "-毎月の振り返り会"]),
         dict(name="標準プラン", tag="毎月3本で育てる", yen=150000, per="/月", pop=True,
              items=["キーワードの設計（検索とAIへの質問）", "記事の構成と執筆（月3本）", "一次情報（数字・事例）の聞き取り", "会社の情報をそろえる", "既存記事の改善提案", "毎月の振り返り会"]),
         dict(name="プロプラン", tag="毎月6本で一気に増やす", yen=250000, per="/月",
              items=["標準プランの内容すべて", "記事の構成と執筆（月6本）", "記事からサービスへの導線の改善", "AI検索での紹介のされ方の確認（毎月）"])],
  notes=["表示は税抜価格です。どのプランも、執筆の料金を含みます。", "1本の長さは、3,000〜5,000字が目安です。", "最低契約期間は3か月です。検索の結果が出るまで、3〜6か月の継続をおすすめしています。"],
  faq=[("今あるコラムも見てもらえますか？", "はい。無料の初期解析で、今の記事の順位と直す順番をお伝えします。"),
       ("社内で書いた記事の添削だけでも頼めますか？", "はい。執筆の代わりに、構成づくりと添削だけでもお受けします。"),
       ("どれくらいで成果が出ますか？", "検索の結果に反映されるまで数か月かかります。3〜6か月を目安にしてください。"),
       ("AIOとは何ですか？", "AI最適化のことで、ChatGPTやGoogleのAI検索などの答えの中で、自社の情報が使われ、紹介されるように整える取り組みです。くわしくは<a href=\"/document/ai-search-guide/\">解説資料</a>にまとめています。"),
       ("AEOとは何ですか？", "回答エンジン最適化のことで、AIや検索に質問されたとき、自社の記事が「答え」として引用されるように、見出しのすぐ後に答えを書くなどの形に整える取り組みです。"),
       ("SEOとAIO・AEOはちがうものですか？", "重なる部分が大きく、SEOが土台です。Googleも、AI向けの特別な対策は要らず、SEOの基本が大切だとしています。MICHINARIでは、検索とAIの両方で見つけてもらえる形で進めます。"),
       ("AIO・LLMOの対策だけ頼めますか？", "中身はSEOと重なるので、記事とあわせて進めます。Googleも、AI向けの特別な対策は要らず、SEOの基本が土台になるとしています。まずは無料の初期解析で、今の記事とホームページを点検します。"),
       ("AIの答えに必ず出られますか？", "お約束はできません。AIの答えは聞くたびに変わるため、出やすい形に整え、毎月の結果を確かめて直します。")])

SV["video"] = dict(
  catch="見てもらえる<em>ショート動画</em>で、<br>知ってもらうきっかけを増やす。",
  lead="Instagramのリール、TikTok、YouTubeショートの企画から撮影の段取り、編集、投稿まで行います。社内で撮る場合の企画の型と添削だけでもお受けします。",
  worries=[("動画を始めたいが、何を撮ればいいか分からない", ""), ("投稿しても再生されず、続かない", ""), ("再生はされても、問い合わせや来店につながらない", "")],
  ans="撮る前に、<em>誰に何を見せるか</em>を決めます。",
  feats=[("企画の型づくり", "伸びている動画を分析して、御社の業種で再生されやすい企画の型をつくります。"),
         ("制作と投稿", "台本、撮影の段取り、編集、投稿までまとめて行います。顔出しなしの形も選べます。"),
         ("数字で改善", "再生数・保存数・プロフィールへの移動を見て、次の企画に生かします。")],
  flow=[("無料相談", "目的と今のアカウントの状態を伺います。"), ("企画の型づくり", "狙う人と見せ方を決めます。"), ("制作", "台本・撮影・編集を進めます。"), ("投稿", "時間と文章を整えて投稿します。"), ("振り返り", "数字を見て、次の企画を決めます。")],
  plans=[dict(name="セルフプラン", tag="社内で撮って、型と添削を任せる", yen=50000, per="/月",
              items=["企画の型づくり", "台本の添削（月4本まで）", "数字の見方のレクチャー", "-撮影・編集", "-投稿"]),
         dict(name="標準プラン", tag="月4本をまとめて任せる", yen=150000, per="/月", pop=True,
              items=["企画の型づくり", "台本・編集（月4本）", "投稿と文章づくり", "毎月の振り返り会"]),
         dict(name="おまかせプラン", tag="月10本で一気に伸ばす", yen=250000, per="/月",
              items=["標準プランの内容すべて", "台本・編集（月10本）", "広告での配信のご提案"])],
  notes=["表示は税抜価格です。", "最低契約期間は3か月です。", "撮影の交通費・出演料・素材の購入費は実費です。"],
  faq=[("顔を出さなくてもできますか？", "はい。手元や商品、画面録画、AI画像などを使った顔出しなしの形もつくれます。"),
       ("どのSNSに出せばいいか決まっていません。", "お客さまの年代と業種から、最初に力を入れるSNSをご提案します。")])

SV["lp"] = dict(
  catch="広告の受け皿になる、<br><em>申し込まれる</em>1枚のページを。",
  lead="広告やキャンペーンから来た人に、1ページで「自分のことだ」と思ってもらい、申し込みまで進んでもらうためのページ（LP）をつくります。公開後の数字を見た改善もお受けします。",
  worries=[("広告を出しているのに、申し込みが少ない", "ホームページのトップに飛ばしている"),
           ("LPを作ったが、どこが悪いのか分からない", ""),
           ("キャンペーンのたびに、急いでページを作っている", "")],
  ans="作る前に、<em>誰が何を見て来るか</em>から決めます。",
  feats=[("構成と原稿", "来る人の悩みから逆算して、読み進めたくなる順番と言葉を決めます。"),
         ("デザインと実装", "スマホで読みやすく、速く表示されるページにします。フォームと計測も設定します。"),
         ("公開後の改善", "ヒートマップと数字を見て、離れている場所を直します。")],
  flow=[("無料の簡易診断", "今の広告とページを見て、改善点をお伝えします。"), ("構成・原稿", "来る人に合わせて、構成と言葉を決めます。"), ("デザイン", "見た目を整え、ご確認いただきます。"), ("公開", "フォーム・計測を設定して公開します。"), ("改善", "数字を見て、ページを直します。")],
  plans=[dict(name="LP制作", tag="広告用の1ページ", yen=150000, per="〜",
              items=["構成・原稿の作成", "デザイン（スマホ・PC）", "フォームと計測の設定", "公開後1か月の数字の確認"])],
  notes=["表示は税抜価格です。ページの長さや素材によって変わります。", "公開後の改善は、Web広告やホームページの保守運用のプランと組み合わせられます。"],
  faq=[("文章や写真がなくても頼めますか？", "はい。ヒアリングをもとに原稿をつくり、写真の選び方もご提案します。"),
       ("広告の運用もお願いできますか？", "はい。Web広告のプランと合わせて、ページと広告をまとめて改善します。")])

SV["recruit"] = dict(
  catch="求人を出すだけで終わらせず、<br><em>面接・着座まで</em>つなげる。",
  lead="Indeedなどの求人媒体の運用と、採用サイト・採用LPの制作で、応募を増やし、面接と入社までの取りこぼしを減らします。人材紹介会社での採用の実務経験をもとに進めます。",
  worries=[("求人を出しているのに、応募が来ない", ""), ("応募は来ても、面接に来ない・続かない", ""), ("採用サイトがなく、会社の良さが伝わっていない", "")],
  ans="応募の前に、<em>誰に来てほしいか</em>から決めます。",
  feats=[("求人原稿と媒体の運用", "来てほしい人に届く言葉で求人原稿をつくり、媒体の設定と改善を続けます。"),
         ("応募からの対応の型", "応募への返信や面接の案内を整え、面接・入社までの取りこぼしを減らします。"),
         ("採用サイト・採用LP", "働く人の声や数字で、会社の良さが伝わるページをつくります。")],
  flow=[("無料相談", "採りたい人数と今の状況を伺います。"), ("採用の設計", "来てほしい人と伝えることを決めます。"), ("原稿・ページ", "求人原稿や採用ページをつくります。"), ("運用", "媒体を運用し、応募に対応します。"), ("振り返り", "応募・面接・入社の数字を見て直します。")],
  plans=[dict(name="媒体運用プラン", tag="応募を増やす", yen=150000, per="/月", pop=True,
              items=["求人原稿の作成と改善", "求人媒体の設定と運用", "応募数・応募単価のレポート", "毎月の振り返り会", "-面接の調整"]),
         dict(name="着座までプラン", tag="面接・入社まで任せる", yen=250000, per="/月",
              items=["媒体運用プランの内容すべて", "応募者への連絡・面接の調整", "面接の進め方のご提案", "入社までのフォロー"])],
  table=("制作（目安）", [("採用LP", "<b>150,000</b>円〜（税込165,000円〜）"), ("採用サイト", "<b>1,500,000</b>円〜（税込1,650,000円〜）")]),
  notes=["表示は税抜価格です。求人媒体の掲載費・広告費は別途です。", "最低契約期間は3か月です。"],
  faq=[("どの求人媒体に対応していますか？", "Indeedをはじめ、主な求人媒体に対応します。採りたい職種に合わせてご提案します。"),
       ("職業紹介はしていますか？", "人材の紹介ではなく、御社が直接採用するためのお手伝いです。")])

# 制作例（tools/v5/works_pages.py）
exec(open(os.path.join(HERE, "v5", "works_pages.py"), encoding="utf-8").read())
SV["homepage"]["extra"] = ("bg-c", "WORKS", "制作例", WORKS_TEASER)
works_page()

# 料金を出さないページ（12/26 本人の指示）：表のかわりに「個別お見積り」の枠。マーケ支援だけ目安を1行
# 12/29 本人「料金はHPに出さず、商談で費用感を決める」：HP制作・LPだけ「〇円〜」の目安を1行残す
QUOTE_PAGES = {"fdm": None, "ai": None, "global": None, "marketing": None, "newbiz": None, "ads": None, "line": None, "seo": None, "video": None, "recruit": None,
               "homepage": "制作費の目安：30万円〜（税抜）", "lp": "制作費の目安：15万円〜（税抜）"}
ONE_OFF = {"homepage", "lp"}  # 制作もの（月額ではない）
def quote_box(line=None, one_off=False):
    head = line or "課題・支援体制に応じた個別お見積り"
    fac = ([("内容", "ページ数・機能・文章づくり"), ("範囲", "どこまでお任せいただくか"), ("時期", "公開したい時期")] if one_off else
           [("課題", "何を解決したいか"), ("範囲", "どこまでお任せいただくか"), ("期間", "どのくらい続けるか")])
    fl = "".join(f'<li><b>{a}</b><span>{b}</span></li>' for a, b in fac)
    tail = "ご提案とお見積りまでは無料です。" if one_off else "ご提案とお見積りまでは無料です。最低契約期間は3か月です。"
    return (f'<div class="qbox rv"><p class="qbox__h">{head}</p>'
            f'<p class="qbox__s">費用は、この3つで決まります</p><ul class="qbox__f">{fl}</ul>'
            f'<p class="qbox__t">ご予算に合わせてご提案します。<br>{tail}</p>'
            '<p class="qbox__b"><a class="pb pb--r pb--ja" href="/contact/index.html">無料相談でお見積りを依頼する<i></i></a></p></div>')
for slug, name, en, grp, one, img, frm in SERVICES_ALL:
    d = SV[slug]
    body = ph_hero(2, [("サービス", "../index.html"), (name, None)], en, name, d["catch"], d["lead"])
    body += sec(worries(d["worries"], d["ans"]), "bg-c", "WORRIES", "こんなお悩みはありませんか")
    if d.get("who"):
        c, e_, j, h = d["who"]; body += sec(h, c, e_, j)
    if d.get("intro"):
        c, e_, j, h = d["intro"]; body += sec(h, c, e_, j)
    body += sec(feats(d["feats"], n=min(len(d["feats"]), 4) if len(d["feats"]) != 4 else 2), "bg-n", "SERVICE", f"{name}でできること", white=True)
    if d.get("cmp"):
        body += sec(compare(*d["cmp"]), "bg-c", "COMPARISON", "ほかの会社とのちがい")
    if d.get("extra"):
        c, e_, j, h = d["extra"]; body += sec(h, c, e_, j)
    if d.get("extra2"):
        c, e_, j, h = d["extra2"]; body += sec(h, c, e_, j)
    body += sec(flow(d["flow"]), "bg-w", "FLOW", "ご依頼の流れ")
    if slug in QUOTE_PAGES:
        pr = quote_box(QUOTE_PAGES[slug], slug in ONE_OFF)
    else:
        pr = prices(d["plans"], d.get("notes", ()))
    if d.get("table") and slug not in QUOTE_PAGES:
        pr += ptable(*d["table"])
    pr += d.get("after", "")
    body += sec(pr, "bg-r", "PRICE", "費用について" if slug in QUOTE_PAGES else "料金プラン", white=True, id="price")
    body += sec(faq(d["faq"]), "bg-c", "FAQ", "よくあるご質問")
    body += cta(2)
    write(f"service/{slug}/index.html", page(2, f"{name}｜MICHINARI", one, body))
# ホームページ運用は制作ページにまとめた（12/26）。古いURLは移動先へ送る
open(os.path.join(ROOT, "service", "web-operation", "index.html"), "w", encoding="utf-8").write(
    '<!DOCTYPE html><html lang="ja"><head><meta charset="utf-8"><title>ホームページ制作・運用｜MICHINARI</title><meta name="robots" content="noindex">'
    '<link rel="canonical" href="https://michinari-inc.jp/service/homepage/"><meta http-equiv="refresh" content="0; url=/service/homepage/#operation">'
    '<script>location.replace("/service/homepage/#operation")</script></head><body><p><a href="/service/homepage/#operation">ホームページ制作・運用のページへ移動しました</a></p></body></html>\n')

# ---------- IP事業（準備中）：本人の指示で中身は出さず COMING SOON だけ（12/24 23時）----------
body = ph_hero(2, [("サービス", "../index.html"), ("IP事業", None)], "IP", "IP事業", "", "新しい事業を準備しています。くわしくは、決まりしだいこのページでお知らせします。", btns=False)
body += sec('<div class="soon rv"><p class="soon__en">COMING SOON</p><p class="soon__tx">IP事業は、ただいま準備中です。</p></div>', "bg-n", white=True)
body += cta(2)
write("service/ip/index.html", page(2, "IP事業（準備中）｜MICHINARI", "MICHINARIのIP事業は、ただいま準備中です。くわしくは、決まりしだいお知らせします。", body))

# FDMの解説ページと施策一覧（tools/v5/fdm_pages.py）
exec(open(os.path.join(HERE, "v5", "fdm_pages.py"), encoding="utf-8").read())
# サービスの支援施策一覧（tools/v5/shisaku_pages.py）
exec(open(os.path.join(HERE, "v5", "shisaku_pages.py"), encoding="utf-8").read())

# サービス一覧
groups = {}
cards = ""
for no, gen, gname, keys in BIZ_GROUPS:
    cards += f'<h3 class="svl__g rv"><small>{gen}</small>{gname}</h3><div class="svl">'
    for slug in keys:
        if slug not in SV_BY: continue
        _, name, en, grp, one, img, frm = SV_BY[slug]
        cards += f'<a class="rv" href="{slug}/index.html"><div class="im"><img src="../img/{img}" alt=""></div><div class="tx"><small>{en}｜{grp}</small><h3>{name}</h3><p>{one}</p></div></a>'
    for name, u, en, one, img in BIZ_LINKS.get(no, []):
        cards += f'<a class="rv" href="/{u}"><div class="im"><img src="../img/{img}" alt=""></div><div class="tx"><small>{en}</small><h3>{name}</h3><p>{one}</p></div></a>'
    if gen == "IP":
        cards += '<a class="svl__soon rv" href="ip/index.html"><div class="im"><span>COMING SOON</span></div><div class="tx"><small>IP｜準備中</small><h3>IP事業</h3><p>新しい事業を準備しています。くわしくは、決まりしだいお知らせします。</p></div></a>'
    cards += '</div>'
body = ph_hero(1, [("サービス一覧", None)], "SERVICE", "サービス一覧", "5つの柱と、<br>その中の<em>サービス</em>。", "FDM（伴走型マーケティング）・AI導入と業務変革・マーケティング支援・グローバル事業・IP事業の5つの柱に、それぞれのサービスがあります。費用は、課題と支援体制に応じて個別にお見積りします。具体的な手法は「支援施策一覧」にまとめました。")
body += sec(f'{cards}<p class="rv" style="margin-top:40px;text-align:center"><a class="pb pb--ja" href="shisaku/index.html">支援施策一覧を見る<i></i></a> <a class="pb pb--ja" href="reasons/index.html">選ばれる理由<i></i></a> <a class="pb pb--ja" href="terms/index.html">ご契約の条件<i></i></a></p>', "bg-c", "LINEUP", "サービス一覧", "月額のサービスは最低3か月からです。")
body += sec(compare(["FDM・マーケティング支援", "ホームページ制作・運用", "Web広告"], [
    ["向いている会社", "全体を見る人・進める人がいない", "HPから問い合わせを増やしたい", "すぐに問い合わせを増やしたい"],
    ["実行まで", "プランにより一緒に", "◯", "◯"]]), "bg-w", "WHICH", "どれを選べばいい？", "迷ったら、まずは無料相談で今の状況をお聞かせください。いちばん効くところからご提案します。")
body += cta(1)
write("service/index.html", page(1, "サービス一覧｜MICHINARI", "MICHINARIのサービスの一覧", body))

# ---------- 無料の入口（トップ・サービス一覧で共通） ----------
ENTRY = [("FREE DOCUMENT", "FDMの<br>サービス資料", "現場に入るマーケター「FDM」の進め方と料金、向いている会社のチェックをまとめました。かんたんな入力ですぐに受け取れます。", "/document/fdm-guide/", "資料を見る"),
         ("FREE ANALYSIS", "無料の<br>初期解析", "アクセス解析とサーチコンソールの閲覧権限をいただき、課題と見積りをお出しします。", "/contact/", "解析を申し込む"),
         ("FREE CONSULTATION", "無料相談<br>（LINEでも）", "何を頼めばいいか決まっていなくても大丈夫です。今の状況を伺い、何から始めるとよいかをお伝えします。", LINE, "LINEで相談する")]

# ---------- ご契約の条件 ----------
terms = [("契約期間", "月額のサービスは、最低契約期間3か月です。4か月目からは1か月ごとの更新です。ホームページ制作・LP制作など1回きりの制作は、納品までのご契約です。"),
         ("解約", "4か月目以降、終了したい月の1か月前までにご連絡ください。Web広告と公式LINEは1週間前までで大丈夫です。"),
         ("お支払い", "請求書でのお支払いです。月末締め、翌月末払いです。お支払い後の返金はいたしかねます。"),
         ("料金に含まないもの", "広告費・求人媒体の掲載費・ツールやサーバーの利用料は実費です。FDM・マーケティング支援のプランには、ホームページ・記事・動画の制作や、広告の運用作業は含みません。訪問の交通費も実費です。"),
         ("表示価格", "このサイトの価格はすべて税抜です。内容や範囲により変わる場合は、事前にお見積りをお出しします。")]
tt = "".join(f"<tr><th>{a}</th><td>{b}</td></tr>" for a, b in terms)
body = ph_hero(2, [("サービス", "../index.html"), ("ご契約の条件", None)], "TERMS", "ご契約の条件", "まず3か月、<br><em>成果で続けてもらう</em>。", "月額のサービスは、成果を確かめられる3か月を最低契約期間にしています。契約の前に知っておいていただきたいことをまとめました。", btns=False)
body += sec(f'<table class="ctbl rv">{tt}</table>', "bg-w", "CONDITIONS", "契約の条件")
body += sec(flow([("お問い合わせ", "フォームか公式LINEから。"), ("無料相談", "オンラインで現状と課題を伺います。"), ("無料の初期解析", "数字や業務を見て、課題を整理します。"), ("お見積り", "解析のあとにお出しします。"), ("ご契約・開始", "毎月の振り返りで進めます。")]), "bg-c", "FLOW", "ご依頼の流れ")
body += cta(2)
write("service/terms/index.html", page(2, "ご契約の条件｜MICHINARI", "月額は最低3か月から", body))

# ======================================================================
#  会社案内
# ======================================================================
def clinks(d, skip=None, items=None):
    out = ""
    for c in (items or COMPANY):
        if c[0] == skip: continue
        out += f'<a class="rv" href="{c[3]}"><div><span class="en">{c[2]}</span><b>{c[1]}</b></div><i></i></a>'
    return f'<div class="clinks">{out}</div>'

KEEP = {}   # 強みにまとめる2ページの中身（difference・method）
def cpage(slug, en, ja, catch, inner, lead=""):
    if slug in DROPPED:
        return
    if slug in ("difference", "method"):
        KEEP[slug] = (en, ja, catch, inner, lead)
        return
    if slug in [x[0] for x in REASONS]:   # 「選ばれる理由」はサービス案内の下へ
        name = next(x[1] for x in REASONS if x[0] == slug)
        body = ph_hero(3, [("サービス", "/service/"), ("選ばれる理由", "/service/reasons/"), (name, None)], en, name, catch, lead, btns=False)
        body += inner.replace('"../../', '"/')   # 2階層前提の相対パスを直す
        body += sec(clinks(3, skip=slug, items=REASONS), "bg-c", "REASONS", "選ばれる理由")
        body += cta(3)
        write(f"service/reasons/{slug}/index.html", page(3, f"{name}｜MICHINARI", name, body))
        return
    d = 2 if slug else 1
    ja = next((x[1] for x in COMPANY if x[0] == slug), ja)
    body = ph_hero(d, ([("会社案内", "../index.html")] if slug else []) + [(ja, None)], en, ja, catch, lead, btns=False)
    body += inner
    body += sec(clinks(d, skip=slug), "bg-c", *(("COMPANY", "会社案内") if slug else ("ABOUT US", "MICHINARIをもっと知る")))
    body += cta(d)
    write(f"company/{slug + '/' if slug else ''}index.html", page(d, f"{ja}｜MICHINARI", ja, body))

cpage("", "COMPANY", "会社案内", "人、企業、社会と。<br><em>ともに道を歩む。</em>",
  sec('''<table class="ctbl rv">
<tr><th>名称</th><td>株式会社MICHINARI（ミチナリ）</td></tr>
<tr><th>代表</th><td>河本 修司</td></tr>
<tr><th>資本金</th><td>100万円</td></tr>
<tr><th>所在地</th><td>〒150-0022<br>東京都渋谷区恵比寿南3-1-1 いちご恵比寿グリーングラス6F<br><small>※打ち合わせはオンラインで全国対応</small></td></tr>
<tr><th>事業内容</th><td>AI×デジタルマーケティング。FDM（Forward Deployed Marketer）として現場に入り、事業成長の仕組みを社内に残します。<br><small>FDM（伴走型マーケティング）・外部CMO／AI活用・業務変革支援（AX）／マーケティング支援（SEO・AIO、Web広告、PR、HP制作、公式LINE ほか）／海外企業の日本進出支援</small></td></tr>
<tr><th>お問い合わせ</th><td>お問い合わせフォーム、または公式LINEから</td></tr>
</table>''', "bg-w", "PROFILE", "会社概要") +
  sec('''<ul class="hist rv">
<li><time>2026.11</time><p>MICHINARIとして活動を開始。ブランドロゴを公開</p></li>
<li><time>2026.12</time><p>コラムを開始。マーケティング支援・Web集客・AI業務改善のサービスを整備</p></li>
<li><time>2026.12.25</time><p>株式会社MICHINARIを設立（法務局へ設立の登記を申請）</p></li>
</ul>''', "bg-c", "HISTORY", "沿革"))

cpage("vision", "PHILOSOPHY", "企業理念", "",
  sec('''<div class="mvv">
<article class="rv"><p class="lb"><b>M</b>ISSION<small>使命</small></p><div><h3>AIとデジタルマーケティングで、<br>価値ある商品やサービスを、<br>必要としている人へ届ける。</h3><p>磨いてきた商品やサービスがあっても、伝え方や届け方が整っていないために知られていない。そんな会社を一社でも減らします。</p></div></article>
<article class="rv"><p class="lb"><b>V</b>ISION<small>目指す未来</small></p><div><h3>人、企業、社会と。<br>ともに道を歩む。</h3><p>マーケティングの担当がいない会社でも、事業成長の仕組みを自分たちで回せる日本へ。一社一社の成長が、日本を明るくしていきます。</p></div></article>
<article class="rv"><p class="lb"><b>V</b>ALUE<small>大切にしていること</small></p><div><h3>5つのバリュー</h3>
''' + '<ul class="vals2">' + "".join(f'<li>{val_ic(k)}<b>{k}</b>{t}</li>' for k, t in VALS) + '</ul>' + '''</div></article>
</div>''', "bg-w"))

cpage("greeting", "MESSAGE", "代表ご挨拶", "",
  sec('''<div class="two"><figure class="ph rv"><img src="../../img/member-kawamoto.webp" alt="代表 河本修司"></figure>
<div class="prose rv d1"><p class="lead">企業の価値を、選ばれる理由へ。</p>
<p>長年かけて磨いてきた商品。お客さまに支持されてきたサービス。多くの会社には、まだ十分に伝わっていない価値があります。</p>
<p>その価値を必要とする人へ届けるには、広告やホームページ、SNSをそれぞれの取り組みで終わらせず、事業の目標に向けてつなぐことが大切です。</p>
<p>MICHINARIは、経営者の方とともに課題を整理し、WebマーケティングとAIを活用して、戦略から実行・改善まで取り組みます。さらに、その過程で得た知識やノウハウを社内に残し、自社で成長を続けられる体制を育てます。</p>
<p>企業の商品・サービスが選ばれ続けること。その積み重ねで、事業のさらなる成長と存続を支え、日本を元気にしていきます。</p>
<p class="sign">MICHINARI 代表<br>河本 修司</p></div></div>''', "bg-w"))

cpage("difference", "DIFFERENCE", "ほかの会社とのちがい", "作る会社でも、売る会社でもなく、<br><em>成果に責任を持つ</em>チーム。",
  sec(compare(["MICHINARI", "制作会社", "広告代理店", "コンサル会社"], [
      ["得意なこと", "戦略から実行・育成まで", "ホームページを作る", "広告を配信する", "戦略を考える"],
      ["売上の目標から逆算", "◯", "△", "△", "◯"],
      ["実行（制作・広告・LINE）", "◯", "制作のみ", "広告のみ", "×"],
      ["数字での振り返り", "毎月", "なし", "毎月", "◯"],
      ["社内への引き継ぎ・育成", "◯", "×", "×", "△"],
      ["料金", "課題と範囲に合わせて個別にお見積り", "制作ごと", "広告費の割合", "高額になりやすい"]]) +
      '<div class="prose" style="margin-top:50px"><h3 class="rv">考える人と、手を動かす人が同じチーム</h3><p class="rv">戦略だけで終わらず、制作・広告・LINEまで同じチームで動くので、指示のずれや待ち時間が生まれません。</p><h3 class="rv">乗り換えを前提にせず、今の契約から確認する</h3><p class="rv">制作や広告の運用もお受けしていますが、それを前提にはしません。今の代理店や制作会社のままでよい場合は、そのようにお伝えします。</p><h3 class="rv">最後は社内で回せるように</h3><p class="rv">ずっと外注し続ける前提ではなく、手順と考え方を社内に残すことをゴールにしています。</p></div>', "bg-w"))

cpage("method", "METHOD", "MICHINARI流 逆算メソッド", "売上の目標から逆算して、<br><em>いちばん効く一手</em>から。",
  sec(DIAG["method-gyakusan"] + flow([("最終の目標", "年間の売上・利益など、達成したい数字を決めます。"), ("毎月の数字", "問い合わせ数・商談数・受注率に分けます。"), ("止まっている所", "数字をくらべ、どこで止まっているかを見つけます。"), ("効く一手", "影響が大きく、すぐできることから手をつけます。"), ("振り返り", "毎月数字を見て、続ける・直す・広げるを決めます。")]) +
      '<div class="prose" style="margin-top:56px"><h3 class="rv">なぜ「逆算」なのか</h3><p class="rv">広告・ホームページ・SNS・LINE。やれることはたくさんありますが、全部に手を出すと予算も時間も足りません。売上の目標から逆算すると、今やるべきことが自然と絞られます。</p><h3 class="rv">広告費を増やす前に、流れを整える</h3><p class="rv">問い合わせのあとに取りこぼしがあるまま広告を増やしても、成果は伸びません。まずは問い合わせから受注までの流れを整え、そのあとで集客を広げます。</p></div>', "bg-w"))

cpage("target", "OUR CLIENTS", "私たちのお客さまは誰か", "<em>マーケティングの担当がいない</em>、<br>成長したい会社のために。",
  sec('''<div class="tgt"><div class="ok rv"><h3>こんな会社に向いています</h3><ul><li>良い商品・サービスはあるのに、知られていない</li><li>マーケティングの担当者がいない、または1人で抱えている</li><li>広告やHPを外注しているが、全体を見る人がいない</li><li>数字にもとづいて、着実に売上を伸ばしたい</li><li>いずれは社内で回せるようにしたい</li></ul></div>
<div class="ng rv d1"><h3>向いていないかもしれません</h3><ul><li>とにかく安く、作業だけをお願いしたい</li><li>1か月で大きな成果を求めている</li><li>数字を共有するのが難しい</li></ul></div></div>
<div class="prose" style="margin-top:50px"><p class="rv">業種は問いません。BtoBの会社、店舗ビジネス、住宅・不動産、医療・美容、人材、スクールなど、さまざまな業種のご相談をお受けしています。</p></div>''', "bg-w"))

cpage("price", "PRICE", "適正価格でご提供できる理由", "品質は下げずに、<br><em>ムダなコスト</em>を下げる。",
  sec(feats([("オンラインで進める", "打ち合わせはオンライン。移動の時間と交通費がかからない分を、価格に反映しています。"),
             ("大きな事務所を持たない", "家賃などの固定費を抑え、必要なところにお金を使います。"),
             ("経験のあるメンバーが担当", "実務経験のあるメンバーが直接担当するので、育成のコストがかかりません。"),
             ("AIで作業を減らす", "資料づくりや集計など、AIでできる作業は自動化しています。")], n=2) +
      '<div class="prose" style="margin-top:50px"><h3 class="rv">必要な分だけ、御社に合わせた費用で</h3><p class="rv">会社ごとに課題も、任せたい範囲もちがうため、決まった料金表ではなく、お話を伺ってから費用をご提案します。小さく始めて、成果に合わせて広げていただけます。お見積りまでは無料です。</p><p class="rv"><a class="pb" href="../../service/index.html">サービス一覧を見る<i></i></a></p></div>', "bg-w"))

cpage("online", "ONLINE", "オンラインで進めるメリット", "全国どこからでも、<br><em>早く・安く・しっかり</em>。",
  sec(feats([("全国どこからでも", "地域を問わず、ご依頼いただけます。"), ("すぐに集まれる", "移動がない分、相談したいときにすぐ打ち合わせできます。"), ("記録が残る", "画面共有と録画で、決めたことをあとから確認できます。"), ("費用を抑えられる", "交通費や移動の時間がかかりません。")], n=2) +
      '<div class="prose" style="margin-top:50px"><h3 class="rv">使うツール</h3><p class="rv">Google Meet・Zoom・チャット（Chatwork・Slack・LINEなど）、お客さまの使い慣れたものに合わせます。</p></div>', "bg-w"))

# ---------- MICHINARIの強み（「ほかの会社とのちがい」と「逆算メソッド」を1ページに） ----------
_d, _m = KEEP["difference"], KEEP["method"]
def _with_head(inner, id, en, ja, sub):
    head = sec("", en=en, ja=ja, sub=sub)
    head = head[head.index('<div class="sec-t'):head.rindex('</div></section>')]
    return re.sub(r'<section class="sec ([^"]*)"><div class="wrap">', lambda m: f'<section class="sec {m.group(1)}" id="{id}"><div class="wrap">{head}', inner, count=1)
cpage("strength", "STRENGTH", "MICHINARIの強み", "売上の目標から逆算し、<br><em>成果に責任を持つ</em>。",
  _with_head(_d[3], "difference", "DIFFERENCE", "ほかの会社とのちがい", _d[2]) + _with_head(_m[3], "method", "METHOD", "MICHINARI流 逆算メソッド", _m[2]).replace('class="sec bg-w" id="method"', 'class="sec bg-c" id="method"', 1))

# ---------- 事業内容（事業とその中のサービスを一覧で） ----------
def _biz_rows():
    out = ""
    for no, en, name, keys in BIZ_GROUPS:
        if keys:
            links = "".join(f'<a href="/service/{k}/">{SV_BY[k][1]}</a>' for k in keys if k in SV_BY)
        elif no in BIZ_LINKS:
            links = "".join(f'<a href="/{u}">{t}</a>' for t, u, *_ in BIZ_LINKS[no])
        else:
            links = '<span class="soon">準備中</span>'
        one = SV_BY[keys[0]][4] if keys and keys[0] in SV_BY else ("海外企業の日本での販売・協力先探しから集客まで" if no == "04" else "新しい事業を準備しています")
        out += f'<article class="bzl rv"><p class="bzl__no"><b>{no}</b><span>{en}</span></p><div><h3>{name}</h3><p>{one}</p><div class="bzl__s">{links}</div></div></article>'
    return f'<div class="bzls">{out}</div>'
# 運営メディア（2026-12-30 本人の了承で追加）。全ページのフッターなどには広げない
def _media_rows():
    rows = [("MARKETING", "マーケの道筋", "マーケティングの手順、比べ方、ひな形を無料で読めるメディア。7つの言語で公開しています", "https://markeroad.com/"),
            ("TOKYO", "MAP TOKYO", "東京を訪れる方のための地図とガイド。料金、営業時間、行き方を5つの言語で調べられます", "https://maptokyo.com/ja/")]
    return '<div class="bzls">' + "".join(
        f'<article class="bzl rv"><p class="bzl__no"><span>{en}</span></p><div><h3>{name}</h3><p>{one}</p><div class="bzl__s"><a href="{u}">運営メディア「{name}」</a></div></div></article>'
        for en, name, one, u in rows) + '</div>'
cpage("business", "BUSINESS", "事業内容", "AIとWebで、<br><em>事業成長の仕組み</em>をつくる。",
  sec(_biz_rows() + '<p class="rv" style="margin-top:40px;text-align:center"><a class="pb pb--ja" href="/service/">サービス一覧と料金を見る<i></i></a></p>', "bg-w")
  + sec(_media_rows(), "bg-c", en="MEDIA", ja="運営メディア", id="media"))

# ---------- サービス案内「選ばれる理由」のまとめページ ----------
body = ph_hero(2, [("サービス", "../index.html"), ("選ばれる理由", None)], "REASONS", "選ばれる理由", "MICHINARIが<br><em>選ばれる理由</em>。", "どんな会社のお役に立てるのか、ほかの会社と何がちがうのかをまとめました。", btns=False)
body += sec(clinks(2, items=REASONS + [x for x in COMPANY if x[0] == "strength"]), "bg-w")
body += sec(clinks(2, items=[x for x in COMPANY if x[0] != "strength"]), "bg-c", "COMPANY", "会社案内")
body += cta(2)
write("service/reasons/index.html", page(2, "選ばれる理由｜MICHINARI", "MICHINARIが選ばれる理由", body))

# ---------- 移したページの古いURLは、新しい場所へ送る ----------
for old, new in MOVED.items():
    os.makedirs(os.path.join(ROOT, old), exist_ok=True)
    open(os.path.join(ROOT, old, "index.html"), "w", encoding="utf-8").write(
        f'<!DOCTYPE html><html lang="ja"><head><meta charset="utf-8"><title>ページを移動しました｜MICHINARI</title><meta name="robots" content="noindex">'
        f'<link rel="canonical" href="https://michinari-inc.jp{new.split("#")[0]}"><meta http-equiv="refresh" content="0; url={new}">'
        f'<script>location.replace("{new}")</script></head><body><p><a href="{new}">新しいページへ移動しました</a></p></body></html>\n')

# ======================================================================
#  お役立ち資料・お問い合わせ
# ======================================================================
# 資料（ベイスの資料ページの型 → 2026-12-23 本人の依頼で、会社名・HP・担当者名・役職・メール・きっかけ（必須）の入力後にダウンロード。
#   入力内容はメール通知（FormSubmit）と管理シート（DOC_SHEET_URL）へ。動きは assets/v5/doc-form.js）
# PDFと見本画像は tools/docs/（build_*.py → render_doc.js）で作る。資料を足すときは DOCS に1件足す。
DOCS = [
    {"slug": "growth-checklist", "pdf": "michinari-growth-checklist.pdf", "pages": 12, "cat": "mkt", "tag": "集客・AI", "en": "CHECKLIST",
     "title": "売上につながる 集客・AI活用 チェックリスト", "title_br": "売上につながる<br>集客・AI活用 チェックリスト",
     "card": "集客・ホームページ・問い合わせ対応・AIの30問で、売上への道がどこで止まっているかを確かめられます。",
     "lead": "30の質問に「はい・いいえ」で答えると、集客・ホームページ・問い合わせ対応・AI活用のどこから手をつけるとよいかが分かります。",
     "points": ["売上までの道を6つに分けた、30項目のチェック", "印の少ない章の見つけ方と、手をつける順番", "章ごとの「今週、自社でできること」"],
     "shots": [("p03", "売上までの6つの章"), ("p05", "集客のチェック"), ("p07", "問い合わせ対応のチェック"), ("p08", "AI活用のチェック"), ("p10", "点数の見方"), ("p11", "章ごとの最初の一歩")],
     "cta": ("印の少ない章から、一緒に進めませんか。", "チェックの結果をそのままお聞かせください。集客・ホームページ・AIのどこから始めるとよいかをお伝えします。<br>無料初期解析・無料相談は、どちらも費用はかかりません。")},
    {"slug": "hp-checklist", "pdf": "michinari-hp-checklist.pdf", "pages": 12, "cat": "web", "tag": "HP改善", "en": "CHECKLIST",
     "title": "問い合わせが来るホームページ チェックリスト", "title_br": "問い合わせが来る<br>ホームページ チェックリスト",
     "card": "30の質問で、今のホームページのどこを直せば問い合わせが増えるかが分かります。",
     "lead": "30の質問に「はい・いいえ」で答えるだけで、今のホームページのどこを直せば問い合わせが増えるかが分かります。",
     "points": ["問い合わせが来るホームページの「6つの段」", "30項目のチェックと、合計点の見方", "直す順番（ゴールを決めて、出口から）"],
     "shots": [("p03", "全体の地図"), ("p04", "ゴールのチェック"), ("p05", "最初の画面のチェック"), ("p07", "問い合わせの入口のチェック"), ("p10", "合計点の見方"), ("p11", "直す順番")],
     "cta": ("チェックして迷ったら、ご相談ください。", "売上の目標から逆算して、何を・どの順番で直すかを一緒に決めます。<br>無料初期解析では、直す場所と費用の見積もりをお出しします。")},
    {"slug": "marketing-3months", "pdf": "michinari-marketing-3months-guide.pdf", "pages": 12, "cat": "mkt", "tag": "進め方", "en": "GUIDE",
     "title": "マーケ担当がいない会社の 最初の3か月ガイド", "title_br": "マーケ担当がいない会社の<br>最初の3か月ガイド",
     "card": "専任がいなくても週2時間で回る形に。何から始めて何をやらないか、3か月の順番をまとめました。",
     "lead": "マーケティングの担当がいない会社が、最初の3か月で「決める・計る → 1つ試す → 仕組みにする」まで進めるための手順書です。",
     "points": ["売上の目標を、毎月の問い合わせ数に直す計算", "今を計る5つの数字と、試す方法の選び方", "毎週の短い定例と、社内・外注・AIの役割分担"],
     "shots": [("p03", "3か月の全体の地図"), ("p04", "目標を問い合わせ数に直す"), ("p06", "試す方法の選び方"), ("p08", "毎週の短い定例"), ("p09", "役割の分け方"), ("p11", "3か月後のチェック")],
     "cta": ("3か月の計画づくりから、ご一緒します。", "マーケティングの担当がいなくても、何を・どの順番で進めるかを一緒に決めます。<br>費用はご予算に合わせてご提案します。")},
    {"slug": "ai-task-sheet", "pdf": "michinari-ai-task-sheet.pdf", "pages": 10, "cat": "ai", "tag": "AI活用", "en": "WORKSHEET",
     "title": "AIで減らせる業務 書き出しシート", "title_br": "AIで減らせる業務<br>書き出しシート",
     "card": "社内の業務を書き出して仕分けるだけで、AIに任せられる業務と減らせる時間が見えてきます。",
     "lead": "1週間の業務を書き出し、2つの軸で仕分けて、AIに任せる業務を1つ選んで試すためのワークシートです。記入例つき。",
     "points": ["AIが得意なこと・苦手なこと", "業務の書き出しシートと記入例（月に約50時間の候補）", "仕分けの4つの箱と、2週間で試す計画シート"],
     "shots": [("p03", "得意なこと・苦手なこと"), ("p04", "書き出しシート"), ("p05", "記入例"), ("p06", "仕分けの4つの箱"), ("p07", "よく減らせる業務10"), ("p09", "2週間で試す計画")],
     "cta": ("AIで減らした時間を、売上につながる仕事へ。", "どの業務から任せるか、どの道具を使うかを一緒に決め、社内で使いこなせる形にします。")},
]
DOCS.append(
    {"slug": "media-guide", "pdf": "michinari-media-guide-2026.pdf", "pages": 14, "cat": "web", "tag": "広告・SNS", "en": "MEDIA GUIDE",
     "title": "Web広告・SNS 媒体ユーザー早見表 2026", "title_br": "Web広告・SNS<br>媒体ユーザー早見表 2026",
     "card": "LINE・YouTube・Instagram・X・TikTokなどの利用者数、よく使う年代、広告のお金のかかり方を1冊にまとめました。",
     "lead": "主な媒体の利用者数と年代別の利用率、使われ方、広告の課金方式を、公表データと図でまとめた早見表です。出典つき。",
     "points": ["10媒体の利用者数と、年代別の利用率（総務省調査）", "お客さまの段階ごとに効く媒体（マーケティングファネル）", "広告の課金6パターンと、BtoB・BtoCでの選び方"],
     "shots": [("p03", "媒体ごとの利用者数"), ("p04", "年代別の利用率"), ("p05", "段階ごとに効く媒体"), ("p07", "SNS早見表"), ("p09", "広告の課金6パターン"), ("p10", "BtoB・BtoCでの選び方")],
     "cta": ("御社のお客さまがいる媒体を、一緒に見つけましょう。", "今の数字とお悩みを伺い、どの媒体から始めるのがいいかと予算の分け方をご提案します。<br>無料初期解析・無料相談は、どちらも費用はかかりません。")})
DOCS.insert(1,
    {"slug": "fdm-guide", "pdf": "michinari-fdm-guide.pdf", "pages": 21, "cat": "mkt", "tag": "サービス資料", "en": "FDM GUIDE",
     "title": "FDM（現場に入るマーケター）サービス資料", "title_br": "FDM（現場に入るマーケター）<br>サービス資料",
     "card": "FDMとは何か、代理店や顧問とのちがい、最初の3か月の進め方、業種ごとにすること、支援の段階と費用を21ページにまとめました。",
     "lead": "会社の現場に入り、集客とAIの仕組みを一緒につくって社内に渡す「FDM」。その進め方と支援の段階を、図でまとめた資料です。社内での検討にそのままお使いいただけます。",
     "points": ["FDMとは何か、顧問・代理店とのちがい", "最初の3か月と、現場に入る1日の流れ", "向いている会社のチェックと、支援の段階・費用"],
     "shots": [("p04", "FDMとは"), ("p05", "頼み方のちがい"), ("p12", "実際につくって渡すもの"), ("p16", "支援の範囲"), ("p17", "向いている会社のチェック"), ("p18", "支援の段階と費用")],
     "cta": ("現場の話から、聞かせてください。", "今の集客と、手間のかかるお仕事を伺い、何から始めるとよいかをお伝えします。<br>無料相談だけで終わっても、費用はかかりません。")})
DOCS.append(
    {"slug": "ai-search-guide", "pdf": "michinari-ai-search-guide.pdf", "pages": 12, "cat": "mkt", "tag": "集客の基本", "en": "AI SEARCH",
     "title": "AIO・AEO・LLMOとは？ AI検索時代の見つけてもらい方ガイド", "title_br": "AIO・AEO・LLMOとは？<br>AI検索時代の見つけてもらい方",
     "card": "よく聞く3つの言葉のちがい、SEOとの関係、Googleの考え方、今日からできる10のチェックを12ページにまとめました。",
     "lead": "Googleの「AI による概要」やChatGPTなど、AIに見つけてもらうための考え方を、図でまとめた資料です。社内の勉強会にもそのままお使いいただけます。",
     "points": ["AIO・AEO・LLMOのちがいと、SEOとの関係", "AIに選ばれる情報の4つの共通点", "今日からできる10のチェックと、結果の確かめ方"],
     "shots": [("p03", "クリックの変化"), ("p04", "3つの言葉のちがい"), ("p05", "土台はSEO"), ("p07", "選ばれる情報"), ("p08", "10のチェック"), ("p09", "確かめ方")],
     "cta": ("今の記事を、点検してみませんか。", "今の記事とホームページを見て、検索とAIの両方で何から直すとよいかをお伝えします。<br>無料の初期解析だけで終わっても、費用はかかりません。")})
DOCS.append(
    {"slug": "japan-entry-guide", "pdf": "michinari-japan-entry-guide.pdf", "pages": 14, "cat": "mkt", "tag": "サービス資料", "en": "JAPAN ENTRY",
     "title": "海外企業の日本進出支援 サービス資料", "title_br": "海外企業の<br>日本進出支援 サービス資料",
     "card": "会社をつくる前に日本で試す6週間のテスト、協力先探し、設立の段取り、日本での集客までを14ページにまとめました。",
     "lead": "日本に進出したい海外企業の方と、海外企業と組みたい日本企業の方に向けて、MICHINARIの進め方をまとめた資料です。社内での検討にそのままお使いいただけます。",
     "points": ["日本の市場と、海外企業がつまずくところ（JETROの調査より）", "最初の6週間でやることと、その後の進め方", "専門家との役割分担と、ほかの進め方とのちがい"],
     "shots": [("p03", "日本の市場"), ("p05", "進め方"), ("p06", "最初の6週間"), ("p08", "設立の役割分担"), ("p11", "ほかの進め方とのちがい"), ("p12", "料金")],
     "cta": ("日本でのことを、気軽にご相談ください。", "商品と今の状況を伺い、何から始めるとよいかをお伝えします。<br>英語・日本語のどちらでもお受けします。")})
DOCS.insert(2,
    {"slug": "btob-strategy-sheet", "pdf": "michinari-btob-strategy-sheet.pdf", "pages": 14, "cat": "mkt", "tag": "戦略づくり", "en": "WORKSHEET",
     "title": "狙う会社を決める BtoB戦略シート", "title_br": "狙う会社を決める<br>BtoB戦略シート",
     "card": "今のお客さまから、次に声をかける20社と伝えることを決める、書き込み式のシート6枚です。記入例と90日の計画表つき。",
     "lead": "会社を相手に仕事をしている方向けの、書き込み式のシートです。今のお客さまが選んだ理由から、だれに・何を・いくつ届けるかを半日で1つにまとめます。",
     "points": ["広く集めるか、会社を決めて声をかけるか（ABM）を選ぶ2つの質問", "次に声をかける20社を選ぶ点数表と、1社1枚シート", "契約の目標からの逆算と、90日の計画表"],
     "shots": [("p04", "最初に答える2つの質問"), ("p05", "続いているお客さまの表"), ("p07", "会社選びの点数表"), ("p09", "1社1枚シートの記入例"), ("p12", "数字の逆算"), ("p13", "90日の計画表")],
     "cta": ("書いたシートを見ながら、一緒に整理しませんか。", "途中まででも大丈夫です。だれに、何を、どの順番で届けるかを決め、最初に直す仕事を一緒に選びます。<br>無料相談だけで終わっても、費用はかかりません。")})
DOC_TOP = DOCS[0]  # トップの資料バナー
dump_og_cards()
DOC_CATS = [("web", "Webサイト・集客", "ホームページの見直しや、問い合わせを増やすための資料"),
            ("mkt", "マーケティングの進め方", "担当がいなくても、社内でマーケティングを回すための資料"),
            ("ai", "AI・業務改善", "AIで社内の手間を減らすための資料")]
def dl_js(slug):
    return "window.gtag&&gtag('event','doc_download',{doc_name:'" + slug + "'})"
def doc_card(d, r="/"):
    return f'<a class="doc doc--on rv" href="{r}document/{d["slug"]}/index.html"><div class="cv cv--img"><img src="{r}document/{d["slug"]}/p01.jpg" alt="{d["title"]}の表紙" width="1280" height="720" loading="lazy"><span class="doc__tag">{d["tag"]}</span></div><div class="bd"><small class="en dk">{d["en"]}</small><b class="dt">{d["title_br"]}</b><p>{d["card"]}</p><span class="dl">無料でダウンロード<i></i></span></div></a>'
def doc_row(d):
    return f'<a class="drow rv" href="/document/{d["slug"]}/index.html"><img src="/document/{d["slug"]}/p01.jpg" alt="" width="1280" height="720" loading="lazy"><div><b>{d["title"]}</b><p>{d["card"]}</p></div><span class="drow__go">詳しく見る<i></i></span></a>'
body = ph_hero(1, [("お役立ち資料", None)], "DOCUMENT", "お役立ち資料", "かんたんな入力だけで、<br class=\"only-sp\"><em>すぐに</em>ダウンロードできます。", "社内での検討や、今のホームページの見直しにお使いください。会社名とご連絡先を入力すると、その場でPDFを受け取れます。", btns=False)
body += sec('<div class="docs">' + "".join(doc_card(d) for d in DOCS) + '</div>', "bg-c", "POPULAR", "今すぐチェックしたい人気資料")
cats = '<nav class="dcat rv">' + "".join(f'<a href="#cat-{k}">{t}</a>' for k, t, _ in DOC_CATS) + '</nav>'
for k, t, s in DOC_CATS:
    rows = "".join(doc_row(d) for d in DOCS if d["cat"] == k)
    cats += f'<div class="dgrp" id="cat-{k}"><h3 class="rv">{t}<small>{s}</small></h3>{rows}</div>'
body += sec(cats, "bg-w", "CATEGORY", "種類から探す")
body += cta(1, "資料を見て、迷ったらご相談ください。", "今のホームページと数字を拝見し、直す場所と費用の見積もりをお出しします。<br>無料初期解析・無料相談は、どちらも費用はかかりません。")
write("document/index.html", page(1, "お役立ち資料｜MICHINARI", "無料のお役立ち資料", body))

# 資料の詳細ページ（1資料1ページ）
SOURCES = ["検索（Google・Yahoo!など）", "AIの回答（ChatGPTなど）", "SNS（X・Instagram・LinkedInなど）", "MICHINARIのコラム", "ご紹介", "セミナー・イベント", "広告", "その他"]
def doc_form(d, pdf):
    src = '<option value="">選んでください</option>' + "".join(f'<option>{x}</option>' for x in SOURCES)
    req = '<span class="req">必須</span>'
    return f'''<form class="form dlf rv" id="dlform" data-mail="{FORM_ACTION}" data-sheet="{DOC_SHEET_URL}" data-doc="{d["slug"]}">
<input type="hidden" name="_subject" value="【MICHINARI】資料ダウンロード：{d["title"]}">
<input type="hidden" name="_template" value="table">
<input type="hidden" name="資料名" value="{d["title"]}">
<input type="hidden" name="ページ" value="https://michinari-inc.jp/document/{d["slug"]}/">
<div aria-hidden="true" style="position:absolute;left:-9999px;width:1px;height:1px;overflow:hidden"><label>Leave this field empty<input type="text" name="_honey" tabindex="-1" autocomplete="off"></label></div>
<p class="dlf__lead">入力は1分ほどです。送信すると、その場でPDFをダウンロードできます。</p>
<div class="row"><label class="l" for="df1">会社名{req}</label><input id="df1" type="text" name="会社名" maxlength="100" required autocomplete="organization" placeholder="個人の方は「個人」とご記入ください"></div>
<div class="row"><label class="l" for="df2">ホームページURL{req}</label><input id="df2" type="text" name="ホームページURL" maxlength="300" required autocomplete="url" placeholder="https://（ない場合は「なし」とご記入ください）"></div>
<div class="row"><label class="l" for="df3">担当者名{req}</label><input id="df3" type="text" name="担当者名" maxlength="100" required autocomplete="name"></div>
<div class="row"><label class="l" for="df4">役職{req}</label><input id="df4" type="text" name="役職" maxlength="100" required autocomplete="organization-title" placeholder="例：代表取締役、マーケティング担当（役職がない場合は「なし」）"></div>
<div class="row"><label class="l" for="df5">メールアドレス{req}</label><input id="df5" type="email" name="email" maxlength="254" required autocomplete="email"></div>
<div class="row"><label class="l" for="df6">興味を持ったきっかけ{req}</label><select id="df6" name="興味を持ったきっかけ" required>{src}</select></div>
<div class="row"><label class="l" for="df7">知りたいこと<small class="l__s">任意</small></label><textarea id="df7" name="知りたいこと" maxlength="1000" placeholder="今お困りのことや、資料で特に知りたいことがあればお書きください"></textarea></div>
<p class="agree"><a href="https://michinari-inc.jp/privacy/" target="_blank" rel="noopener">プライバシーポリシー</a>に同意のうえ、ダウンロードしてください。</p>
<p class="sbm"><button class="pb pb--r pb--ja" type="submit">同意してダウンロードする<i></i></button></p>
</form>
<div class="dlok rv" id="dlok" hidden><b>ありがとうございます。ダウンロードを始めました。</b><p>始まらない場合は、下のボタンからお受け取りください。</p><a class="dlb" id="dlget" href="{pdf}" download><span>資料をダウンロード<small>PDF・{d["pages"]}ページ</small></span><i></i></a><p class="dlok__nt">資料を見て気になることがあれば、<a href="/contact/index.html">無料相談</a>や<a href="{LINE}" target="_blank" rel="noopener">公式LINE</a>からお気軽にどうぞ。</p></div>
<script src="/assets/v5/doc-form.js" defer></script>'''
for d in DOCS:
    pdf = f'/document/{d["slug"]}/{d["pdf"]}'
    dlbtn = f'<a class="dlb" href="#dl"><span>入力してダウンロード<small>PDF・{d["pages"]}ページ</small></span><i></i></a>'
    dlform = doc_form(d, pdf)
    pts = "".join(f"<li>{x}</li>" for x in d["points"])
    shots = "".join(f'<figure class="rv d{i%3}"><img src="/document/{d["slug"]}/{n}.jpg" alt="資料の中身（{cap}）" width="1280" height="720" loading="lazy"><figcaption>{cap}</figcaption></figure>' for i, (n, cap) in enumerate(d["shots"]))
    others = "".join(doc_card(o) for o in DOCS if o is not d)
    body = ph_hero(2, [("お役立ち資料", "/document/index.html"), (d["title"], None)], d["en"], d["title"], "", d["lead"], btns=False)
    body += sec(f'''<div class="dd1 rv"><figure class="dd1__cv"><img src="/document/{d["slug"]}/p01.jpg" alt="{d["title"]}の表紙" width="1280" height="720"></figure>
<div class="dd1__tx"><span class="free">無料・入力1分</span><h2>{d["title_br"]}</h2><p class="dd1__sub">この資料でわかること</p><ul class="chk">{pts}</ul>{dlbtn}
<p class="dd1__nt">無料初期解析で、課題解決の第一歩を踏み出しませんか？<br><a href="/contact/index.html">お気軽にお問い合わせください。</a></p></div></div>''', "bg-w")
    body += sec(dlform, "bg-r", "DOWNLOAD", "資料を受け取る", white=True, id="dl")
    body += sec(f'<div class="dshots">{shots}</div><p class="dshots__dl rv">{dlbtn}</p>', "bg-c", "PREVIEW", "資料の中身")
    body += sec(f'<div class="docs docs--2">{others}</div><p class="rv" style="text-align:center;margin-top:2.5rem"><a class="pb pb--ja" href="/document/index.html">資料の一覧を見る<i></i></a></p>', "bg-w", "OTHER", "ほかの無料資料")
    body += cta(2, *d["cta"])
    write(f'document/{d["slug"]}/index.html', page(2, f'{d["title"]}（無料ダウンロード）｜MICHINARI', d["title"], body))

opts = "".join(f'<label><input type="checkbox" name="相談内容" value="{s[1]}"> {s[1]}</label>' for s in SERVICES) + '<label><input type="checkbox" name="相談内容" value="まだ決まっていない"> まだ決まっていない</label>'
form = f'''<div class="ways rv"><a class="l" href="{LINE}" target="_blank" rel="noopener"><span>LINEで気軽に相談<small>友だち追加してメッセージを送るだけ</small></span><span class="en">LINE</span></a><a class="f" href="#form"><span>フォームで相談<small>内容を確認のうえ、ご返信します</small></span><span class="en">FORM</span></a></div>
<form class="form rv" id="form" action="{FORM_ACTION}" method="POST">
<input type="hidden" name="_subject" value="【MICHINARI】無料相談のお申し込み">
<div aria-hidden="true" style="position:absolute;left:-9999px;width:1px;height:1px;overflow:hidden"><label>Leave this field empty<input type="text" name="_honey" tabindex="-1" autocomplete="off"></label></div>
<div class="row"><label class="l">会社名<span class="req">必須</span></label><input type="text" name="会社名" maxlength="100" required placeholder="個人の方は「個人」とご記入ください"></div>
<div class="row"><label class="l">お名前<span class="req">必須</span></label><input type="text" name="お名前" maxlength="100" required></div>
<div class="row"><label class="l">メールアドレス<span class="req">必須</span></label><input type="email" name="email" maxlength="254" required></div>
<div class="row"><label class="l">電話番号</label><input type="tel" name="電話番号" maxlength="30"></div>
<div class="row"><label class="l">ホームページURL<span class="req">必須</span></label><input type="text" name="URL" maxlength="300" required placeholder="https://（ない場合は「なし」とご記入ください）"></div>
<div class="row"><label class="l">興味のあるサービス<span class="req">必須</span><small class="l__s">1つ以上お選びください</small></label><div class="chk">{opts}</div></div>
<div class="row"><label class="l" for="budget">ご予算感<small class="l__s">任意・月額でも制作費でも、おおよそで大丈夫です</small></label><select id="budget" name="ご予算感"><option value="">選択してください</option><option>未定（相談して決めたい）</option><option>10万円未満</option><option>10万〜30万円</option><option>30万〜50万円</option><option>50万〜100万円</option><option>100万円以上</option></select></div>
<div class="row"><label class="l">ご相談の詳細</label><textarea name="詳細" maxlength="3000" placeholder="今の状況や、お困りのことをお書きください"></textarea></div>
<div class="row"><span class="l">ご確認<span class="req">必須</span></span><div class="chk"><label><input type="checkbox" id="nosales" required> 営業・売り込みや、人材・案件の紹介ではありません</label></div></div>
<p class="agree"><a href="https://michinari-inc.jp/privacy/" target="_blank" rel="noopener">プライバシーポリシー</a>に同意のうえ送信してください。</p>
<p class="sbm"><button class="pb pb--r pb--ja" type="submit">同意して送信する<i></i></button></p>
<p class="msg-ok" id="formok">送信しました。内容を確認のうえ、ご返信します。</p>
<p class="msg-ng" id="formng" role="alert" hidden></p>
</form>
<script src="/assets/v5/form-guard.js"></script>
<script>
const NG={{sales:'営業・ご提案と思われる内容のため、送信を止めました。このフォームは、ご相談専用です。ご相談の方は、お手数ですが<a href="{LINE}" target="_blank" rel="noopener">公式LINE</a>からご連絡ください。',language:'This form is for messages in Japanese. Please use our <a href="/en/contact/">English contact form</a>.'}};
const t0=Date.now();
(()=>{{const cb=[...document.querySelectorAll('#form input[name="相談内容"]')];const v=()=>cb[0].setCustomValidity(cb.some(c=>c.checked)?'':'興味のあるサービスを1つ以上お選びください');cb.forEach(c=>c.addEventListener('change',v));v()}})();
document.getElementById('form').addEventListener('submit',async e=>{{e.preventDefault();const f=e.target;if(f.elements._honey.value||Date.now()-t0<3000){{location.href='/thanks/';return}}const ng=document.getElementById('formng'),why=window.mnFormCheck?mnFormCheck(f.elements['詳細'].value,'ja'):'';ng.hidden=!why;if(why){{ng.innerHTML=NG[why];if(window.gtag)gtag('event','form_blocked',{{reason:why,form_language:'ja'}});return}}const b=f.querySelector('button');b.disabled=true;
try{{const r=await fetch(f.action,{{method:'POST',headers:{{'Accept':'application/json'}},body:new FormData(f)}});const j=await r.json().catch(()=>({{}}));if(!r.ok||String(j.success)==='false')throw 0;try{{sessionStorage.setItem('mn_lead','1')}}catch(_){{}}location.href='/thanks/?sent=1';return}}catch(_){{alert('送信できませんでした。時間をおいて、もう一度お試しいただくか、公式LINEからご連絡ください。')}}b.disabled=false}});
</script>'''
body = ph_hero(1, [("お問い合わせ", None)], "CONTACT", "お問い合わせ・無料相談", "まずは、<em>無料相談</em>から。", "今の状況を伺い、何から始めるとよいかをお伝えします。ご提案とお見積りまでは無料です。", btns=False)
body += sec(form, "bg-c")
write("contact/index.html", page(1, "お問い合わせ・無料相談｜MICHINARI", "無料相談のお申し込み", body))

# ---------- 送信完了（サンクス）ページ：フォームから来たときだけ成果（generate_lead）を記録 ----------
LEAD_JS = """<script>(function(){var f=0;try{if(sessionStorage.getItem('mn_lead')){f=1;sessionStorage.removeItem('mn_lead')}}catch(e){}
if(/[?&]sent=1/.test(location.search)){f=1;try{history.replaceState(null,'',location.pathname)}catch(e){}}
if(f&&window.gtag)gtag('event','generate_lead',{method:'contact_form',form_language:'%s'});})();</script>"""
body = ph_hero(1, [("お問い合わせ", "../contact/index.html"), ("送信完了", None)], "THANK YOU", "お問い合わせを受け付けました",
               "お問い合わせ、<br><em>ありがとうございます。</em>", "いただいた内容を確認のうえ、メールでご連絡します。今しばらくお待ちください。", btns=False)
body += sec(flow([("メールでご連絡", "担当からメールでご連絡します。"), ("無料相談", "オンラインで、今の状況と目指したい姿を伺います。"), ("ご提案・お見積り", "いちばん効くところから、進め方と料金をご提案します。")])
            + f'<p class="rv" style="text-align:center;margin-top:48px">メールより気軽にやりとりしたい方は、公式LINEもご利用ください。</p><div class="ph-btns rv" style="justify-content:center"><a class="pb pb--g pb--ja" href="{LINE}" target="_blank" rel="noopener">公式LINEを登録する<i></i></a><a class="pb pb--ja" href="/index.html">トップへ戻る<i></i></a></div>',
            "bg-c", "NEXT", "このあとの流れ")
write("thanks/index.html", page(1, "お問い合わせありがとうございます｜MICHINARI", "お問い合わせを受け付けました。", body).replace("</main>", "</main>\n" + LEAD_JS % "ja"))

# ---------- 404（見つからないページ）：GitHub Pages が自動で使う ----------
body = ph_hero(0, [("ページが見つかりません", None)], "NOT FOUND", "ページが見つかりません",
               "お探しのページは、<br><em>移動したか、なくなりました。</em>", "URLが変わった可能性があります。下のリンクから、お探しの情報をたどってください。", btns=False)
links = [("/index.html", "トップページ", "HOME"), ("/service/index.html", "サービス一覧", "SERVICE"), ("/company/index.html", "会社案内", "COMPANY"),
         ("https://michinari-inc.jp/column/", "コラム", "COLUMN"), ("https://michinari-inc.jp/news/", "お知らせ", "NEWS"), ("/contact/index.html", "お問い合わせ・無料相談", "CONTACT"),
         ("/en/", "English site", "ENGLISH")]
body += sec('<div class="clinks">' + "".join(f'<a class="rv" href="{u}"><div><span class="en">{e}</span><b>{t}</b></div><i></i></a>' for u, t, e in links) + '</div>', "bg-c")
body += cta(0)
write("404.html", page(0, "ページが見つかりません｜MICHINARI", "お探しのページは見つかりませんでした。", body))

# ======================================================================
#  トップ（鈴木建設型。v3のトップをもとに、リンク先と料金の目安だけ差し替え）
# ======================================================================
top = open(os.path.join(HERE, "v5", "top_main.html"), encoding="utf-8").read()
rep = {
  "https://michinari-inc.jp/#service-cmo": "service/marketing/index.html",
  "https://michinari-inc.jp/#service-web": "service/homepage/index.html",
  "https://michinari-inc.jp/#service-dx": "service/ai/index.html",
  "https://michinari-inc.jp/#message": "company/greeting/index.html",
  "https://michinari-inc.jp/#about": "company/index.html",
  "https://michinari-inc.jp/#philosophy": "company/vision/index.html",
  "https://michinari-inc.jp/#contact": "contact/index.html",
  'href="#contact"': 'href="contact/index.html"',
}
for a, b in rep.items():
    top = top.replace(a, b)

# ---------- トップのコラム：人気順（GA4の閲覧数）と新着順のタブ ----------
# 閲覧数は content/column_pv.json（GA4から取り直して上書き）。無い記事は0扱い。
def _top_columns():
    cols = [c for c in json.load(open(os.path.join(ROOT, "content", "columns.json"), encoding="utf-8")) if c.get("publish", True)]
    pvf = os.path.join(ROOT, "content", "column_pv.json")
    pvd = json.load(open(pvf, encoding="utf-8")) if os.path.exists(pvf) else {"pv": {}}
    pv = pvd.get("pv", {})
    def card(c, i, mode):
        img = "/" + c["image"].lstrip("/")  # images/column/… のようなサブフォルダもそのまま
        title = re.sub(r"【[^】]*】", "", c["title"])
        d = c["date"].replace("-", ".")
        badge = f'<span class="cc__rk">{i + 1}</span>' if mode == "p" else ""
        meta = f'<span class="cc__d">{d}</span>' + ('<span class="cc__new">NEW</span>' if mode == "n" and i < 3 else "")
        dl = f" d{i % 4}" if i % 4 else ""
        return (f'<a class="cc rv{dl}" href="https://michinari-inc.jp/column/{c["slug"]}/"><div class="cc__th{' cc__th--fig' if '/column/' in img else ''}">{badge}<img src="{img}" alt="" loading="lazy"></div>'
                f'<div class="cc__b"><span class="cc__cat">{c["cat"]}</span><h3>{title}</h3><p class="cc__m">{meta}</p></div></a>')
    pop = sorted(cols, key=lambda c: (-pv.get(c["slug"], 0), c["date"]), reverse=False)[:6]
    new = sorted(cols, key=lambda c: (c["date"], c.get("updated", "")), reverse=True)[:6]
    tabs = ('<div class="ctab rv" role="tablist"><button type="button" role="tab" class="on" aria-selected="true" data-t="hsColP">人気の記事</button>'
            '<button type="button" role="tab" aria-selected="false" data-t="hsColN">新着の記事</button></div>')
    js = ("<script>(()=>{const t=document.querySelectorAll('.ctab button');t.forEach(b=>b.addEventListener('click',()=>{t.forEach(x=>{const on=x===b;x.classList.toggle('on',on);x.setAttribute('aria-selected',on);"
          "const l=document.getElementById(x.dataset.t);l.hidden=!on;document.querySelector('.bar[data-for=\"'+x.dataset.t+'\"]').hidden=!on;if(on)l.querySelectorAll('.rv').forEach(e=>e.classList.add('on'))});dispatchEvent(new Event('resize'))}))})();</script>")
    return (tabs + '<div class="hs" id="hsColP">' + "".join(card(c, i, "p") for i, c in enumerate(pop)) + '</div><div class="bar" data-for="hsColP"><span></span></div>'
            + '<div class="hs" id="hsColN" hidden>' + "".join(card(c, i, "n") for i, c in enumerate(new)) + '</div><div class="bar" data-for="hsColN" hidden><span></span></div>' + js)
top, _n = re.subn(r'<div class="hs" id="hsCol">.*?</div>\s*<div class="bar" data-for="hsCol"><span></span></div>', lambda m: _top_columns(), top, flags=re.S)
assert _n == 1
ALLSVC = '<div class="alls rv"><p class="alls__h"><b>ALL SERVICES</b>すべてのサービス</p><ul>' + "".join(f'<li><a href="service/{s[0]}/index.html"><small>{s[3]}</small><b>{s[1]}</b></a></li>' for s in SERVICES) + '</ul></div>'
top = re.sub(r'<p class="biz__other rv"><b>ALL SERVICES</b>.*?</p>', lambda m: ALLSVC, top)
# ---- オープニング（ロゴの文字ごとの位置：images/logo-wordmark.webp 720px幅での左右端）----
SEG = [(13, 152), (157, 190), (194, 273), (281, 368), (375, 408), (415, 501), (506, 600), (609, 667), (672, 705)]
SHAPES = [("c", "#DC3F32", -18), ("s", "#2B323D", 22), ("t", "", -6), ("c", "#F2B8B0", 26), ("s", "#DC3F32", -24), ("c", "#2B323D", 14), ("t", "", -20), ("s", "#F2B8B0", 20)]
def splash():
    imgs = "".join(f'<img class="{"m" if i == 0 else ""}" src="img/logo-splash.svg" alt="" style="clip-path:inset(0 {(720-b+2)/7.2:.2f}% 0 {max(a-2,0)/7.2:.2f}%)">' for i, (a, b) in enumerate(SEG))
    dots = ""
    for (a, b), (k, col, dy) in zip(SEG[1:], SHAPES):
        x = (a + b) / 2 / 7.2
        inner = TRI if k == "t" else ""
        dots += f'<span class="sp-dot {k}" style="left:{x:.2f}%;top:calc(50% + {dy}%);background:{col or "none"}">{inner}</span>'
    grid = '<div class="sp-grid"><i class="h" style="top:38%"></i><i class="h" style="top:62%;transition-delay:.08s"></i><i class="v" style="left:30%"></i><i class="v" style="left:70%;transition-delay:.08s"></i><i class="v" style="left:50%;transition-delay:.15s"></i></div>'
    return f'<div class="splash" id="splash" aria-hidden="true">{grid}<div class="sp-logo">{imgs}{dots}</div></div>\n'

# ---- トップの並び：ベイスのトップと同じ順（ビジョンと価値観 → 特徴（強み・お約束）→ サービス → 事例の代わりにコラム → 資料 → お知らせ）----
secs = {m.group(2): m.group(1) for m in re.finditer(r'(<section class="(\w+)"[\s\S]*?</section>)', top)}
values = '<ul class="vals">' + "".join(f'<li>{val_ic(k)}<b>{k}</b>{t}</li>' for k, t in VALS) + '</ul>'
about = secs["about"].replace('<b>A</b>BOUT US<span class="hh-ja">MICHINARIについて</span>', '<b>V</b>ISION<span class="hh-ja">ビジョンと価値観</span>')
about = about.replace('<p class="about__ttl"><small>MISSION</small>', '<p class="about__ttl"><small>MISSION 使命</small>')
about = about.replace('<p>一社一社の成長が、日本を明るくしていく。お客さまと同じ道を歩みます。</p>', '<p><b class="vis">VISION 目指す未来</b>人、企業、社会と。ともに道を歩む。マーケティングの担当がいない会社でも、事業成長の仕組みを自分たちで回せる日本へ。</p></div><div class="about__val"><b class="vis">VALUE 5つのバリュー</b>' + values)
promise = sec(feats([("目標を数字で決めてから始めます", "「何件の問い合わせが必要か」を先に決め、そこから逆算して進めます。"),
                     ("毎月、数字でご報告します", "何をして、何が変わったかを毎月お伝えします。"),
                     ("3か月ごとに続けるかを決めます", "成果を数字で確かめ、続けるかどうかを一緒に判断します。"),
                     ("社内にノウハウを残します", "手順と考え方を手渡し、いずれ社内で回せる形にします。")], n=4), "bg-c", "PROMISE", "MICHINARIのお約束")
METHOD_STEPS = [("GOAL", "売上の目標", "いくら売りたいか"), ("LEADS", "必要な問い合わせ数", "何件あれば届くか"), ("TRAFFIC", "必要な接点の数", "何人に知ってもらうか"), ("ACTION", "やること", "どの手段で、どれだけ")]
method = sec('<div class="mt rv"><ol class="mt__st">' + "".join(f'<li style="--i:{i}"><small>{e}</small><b>{t}</b><span>{d}</span></li>' for i, (e, t, d) in enumerate(METHOD_STEPS)) + '</ol><div class="mt__tx"><p class="mt__lead">ゴールから、<br class="only-sp"><em>さかのぼって</em>決める。</p><p>思いつきで施策を始めると、何が効いたのか分からなくなります。MICHINARIは売上の目標から逆算して、必要な数字とやることを先に決めます。だから、迷わず最短で進めます。</p><a class="pb pb--ja" href="company/method/index.html">逆算メソッドを詳しく見る<i></i></a></div></div>', "bg-w", "METHOD", "MICHINARI流 逆算メソッド")
# ---- ファーストビュー（鈴木建設と同じ組み立て：透視図の街の線画 → 縦に流れる英字 → コピー → 写真が流れて現れる → 大きな三角と回る三角）----
CITY = open(os.path.join(HERE, "v5", "city_paths.svg"), encoding="utf-8").read()
FV_PHOTOS = [  # (画像, 左%, 上%, 幅%, 縦横比)
    ("v2-cmo.webp", 8, 2, 36, "16/11"), ("hero-tokyo.webp", 62, 0, 36, "4/3"), ("biz-inhouse.webp", 0, 17, 30, "1/1"),
    ("message-portrait.webp", 46, 14, 40, "5/4"), ("v2-web.webp", 4, 33, 58, "16/10"), ("about-street.webp", 66, 34, 32, "3/4"),
    ("v2-dx.webp", 0, 55, 40, "4/3"), ("cta-office.webp", 46, 57, 40, "3/2"), ("member-kawamoto.webp", 10, 75, 34, "1/1"),
    ("v2-inhouse.webp", 52, 78, 46, "3/2")]
def fv_set():
    return "".join(f'<figure class="fp__it" style="left:{l}%;top:{t}%;width:{w}%;aspect-ratio:{a}"><img src="img/{im}" alt="" loading="eager"></figure>' for im, l, t, w, a in FV_PHOTOS)
TRI_COLS = [(22, 6, 24, 36, "#F08A7E"), (31, 5, 32, 32, "#a8271e"), (47, 8, 24, 20, "#DC3F32"), (60, 7, 38, 28, "#F08A7E"), (76, 6, 20, 20, "#DC3F32"), (88, 8, 46, 30, "#a8271e")]
def tri_cols():
    out = ""
    for i, (x, w, mv, rot, col) in enumerate(TRI_COLS):
        it = f'<div class="tc__it"><span style="animation-duration:{rot}s;--c:{col}">{TRI}</span></div>'
        out += f'<div class="tc" style="left:{x}%;width:{w}vw;animation-duration:{mv}s;--o:{(i * 37) % 100}%">{it}{it}</div>'
    return out
WORD = "WALK WITH YOU! BE THE LIGHT OF JAPAN! "
# ファーストビューで、4つの事業にすぐ飛べるようにする（Lit株式会社のトップを型だけ参考、2026-12-24）
FV_SVC = [("FDM", "#sv-fdm"), ("マーケティング支援", "#sv-marketing"), ("Web集客", "#sv-web"), ("AIで業務改善", "#sv-ai"), ("海外企業の日本進出", "#sv-global")]
hero = f"""<section class="hero fv" id="fv" aria-label="メインビジュアル">
  <div class="fv__city" aria-hidden="true"><svg id="city" viewBox="0 0 1600 900" preserveAspectRatio="xMidYMid slice">{CITY}</svg></div>
  <div class="fv__back" aria-hidden="true"><i class="b1">{TRI}</i><i class="b2">{TRI}</i><i class="b3">{TRI}</i><i class="b4">{TRI}</i></div>
  <div class="fv__photos" aria-hidden="true"><div class="fp"><div class="fp__set">{fv_set()}</div><div class="fp__set">{fv_set()}</div></div></div>
  <div class="fv__tri" aria-hidden="true">{tri_cols()}</div>
  <div class="fv__word" aria-hidden="true"><div class="fw"><span>{WORD}</span><span>{WORD}</span></div></div>
  <div class="wrap fv__in">
    <p class="fv__tag"><span><i>Be the Light of Japan.</i></span></p>
    <h1 class="hero__ttl"><span><i>人、企業、社会と。</i></span><span><i>ともに<em>道</em>を<em>歩む</em>。</i></span></h1>
    <p class="hero__lead"><span><i>AI×デジタルマーケティングの会社です。<br>FDMとして現場に入り、<br class="only-pc">事業成長の仕組みを社内に残します。</i></span></p>
    <nav class="fvsv" aria-label="サービス"><span><i>{"".join(f'<a href="{u}">{t}</a>' for t, u in FV_SVC)}</i></span></nav>
    <div class="hero__btns"><a class="pb pb--r pb--ja" href="contact/index.html">無料相談を申し込む<i></i></a><a class="pb pb--g pb--ja only-pc" href="{LINE}" target="_blank" rel="noopener">LINEで相談する<i></i></a></div>
    <a class="fvdl" href="document/{DOC_TOP["slug"]}/index.html"><div class="fvdl__tx"><b>「売上につながる 集客・AI活用 チェックリスト」<br>無料ダウンロード</b><ul class="fvdl__ck"><li>集客もAIも30問で確認</li><li>始める順番がわかる</li><li>入力1分ですぐ受け取れる</li></ul><div class="fvdl__go">無料でダウンロード<em></em></div></div><div class="fvdl__im"><img src="/document/{DOC_TOP["slug"]}/p05.jpg" alt="" width="1280" height="720"><img src="/document/{DOC_TOP["slug"]}/p01.jpg" alt="" width="1280" height="720"></div></a>
  </div>
  <p class="fv__scroll en" aria-hidden="true">SCROLL</p>
</section>"""
secs["hero"] = hero
entry = sec('<div class="ent">' + "".join(f'<a class="ent__c rv d{i}" href="{u}"{' target="_blank" rel="noopener"' if u.startswith("http") else ''}><small>{e}</small><b>{t}</b><p>{d}</p><span class="ent__go">{g}<i></i></span></a>' for i, (e, t, d, u, g) in enumerate(ENTRY)) + "</div>", "bg-n", "FREE START", "まずは、無料でできること", "ご契約の前に、資料・初期解析・相談を無料でお使いいただけます。今の状況に合わせて、何から始めるとよいかをお伝えします。", white=True)
# ---- サービス一覧（Lit株式会社のトップの型：カテゴリ名・英語の見出し・説明1〜2行・VIEW MORE・中のサービスのボタン・写真）----
SVX = [
  ("sv-fdm", "FDM（現場に入るマーケター）", "Forward Deployed Marketer", "biz-inhouse.webp", "お客さまの会社で一緒に仕事を進める様子",
   "マーケの担当がいない会社に入り、届いた問い合わせの返信や見積もりから直します。集客とAIの仕組みを一緒につくり、社内で回せるようになったら引き継ぎます。企業向けの商売にも、消費者向けの商売にも対応します。",
   "service/fdm/index.html", [("FDMとは", "fdm/index.html"), ("FDMの施策一覧", "fdm/shisaku/index.html"), ("FDMのサービス資料", "document/fdm-guide/index.html")]),
  ("sv-marketing", "マーケティング支援", "Marketing Support", "v2-cmo.webp", "マーケティング支援の打ち合わせ",
   "マーケティングの責任者として加わり、目標・予算・やることの順番を決めて、社内外のメンバーと実行まで進めます。",
   "service/marketing/index.html", [("マーケティング支援", "service/marketing/index.html"), ("新規事業支援", "service/newbiz/index.html")]),
  ("sv-web", "Web集客支援", "Web Marketing", "v2-web.webp", "Web集客の作業",
   "ホームページ・広告・公式LINE・検索を組み合わせ、見つけてもらってから問い合わせまでの流れを、数字を見ながらつくります。",
   "service/index.html", [(n, f"service/{k}/index.html") for k, n in [("homepage", "ホームページ制作・運用"), ("ads", "Web広告"), ("lp", "LP制作"), ("seo", "AIO/AEO対策（AI検索）")]]
                                      + [(n, f"service/{k}/index.html") for k, n in [("line", "公式LINE運用"), ("video", "ショート動画")]]),
  ("sv-ai", "AIによる業務改善", "AI Utilization Support", "v2-dx.webp", "AIを使った業務の様子",
   "資料づくり・議事録・問い合わせへの返信・顧客管理など、くり返しの作業をAIで減らし、空いた時間を営業や提案に使えるようにします。",
   "service/ai/index.html", [("AIによる業務改善", "service/ai/index.html"), ("AI業務の書き出しシート", "document/ai-task-sheet/index.html")]),
  ("sv-global", "海外企業の日本進出支援", "Japan Entry Support", "hero-tokyo.webp", "東京の街並み",
   "日本に進出したい海外企業に、テスト販売・日本企業とのマッチング・会社設立の段取り・日本向けのマーケティングまで一緒に進めます。",
   "service/global/index.html", [("日本進出支援", "service/global/index.html"), ("英語のサイト", "japan/index.html"), ("日本企業の方へ", "japan/ja.html"), ("サービス資料", "document/japan-entry-guide/index.html")]),
]
svx = ('<section class="svx" id="business"><div class="wrap"><div class="svx__hd"><h2 class="hh rv"><b>S</b>ERVICE<span class="hh-ja">サービス一覧</span></h2>'
       '<a class="pb pb--ja rv" href="service/index.html">すべてのサービス<i></i></a></div>'
       + "".join(f'<article class="svx__c rv" id="{i}"><div class="svx__tx"><p class="svx__cat">{ja}</p><h3 class="en">{en}</h3><p class="svx__d">{d}</p>'
                 f'<a class="svx__more en" href="{u}">VIEW MORE<i></i></a><ul class="svx__sub">' + "".join(f'<li><a href="{lu}">{lt}<i></i></a></li>' for lt, lu in sub)
                 + f'</ul></div><figure class="svx__ph"><img src="img/{im}" alt="{alt}" loading="lazy"></figure></article>' for i, ja, en, im, alt, d, u, sub in SVX)
       + '</div></section>')
# ---- MICHINARIについて：写真と3つのリンクを外し、1つのボタンに（Lit型）----
about = re.sub(r'<div class="about__ph rv">.*?</div>\s*', '', about, count=1, flags=re.S)
about = re.sub(r'<div class="al">.*?</div>\s*</div>', '<p class="about__go"><a class="pb pb--ja" href="company/index.html">MICHINARIについて<i></i></a></p></div>', about, count=1, flags=re.S)
# ---- お知らせ：写真つきのカードをやめ、日付とタイトルの1行の一覧に（Lit型）----
def _news_list(html):
    items = re.findall(r'<a class="tc[^"]*" href="([^"]+)">.*?<div class="tc__m"><span>([\d.]+)</span>.*?<span class="cat">([^<]+)</span></div><h3>([^<]+)</h3></a>', html, flags=re.S)
    return '<ul class="nl rv">' + "".join(f'<li><a href="{u}"><time>{d}</time><span class="nl__c">{c}</span><b>{t}</b><i></i></a></li>' for u, d, c, t in items) + '</ul>'
topics = re.sub(r'<div class="hs" id="hsTopics">.*?<div class="bar" data-for="hsTopics"><span></span></div>', lambda m: _news_list(m.group(0)), secs["topics"], count=1, flags=re.S)
# 並び：FV → MICHINARIについて → サービス一覧 → 強み → 無料で試す → コラム → お知らせ → 相談（お約束・逆算メソッド・代表メッセージは会社案内のページへ）
# ---- 事業内容：元の見た目（赤い地・番号つき）のまま、各事業の中のサービスをボタンで並べる ----
biz = re.sub(r'<div class="alls rv">.*?</ul></div>', '', secs["biz"], count=1, flags=re.S)
_subs = iter([sub for *_, sub in SVX])
biz = re.sub(r'(<a class="pb pb--c" href="[^"]*">READ MORE<i></i></a>)',
             lambda m: '<ul class="bz__sub">' + "".join(f'<li><a href="{su}">{st}<i></i></a></li>' for st, su in next(_subs)) + '</ul>' + m.group(1), biz, count=5)
top = secs["hero"] + "\n" + about + "\n" + biz + "\n" + secs["str"] + "\n" + entry + "\n" + secs["col"] + "\n" + topics + "\n" + secs["ct"]
top = splash() + top
write("index.html", page(0, "MICHINARI（ミチナリ）｜AI×デジタルマーケティング・FDM（現場に入るマーケター）", "MICHINARIは、AI×デジタルマーケティングの会社です。FDM（現場に入るマーケター）として現場に入り、Web集客・AI活用・マーケティングの仕組みをつくって、事業成長の仕組みを社内に残します。", top))
print("built")

# 英語版（/en/）
import runpy
runpy.run_path(os.path.join(HERE, "build_v5_en.py"), init_globals=globals())
