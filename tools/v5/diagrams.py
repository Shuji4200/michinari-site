# HTMLの図解（文字はHTMLなので検索・AIにも読まれる）。見た目は assets/v5/sub.css の .mc-diagram。
# 元の型：本人がChatGPTでつくった「MICHINARI HP 図解改善版」（2026-12-23）。文言はHPの本文に合わせて直した。

def _dg(id_, title, inner, note=""):
    n = f'<figcaption class="mc-note">{note}</figcaption>' if note else ""
    return (f'<figure class="mc-diagram rv" id="dg-{id_}" aria-labelledby="dg-{id_}-t"><div class="mc-head"><div class="mc-title">'
            f'<span class="mc-mark" aria-hidden="true"></span><div class="mc-h2" id="dg-{id_}-t">{title}</div></div></div>{inner}{n}</figure>')

def _box(t, p="", cls=""):
    return f'<div class="mc-box {cls}"><div class="mc-h3">{t}</div>{f"<p>{p}</p>" if p else ""}</div>'

def _foot(t):
    return f'<div class="mc-foot">{t}</div>'

AR = '<div class="mc-arrow" aria-hidden="true">→</div>'
DOWN = '<div class="mc-down" aria-hidden="true">↓</div>'

def _cond(t, p):
    return f'<div class="mc-condition"><div class="mc-h3">{t}</div><p>{p}</p></div>'

PLUS = '<div class="mc-arrow" aria-hidden="true">+</div>'

def _checks(on):
    names = ["現場に入る", "自分でつくる", "社内に渡す"]
    return '<div class="mc-checks">' + "".join(
        f'<div class="mc-check">○ {n}</div>' if o else f'<div class="mc-check mc-off">− {n}</div>' for n, o in zip(names, on)) + '</div>'

DIAG = {}

DIAG["fdm-3jouken"] = _dg("fdm-3jouken", "FDMは、3つの条件がそろった支援",
    '<div class="mc-conditions">' + _cond("現場に入る", "担当の方と同じ画面で、同じ数字を見る") + PLUS
    + _cond("自分でつくる", "AIを使って、仕組みを自分の手で形にする") + PLUS
    + _cond("社内に渡す", "担当の方が一人で続けられるまで付き添う") + '</div>'
    + '<div class="mc-bracket" aria-hidden="true"></div>' + DOWN
    + '<div class="mc-result"><div class="mc-h3">FDM</div><p>考える・つくる・社内で回すを、同じ人が通して受け持つ</p></div>')

DIAG["fdm-kakeru"] = _dg("fdm-kakeru", "3つのうち1つでも欠けると、別の頼み方になる",
    '<div class="mc-missing">'
    + f'<div class="mc-box mc-accent"><div class="mc-h3">FDM</div>{_checks((1, 1, 1))}</div>'
    + f'<div class="mc-box"><div class="mc-h3">コンサル・顧問</div>{_checks((0, 1, 1))}</div>'
    + f'<div class="mc-box"><div class="mc-h3">アドバイザー・相談役</div>{_checks((1, 0, 1))}</div>'
    + f'<div class="mc-box"><div class="mc-h3">運用代行・常駐</div>{_checks((1, 1, 0))}</div></div>'
    + _foot("どれが良い・悪いではなく、3つがそろっているかどうかで呼び名が変わります。"))

DIAG["fdm-bungyo"] = _dg("fdm-bungyo", "分けて頼むと、間で止まる",
    '<div class="mc-row">' + _box("考える人", "コンサル：計画をつくる", "mc-center")
    + '<div class="mc-gap">資料が<br>動かない</div>' + _box("つくる人", "代理店：広告・制作を行う", "mc-center")
    + '<div class="mc-gap">受注との<br>つながりが<br>見えない</div>' + _box("使う人", "社内：兼任の担当が一人", "mc-center") + '</div>'
    + '<div class="mc-connect"><b>FDMの役割</b><p>同じ人が、考える・つくる・使うを通して受け持ち、この「間」をつなぎます。</p></div>')

DIAG["fdm-hikaku"] = _dg("fdm-hikaku", "コンサル・代理店・社内の担当者とFDMのちがい",
    '<div class="mc-quad-wrap"><div class="mc-yaxis">仕組みが社内に残る　→</div><div class="mc-quad">'
    + _box("社内の担当者", "社内には残るが、手が足りず止まりやすい")
    + _box("FDM", "チームに入って一緒につくり、仕組みと手順を社内に残す", "mc-accent")
    + _box("コンサル・顧問", "外から分析して助言する。計画の資料が残る")
    + _box("代理店・制作会社", "頼まれた作業を受ける。制作物が残る")
    + '</div><div class="mc-xaxis"><span>浅い</span><b>外の人が現場で手を動かす深さ　→</b><span>深い</span></div></div>',
    "※考え方を示すための図です。同じ頼み方でも、会社によって支援の範囲は変わります。")

DIAG["fdm-5steps"] = _dg("fdm-5steps", "5つの段階で、社内に仕組みを残す",
    '<ol class="mc-timeline">' + "".join(
        f'<li class="mc-step"><div class="mc-num">{i:02d}</div>{_box(t, p, "mc-accent" if i == 5 else "")}</li>'
        for i, (t, p) in enumerate([("数える", "今の数字を1枚にする"), ("入る", "仕事の流れを横で見る"), ("1つ選ぶ", "止まっている所を1つ決める"),
                                    ("つくる", "毎日使える仕組みにする"), ("渡す", "一人で1か月回せたら引き継ぐ")], 1)) + '</ol>'
    + DOWN + '<div class="mc-result"><div class="mc-h3">担当の方だけで回せる状態へ</div><p>手順書・AIへの指示文・続ける／やめるの基準が社内に残る</p></div>')

DIAG["shisaku-4bunrui"] = _dg("shisaku-4bunrui", "FDMの施策は、4つに分かれます",
    '<div class="mc-funnel">'
    + '<div class="mc-funnel-shape">見つけてもらう</div><div class="mc-funnel-text"><div class="mc-h3">FIND</div><p>比べている人に、御社を見つけてもらう</p></div>'
    + '<div class="mc-funnel-shape mc-f2">問い合わせ</div><div class="mc-funnel-text"><div class="mc-h3">LEAD</div><p>来た人を、問い合わせと相談につなげる</p></div>'
    + '<div class="mc-funnel-shape mc-f3">受注</div><div class="mc-funnel-text"><div class="mc-h3">DEAL</div><p>問い合わせと商談を、受注につなげる</p></div>'
    + '<div class="mc-foundation"><strong>BASE｜数字と仕組み</strong><p>すべての施策を測り、社内で回し続けるための土台</p></div></div>')

DIAG["fdm-nayami"] = _dg("fdm-nayami", "マーケの担当がいない会社で、よく止まる3つの所",
    '<div class="mc-three mc-pain">'
    + '<div class="mc-box"><div class="mc-h3 mc-problem">進める人がいない</div><p>必要だと分かっていても、ほかの仕事で手が回らない。</p><div class="mc-consequence">結果：何も始まらない</div></div>'
    + '<div class="mc-box"><div class="mc-h3 mc-problem">提案が実行されない</div><p>計画や提案書はあるが、社内に手を動かす人がいない。</p><div class="mc-consequence">結果：計画で止まる</div></div>'
    + '<div class="mc-box"><div class="mc-h3 mc-problem">つくって終わる</div><p>ホームページや広告はできたが、見て直す人がいない。</p><div class="mc-consequence">結果：問い合わせにつながらない</div></div></div>'
    + _foot("FDMは、この3つを「現場に入る・自分でつくる・社内に渡す」で受け持ちます。"))

DIAG["fdm-toiawase"] = _dg("fdm-toiawase", "問い合わせのあとにも、取りこぼしがある",
    '<div class="mc-row">' + _box("問い合わせ", "お客さまから連絡が届く", "mc-center") + AR
    + _box("最初の返信", "内容を確かめて返す", "mc-center") + AR
    + _box("見積もり", "見積もり・提案をつくる", "mc-center") + AR
    + _box("その後の連絡", "検討の様子を確かめる", "mc-center") + '</div>'
    + '<div class="mc-leak"><div class="mc-box">返信が遅れる</div><div class="mc-box">見積もりが止まる</div><div class="mc-box">連絡が途切れる</div></div>'
    + _foot("広告を増やす前に、届いた問い合わせの返信・見積もり・その後の連絡を整えます。"))

DIAG["fdm-hikitsugi"] = _dg("fdm-hikitsugi", "支援のゴールは「社内で回せること」",
    '<div class="mc-pair"><div class="mc-box"><span class="mc-phase">支援しているあいだ</span><div class="mc-h3">MICHINARIと担当の方で一緒に回す</div>'
    + '<div class="mc-people"><div class="mc-person">MICHINARI</div><b>＋</b><div class="mc-person">担当の方</div></div><p>実際の仕事で使いながら、やり方を一緒につくります。</p></div>'
    + AR + '<div class="mc-box"><span class="mc-phase mc-red">引き継いだあと</span><div class="mc-h3">担当の方が一人で回す</div>'
    + '<div class="mc-people"><div class="mc-person mc-accent">担当の方</div><b>＋</b><div class="mc-person">残した仕組み</div></div>'
    + '<div class="mc-artifacts"><span class="mc-artifact">手順書</span><span class="mc-artifact">AIへの指示文</span><span class="mc-artifact">判断の基準</span></div></div></div>'
    + _foot("「だれかが代わりにやる」から「自分たちで続けられる」へ。"))

DIAG["method-gyakusan"] = _dg("method-gyakusan", "売上の目標から逆算して、やることを決める",
    '<div class="mc-pyramid"><div class="mc-reverse"><span>目標</span><span class="mc-stem"></span><span>一手</span></div>'
    + '<div class="mc-tier mc-goal">最終の目標</div><div class="mc-tierdesc">年間の売上・利益など、達成したい数字</div>'
    + '<div class="mc-tier mc-t2">毎月の数字</div><div class="mc-tierdesc">問い合わせ数・商談数・受注率に分ける</div>'
    + '<div class="mc-tier mc-t3">止まっている所</div><div class="mc-tierdesc">数字をくらべて、止まっている所を見つける</div>'
    + '<div class="mc-tier mc-t4">効く一手</div><div class="mc-tierdesc">影響が大きく、すぐできることから始める</div></div>'
    + _foot("やれることから選ぶのではなく、目標から逆にたどって、今やることを決めます。"))

DIAG["hp-katachi"] = _dg("hp-katachi", "問い合わせにつながるホームページの、3つの「型」",
    "".join(f'<div class="mc-layer"><div class="mc-layer-tag {c}">{tag}</div>{_box(t, p)}</div>' for tag, t, p, c in [
        ("見える「型」", "最初の一言・ボタン・フォーム", "見て分かる部分を、5秒で伝わる形に整える", ""),
        ("見えない「型」", "検索・表示速度・計測", "ページのつながりや計測の設定まで整える", ""),
        ("公開してからの「型」", "数字を見て直す", "毎月の数字で、離れている所を直していく", "mc-accent")])
    + _foot("見た目だけでなく、裏側の設計と、公開してからの改善までつくります。"))

# FDMの2つの入り口（日本企業用）。海外企業用は /japan/ に分ける（2026-12-24 本人決定）
def _entry(no, to, eg, does):
    li = "".join(f"<li>{x}</li>" for x in does)
    return (f'<a class="mc-box mc-entry" href="#entry-{no}"><span class="mc-eno">{no}</span><div class="mc-h3">{to}</div><p>{eg}</p><ul>{li}</ul>'
            '<span class="mc-more">進め方を見る</span></a>')

DIAG["fdm-iriguchi"] = _dg("fdm-iriguchi", "どなたに売っていますか？",
    '<div class="mc-two">'
    + _entry(1, "企業に売る（BtoB）", "製造業、専門商社、企業向けサービスなど", ["狙う会社を決める", "提案資料と展示会の準備", "商談後の連絡を続ける"])
    + _entry(2, "消費者に売る（BtoC）", "リフォーム・工務店、不動産、お店など", ["検索・地図・広告で見つけてもらう", "LINEで相談を受ける", "見積もり後の連絡を続ける"]) + '</div>'
    + _foot("どちらの入り口でも、「現場に入る・一緒につくる・社内に渡す」という進め方は同じです。"))

DIAG["ai-nagare"] = _dg("ai-nagare", "くり返しの作業をAIで減らし、人は確かめて決める",
    '<div class="mc-compareflow"><div class="mc-flowlabel">今</div><div class="mc-row">'
    + _box("書き写す") + AR + _box("確かめる") + AR + _box("まとめる") + AR + _box("送る") + '</div>'
    + '<div class="mc-flowlabel mc-accent">AIを入れたあと</div><div class="mc-row">'
    + _box("AIが下書きまでつくる", "書き写し・集計・資料や議事録の下書き", "mc-process-auto") + AR
    + _box("人が確かめて決める", "最後の確認と、いつもとちがう件の対応", "mc-accent") + '</div></div>'
    + _foot("空いた時間を、営業や提案に使えるようになります。"),
    "※仕事の流れの考え方を示す図です。減らせる時間は業務によって変わります。")

# SEOページ：AI検索への対策（AIO・AEO・LLMO）。資料 ai-search-guide と同じ整理（2026-12-25）
DIAG["seo-ai-words"] = _dg("seo-ai-words", "よく聞く3つの言葉は、ねらう場所が少しずつ違う",
    '<div class="mc-missing">'
    + _box("SEO（検索エンジン最適化）", "Googleなどの検索結果で、上位に出る")
    + _box("AIO（AI検索の最適化）", "「AI による概要」「AI モード」やChatGPTの検索で、自社の情報が使われ、紹介される", "mc-accent")
    + _box("AEO（回答エンジン最適化）", "「〜とは？」「いくら？」といった質問への答えとして、引用される")
    + _box("LLMO（大規模言語モデル最適化）", "ChatGPTなどのAIに、会社名・サービス・強みを正しく知ってもらう") + '</div>'
    + _foot("呼び方や範囲は、会社や記事によって少しずつ違います。GEOはAIOとほぼ同じ意味で使われます。"))
DIAG["seo-ai-base"] = _dg("seo-ai-base", "どれも、SEOの土台の上に乗っている",
    '<div class="mc-funnel">'
    + '<div class="mc-funnel-shape">LLMO</div><div class="mc-funnel-text"><div class="mc-h3">会社の情報をそろえる</div><p>会社名・サービス名・所在地・強みを、どこでも同じ書き方にする</p></div>'
    + '<div class="mc-funnel-shape mc-f2">AEO</div><div class="mc-funnel-text"><div class="mc-h3">質問に答える形で書く</div><p>質問の見出しと短い答え、よくある質問、比較表</p></div>'
    + '<div class="mc-funnel-shape mc-f3">AIO</div><div class="mc-funnel-text"><div class="mc-h3">自社にしかない事実を入れる</div><p>自社の数字・事例・お客さまの声</p></div>'
    + '<div class="mc-foundation"><strong>BASE｜SEO</strong><p>検索に正しく登録され、読みやすいページであること。ここが崩れると、上の3つは効きません</p></div></div>',
    "※Googleは、AIの機能に表示されるために特別な最適化は要らず、SEOの基本がそのまま土台になるとしています（Google 検索セントラル「AI 機能とウェブサイト」）。")
