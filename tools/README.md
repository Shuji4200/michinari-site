# HPの更新手順（お知らせ・SEO）

お知らせのページ、事業者情報、プライバシーポリシー、sitemap.xml、トップの構造化データは
`tools/build_site.py` がまとめて作ります。**生成されたHTMLは直接編集しないでください。**
元データ（`content/`）を直して、スクリプトを実行します。

## お知らせを1件追加する

1. `content/news.json` の配列に1件追加します（並び順は気にしなくて大丈夫です。日付の新しい順に並べ直されます）。

```json
{
  "id": "consult-2027-01",
  "slug": "2027-01-15-consult",
  "date": "2027-01-15",
  "updated": "2027-01-15",
  "ja": {
    "cat": "お知らせ",
    "title": "経営者向け「Web集客・採用の無料個別相談会」を実施します",
    "description": "検索結果やSNSで表示される説明文（80〜120文字）。",
    "thumb": {"img": "images/news-consult.webp"},
    "body": [
      ["p", "本文の段落"],
      ["h", "見出し"],
      ["ul", ["箇条書き1", "箇条書き2"]],
      ["memo", "補足（グレーの枠）"],
      ["img", ["/images/図.webp", "画像の説明", 1560, 820]]
    ]
  },
  "en": {
    "cat": "News",
    "title": "Free one-on-one consultations for business owners",
    "description": "English description.",
    "thumb": {"img": "images/news-consult.webp"},
    "body": [["p", "English body"]]
  }
}
```

- `slug` は URL になります（`/news/2027-01-15-consult/`）。**公開後は変えない**でください。
- `cat` は「お知らせ」「レポート」「代表コラム」「実績紹介」のどれか（英語は News / Report / Founder’s Column）。
- 英語版がないときは `"en": {}` にすると、英語ページは作られません。
- サムネイル画像は `images/` に置き、`thumb.img` に書きます。ロゴのような正方形の画像は `"square": true` を付けます。
- 記事を直したら `updated` を直した日に変えます（sitemap の lastmod になります）。

2. リポジトリのルートで実行します。

```
python3 tools/build_site.py
```

`news/<slug>/`、`en/news/<slug>/`、`news/`（一覧）、`images/og/`（SNS用画像）、`sitemap.xml`、
トップの NEWS 配列が更新されます。

3. 公開前に GA4 のチェック（`claude/hp-ga4-rules.md` の5項目）を確認してから main に反映します。

## 会社・代表の情報を変える

`content/site.json` を編集して、同じく `python3 tools/build_site.py` を実行します。

- `sameAs`：構造化データに入れるSNS・外部ページのURL（Wantedly・LinkedIn・YouTube・PR TIMES など）
- `org.foundingDate`（例 `2025-11`）、`org.address_ja` / `address_en`、`org.email`：入れると事業者情報・プライバシーポリシー・構造化データに反映されます
- `verification.google` / `verification.bing`：Search Console・Bing の所有権確認コード（`content="…"` の中身だけ）。入れるとトップの `<head>` に確認用の meta タグが出ます
- `updated`：トップ・事業者情報などの sitemap の lastmod

## 生成されるもの（直接編集しない）

- `news/`、`en/news/`、`about/`、`en/about/`、`privacy/`
- `assets/site.css`、`assets/site-en.css`（`index.html` / `en/index.html` の `<style>` の写し。トップの見た目を変えたら再実行で追従）
- `images/og/`
- `sitemap.xml`
- `index.html` / `en/index.html` の `NEWS:BEGIN〜END` と `SEO:HEAD:BEGIN〜END` の間

プライバシーポリシーの文面は `tools/build_site.py` の `build_privacy()` にあります。

## 海外企業向けサイト（/japan/）

文章は `tools/japan/build.py`、見た目は `japan/style.css` を直し、`python3 tools/japan/build.py` で作り直します。`japan/*.html` は直接編集しません。更新日は `content/site.json` の `japan_updated`、サイトマップは `python3 tools/build_site.py` で更新されます。

## HPを止めないための仕組み

- **公開前の点検**（`.github/workflows/site-check.yml` → `tools/check_site.py`）：プルリクエストと main への反映のたびに、独自ドメインの設定（`CNAME`）・主要ページの有無・途中切れ・サイト内のリンク切れを調べます。赤いときは main に入れないでください。手元では `python3 tools/check_site.py`。
- **HPの見張り**（`.github/workflows/uptime.yml` → `tools/uptime_check.py`）：毎週月曜の朝に外からHPを開き、だめなら Issue「【自動】HPが開けません」を立てて知らせます。直ると自動で閉じます。知らせの練習は Actions →「HPの見張り」→ Run workflow で `test_alert` にチェック。
- **更新が原因で崩れたとき**：直前のプルリクエストの Revert ボタンで元に戻すと、数分で前の状態に戻ります。
- 公開（main への反映）は1時間に10回までが目安です（GitHub Pages の上限の目安）。細かい直しはまとめて反映します。
