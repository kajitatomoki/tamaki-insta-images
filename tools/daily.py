"""Daily auto-post for @tamakiringyubiwa.

Runs once a day shortly before 20:00 JST. Finds posts/<today JST>/post.json and,
only if it is marked "approved": true and not yet published, waits until the
scheduled time and publishes it with tools/publish.py.

Usage: python3 tools/daily.py [--date YYYY-MM-DD] [--dry-run] [--no-wait]
"""
import datetime as dt, json, pathlib, subprocess, sys, time

JST = dt.timezone(dt.timedelta(hours=9))
ROOT = pathlib.Path(__file__).resolve().parent.parent

def main():
    args = sys.argv[1:]
    today = dt.datetime.now(JST).date().isoformat()
    if "--date" in args:
        today = args[args.index("--date") + 1]
    folder = ROOT / "posts" / today
    pj = folder / "post.json"
    if not pj.exists():
        print(f"NO_POST: {today} has no prepared post"); return
    post = json.loads(pj.read_text(encoding="utf-8"))
    if post.get("published_id"):
        print(f"ALREADY_PUBLISHED: {post.get('permalink')}"); return
    if not post.get("approved"):
        print(f"NOT_APPROVED: {today} is prepared but not approved, skipping"); return
    when = dt.datetime.fromisoformat(post["scheduled"])
    wait = (when - dt.datetime.now(JST)).total_seconds()
    if wait > 0 and "--no-wait" not in args and "--dry-run" not in args:
        if wait > 3600:
            sys.exit(f"TOO_EARLY: scheduled {when.isoformat()}, {int(wait)}s away")
        print(f"waiting {int(wait)}s until {when.isoformat()}", flush=True)
        time.sleep(wait)
    cmd = [sys.executable, "-I", str(ROOT / "tools/publish.py"), f"posts/{today}"]
    if "--dry-run" in args:
        cmd.append("--dry-run")
    sys.exit(subprocess.call(cmd, cwd=ROOT))

if __name__ == "__main__":
    main()
