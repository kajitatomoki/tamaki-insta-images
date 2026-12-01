"""つぶあん: one song per day, from plan to DistroKid sheet.

Usage:
  python3 -I tsubuan/tools/song.py new [YYYY-MM-DD]   create tsubuan/songs/<date>/song.json for that release date
                                                        (default: today JST + LEAD_DAYS). Title/lyrics are left for Claude to write.
  python3 -I tsubuan/tools/song.py sheet <folder>       write suno.txt (paste into Suno) and distrokid.md (upload checklist)
  python3 -I tsubuan/tools/song.py status               list every song and what is left to do

Status flow (song.json "status"):
  planned -> written (title+lyrics done, cover+sheet made) -> audio (Suno audio file added as audio.mp3/.wav)
          -> submitted (uploaded to DistroKid) -> released
"""
import datetime as dt, json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import season

ROOT = pathlib.Path(__file__).resolve().parents[1]
SONGS = ROOT / "songs"
JST = dt.timezone(dt.timedelta(hours=9))
LEAD_DAYS = 14          # release this many days after the song is made (time for DistroKid review + Spotify pitch)
ARTIST = "つぶあん"
ARTIST_EN = "Tsubuan"
SUNO_PROFILE = "https://suno.com/@tsubuantsubuan"

GENRE = {  # DistroKid primary / secondary genre for each sound in season.STYLES (pick the closest in DistroKid's menu)
    "lo-fi": ("Electronic", "Easy Listening"), "acoustic folk": ("Singer/Songwriter", "Folk"),
    "J-pop ballad": ("J-Pop", "Pop"), "city pop": ("J-Pop", "Pop"), "dreamy indie": ("Pop", "Alternative"),
    "Japanese traditional": ("World", "J-Pop"), "cinematic piano": ("New Age", "Easy Listening"),
}

def genre(style, events):
    g = next((v for k, v in GENRE.items() if style.startswith(k)), ("J-Pop", "Pop"))
    if any(e["name"] == "クリスマス" for e in events): g = ("Holiday", g[0])
    return g

def new(date=None):
    day = dt.date.fromisoformat(date) if date else dt.datetime.now(JST).date() + dt.timedelta(LEAD_DAYS)
    folder = SONGS / day.isoformat()
    if (folder / "song.json").exists():
        print(f"EXISTS: {folder}/song.json"); return folder
    th = season.info(day); g = genre(th["style"], th["events"])
    song = {"release_date": day.isoformat(), "artist": ARTIST, "artist_en": ARTIST_EN,
            "title": "", "title_en": "", "status": "planned",
            "theme": th, "style": th["style"], "instrumental": th["instrumental"],
            "lyrics": "", "concept": "",
            "genre": {"primary": g[0], "secondary": g[1]}, "language": "Japanese" if not th["instrumental"] else "Instrumental",
            "audio": "", "distrokid": {"submitted": "", "upc": "", "isrc": ""}, "links": {}}
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "song.json").write_text(json.dumps(song, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"NEW: {folder}/song.json")
    print(json.dumps(th, ensure_ascii=False, indent=2))
    return folder

def sheet(folder):
    folder = pathlib.Path(folder); s = json.loads((folder / "song.json").read_text(encoding="utf-8"))
    if not s["title"] or (not s["instrumental"] and not s["lyrics"]):
        sys.exit("title / lyrics are empty: write them in song.json first")
    if len(s["style"]) > 1000: sys.exit("style is longer than Suno's 1000-character limit")
    suno = ["【Suno に貼り付け】Create → Custom", "",
            "■ Title", s["title"], "",
            "■ Style of Music", s["style"], "",
            "■ Instrumental", "ON" if s["instrumental"] else "OFF", ""]
    if not s["instrumental"]: suno += ["■ Lyrics", s["lyrics"], ""]
    suno += ["生成された2曲のうち良い方をダウンロードして、", f"tsubuan/songs/{s['release_date']}/audio.mp3（WAVなら audio.wav）として追加してください。"]
    (folder / "suno.txt").write_text("\n".join(suno) + "\n", encoding="utf-8")
    ai_lyrics = "はい（歌詞はAI＝Claudeが作成）" if not s["instrumental"] else "該当なし（インスト）"
    dk = f"""# DistroKid 登録シート：{s['title']}（{s['release_date']} リリース）

DistroKid → Upload で、次のとおり入力します。

| 項目 | 入力する内容 |
|---|---|
| Number of songs | 1（シングル） |
| Artist / band name | {s['artist']}（英語表記を聞かれたら {s['artist_en']}） |
| Release date | {s['release_date']} |
| Record label | 空欄のまま（または「{s['artist']}」） |
| Primary genre | {s['genre']['primary']} |
| Secondary genre | {s['genre']['secondary']} |
| Language | {s['language']} |
| Cover art | cover.jpg（3000×3000） |
| Song title | {s['title']} |
| Title（英語表記を聞かれたら） | {s['title_en'] or '（なし）'} |
| Audio file | {s['audio'] or 'audio.wav / audio.mp3（Suno でダウンロードしたもの。可能なら WAV）'} |
| Explicit lyrics | いいえ |
| Instrumental | {'はい' if s['instrumental'] else 'いいえ'} |
| Songwriter（作詞作曲者） | ご本名（DistroKid の規定で本名が必要） |
| Cover song / Samples | いいえ（オリジナル） |

## AI の申告（DistroKid の AI disclosure 欄）
- AI-generated music（音楽）：はい（Suno Pro で生成）
- AI-generated audio / vocals（音声）：{'はい（ボーカルも Suno で生成）' if not s['instrumental'] else 'はい'}
- AI-generated lyrics（歌詞）：{ai_lyrics}

## 確認
- Suno は **Pro プランに加入中に生成した曲**であること（無料プランで作った曲は商用配信できません）
- 他の人の声をまねたもの、実在のアーティスト名を使ったものではないこと
- 登録が終わったら Claude に「{s['release_date']} 登録した」と伝えてください（status を submitted にします）

## 歌詞（DistroKid / Spotify の歌詞欄に貼る用）
{s['lyrics'] if not s['instrumental'] else '（インストのため歌詞なし）'}
"""
    (folder / "distrokid.md").write_text(dk, encoding="utf-8")
    print(folder / "suno.txt"); print(folder / "distrokid.md")

def status():
    rows = []
    for pj in sorted(SONGS.glob("*/song.json")):
        s = json.loads(pj.read_text(encoding="utf-8"))
        audio = next((p.name for p in pj.parent.glob("audio.*")), "")
        todo = {"planned": "Claude: タイトル・歌詞・ジャケット", "written": "あなた: Suno で生成 → audio を追加",
                "audio": "あなた: DistroKid に登録", "submitted": "配信待ち", "released": "-"}[s["status"]]
        if s["status"] == "written" and audio: todo = "Claude: status を audio に（音源あり）"
        rows.append(f"{s['release_date']}  {s['status']:<9}  {s['title'] or '(未定)'}  ← {todo}")
    print("\n".join(rows) or "no songs yet")

if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "status"
    if cmd == "new": new(sys.argv[2] if len(sys.argv) > 2 else None)
    elif cmd == "sheet": sheet(sys.argv[2])
    else: status()
