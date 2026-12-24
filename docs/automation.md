# 自動運用の手順（Claude 用）

承認ページ：https://claude.ai/artifact/R8hFySwz19sxhvuERVsHWm
（データベースの `posts` コレクション。カルーセルはドキュメントID `YYYY-MM-DD`、リールは `YYYY-MM-DD_reel`）
- カルーセル：`posts/<日付>/post.json`、毎日 19:50
- リール：`posts/<日付>/reel/post.json`（`type: "reel"`）、毎日 20:10

## 状態の決まり
- データベースの `status` が承認の正：`pending`（承認待ち）/ `approved`（承認済み）/ `discarded`（廃棄＝作り直し）/ `published`（投稿済み）
- リポジトリの `posts/<日付>/post.json` の `approved` は、データベースから同期して決める。
  `approved` を true にしてよいのは、DBが `approved` で、かつ `decidedVersion` が post.json の `version` と同じ（または decidedVersion が無い）ときだけ。
- 承認されていない投稿は、絶対に公開しない。

## 手順S：DB → リポジトリの同期（毎回最初にやる）
1. `git -C /home/user/tamaki-insta-images pull --ff-only`（無ければ clone）
2. ArtifactData `list`（collection `posts`, limit 100, out_dir をスクラッチパッドに）で全件取得
3. 各ドキュメントについて、対応する post.json（`_reel` は reel/post.json）の `approved` を上の決まりで更新（published は触らない）。変更があればコミットして push

## 手順P：カルーセル投稿（予約タスク：毎日 11:52 JST。投稿日（5日ごと）だけ 12:00 に公開）
1. 手順S
2. `python3 -I tools/daily.py --hour auto`（run_in_background、timeout 5400000）。自分の担当の1時間に予定がある日だけ、その時刻まで待って、承認済みなら公開。
   `NOT_THIS_HOUR` / `NOT_POST_DAY` のときは何もせず、ユーザーへの報告もしない（静かに終える）。2026-12-05 はオーナーの指示で投稿なし（NO_POST でも報告不要）
3. 投稿の直後に、publish.py が自動でストーリーズにも投稿する（カルーセルは story.jpg、リールは動画そのもの）。
   `STORY_ERROR` が出ても投稿自体は成功しているので、報告に書き添えるだけでよい。
   `published:` が出たら、post.json の published_id / permalink をコミット・push し、
   DBの該当ドキュメントを `status: "published"`, `permalink` に update（if_version 付き）。ユーザーにURLを短く報告
4. NOT_APPROVED / NO_POST なら公開せず、その旨と、承認待ちが何件あるかを短く報告し、承認ページのURLを添える
5. エラーなら公開されていないことを確認して報告。再実行しない

## 手順R：リール投稿（予約タスク：毎日 19:52 JST。投稿日（2日ごと）だけ 20:00 に公開）
手順Pと同じ。ただし 2 は `python3 -I tools/daily.py --kind reel --hour auto`、3 のDBドキュメントは `<日付>_reel`、post.json は reel/post.json。

## 手順G：毎朝の作成（予約タスク 09:21 JST）
1. 手順S
2. 対象：明日から7日後までのうち、投稿日だけ（`python3 -I tools/schedule.py days <明日> <7日後> carousel|reel`。カルーセルは5日ごと、リールは2日ごと）。次のどちらかなら作る
   - `posts/<日付>/` が無い
   - DBが `discarded` で、`decidedVersion` が現在の version と同じ（作り直し。version を +1）
3. 作り方
   - `docs/brand.md`（口調・素材・色名・禁止事項）と `assets/catalog.json`（使える画像）に必ず従う
   - `posts/<日付>/spec.json` を書き、`python3 -I tools/render.py posts/<日付>` で画像を作る（スライドの型は tools/render.py の先頭に説明あり）
   - `python3 -I tools/story.py posts/<日付>` でストーリーズ用の画像（story.jpg）も作る
   - `post.json` を書く：title, scheduled（`<日付>T<python3 -I tools/schedule.py <日付> carousel>:00+09:00`）, approved: false, version, images（render の出力名）, caption
   - 【12/24まで・オーナー指定 2026-12-01】クリスマスまでの日数を「一番最初に・強調して」出す（カルーセルもリールも。承認済みの投稿は作り直さない）
     - キャプションの1行目：「🎄クリスマスまで あと◯日🎄」（空行をはさんで、その下に冒頭のあいさつ）。tiktok_caption も1行目に同じ一文
     - カルーセル：表紙（cover）の上部に大きなカウントダウン枠（render.py の cover は countdown の既定が "big"。消さない）
     - リール：最初の画面に大きなカウントダウン枠。写真リール（tools/reel.py）は自動。reelsmaker・animation のリールは書き出し後に
       `python3 -I tools/countdown.py posts/<日付>/reel/reel.mp4`（最初の3秒に重ねる）。ナレーションありなら最初の一言も「クリスマスまで、あと◯日。」
   - キャプション：（1行目のカウントダウンの下に）「指輪専門本舗『環』TAMAKIでございます。\n〜手の届く贅沢を〜」、
     最後に価格・小箱・購入導線・素材の一文、ハッシュタグは5個まで（Instagramの上限。超えると投稿できない。#環TAMAKI を必ず入れ、12/25まではクリスマス系を1〜2個）
   - 季節のフリー素材（Pixabay）を1投稿に1〜2枚使う：`python3 -I tools/pixabay.py search "クリスマス イルミネーション" --n 8` で候補を出し、
     プレビューを見て選び、`python3 -I tools/pixabay.py get <id>` で assets/stock/ に保存。スライドは `scene`（季節の写真＋一言）か
     `framed`（季節の写真をぼかした背景に、指輪の写真を額縁のように重ねる）を使う。
     人物（特に顔が分かるもの）、他社のブランド品・ロゴ、指輪やアクセサリーが写った写真は使わない。
     指輪を風景写真の中に合成して、実物がそこで撮られたように見せることはしない。
     PIXABAY_API_KEY が読めないときは、季節の素材なしで作り、報告でその旨を伝える。
   - 週に2〜3本は、docs/brand.md の「学生の彼氏」ペルソナ向けの切り口にする（直近7日のうち何本あるか数えて調整）
   - 前後の日と同じ商品・同じ表紙画像が続かないようにする。廃棄された投稿の作り直しは、前の版と違う切り口・画像にする
   - 12/26以降は年末年始（自分へのご褒美、新年、成人式など）に切り替える
   - 作った画像を一度見て（一覧画像を作って Read）、文字の重なりや読みにくさがないか確認する
3b. リールも同じ範囲で作る（`posts/<日付>/reel/` が無い日、またはDBの `<日付>_reel` が discarded の日）
   - `reel.json` を書き（clips：季節の写真 `stock:<id>` と商品写真を交互に、各2.5〜3秒、合計10〜15秒。cta 付き）、
     `music` は6曲（silent_night, jingle_bells, winter_emo, piano_emo, lofi_chill, pop_bright）を直近7日で重ならないように回す。
     12/25まではクリスマス曲（silent_night, jingle_bells）を週2回まで入れる
   - 動画スタイルも回す（post.json の style）：
     photo（tools/reel.py：写真をゆっくりズーム）を週3〜4本、
     reelsmaker（IT Reelsmaker の scenes-only：文字が主役。edit/promo-<名前>/ に visual_plan を作り tools/promo.py <edit> <music> posts/<日付>/reel）を週2本、
     animation（animation-studio：手描き風アニメ。プラグインが使えるときだけ）を週1本まで
   - `python3 -I tools/reel.py posts/<日付>/reel/reel.json` で reel.mp4 / reel_cover.jpg / プレビューを作る
   - 【オーナー指定 2026-12-01】すべての新しいリールの冒頭に、叫び吹き出し「クリぼっちは見ないで！！」＋「ドンッ」の効果音（約1.3秒）を付ける。
     どのスタイルでも一番最後に `python3 -I tools/hook.py posts/<日付>/reel/reel.mp4`（countdown.py の後。カウントダウンは吹き出しの直後に出る）。
     12/26以降の文言はオーナーに確認する（それまでは既定の文言のまま）。承認済みのリールには付けない
     【オーナー指定 2026-12-22】12/26以降のリールには吹き出しを付けない（「年末ぼっちは見ないで！！」は不採用）。付け直すときはオーナーに確認する
   - `reel/post.json`：type "reel", title「リール：…」, scheduled `<日付>T<python3 -I tools/schedule.py <日付> reel>:00+09:00`, approved false, version, video "reel.mp4", cover "reel_cover.jpg", music, caption（ハッシュタグ5個まで）,
     tiktok_caption（TikTok用。1〜2行の短いフック＋絵文字1〜2個＋ハッシュタグ5個。「でございます」は使わず、学生にも届く話し言葉。#環TAMAKI を入れる）
   - 動画から数コマ切り出して（ffmpeg -ss）文字の重なりや文字化けがないか見る
4. コミットして push。新しい投稿ごとに `python3 -I tools/publish.py posts/<日付> --dry-run` で Instagram 側の確認を通す
5. `python3 -I tools/app_rows.py` の出力で、承認ページを更新する
   - Artifact publish：file_path `/home/user/tamaki-insta-images/app/index.html`, url は上の承認ページ, root `/home/user/tamaki-insta-images`,
     files は出力の files そのまま（null は古い日付・古い版の削除。overwrite_unread にその null のパスを並べる）。
     publish が成功したら `python3 -I tools/app_rows.py --record` を実行して app/published.json をコミット
   - （Artifact ツールが無いセッションでは claude-artifacts の publish_files を使う：slug c36e581d-9c75-4c94-b095-778ac9096dce、files は {as: 公開パス, path: 絶対パス}、null のパスは remove に並べる。DB は db_write（path は posts/<id>）)
   - DB：作った/作り直したドキュメント（カルーセルは日付、リールは `日付_reel`）を set（既存は if_version 付き）。status は `pending`、decidedAt/decidedVersion は消す
6. ユーザーに短く報告：新しく作った日付と内容、承認待ちの件数、承認ページのURL

## 動画スタイルの素材（外部リポジトリ、/home/user/ext/ に clone。無ければ git clone --depth 1 し直す）
- Lemo-Opuscar（https://github.com/lemomo-ai/lemo-opuscar）：約60種の映像スタイル（STYLE.md）とコードの見本。作った映像は商用OK・クレジット不要。
  ただし Markdown のガイド自体は CC BY-NC（ガイドの文章を投稿に転載しない）。Clawd（Anthropicのキャラ）や他社のロゴ・UIが出る見本は使わない
- MG Styles 15（https://github.com/Vincentwei1021/mg-styles-15）：15種のモーショングラフィックスのプロンプトとコード（MIT）
- ClaudeAnimationBase（https://github.com/JohnHeibel/ClaudeAnimationBase）：p5.js + p5.brush の手描き水彩アニメ（MIT）。
  見本のキャラは Clawd（Anthropicのキャラクター）なので、環の投稿では必ずオリジナルのキャラに差し替える。GPUが無いと書き出しが遅いので水彩の塗りは控えめに

## 毎日の投稿の組み合わせ（オーナーの方針、2026-12-01）
- カルーセルは、これまで投稿してきたものと同じ系統のまま変えない（黒地×金のデザイン、商品写真＋ときどき季節写真の scene / framed スライド、tools/render.py）。
  アニメ・ナレーション・新しい映像スタイルはカルーセルには使わない
- リールだけを工夫する：映像と音声の組み合わせを毎回ランダムに変える。直近7日で同じ組み合わせが続かないようにする。
- 映像の軸（どれかを選び、ときどき組み合わせる）
  - 写真あり：商品写真（tools/reel.py のゆっくりズーム）、オーナー写真やPixabayの季節写真を背景に
  - 文字アニメ：IT Reelsmaker（tools/promo.py）
  - 手描き系アニメ：animation-studio（anim/ の各プロジェクトを複製して作る。スタイル：水彩・ネオン・ジオラマ（flat）・80年代アニメ風・chalk・pixel など。
    スタイルの指示は Lemo-Opuscar / MG Styles 15 の STYLE を参考にする）
  - 組み合わせ例：アニメの途中で本物の商品写真のクローズアップに切り替える（anim/couple.js の closeUp）、ネオン看板の背景にオーナーの夜景写真
  - 人物は顔のないシルエット（anim/couple.js）。アニメ顔のキャラは使わない（オーナーが不自然と判断）
- 音声の軸
  - ナレーションあり／なし（あり：docs/brand.md の気に入った声。最後は「詳しくは、プロフィールを参照。」＋ ping.js のバッジ）
  - 音楽：tools/music.py の6曲、または animation-studio の合成曲（ジャンルパック lofi / edm / orchestral など）
  - 効果音：あり（ピコーンは控えめ：gain 0.14 程度）／なし
- 同じ映像の声違い（A/Fなど）を出すときは5日以上あける
- リールの書き出しは4本ずつ（CPU4コア）。止まったら out/.render.lock と .segments-* が残っていないか確認する

## 投稿ペース（2026-12-05 オーナー決定）
- カルーセルは5日ごと（2026-12-05起点：12/10, 12/15, 12/20, 12/25, 12/30 …）12:00、リールは2日ごと（12/7, 12/9, … 12/25, 12/27 …）20:00。tools/schedule.py が決める
- 予約タスクは毎日動くが、投稿日以外は daily.py が NOT_POST_DAY で静かに終わる
- 投稿内の「クリスマスまで あと◯日」は、実際の投稿日で数える。日付を動かしたら、キャプション・表紙（render.py は posts/<日付> から数える）・リールの countdown.py（--date）を必ず直す
- 12/5 の並べ替えで入らなかった投稿は posts/_hold/ に置いてある（水面・陽だまり・緑と赤のカルーセル、ネオン声Fのリール）。クリスマス向けなので、使うときは中身を見直す
- 手順Gの最後に `python3 -I tools/insights.py` を実行し、投稿から2日・7日後の反応を data/insights.csv に記録する（コミットする）。月に一度、リールの種類別などの傾向を報告する

## 他ブランドの投稿の型を取り入れる（2026-12-22 オーナー指示「既存の指輪ブランドの投稿を分析して真似て」）
他社の文章・写真・ロゴ・デザインはそのまま使わない。真似るのは「投稿の型」だけ。手順Gで作る新しい投稿はこの型から選ぶ。
- 柱を回す（1週間のリール3〜4本の目安）：見つけてもらう 2本、反応してもらう 1本、買ってもらう 1本
  - 見つけてもらう：「〇〇選」「〜な人に似合う指輪3選」などのリスト型リール（伸びやすい型）。1枚目で数字と対象をはっきり書く
  - 反応してもらう：「赤と紫、どっち派？コメントで教えて」などの二択・質問。キャプションの最後に1つだけ聞く
  - 買ってもらう：小箱を開ける瞬間（開封）、2,000円・小箱の色が選べること、購入はプロフィールから
- 手元のアップ：毎日のコーデに合わせた「つけている手」の寄り（minamo_hand / hidamari_hand / koigokoro_*_held など）。フィード全体の色味をそろえる（黒×金）
- 小箱を主役にした開封：箱のふたが開いて指輪が見える流れ（世界観をパッケージまで統一）
- 物語：買う人の気持ち（例：初めて彼女に贈る学生）を短く語るリールは、ふつうの投稿より見られやすい。人物は顔のないシルエットのまま
- お客様の投稿：#環TAMAKI を付けて投稿してもらうよう、ときどきキャプションで呼びかける。紹介するのは本人の許可があるものだけ。作り話の「お客様の声」は書かない
- 保存を促す：ギフトガイド・サイズの測り方などの「あとで見返す」投稿には「保存してね」を一言
- 書かないこと：金属アレルギー対応など、確かめていない効能。他社の名前
- 【2026-12-24 オーナー指示「既存の指輪ブランドの動画をまねて」】`python3 -I tools/brandreel.py posts/<日付>/reel/brand.json`。
  ジュエリーブランドでよく見る型を3つ用意（他社の映像・文章・音楽・デザインは使わない）：
  colorcut（色ごとに拍に合わせて切り替え→一覧で「あなたは何色？」）、macro（指輪の寄りにゆっくりズーム＋光が走る、短い英字）、
  pov（「POV：〜」の文字で語る物語）。post.json の style は "brandreel"
- 【2026-12-25 オーナー決定「続ける」】手順Gでリールを作るときは、colorcut / macro / pov の3つの型を順番に回して使う
  （直前のリールと同じ型を続けない。ほかの型（写真・文字アニメ・手描きアニメ）をはさんでもよい）。
  中身は毎回変える：colorcut は商品や小箱の色、macro は寄る商品と一言、pov は買う人の小さな物語（顔は出さない）。
