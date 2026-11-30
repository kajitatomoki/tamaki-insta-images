const path = require('path');
const { SR, Bus, reverb } = require('./engine/audio/dsp');
const I = require('./engine/audio/instruments');
const MIX = require('./engine/audio/mix');
const sc = require('./score');
const { DURATION, BEAT, clock, ev } = sc;
const N = Math.ceil(DURATION * SR); const bus = () => new Bus(N);
const drums = bus(), keys = bus(), pizz = bus(), bass = bus(), fx = bus(), voice = bus(), verb = bus();
for (const n of sc.mel) { const x = I.marimba(n.midi); keys.addMono(x, n.t, 0.4); verb.addMono(x, n.t, 0.15); }
for (const c of sc.chords) { for (let b = 0; b < 4; b++) { const t = c.t0 + b * BEAT; if (t >= c.t1) continue; c.notes.forEach((nn, k) => { pizz.addMono(I.pizz(nn), t, 0.16, (k - 1) * 0.4); pizz.addMono(I.pizz(nn + 12), t + BEAT * 0.5, 0.1, (1 - k) * 0.4); }); }
  bass.addMono(I.pizz(c.bass + 12), c.t0, 0.5); }
clock.eachStep(1, 7, 8, (t, b, st) => { if (t >= ev.card) return; if (st % 4 === 0) drums.addMono(I.kick(), t, 0.5); if (st % 4 === 2) drums.addMono(I.shaker(1, 15), t, 0.25, 0.3); if (st % 2 === 1) drums.addMono(I.hat(false, 11), t, 0.1, -0.3); });
for (const t of [ev.lamp, ev.tree]) { fx.addMono(I.bell(2093, 0.3), t, 0.35); verb.addMono(I.bell(2093, 0.3), t, 0.25); }
fx.addMono(I.thud(200, 0.04), ev.open, 0.4); fx.addMono(I.bell(2637, 0.6), ev.open, 0.5); fx.addMono(I.bell(3136, 0.6), ev.open + 0.08, 0.35); verb.addMono(I.bell(2637, 0.6), ev.open, 0.3);
for (const v of sc.vo) MIX.loadAudio(path.join(__dirname, 'out/vo', `l${v.i}.wav`), { at: v.at, length: DURATION }).mixInto(voice, 1);
fx.addMono(I.bell(1318.5, 0.3), sc.ev.ping, 0.14); fx.addMono(I.bell(1975.5, 0.55), sc.ev.ping + 0.11, 0.12); // ピコーン
MIX.duck([keys, pizz, bass, drums], voice, { depth: 0.45, attack: 0.06, release: 0.3 });
const mix = MIX.mixdown({ drums, keys, pizz, bass, fx, voice, verb: reverb(verb, { room: 0.78 }) }, { drums: 0.6, keys: 1, pizz: 1, bass: 0.8, fx: 0.9, voice: 1.7, verb: 1 });
MIX.highpass(mix, 30); MIX.fadeOut(mix, DURATION - 1.2, DURATION);
const M = MIX.master(mix, 0.8, undefined, { lufs: process.env.LUFS ? parseFloat(process.env.LUFS) : null });
MIX.writeWav(path.join(__dirname, 'out', 'music.wav'), mix); console.log('wrote out/music.wav', M.lufs);
