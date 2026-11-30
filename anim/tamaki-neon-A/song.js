const path = require('path');
const { SR, Bus, reverb, pingpong } = require('./engine/audio/dsp');
const I = require('./engine/audio/instruments');
const MIX = require('./engine/audio/mix');
const Genre = require('./engine/audio/genres');
const sc = require('./score');
const { T, BEAT, DURATION, clock, ev } = sc;
const N = Math.ceil(DURATION * SR); const bus = () => new Bus(N);
const drums = bus(), bass = bus(), pad = bus(), keys = bus(), fx = bus(), voice = bus(), verb = bus(), dly = bus();
const { kicks } = Genre.play('edm', { clock, from: 2, to: 7, chordAt: sc.chordAt, buses: { drums, bass, pad, keys }, gain: 0.8 });
Genre.play('edm', { clock, from: 0, to: 2, chordAt: sc.chordAt, buses: { drums, bass, pad, keys }, drums: false, bassline: false, gain: 0.6 });
for (const t of sc.strikes) { fx.addMono(I.thud(120, 0.05), t, 0.5); fx.addMono(I.bell(1760, 0.25), t, 0.25); verb.addMono(I.bell(1760, 0.25), t, 0.2); }
fx.addMono(I.noiseSweep(1.2, 300, 6000, { q: 1, pink: true }), ev.card - 1.2, 0.2);
for (const v of sc.vo) MIX.loadAudio(path.join(__dirname, 'out/vo', `l${v.i}.wav`), { at: v.at, length: DURATION }).mixInto(voice, 1);
fx.addMono(I.bell(1318.5, 0.3), sc.ev.ping, 0.55); fx.addMono(I.bell(1975.5, 0.55), sc.ev.ping + 0.11, 0.55); // ピコーン
MIX.duck([pad, keys, bass, drums], voice, { depth: 0.5, attack: 0.05, release: 0.3 });
const stems = { drums, bass, pad, keys, fx, voice, verb: reverb(verb, { room: 0.8 }), dly: pingpong(dly, BEAT * 0.75, 0.3, 4000) };
const mix = MIX.mixdown(stems, { drums: 0.7, bass: 0.8, pad: 1.2, keys: 0.8, fx: 0.9, voice: 1.8, verb: 1, dly: 1 });
MIX.highpass(mix, 30); MIX.fadeOut(mix, DURATION - 1.2, DURATION);
const M = MIX.master(mix, 0.8, undefined, { lufs: process.env.LUFS ? parseFloat(process.env.LUFS) : null });
MIX.writeWav(path.join(__dirname, 'out', 'music.wav'), mix); console.log('wrote out/music.wav', M.lufs);
