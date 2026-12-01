"""Build a 9:16 Instagram Reel (1080x1920 MP4) from stills, with slow zoom and crossfades.

Usage: python3 -I tools/reel.py posts/<date>/reel.json   -> writes posts/<date>/reel.mp4 and reel_cover.jpg
reel.json: {"clips": [{"img": "stock:5884606" | catalog name, "eyebrow": "...", "title": "...", "sub": "...", "dur": 3.0}, ...],
            "cta": {"head": "...", "dur": 3.0}, "music": "silent_night" | "jingle_bells" | "winter_emo" (optional, see tools/music.py),
            "countdown": true (default; big "クリスマスまで あと N 日" on the first clip until 12/24)}
Text sits in the upper-middle band so the Reels UI (bottom and right edge) does not cover it. Instagram's own music library
cannot be attached through the API, so music comes from tools/music.py (synthesized, royalty-free); without "music" a silent track is used.
"""
import json, pathlib, subprocess, sys, tempfile
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import render as R
from PIL import Image, ImageDraw

W, H = 1080, 1920
def shade(im, top=0.0, strength=200):
    g = Image.new("L", (1, H))
    for y in range(H):
        t = y / H; a = 0
        if 0.42 < t < 0.78: a = 1 - abs((t - 0.60) / 0.18)
        g.putpixel((0, y), int(max(0, a) ** 0.7 * strength))
    return Image.composite(Image.new("RGB", (W, H), R.BG), im, g.resize((W, H)))

def ct(d, y, t, f, fill, spacing=0):
    if spacing:
        ws = [d.textlength(c, font=f) for c in t]; x = (W - sum(ws) - spacing * (len(t) - 1)) / 2
        for c, w in zip(t, ws): d.text((x, y), c, font=f, fill=fill); x += w + spacing
    else: d.text(((W - d.textlength(t, font=f)) / 2, y), t, font=f, fill=fill)

def EB(t, size=36):
    return R.LAT(size) if all(ord(ch) < 128 for ch in t) else R.MINM(size - 4)

def still(c):
    if not c["img"].startswith(("stock:", "own:")):
        # product photo: keep it whole in a centered square over a blurred, darkened copy of itself
        from PIL import ImageFilter
        bg = R.crop(c["img"], W, H).filter(ImageFilter.GaussianBlur(28)); im = Image.blend(bg, Image.new("RGB", (W, H), R.BG), 0.55)
        sq = R.crop(c["img"], 960, 960); im.paste(sq, ((W - 960) // 2, 250)); d = ImageDraw.Draw(im)
        if c.get("eyebrow"): ct(d, 1290, c["eyebrow"], EB(c["eyebrow"]), R.GOLD, spacing=8)
        if c.get("title"):
            f = R.MIN(72) if d.textlength(c["title"], font=R.MIN(72)) < W - 140 else R.MIN(58); ct(d, 1350, c["title"], f, R.CREAM)
        if c.get("sub"): ct(d, 1460, c["sub"], R.MINM(38), R.CREAM, spacing=1)
        return im
    im = R.crop(c["img"], W, H, c.get("zoom", 1.0)); im = Image.blend(im, Image.new("RGB", (W, H), R.BG), c.get("dim", 0.12))
    if c.get("title"):
        im = shade(im); d = ImageDraw.Draw(im)
        if c.get("eyebrow"): ct(d, 1010, c["eyebrow"], EB(c["eyebrow"]), R.GOLD, spacing=8)
        f = R.MIN(72) if d.textlength(c["title"], font=R.MIN(72)) < W - 140 else R.MIN(58)
        ct(d, 1070, c["title"], f, R.CREAM)
        if c.get("sub"): ct(d, 1180, c["sub"], R.MINM(38), R.CREAM, spacing=1)
    return im

def cta(c):
    im = Image.new("RGB", (W, H), R.BG); d = ImageDraw.Draw(im)
    im.paste(R.load("logo").resize((520, 520), Image.LANCZOS), ((W - 520) // 2, 330))
    ct(d, 940, c.get("eyebrow", "MERRY CHRISTMAS"), EB(c.get("eyebrow", "MERRY CHRISTMAS"), 38), R.GOLD, spacing=8)
    ct(d, 1010, c.get("head", "聖なる夜の贈り物に"), R.MIN(64), R.CREAM)
    ct(d, 1120, "全商品 一律 2,000円", R.MINM(46), R.GOLD)
    ct(d, 1200, "ご購入はプロフィールのリンクから", R.MINM(38), R.CREAM)
    R.sparkle(d, [(150, 260, 30), (220, 330, 12), (W - 150, 1450, 30), (W - 220, 1380, 12)])
    return im

def build(spec_path):
    spec_path = pathlib.Path(spec_path); spec = json.loads(spec_path.read_text(encoding="utf-8")); out = spec_path.parent
    clips = spec["clips"] + ([dict(spec["cta"], _cta=True)] if spec.get("cta") else [])
    fps, xf = 30, 0.6
    with tempfile.TemporaryDirectory() as tmp:
        tmp = pathlib.Path(tmp); parts = []
        for i, c in enumerate(clips):
            img = cta(c) if c.get("_cta") else still(c)
            if i == 0 and spec.get("countdown", True):  # owner request: Christmas countdown first and emphasized
                import datetime as dt
                img = R.bigcount(img, dt.date.fromisoformat(out.parent.name if out.name == "reel" else out.name), 140)
            p = tmp / f"s{i}.png"; img.save(p)
            if i == 0: img.convert("RGB").save(out / "reel_cover.jpg", quality=90)
            dur = float(c.get("dur", 3.0)); n = int(dur * fps); v = tmp / f"c{i}.mp4"
            zoom = "1" if c.get("_cta") else f"1+0.06*on/{n}"
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-i", str(p), "-vf",
                f"scale=2160:3840,zoompan=z='{zoom}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={n}:s={W}x{H}:fps={fps},format=yuv420p",
                "-t", f"{dur}", "-c:v", "libx264", "-preset", "medium", "-crf", "20", str(v)], check=True)
            parts.append((v, dur))
        inputs = sum([["-i", str(v)] for v, _ in parts], [])
        filt, last, t = [], "[0:v]", parts[0][1]
        for i in range(1, len(parts)):
            lab = f"[x{i}]"; filt.append(f"{last}[{i}:v]xfade=transition=fade:duration={xf}:offset={t - xf:.2f}{lab}"); last = lab; t += parts[i][1] - xf
        total = t
        if spec.get("music"):
            import music
            wav = tmp / "music.wav"; music.write(spec["music"], total, str(wav)); audio_in = ["-i", str(wav)]
        else:
            audio_in = ["-f", "lavfi", "-t", f"{total:.2f}", "-i", "anullsrc=r=44100:cl=stereo"]
        cmd = ["ffmpeg", "-y", "-loglevel", "error", *inputs, *audio_in]
        cmd += (["-filter_complex", ";".join(filt), "-map", last] if filt else ["-map", "0:v"])
        cmd += ["-map", f"{len(parts)}:a", "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "-r", str(fps),
                "-c:a", "aac", "-b:a", "128k", "-shortest", "-movflags", "+faststart", str(out / "reel.mp4")]
        subprocess.run(cmd, check=True)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(out / "reel.mp4"), "-vf", "scale=540:960", "-c:v", "libx264",
                        "-crf", "30", "-preset", "medium", "-c:a", "aac", "-b:a", "64k", "-movflags", "+faststart", str(out / "reel_preview.mp4")], check=True)
        Image.open(out / "reel_cover.jpg").resize((540, 960), Image.LANCZOS).save(out / "reel_cover_small.jpg", quality=80)
    print(f"{out/'reel.mp4'} {total:.1f}s")

if __name__ == "__main__":
    build(sys.argv[1])
