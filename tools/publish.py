"""Publish a carousel post to Instagram (@tamakiringyubiwa) via the Graph API.

Usage: python3 tools/publish.py posts/2026-12-01            # publish (then share to Stories; --no-story to skip)
       python3 tools/publish.py posts/2026-12-01 --dry-run  # build containers only, do not publish

The access token is injected by the session's network proxy for graph.facebook.com,
so no token is read or sent here.
"""
import json, sys, time, urllib.parse, urllib.request, pathlib

IG_USER = "17841427223611559"
API = "https://graph.facebook.com/v21.0"
RAW = "https://raw.githubusercontent.com/kajitatomoki/tamaki-insta-images/main"

def call(method, path, **params):
    data = urllib.parse.urlencode(params).encode() if method == "POST" else None
    url = f"{API}/{path}" + ("" if method == "POST" else "?" + urllib.parse.urlencode(params))
    req = urllib.request.Request(url, data=data, method=method)
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        sys.exit(f"API error {e.code} on {path}: {e.read().decode()}")

def wait_ready(cid, tries=30):
    for _ in range(tries):
        st = call("GET", cid, fields="status_code,status")
        if st.get("status_code") == "FINISHED":
            return
        if st.get("status_code") in ("ERROR", "EXPIRED"):
            sys.exit(f"container {cid} failed: {st}")
        time.sleep(5)
    sys.exit(f"container {cid} not ready in time")

def main():
    folder = pathlib.Path(sys.argv[1])
    dry = "--dry-run" in sys.argv
    post = json.loads((folder / "post.json").read_text(encoding="utf-8"))
    import re
    if len(re.findall(r"#\S+", post["caption"])) > 5:
        sys.exit("caption has more than 5 hashtags (Instagram limit); fix the caption first")
    if post.get("published_id"):
        sys.exit(f"already published: {post.get('permalink')}")
    if post.get("type") == "reel":
        params = dict(media_type="REELS", video_url=f"{RAW}/{folder.as_posix()}/{post['video']}", caption=post["caption"], share_to_feed="true")
        if post.get("cover"): params["cover_url"] = f"{RAW}/{folder.as_posix()}/{post['cover']}"
        parent = call("POST", f"{IG_USER}/media", **params)["id"]
        wait_ready(parent, tries=60); n = "reel"
    else:
        urls = [f"{RAW}/{folder.as_posix()}/{name}" for name in post["images"]]
        children = []
        for u in urls:
            c = call("POST", f"{IG_USER}/media", image_url=u, is_carousel_item="true")["id"]
            wait_ready(c); children.append(c)
        parent = call("POST", f"{IG_USER}/media", media_type="CAROUSEL",
                      children=",".join(children), caption=post["caption"])["id"]
        wait_ready(parent); n = f"{len(children)} images"
    if dry:
        print(f"dry run OK: container {parent} with {n} (not published)")
        if "--no-story" not in sys.argv: story(folder, post, dry=True)
        return
    pub = call("POST", f"{IG_USER}/media_publish", creation_id=parent)["id"]
    link = call("GET", pub, fields="permalink").get("permalink")
    post["published_id"], post["permalink"] = pub, link
    (folder / "post.json").write_text(json.dumps(post, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"published: {link}")
    if "--no-story" not in sys.argv:
        story(folder, post)

def story(folder, post, dry=False):
    """Share the post to Stories right after it is published. A story failure never undoes the post."""
    try:
        if post.get("type") == "reel":
            params = dict(media_type="STORIES", video_url=f"{RAW}/{folder.as_posix()}/{post['video']}")
        else:
            if not (folder / "story.jpg").exists(): print("STORY_SKIPPED: no story.jpg"); return
            params = dict(media_type="STORIES", image_url=f"{RAW}/{folder.as_posix()}/story.jpg")
        sid = call("POST", f"{IG_USER}/media", **params)["id"]; wait_ready(sid, tries=60)
        if dry: print(f"story dry run OK: container {sid} (not published)"); return
        spub = call("POST", f"{IG_USER}/media_publish", creation_id=sid)["id"]
        post["story_id"] = spub
        (folder / "post.json").write_text(json.dumps(post, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"story published: {spub}")
    except SystemExit as e:
        print(f"STORY_ERROR: {e}")

if __name__ == "__main__":
    main()
