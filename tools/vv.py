"""VOICEVOX TTS via the local engine (http://127.0.0.1:50021). Start it with /home/user/voicevox/linux-cpu-x64/run.
Usage: python3 -I tools/vv.py <speaker_id> "<text>" out.wav [--speed 1.0] [--pitch 0] [--intonation 1.0]
Credit needed in the post: "VOICEVOX:<キャラクター名>".
"""
import json, sys, urllib.parse, urllib.request
BASE = "http://127.0.0.1:50021"
opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))

def tts(speaker, text, out, speed=1.0, pitch=0.0, intonation=1.0):
    q = urllib.parse.urlencode({"text": text, "speaker": speaker})
    aq = json.load(opener.open(urllib.request.Request(f"{BASE}/audio_query?{q}", method="POST")))
    aq.update(speedScale=speed, pitchScale=pitch, intonationScale=intonation, outputSamplingRate=48000, prePhonemeLength=0.05, postPhonemeLength=0.1)
    req = urllib.request.Request(f"{BASE}/synthesis?speaker={speaker}", data=json.dumps(aq).encode(), headers={"Content-Type": "application/json"})
    open(out, "wb").write(opener.open(req).read())

if __name__ == "__main__":
    a = sys.argv[1:]
    opt = lambda k, d: float(a[a.index(k) + 1]) if k in a else d
    tts(int(a[0]), a[1], a[2], opt("--speed", 1.0), opt("--pitch", 0.0), opt("--intonation", 1.0)); print("ok", a[2])
