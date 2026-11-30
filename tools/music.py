"""Synthesize royalty-free background music (music-box style) for reels. Everything is generated here,
so there is no recording or composition right to clear: melodies are public-domain compositions or original.

Usage: python3 -I tools/music.py <track> <seconds> <out.wav>
Tracks:
  silent_night  "Stille Nacht" (Gruber, 1818, public domain) — music box, 3/4
  jingle_bells  "Jingle Bells" (Pierpont, 1857, public domain) — chorus, bright music box
  winter_emo    original: slow I–V–vi–IV arpeggios with a gentle melody (emotional, any season)
  piano_emo     original melody on solo piano (calm, emotional)
  lofi_chill    original lo-fi: electric piano 7th chords, soft drums, vinyl crackle
  pop_bright    original bright pop: synth plucks, four-on-the-floor kick, claps (TikTok)
"""
import sys, wave, numpy as np

SR = 44100
NOTE = {n: i for i, n in enumerate(["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"])}
def hz(name):
    n, o = name[:-1], int(name[-1]); return 440.0 * 2 ** ((NOTE[n] + 12 * (o + 1) - 69) / 12)

def tine(f, dur, amp):
    t = np.arange(int(SR * dur)) / SR
    tau = max(0.35, 1.6 - f / 900)
    env = np.exp(-t / tau) * (1 - np.exp(-t / 0.003))
    sig = (np.sin(2 * np.pi * f * t) + 0.28 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t / (tau * 0.5))
           + 0.06 * np.sin(2 * np.pi * 5.4 * f * t) * np.exp(-t / 0.06))
    return amp * env * sig

def place(buf, start, sig):
    i = int(start * SR); j = min(len(buf), i + len(sig))
    if i < len(buf): buf[i:j] += sig[: j - i]

def reverb(x, seed):
    rng = np.random.default_rng(seed); n = int(SR * 1.8)
    ir = rng.standard_normal(n) * np.exp(-np.arange(n) / (SR * 0.45)); ir[0] = 0; ir /= np.sqrt((ir ** 2).sum()) * 3
    L = len(x) + n; F = 1 << (L - 1).bit_length()
    wet = np.fft.irfft(np.fft.rfft(x, F) * np.fft.rfft(ir, F), F)[: len(x)]
    return 0.75 * x + 0.55 * wet

# (melody [(note, beats)], chords per bar [[notes]], beats per bar, bpm)
SILENT = ([("G4",1.5),("A4",.5),("G4",1),("E4",3),("G4",1.5),("A4",.5),("G4",1),("E4",3),("D5",2),("D5",1),("B4",3),("C5",2),("C5",1),("G4",3),
           ("D5",2),("D5",1),("F5",1.5),("D5",.5),("B4",1),("C5",3),("E5",3),("C5",1.5),("G4",.5),("E4",1),("G4",1.5),("F4",.5),("D4",1),("C4",6)],
          [["C3","G3","E4"]]*4+[["G2","D3","F3"]]*2+[["C3","G3","E4"]]*2+[["G2","D3","F3"]]*2+[["C3","G3","E4"]]*2+[["C3","G3","E4"],["G2","D3","F3"],["C3","G3","E4"],["C3","G3","C4"]], 3, 100)
JINGLE = ([("E5",1),("E5",1),("E5",2),("E5",1),("E5",1),("E5",2),("E5",1),("G5",1),("C5",1.5),("D5",.5),("E5",4),
           ("F5",1),("F5",1),("F5",1.5),("F5",.5),("F5",1),("E5",1),("E5",1),("E5",.5),("E5",.5),("E5",1),("D5",1),("D5",1),("E5",1),("D5",2),("G5",2),
           ("E5",1),("E5",1),("E5",2),("E5",1),("E5",1),("E5",2),("E5",1),("G5",1),("C5",1.5),("D5",.5),("E5",4),
           ("F5",1),("F5",1),("F5",1.5),("F5",.5),("F5",1),("E5",1),("E5",1),("E5",.5),("E5",.5),("G5",1),("G5",1),("F5",1),("D5",1),("C5",4)],
          [["C3","G3"],["C3","G3"],["C3","G3"],["C3","G3"],["F2","C3"],["C3","G3"],["D3","A3"],["G2","D3"],
           ["C3","G3"],["C3","G3"],["C3","G3"],["C3","G3"],["F2","C3"],["C3","G3"],["G2","D3"],["C3","G3"]], 4, 132)
EMO = ([("E5",2),("D5",1),("C5",1),("D5",3),("G4",1),("C5",2),("B4",1),("A4",1),("G4",2),("E4",2),
        ("E5",2),("D5",1),("C5",1),("D5",2),("G5",2),("E5",3),("D5",1),("C5",4)],
       [["C3","G3","E4"],["G2","D3","B3"],["A2","E3","C4"],["F2","C3","A3"],["C3","G3","E4"],["G2","D3","B3"],["A2","E3","C4"],["F2","C3","A3"]], 4, 76)
TRACKS = {"silent_night": SILENT, "jingle_bells": JINGLE, "winter_emo": EMO}

def song(track, seconds):
    mel, chords, bpb, bpm = TRACKS[track]; spb = 60 / bpm
    total_beats = len(chords) * bpb; loop = total_beats * spb
    n = int(SR * (seconds + 2)); buf = np.zeros(n)
    off = 0.15
    while off < seconds:
        t = off
        for note, beats in mel:
            place(buf, t, tine(hz(note), 3.0, 0.32)); t += beats * spb
        for b, ch in enumerate(chords):
            for k in range(bpb):
                nt = ch[k % len(ch)] if bpb == 3 else ch[[0, 1, len(ch) - 1, 1][k] % len(ch)]
                place(buf, off + (b * bpb + k) * spb, tine(hz(nt), 2.2, 0.16))
        off += loop
    buf = buf[: int(SR * seconds)]
    L, R = reverb(buf, 1), reverb(buf, 2)
    st = np.stack([L, R], 1)
    fade = int(SR * 1.5); st[-fade:] *= np.linspace(1, 0, fade)[:, None]
    st[: int(SR * .05)] *= np.linspace(0, 1, int(SR * .05))[:, None]
    st /= np.abs(st).max() / 0.8
    return (st * 32767).astype(np.int16)

def write(track, seconds, out):
    a = song(track, float(seconds))
    with wave.open(out, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(a.tobytes())



# ---------------------------------------------------------------- non-music-box tracks (all synthesized here, royalty-free)
def _env(n, a=0.005, d=0.3, s=0.6, r=0.2, dur=None):
    t = np.arange(n) / SR; dur = dur or n / SR
    e = np.where(t < a, t / a, 1.0)
    e = np.where((t >= a) & (t < a + d), 1 - (1 - s) * (t - a) / d, e)
    e = np.where(t >= a + d, s, e)
    rel = np.clip((t - (dur - r)) / r, 0, 1); return e * (1 - rel)

def piano(f, dur, amp):
    n = int(SR * (dur + 1.2)); t = np.arange(n) / SR
    tau = max(0.6, 2.2 - f / 600)
    sig = sum(w * np.sin(2 * np.pi * f * k * t) * np.exp(-t * k / tau) for k, w in [(1, 1), (2, .45), (3, .22), (4, .1), (5, .05)])
    hammer = np.exp(-t / .004) * np.random.default_rng(int(f)).standard_normal(n) * .05
    return amp * (sig * (1 - np.exp(-t / .002)) + hammer)

def epiano(f, dur, amp):
    n = int(SR * (dur + .8)); t = np.arange(n) / SR
    mod = np.sin(2 * np.pi * f * t) * 1.2 * np.exp(-t / .35)
    sig = np.sin(2 * np.pi * f * t + mod) * np.exp(-t / 1.4)
    return amp * sig * (1 - np.exp(-t / .003)) * (1 + .15 * np.sin(2 * np.pi * 4.5 * t))

def pad(f, dur, amp):
    n = int(SR * dur); t = np.arange(n) / SR
    sig = sum(np.sin(2 * np.pi * f * (1 + d) * t) for d in (-.004, 0, .004)) / 3
    return amp * sig * _env(n, a=.6, d=.4, s=.8, r=.8, dur=dur)

def pluck(f, dur, amp):
    n = int(SR * (dur + .3)); t = np.arange(n) / SR
    saw = 2 * ((f * t) % 1) - 1
    k = np.exp(-t / .12); lp = np.convolve(saw, np.ones(6) / 6, "same")
    return amp * (k * lp * .7 + .3 * np.sin(2 * np.pi * f * t) * np.exp(-t / .25))

def kick(amp=.9):
    n = int(SR * .35); t = np.arange(n) / SR
    return amp * np.sin(2 * np.pi * (45 + 90 * np.exp(-t / .03)) * t) * np.exp(-t / .12)

def snare(amp=.35, soft=False):
    n = int(SR * .25); t = np.arange(n) / SR; rng = np.random.default_rng(7)
    noise = rng.standard_normal(n)
    if soft: noise = np.convolve(noise, np.ones(8) / 8, "same")
    return amp * (noise * np.exp(-t / (.09 if soft else .06)) + .4 * np.sin(2 * np.pi * 190 * t) * np.exp(-t / .05))

def hat(amp=.08):
    n = int(SR * .06); t = np.arange(n) / SR
    x = np.random.default_rng(3).standard_normal(n); x = x - np.convolve(x, np.ones(3) / 3, "same")
    return amp * x * np.exp(-t / .015)

def crackle(n, amp=.012):
    rng = np.random.default_rng(11); x = np.zeros(n); idx = rng.integers(0, n, n // 1200); x[idx] = rng.uniform(-1, 1, len(idx))
    return amp * np.convolve(x, np.exp(-np.arange(60) / 8), "same") + amp * .15 * np.convolve(rng.standard_normal(n), np.ones(40) / 40, "same")

PROG = [["C3", "E3", "G3", "B3"], ["A2", "C3", "E3", "G3"], ["F2", "A2", "C3", "E3"], ["G2", "B2", "D3", "F3"]]  # Cmaj7 Am7 Fmaj7 G7

def song2(track, seconds):
    n = int(SR * (seconds + 2)); L = np.zeros(n); R = np.zeros(n); rng = np.random.default_rng(5)
    def put(sig, t, pan=0.0):
        place(L, t, sig * (1 - max(pan, 0))); place(R, t, sig * (1 + min(pan, 0)))
    if track == "piano_emo":                       # slow solo piano, original melody (EMO) over arpeggios
        mel, chords, bpb, bpm = EMO; spb = 60 / bpm; loop = len(chords) * bpb * spb; off = .2
        while off < seconds:
            t = off
            for note, beats in mel:
                put(piano(hz(note), beats * spb, .30), t + rng.uniform(0, .015), .1); t += beats * spb
            for b, ch in enumerate(chords):
                for k in range(8):
                    nt = ch[[0, 1, 2, 1, 0, 1, 2, 1][k]]; put(piano(hz(nt), spb / 2, .11), off + (b * bpb + k / 2) * spb, -.2)
            off += loop
        L, R = reverb(L, 1), reverb(R, 2)
    elif track == "lofi_chill":                    # lo-fi: electric piano 7th chords, soft drums, vinyl crackle, 78 bpm
        spb = 60 / 78; bar = 4 * spb; t0 = .1; b = 0
        while t0 + b * bar < seconds:
            st = t0 + b * bar; ch = PROG[b % 4]
            for i, nt in enumerate(ch): put(epiano(hz(nt) * 2, bar * .9, .12), st + i * .02, (-.3, .3)[i % 2])
            put(pad(hz(ch[0]), bar, .05), st)
            for k in range(4):
                if k in (0, 2): put(kick(.55), st + k * spb + (0.04 if k == 2 else 0))
                if k in (1, 3): put(snare(.22, soft=True), st + k * spb + .02)
                for h in (0, .5): put(hat(.05), st + (k + h) * spb + rng.uniform(0, .02), .25)
            mel = ["E5", "D5", "C5", "D5"] if b % 2 == 0 else ["G4", "A4", "B4", "D5"]
            for k, nt in enumerate(mel): put(epiano(hz(nt), spb, .09), st + k * spb + spb * .5, .2)
            b += 1
        L, R = reverb(L, 1) * .9, reverb(R, 2) * .9
        c = crackle(n); L += c; R += c
    elif track == "pop_bright":                    # bright pop: synth plucks, four-on-the-floor kick, claps, 118 bpm
        spb = 60 / 118; bar = 4 * spb; t0 = .1; b = 0
        hook = ["E5", "G5", "C6", "G5", "A5", "G5", "E5", "D5"]
        while t0 + b * bar < seconds:
            st = t0 + b * bar; ch = PROG[b % 4]
            for k in range(4): put(kick(.8), st + k * spb)
            for k in (1, 3): put(snare(.3), st + k * spb, .1)
            for k in range(8): put(hat(.06), st + k * spb / 2 + spb / 4, -.3)
            for k in range(8): put(pluck(hz(ch[k % 3 + 1]) * 2, spb / 2, .10), st + k * spb / 2, (-.25, .25)[k % 2])
            put(pad(hz(ch[0]), bar, .06), st); put(pluck(hz(ch[0]) / 2, spb * 2, .18), st); put(pluck(hz(ch[0]) / 2, spb * 2, .14), st + 2 * spb)
            if b >= 2:
                for k, nt in enumerate(hook): put(pluck(hz(nt), spb / 2, .09), st + k * spb / 2, .15)
            b += 1
        L, R = reverb(L, 1) * .85, reverb(R, 2) * .85
    st = np.stack([L[: int(SR * seconds)], R[: int(SR * seconds)]], 1)
    if track != "piano_emo":                      # tame drum transients so mastering can reach -14 LUFS under -1 dBTP
        st /= np.abs(st).max(); st = np.tanh(2.2 * st) / np.tanh(2.2)
    fade = int(SR * 1.5); st[-fade:] *= np.linspace(1, 0, fade)[:, None]
    st[: int(SR * .05)] *= np.linspace(0, 1, int(SR * .05))[:, None]
    st /= np.abs(st).max() / 0.7
    return (st * 32767).astype(np.int16)

_song_musicbox = song
def song(track, seconds):
    return song2(track, seconds) if track in ("piano_emo", "lofi_chill", "pop_bright") else _song_musicbox(track, seconds)

_write_raw = write
def write(track, seconds, out):
    """Drum tracks get a compressor + limiter pass (ffmpeg) so mastering reaches -14 LUFS under -1 dBTP."""
    if track not in ("pop_bright", "lofi_chill"):
        return _write_raw(track, seconds, out)
    import subprocess, tempfile, os
    raw = tempfile.mktemp(suffix=".wav"); _write_raw(track, seconds, raw)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-af",
                    "highpass=f=35,acompressor=threshold=-18dB:ratio=4:attack=5:release=80,loudnorm=I=-15:TP=-3:LRA=7,alimiter=limit=0.6",
                    "-ar", str(SR), out], check=True)
    os.remove(raw)

if __name__ == "__main__":
    write(sys.argv[1], sys.argv[2], sys.argv[3]); print("ok", sys.argv[3])
