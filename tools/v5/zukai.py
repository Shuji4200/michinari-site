# -*- coding: utf-8 -*-
"""コラムに入れるコンサル型の図解（図1・図2…）。

使い方: python3 tools/v5/zukai.py
  content/columns/<slug>.html の中の <!--zk:...--> ～ <!--/zk--> を作り直す（何度動かしても同じ結果）。
数字は、その記事の本文にある数字（出どころは本文に記載）だけを使う。
"""
import os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def _fig(title, body, note=""):
    n = f'<p class="zk-note">{note}</p>' if note else ""
    return f'<figure class="zk"><figcaption class="zk-t">{title}</figcaption>{body}{n}</figure>'


def matrix(title, y, x, cells, hl=None, note=""):
    """y=(上, 下, 軸名) x=(左, 右, 軸名) cells=[左上, 右上, 左下, 右下]=(見出し, 説明)"""
    q = [f'<div class="q{" hl" if i == hl else ""}"><b>{a}</b><span>{b}</span></div>' for i, (a, b) in enumerate(cells)]
    body = (f'<div class="zk-mx" role="table"><div class="ax c">{y[2]}＼{x[2]}</div><div class="xh">{x[0]}</div><div class="xh">{x[1]}</div>'
            f'<div class="yh">{y[0]}</div>{q[0]}{q[1]}<div class="yh">{y[1]}</div>{q[2]}{q[3]}</div>')
    return _fig(title, body, note)


def tree(title, root, branches, hl=None, note=""):
    lis = "".join(f'<li{" class=hl" if i == hl else ""}><div class="nd">{a}</div><div class="lf">{b}</div></li>' for i, (a, b) in enumerate(branches))
    return _fig(title, f'<div class="zk-tree"><div class="root">{root}</div><ul class="br">{lis}</ul></div>', note)


def triad(title, center, nodes, hl=None, note=""):
    """nodes=[(名前, 説明)]×3。説明は図の下に並べる。"""
    ns = "".join(f'<div class="n n{i+1}{" hl" if i == hl else ""}"><small>0{i+1}</small>{a}</div>' for i, (a, _) in enumerate(nodes))
    lg = "".join(f'<li><b>0{i+1} {re.sub("<br>", "", a)}</b><span>{b}</span></li>' for i, (a, b) in enumerate(nodes))
    return _fig(title, f'<div class="zk-tri"><div class="ring"></div><div class="c">{center}</div>{ns}</div><ul class="zk-legend">{lg}</ul>', note)


def compare(title, left, right, mid="⇔", hl=None, note=""):
    def side(i, h, items):
        return f'<div class="s{" hl" if i == hl else ""}"><h4>{h}</h4><ul>' + "".join(f"<li>{t}</li>" for t in items) + "</ul></div>"
    return _fig(title, f'<div class="zk-cmp">{side(0, *left)}<div class="mid">{mid}</div>{side(1, *right)}</div>', note)


def equation(title, terms, ops, note=""):
    """terms=[(見出し, 小さい説明, 種類 ''|'hl'|'ans')] ops=['×','＝',...]"""
    out = []
    for i, (a, b, k) in enumerate(terms):
        out.append(f'<div class="t {k}"><b>{a}</b>{f"<small>{b}</small>" if b else ""}</div>')
        if i < len(ops):
            out.append(f'<span class="op">{ops[i]}</span>')
    return _fig(title, f'<div class="zk-eq">{"".join(out)}</div>', note)


def stairs(title, steps, hl=None, note=""):
    lis = "".join(f'<li style="--i:{i}"{" class=hl" if i == hl else ""}><small>STEP {i+1}</small><b>{a}</b><span>{b}</span></li>' for i, (a, b) in enumerate(steps))
    return _fig(title, f'<ol class="zk-st" style="--n:{len(steps)}">{lis}</ol>', note)


def process(title, steps, hl=None, note=""):
    lis = "".join(f'<li{" class=hl" if i == hl else ""}><div class="k"><small>{s}</small>{a}</div><div class="v">{b}</div></li>' for i, (s, a, b) in enumerate(steps))
    return _fig(title, f'<ol class="zk-pr">{lis}</ol>', note)


def bars(title, rows, hl=0, note=""):
    mx = max(v for _, v in rows)
    lis = "".join(f'<li{" class=hl" if i == hl else ""}><span>{a}</span><div class="tr" style="--w:{v / mx * 82:.1f}%"><i></i><em>{v}%</em></div></li>' for i, (a, v) in enumerate(rows))
    return _fig(title, f'<ul class="zk-bar">{lis}</ul>', note)


# ---- 記事ごとの図（h2の見出しの一部, 入れる位置 'top'=最初の段落のあと | 'end'=節の最後, 図） ----
Z = {}

Z["external-cmo"] = [
    ("マーケ顧問・広告代理店・社員採用の違い", "top", matrix(
        "4つの選択肢は「決めるか、手を動かすか」と「社外か、社内か」で分かれる",
        ("全体を決める", "一部を手伝う", "持つ範囲"), ("社外に頼む", "社内に置く", "人の置き場所"),
        [("外部CMO", "戦略づくりから進行管理まで。引き継ぎまで頼めば、やり方が社内に残る"),
         ("社員を採用", "戦略から実行まで。残るが、退職すると抜ける。始めるまで数か月"),
         ("マーケ顧問・広告代理店", "顧問は助言が中心、代理店は広告の運用が中心。全体の責任は持たないことが多い"),
         ("社内の担当者（兼任）", "目の前の作業に追われ、全体の順番を決める人がいない状態になりやすい")],
        hl=0, note="下の表の内容を2つの軸で並べ直したもの。「社内の担当者（兼任）」は、冒頭の「こんな状態」を表しています。")),
]

Z["web-ad-types"] = [
    ("大きく3つに分けられます", "end", tree(
        "Web広告は「会える人」で3つに分けると選びやすい", "Web広告",
        [("検索広告", "今まさに調べている人に会える。問い合わせ・購入に向く（Google広告、Yahoo!広告）"),
         ("SNS広告", "まだ探していないが、興味がありそうな人に会える。知ってもらうのに向く"),
         ("動画広告", "動画を見ている人に会える。商品やサービスの良さを伝えるのに向く")], hl=0)),
    ("BtoBとBtoCでの選び方の目安", "top", matrix(
        "「だれに売るか」と「いま探しているか」で、使う広告が決まる",
        ("いま探している", "まだ探していない", "お客さまの状態"), ("BtoC（個人）", "BtoB（会社）", "相手"),
        [("検索広告・Googleマップ・LINE", "今すぐ必要な人が検索で探している"),
         ("検索広告＋比較の記事・資料", "決める人が複数いて時間がかかるので、比べる材料もそろえる"),
         ("Instagram・TikTok・YouTube・X", "まず知ってもらい、興味を持ってもらう"),
         ("LinkedIn・Facebook・note・プレスリリース", "情報を集めている人に、会社の考え方を届ける")],
        hl=1, note="本文の「選び方の目安」を2×2に並べたもの。")),
]

Z["sns-marketing"] = [
    ("会社に合うSNSの選び方", "end", matrix(
        "SNSは「だれに」と「何を任せるか」で選ぶ",
        ("BtoC（個人）", "BtoB（会社）", "相手"), ("知ってもらう", "関係を続ける", "SNSに任せる役割"),
        [("Instagram・TikTok・X", "若い世代に知ってもらう、話題をつくる"),
         ("LINE", "すでにお客さまになった人との関係づくり"),
         ("LinkedIn・Facebook", "経営者や担当者とつながる"),
         ("LINE・メール・資料", "問い合わせのあとも、比べる材料を届け続ける")],
        hl=None, note="本文の目安を2×2に並べたもの。右下は、SNSだけで完結させずホームページや公式LINEと組み合わせる、という本文の考え方を表しています。")),
    ("よくある失敗", "top", stairs(
        "SNSは3つの順番で決めると続けやすい",
        [("相手を決める", "年代と、BtoBかBtoCか"), ("役割を決める", "知ってもらうのか、関係を続けるのか"), ("量を決める", "最初は1〜2つのSNSにしぼる")], hl=2)),
]

Z["reform-followup"] = [
    ("見積もり：3つの不安に先に答える", "top", bars(
        "会社選びで不安に思うこと（本文の調査より）",
        [("費用がかかること", 39.3), ("施工が適正に行われるか", 31.4), ("見積もりの相場や適正価格がわからない", 30.5)], hl=0,
        note="出どころは本文に記載の調査。見積もりに添える1枚で、この3つに先に答えます。")),
    ("毎月見る数字は4つ", "end", tree(
        "見送りの理由ごとに、直す場所がちがう", "見送りの<br>理由",
        [("ほかの会社に決めた", "最初の返信までの時間と、見積もりまでの日数を見る"),
         ("金額", "値下げの前に、A案とB案の出し方と、内訳の見せ方を見直す"),
         ("時期", "いつなら進めるかを聞き、その月に連絡する約束をする"),
         ("内容", "現地調査で聞いた要望と、見積もりの内容がずれていないかを見る")], hl=1,
        note="「時期」「内容」の見方は、本文の考え方からMICHINARIが補ったものです。")),
]

Z["construction-direct-orders"] = [
    ("手順2：施工実績を、発注する側の言葉で書く", "top", compare(
        "施工実績は「工事名」ではなく「発注する側の困りごと」で書く",
        ("よくある書き方", ["〇〇ビル改修工事　2025年", "写真だけが並んでいる", "どう進めたかが分からない"]),
        ("発注する側に伝わる書き方", ["〇〇を止めずに、〇日で〇〇を直した工事", "困っていたこと・気をつけたこと", "工事の前・途中・あとの写真と、担当者のひと言"]),
        mid="→", hl=1)),
    ("3か月の進め方", "top", stairs(
        "直接の受注は4つの手順で増やす",
        [("受けたい工事を1つ決める", "得意で、利益の出る工事にしぼる"), ("施工実績を書く", "最初は3件で十分"),
         ("依頼の受け方を整える", "フォームの項目は6つまで"), ("知っている会社に声をかける", "すでに取引のある会社から")], hl=3)),
]

Z["staffing-application-response"] = [
    ("まず、応募から就業までの数を並べる", "top", equation(
        "就業の数は、5つの段階のかけ算で決まる",
        [("応募", "", ""), ("連絡がついた", "最初の連絡の早さ", "hl"), ("登録の予約", "候補日をその場で", ""), ("登録", "前日の連絡", ""), ("紹介", "当日に候補を", ""), ("就業", "", "ans")],
        ["→", "→", "→", "→", "→"], note="いちばん減っている段階から直します。応募を増やす前に、途中で減っていないかを見ます。")),
    ("守ること", "top", compare(
        "連絡は「だれがやるか」を決めておく",
        ("気づいた人がやる", ["面談や訪問が重なると抜ける", "連絡したかどうかが分からない", "夜や休日の応募が翌日に埋もれる"]),
        ("時間帯ごとに1人決める", ["抜けがなくなる", "だれが連絡したか記録が残る", "夜・休日は自動の返信で、いつ連絡するかを伝える"]),
        mid="→", hl=1)),
]

Z["video-production-orders"] = [
    ("受注を3つに分けて見る", "end", tree(
        "受注の入り方は3つ。まず真ん中から始める", "去年の<br>売上",
        [("代理店や制作会社から", "取引先が1社にかたよっていないかを見る"),
         ("以前のお客さまから", "納品のあとに連絡する日を決める。営業の時間が少なくて済む"),
         ("新しいお客さまから直接", "実績の見せ方と、最初の返信を直す")], hl=1)),
    ("納品のあとの動き方", "end", triad(
        "納品から2か月後に聞く3つのこと", "次の提案<br>の材料",
        [("どこで<br>使ったか", "ホームページ、商談、展示会、採用、SNS"),
         ("相手の<br>反応", "使ってみて、見た人の反応はどうだったか"),
         ("使えなかった<br>場面", "使えなかった場面と、その理由")], hl=2)),
]

Z["factory-inquiry"] = [
    ("検索から見積もりまでの4つの場面", "end", process(
        "止まっている場面で、直す所が決まる",
        [("場面1", "探す", "ホームページを見た人が少ない → 得意な加工を1文にし、検索で見つかるようにする"),
         ("場面2", "確かめる", "見られているのに連絡がない → 加工事例を載せる"),
         ("場面3", "図面を送る", "図面は届くのに決まらない → 届いた日に返事をする"),
         ("場面4", "比べる", "比べられて決まらない → 決まらなかった理由を分けて見直す")], hl=1)),
    ("AIに任せられる仕事と、入れてはいけない情報", "end", compare(
        "AIに任せるのは「下書き」まで。判断は人がする",
        ("AIがすること", ["現場で話した内容を、加工事例の文章にする", "足りない情報を聞く返信の下書き", "決まらなかった理由を種類ごとに分ける"]),
        ("人がすること", ["寸法・精度の確認と、公開の許可", "受けるかどうか、金額、納期の判断", "値段や工程の見直し"]),
        mid="＋", note="取引先の図面・部品名・単価は、契約と使うAIの設定を確かめてから入れます。")),
]

Z["ryokan-direct-booking"] = [
    ("公式サイトで予約する人の理由", "end", bars(
        "宿の公式サイトで予約する理由（本文の調査より、上位4つ）",
        [("公式がいちばん安い", 43.8), ("公式限定の特典が魅力的", 38.4), ("空き状況や情報が正確", 31.5), ("直接要望を伝えやすい", 27.4)], hl=1,
        note="出どころは本文に記載の調査。値下げをしなくても、特典・正確さ・要望の伝えやすさは用意できます。")),
    ("手順1：公式で予約する理由を1つ決める", "top", stairs(
        "直接予約は4つの手順で増やす",
        [("理由を1つ決める", "公式で予約する理由"), ("迷う所をなくす", "スマホで5つを点検"), ("地図と検索を整える", "Googleの地図と検索"), ("次の理由を届ける", "泊まった方に")], hl=0)),
]

Z["vacant-house-consultation"] = [
    ("手順2：最初の返信で、聞くことを絞る", "top", compare(
        "最初の返信は「答えられる4つ」だけを聞く",
        ("止まりやすい返信", ["登記の書類を求める", "間取り図を求める", "売るかどうかを先に聞く"]),
        ("続きやすい返信", ["家のある場所（町名まで）", "最後に人が住んでいた時期", "いま気になっていること", "ご家族で話し合いをされているか"]),
        mid="→", hl=1)),
    ("手順3：査定額の理由を1枚で伝える", "top", bars(
        "不動産会社を最後に選んだ決め手（本文の調査より）",
        [("担当者の人柄・誠実さ", 31.0), ("査定額の高さ", 16.0)], hl=0,
        note="出どころは本文に記載の調査。高い査定額より、理由の分かる説明が選ばれています。")),
]

Z["car-inspection-repeat"] = [
    ("車検を頼む店は、安心感で選ばれている", "end", bars(
        "車検で重視すること（本文の調査より）",
        [("安心感", 68.2), ("価格", 43.1), ("近所にあること", 37.0), ("代車がある", 29.8), ("車について相談できる", 22.7)], hl=0,
        note="出どころは本文に記載の調査。")),
    ("手順3：見積もりを3つに分けて見せる", "top", stairs(
        "見積もりは3つに分けると、すすめる理由が伝わる",
        [("次でよい", "今は問題がない。「半年後の点検で見ましょう」"), ("できれば今回", "次の車検までに傷む見込み"), ("いま必要", "直さないと車検に通らない、または危ない")], hl=2,
        note="「次でよい」は次の案内に書く内容にもなるので、名簿に残します。")),
]

Z["fdm-work-example"] = [
    ("FDMの一般的な進め方", "end", triad(
        "公開されている進め方に共通する3つのこと", "FDMの<br>進め方",
        [("仕事を<br>1つに絞る", "毎週くり返している仕事から、1つを選ぶ"),
         ("早く<br>実際に試す", "過去の記録や本番で、早い段階に使ってみる"),
         ("使えるまで<br>付き添う", "社内の人が使えるようになるまで教え、手順を渡す")], hl=2)),
    ("FDMがしないこと", "top", compare(
        "FDMがすること・しないこと",
        ("すること", ["時間のかかっている仕事を表にする", "連絡文とAIへの指示文をつくる", "使った結果を見て直す", "1ページの手順書にして渡す"]),
        ("しないこと", ["お客さまの代わりの電話や商談", "広告の配信や制作を続けて行うこと", "基幹システムやアプリの開発"]),
        mid="／", hl=0, note="しないことが必要なときは、別のプランや、いまの代理店・制作会社と分けて進めます。")),
]

Z["abm-pmf"] = [
    ("PMFとABMのちがい", "top", compare(
        "PMFは「続けて買われるか」、ABMは「どの会社に届けるか」",
        ("PMF", ["商品が、お客さまに必要とされ続けている状態", "問い：だれの、どの困りごとなら続けて買ってもらえるか", "見る数字：続いた割合、2回目の注文、紹介の数"]),
        ("ABM", ["取引したい会社を決めて、1社ずつ深く関わる進め方", "問い：どの会社に、だれを通じて、何を提案するか", "見る数字：狙った会社の返事、商談、契約の数"]),
        mid="⇔")),
    ("ABMが合わない会社", "end", matrix(
        "ABMが合うかは「相手の数」と「1回の金額」で見る",
        ("相手が会社", "相手が個人", "相手"), ("1回の金額が小さい", "1社と長く、大きく続く", "取引の大きさ"),
        [("会社相手の部分だけABM", "広く集めつつ、会社との取引だけ名前を決めて進める。例：リフォーム会社が管理会社・不動産会社との取引を増やす"),
         ("ABMが合いやすい", "契約までに何人もの人が関わる"),
         ("広く集めるほうが合う", "今すぐ必要な人が検索で探している（リフォーム、飲食店、宿、自動車整備など）"),
         ("紹介と継続で広げる", "個人でも金額が大きいときは、紹介と続けての取引を先に")],
        hl=1, note="左上と右下は、本文の考え方からMICHINARIが補ったものです。")),
]

Z["fdm-cost"] = [
    ("料金に差が出る4つの理由", "end", tree(
        "FDMの料金は4つの要素で決まる", "月額の<br>差",
        [("関わる時間", "月に数時間の相談か、週1日か、ほぼ常駐か"),
         ("つくるものの重さ", "返信のひな形づくりか、社内のシステムをつなぐ開発か"),
         ("入る人数", "1人で入るか、戦略と実装の2人で入るか"),
         ("引き継ぎの有無", "手順書づくりや社員への説明まで含むか")], hl=0)),
    ("比べ方：1時間あたりと、残るもので見る", "end", equation(
        "1時間あたりで比べたあと、「残るもの」で決める",
        [("月額", "税抜にそろえる", ""), ("月の時間", "訪問・作業・打ち合わせ", ""), ("1時間あたり", "例：25万円÷25時間＝1万円", "ans"), ("半年後に残るもの", "仕組みと手順書", "hl")],
        ["÷", "＝", "＋"], note="作業の代行は、頼むのをやめると止まります。「半年後に契約を終えたら、社内に何が残っていますか」と聞くと、ちがいがはっきりします。")),
]


def _insert(html, key, where, fig, tag):
    m = None
    for mm in re.finditer(r"<h2[^>]*>(.*?)</h2>", html, flags=re.S):
        if key in re.sub("<[^>]+>", "", mm.group(1)):
            m = mm
            break
    if not m:
        raise SystemExit(f"見出しが見つかりません: {key}")
    block = f"<!--zk:{tag}-->{fig}<!--/zk-->"
    start = m.end()
    nxt = re.search(r"<h2[ >]", html[start:])
    end = start + nxt.start() if nxt else len(html)
    if where == "top":
        p = html.find("</p>", start, end)
        pos = p + 4 if p != -1 else start
    else:
        sec = html[start:end]
        # 節の最後（記事中のボタンや注の前）に入れる
        pos = end
        cut = re.search(r'(<div class="mid-cta|<p class="mid-cta)', sec)
        if cut:
            pos = start + cut.start()
    return html[:pos] + block + html[pos:]


def main():
    n = 0
    for slug, items in Z.items():
        p = os.path.join(ROOT, "content", "columns", f"{slug}.html")
        h = open(p, encoding="utf-8").read()
        h = re.sub(r"<!--zk:[^>]*-->.*?<!--/zk-->", "", h, flags=re.S)
        for i, (key, where, fig) in enumerate(items):
            h = _insert(h, key, where, fig, f"{slug}-{i+1}")
            n += 1
        open(p, "w", encoding="utf-8").write(h)
    print(f"図解 {n} 枚を {len(Z)} 本のコラムに入れました")


if __name__ == "__main__":
    main()
