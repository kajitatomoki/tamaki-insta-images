"""Search and download free photos from Pixabay (Pixabay Content License: free commercial use, no attribution required).

Usage:
  python3 -I tools/pixabay.py search "クリスマス イルミネーション" [--n 10] [--orientation vertical|horizontal|all]
  python3 -I tools/pixabay.py get <id>         # downloads to assets/stock/<id>.jpg and records it in assets/stock/stock.json
Reads the API key from the PIXABAY_API_KEY environment variable. Never print the key.
Avoid photos whose tags suggest identifiable people (person, woman, man, girl, boy, people, child, face, portrait).
"""
import json, os, pathlib, sys, urllib.parse, urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
STOCK = ROOT / "assets/stock"; META = STOCK / "stock.json"
PEOPLE = {"person", "woman", "man", "girl", "boy", "people", "child", "children", "face", "portrait", "model", "lady", "couple", "family", "baby"}

def api(params):
    key = os.environ.get("PIXABAY_API_KEY")
    if not key: sys.exit("PIXABAY_API_KEY is not set in this session (it is read when the session starts).")
    q = urllib.parse.urlencode({"key": key, "image_type": "photo", "safesearch": "true", **params})
    req = urllib.request.Request(f"https://pixabay.com/api/?{q}", headers={"User-Agent": "Mozilla/5.0 (tamaki-insta)"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)

def search(query, n=10, orientation="vertical"):
    lang = "ja" if any(ord(c) > 127 for c in query) else "en"
    d = api({"q": query, "lang": lang, "orientation": orientation, "per_page": max(3, min(50, n * 2)), "min_width": 1080, "order": "popular"})
    out = []
    for h in d.get("hits", []):
        tags = {t.strip().lower() for t in h.get("tags", "").split(",")}
        if any(p in t for t in tags for p in PEOPLE) or "ai generated" in tags: continue
        out.append({"id": h["id"], "tags": h["tags"], "size": f'{h["imageWidth"]}x{h["imageHeight"]}', "preview": h["webformatURL"], "page": h["pageURL"]})
        if len(out) >= n: break
    print(json.dumps(out, ensure_ascii=False, indent=1))

def get(pid):
    d = api({"id": pid}); h = d["hits"][0]
    url = h.get("largeImageURL") or h["webformatURL"]
    dest = STOCK / f"{pid}.jpg"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (tamaki-insta)"})
    with urllib.request.urlopen(req, timeout=60) as r: dest.write_bytes(r.read())
    meta = json.loads(META.read_text(encoding="utf-8")) if META.exists() else {}
    meta[str(pid)] = {"tags": h["tags"], "page": h["pageURL"], "user": h.get("user"), "license": "Pixabay Content License", "file": dest.name}
    META.write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"saved assets/stock/{dest.name} ({h['tags']})")

if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["search"]:
        n = int(a[a.index("--n") + 1]) if "--n" in a else 10
        o = a[a.index("--orientation") + 1] if "--orientation" in a else "vertical"
        search(a[1], n, o)
    elif a[:1] == ["get"]: get(a[1])
    else: print(__doc__)
