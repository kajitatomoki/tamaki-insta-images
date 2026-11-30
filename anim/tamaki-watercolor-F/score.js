// THE SCORE — single source of truth for music, voice and picture.
(function () {
  const node = typeof require !== 'undefined';
  const U = node ? require('./engine/util') : globalThis.U;
  const MU = node ? require('./engine/music') : globalThis.MUSIC;
  const { m, makeClock, placeBar, makeChords } = MU;

  const FPS = 30;
  const FORMAT = U.pickFormat('9:16');
  const [W, H] = U.formatSize(FORMAT);
  const SAFE = U.safeArea(W, H);
  const WIDE = W / H > 1.2;
  const STYLE = 'watercolor';
  const clock = makeClock({ bpm: 96, offset: 0.5 }); // 1 beat = 0.625 s, 1 bar = 2.5 s
  const { T, BEAT } = clock;
  let DURATION = Math.max(T(10, 2), T(8, 1) + 4.97 + 1.4); // ≈ 26.75 s

  const ev = {
    worry: T(0, 1),          // he wonders what to give
    idea: T(2),              // he looks at his phone
    found: T(3, 3),          // the ring appears in his thought bubble: chime + sparkle
    yes: T(4, 1),            // "これだ。"
    girlIn: T(4, 2),         // she walks in
    give: T(5, 2),           // he holds out the box
    open: T(6),              // the lid opens: chime + sparkle burst
    merry: T(6, 2),          // "メリークリスマス。"
    card: T(8),              // end card
    end: DURATION,
  };
  const S = { worry: [0, ev.idea], phone: [ev.idea, ev.yes], give: [ev.yes, ev.card], card: [ev.card, DURATION] };

  // voice lines (VOICEVOX: 白上虎太郎 for him, 春日部つむぎ for the narrator; rendered by tools in out/vo/l<i>.wav; durations measured there)
  const vo = [
    { i: 0, at: ev.worry, dur: 3.64, text: '彼女へのクリスマスプレゼント、どうしよう。' },
    { i: 1, at: ev.idea, dur: 3.46, text: 'お小遣いでも、センスいいものを贈りたい。' },
    { i: 2, at: ev.yes, dur: 0.63, text: 'これだ。' },
    { i: 3, at: ev.merry, dur: 1.19, text: 'メリークリスマス。' },
    { i: 4, at: T(8, 1), dur: 4.97, text: '指輪専門本舗『環』。全商品、2,000円。' }, { i: 5, at: T(8, 1) + 4.97 + 0.25, dur: 2.65, text: 'プロフィールを参照。' },
  ];
  ev.ping = vo[vo.length - 1].at;
  DURATION = Math.max(DURATION, ...vo.map((v) => v.at + v.dur + 1.4));

  const { chords, chordAt } = makeChords(clock, {
    F: { notes: ['A3', 'C4', 'F4'], bass: 'F2' }, Am: { notes: ['A3', 'C4', 'E4'], bass: 'A2' },
    Bb: { notes: ['Bb3', 'D4', 'F4'], bass: 'Bb1' }, C: { notes: ['G3', 'C4', 'E4'], bass: 'C2' },
    Dm: { notes: ['A3', 'D4', 'F4'], bass: 'D2' }, Fmaj7: { notes: ['A3', 'C4', 'E4', 'F4'], bass: 'F1' },
  }, [[0, 0, 4, 'F'], [1, 0, 4, 'Am'], [2, 0, 4, 'Bb'], [3, 0, 4, 'C'], [4, 0, 4, 'F'], [5, 0, 4, 'Dm'], [6, 0, 4, 'Bb'], [7, 0, 4, 'C'], [8, 0, 4, 'Fmaj7'], [9, 0, 4, 'Fmaj7'], [10, 0, 2, 'Fmaj7']]);

  const MEL = {
    a: [['C5', 0, 2], ['A4', 2, 2], ['F5', 4, 3]], b: [['E5', 0, 2], ['C5', 2, 2], ['A4', 4, 3]],
    c: [['D5', 0, 2], ['F5', 2, 2], ['Bb4', 4, 3]], d: [['E5', 0, 3], ['G5', 4, 2]],
  };
  const musicbox = [...placeBar(clock, MEL.a, 0), ...placeBar(clock, MEL.b, 1), ...placeBar(clock, MEL.c, 2), ...placeBar(clock, MEL.d, 3),
    ...placeBar(clock, MEL.a, 4), ...placeBar(clock, MEL.c, 6), ...placeBar(clock, MEL.d, 7), ...placeBar(clock, MEL.a, 8)];
  const sparkleNotes = [ev.found, ev.open].map((t, k) => ({ t, midi: m(k ? 'F6' : 'C6') }));

  const markers = {
    found: { t: ev.found, sync: 'av' },
    open: { t: ev.open, sync: 'av' },
    card: { t: ev.card, sync: 'v' },
  };

  const SCORE = { FPS, FORMAT, W, H, SAFE, WIDE, STYLE, DURATION, clock, T, BEAT, S, m, chords, chordAt, ev, vo, musicbox, sparkleNotes, markers };
  if (node) module.exports = SCORE; else globalThis.SCORE = SCORE;
})();
