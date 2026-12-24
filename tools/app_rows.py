"""Build the approval app's data from posts/: thumbnails and previews, the files map for publishing
(new files plus null entries that remove old dates), and the db rows.

Usage: python3 -I tools/app_rows.py [--from YYYY-MM-DD] [--only DATE[,DATE...]] [--record]
Prints JSON {files: {published_path: source_or_null}, rows: [{id, ...}]}.
--record saves the published paths to app/published.json (run it after the Artifact publish succeeded).
Carousels are doc id <date>; reels are doc id <date>_reel.
"""
import json, pathlib, sys, datetime as dt
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
JST = dt.timezone(dt.timedelta(hours=9)); PUB = ROOT / "app/published.json"
MUSIC = {"silent_night": "きよしこの夜（オルゴール）", "jingle_bells": "ジングルベル（オルゴール）", "winter_emo": "オリジナル曲（オルゴール）",
         "piano_emo": "ピアノ（オリジナル）", "lofi_chill": "ローファイ（オリジナル）", "pop_bright": "ポップ（オリジナル）"}
STYLE = {"photo": "写真スタイル", "reelsmaker": "文字アニメ（IT Reelsmaker）", "animation": "手描きアニメ", "brandreel": "ブランド動画の型"}

def thumbs(folder, images):
    t = folder / "thumbs"; t.mkdir(exist_ok=True)
    for n in images:
        if not (t / n).exists():
            Image.open(folder / n).convert("RGB").resize((540, 675), Image.LANCZOS).save(t / n, quality=80)

def status(p): return "published" if p.get("published_id") else ("approved" if p.get("approved") else "pending")

def main():
    a = sys.argv[1:]; today = dt.datetime.now(JST).date()
    start = a[a.index("--from") + 1] if "--from" in a else (today - dt.timedelta(days=3)).isoformat()
    only = set(a[a.index("--only") + 1].split(",")) if "--only" in a else None
    published = set(json.loads(PUB.read_text())) if PUB.exists() else set()
    files, rows, keep = {}, [], set()
    for pj in sorted((ROOT / "posts").glob("*/post.json")) + sorted((ROOT / "posts").glob("*/reel/post.json")):
        p = json.loads(pj.read_text(encoding="utf-8")); folder = pj.parent
        reel = p.get("type") == "reel"; date = folder.parent.name if reel else folder.name
        if date < start: continue
        ver = int(p.get("version", 1)); row = {"id": f"{date}_reel" if reel else date, "date": date, "kind": "reel" if reel else "carousel",
               "title": p.get("title", ""), "caption": p["caption"], "status": status(p), "version": ver,
               "time": p["scheduled"][11:16], "permalink": p.get("permalink", "")}
        if reel:
            base = f"vid/{date}/v{ver}"; m = {f"{base}/reel.mp4": folder / "reel_preview.mp4", f"{base}/cover.jpg": folder / "reel_cover_small.jpg"}
            row.update(video=f"{base}/reel.mp4", poster=f"{base}/cover.jpg", images=[], music_label=STYLE.get(p.get("style"), "写真スタイル") + " ・ " + MUSIC.get(p.get("music"), "音楽つき"),
                       tiktok_caption=p.get("tiktok_caption", ""),
                       download=f"https://raw.githubusercontent.com/kajitatomoki/tamaki-insta-images/main/posts/{date}/reel/reel.mp4")
        else:
            thumbs(folder, p["images"]); m = {f"img/{date}/v{ver}/{n}": folder / "thumbs" / n for n in p["images"]}
            row["images"] = list(m)
        keep |= set(m)
        if only is None or date in only:
            for k, v in m.items():
                if k not in published: files[k] = str(v.relative_to(ROOT))
            rows.append(row)
    for k in sorted(published - keep):
        files[k] = None   # old dates and superseded versions
    print(json.dumps({"files": files, "rows": rows}, ensure_ascii=False))
    if "--record" in a:
        PUB.write_text(json.dumps(sorted((published | {k for k, v in files.items() if v}) - {k for k, v in files.items() if v is None}), indent=0))

if __name__ == "__main__":
    main()
