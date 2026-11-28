"""Build the approval app's data from posts/: thumbnails, the files map for publishing,
and the db rows. Prints JSON {files: {published_path: source_path}, rows: [...]}.

Usage: python3 -I tools/app_rows.py [--from YYYY-MM-DD]
"""
import json, pathlib, sys, datetime as dt
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
JST = dt.timezone(dt.timedelta(hours=9))

def thumbs(folder, images):
    t = folder / "thumbs"; t.mkdir(exist_ok=True)
    for n in images:
        if not (t / n).exists():
            Image.open(folder / n).convert("RGB").resize((540, 675), Image.LANCZOS).save(t / n, quality=80)

def main():
    a = sys.argv[1:]; start = a[a.index("--from") + 1] if "--from" in a else (dt.datetime.now(JST).date() - dt.timedelta(days=3)).isoformat()
    files, rows = {}, []
    for pj in sorted((ROOT / "posts").glob("*/post.json")):
        folder = pj.parent; date = folder.name
        if date < start: continue
        p = json.loads(pj.read_text(encoding="utf-8")); ver = int(p.get("version", 1))
        thumbs(folder, p["images"])
        imgs = []
        for n in p["images"]:
            pub = f"img/{date}/v{ver}/{n}"; files[pub] = str((folder / "thumbs" / n).relative_to(ROOT)); imgs.append(pub)
        status = "published" if p.get("published_id") else ("approved" if p.get("approved") else "pending")
        rows.append({"date": date, "title": p.get("title", ""), "caption": p["caption"], "images": imgs, "status": status,
                     "version": ver, "time": p["scheduled"][11:16], "permalink": p.get("permalink", "")})
    print(json.dumps({"files": files, "rows": rows}, ensure_ascii=False))

if __name__ == "__main__":
    main()
