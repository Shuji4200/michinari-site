# -*- coding: utf-8 -*-
"""コラムに入れるコンサル型の図解（図1・図2…）。文字は少なく、アイコン・○×・大きな数字・矢印で見せる。

使い方: python3 tools/v5/zukai.py
  content/columns/<slug>.html の中の <!--zk:...--> ～ <!--/zk--> を作り直す（何度動かしても同じ結果）。
数字は、その記事の本文にある数字（出どころは本文に記載）だけを使う。
アイコンは下の IC の名前で指定する（自作の線画。外部の素材は使わない）。
"""
import os, re

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

IC = {
    "search": '<circle cx="11" cy="11" r="7"/><path d="M20 20l-4-4"/>',
    "people": '<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20c0-3.6 2.9-6 6.5-6s6.5 2.4 6.5 6"/><circle cx="17" cy="9" r="2.5"/><path d="M16 14.2c3 .3 5.5 2.4 5.5 5.8"/>',
    "person": '<circle cx="12" cy="8" r="4"/><path d="M4 21c0-4.4 3.6-7 8-7s8 2.6 8 7"/>',
    "chat": '<path d="M4 5h16v11H9l-5 4z"/><path d="M8 10h8"/>',
    "doc": '<path d="M6 3h9l4 4v14H6z"/><path d="M14 3v5h5M9 13h7M9 17h5"/>',
    "chart": '<path d="M4 20V4M4 20h16"/><path d="M8 16v-4M12 16V8M16 16v-6"/>',
    "yen": '<path d="M6 4l6 8 6-8M12 12v9M7 13h10M7 17h10"/>',
    "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    "gear": '<circle cx="12" cy="12" r="3.5"/><path d="M12 2.5v3M12 18.5v3M2.5 12h3M18.5 12h3M5.3 5.3l2.1 2.1M16.6 16.6l2.1 2.1M5.3 18.7l2.1-2.1M16.6 7.4l2.1-2.1"/>',
    "check": '<path d="M4 12.5l5 5L20 6.5"/>',
    "flag": '<path d="M5 21V4M5 4h12l-2.5 4L17 12H5"/>',
    "building": '<path d="M4 21V4h10v17M14 9h6v12M2 21h20M7 8h4M7 12h4M7 16h4"/>',
    "house": '<path d="M3 11l9-7 9 7M5 9.5V20h14V9.5M10 20v-6h4v6"/>',
    "car": '<path d="M3 16v-4l2.5-5h13L21 12v4z"/><circle cx="7.5" cy="16.5" r="2"/><circle cx="16.5" cy="16.5" r="2"/>',
    "factory": '<path d="M3 21V10l6 4v-4l6 4V4h4v17zM2 21h20"/>',
    "video": '<rect x="3" y="6" width="13" height="12" rx="2"/><path d="M16 10.5l5-3v9l-5-3"/>',
    "phone": '<path d="M5 3h4l2 5-2.5 1.5a11 11 0 0 0 6 6L16 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 5a2 2 0 0 1 2-2z"/>',
    "star": '<path d="M12 3l2.7 5.6 6.1.9-4.4 4.3 1 6.1L12 17l-5.4 2.9 1-6.1L3.2 9.5l6.1-.9z"/>',
    "map": '<path d="M12 21s-7-6.2-7-11.5a7 7 0 0 1 14 0C19 14.8 12 21 12 21z"/><circle cx="12" cy="9.5" r="2.5"/>',
    "ai": '<path d="M12 3l1.8 5.2L19 10l-5.2 1.8L12 17l-1.8-5.2L5 10l5.2-1.8z"/><path d="M19 15l.8 2.2L22 18l-2.2.8L19 21l-.8-2.2L16 18l2.2-.8z"/>',
    "mail": '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3 7l9 6 9-6"/>',
    "calendar": '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4"/>',
    "target": '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1.5"/>',
    "mega": '<path d="M3 10v4h4l9 5V5L7 10z"/><path d="M19 9a4 4 0 0 1 0 6"/>',
    "cycle": '<path d="M20 12a8 8 0 0 1-14 5.3M4 12A8 8 0 0 1 18 6.7"/><path d="M18 2.5v4.5h-4.5M6 21.5V17h4.5"/>',
    "eye": '<path d="M2 12s3.6-7 10-7 10 7 10 7-3.6 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/>',
    "lock": '<rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/>',
    "bed": '<path d="M3 18V7M3 13h18v5M21 18v-5a3 3 0 0 0-3-3h-7v3"/><circle cx="7" cy="10.5" r="1.8"/>',
    "camera": '<rect x="3" y="7" width="18" height="13" rx="2"/><circle cx="12" cy="13.5" r="3.5"/><path d="M8 7l1.5-3h5L16 7"/>',
    "list": '<path d="M9 6h11M9 12h11M9 18h11M4 6h.01M4 12h.01M4 18h.01"/>',
    "heart": '<path d="M12 20s-8-4.7-8-10.5A4.5 4.5 0 0 1 12 7a4.5 4.5 0 0 1 8 2.5C20 15.3 12 20 12 20z"/>',
    "pen": '<path d="M4 20h4L19 9l-4-4L4 16z"/><path d="M13.5 6.5l4 4"/>',
    "hand": '<path d="M7 11V5.5a1.5 1.5 0 0 1 3 0V10M10 9V4a1.5 1.5 0 0 1 3 0v5M13 9V5a1.5 1.5 0 0 1 3 0v5M16 10V7.5a1.5 1.5 0 0 1 3 0V14a7 7 0 0 1-7 7h-1a6 6 0 0 1-5-2.7L3.5 14a1.5 1.5 0 0 1 2.5-1.6L7 14"/>',
    "box": '<path d="M3 7.5l9-4.5 9 4.5v9L12 21l-9-4.5z"/><path d="M3 7.5l9 4.5 9-4.5M12 12v9"/>',
}


def ic(name, cls=""):
    return f'<span class="ic{" " + cls if cls else ""}"><svg viewBox="0 0 24 24" aria-hidden="true">{IC[name]}</svg></span>'


_HIRA = "ぁ-ゖー"
_PART = r"(?:から|まで|より|ので|[のをにはがでとへもや])"
_NEXT = r"(?=[一-龥々ァ-ヴA-Za-z0-9０-９「（〇])"


def _phrase(text):
    """日本語の文節の切れ目に <wbr> を入れる（CSSの keep-all と組み合わせ、1〜2文字だけ次の行に落ちるのを防ぐ）。"""
    t = re.sub(r"([、。・：？！）」])(?=[^、。・：？！）」<])", r"\1<wbr>", text)
    t = re.sub(rf"(?<=[{_HIRA}一-龥々ァ-ヴ]){_PART}{_NEXT}", lambda m: m.group(0) + "<wbr>", t)
    t = re.sub(r"(?<=[一-龥々ァ-ヴ])([がをはに])(?=[ぁ-ゖ]{2,})", r"\1<wbr>", t)
    t = re.sub(r"(?<=[^\s<>])(?=[「（])", "<wbr>", t)
    return t


def _wbr(html):
    parts = re.split(r"(<[^>]+>)", html)
    return "".join(s if s.startswith("<") else _phrase(s) for s in parts)


def _fig(title, body, note=""):
    n = f'<p class="zk-note">{note}</p>' if note else ""
    return _wbr(f'<figure class="zk"><figcaption class="zk-t">{title}</figcaption>{body}{n}</figure>')


def matrix(title, y, x, cells, hl=None, note=""):
    """y=(上, 下, 軸名) x=(左, 右, 軸名) cells=[左上, 右上, 左下, 右下]=(アイコン, 見出し, ひとこと)"""
    q = []
    for i, (icn, a, b) in enumerate(cells):
        h = i == hl
        q.append(f'<div class="q{" hl" if h else ""}">{"<span class=badge>ここが近道</span>" if h else ""}{ic(icn, "hl" if h else "")}<b>{a}</b><span>{b}</span></div>')
    body = (f'<div class="zk-mx"><div class="ax">{y[2]}↓<br>{x[2]}→</div><div class="xh">{x[0]}</div><div class="xh">{x[1]}</div>'
            f'<div class="yh">{y[0]}</div>{q[0]}{q[1]}<div class="yh">{y[1]}</div>{q[2]}{q[3]}</div>')
    return _fig(title, body, note)


def tree(title, root, branches, hl=None, note=""):
    """root=(アイコン, 文字) branches=[(アイコン, 見出し, ひとこと)]"""
    lis = "".join(f'<li{" class=hl" if i == hl else ""}>{ic(c)}<div><b>{a}</b><span>{b}</span></div></li>' for i, (c, a, b) in enumerate(branches))
    return _fig(title, f'<div class="zk-tree"><div class="root">{ic(root[0])}<span>{root[1]}</span></div><ul class="br">{lis}</ul></div>', note)


def triad(title, center, nodes, hl=None, note=""):
    """nodes=[(アイコン, 名前, 説明)]×3"""
    ns = "".join(f'<div class="n n{i+1}{" hl" if i == hl else ""}">{ic(c, "hl" if i == hl else "")}{a}</div>' for i, (c, a, _) in enumerate(nodes))
    lg = "".join(f'<li><b>{re.sub("<br>", "", a)}</b>{b}</li>' for _, a, b in nodes)
    return _fig(title, f'<div class="zk-tri"><div class="ring"></div><div class="c">{center}</div>{ns}</div><ul class="zk-legend">{lg}</ul>', note)


def compare(title, left, right, mid="→", kind=("bad", "good"), note=""):
    """left/right=(アイコン, 見出し, [項目]) kind: bad=×(灰) good=○(赤) navy=○(紺)"""
    def side(k, c, h, items):
        mark = "×" if k == "bad" else "○"
        return (f'<div class="s {k}"><h4>{ic(c)}{h}</h4><ul>' + "".join(f"<li><i>{mark}</i><span>{t}</span></li>" for t in items) + "</ul></div>")
    return _fig(title, f'<div class="zk-cmp">{side(kind[0], *left)}<div class="mid">{mid}</div>{side(kind[1], *right)}</div>', note)


def equation(title, terms, ops, note=""):
    """terms=[(アイコン, 見出し, 小さい説明, 種類 ''|'hl'|'ans')]"""
    out = []
    for i, (c, a, b, k) in enumerate(terms):
        out.append(f'<div class="t {k}">{ic(c)}<b>{a}</b>{f"<small>{b}</small>" if b else ""}</div>')
        if i < len(ops):
            out.append(f'<span class="op">{ops[i]}</span>')
    return _fig(title, f'<div class="zk-eq">{"".join(out)}</div>', note)


def stairs(title, steps, note=""):
    """steps=[(見出し, ひとこと)]。いちばん上の段がゴール。"""
    n = len(steps)
    lis = "".join(f'<li style="--i:{i}"{" class=hl" if i == n - 1 else ""}>{"<span class=goal>GOAL</span>" if i == n - 1 else ""}<em>{i+1}</em><div><b>{a}</b><span>{b}</span></div></li>' for i, (a, b) in enumerate(steps))
    return _fig(title, f'<ol class="zk-st" style="--n:{n}">{lis}</ol>', note)


def process(title, steps, hl=None, note=""):
    """steps=[(見出し, 止まっている様子, 直すこと)]"""
    lis = "".join(f'<li{" class=hl" if i == hl else ""}><div class="k"><em>{i+1}</em>{a}</div><div class="v">{b}<b>→ {c}</b></div></li>' for i, (a, b, c) in enumerate(steps))
    return _fig(title, f'<ol class="zk-pr" style="--n:{len(steps)}">{lis}</ol>', note)


def bars(title, rows, hl=0, note=""):
    mx = max(v for _, v in rows)
    lis = "".join(f'<li{" class=hl" if i == hl else ""}><strong>{v}<small>%</small></strong><span>{a}</span><div class="tr" style="--w:{v / mx * 100:.1f}%"><i></i></div></li>' for i, (a, v) in enumerate(rows))
    return _fig(title, f'<ul class="zk-bar">{lis}</ul>', note)


# ---- 記事ごとの図（h2の見出しの一部, 入れる位置 'top'=最初の段落のあと | 'end'=節の最後, 図） ----
Z = {}

Z["external-cmo"] = [
    ("マーケ顧問・広告代理店・社員採用の違い", "top", matrix(
        "4つの選択肢は「どこまで持つか」と「社外か社内か」で分かれる",
        ("全体を決める", "一部を手伝う", "持つ範囲"), ("社外に頼む", "社内に置く", "人"),
        [("target", "外部CMO", "戦略から進行まで。やり方が社内に残る"),
         ("person", "社員を採用", "残るが、辞めると抜ける"),
         ("mega", "顧問・代理店", "助言や広告だけ"),
         ("clock", "兼任の担当者", "作業に追われ、順番を決める人がいない")],
        hl=0, note="下の表の内容を2つの軸で並べ直したもの。右下は冒頭の「こんな状態」を表しています。")),
]

Z["web-ad-types"] = [
    ("大きく3つに分けられます", "end", tree(
        "Web広告は「会える人」で3つに分ける", ("mega", "Web広告"),
        [("search", "検索広告", "いま調べている人 → 問い合わせ・購入"),
         ("heart", "SNS広告", "まだ探していない人 → 知ってもらう"),
         ("video", "動画広告", "動画を見ている人 → 良さを伝える")], hl=0)),
    ("BtoBとBtoCでの選び方の目安", "top", matrix(
        "「だれに」と「いま探しているか」で広告が決まる",
        ("いま探している", "まだ探していない", "状態"), ("個人（BtoC）", "会社（BtoB）", "相手"),
        [("search", "検索広告・地図・LINE", "今すぐ必要な人が検索している"),
         ("doc", "検索広告＋記事・資料", "決める人が多いので比べる材料も"),
         ("heart", "Instagram・TikTok・<span class=nw>YouTube・X</span>", "まず知ってもらう"),
         ("people", "LinkedIn・Facebook・note", "情報を集めている人に届ける")],
        hl=1, note="本文の「選び方の目安」を2×2に並べたもの。")),
]

Z["sns-marketing"] = [
    ("会社に合うSNSの選び方", "end", matrix(
        "SNSは「だれに」と「何を任せるか」で選ぶ",
        ("個人（BtoC）", "会社（BtoB）", "相手"), ("知ってもらう", "関係を続ける", "役割"),
        [("heart", "Instagram・TikTok・X", "若い世代に、話題をつくる"),
         ("chat", "LINE", "お客さまとの関係づくり"),
         ("people", "LinkedIn・Facebook", "経営者・担当者とつながる"),
         ("mail", "LINE・メール", "比べる材料を届け続ける")],
        note="本文の目安を2×2に並べたもの。右下は、SNSだけで完結させずホームページや公式LINEと組み合わせる、という本文の考え方を表しています。")),
    ("よくある失敗", "top", stairs(
        "SNSは3つの順番で決めると続く",
        [("相手を決める", "年代と、BtoBかBtoCか"), ("役割を決める", "知ってもらう？関係を続ける？"), ("量を決める", "最初は1〜2つにしぼる")])),
]

Z["reform-followup"] = [
    ("見積もり：3つの不安に先に答える", "top", bars(
        "会社選びで不安に思うこと（本文の調査より）",
        [("費用がかかること", 39.3), ("施工が適正に行われるか", 31.4), ("見積もりの相場が分からない", 30.5)], hl=0,
        note="出どころは本文に記載の調査。見積もりに添える1枚で、この3つに先に答えます。")),
    ("毎月見る数字は4つ", "end", tree(
        "見送りの理由ごとに、直す場所がちがう", ("list", "見送りの理由"),
        [("building", "ほかの会社に決めた", "返信と見積もりの早さを見る"),
         ("yen", "金額", "値下げの前に、A案・B案と内訳の見せ方"),
         ("calendar", "時期", "いつなら進めるかを聞き、その月に連絡"),
         ("doc", "内容", "要望と見積もりがずれていないか")], hl=1,
        note="「時期」「内容」の見方は、本文の考え方からMICHINARIが補ったものです。")),
]

Z["construction-direct-orders"] = [
    ("手順2：施工実績を、発注する側の言葉で書く", "top", compare(
        "施工実績は「工事名」ではなく「困りごと」で書く",
        ("camera", "よくある書き方", ["〇〇ビル改修工事 2025年", "写真だけ", "どう進めたか分からない"]),
        ("check", "伝わる書き方", ["〇〇を止めずに〇日で直した", "困っていたこと・気をつけたこと", "前・途中・あとの写真と、ひと言"]))),
    ("3か月の進め方", "top", stairs(
        "直接の受注は4つの手順で増やす",
        [("工事を1つ決める", "得意で利益の出る工事"), ("実績を書く", "最初は3件で十分"),
         ("受け方を整える", "フォームは6項目まで"), ("取引先に声をかける", "まずは知り合いの会社に")])),
]

Z["staffing-application-response"] = [
    ("まず、応募から就業までの数を並べる", "top", equation(
        "就業の数は、途中の段階で減っていく",
        [("mail", "応募", "", ""), ("phone", "連絡がついた", "最初の連絡の早さ", "hl"), ("calendar", "登録の予約", "候補日をその場で", ""),
         ("doc", "登録", "前日の連絡", ""), ("chat", "紹介", "当日に候補を", ""), ("check", "就業", "", "ans")],
        ["→", "→", "→", "→", "→"], note="いちばん減っている段階から直します。応募を増やす前に、途中で減っていないかを見ます。")),
    ("守ること", "top", compare(
        "連絡は「だれがやるか」を決めておく",
        ("people", "気づいた人がやる", ["面談や訪問が重なると抜ける", "連絡したか分からない", "夜・休日の応募が埋もれる"]),
        ("person", "時間帯ごとに1人", ["抜けがなくなる", "だれが連絡したか残る", "夜・休日は自動の返信で伝える"]))),
]

Z["video-production-orders"] = [
    ("受注を3つに分けて見る", "end", tree(
        "受注の入り方は3つ。まず真ん中から", ("chart", "去年の売上"),
        [("building", "代理店・制作会社から", "1社にかたよっていないか"),
         ("hand", "以前のお客さまから", "納品後に連絡する日を決める"),
         ("search", "新しいお客さまから直接", "実績の見せ方と最初の返信")], hl=1)),
    ("納品のあとの動き方", "end", triad(
        "納品から2か月後に聞く3つのこと", "次の提案<br>の材料",
        [("map", "どこで使ったか", "HP・商談・展示会・採用・SNS"),
         ("eye", "相手の反応", "見た人の反応はどうだったか"),
         ("lock", "困った場面", "使えなかった場面と、その理由")], hl=2)),
]

Z["factory-inquiry"] = [
    ("検索から見積もりまでの4つの場面", "end", process(
        "止まっている場面で、直す所が決まる",
        [("探す", "見に来る人が少ない", "得意な加工を1文に"),
         ("確かめる", "見られても連絡がない", "加工事例を載せる"),
         ("図面を送る", "届いても決まらない", "その日に返事をする"),
         ("比べる", "比べられて決まらない", "理由を分けて見直す")], hl=1)),
    ("AIに任せられる仕事と、入れてはいけない情報", "end", compare(
        "AIは「下書き」まで。判断は人がする",
        ("ai", "AIがすること", ["話した内容を加工事例の文にする", "足りない情報を聞く返信の下書き", "決まらなかった理由を分ける"]),
        ("person", "人がすること", ["寸法・精度の確認と公開の許可", "受けるか・金額・納期の判断", "値段や工程の見直し"]),
        mid="＋", kind=("navy", "good"), note="取引先の図面・部品名・単価は、契約と使うAIの設定を確かめてから入れます。")),
]

Z["ryokan-direct-booking"] = [
    ("公式サイトで予約する人の理由", "end", bars(
        "公式サイトで予約する理由（本文の調査より、上位4つ）",
        [("公式がいちばん安い", 43.8), ("公式限定の特典", 38.4), ("空き状況や情報が正確", 31.5), ("直接要望を伝えやすい", 27.4)], hl=1,
        note="出どころは本文に記載の調査。値下げをしなくても、特典・正確さ・要望の伝えやすさは用意できます。")),
    ("手順1：公式で予約する理由を1つ決める", "top", stairs(
        "直接予約は4つの手順で増やす",
        [("理由を1つ決める", "公式で予約する理由"), ("迷う所をなくす", "スマホで5つを点検"), ("地図と検索", "Googleを整える"), ("次の理由を届ける", "泊まった方に")])),
]

Z["vacant-house-consultation"] = [
    ("手順2：最初の返信で、聞くことを絞る", "top", compare(
        "最初の返信は「答えられる4つ」だけ聞く",
        ("doc", "止まりやすい返信", ["登記の書類をください", "間取り図をください", "売りますか？"]),
        ("chat", "続きやすい返信", ["家のある場所（町名まで）", "最後に住んでいた時期", "いま気になっていること", "家族で話し合っているか"]))),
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
        "見積もりは3つに分けると、理由が伝わる",
        [("次でよい", "今は問題なし"), ("できれば今回", "次の車検までに傷む"), ("いま必要", "車検に通らない・危ない")],
        note="「次でよい」は次の案内に書く内容にもなるので、名簿に残します。")),
]

Z["fdm-work-example"] = [
    ("FDMの一般的な進め方", "end", triad(
        "公開されている進め方に共通する3つ", "FDMの<br>進め方",
        [("target", "1つに絞る", "くり返している仕事を1つ選ぶ"),
         ("gear", "早く試す", "早い段階で実際に使う"),
         ("hand", "使えるまで付き添う", "社内で使えるまで教え、渡す")], hl=2)),
    ("FDMがしないこと", "top", compare(
        "FDMがすること・しないこと",
        ("check", "すること", ["仕事を表にする", "連絡文とAIの指示文をつくる", "使って直す", "手順書にして渡す"]),
        ("lock", "しないこと", ["代わりに電話・商談", "広告や制作を続けて行う", "システム・アプリの開発"]),
        mid="／", kind=("good", "bad"), note="しないことが必要なときは、別のプランや、いまの代理店・制作会社と分けて進めます。")),
]

Z["abm-pmf"] = [
    ("PMFとABMのちがい", "top", compare(
        "PMFは「続けて買われるか」、ABMは「どの会社に届けるか」",
        ("cycle", "PMF", ["続けて必要とされている状態", "見る数字：続いた割合・<span class=nw>2回目・紹介</span>"]),
        ("target", "ABM", ["会社を決めて1社ずつ深く関わる", "見る数字：返事・商談・契約"]),
        mid="⇔", kind=("navy", "navy"))),
    ("ABMが合わない会社", "end", matrix(
        "ABMが合うかは「相手」と「取引の大きさ」で見る",
        ("相手が会社", "相手が個人", "相手"), ("1回が小さい", "長く・大きく続く", "取引"),
        [("building", "会社との取引だけABM", "広く集めつつ、一部だけ名前を決める"),
         ("target", "ABMが合う", "契約までに何人も関わる"),
         ("search", "広く集める", "リフォーム・飲食・宿・整備など"),
         ("hand", "紹介と継続", "個人でも金額が大きいとき")],
        hl=1, note="左上と右下は、本文の考え方からMICHINARIが補ったものです。")),
]

Z["fdm-cost"] = [
    ("料金に差が出る4つの理由", "end", tree(
        "FDMの料金は4つで決まる", ("yen", "月額の差"),
        [("clock", "関わる時間", "月に数時間？週1日？常駐？"),
         ("gear", "つくるものの重さ", "ひな形か、システム開発か"),
         ("people", "入る人数", "1人か、2人か"),
         ("doc", "引き継ぎ", "手順書・説明まで含むか")], hl=0)),
    ("比べ方：1時間あたりと、残るもので見る", "end", equation(
        "1時間あたりで比べ、「残るもの」で決める",
        [("yen", "月額", "税抜で", ""), ("clock", "月の時間", "", ""), ("chart", "1時間あたり", "25万÷25時間＝1万円", "ans"), ("box", "残るもの", "仕組み・手順書", "hl")],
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
        pos = end
        cut = re.search(r'<div class="mid-cta', html[start:end])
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
