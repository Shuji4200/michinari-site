# 無料資料（PDF）の共通の見た目と部品。各資料の build_*.py から読み込む。
import os

HERE = os.path.dirname(os.path.abspath(__file__))
DOC_TITLE = [""]  # 各資料で設定（フッターに出す題名）

TRI = '<svg viewBox="0 0 100 100"><path d="M22 12 L88 50 L22 88 Z"/></svg>'

CSS = """
@page{size:1280px 720px;margin:0}
*{box-sizing:border-box;margin:0;padding:0}
html,body{background:#fff}
body{font-family:"Noto Sans JP",sans-serif;color:#1d2430;-webkit-font-smoothing:antialiased;letter-spacing:.04em}
.en{font-family:"Barlow",sans-serif}
.pg{width:1280px;height:720px;position:relative;overflow:hidden;background:#EFF0E8;page-break-after:always;padding:64px 80px}
.pg:last-child{page-break-after:auto}
.tri{position:absolute}.tri svg{width:100%;height:100%;overflow:visible}.tri path{fill:var(--c,#DC3F32);stroke:var(--c,#DC3F32);stroke-width:14;stroke-linejoin:round}
.hd{display:flex;align-items:center;justify-content:space-between;margin-bottom:34px}
.hd .lb{font-family:"Barlow";font-weight:600;letter-spacing:.16em;font-size:15px;color:#DC3F32}
.hd .lg{height:22px}
.ft{position:absolute;left:80px;right:80px;bottom:30px;display:flex;justify-content:space-between;font-size:11px;color:#6d7480;font-family:"Barlow";letter-spacing:.12em}
h2{font-size:38px;font-weight:800;line-height:1.4;color:#2B323D}
h2 em{font-style:normal;color:#DC3F32}
.lead{font-size:17px;line-height:1.9;margin-top:14px;color:#3a414c;font-weight:500}
/* 表紙 */
.cover{background:#2B323D;color:#fff;padding:80px 90px}
.cover .tag{display:inline-block;background:#DC3F32;color:#fff;font-family:"Barlow";font-weight:600;letter-spacing:.16em;font-size:16px;padding:8px 18px;border-radius:8px}
.cover h1{font-size:64px;font-weight:900;line-height:1.35;margin-top:34px;letter-spacing:.02em}
.cover h1 small{display:block;font-size:30px;font-weight:700;margin-bottom:6px;color:#F2B8B0}
.cover .sub{font-size:21px;margin-top:26px;font-weight:500;color:#e6e7e0}
.cover .chips{display:flex;gap:12px;margin-top:40px}
.cover .chips span{border:1.5px solid rgba(255,255,255,.5);border-radius:999px;padding:8px 20px;font-size:15px;font-weight:700}
.cover .lg{position:absolute;left:90px;bottom:60px;height:30px}
.cover .num{position:absolute;right:70px;top:70px;font-family:"Barlow";font-weight:700;font-size:240px;line-height:.8;color:rgba(255,255,255,.07)}
/* 使い方 */
.steps{display:grid;grid-template-columns:repeat(3,1fr);gap:26px;margin-top:44px}
.steps>div{background:#fff;border-radius:22px;padding:34px 30px;min-height:250px}
.steps small{font-family:"Barlow";font-weight:600;color:#DC3F32;letter-spacing:.16em;font-size:15px}
.steps b{display:block;font-size:25px;margin:10px 0 12px;font-weight:800;color:#2B323D}
.steps p{font-size:16px;line-height:1.9}
.note{margin-top:28px;font-size:15px;color:#6d7480}
/* 全体図 */
.map{display:grid;grid-template-columns:repeat(6,1fr);gap:14px;margin-top:46px}
.map>div{background:#fff;border-radius:20px;padding:26px 18px 24px;text-align:center;position:relative}
.map>div:nth-child(4){background:#2B323D;color:#fff}
.map .k{font-family:"Barlow";font-weight:700;font-size:56px;line-height:1;color:#DC3F32}
.map .e{font-family:"Barlow";font-weight:600;letter-spacing:.14em;font-size:12px;color:#6d7480;margin-top:6px}
.map>div:nth-child(4) .e{color:#F2B8B0}
.map b{display:block;font-size:18px;margin-top:12px;line-height:1.5}
.flow{margin-top:30px;display:flex;align-items:center;gap:14px;font-size:15px;font-weight:700;color:#2B323D}
.flow i{flex:1;height:3px;background:linear-gradient(90deg,#DC3F32,#2B323D);border-radius:3px;position:relative}
.flow i::after{content:"";position:absolute;right:-2px;top:-6px;border-left:12px solid #2B323D;border-top:7.5px solid transparent;border-bottom:7.5px solid transparent}
/* 各章 */
.ch .top{display:flex;align-items:flex-end;gap:26px;margin-bottom:26px}
.ch .k{font-family:"Barlow";font-weight:700;font-size:120px;line-height:.78;color:#DC3F32}
.ch .top h2{font-size:34px}
.ch .top p{font-size:15px;color:#3a414c;margin-top:6px;line-height:1.7}
.ch .top .e{font-family:"Barlow";font-weight:600;letter-spacing:.16em;font-size:14px;color:#6d7480}
ol.ck{list-style:none;display:grid;gap:11px}
ol.ck li{background:#fff;border-radius:14px;display:grid;grid-template-columns:34px 44px 1fr;align-items:center;gap:0 14px;padding:15px 26px}
ol.ck .bx{width:26px;height:26px;border:2.5px solid #2B323D;border-radius:6px}
ol.ck .n{font-family:"Barlow";font-weight:700;font-size:22px;color:#DC3F32}
ol.ck b{display:block;font-size:19px;font-weight:700;line-height:1.5;color:#1d2430}
ol.ck div span{display:block;font-size:14.5px;color:#6d7480;line-height:1.6;margin-top:3px;font-weight:500}
.cnt{position:absolute;right:80px;top:64px;background:#2B323D;color:#fff;border-radius:999px;padding:8px 22px;font-size:14px;font-weight:700}
.cnt u{text-decoration:none;display:inline-block;width:46px;border-bottom:2px solid #fff;margin:0 6px}
/* 採点 */
.score{display:grid;grid-template-columns:repeat(3,1fr);gap:22px;margin-top:40px}
.score>div{border-radius:22px;padding:34px 30px;background:#fff}
.score>div:first-child{background:#2B323D;color:#fff}
.score .r{font-family:"Barlow";font-weight:700;font-size:46px;color:#DC3F32;line-height:1}
.score .r small{font-size:20px;margin-left:4px}
.score b{display:block;font-size:24px;margin:16px 0 12px;font-weight:800}
.score p{font-size:15.5px;line-height:1.9}
.tally{display:flex;gap:10px;margin-top:26px;align-items:center}
.tally span{background:#fff;border-radius:12px;padding:12px 18px;font-size:15px;font-weight:700;color:#2B323D;font-family:"Barlow"}
.tally span u{text-decoration:none;display:inline-block;width:34px;border-bottom:2px solid #2B323D;margin:0 4px}
.tally span.t{background:#DC3F32;color:#fff;margin-left:auto}.tally span.t u{border-color:#fff;width:46px}
/* 直す順番 */
.ord{display:flex;gap:12px;margin-top:40px;align-items:stretch}
.ord>div{flex:1;background:#fff;border-radius:20px;padding:26px 20px;position:relative}
.ord>div:first-child{background:#DC3F32;color:#fff}
.ord small{font-family:"Barlow";font-weight:600;letter-spacing:.14em;font-size:13px;opacity:.7}
.ord b{display:block;font-size:20px;font-weight:800;margin:6px 0 8px;line-height:1.45}
.ord p{font-size:14px;line-height:1.8}
/* 最後 */
.last{background:#2B323D;color:#fff}
.last h2{color:#fff}
.last .lead{color:#e6e7e0}
.offer{display:grid;grid-template-columns:repeat(3,1fr);gap:20px;margin-top:40px}
.offer>div{background:#fff;color:#1d2430;border-radius:22px;padding:30px 28px}
.offer small{font-family:"Barlow";font-weight:600;letter-spacing:.16em;color:#DC3F32;font-size:13px}
.offer b{display:block;font-size:22px;font-weight:800;margin:8px 0 10px;color:#2B323D}
.offer p{font-size:15px;line-height:1.85}
.url{margin-top:36px;display:flex;gap:30px;align-items:center;font-size:17px;font-weight:700}
.url span{background:#DC3F32;border-radius:999px;padding:12px 30px;font-family:"Barlow";letter-spacing:.06em;font-size:20px}
.last .lg{height:26px;position:absolute;right:80px;bottom:44px}
"""


def tri(style, c=None):
    cc = f";--c:{c}" if c else ""
    return f'<div class="tri" style="{style}{cc}">{TRI}</div>'


def foot(n, title=None):
    return f'<div class="ft"><span>MICHINARI ｜ {title or DOC_TITLE[0]}</span><span>{n:02d}</span></div>'


def head(label):
    return f'<div class="hd"><span class="lb">{label}</span><img class="lg" src="../../images/logo-wordmark.webp" alt=""></div>'




def last_page(title="迷ったら、MICHINARIにご相談ください。", lead="売上の目標から逆算して、何を・どの順番で進めるかを一緒に決めます。"):
    return f'''<section class="pg last">
{tri("right:-140px;top:-160px;width:520px;height:520px;transform:rotate(60deg)", "#DC3F32")}
<div class="hd"><span class="lb" style="color:#F08A7E">NEXT STEP</span></div>
<h2>{title}</h2>
<p class="lead">{lead}</p>
<div class="offer">
<div><small>FREE</small><b>無料初期解析</b><p>今のホームページと数字を拝見し、直す場所と費用の見積もりを3営業日でお出しします。</p></div>
<div><small>FREE</small><b>無料相談</b><p>オンラインで、今のお悩みを伺います。売り込みはしません。</p></div>
<div><small>LINE</small><b>LINEで相談</b><p>まずは気軽に聞いてみたい方は、公式LINEからどうぞ。</p></div>
</div>
<div class="url"><span>michinari-inc.jp</span>お問い合わせページから、お申し込みいただけます。</div>
<img class="lg" src="../../images/logo-wordmark-white.webp" alt="MICHINARI">
</section>'''


def build(slug, title, pages, extra_css=""):
    html = f'''<!doctype html><html lang="ja"><head><meta charset="utf-8"><title>{title}｜MICHINARI</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Barlow:wght@600;700&family=Noto+Sans+JP:wght@500;700;800;900&display=block" rel="stylesheet">
<style>{CSS}{extra_css}</style></head><body>
{"".join(pages)}
</body></html>'''
    open(os.path.join(HERE, slug + ".html"), "w", encoding="utf-8").write(html)
    print(slug, "pages", len(pages))
