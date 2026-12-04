"""Daily auto-post for @tamakiringyubiwa.

Runs once a day shortly before 20:00 JST. Finds posts/<today JST>/post.json and,
only if it is marked "approved": true and not yet published, waits until the
scheduled time and publishes it with tools/publish.py.

Usage: python3 tools/daily.py [--date YYYY-MM-DD] [--kind reel] [--hour auto|H] [--dry-run] [--no-wait]
(posting-time experiment: carousel 12:00-15:00, reel 19:00-22:00 in random 20-minute slots, see tools/schedule.py)
(carousel: posts/<date>/post.json at 19:50; reel: posts/<date>/reel/post.json at 20:10)
"""
import datetime as dt, json, pathlib, subprocess, sys, time

JST = dt.timezone(dt.timedelta(hours=9))
ROOT = pathlib.Path(__file__).resolve().parent.parent

def main():
    args = sys.argv[1:]
    today = dt.datetime.now(JST).date().isoformat()
    if "--date" in args:
        today = args[args.index("--date") + 1]
    reel = "--kind" in args and args[args.index("--kind") + 1] == "reel"
    folder = ROOT / "posts" / today / ("reel" if reel else "")
    pj = folder / "post.json"
    sys.path.insert(0, str(ROOT / "tools")); import schedule
    if not pj.exists() and not schedule.is_day("reel" if reel else "carousel", dt.date.fromisoformat(today)):
        print(f"NOT_POST_DAY: {today} is not a {'reel' if reel else 'carousel'} day (carousel every 5 days, reel every 2 days)"); return
    if not pj.exists():
        print(f"NO_POST: {today} has no prepared post"); return
    post = json.loads(pj.read_text(encoding="utf-8"))
    if post.get("published_id"):
        print(f"ALREADY_PUBLISHED: {post.get('permalink')}"); return
    if not post.get("approved"):
        print(f"NOT_APPROVED: {today} is prepared but not approved, skipping"); return
    when = dt.datetime.fromisoformat(post["scheduled"])
    if "--hour" in args:  # hourly triggers fire at :52 and each owns the slots of the next hour
        own = int(args[args.index("--hour") + 1]) if args[args.index("--hour") + 1] != "auto" else (dt.datetime.now(JST) + dt.timedelta(minutes=15)).hour
        if when.hour != own:
            print(f"NOT_THIS_HOUR: {today} is scheduled at {when:%H:%M}, this run owns {own}:00-{own}:59"); return
    wait = (when - dt.datetime.now(JST)).total_seconds()
    if wait > 0 and "--no-wait" not in args and "--dry-run" not in args:
        if wait > 3600:
            sys.exit(f"TOO_EARLY: scheduled {when.isoformat()}, {int(wait)}s away")
        print(f"waiting {int(wait)}s until {when.isoformat()}", flush=True)
        time.sleep(wait)
    cmd = [sys.executable, "-I", str(ROOT / "tools/publish.py"), f"posts/{today}" + ("/reel" if reel else "")]
    if "--dry-run" in args:
        cmd.append("--dry-run")
    sys.exit(subprocess.call(cmd, cwd=ROOT))

if __name__ == "__main__":
    main()
