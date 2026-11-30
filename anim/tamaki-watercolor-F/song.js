// THE SONG — tender: music box, e-piano, pads, no drums; the narration on top, music ducked under it.
const path = require('path');
const { SR, Bus, reverb, pingpong } = require('./engine/audio/dsp');
const I = require('./engine/audio/instruments');
const MIX = require('./engine/audio/mix');
const sc = require('./score');
const { T, BEAT, DURATION, m, ev, clock } = sc;
const N = Math.ceil(DURATION * SR);
const bus = () => new Bus(N);
const pad = bus(), keys = bus(), ep = bus(), bass = bus(), fx = bus(), voice = bus(), verb = bus(), dly = bus();

for (const c of sc.chords) for (const n of c.notes) { const { L, R } = I.padNote(n, c.t1 - c.t0, { cutoff: 1100, attack: 0.6, release: 1.4 }); pad.addStereo(L, R, c.t0, 0.08); }
for (const c of sc.chords) { // e-piano: a soft broken chord on beats 1 and 3
  [0, 2].forEach((b) => { const t = c.t0 + b * BEAT; if (t >= c.t1) return; c.notes.forEach((n, k) => { const x = I.epiano ? I.epiano(n + 12, BEAT * 1.6) : I.marimba(n + 12); ep.addMono(x.L ? x.L : x, t + k * 0.04, 0.14, (k - 1) * 0.3); }); });
  bass.addMono(I.bass(c.bass + 12, (c.t1 - c.t0) * 0.9, { bright: 0.2, sub: 0.6 }), c.t0, 0.35);
}
for (const n of sc.musicbox) { const mb = I.musicBox(n.midi); keys.addMono(mb, n.t, 0.2); verb.addMono(mb, n.t, 0.2); dly.addMono(mb, n.t, 0.07); }
for (const s of sc.sparkleNotes) { const g = I.bell(440 * Math.pow(2, (s.midi - 69) / 12), 0.7); fx.addMono(g, s.t, 0.5); verb.addMono(g, s.t, 0.3); fx.addMono(I.musicBox(s.midi + 7), s.t + 0.09, 0.3); }
fx.addMono(I.noiseSweep(0.6, 400, 5000, { q: 1, pink: true }), ev.card - 0.6, 0.15); // soft swish into the end card

for (const v of sc.vo) { const b = MIX.loadAudio(path.join(__dirname, 'out/vo', `l${v.i}.wav`), { at: v.at, gain: 1.0, length: DURATION }); b.mixInto(voice, 1); }

const music = [pad, keys, ep, bass];
fx.addMono(I.bell(1318.5, 0.3), sc.ev.ping, 0.14); fx.addMono(I.bell(1975.5, 0.55), sc.ev.ping + 0.11, 0.12); // ピコーン
MIX.duck(music, voice, { depth: 0.45, attack: 0.08, release: 0.35 });
const stems = { pad, keys, ep, bass, fx, voice, verb: reverb(verb, { room: 0.86, damp: 0.35 }), dly: pingpong(dly, BEAT * 0.75, 0.35, 3500) };
const GAIN = { pad: 2.4, keys: 0.9, ep: 1.0, bass: 0.8, fx: 0.9, voice: 1.6, verb: 1, dly: 1 };
const out = path.join(__dirname, 'out');
const mix = MIX.mixdown(stems, GAIN, { stemDir: process.env.STEMS ? out : null });
MIX.highpass(mix, 30);
MIX.fadeOut(mix, DURATION - 1.4, DURATION);
const M = MIX.master(mix, parseFloat(process.env.DRIVE || '0.8'), undefined, { lufs: process.env.LUFS ? parseFloat(process.env.LUFS) : null });
MIX.writeWav(path.join(out, 'music.wav'), mix);
console.log(`wrote out/music.wav (${DURATION.toFixed(2)}s${M.lufs !== undefined ? `, ${M.lufs.toFixed(1)} LUFS` : ''})`);
