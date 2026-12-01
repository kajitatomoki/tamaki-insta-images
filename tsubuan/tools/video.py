"""Promo short (1080x1920 MP4, 30 s) for a つぶあん song: cover art + title + live waveform over the song's chorus.

Usage: python3 -I tsubuan/tools/video.py tsubuan/songs/<date> [--start SEC] [--dur SEC]
Needs audio.wav or audio.mp3 in the folder (the Suno download). Writes promo.mp4.
--start defaults to song.json "clip_start" or 45 s (usually the first chorus).
"""
import json, pathlib, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = pathlib.Path(__file__).resolve().parents[2]
FONT = str(ROOT / "assets/fonts/ShipporiMincho-SemiBold.ttf")
W, H = 1080, 1920

def frame(folder, song):
    cover = Image.open(folder / "cover.jpg").convert("RGB")
    bg = cover.resize((H, H)).crop(((H - W) // 2, 0, (H - W) // 2 + W, H)).filter(ImageFilter.GaussianBlur(40))
    bg = Image.blend(bg, Image.new("RGB", (W, H), (10, 10, 18)), 0.45)
    bg.paste(cover.resize((880, 880), Image.LANCZOS), (100, 300))
    d = ImageDraw.Draw(bg)
    for text, size, y in ((song["title"], 76, 1260), (song["artist"], 46, 1370)):
        f = ImageFont.truetype(FONT, size)
        while d.textlength(text, font=f) > W - 120: size -= 4; f = ImageFont.truetype(FONT, size)
        d.text(((W - d.textlength(text, font=f)) / 2, y), text, font=f, fill=(255, 250, 240))
    return bg

def build(folder, start=None, dur=30.0):
    folder = pathlib.Path(folder); song = json.loads((folder / "song.json").read_text(encoding="utf-8"))
    audio = next((p for p in (folder / "audio.wav", folder / "audio.mp3") if p.exists()), None)
    if not audio: sys.exit("NO_AUDIO: add the Suno download as audio.wav or audio.mp3 first")
    start = float(start if start is not None else song.get("clip_start", 45))
    length = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(audio)],
                                  capture_output=True, text=True, check=True).stdout.strip())
    if start + dur > length: start = max(0.0, length - dur)
    with tempfile.TemporaryDirectory() as tmp:
        bgp = pathlib.Path(tmp) / "bg.png"; frame(folder, song).save(bgp)
        filt = (f"[1:a]atrim={start}:{start + dur},asetpts=PTS-STARTPTS,afade=t=in:d=0.8,afade=t=out:st={dur - 1.5}:d=1.5,asplit[a][w];"
                f"[w]showwaves=s=880x180:mode=cline:rate=30:colors=white@0.85[wv];"
                f"[0:v][wv]overlay=100:1500,format=yuv420p[v]")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-framerate", "30", "-i", str(bgp), "-i", str(audio),
                        "-filter_complex", filt, "-map", "[v]", "-map", "[a]", "-t", str(dur), "-c:v", "libx264", "-preset", "medium",
                        "-crf", "21", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(folder / "promo.mp4")], check=True)
    print(f"{folder / 'promo.mp4'} ({start:.0f}s-{start + dur:.0f}s of the song)")

if __name__ == "__main__":
    a = sys.argv[1:]
    build(a[0], float(a[a.index("--start") + 1]) if "--start" in a else None, float(a[a.index("--dur") + 1]) if "--dur" in a else 30.0)
