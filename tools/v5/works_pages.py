# 制作例のページ（/works/）と、ホームページ制作のページに出す紹介。build_v5.py から exec する。
# デモサイト本体は demo/store/（手書き。商品は data.js、画面は app.js、見た目は style.css）。
# 架空のお店なので「実績」とは書かず、「制作例（デモサイト）」と書く。
def works_shot(main="store-pc", phone="store-sp"):
    return (f'<a class="wks rv" href="/demo/store/" aria-label="ショッピングサイトのデモを開く">'
            f'<img class="wks__pc" src="/images/works/{main}.webp" alt="ショッピングサイトのデモ（パソコンの画面）。革のバッグとワインを並べたトップ" width="1600" height="1000" loading="lazy">'
            f'<img class="wks__sp" src="/images/works/{phone}.webp" alt="同じデモのスマホの画面" width="600" height="1231" loading="lazy"></a>')

WORKS_NOTE = "架空のお店で作ったデモサイトです。お客さまの実績ではありません。注文もできません。"
WORKS_PTS = [("store-compare", "比べて選べる", "味わいや合う料理を並べた比較表です。迷っている方が、自分で決められます。"),
             ("store-quiz", "30秒診断でおすすめが出る", "3つの質問に答えると、相手と予算に合う商品を3点まで出します。"),
             ("store-item", "商品ページで不安をなくす", "大きさ、素材、返品の条件、売り主を、買うボタンの近くにまとめました。"),
             ("store-cart", "カートから購入手続きまで", "送料無料まであといくらかを出します。お酒が入ると、年齢の確認も出ます。")]

def works_page():
    pts = "".join(f'<article class="rv"><img src="/images/works/{i}.webp" alt="" width="1100" height="739" loading="lazy"><h3>{t}</h3><p>{p}</p></article>' for i, t, p in WORKS_PTS)
    b = ph_hero(1, [("制作例", None)], "WORKS", "制作例", "さわって確かめられる、<br><em>制作例</em>。", "MICHINARIがどんなサイトを作れるのかを、実際に動くデモでご覧いただけます。")
    b += sec(works_shot() + '<p class="svtx rv" style="text-align:center">海外のバッグやワイン、暮らしの道具を売るお店、という設定です。構成、文章、商品の画像、画面づくりまで、すべてMICHINARIで行いました。</p>'
             '<p class="rv" style="margin-top:28px;text-align:center"><a class="pb pb--r pb--ja" href="/demo/store/">デモサイトを開く<i></i></a></p>', "bg-w", "ONLINE STORE", "ショッピングサイトのデモ", WORKS_NOTE)
    b += sec(f'<div class="wkp">{pts}</div>', "bg-c", "POINT", "見ていただきたい4つの所")
    b += sec(faq([("このデモと同じようなお店を作れますか？", "はい。商品や売り方を伺い、構成からご提案します。実際に販売するときは、Shopifyなどのネットショップの仕組みを使う形もご案内します。"),
                  ("費用はどれくらいかかりますか？", "商品の数、決済や在庫の仕組みによって変わるため、個別にお見積りします。お見積りまでは無料です。"),
                  ("商品の写真がなくても頼めますか？", "ご相談ください。このデモの商品の画像は、写真ではなく3Dで作っています。実際の商品を売るときは、本物の写真をご用意いただくか、撮り方をご案内します。")]), "bg-w", "FAQ", "よくあるご質問")
    b += cta(1)
    write("works/index.html", page(1, "制作例｜MICHINARI", "ショッピングサイトのデモ", b))

WORKS_TEASER = (works_shot() + f'<p class="svtx rv" style="text-align:center">商品さがし、比較、30秒診断、カートまで試せるショッピングサイトのデモです。<br>{WORKS_NOTE}</p>'
                '<p class="rv wks-b"><a class="pb pb--r pb--ja" href="/demo/store/">デモサイトを開く<i></i></a><a class="pb pb--ja" href="/works/">制作例の説明を見る<i></i></a></p>')
