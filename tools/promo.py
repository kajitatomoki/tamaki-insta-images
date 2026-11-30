"""Render an IT Reelsmaker 'scenes only' promo with our music, mastered, into posts/<date>/reel/.

Usage: python3 -I tools/promo.py edit/promo-<name> <music> posts/<date>/reel
Uses the local Shippori Mincho fonts (Google Fonts are not reachable from the render browser) and the
preinstalled headless shell. Writes reel.mp4, reel_cover.jpg, reel_preview.mp4, reel_cover_small.jpg.
"""
import json, pathlib, subprocess, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
PLUG = next(pathlib.Path("/root/.claude/plugins/synced").glob("*/c1ae3d1a-cbd2-4ee3-be95-a87be163ba1f/skills/it-reelsmaker/scripts"))
BROWSER = "/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell"
FONTS = {"heading": {"family": "Shippori Mincho", "source": "local", "files": ["fonts/ShipporiMincho-SemiBold.ttf", "fonts/ShipporiMincho-Medium.ttf"]},
         "body": {"family": "Shippori Mincho Body", "source": "local", "files": ["fonts/ShipporiMincho-Medium.ttf"]}}
sys.path.insert(0, str(ROOT / "tools"))
import music
from PIL import Image

def run(*a, **k): subprocess.run([str(x) for x in a], check=True, **k)

def main():
    edit, track, out = ROOT / sys.argv[1], sys.argv[2], ROOT / sys.argv[3]
    out.mkdir(parents=True, exist_ok=True); props = edit / "reelkit-props.json"
    run(sys.executable, PLUG / "visual_plan.py", "validate", edit, "--sting")
    run(sys.executable, PLUG / "visual_plan.py", "export", edit, "--remotion", ROOT / "remotion", "--props", props, "--sting")
    j = json.loads(props.read_text())
    def walk(o):
        if isinstance(o, dict):
            if isinstance(o.get("heading"), dict) and "family" in o["heading"] and "body" in o: o.update(FONTS)
            for v in o.values(): walk(v)
        elif isinstance(o, list):
            for v in o: walk(v)
    walk(j); props.write_text(json.dumps(j, ensure_ascii=False))
    raw = ROOT / "remotion/out" / f"{edit.name}.mp4"
    run("npx", "remotion", "render", "ReelKit", raw, f"--browser-executable={BROWSER}", f"--props={props}", "--log=error", cwd=ROOT / "remotion")
    dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(raw)]))
    with tempfile.TemporaryDirectory() as t:
        wav, mix = pathlib.Path(t) / "m.wav", pathlib.Path(t) / "mix.mp4"
        music.write(track, dur, str(wav))
        run("ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-shortest", mix)
        run(sys.executable, PLUG / "master_audio.py", mix, "-o", out / "reel.mp4", "--no-denoise")
    run("ffmpeg", "-y", "-loglevel", "error", "-ss", "1.5", "-i", out / "reel.mp4", "-frames:v", "1", out / "reel_cover.jpg")
    run("ffmpeg", "-y", "-loglevel", "error", "-i", out / "reel.mp4", "-vf", "scale=540:960", "-c:v", "libx264", "-crf", "30", "-c:a", "aac", "-b:a", "64k",
        "-movflags", "+faststart", out / "reel_preview.mp4")
    Image.open(out / "reel_cover.jpg").resize((540, 960)).save(out / "reel_cover_small.jpg", quality=80)
    print("ok", out / "reel.mp4", f"{dur:.1f}s")

if __name__ == "__main__":
    main()
