"""Synthesize royalty-free background music (music-box style) for reels. Everything is generated here,
so there is no recording or composition right to clear: melodies are public-domain compositions or original.

Usage: python3 -I tools/music.py <track> <seconds> <out.wav>
Tracks:
  silent_night  "Stille Nacht" (Gruber, 1818, public domain) — music box, 3/4
  jingle_bells  "Jingle Bells" (Pierpont, 1857, public domain) — chorus, bright music box
  winter_emo    original: slow I–V–vi–IV arpeggios with a gentle melody (emotional, any season)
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

if __name__ == "__main__":
    write(sys.argv[1], sys.argv[2], sys.argv[3]); print("ok", sys.argv[3])
