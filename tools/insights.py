"""Record Instagram insights for the posting-time experiment into data/insights.csv.
For every published post (carousel and reel) it stores one row at ~2 days and one at ~7 days after posting.
Usage: python3 -I tools/insights.py
"""
import csv, json, pathlib, sys, urllib.parse, urllib.request, datetime as dt
ROOT = pathlib.Path(__file__).resolve().parent.parent; OUT = ROOT / "data/insights.csv"; API = "https://graph.facebook.com/v21.0"
JST = dt.timezone(dt.timedelta(hours=9))
FIELDS = ["post_date", "kind", "slot", "weekday", "age", "title", "style", "music", "voice", "reach", "views", "likes", "comments", "saved", "shares", "total_interactions", "media_id", "measured_at"]

def get(path, **q):
    with urllib.request.urlopen(f"{API}/{path}?{urllib.parse.urlencode(q)}", timeout=60) as r: return json.load(r)

def metrics(mid, reel):
    names = ["reach", "likes", "comments", "saved", "shares", "total_interactions"] + (["views"] if reel else [])
    out = {}
    for n in names:  # one by one: an unsupported metric must not lose the others
        try: out[n] = get(f"{mid}/insights", metric=n)["data"][0]["values"][0]["value"]
        except Exception: out[n] = ""
    if not any(out.values()):  # no instagram_manage_insights permission yet: fall back to public counts
        try:
            b = get(mid, fields="like_count,comments_count"); out["likes"], out["comments"] = b.get("like_count", ""), b.get("comments_count", "")
        except Exception: pass
    return out

def main():
    rows = list(csv.DictReader(OUT.open(encoding="utf-8"))) if OUT.exists() else []
    have = {(r["media_id"], r["age"]) for r in rows}; now = dt.datetime.now(JST); new = 0
    for pj in sorted((ROOT / "posts").glob("*/post.json")) + sorted((ROOT / "posts").glob("*/reel/post.json")):
        p = json.loads(pj.read_text(encoding="utf-8")); mid = p.get("published_id")
        if not mid: continue
        reel = p.get("type") == "reel"; when = dt.datetime.fromisoformat(p["scheduled"])
        for age, days in (("2d", 2), ("7d", 7)):
            if (mid, age) in have or now - when < dt.timedelta(days=days): continue
            m = metrics(mid, reel)
            rows.append({"post_date": when.date().isoformat(), "kind": "reel" if reel else "carousel", "slot": f"{when:%H:%M}", "weekday": "月火水木金土日"[when.weekday()],
                         "age": age, "title": p.get("title", ""), "style": p.get("style", ""), "music": p.get("music", ""), "voice": p.get("voice", ""),
                         **{k: m.get(k, "") for k in ["reach", "views", "likes", "comments", "saved", "shares", "total_interactions"]}, "media_id": mid, "measured_at": now.isoformat(timespec="minutes")})
            new += 1
    OUT.parent.mkdir(exist_ok=True)
    with OUT.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS); w.writeheader(); w.writerows(rows)
    print(f"insights: {new} new row(s), {len(rows)} total -> {OUT.relative_to(ROOT)}")

if __name__ == "__main__":
    main()
