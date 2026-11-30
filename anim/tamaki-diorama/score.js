(function () {
  const node = typeof require !== 'undefined';
  const U = node ? require('./engine/util') : globalThis.U;
  const MU = node ? require('./engine/music') : globalThis.MUSIC;
  const { m, makeClock, makeChords, placeBar } = MU;
  const FPS = 30, FORMAT = U.pickFormat('9:16'); const [W, H] = U.formatSize(FORMAT); const SAFE = U.safeArea(W, H); const WIDE = false;
  const STYLE = 'flat';
  const clock = makeClock({ bpm: 100, offset: 0.4 }); const { T, BEAT } = clock;  // 1 bar = 2.4 s
  const DURATION = T(9, 2);
  const ev = { frameOpen: T(0), lamp: T(1), tree: T(2), box: T(3), open: T(4, 2), card: T(7), end: DURATION };
  const S = { room: [0, ev.open], gift: [ev.open, ev.card], card: [ev.card, DURATION] };
  const vo = [{ i: 0, at: T(1, 1), dur: 3.17, text: '彼女へのクリスマスプレゼント、どうしよう。' }, { i: 3, at: T(5, 1), dur: 1.22, text: 'メリークリスマス。' }, { i: 4, at: T(7, 1), dur: 4.89, text: '指輪専門本舗『環』。全商品、2,000円。' }];
  const { chords, chordAt } = makeChords(clock, { C: { notes: ['E4', 'G4', 'C5'], bass: 'C2' }, Am: { notes: ['E4', 'A4', 'C5'], bass: 'A1' }, F: { notes: ['F4', 'A4', 'C5'], bass: 'F1' }, G: { notes: ['D4', 'G4', 'B4'], bass: 'G1' } },
    [[0, 0, 4, 'C'], [1, 0, 4, 'Am'], [2, 0, 4, 'F'], [3, 0, 4, 'G'], [4, 0, 4, 'C'], [5, 0, 4, 'Am'], [6, 0, 4, 'F'], [7, 0, 4, 'G'], [8, 0, 4, 'C'], [9, 0, 2, 'C']]);
  const mel = [...placeBar(clock, [['E5', 0, 2], ['G5', 2, 2], ['C6', 4, 4]], 0), ...placeBar(clock, [['A5', 0, 2], ['G5', 2, 2], ['E5', 4, 4]], 2), ...placeBar(clock, [['F5', 0, 2], ['E5', 2, 2], ['D5', 4, 4]], 4), ...placeBar(clock, [['E5', 0, 2], ['G5', 2, 2], ['C6', 4, 4]], 6)];
  const markers = { lamp: { t: ev.lamp, sync: 'av' }, tree: { t: ev.tree, sync: 'av' }, open: { t: ev.open, sync: 'av' } };
  const SCORE = { FPS, FORMAT, W, H, SAFE, WIDE, STYLE, DURATION, clock, T, BEAT, S, m, chords, chordAt, ev, vo, mel, markers };
  if (node) module.exports = SCORE; else globalThis.SCORE = SCORE;
})();
