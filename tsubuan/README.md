# つぶあん — 季節の音楽を1日1曲

Suno（Pro）で作った曲を DistroKid で配信するための自動化。Suno：https://suno.com/@tsubuantsubuan

Suno にも DistroKid にも一般向けの公式 API が無いため（2026-12 時点）、**曲の企画・歌詞・ジャケット・登録シート・宣伝動画は自動**、
**Suno での生成ボタンと DistroKid への登録はオーナーが手で行う**分担にしている。
（非公式 API やボットでのログインは、Suno／DistroKid の規約違反・アカウント停止のおそれがあるので使わない）

## 1曲の流れ
| status | 誰が | やること |
|---|---|---|
| planned | Claude | `song.py new` で季節テーマ・サウンドを決める |
| written | Claude | タイトル・歌詞を書き、`cover.py` でジャケット、`song.py sheet` で suno.txt / distrokid.md を作る |
| （生成） | オーナー | suno.txt を Suno の Custom に貼って生成 → 良い方を `songs/<日付>/audio.wav`（または .mp3）として追加 |
| audio | Claude | 音源を確認し、`video.py` で宣伝用の縦動画 promo.mp4 を作る |
| submitted | オーナー | distrokid.md のとおり DistroKid に登録 → Claude に「登録した」と伝える |
| released | Claude | リリース日を過ぎたら released に。配信リンクが分かれば links に記録 |

リリース日は作成日の **14日後**（DistroKid の審査と Spotify への推薦申請の時間をとるため）。季節のテーマはリリース日に合わせる。

## ツール（tsubuan/tools/）
- `season.py <日付>` … 二十四節気・季節の行事・配色・モチーフ・Suno 用のサウンド（7種を日替わり、4日に1回はインスト、ボーカルは女声/男声を交互）
- `song.py new [日付]` / `song.py sheet <folder>` / `song.py status`
- `cover.py <folder>` … 3000×3000 のジャケット（DistroKid の規定：文字は曲名とアーティスト名だけ。URL・SNS名・価格は入れない）
- `video.py <folder> [--start 秒]` … 30秒の縦動画（ジャケット＋曲名＋波形）

## 手順T：毎日の曲作り（予約タスク：毎日 10:13 JST）
1. `git pull --ff-only`（ブランチ claude/quirky-heisenberg-idau7v）
2. `python3 -I tsubuan/tools/song.py status` で状況を見る。`songs/*/audio.*` が新しく入った曲は status を audio にし、`video.py` で promo.mp4 を作る
3. `python3 -I tsubuan/tools/song.py new`（今日+14日のリリース日）。すでにあれば何もしない
4. song.json の title / title_en / concept / lyrics を書いて status を written に（インストなら lyrics は空）
   - テーマは theme の節気・行事・imagery から。直近の曲とタイトル・言葉・切り口が重ならないようにする（過去の song.json を読む）
   - 歌詞はオリジナル。実在の曲の歌詞・フレーズの流用、実在のアーティスト名、他人の声のまねの指定はしない
   - Suno の構成タグ：[Intro] [Verse 1] [Pre-Chorus] [Chorus] [Verse 2] [Bridge] [Final Chorus] [Outro]。1曲 2〜3分を想定した長さ
   - style は season.py が決めたものを基本にし、曲の内容に合わせて少し足してよい（英語、1000字以内、アーティスト名は入れない）
5. `python3 -I tsubuan/tools/cover.py tsubuan/songs/<日付>` → cover_small.jpg を見て文字の重なりがないか確認
6. `python3 -I tsubuan/tools/song.py sheet tsubuan/songs/<日付>`
7. コミットして push
8. オーナーに短く報告：今日の曲（タイトル・リリース日・サウンド）、suno.txt の中身（そのまま Suno に貼れる形）、
   音源待ち・登録待ちの曲の数
