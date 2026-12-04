"""Render an Instagram carousel (1080x1350 JPEGs) from posts/<date>/spec.json.

Usage: python3 -I tools/render.py posts/2026-12-09        # writes 01.jpg.. and thumbs/
spec.json:
{
  "slides": [
    {"type": "cover", "img": "koigokoro_red_dark", "title": "...", "sub": "...", "eyebrow": "CHRISTMAS GIFT", "countdown": "big"|true|false},  # big (default): large countdown block at the top
    {"type": "photo", "img": "minamo_side", "eyebrow": "MINAMO", "title": "...", "sub": "...", "zoom": 1.0, "cy": null},
    {"type": "pair", "ring": "hakurin_satin", "box": "box_pink", "name": "白凛", "box_name": "桃", "copy": "..."},
    {"type": "grid", "eyebrow": "...", "title": "...", "imgs": ["koigokoro_red_dark", ...], "line1": "...", "line2": "...", "countdown": true},
    {"type": "text", "eyebrow": "...", "lines": [["text", "h"|"m"|"s", "cream"|"gold"]]},
    {"type": "sizetable"},
    {"type": "cta", "head": "聖なる夜の贈り物に", "eyebrow": "MERRY CHRISTMAS"},
    {"type": "scene", "img": "stock:123456", "eyebrow": "...", "title": "...", "sub": "...", "dim": 0.25, "countdown": false},
    {"type": "framed", "bg": "stock:123456", "ring": "minamo_close", "title": "...", "sub": "..."}
  ]
}
Images are referenced by name from assets/catalog.json, or "stock:<pixabay id>" for photos fetched with tools/pixabay.py. Images with a "lid" entry are always cropped to the lid.
"""
import datetime as dt, json, math, pathlib, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC, FONTS = ROOT / "assets/src", ROOT / "assets/fonts"
CAT = json.loads((ROOT / "assets/catalog.json").read_text(encoding="utf-8"))["images"]
W, H = 1080, 1350
BG = (14, 13, 11); GOLD = (212, 182, 122); CREAM = (242, 234, 219); MUTED = (170, 160, 142); RED = (150, 36, 46)
XMAS = dt.date(2026, 12, 25)

def F(name, s): return ImageFont.truetype(str(FONTS / name), s)
MIN = lambda s: F("ShipporiMincho-SemiBold.ttf", s)
MINM = lambda s: F("ShipporiMincho-Medium.ttf", s)
LAT = lambda s: F("CormorantGaramond-Medium.ttf", s)
COL = {"cream": CREAM, "gold": GOLD, "muted": MUTED}
SIZE = {"h": lambda: MIN(60), "m": lambda: MINM(34), "s": lambda: MINM(30), "l": lambda: LAT(44)}

STOCK = ROOT / "assets/stock"

def EB(t, size=32):
    return LAT(size) if all(ord(ch) < 128 for ch in t) else MINM(size - 2)

def load(name):
    if name.startswith("stock:"): return Image.open(STOCK / f"{name[6:]}.jpg").convert("RGB")
    if name.startswith("own:"):
        if "restricted" in CAT.get(name, {}): raise SystemExit(f"{name} is restricted: {CAT[name]['restricted']}")
        return Image.open(ROOT / "assets/own" / f"own_{name[4:]}.jpg").convert("RGB")
    return Image.open(SRC / f"{name}.jpg").convert("RGB")

def ctext(d, y, t, f, fill, spacing=0):
    if spacing:
        ws = [d.textlength(c, font=f) for c in t]; x = (W - sum(ws) - spacing * (len(t) - 1)) / 2
        for c, w in zip(t, ws): d.text((x, y), c, font=f, fill=fill); x += w + spacing
    else:
        d.text(((W - d.textlength(t, font=f)) / 2, y), t, font=f, fill=fill)

def fit(d, t, sizes=(64, 56, 50, 44), maxw=W - 120):
    for s in sizes:
        if d.textlength(t, font=MIN(s)) <= maxw: return MIN(s)
    return MIN(sizes[-1])

def crop(name, rw, rh, zoom=1.0, cy=None):
    meta = CAT.get(name, {}); im = load(name); w, h = im.size
    if "lid" in meta:
        cx, cy, s = meta["lid"]; ch = s; cw = int(s * rw / rh)
    else:
        cx = meta.get("cx", w / 2); ch = int(h / zoom); cw = int(ch * rw / rh)
        if cw > w: cw = w; ch = int(cw * rh / rw)
        cy = h / 2 if cy is None else cy
    l = int(max(0, min(w - cw, cx - cw / 2))); u = int(max(0, min(h - ch, cy - ch / 2)))
    out = im.crop((l, u, l + cw, u + ch)).resize((rw, rh), Image.LANCZOS)
    return out.filter(ImageFilter.UnsharpMask(radius=2, percent=50, threshold=3))

def fade(im, start, strength):
    g = Image.new("L", (1, H))
    for y in range(H):
        p = max(0, min(1, (y / H - start) / (1 - start))); g.putpixel((0, y), int(p ** 1.4 * strength))
    return Image.composite(Image.new("RGB", (W, H), BG), im, g.resize((W, H)))

def star(d, cx, cy, r):
    pts = [(cx + (r if k % 2 == 0 else r * 0.22) * math.cos(k * math.pi / 4 - math.pi / 2),
            cy + (r if k % 2 == 0 else r * 0.22) * math.sin(k * math.pi / 4 - math.pi / 2)) for k in range(8)]
    d.polygon(pts, fill=GOLD)

def sparkle(d, spots):
    for s in spots: star(d, *s)

def brand(d): ctext(d, 1262, "指輪専門本舗『環』TAMAKI", MINM(26), MUTED, spacing=2)

def chip(d, date, y):
    days = (XMAS - date).days
    if days <= 0: return
    t = f"クリスマスまで あと{days}日"; f = MINM(30); w = d.textlength(t, font=f) + 64; x = (W - w) / 2
    d.rounded_rectangle([x, y, x + w, y + 56], radius=28, fill=RED); d.text((x + 32, y + 9), t, font=f, fill=CREAM)

def bigcount(im, date, y, width=None):
    """Large 'クリスマスまで あと N 日' block at the top (owner request 2026-12-01: countdown first and emphasized). Returns im."""
    days = (XMAS - date).days
    if days <= 0: return im
    width = width or im.width; ov = Image.new("RGBA", im.size, (0, 0, 0, 0)); o = ImageDraw.Draw(ov)
    top, bot = MINM(44), MIN(76); num = MIN(190); t1, ta, tn, tb = "クリスマスまで", "あと", str(days), "日"
    wa, wn, wb = o.textlength(ta, font=bot), o.textlength(tn, font=num), o.textlength(tb, font=bot)
    pw = max(wa + wn + wb + 40, o.textlength(t1, font=top)) + 120; x0 = (width - pw) / 2
    o.rounded_rectangle([x0, y, x0 + pw, y + 330], radius=36, fill=(150, 30, 40, 235), outline=GOLD + (255,), width=4)
    im = Image.alpha_composite(im.convert("RGBA"), ov).convert("RGB"); d = ImageDraw.Draw(im)
    tw = d.textlength(t1, font=top); d.text(((width - tw) / 2, y + 26), t1, font=top, fill=CREAM)
    x = (width - (wa + wn + wb + 40)) / 2; base = y + 300
    d.text((x, base), ta, font=bot, fill=CREAM, anchor="ls"); x += wa + 20
    d.text((x, base + 6), tn, font=num, fill=(240, 208, 140), anchor="ls"); x += wn + 20
    d.text((x, base), tb, font=bot, fill=CREAM, anchor="ls")
    return im

def s_cover(s, date):
    im = fade(crop(s["img"], W, H), 0.46, 250); d = ImageDraw.Draw(im)
    cd = s.get("countdown", "big")
    if cd == "big": im = bigcount(im, date, 60); d = ImageDraw.Draw(im)
    elif cd: chip(d, date, 70)
    ctext(d, 960, s.get("eyebrow", "CHRISTMAS GIFT"), EB(s.get("eyebrow", "CHRISTMAS GIFT"), 32), GOLD, spacing=8)
    ctext(d, 1010, s["title"], fit(d, s["title"]), CREAM)
    d.line([(W / 2 - 40, 1112), (W / 2 + 40, 1112)], fill=GOLD, width=2)
    ctext(d, 1134, s.get("sub", ""), MINM(34), CREAM, spacing=1)
    sparkle(d, [(W - 90, 190, 26), (W - 150, 250, 12), (90, 220, 18)]); brand(d); return im

def s_photo(s, date):
    im = fade(crop(s["img"], W, H, s.get("zoom", 1.0), s.get("cy")), 0.58, 240); d = ImageDraw.Draw(im)
    if s.get("eyebrow"): ctext(d, 1030, s["eyebrow"], EB(s["eyebrow"], 30), GOLD, spacing=8)
    ctext(d, 1078, s["title"], fit(d, s["title"], (60, 52, 46)), CREAM)
    if s.get("sub"): ctext(d, 1178, s["sub"], MINM(30), CREAM, spacing=1)
    sparkle(d, [(W - 90, 90, 26), (W - 150, 150, 12), (90, 140, 16)]); brand(d); return im

def s_pair(s, date):
    im = Image.new("RGB", (W, H), BG); im.paste(crop(s["ring"], W, 760), (0, 0))
    g = Image.new("L", (W, 120)); gd = ImageDraw.Draw(g)
    for y in range(120): gd.line([(0, y), (W, y)], fill=int(255 * (y / 120) ** 1.3))
    im.paste(Image.new("RGB", (W, 120), BG), (0, 640), g)
    d = ImageDraw.Draw(im); bs, bx, by = 380, 80, 800
    im.paste(crop(s["box"], bs, bs), (bx, by)); d.rectangle([bx - 1, by - 1, bx + bs, by + bs], outline=(70, 62, 48), width=2)
    tx = bx + bs + 56; nm = s["name"]
    d.text((tx, by + 40), nm, font=MIN(64) if len(nm) <= 4 else MIN(50), fill=CREAM)
    d.text((tx, by + 140), "×", font=LAT(40), fill=GOLD); d.text((tx + 44, by + 138), f"{s['box_name']}の小箱", font=MINM(40), fill=CREAM)
    d.line([(tx, by + 212), (tx + 90, by + 212)], fill=GOLD, width=2)
    cp = s.get("copy", ""); f = MINM(30)
    lines = [cp[:cp.index("、") + 1], cp[cp.index("、") + 1:]] if d.textlength(cp, font=f) > W - tx - 60 and "、" in cp else [cp]
    for j, l in enumerate(lines): d.text((tx, by + 236 + j * 44), l, font=f, fill=CREAM)
    brand(d); return im

def s_grid(s, date):
    im = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(im)
    if s.get("countdown", True): chip(d, date, 70)
    ctext(d, 170, s.get("eyebrow", ""), EB(s.get("eyebrow", ""), 32), GOLD, spacing=6); ctext(d, 225, s["title"], fit(d, s["title"], (72, 64, 56)), CREAM)
    imgs = s["imgs"]; n = len(imgs); per = 3 if n in (3, 5, 6, 9) else 4 if n in (4, 7, 8) else 2
    rows = [imgs[i:i + per] for i in range(0, n, per)]; t = min(300, (W - 120 - (per - 1) * 16) // per); y = 360
    for row in rows:
        x0 = (W - (len(row) * t + (len(row) - 1) * 16)) // 2
        for k, nm in enumerate(row): im.paste(crop(nm, t, t), (x0 + k * (t + 16), y))
        y += t + 16
    ctext(d, y + 40, s.get("line1", ""), MIN(52), CREAM); ctext(d, y + 130, s.get("line2", ""), MINM(30), GOLD, spacing=2)
    sparkle(d, [(110, 110, 22), (W - 110, H - 210, 22)]); brand(d); return im

def s_text(s, date):
    im = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(im); y = 170
    if s.get("eyebrow"): ctext(d, y, s["eyebrow"], LAT(32), GOLD, spacing=8); y += 80
    for t, sz, c in s["lines"]:
        f = SIZE[sz](); ctext(d, y, t, f, COL[c]); y += {"h": 90, "m": 58, "s": 52, "l": 80}[sz]
        if t == "": y += 20
    sparkle(d, [(110, 110, 22), (170, 170, 10), (W - 110, H - 210, 22), (W - 170, H - 260, 10)]); brand(d); return im

def s_sizetable(s, date):
    im = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(im)
    ctext(d, 110, "SIZE CHART", LAT(32), GOLD, spacing=8); ctext(d, 165, "サイズ表", MIN(64), CREAM)
    rows = [("5", "49.3", "約7号"), ("6", "51.9", "約9号"), ("7", "54.4", "約11号"), ("8", "57.0", "約13号"), ("9", "59.5", "約15号"),
            ("10", "62.1", "約17号"), ("11", "64.6", "約19号"), ("12", "67.2", "約21号"), ("13", "69.7", "約23号")]
    xs = [250, 540, 830]; y = 300
    for x, h in zip(xs, ["表記サイズ", "円周(mm)", "日本号数(目安)"]): d.text((x - d.textlength(h, font=MINM(30)) / 2, y), h, font=MINM(30), fill=MUTED)
    y += 60; d.line([(110, y), (W - 110, y)], fill=(90, 78, 56), width=2)
    for r in rows:
        y += 18
        for x, v, f in zip(xs, r, [LAT(40), LAT(40), MINM(36)]): d.text((x - d.textlength(v, font=f) / 2, y), v, font=f, fill=CREAM)
        y += 62; d.line([(110, y), (W - 110, y)], fill=(60, 54, 40), width=1)
    ctext(d, y + 30, "円周を測って、いちばん近いサイズをお選びください", MINM(28), GOLD); brand(d); return im

def s_cta(s, date):
    im = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(im)
    im.paste(load("logo").resize((420, 420), Image.LANCZOS), ((W - 420) // 2, 120)); y = 600
    ctext(d, y, s.get("eyebrow", "MERRY CHRISTMAS"), EB(s.get("eyebrow", "MERRY CHRISTMAS"), 32), GOLD, spacing=8); y += 70
    for t, f, c, gap in [(s.get("head", "聖なる夜の贈り物に"), MIN(56), CREAM, 100), ("全商品 一律 2,000円", MINM(40), GOLD, 80),
                         ("お好きな色の小箱に入れてお届けいたします", MINM(30), CREAM, 60), ("ご購入はプロフィールのリンクから", MINM(32), CREAM, 60)]:
        ctext(d, y, t, f, c); y += gap
    sparkle(d, [(110, 110, 22), (170, 170, 10), (W - 110, H - 210, 22), (W - 170, H - 260, 10)]); brand(d); return im

def s_scene(s, date):
    """Full-bleed seasonal photo (Pixabay) with a short message. No ring is composited into the photo."""
    im = crop(s["img"], W, H, s.get("zoom", 1.0), s.get("cy"))
    im = Image.blend(im, Image.new("RGB", (W, H), BG), s.get("dim", 0.3)); im = fade(im, 0.5, 248); d = ImageDraw.Draw(im)
    if s.get("countdown"): chip(d, date, 70)
    if s.get("eyebrow"): ctext(d, 1000, s["eyebrow"], EB(s["eyebrow"], 32), GOLD, spacing=8)
    ctext(d, 1050, s["title"], fit(d, s["title"], (64, 56, 50)), CREAM)
    if s.get("sub"): ctext(d, 1160, s["sub"], MINM(32), CREAM, spacing=1)
    brand(d); return im

def s_framed(s, date):
    """Seasonal photo as a blurred backdrop with the ring photo shown as a separate framed card."""
    bg = crop(s["bg"], W, H).filter(ImageFilter.GaussianBlur(s.get("blur", 6)))
    im = Image.blend(bg, Image.new("RGB", (W, H), BG), 0.45); d = ImageDraw.Draw(im)
    if s.get("countdown", True): chip(d, date, 60)
    cw, ch = 700, 875; x, y = (W - cw) // 2, 150
    d.rectangle([x - 14, y - 14, x + cw + 14, y + ch + 14], fill=CREAM)
    im.paste(crop(s["ring"], cw, ch), (x, y))
    ctext(d, 1080, s["title"], fit(d, s["title"], (56, 50, 44)), CREAM)
    if s.get("sub"): ctext(d, 1170, s["sub"], MINM(30), GOLD, spacing=1)
    brand(d); return im

RENDER = {"scene": s_scene, "framed": s_framed, "cover": s_cover, "photo": s_photo, "pair": s_pair, "grid": s_grid, "text": s_text, "sizetable": s_sizetable, "cta": s_cta}

def render(folder):
    folder = pathlib.Path(folder); folder = folder if folder.is_absolute() else ROOT / folder
    spec = json.loads((folder / "spec.json").read_text(encoding="utf-8")); date = dt.date.fromisoformat(spec.get("countdown_date", folder.name))  # countdown_date: when a post goes out on another day
    for old in folder.glob("[0-9][0-9].jpg"): old.unlink()
    (folder / "thumbs").mkdir(exist_ok=True)
    for old in (folder / "thumbs").glob("*.jpg"): old.unlink()
    names = []
    for i, s in enumerate(spec["slides"], 1):
        im = RENDER[s["type"]](s, date); n = f"{i:02d}.jpg"; im.save(folder / n, quality=92); names.append(n)
        im.resize((540, 675), Image.LANCZOS).save(folder / "thumbs" / n, quality=80)
    return names

if __name__ == "__main__":
    print(render(sys.argv[1]))
