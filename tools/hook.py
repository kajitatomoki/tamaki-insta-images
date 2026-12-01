"""Prepend a ~1.3 s shout-bubble hook (e.g. 「クリぼっちは見ないで！！」) with an impact sound to a reel video.

Usage: python3 -I tools/hook.py posts/<date>/reel/reel.mp4 ["クリぼっちは見ないで！！"] [--out other.mp4]
Original design (jagged starburst bubble in the brand red/gold over gold speed lines; synthesized 'don!' sound) —
no game assets. Run it LAST (after tools/countdown.py), so the countdown follows the hook. Keeps reel_cover.jpg;
refreshes reel_preview.mp4. Font: Dela Gothic One (OFL, assets/fonts).
"""
import math, pathlib, random, subprocess, sys, tempfile, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = pathlib.Path(__file__).resolve().parent.parent
W, H, FPS, DUR = 1080, 1920, 30, 1.3
RED, GOLD, CREAM, BG = (178, 28, 40), (236, 200, 120), (255, 248, 235), (12, 10, 9)
FONT = ROOT / "assets/fonts/DelaGothicOne-Regular.ttf"

def burst(cx, cy, rx, ry, spikes, seed):
    r = random.Random(seed); pts = []
    for i in range(spikes * 2):
        a = i / (spikes * 2) * 2 * math.pi; k = (1.0 + r.uniform(0.18, 0.34)) if i % 2 == 0 else r.uniform(0.80, 0.88)
        pts.append((cx + math.cos(a) * rx * k, cy + math.sin(a) * ry * k))
    return pts

def layout(text, maxw):
    # split into two lines at a natural point if long
    if len(text) > 7:
        cut = text.find("は") + 1 if 0 < text.find("は") < len(text) - 2 else len(text) // 2
        lines = [text[:cut], text[cut:]]
    else: lines = [text]
    size = 150
    while size > 60:
        f = ImageFont.truetype(str(FONT), size)
        if max(f.getlength(l) for l in lines) <= maxw: break
        size -= 4
    return lines, ImageFont.truetype(str(FONT), size), size

def bubble_img(text):
    im = Image.new("RGBA", (W, 1100), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    lines, f, size = layout(text, 600)
    cx, cy = W / 2, 550
    d.polygon(burst(cx + 14, cy + 16, 380, 330, 13, 7), fill=(0, 0, 0, 170))           # drop shadow
    d.polygon(burst(cx, cy, 380, 330, 13, 7), fill=GOLD)                             # gold rim
    d.polygon(burst(cx, cy, 352, 302, 13, 7), fill=RED)                              # red body
    lh = size * 1.18; y = cy - lh * len(lines) / 2
    for l in lines:
        w = f.getlength(l)
        d.text(((W - w) / 2, y), l, font=f, fill=CREAM, stroke_width=10, stroke_fill=(60, 8, 14)); y += lh
    return im

def speed_lines(seed=3):
    im = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(im); r = random.Random(seed); cx, cy = W / 2, H * 0.45
    for i in range(110):
        a = r.uniform(0, 2 * math.pi); w = r.uniform(0.004, 0.016); r0 = r.uniform(430, 620); r1 = 2400
        p = [(cx + math.cos(a - w) * r1, cy + math.sin(a - w) * r1), (cx + math.cos(a) * r0, cy + math.sin(a) * r0),
             (cx + math.cos(a + w) * r1, cy + math.sin(a + w) * r1)]
        c = r.choice([(70, 58, 36), (110, 90, 52), (60, 20, 24)]); d.polygon(p, fill=c)
    return im.filter(ImageFilter.GaussianBlur(1.2))

def sfx(path, dur, sr=44100):
    n = int(dur * sr); t = np.arange(n) / sr; out = np.zeros(n)
    hit = 0.08  # impact at 80 ms, right as the bubble lands
    k = t >= hit; tt = t[k] - hit
    thump = np.sin(2 * np.pi * (55 + 90 * np.exp(-tt * 30)) * tt) * np.exp(-tt * 9)            # low 'don'
    rng = np.random.default_rng(1); noise = rng.standard_normal(k.sum())
    crack = noise * np.exp(-tt * 38) * 0.55                                                       # attack crack
    ring = (np.sin(2 * np.pi * 220 * tt) * 0.25 + np.sin(2 * np.pi * 330 * tt) * 0.15) * np.exp(-tt * 6)
    out[k] = thump + crack + ring
    sw = t < hit; out[sw] += rng.standard_normal(sw.sum()) * np.linspace(0, 0.35, sw.sum())      # whoosh in
    out = np.tanh(out * 1.6) * 0.85; out[-int(0.05 * sr):] *= np.linspace(1, 0, int(0.05 * sr))
    st = (np.repeat(out[:, None], 2, axis=1) * 32767).astype("<i2")
    with wave.open(str(path), "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes(st.tobytes())

def main(a):
    mp4 = pathlib.Path(a[0]); text = next((x for x in a[1:] if not x.startswith("--") and (a.index(x) == 0 or a[a.index(x) - 1] != "--out")), "クリぼっちは見ないで！！")
    out = pathlib.Path(a[a.index("--out") + 1]) if "--out" in a else mp4
    bg, bub = speed_lines(), bubble_img(text)
    with tempfile.TemporaryDirectory() as tmp:
        tmp = pathlib.Path(tmp); n = int(DUR * FPS)
        for i in range(n):
            t = i / FPS
            s = 0.2 + 1.0 * min(1, t / 0.08) if t < 0.08 else 1.12 - 0.12 * min(1, (t - 0.08) / 0.12)      # pop in, settle
            shake = 14 * math.exp(-(t - 0.08) * 10) * math.sin(t * 90) if t > 0.08 else 0
            fr = bg.copy(); b = bub.resize((int(W * s), int(1100 * s)), Image.LANCZOS)
            b = b.rotate(-4 + shake * 0.15, resample=Image.BICUBIC, expand=False)
            fr.paste(b, (int((W - b.width) / 2 + shake), int(H * 0.45 - b.height / 2)), b)
            if t > DUR - 0.15: fr = Image.blend(fr, Image.new("RGB", (W, H), (0, 0, 0)), (t - (DUR - 0.15)) / 0.15)
            fr.save(tmp / f"f{i:03d}.png")
        sfx(tmp / "s.wav", DUR)
        intro = tmp / "intro.mp4"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", str(tmp / "f%03d.png"), "-i", str(tmp / "s.wav"),
                        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", str(FPS), "-c:a", "aac", "-ar", "44100", "-ac", "2", "-shortest", str(intro)], check=True)
        res = tmp / "o.mp4"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(intro), "-i", str(mp4), "-filter_complex",
            f"[1:v]scale={W}:{H},fps={FPS},format=yuv420p,setsar=1[v1];[1:a]aresample=44100,aformat=channel_layouts=stereo[a1];"
            "[0:v]setsar=1[v0];[0:a]aformat=channel_layouts=stereo[a0];[v0][a0][v1][a1]concat=n=2:v=1:a=1[v][a]",
            "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-c:a", "aac", "-b:a", "160k",
            "-movflags", "+faststart", str(res)], check=True)
        res.replace(out)
    d = out.parent
    if out.name == "reel.mp4":
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(out), "-vf", "scale=540:960", "-c:v", "libx264", "-crf", "30",
                        "-preset", "medium", "-c:a", "aac", "-b:a", "64k", "-movflags", "+faststart", str(d / "reel_preview.mp4")], check=True)
    print(f"hook added: {out} ({text})")

if __name__ == "__main__": main(sys.argv[1:])
