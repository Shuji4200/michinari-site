# MICHINARIの支援施策一覧（/service/shisaku/）。build_v5.py から exec される（12/26 本人の指示）
# 4つの分類（FIND・LEAD・DEAL・BASE）に、概要・具体例・期間の目安・追う指標（KPI）。料金は出さない
SHISAKU = [
  ("FIND", "find", "見つけてもらう", "探している人・比べている人に、御社を知ってもらう", [
    ("インフルエンサー", "商品やサービスに合う発信者を選び、紹介の依頼から投稿内容のすり合わせ、結果の確認まで進めます。", "化粧品・食品なら、商品と相性のよい発信者に使ってもらい、感想を投稿してもらう", "1〜2か月", "投稿の再生・保存数、指名検索の数、売上・問い合わせ", [("ショート動画", "/service/video/")]),
    ("PR・プレスリリース", "新しい商品や取り組みを、記者やメディアに届く形にまとめ、配信と取材の対応まで手伝います。", "新サービスの開始や地域との取り組みを、プレスリリースにして配信する", "1回ごと（準備に2〜4週間）", "掲載数、掲載後の検索数・問い合わせ", []),
    ("SEO・集客メディア", "お客さまが検索する言葉を整理し、記事やページをつくって、検索から見つけてもらえるようにします。", "工務店なら「リフォーム 費用 目安」など、相談の前に調べられる言葉の記事をつくる", "3〜6か月で効き始める", "検索からの訪問数、上位に出る言葉の数、記事からの問い合わせ", [("SEO・AIO/LLMO", "/service/seo/")]),
    ("AI検索（AIO/LLMO）", "ChatGPTやGoogleのAIに業界のことを聞かれたとき、御社の名前が答えに出るように、会社の情報・よくある質問・説明ページを整えます。", "「〇〇の相談先はどこ？」とAIに聞いたとき、御社が候補に挙がるようにする", "2〜3か月", "AIの答えに名前が出た回数、AI経由の訪問数", [("SEO・AIO/LLMO", "/service/seo/")]),
    ("Web広告", "Google・Yahoo!・Instagramなどの広告を、伝える言葉と行き先のページまでまとめて組み立て、数字を見て直します。", "問い合わせ1件あたりではなく、受注1件あたりの費用で広告を判断する", "1〜3か月で形にする", "問い合わせ1件・受注1件あたりの費用、広告からの売上", [("Web広告", "/service/ads/")]),
    ("SNS・ショート動画", "Instagram・TikTok・YouTubeショートで、見てもらえる企画を決め、撮影・編集・投稿・振り返りまで進めます。", "店舗なら、スタッフの手元や仕事の様子を短い動画にして、来店のきっかけにする", "3か月（毎月の振り返りつき）", "再生数、保存数、プロフィールからの問い合わせ", [("ショート動画", "/service/video/")]),
  ]),
  ("LEAD", "lead", "問い合わせにつなげる", "見てくれた人が、相談・申し込みまで進めるようにする", [
    ("HP制作・リニューアル", "会社案内のままのホームページを、比べている人が「ここに相談しよう」と決められるページに作り直します。", "サービスごとのページに、進め方・よくある質問・事例の型を入れる", "2〜3か月", "問い合わせ数、問い合わせまでの割合", [("ホームページ制作・運用", "/service/homepage/")]),
    ("LP制作・改善（LPO）", "広告やキャンペーンの受け皿になる1枚のページをつくり、見出し・ボタン・入力欄を数字を見て直します。", "広告から来た人が、最初の画面で「自分向けだ」と分かる見出しに変えて比べる", "1〜2か月（改善は毎月）", "申し込みまでの割合、離脱の多い場所", [("LP制作", "/service/lp/")]),
    ("公式LINE・診断コンテンツ", "公式LINEの友だち集めから配信、簡単な診断やアンケートで、相談のきっかけをつくります。", "「3つの質問で分かる、あなたに合うプラン」の診断から、そのまま相談の予約につなげる", "1〜2か月", "友だち数、診断の完了数、LINEからの予約・問い合わせ", [("公式LINE運用", "/service/line/")]),
  ]),
  ("DEAL", "deal", "商談と受注につなげる", "届いた問い合わせを、取りこぼさずに受注まで進める", [
    ("導入事例・営業資料", "お客さまの声や事例を、比べている人が決めやすい形にまとめ、商談で使う資料も一緒に整えます。", "「どんな会社が・何に困って・どう変わったか」を1ページの事例にする", "1〜2か月", "商談から受注までの割合、資料を見たあとの問い合わせ", []),
    ("CRM・顧客データ整備", "メール・電話・LINE・フォームの問い合わせを1か所に集め、いつ・どこから・どうなったかが分かるようにします。", "問い合わせから最初の連絡までの時間と、見積もり後の連絡の抜けが分かる一覧をつくる", "2〜4週間", "最初の連絡までの時間、見積もり後の受注率", []),
  ]),
  ("BASE", "base", "数字と仕組みを整える", "すべての施策を測り、社内で回し続けるための土台", [
    ("GA4・計測設計と定例レポート", "フォーム・電話・LINEのどれから問い合わせが来たかを数えられるようにし、毎月見る数字を1枚のレポートにします。", "毎月の打ち合わせで、アクセス・問い合わせ・商談・受注を1枚で見る", "設定に2〜3週間、レポートは毎月", "計測できている問い合わせの割合、レポートにかかる時間", []),
    ("AI活用・内製化（AX）", "くり返しの仕事をAIで楽にする仕組みをつくり、指示文と手順書を残して、社内の担当の方が回せるようにします。", "返信の下書き、見積もりのたたき台、毎月の報告をAIで準備し、人が確かめて送る", "3か月", "減った作業時間、担当の方だけで回せた期間", [("AI活用・業務変革支援（AX）", "/service/ai/"), ("AIマーケティング内製化支援", "/service/ai/#inhouse")]),
  ]),
]

# 施策ごとの関連コラム（推進方針 12/26：施策一覧から記事へリンクを張る）
COL = {
  "インフルエンサー": [("SNSマーケティングの選び方", "sns-marketing")],
  "SEO・集客メディア": [("問い合わせが来ない理由と直す順番", "hp-no-inquiry"), ("AIO・AEO・LLMOとは？", "aio-aeo-llmo")],
  "AI検索（AIO/LLMO）": [("AIO・AEO・LLMOとは？", "aio-aeo-llmo")],
  "Web広告": [("Web広告の種類と選び方", "web-ad-types"), ("代理店任せで確かめたい5つの数字", "agency-not-working")],
  "SNS・ショート動画": [("SNSマーケティングの選び方", "sns-marketing")],
  "HP制作・リニューアル": [("問い合わせが来ない理由と直す順番", "hp-no-inquiry")],
  "LP制作・改善（LPO）": [("Web広告の種類と選び方", "web-ad-types")],
  "公式LINE・診断コンテンツ": [("問い合わせ対応を早くする仕組み", "inquiry-response")],
  "導入事例・営業資料": [("BtoBマーケティングの戦略の立て方", "btob-strategy")],
  "CRM・顧客データ整備": [("問い合わせ対応を早くする仕組み", "inquiry-response")],
  "GA4・計測設計と定例レポート": [("代理店任せで確かめたい5つの数字", "agency-not-working")],
  "AI活用・内製化（AX）": [("AIで減らせる業務", "ai-gyomu"), ("マーケ担当を社内で育てる6か月", "inhouse-marketing")],
}

def shisaku_body():
    n = sum(len(g[4]) for g in SHISAKU)
    nav = "".join(f'<a href="#{g[1]}"><small>{g[0]}</small><b>{g[2]}</b><span>{len(g[4])}施策</span></a>' for g in SHISAKU)
    b = ph_hero(2, [("サービス", "../index.html"), ("支援施策一覧", None)], "SUPPORT MENU", "MICHINARIの支援施策一覧",
                f"MICHINARIが支援できる施策を、<br>4つの目的で<em>{n}個</em>。",
                "見つけてもらう・問い合わせにつなげる・商談と受注につなげる・数字と仕組みを整える。それぞれ、概要・具体例・期間の目安・追う指標（KPI）をのせています。")
    b += sec(f'<div class="fdx-mnav rv">{nav}</div>'
             + ptx("施策は1つだけでも、組み合わせてもご依頼いただけます。FDM（伴走型マーケティング）では、この中から効くものを選び、現場に入って一緒に進めます。"),
             "bg-w", "4 CATEGORIES", "4つの目的で、施策を選ぶ")
    i = 0
    for code, anc, name, sub, items in SHISAKU:
        cards = ""
        for t, what, ex, term, kpi, links in items:
            i += 1
            rel = ("<div><dt>関連</dt><dd>" + "、".join(f'<a href="{u}">{lt}</a>' for lt, u in links) + "</dd></div>") if links else ""
            cl = COL.get(t, [])
            if cl:
                rel += "<div><dt>関連記事</dt><dd>" + "、".join(f'<a href="/column/{sl}/">{lt}</a>' for lt, sl in cl) + "</dd></div>"
            cards += (f'<article class="fdx-m rv" id="s{i:02d}"><p class="fdx-m__no">{i:02d}</p><h3>{t}</h3><p>{what}</p>'
                      f'<dl><div><dt>具体例</dt><dd>{ex}</dd></div><div><dt>期間の目安</dt><dd>{term}</dd></div><div><dt>追う指標</dt><dd>{kpi}</dd></div>{rel}</dl></article>')
        b += sec(f'<div class="fdx-ms">{cards}</div>', "bg-c" if code in ("FIND", "DEAL") else "bg-w", code, name, sub, id=anc)
    b += sec(ptx("どれから始めるかは、事業の目標と現状のボトルネックを見て一緒に決めます。費用は、課題と支援体制に応じて個別にお見積りします。")
             + '<div class="fdx-next rv"><a href="/service/fdm/"><small>FDM</small><b>FDM（伴走型マーケティング）</b><span>現場に入り、施策を一緒に進める</span></a>'
               '<a href="/service/marketing/"><small>CMO</small><b>外部CMO・事業成長支援</b><span>外から計画と判断を支える</span></a>'
               '<a href="/service/"><small>SERVICE</small><b>サービス一覧</b><span>5つの柱とサービス</span></a></div>',
             "bg-w", "HOW TO START", "どれから始めるかは、一緒に決めます")
    b += cta(2, "うちの場合、どの施策から始めればいい？", "事業の目標と今の数字を伺い、最初に取り組む施策を一緒に決めます。<br>ご提案とお見積りまでは無料です。")
    return b

EXTRA_LD["/service/shisaku/"] = [
    {"@type": "ItemList", "@id": ORIGIN + "/service/shisaku/#list", "name": "MICHINARIの支援施策一覧",
     "itemListElement": [{"@type": "ListItem", "position": k + 1, "name": t, "url": f"{ORIGIN}/service/shisaku/#s{k + 1:02d}"}
                         for k, t in enumerate([it[0] for g in SHISAKU for it in g[4]])]}]
OG_PAGES["/service/shisaku/"] = ("SUPPORT MENU", "MICHINARIの支援施策一覧", "見つけてもらう・問い合わせ・受注・仕組みの4つの目的で13の施策。", "head-services.webp")
META["/service/shisaku/"] = ("MICHINARIの支援施策一覧｜SEO・AIO/LLMO・広告・PR・HP・LINE・CRM・AIまで13の施策｜MICHINARI",
                             "MICHINARIが支援できる施策を、見つけてもらう（FIND）・問い合わせにつなげる（LEAD）・商談と受注につなげる（DEAL）・数字と仕組みを整える（BASE）の4つに分けて13個まとめました。それぞれの概要・具体例・期間の目安・追う指標（KPI）をのせています。")
write("service/shisaku/index.html", page(2, "MICHINARIの支援施策一覧｜MICHINARI", "支援施策一覧", shisaku_body()))
