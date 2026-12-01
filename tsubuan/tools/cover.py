"""Cover art for a つぶあん release: 3000x3000 JPEG (DistroKid minimum), generated from the season palette.

Usage: python3 -I tsubuan/tools/cover.py tsubuan/songs/<release-date>
Writes cover.jpg (3000x3000) and cover_small.jpg (600x600). Text on the cover is only the title and the
artist name, as DistroKid requires (no URLs, handles, prices or store logos).
"""
import json, math, pathlib, random, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = pathlib.Path(__file__).resolve().parents[2]
FONT = ROOT / "assets/fonts/ShipporiMincho-SemiBold.ttf"
S = 3000

def rgb(h): h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))

def gradient(top, bottom):
    g = Image.new("RGB", (1, S))
    for y in range(S):
        t = y / (S - 1); g.putpixel((0, y), tuple(int(a + (b - a) * t) for a, b in zip(top, bottom)))
    return g.resize((S, S))

def motif(layer, kind, accent, rnd):
    d = ImageDraw.Draw(layer)
    a = accent
    if kind in ("snow", "dew"):
        for _ in range(420):
            x, y, r = rnd.uniform(0, S), rnd.uniform(0, S), rnd.choice([4, 6, 9, 14, 22])
            d.ellipse([x - r, y - r, x + r, y + r], fill=a + (rnd.randint(90, 220),))
    elif kind in ("petal", "plum"):
        col = (255, 190, 210) if kind == "petal" else (210, 70, 110)
        for _ in range(170):
            x, y, r = rnd.uniform(0, S), rnd.uniform(0, S), rnd.uniform(18, 46)
            p = Image.new("RGBA", (int(r * 4), int(r * 4)), (0, 0, 0, 0)); pd = ImageDraw.Draw(p)
            pd.ellipse([r, r * 0.4, r * 3, r * 3.6], fill=col + (rnd.randint(140, 230),))
            p = p.rotate(rnd.uniform(0, 360), expand=True); layer.alpha_composite(p, (int(x), int(y)))
    elif kind in ("leaf", "maple"):
        cols = [(214, 84, 40), (236, 156, 52), (176, 46, 38)] if kind == "maple" else [(120, 190, 120), (190, 225, 150), (80, 150, 110)]
        for _ in range(150):
            x, y, r = rnd.uniform(0, S), rnd.uniform(0, S), rnd.uniform(26, 60); c = rnd.choice(cols) + (rnd.randint(150, 230),)
            p = Image.new("RGBA", (int(r * 4), int(r * 4)), (0, 0, 0, 0)); pd = ImageDraw.Draw(p)
            n = 5 if kind == "maple" else 2
            for k in range(n):
                ang = math.pi * 2 * k / n
                cx, cy = r * 2 + math.cos(ang) * r * 0.8, r * 2 + math.sin(ang) * r * 0.8
                pd.ellipse([cx - r * 0.7, cy - r * 0.35, cx + r * 0.7, cy + r * 0.35], fill=c)
            p = p.rotate(rnd.uniform(0, 360)); layer.alpha_composite(p, (int(x), int(y)))
    elif kind == "rain":
        for _ in range(520):
            x, y, l = rnd.uniform(0, S), rnd.uniform(0, S), rnd.uniform(40, 140)
            d.line([x, y, x - l * 0.25, y + l], fill=(255, 255, 255, rnd.randint(60, 150)), width=4)
    elif kind in ("star", "firefly", "candle", "sun", "moon", "firework"):
        for _ in range(260 if kind != "firework" else 60):
            x, y = rnd.uniform(0, S), rnd.uniform(0, S * 0.75)
            if kind == "firework":
                c, R = rnd.choice([(255, 214, 92), (255, 120, 140), (140, 220, 255)]), rnd.uniform(120, 320)
                for k in range(36):
                    ang = math.pi * 2 * k / 36
                    d.line([x + math.cos(ang) * R * 0.25, y + math.sin(ang) * R * 0.25, x + math.cos(ang) * R, y + math.sin(ang) * R],
                           fill=c + (170,), width=6)
            else:
                r = rnd.choice([3, 5, 8, 12]) * (2 if kind in ("firefly", "candle") else 1)
                d.ellipse([x - r, y - r, x + r, y + r], fill=a + (rnd.randint(120, 255),))
        if kind in ("moon", "sun"):
            R = 420; cx, cy = S * 0.72, S * 0.26
            d.ellipse([cx - R, cy - R, cx + R, cy + R], fill=a + (235,))

def shift(c, deg):
    import colorsys
    h, l, sat = colorsys.rgb_to_hls(*[v / 255 for v in c]); r, g, b = colorsys.hls_to_rgb((h + deg / 360) % 1, l, sat)
    return tuple(int(v * 255) for v in (r, g, b))

def hero(im, kind, top, bottom, accent, rnd):
    """One large element so songs in the same season still look different: 0 glow orb, 1 city skyline, 2 hills, 3 window."""
    layer = Image.new("RGBA", (S, S)); d = ImageDraw.Draw(layer); dark = tuple(max(0, int(v * 0.45)) for v in top)
    if kind == 0:
        cx, cy = rnd.uniform(900, 2100), rnd.uniform(700, 1100)
        for R in range(900, 0, -30):
            d.ellipse([cx - R, cy - R, cx + R, cy + R], fill=accent + (int(10 + 170 * (1 - R / 900) ** 3),))
    elif kind == 1:
        x = 0
        while x < S:
            w, h = rnd.uniform(140, 320), rnd.uniform(500, 1500)
            d.rectangle([x, S - h, x + w, S], fill=dark + (255,))
            for wy in range(int(S - h + 60), S - 40, 90):
                for wx in range(int(x + 30), int(x + w - 30), 70):
                    if rnd.random() < 0.45: d.rectangle([wx, wy, wx + 28, wy + 40], fill=accent + (rnd.randint(150, 255),))
            x += w + rnd.uniform(10, 60)
    elif kind == 2:
        for k, base in enumerate((2100, 2450)):
            f1, f2, ph = rnd.uniform(420, 700), rnd.uniform(180, 260), rnd.uniform(0, 6)
            pts = [(0, S)] + [(x, base + 170 * math.sin(x / f1 + ph + k * 2) + 40 * math.sin(x / f2 + ph)) for x in range(0, S + 30, 30)] + [(S, S)]
            d.polygon(pts, fill=tuple(int(v * (0.6 - 0.2 * k)) for v in bottom) + (255,))
    else:
        cx, w, h = S / 2, 1300, 1500
        d.rounded_rectangle([cx - w / 2, 300, cx + w / 2, 300 + h], 650, fill=accent + (40,), outline=accent + (200,), width=18)
    im.alpha_composite(layer.filter(ImageFilter.GaussianBlur(4 if kind else 40)))
    return kind

def fit(d, text, start, maxw):
    size = start
    while size > 80 and d.textlength(text, font=ImageFont.truetype(str(FONT), size)) > maxw: size -= 10
    return ImageFont.truetype(str(FONT), size)

def build(folder):
    folder = pathlib.Path(folder); song = json.loads((folder / "song.json").read_text(encoding="utf-8"))
    th = song["theme"]; top, bottom, accent = map(rgb, th["palette"]); rnd = random.Random(song["release_date"])
    n = __import__("datetime").date.fromisoformat(song["release_date"]).toordinal()
    deg = [0, 18, -18, 32, -30][n % 5]; top, bottom = shift(top, deg), shift(bottom, deg)
    im = gradient(top, bottom).convert("RGBA")
    far = Image.new("RGBA", (S, S)); motif(far, th["motif"], accent, rnd); im.alpha_composite(far.filter(ImageFilter.GaussianBlur(10)))
    near = Image.new("RGBA", (S, S)); motif(near, th["motif"], accent, random.Random(song["release_date"] + "n")); im.alpha_composite(near)
    kind = hero(im, n % 4, top, bottom, accent, rnd)
    ty = 1880 if kind != 2 else 600   # hills sit low, so the title goes up top
    # soft band behind the text so it stays readable on any palette
    lum = sum(bottom) / 3; ink = (30, 26, 34) if lum > 150 else (255, 250, 240)
    band = Image.new("RGBA", (S, S)); bd = ImageDraw.Draw(band)
    bd.rounded_rectangle([260, ty, S - 260, ty + 760], 80, fill=((255, 255, 255, 120) if lum > 150 else (10, 10, 20, 110)))
    im.alpha_composite(band.filter(ImageFilter.GaussianBlur(30)))
    d = ImageDraw.Draw(im)
    title = song["title"] or "(untitled)"
    f = fit(d, title, 260, S - 700); w = d.textlength(title, font=f)
    d.text(((S - w) / 2, ty + 130), title, font=f, fill=ink)
    fa = ImageFont.truetype(str(FONT), 130); art = song["artist"]; w = d.textlength(art, font=fa)
    d.text(((S - w) / 2, ty + 520), art, font=fa, fill=ink + (220,) if len(ink) == 3 else ink)
    out = im.convert("RGB"); out.save(folder / "cover.jpg", quality=92)
    out.resize((600, 600), Image.LANCZOS).save(folder / "cover_small.jpg", quality=85)
    print(folder / "cover.jpg")

if __name__ == "__main__":
    build(sys.argv[1])
