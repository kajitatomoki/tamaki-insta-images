# 自動運用の手順（Claude 用）

承認ページ：https://claude.ai/artifact/R8hFySwz19sxhvuERVsHWm
（データベースの `posts` コレクション。ドキュメントIDは日付 `YYYY-MM-DD`）

## 状態の決まり
- データベースの `status` が承認の正：`pending`（承認待ち）/ `approved`（承認済み）/ `discarded`（廃棄＝作り直し）/ `published`（投稿済み）
- リポジトリの `posts/<日付>/post.json` の `approved` は、データベースから同期して決める。
  `approved` を true にしてよいのは、DBが `approved` で、かつ `decidedVersion` が post.json の `version` と同じ（または decidedVersion が無い）ときだけ。
- 承認されていない投稿は、絶対に公開しない。

## 手順S：DB → リポジトリの同期（毎回最初にやる）
1. `git -C /home/user/tamaki-insta-images pull --ff-only`（無ければ clone）
2. ArtifactData `list`（collection `posts`, limit 100, out_dir をスクラッチパッドに）で全件取得
3. 各日付について post.json の `approved` を上の決まりで更新（published の日は触らない）。変更があればコミットして push

## 手順P：毎日20時の投稿（予約タスク 19:52 JST）
1. 手順S
2. `python3 -I tools/daily.py`（timeout 600000）。20:00まで待って、承認済みなら公開
3. `published:` が出たら、post.json の published_id / permalink をコミット・push し、
   DBの該当ドキュメントを `status: "published"`, `permalink` に update（if_version 付き）。ユーザーにURLを短く報告
4. NOT_APPROVED / NO_POST なら公開せず、その旨と、承認待ちが何件あるかを短く報告し、承認ページのURLを添える
5. エラーなら公開されていないことを確認して報告。再実行しない

## 手順G：毎朝の作成（予約タスク 09:21 JST）
1. 手順S
2. 対象：明日から7日後までの各日付（JST）。次のどちらかなら作る
   - `posts/<日付>/` が無い
   - DBが `discarded` で、`decidedVersion` が現在の version と同じ（作り直し。version を +1）
3. 作り方
   - `docs/brand.md`（口調・素材・色名・禁止事項）と `assets/catalog.json`（使える画像）に必ず従う
   - `posts/<日付>/spec.json` を書き、`python3 -I tools/render.py posts/<日付>` で画像を作る（スライドの型は tools/render.py の先頭に説明あり）
   - `post.json` を書く：title, scheduled（`<日付>T20:00:00+09:00`）, approved: false, version, images（render の出力名）, caption
   - キャプション：冒頭「指輪専門本舗『環』TAMAKIでございます。\n〜手の届く贅沢を〜」、12/24まではクリスマスまでの日数、
     最後に価格・小箱・購入導線・素材の一文、ハッシュタグは5個まで（Instagramの上限。超えると投稿できない。#環TAMAKI を必ず入れ、12/25まではクリスマス系を1〜2個）
   - 季節のフリー素材（Pixabay）を1投稿に1〜2枚使う：`python3 -I tools/pixabay.py search "クリスマス イルミネーション" --n 8` で候補を出し、
     プレビューを見て選び、`python3 -I tools/pixabay.py get <id>` で assets/stock/ に保存。スライドは `scene`（季節の写真＋一言）か
     `framed`（季節の写真をぼかした背景に、指輪の写真を額縁のように重ねる）を使う。
     人物（特に顔が分かるもの）、他社のブランド品・ロゴ、指輪やアクセサリーが写った写真は使わない。
     指輪を風景写真の中に合成して、実物がそこで撮られたように見せることはしない。
     PIXABAY_API_KEY が読めないときは、季節の素材なしで作り、報告でその旨を伝える。
   - 前後の日と同じ商品・同じ表紙画像が続かないようにする。廃棄された投稿の作り直しは、前の版と違う切り口・画像にする
   - 12/26以降は年末年始（自分へのご褒美、新年、成人式など）に切り替える
   - 作った画像を一度見て（一覧画像を作って Read）、文字の重なりや読みにくさがないか確認する
4. コミットして push。新しい投稿ごとに `python3 -I tools/publish.py posts/<日付> --dry-run` で Instagram 側の確認を通す
5. `python3 -I tools/app_rows.py` の出力で、承認ページを更新する
   - Artifact publish：file_path `/home/user/tamaki-insta-images/app/index.html`, url は上の承認ページ, root `/home/user/tamaki-insta-images`,
     files は出力の files（新しく作った日付の分だけでよい）
   - DB：作った/作り直した日付のドキュメントを set（既存は if_version 付き）。status は `pending`、decidedAt/decidedVersion は消す
6. ユーザーに短く報告：新しく作った日付と内容、承認待ちの件数、承認ページのURL
