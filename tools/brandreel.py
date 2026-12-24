"""Reels in formats common to jewelry brands (formats only: no other brand's text, footage, music or design).

Usage: python3 -I tools/brandreel.py posts/<date>/reel/brand.json
brand.json: {"style": "colorcut" | "macro" | "pov", "music": "...", ...style fields (see below), "cta": {"head": "...", "eyebrow": "..."}}
  colorcut  beat-synced hard cuts through colors, then a grid with a question
            {"hook": ["恋心", "全7色"], "beat": 0.508, "beats_per_cut": 2,
             "cuts": [{"img": "koigokoro_red_dark", "en": "RED", "ja": "赤", "sub": "情熱"}, ...], "grid_q": "あなたは何色？"}
  macro     slow push-in on product close-ups with a light glint, minimal type
            {"intro": "details.", "shots": [{"img": "minamo_close", "en": "MINAMO", "ja": "水面", "sub": "..."}], "shot_dur": 3.6}
  pov       text-on-screen story, lines appear one character at a time over hand / box photos
            {"title": "POV：...", "beats": [{"img": "...", "text": "...", "dur": 2.8}]}
Writes reel.mp4, reel_cover.jpg, reel_preview.mp4, reel_cover_small.jpg next to brand.json.
"""
import json, math, pathlib, subprocess, sys, tempfile
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import render as R, reel as RL, music
from PIL import Image, ImageDraw, ImageFilter

W, H, FPS = 1080, 1920, 30
ease = lambda t: 0.5 - 0.5 * math.cos(math.pi * max(0.0, min(1.0, t)))

def cover(name, zoom=1.0):
    return R.crop(name, W, H, zoom)

def product_frame(name):
    """Product photos are not 9:16: keep them whole, large, over a blurred dark copy (as tools/reel.py does)."""
    if name.startswith(("stock:", "own:")): return cover(name)
    bg = cover(name).filter(ImageFilter.GaussianBlur(28)); im = Image.blend(bg, Image.new("RGB", (W, H), R.BG), 0.5)
    sq = R.crop(name, 1080, 1080); im.paste(sq, (0, 300)); return im

def zoomed(im, z, cy=0.5):
    cw, ch = int(W / z), int(H / z); x0 = (W - cw) // 2; y0 = int((H - ch) * cy)
    return im.crop((x0, y0, x0 + cw, y0 + ch)).resize((W, H), Image.BILINEAR)

GLINT = None
def glint(im, p, strength=0.38):
    """A soft diagonal band of light sweeping left to right (p: 0..1)."""
    global GLINT
    if GLINT is None:
        band = Image.new("L", (W * 3, H)); d = ImageDraw.Draw(band)
        for i in range(-160, 161):
            a = int(255 * math.exp(-(i / 70) ** 2)); d.line([(W * 1.5 + i - 500, 0), (W * 1.5 + i + 500, H)], fill=a, width=1)
        GLINT = band.filter(ImageFilter.GaussianBlur(6))
    off = int((1 - p) * 2 * W); m = GLINT.crop((off, 0, off + W, H)).point(lambda v: int(v * strength))
    return Image.composite(Image.new("RGB", (W, H), (255, 248, 232)), im, m)

def text_c(d, y, t, f, fill, spacing=0): RL.ct(d, y, t, f, fill, spacing)

def fade_to(a, b, t): return Image.blend(a, b, ease(t))

def cta_frame(c): return RL.cta(c)

# ---------- styles ----------
def colorcut(spec):
    beat = spec.get("beat", 0.508); cut = beat * spec.get("beats_per_cut", 2); frames = []
    hook = Image.new("RGB", (W, H), R.BG); d = ImageDraw.Draw(hook)
    text_c(d, 720, spec["hook"][0], R.MIN(150), R.CREAM); text_c(d, 920, spec["hook"][1], R.MIN(110), R.GOLD)
    if spec.get("hook_sub"): text_c(d, 1080, spec["hook_sub"], R.MINM(44), R.CREAM, 2)
    R.sparkle(d, [(200, 560, 26), (W - 200, 1220, 26)])
    frames += [hook] * int(beat * 4 * FPS)
    for c in spec["cuts"]:
        base = product_frame(c["img"]); n = int(cut * FPS)
        for i in range(n):
            im = zoomed(base, 1.0 + 0.05 * i / n); im = RL.shade(im, strength=170); d = ImageDraw.Draw(im)
            text_c(d, 1040, c["en"], R.LAT(120), R.GOLD, 14); text_c(d, 1190, c["ja"], R.MIN(90), R.CREAM)
            if c.get("sub"): text_c(d, 1310, c["sub"], R.MINM(42), R.CREAM, 2)
            frames.append(im)
    # grid of all colors, then the question
    g = Image.new("RGB", (W, H), R.BG); cells = spec["cuts"]; cols = 2; rows = math.ceil(len(cells) / cols)
    cw, chh, top = 500, 330, 330
    for k, c in enumerate(cells):
        x = 30 + (k % cols) * (cw + 20) if not (k == len(cells) - 1 and len(cells) % 2) else (W - cw) // 2
        y = top + (k // cols) * (chh + 16); g.paste(R.crop(c["img"], cw, chh), (x, y))
        d = ImageDraw.Draw(g); d.text((x + 18, y + chh - 64), c["ja"], font=R.MIN(48), fill=R.CREAM, stroke_width=3, stroke_fill=R.BG)
    d = ImageDraw.Draw(g); text_c(d, 170, spec.get("grid_q", "あなたは何色？"), R.MIN(84), R.CREAM)
    text_c(d, top + rows * (chh + 16) + 30, "コメントで教えてね", R.MINM(46), R.GOLD, 2)
    n = int(beat * 8 * FPS); frames += [g] * n
    return frames

def macro(spec):
    frames, sd = [], spec.get("shot_dur", 3.6); intro = Image.new("RGB", (W, H), R.BG); d = ImageDraw.Draw(intro)
    text_c(d, 860, spec.get("intro", "details."), R.LAT(130), R.CREAM); text_c(d, 1020, spec.get("intro_sub", ""), R.MINM(40), R.GOLD, 4)
    frames += [intro] * int(1.6 * FPS); prev = intro
    for s in spec["shots"]:
        base = cover(s["img"]) if s.get("full", True) else product_frame(s["img"]); n = int(sd * FPS)
        for i in range(n):
            t = i / n; im = zoomed(base, 1.0 + 0.22 * ease(t), s.get("cy", 0.5))
            if 0.25 < t < 0.75: im = glint(im, (t - 0.25) / 0.5)
            ov = Image.new("L", (W, H), 0); od = ImageDraw.Draw(ov); od.rectangle([0, H - 520, W, H], fill=150)
            im = Image.composite(Image.new("RGB", (W, H), R.BG), im, ov.filter(ImageFilter.GaussianBlur(120)))
            d = ImageDraw.Draw(im); a = ease(min(1, max(0, (t - 0.15) / 0.2)))
            col = lambda c: tuple(int(R.BG[k] + (c[k] - R.BG[k]) * a) for k in range(3))
            d.text((90, H - 420), s["en"].lower(), font=R.LAT(96), fill=col(R.CREAM))
            d.text((94, H - 290), s["ja"], font=R.MIN(56), fill=col(R.GOLD))
            if s.get("sub"): d.text((94, H - 200), s["sub"], font=R.MINM(36), fill=col(R.CREAM))
            if i < 12: im = fade_to(prev, im, i / 12)
            frames.append(im)
        prev = frames[-1]
    return frames

def pov(spec):
    frames, prev = [], None
    for k, b in enumerate(spec["beats"]):
        base = Image.blend(product_frame(b["img"]), Image.new("RGB", (W, H), R.BG), 0.18); n = int(b.get("dur", 2.8) * FPS)
        text = b["text"]; per = max(1, int(0.9 * FPS / max(1, len(text))))
        for i in range(n):
            im = zoomed(base, 1.0 + 0.04 * i / n); d = ImageDraw.Draw(im)
            # the POV title stays at the top, like a caption sticker
            f = R.MIN(54); tw = d.textlength(spec["title"], font=f)
            d.rounded_rectangle([(W - tw) / 2 - 34, 150, (W + tw) / 2 + 34, 252], 22, fill=(250, 246, 238))
            d.text(((W - tw) / 2, 168), spec["title"], font=f, fill=R.BG)
            shown = text[: min(len(text), i // per + 1)]; f2 = R.MIN(66)
            lines = shown.split("\n"); y = 1430
            for ln in lines:
                lw = d.textlength(ln, font=f2); d.text(((W - lw) / 2, y), ln, font=f2, fill=R.CREAM, stroke_width=5, stroke_fill=R.BG); y += 96
            if prev is not None and i < 9: im = fade_to(prev, im, i / 9)
            frames.append(im)
        prev = frames[-1]
    return frames

def build(path):
    path = pathlib.Path(path); spec = json.loads(path.read_text(encoding="utf-8")); out = path.parent
    frames = {"colorcut": colorcut, "macro": macro, "pov": pov}[spec["style"]](spec)
    if spec.get("cta"):
        c = cta_frame(spec["cta"]); last = frames[-1]
        frames += [fade_to(last, c, i / 15) for i in range(15)] + [c] * int(2.6 * FPS)
    total = len(frames) / FPS; cov = spec.get("cover_frame", 0)
    frames[min(cov, len(frames) - 1)].save(out / "reel_cover.jpg", quality=90)
    with tempfile.TemporaryDirectory() as t:
        wav = pathlib.Path(t) / "m.wav"; music.write(spec["music"], total, str(wav))
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                              "-i", "-", "-i", str(wav), "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "medium", "-crf", "20",
                              "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k", "-shortest", "-movflags", "+faststart", str(out / "reel.mp4")],
                             stdin=subprocess.PIPE)
        for f in frames: p.stdin.write(f.convert("RGB").tobytes())
        p.stdin.close(); p.wait()
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(out / "reel.mp4"), "-vf", "scale=540:960", "-c:v", "libx264", "-crf", "30",
                    "-preset", "medium", "-c:a", "aac", "-b:a", "64k", "-movflags", "+faststart", str(out / "reel_preview.mp4")], check=True)
    Image.open(out / "reel_cover.jpg").resize((540, 960), Image.LANCZOS).save(out / "reel_cover_small.jpg", quality=80)
    print(f"{out/'reel.mp4'} {total:.1f}s")

if __name__ == "__main__":
    build(sys.argv[1])
