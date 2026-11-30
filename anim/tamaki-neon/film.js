// NEON — a rainy night street; four neon signs strike one by one on the downbeats: a heart, 「恋心」, a ring, 「¥2,000」.
(function () {
  const U = globalThis.U, G = globalThis.G, S = globalThis.SCORE, Studio = globalThis.Studio;
  const { ev, clock } = S; const { clamp, ease } = U;
  const W = G.W, H = G.H, K = W / 1080;
  const JP = '"Shippori Mincho", serif';
  let logoImg = null;
  const PINK = '#FF4F8B', BLUE = '#4FC3FF', GOLD = '#FFC86B', RED = '#FF5A3C';

  // a strike: flicker for 0.18 s, then steady with a slow hum
  const lit = (t, t0) => { if (t < t0) return 0; const a = t - t0; if (a < 0.18) return [1, 0.2, 1, 0, 1, 0.5, 1][Math.floor(a / 0.026)] ?? 1; return 0.92 + 0.08 * Math.sin(t * 9 + t0); };

  function glowStroke(ctx, path, color, k, lw = 10) {
    if (k <= 0) { ctx.save(); ctx.strokeStyle = 'rgba(200,210,230,0.18)'; ctx.lineWidth = lw * K; ctx.lineCap = ctx.lineJoin = 'round'; path(ctx); ctx.stroke(); ctx.restore(); return; }
    ctx.save(); ctx.lineCap = ctx.lineJoin = 'round';
    for (const [w, a] of [[lw * 5, 0.10], [lw * 2.6, 0.22], [lw * 1.3, 0.6]]) { ctx.globalAlpha = a * k; ctx.strokeStyle = color; ctx.lineWidth = w * K; ctx.shadowColor = color; ctx.shadowBlur = 40 * K; path(ctx); ctx.stroke(); }
    ctx.globalAlpha = k; ctx.shadowBlur = 0; ctx.strokeStyle = '#FFF6FA'; ctx.lineWidth = lw * 0.45 * K; path(ctx); ctx.stroke(); ctx.restore();
  }
  function glowText(ctx, str, x, y, size, color, k) {
    ctx.save(); ctx.font = `600 ${size * K}px ${JP}`; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    if (k <= 0) { ctx.strokeStyle = 'rgba(200,210,230,0.2)'; ctx.lineWidth = 4 * K; ctx.strokeText(str, x, y); ctx.restore(); return; }
    for (const [b, a] of [[60, 0.5], [25, 0.8]]) { ctx.shadowColor = color; ctx.shadowBlur = b * K; ctx.globalAlpha = a * k; ctx.strokeStyle = color; ctx.lineWidth = 8 * K; ctx.strokeText(str, x, y); }
    ctx.shadowBlur = 10 * K; ctx.globalAlpha = k; ctx.fillStyle = '#FFF4F8'; ctx.fillText(str, x, y); ctx.restore();
  }
  function board(ctx, x, y, w, h) { G.rrect(ctx, x - w / 2, y - h / 2, w, h, 18 * K, { fill: '#15131F', lw: 3, seed: Math.round(x + y) }); ctx.fillStyle = '#3A3A44'; for (const dx of [-w / 2 + 24 * K, w / 2 - 24 * K]) { ctx.beginPath(); ctx.arc(x + dx, y - h / 2 + 22 * K, 6 * K, 0, 7); ctx.fill(); } }

  const SIGNS = [
    { t: () => ev.heart, x: 0.5, y: 0.20, w: 520, h: 360, color: PINK, draw: (ctx, x, y) => (c) => { c.beginPath(); const s = 120 * K; c.moveTo(x, y + s * 0.9); c.bezierCurveTo(x - s * 1.6, y - s * 0.2, x - s * 0.6, y - s * 1.3, x, y - s * 0.4); c.bezierCurveTo(x + s * 0.6, y - s * 1.3, x + s * 1.6, y - s * 0.2, x, y + s * 0.9); } },
    { t: () => ev.word, x: 0.5, y: 0.40, w: 640, h: 230, color: BLUE, text: '恋心', size: 150 },
    { t: () => ev.ring, x: 0.5, y: 0.585, w: 420, h: 330, color: GOLD, draw: (ctx, x, y) => (c) => { c.beginPath(); c.ellipse(x, y + 30 * K, 105 * K, 78 * K, 0, 0, Math.PI * 2); c.moveTo(x - 46 * K, y - 52 * K); c.lineTo(x, y - 110 * K); c.lineTo(x + 46 * K, y - 52 * K); c.lineTo(x, y - 20 * K); c.closePath(); } },
    { t: () => ev.price, x: 0.5, y: 0.745, w: 640, h: 190, color: RED, text: '¥2,000', size: 120 },
  ];

  function street(ctx, t) {
    const g = ctx.createLinearGradient(0, 0, 0, H); g.addColorStop(0, '#07060D'); g.addColorStop(1, '#141020'); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
    ctx.fillStyle = '#0D0B16'; ctx.fillRect(0, H * 0.86, W, H * 0.14); // wet pavement
    for (let i = 0; i < 70; i++) { // rain
      const x = (G.rnd(i, 1) * W + t * 60) % W, sp = 900 + 400 * G.rnd(i, 2), y = (G.rnd(i, 3) * H + t * sp) % H;
      ctx.strokeStyle = 'rgba(170,190,255,0.22)'; ctx.lineWidth = 2 * K; ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x - 6 * K, y + 34 * K); ctx.stroke();
    }
  }

  function signs(ctx, t, mirror) {
    for (const s of SIGNS) {
      const x = W * s.x, y = H * s.y, k = lit(t, s.t());
      if (!mirror) board(ctx, x, y, s.w * K, s.h * K);
      if (s.text) glowText(ctx, s.text, x, y, s.size, s.color, k);
      else glowStroke(ctx, s.draw(ctx, x, y), s.color, k, 11);
    }
  }

  function card(ctx, t) {
    const a = clamp((t - ev.card) / 0.5); ctx.save(); ctx.globalAlpha = a; ctx.fillStyle = '#07060D'; ctx.fillRect(0, 0, W, H);
    if (logoImg) { const s = 480 * K; ctx.shadowColor = GOLD; ctx.shadowBlur = 40 * K * lit(t, ev.card + 0.2); ctx.drawImage(logoImg, W / 2 - s / 2, H * 0.24, s, s); ctx.shadowBlur = 0; }
    const y0 = H * 0.24 + 560 * K;
    glowText(ctx, '全商品 一律 2,000円', W / 2, y0, 64, GOLD, lit(t, ev.card + 0.9));
    ctx.font = `500 ${40 * K}px ${JP}`; ctx.textAlign = 'center'; ctx.fillStyle = `rgba(242,234,219,${clamp((t - ev.card - 1.6) / 0.4)})`; ctx.fillText('ご購入はプロフィールのリンクから', W / 2, y0 + 110 * K);
    ctx.restore();
  }

  function captions(ctx, t) {
    for (const v of S.vo) { if (v.i === 4 || t < v.at || t > v.at + v.dur + 0.3) continue;
      const a = clamp((t - v.at) / 0.2) * (1 - clamp((t - v.at - v.dur - 0.1) / 0.2)); const y = H * 0.905;
      ctx.save(); ctx.globalAlpha = a; ctx.font = `500 ${44 * K}px ${JP}`; ctx.textAlign = 'center'; ctx.fillStyle = '#F2EADB'; ctx.shadowColor = '#000'; ctx.shadowBlur = 12 * K; ctx.fillText(v.text, W / 2, y); ctx.restore(); }
  }

  Studio.film({
    async init() { await Studio.loadFont('Shippori Mincho', 'assets/ShipporiMincho-SemiBold.ttf', 600); logoImg = await Studio.loadImage('assets/logo_circle.png'); },
    draw(ctx, t) {
      if (t < ev.card + 0.5) {
        street(ctx, t); signs(ctx, t, false);
        // reflection in the wet pavement
        ctx.save(); ctx.beginPath(); ctx.rect(0, H * 0.86, W, H * 0.14); ctx.clip(); ctx.translate(0, H * 1.72); ctx.scale(1, -1); ctx.globalAlpha = 0.25; signs(ctx, t, true); ctx.restore();
        captions(ctx, t);
      }
      if (t >= ev.card) card(ctx, t);
    },
    post: { paper: 0, vignette: 0.45, grain: 0.05 },
  });
})();
