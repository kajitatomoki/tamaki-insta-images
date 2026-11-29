"""Make the 9:16 story image that announces a carousel post (posts/<date>/story.jpg) from its cover (01.jpg).

Usage: python3 -I tools/story.py posts/<date> [posts/<date> ...]
"""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import render as R
from PIL import Image, ImageDraw, ImageFilter

W, H = 1080, 1920

def ct(d, y, t, f, fill, spacing=0):
    ws = [d.textlength(c, font=f) for c in t]; x = (W - sum(ws) - spacing * (len(t) - 1)) / 2
    for c, w in zip(t, ws): d.text((x, y), c, font=f, fill=fill); x += w + spacing

def make(folder):
    folder = pathlib.Path(folder); cover = Image.open(folder / "01.jpg").convert("RGB")
    bg = cover.resize((W, int(W * cover.height / cover.width))).crop((0, 0, W, W * cover.height // cover.width))
    bg = bg.resize((int(H * cover.width / cover.height), H)).crop((0, 0, W, H)) if bg.height < H else bg
    bg = bg.resize((W, H)).filter(ImageFilter.GaussianBlur(30))
    im = Image.blend(bg, Image.new("RGB", (W, H), R.BG), 0.6); d = ImageDraw.Draw(im)
    ct(d, 150, "NEW POST", R.LAT(64), R.GOLD, spacing=14)
    d.line([(W / 2 - 50, 250), (W / 2 + 50, 250)], fill=R.GOLD, width=2)
    cw, ch = 860, 1075; x, y = (W - cw) // 2, 300
    d.rectangle([x - 10, y - 10, x + cw + 10, y + ch + 10], fill=R.CREAM)
    im.paste(cover.resize((cw, ch), Image.LANCZOS), (x, y))
    ct(d, 1440, "新しい投稿をアップしました", R.MIN(56), R.CREAM)
    ct(d, 1530, "プロフィールからチェックしてくださいませ", R.MINM(38), R.GOLD)
    ct(d, 1620, "@tamakiringyubiwa", R.LAT(40), R.CREAM, spacing=2)
    R.sparkle(d, [(150, 180, 26), (210, 240, 10), (W - 150, 180, 26), (W - 210, 240, 10)])
    im.save(folder / "story.jpg", quality=90)
    print(folder / "story.jpg")

if __name__ == "__main__":
    for f in sys.argv[1:]: make(f)
