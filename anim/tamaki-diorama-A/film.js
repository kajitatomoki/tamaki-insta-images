// DIORAMA — a tiny cutaway room, Memphis colours, seen from a high three-quarter view, inside a grainy round frame.
// Small motions everywhere; a lamp and a tree light up on the beat; a gift box on the table opens to a sparkling ring.
(function () {
  const U = globalThis.U, G = globalThis.G, S = globalThis.SCORE, Studio = globalThis.Studio;
  const { ev } = S; const { clamp, ease, lerp } = U;
  const W = G.W, H = G.H, K = W / 1080; const JP = '"Shippori Mincho", serif';
  const INK = '#2B2A5C', PAPER = '#FBF6EC', PINK = '#F4A6B8', YEL = '#F8D25C', BLUE = '#6FB6E8', MINT = '#9BD8C0', RED = '#E85A5A', PURP = 'rgba(70,40,120,0.35)';
  let logoImg = null;
  const cx = W / 2, cy = H * 0.47;

  // isometric helpers: room cube of size R, origin at the back floor corner
  const R = 560 * K, ISO = (x, y, z) => [cx + (x - y) * 0.866, cy - 120 * K + (x + y) * 0.5 - z];
  const quad = (pts, fill, o = {}) => G.poly(globalThis.CTX, pts, { fill, lw: 3.5, stroke: INK, seed: o.seed ?? 1, hatch: o.hatch });

  function dots(ctx, pts, color) { ctx.save(); ctx.beginPath(); pts.forEach((p, i) => (i ? ctx.lineTo(...p) : ctx.moveTo(...p))); ctx.closePath(); ctx.clip();
    const xs = pts.map((p) => p[0]), ys = pts.map((p) => p[1]); ctx.fillStyle = color;
    for (let x = Math.min(...xs); x < Math.max(...xs); x += 26 * K) for (let y = Math.min(...ys); y < Math.max(...ys); y += 26 * K) { ctx.beginPath(); ctx.arc(x + ((y / (26 * K)) % 2) * 13 * K, y, 3.2 * K, 0, 7); ctx.fill(); } ctx.restore(); }

  function room(ctx, t) {
    globalThis.CTX = ctx;
    const floor = [ISO(0, 0, 0), ISO(R, 0, 0), ISO(R, R, 0), ISO(0, R, 0)];
    const wallL = [ISO(0, 0, 0), ISO(0, R, 0), ISO(0, R, R * 0.95), ISO(0, 0, R * 0.95)];
    const wallR = [ISO(0, 0, 0), ISO(R, 0, 0), ISO(R, 0, R * 0.95), ISO(0, 0, R * 0.95)];
    quad(wallL, PINK, { seed: 2 }); dots(ctx, wallL, 'rgba(255,255,255,0.45)');
    quad(wallR, BLUE, { seed: 3 });
    // zigzag on the right wall
    ctx.save(); ctx.strokeStyle = YEL; ctx.lineWidth = 7 * K; ctx.beginPath(); for (let i = 0; i <= 10; i++) { const p = ISO(i * R / 10, 0, R * 0.55 + (i % 2) * 24 * K); i ? ctx.lineTo(...p) : ctx.moveTo(...p); } ctx.stroke(); ctx.restore();
    quad(floor, '#F6E7C8', { seed: 4 });
    for (let i = 0; i < 40; i++) { const p = ISO(G.rnd(i, 1) * R, G.rnd(i, 2) * R, 0); ctx.fillStyle = [RED, BLUE, INK, MINT][i % 4]; ctx.fillRect(p[0], p[1], 6 * K, 3 * K); } // terrazzo
    // window on the left wall with snow outside
    const wn = [ISO(0, R * 0.25, R * 0.4), ISO(0, R * 0.7, R * 0.4), ISO(0, R * 0.7, R * 0.8), ISO(0, R * 0.25, R * 0.8)];
    quad(wn, '#2E3A6E', { seed: 5 });
    ctx.save(); ctx.beginPath(); wn.forEach((p, i) => (i ? ctx.lineTo(...p) : ctx.moveTo(...p))); ctx.closePath(); ctx.clip();
    for (let i = 0; i < 18; i++) { const p = ISO(0, R * (0.25 + 0.45 * G.rnd(i, 3)), R * 0.8 - ((t * 30 * K + G.rnd(i, 4) * R * 0.4) % (R * 0.4))); ctx.fillStyle = '#fff'; ctx.beginPath(); ctx.arc(p[0], p[1], 3.5 * K, 0, 7); ctx.fill(); }
    ctx.restore();
  }

  function lamp(ctx, t) {
    const on = t >= ev.lamp ? 1 : 0; const base = ISO(R * 0.15, R * 0.15, 0), top = ISO(R * 0.15, R * 0.15, R * 0.55);
    if (on) { const g = ctx.createRadialGradient(top[0], top[1], 0, top[0], top[1], 260 * K); g.addColorStop(0, 'rgba(255,230,150,0.55)'); g.addColorStop(1, 'rgba(255,230,150,0)'); ctx.fillStyle = g; ctx.fillRect(top[0] - 260 * K, top[1] - 260 * K, 520 * K, 520 * K); }
    ctx.strokeStyle = INK; ctx.lineWidth = 6 * K; ctx.beginPath(); ctx.moveTo(...base); ctx.lineTo(...top); ctx.stroke();
    G.poly(ctx, [[top[0] - 50 * K, top[1] + 10 * K], [top[0] + 50 * K, top[1] + 10 * K], [top[0] + 30 * K, top[1] - 50 * K], [top[0] - 30 * K, top[1] - 50 * K]], { fill: on ? YEL : '#D9C9A0', lw: 3.5, stroke: INK, seed: 9 });
  }

  function tree(ctx, t) {
    const b = ISO(R * 0.15, R * 0.78, 0); const on = t >= ev.tree;
    G.poly(ctx, [[b[0], b[1] - 300 * K], [b[0] - 90 * K, b[1] - 20 * K], [b[0] + 90 * K, b[1] - 20 * K]], { fill: '#3E9A6E', lw: 3.5, stroke: INK, seed: 11 });
    G.rrect(ctx, b[0] - 30 * K, b[1] - 24 * K, 60 * K, 40 * K, 6, { fill: RED, lw: 3, stroke: INK, seed: 12 });
    for (let i = 0; i < 8; i++) { const v = 0.2 + 0.7 * G.rnd(i, 5), u = G.rnd(i, 6) * 2 - 1; const x = b[0] + u * v * 80 * K, y = b[1] - 300 * K + v * 270 * K;
      const k = on ? 0.6 + 0.4 * Math.sin(t * 4 + i) : 0.2; ctx.fillStyle = [`rgba(248,210,92,${k})`, `rgba(244,166,184,${k})`, `rgba(111,182,232,${k})`][i % 3]; ctx.beginPath(); ctx.arc(x, y, 9 * K, 0, 7); ctx.fill(); }
    G.star(ctx, b[0], b[1] - 308 * K, 22 * K, { fill: on ? YEL : '#C8B98A', seed: 13 });
  }

  function table(ctx, t) {
    const c = ISO(R * 0.72, R * 0.72, 0);
    // shadow
    ctx.fillStyle = PURP; ctx.beginPath(); ctx.ellipse(c[0] + 30 * K, c[1] + 10 * K, 150 * K, 60 * K, 0, 0, 7); ctx.fill();
    ctx.strokeStyle = INK; ctx.lineWidth = 8 * K; ctx.beginPath(); ctx.moveTo(c[0], c[1]); ctx.lineTo(c[0], c[1] - 110 * K); ctx.stroke();
    G.ellipse(ctx, c[0], c[1] - 115 * K, 150 * K, 64 * K, { fill: MINT, lw: 3.5, stroke: INK, seed: 14 });
    // gift box
    if (t < ev.box) return; const p = ease.outBack(clamp((t - ev.box) / 0.25), 2.5); const s = 85 * K * p, bx = c[0], by = c[1] - 130 * K;
    G.rrect(ctx, bx - s, by - s * 1.2, s * 2, s * 1.2, 6, { fill: RED, lw: 3, stroke: INK, seed: 15 });
    const open = t >= ev.open ? 1 : 0;
    if (open > 0) {
      ctx.strokeStyle = '#EDEFF5'; ctx.lineWidth = 11 * K; ctx.beginPath(); ctx.arc(bx, by - s * 1.2, 32 * K, Math.PI, 0); ctx.stroke();
      G.star(ctx, bx, by - s * 1.2 - 34 * K, 24 * K, { fill: '#E04B5A', seed: 16 });
      const f = Math.exp(-(t - ev.open) * 3); G.rays(ctx, bx, by - s * 1.2 - 22 * K, { n: 12, r0: 40 * K, r1: (90 + 110 * (1 - f)) * K, color: YEL, lw: 6, alpha: 0.4 + 0.6 * f, spin: t * 0.3 });
      for (let i = 0; i < 5; i++) { const a = i * 1.25 + t * 0.8; G.star(ctx, bx + Math.cos(a) * 130 * K, by - 120 * K + Math.sin(a) * 50 * K, (9 + 5 * Math.sin(t * 6 + i)) * K, { fill: '#FFF2C4', seed: 30 + i }); }
    }
    ctx.save(); ctx.translate(bx + s, by - s * 1.2); ctx.rotate(1.3 * open); ctx.translate(-2 * s, 0); G.rrect(ctx, 0, -s * 0.35, s * 2, s * 0.35, 6, { fill: PINK, lw: 3, stroke: INK, seed: 17 }); ctx.restore();
  }

  function frame(ctx, t, draw) { // the organic round frame grows open from the centre
    const r = lerp(0, H * 0.75, ease.outCubic(clamp((t - ev.frameOpen) / 0.6)));
    ctx.fillStyle = PAPER; ctx.fillRect(0, 0, W, H);
    ctx.save(); ctx.beginPath(); for (let i = 0; i <= 64; i++) { const a = (i / 64) * Math.PI * 2, rr = r * (1 + 0.03 * Math.sin(a * 5 + 1) + 0.02 * Math.sin(a * 9)); const x = cx + Math.cos(a) * rr * 0.72, y = cy + Math.sin(a) * rr * 0.62; i ? ctx.lineTo(x, y) : ctx.moveTo(x, y); }
    ctx.closePath(); ctx.clip(); ctx.fillStyle = '#FFE9D6'; ctx.fillRect(0, 0, W, H); draw(); ctx.restore();
  }

  function captions(ctx, t) {
    for (const v of S.vo) { if (v.i === 4 || t < v.at || t > v.at + v.dur + 0.3) continue;
      const a = clamp((t - v.at) / 0.2) * (1 - clamp((t - v.at - v.dur - 0.1) / 0.2));
      G.text(ctx, v.text, W / 2, H * 0.86, { size: 46 * K, fam: JP, color: INK, align: 'center', alpha: a, boil: false }); }
  }

  function card(ctx, t) {
    const a = clamp((t - ev.card) / 0.5); ctx.save(); ctx.globalAlpha = a; ctx.fillStyle = '#0E0D0B'; ctx.fillRect(0, 0, W, H);
    if (logoImg) { const s = 480 * K; ctx.drawImage(logoImg, W / 2 - s / 2, H * 0.24, s, s); }
    const y0 = H * 0.24 + 570 * K;
    G.text(ctx, '全商品 一律 2,000円', W / 2, y0, { size: 64 * K, fam: JP, color: '#F2EADB', align: 'center', alpha: clamp((t - ev.card - 0.8) / 0.5), boil: false });
    G.text(ctx, 'ご購入はプロフィールのリンクから', W / 2, y0 + 100 * K, { size: 40 * K, fam: JP, color: '#D4B67A', align: 'center', alpha: clamp((t - ev.card - 1.5) / 0.5), boil: false });
    ctx.restore();
  }

  Studio.film({
    async init() { await Studio.loadFont('Shippori Mincho', 'assets/ShipporiMincho-SemiBold.ttf', 600); logoImg = await Studio.loadImage('assets/logo_circle.png'); },
    draw(ctx, t) {
      if (t < ev.card + 0.5) {
        const z = 1 + 0.12 * (t / ev.card); // slow camera push-in
        frame(ctx, t, () => { ctx.save(); ctx.translate(cx, cy); ctx.scale(z, z); ctx.translate(-cx, -cy); room(ctx, t); lamp(ctx, t); tree(ctx, t); table(ctx, t); ctx.restore(); });
        for (const h of [ev.tree, ev.open]) { const f = t >= h ? 0.45 * Math.exp(-(t - h) * 14) : 0; if (f > 0.01) { ctx.fillStyle = `rgba(255,255,255,${f})`; ctx.fillRect(0, 0, W, H); } }
        captions(ctx, t);
      }
      if (t >= ev.card) card(ctx, t);
      globalThis.ProfilePing(ctx, t, { t0: ev.ping, W, H, K });
    },
    post: { paper: 0.5, vignette: 0.1, grain: 0.07 },
  });
})();
