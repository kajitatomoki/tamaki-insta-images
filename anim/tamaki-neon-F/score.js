(function () {
  const node = typeof require !== 'undefined';
  const U = node ? require('./engine/util') : globalThis.U;
  const MU = node ? require('./engine/music') : globalThis.MUSIC;
  const { m, makeClock, makeChords } = MU;
  const FPS = 30, FORMAT = U.pickFormat('9:16'); const [W, H] = U.formatSize(FORMAT); const SAFE = U.safeArea(W, H); const WIDE = false;
  const STYLE = 'neon';
  const clock = makeClock({ bpm: 112, offset: 0.4 }); const { T, BEAT } = clock;   // 1 bar ≈ 2.14 s
  let DURATION = T(9);
  // each sign strikes ON a downbeat: flicker + clack + synth stab
  const ev = { street: T(0, 2), heart: T(2), word: T(3), ring: T(4, 2), price: T(6), card: T(7), end: DURATION };
  const S = { street: [0, ev.heart], signs: [ev.heart, ev.card], card: [ev.card, DURATION] };
  const strikes = [ev.heart, ev.word, ev.ring, ev.price];
  const vo = [{ i: 1, at: T(3, 1), dur: 3.46, text: 'お小遣いでも、センスいいものを贈りたい。' }, { i: 4, at: T(7, 1), dur: 4.97, text: '指輪専門本舗『環』。全商品、2,000円。' }, { i: 5, at: T(7, 1) + 4.97 + 0.25, dur: 2.65, text: 'プロフィールを参照。' }];
  ev.ping = vo[vo.length - 1].at;
  DURATION = Math.max(DURATION, ...vo.map((v) => v.at + v.dur + 1.4));
  const { chords, chordAt } = makeChords(clock, { Am: { notes: ['A3', 'C4', 'E4'], bass: 'A1' }, F: { notes: ['A3', 'C4', 'F4'], bass: 'F1' }, C: { notes: ['G3', 'C4', 'E4'], bass: 'C2' }, G: { notes: ['G3', 'B3', 'D4'], bass: 'G1' } },
    [[0, 0, 4, 'Am'], [1, 0, 4, 'F'], [2, 0, 4, 'C'], [3, 0, 4, 'G'], [4, 0, 4, 'Am'], [5, 0, 4, 'F'], [6, 0, 4, 'C'], [7, 0, 4, 'G'], [8, 0, 4, 'Am']]);
  const markers = { heart: { t: ev.heart, sync: 'av' }, word: { t: ev.word, sync: 'av' }, ring: { t: ev.ring, sync: 'av' }, price: { t: ev.price, sync: 'av' } };
  const SCORE = { FPS, FORMAT, W, H, SAFE, WIDE, STYLE, DURATION, clock, T, BEAT, S, m, chords, chordAt, ev, strikes, vo, markers };
  if (node) module.exports = SCORE; else globalThis.SCORE = SCORE;
})();
