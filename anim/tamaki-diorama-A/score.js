(function () {
  const node = typeof require !== 'undefined';
  const U = node ? require('./engine/util') : globalThis.U;
  const MU = node ? require('./engine/music') : globalThis.MUSIC;
  const { m, makeClock, makeChords, placeBar } = MU;
  const FPS = 30, FORMAT = U.pickFormat('9:16'); const [W, H] = U.formatSize(FORMAT); const SAFE = U.safeArea(W, H); const WIDE = false;
  const STYLE = 'flat';
  const clock = makeClock({ bpm: 126, offset: 0.3 }); const { T, BEAT } = clock;  // 1 bar ≈ 1.9 s
  let DURATION = T(7, 1);
  const ev = { frameOpen: T(0), lamp: T(1), tree: T(1, 2), box: T(2), open: T(2, 2), card: T(4), end: DURATION };
  const S = { room: [0, ev.open], gift: [ev.open, ev.card], card: [ev.card, DURATION] };
  const vo = [{ i: 0, at: T(0, 2), dur: 3.15, text: '彼女へのクリスマスプレゼント、どうしよう。' }, { i: 3, at: T(3), dur: 1.28, text: 'メリークリスマス。' }, { i: 4, at: T(4, 1), dur: 4.97, text: '指輪専門本舗『環』。全商品、2,000円。' }, { i: 5, at: T(4, 1) + 4.97 + 0.25, dur: 2.65, text: 'プロフィールを参照。' }];
  ev.ping = vo[vo.length - 1].at;
  DURATION = Math.max(DURATION, ...vo.map((v) => v.at + v.dur + 1.4));
  const { chords, chordAt } = makeChords(clock, { C: { notes: ['E4', 'G4', 'C5'], bass: 'C2' }, Am: { notes: ['E4', 'A4', 'C5'], bass: 'A1' }, F: { notes: ['F4', 'A4', 'C5'], bass: 'F1' }, G: { notes: ['D4', 'G4', 'B4'], bass: 'G1' } },
    [[0, 0, 4, 'C'], [1, 0, 4, 'Am'], [2, 0, 4, 'F'], [3, 0, 4, 'G'], [4, 0, 4, 'C'], [5, 0, 4, 'Am'], [6, 0, 4, 'F'], [7, 0, 1, 'C']]);
  const mel = [...placeBar(clock, [['E5', 0, 2], ['G5', 2, 2], ['C6', 4, 4]], 0), ...placeBar(clock, [['A5', 0, 2], ['G5', 2, 2], ['E5', 4, 4]], 1), ...placeBar(clock, [['F5', 0, 2], ['E5', 2, 2], ['D5', 4, 4]], 2), ...placeBar(clock, [['E5', 0, 1], ['G5', 1, 1], ['C6', 2, 2], ['E6', 4, 4]], 3), ...placeBar(clock, [['E5', 0, 2], ['G5', 2, 2], ['C6', 4, 4]], 5)];
  const markers = { lamp: { t: ev.lamp, sync: 'av' }, tree: { t: ev.tree, sync: 'av' }, open: { t: ev.open, sync: 'av' } };
  const SCORE = { FPS, FORMAT, W, H, SAFE, WIDE, STYLE, DURATION, clock, T, BEAT, S, m, chords, chordAt, ev, vo, mel, markers };
  if (node) module.exports = SCORE; else globalThis.SCORE = SCORE;
})();
