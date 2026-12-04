"""Overlay the big 'クリスマスまで あと N 日' block on the first seconds of any 9:16 reel video (for reelsmaker / animation reels).

Usage: python3 -I tools/countdown.py posts/<date>/reel/reel.mp4 [--secs 3.0] [--y 140] [--date YYYY-MM-DD (posting day, if not the folder's)]
Rewrites reel.mp4 in place (audio copied), and refreshes reel_cover.jpg / reel_preview.mp4 / reel_cover_small.jpg next to it.
Does nothing on or after 12/25. tools/reel.py (photo reels) already draws it on the first clip, so do not run this on those.
"""
import datetime as dt, pathlib, subprocess, sys, tempfile
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import render as R
from PIL import Image

def main(a):
    mp4 = pathlib.Path(a[0]); secs = float(a[a.index("--secs") + 1]) if "--secs" in a else 3.0
    y = int(a[a.index("--y") + 1]) if "--y" in a else 140
    d = mp4.parent; date = dt.date.fromisoformat(a[a.index("--date") + 1] if "--date" in a else (d.parent.name if d.name == "reel" else d.name))
    if (R.XMAS - date).days <= 0: print("after Christmas: nothing to do"); return
    with tempfile.TemporaryDirectory() as tmp:
        tmp = pathlib.Path(tmp); png = tmp / "cd.png"
        blank = Image.new("RGB", (1080, 1920), (0, 0, 0)); mask = R.bigcount(blank.copy(), date, y)
        # build RGBA: the block's pixels opaque, the rest transparent
        rgba = mask.convert("RGBA"); box = R.bigcount(Image.new("RGB", (1080, 1920), (255, 255, 255)), date, y)
        diff = Image.eval(Image.merge("RGB", [Image.eval(c, lambda v: 255 - v) for c in box.split()]).convert("L"), lambda v: 255 if v > 0 else 0)
        rgba.putalpha(diff); rgba.save(png)
        out = tmp / "o.mp4"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(mp4), "-i", str(png), "-filter_complex",
            f"[1:v]format=rgba,fade=t=out:st={secs - 0.4}:d=0.4:alpha=1[c];[0:v][c]overlay=0:0:enable='lte(t,{secs})'",
            "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", str(out)], check=True)
        out.replace(mp4)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", "0.5", "-i", str(mp4), "-frames:v", "1", "-q:v", "3", str(d / "reel_cover.jpg")], check=True)
    Image.open(d / "reel_cover.jpg").resize((540, 960), Image.LANCZOS).save(d / "reel_cover_small.jpg", quality=80)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(mp4), "-vf", "scale=540:960", "-c:v", "libx264", "-crf", "30",
                    "-preset", "medium", "-c:a", "aac", "-b:a", "64k", "-movflags", "+faststart", str(d / "reel_preview.mp4")], check=True)
    print(f"countdown added to {mp4} ({(R.XMAS - date).days} days)")

if __name__ == "__main__": main(sys.argv[1:])
