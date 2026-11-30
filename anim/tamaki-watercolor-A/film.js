// THE FILM — a student boyfriend picks a ring for his girlfriend. Pure function of t.
(function () {
  const U = globalThis.U, G = globalThis.G, Ch = globalThis.Ch, S = globalThis.SCORE, Studio = globalThis.Studio, UI = globalThis.UI;
  const { ev, T } = S;
  const { clamp, lerp, ease } = U;
  const W = G.W, H = G.H, SAFE = G.SAFE;
  const GROUND = Math.round(H * 0.72);
  const K = W / 1080;
  const JP = '"Shippori Mincho", "IPAPMincho", serif';
  const GOLD = '#D4B67A', INK = '#0E0D0B', CREAM = '#F2EADB';
  let ringImg = null, logoImg = null;

  const BOY = { skin: '#F1C9A5', hair: '#2B2420', hairStyle: 'short', outfit: 'hoodie', shirt: '#3D5A80', bottoms: 'pants', shorts: '#2E2E38', build: 'slim', shoes: '#F2F2F2' };
  const GIRL = { skin: '#F4D2B6', hair: '#5A3A2A', hairStyle: 'long', outfit: 'dress', shirt: '#C8585A', bottoms: 'skirt', shorts: '#C8585A', build: 'slim', shoes: '#3A2A2A' };
  globalThis.CAST = { boy: { style: BOY }, girl: { style: GIRL } };

  function night(ctx, t) {
    const g = ctx.createLinearGradient(0, 0, 0, H);
    g.addColorStop(0, '#C9D6EA'); g.addColorStop(0.6, '#EBD9E4'); g.addColorStop(1, '#F6E6D6');
    ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
    for (let i = 0; i < 26; i++) { // warm city bokeh, slow breathing
      const x = (G.rnd(i, 1) * W), y = H * (0.18 + 0.4 * G.rnd(i, 2)), r = 18 + 40 * G.rnd(i, 3);
      const a = 0.10 + 0.08 * Math.sin(t * 0.9 + i);
      const gl = ctx.createRadialGradient(x, y, 0, x, y, r);
      gl.addColorStop(0, `rgba(255,${190 + (i % 3) * 20},120,${a})`); gl.addColorStop(1, 'rgba(255,200,120,0)');
      ctx.fillStyle = gl; ctx.fillRect(x - r, y - r, r * 2, r * 2);
    }
    G.poly(ctx, [[-20, GROUND], [W + 20, GROUND], [W + 20, H + 20], [-20, H + 20]], { fill: '#FBF7F2', lw: 4, seed: 4, hatch: { color: 'rgba(150,140,180,0.10)', gap: 12 } });
    // a small christmas tree on the left
    const tx = W * 0.16, ty = GROUND;
    G.poly(ctx, [[tx, ty - 360 * K], [tx - 110 * K, ty - 60 * K], [tx + 110 * K, ty - 60 * K]], { fill: '#2F6B4F', lw: 4, seed: 8 });
    G.rrect(ctx, tx - 16 * K, ty - 62 * K, 32 * K, 62 * K, 4, { fill: '#6B4A32', lw: 3, seed: 9 });
    for (let i = 0; i < 9; i++) { const u = G.rnd(i, 7), v = 0.2 + 0.75 * G.rnd(i, 8); const yy = ty - 360 * K + v * 300 * K; const half = v * 110 * K;
      const on = 0.5 + 0.5 * Math.sin(t * 3 + i * 1.7); ctx.fillStyle = `rgba(255,${200 + i * 5},120,${0.5 + 0.5 * on})`; ctx.beginPath(); ctx.arc(tx + (u * 2 - 1) * half * 0.8, yy, 7 * K, 0, 7); ctx.fill(); }
    G.star(ctx, tx, ty - 372 * K, 26 * K, { fill: GOLD, seed: 3 });
  }

  function snow(ctx, t) {
    for (let i = 0; i < 90; i++) {
      const sp = 40 + 60 * G.rnd(i, 4), x0 = G.rnd(i, 5) * W, ph = G.rnd(i, 6) * H;
      const y = (ph + t * sp) % (H + 40) - 20, x = x0 + Math.sin(t * 0.8 + i) * 20;
      ctx.fillStyle = 'rgba(255,255,255,0.95)'; ctx.beginPath(); ctx.arc(x, y, 4 + 4 * G.rnd(i, 9), 0, 7); ctx.fill(); ctx.strokeStyle='rgba(150,160,200,0.35)'; ctx.lineWidth=1.5; ctx.stroke();
    }
  }

  function bubble(ctx, t) { // his thought: the real ring photo, price under it
    const a = clamp((t - (ev.idea + 0.4)) / 0.5) * (1 - clamp((t - (ev.girlIn - 0.2)) / 0.4));
    if (a <= 0 || !ringImg) return;
    const bx = W * 0.5, by = SAFE.y + 220 * K, bw = 700 * K, bh = 520 * K;
    ctx.save(); ctx.globalAlpha = a;
    for (const [dx, dy, r] of [[80, 290, 16], [120, 250, 24]]) { ctx.fillStyle = CREAM; ctx.beginPath(); ctx.arc(W * 0.5 + dx * K, by + bh / 2 + dy * K - 160 * K, r * K, 0, 7); ctx.fill(); }
    G.rrect(ctx, bx - bw / 2, by - bh / 2, bw, bh, 40 * K, { fill: CREAM, lw: 4, seed: 12 });
    const shown = t >= ev.found;
    if (shown) {
      const p = 1;
      const iw = 560 * K * p, ih = 350 * K * p;
      ctx.save(); ctx.beginPath(); ctx.rect(bx - iw / 2, by - bh / 2 + 40 * K, iw, ih); ctx.clip();
      ctx.drawImage(ringImg, 0, 120, ringImg.width, ringImg.width * 0.75, bx - iw / 2, by - bh / 2 + 40 * K, iw, ih); ctx.restore();
      G.text(ctx, '全商品 一律 2,000円', bx, by + bh / 2 - 60 * K, { size: 46 * K, fam: JP, color: INK, align: 'center', alpha: clamp((t - ev.found - 0.2) / 0.3) });
      const f = Math.exp(-(t - ev.found) * 6);
      if (f > 0.02) G.rays(ctx, bx, by - 40 * K, { n: 14, r0: 200 * K, r1: 330 * K, color: GOLD, lw: 6, alpha: f, spin: 0 });
      const fl = Math.exp(-(t - ev.found) * 14); if (fl > 0.02) { ctx.fillStyle = `rgba(255,250,235,${0.8 * fl})`; ctx.fillRect(bx - bw / 2, by - bh / 2, bw, bh); }
    } else {
      G.text(ctx, '…？', bx, by + 20 * K, { size: 90 * K, fam: JP, color: INK, align: 'center' });
    }
    ctx.restore();
  }

  function giftBox(ctx, x, y, t) { // small red box; the lid lifts at ev.open and the ring sparkles
    const s = 95 * K;
    const open = clamp((t - ev.open) / 0.25);
    G.rrect(ctx, x - s / 2, y - s * 0.7, s, s * 0.7, 6, { fill: '#B8403A', lw: 3, seed: 21 });
    if (open > 0) {
      ctx.fillStyle = '#F7F1E6'; ctx.fillRect(x - s * 0.38, y - s * 0.66, s * 0.76, s * 0.3);
      ctx.strokeStyle = '#E8E3EA'; ctx.lineWidth = 6 * K; ctx.beginPath(); ctx.arc(x, y - s * 0.66, 14 * K, Math.PI, 0); ctx.stroke();
      G.star(ctx, x, y - s * 0.8, 14 * K, { fill: '#E04B5A', seed: 5 });
      const f = Math.exp(-(t - ev.open) * 4);
      G.rays(ctx, x, y - s * 0.8, { n: 16, r0: 40 * K, r1: (90 + 120 * (1 - f)) * K, color: GOLD, lw: 5, alpha: 0.4 + 0.6 * f, spin: t * 0.4 });
      for (let i = 0; i < 6; i++) { const ang = i * 1.05 + t; G.star(ctx, x + Math.cos(ang) * 120 * K, y - s - 60 * K + Math.sin(ang) * 70 * K, (10 + 6 * Math.sin(t * 5 + i)) * K, { fill: '#FFF1C9', seed: 40 + i }); }
    }
    ctx.save(); ctx.translate(x - s / 2, y - s * 0.7); ctx.rotate(-1.2 * open);
    G.rrect(ctx, 0, -s * 0.22, s, s * 0.22, 6, { fill: '#C9504A', lw: 3, seed: 22 });
    ctx.fillStyle = GOLD; ctx.fillRect(s * 0.44, -s * 0.22, s * 0.12, s * 0.22); ctx.restore();
  }

  function people(ctx, t) { // two faceless silhouettes; the gift moment is told by the close-up of the real ring
    const Cp = globalThis.Couple, h = 640 * K;
    Cp.lamp(ctx, W * 0.66, GROUND, 720 * K, t, 'rgba(255,214,150,A)');
    const bx = t < ev.girlIn ? W * 0.5 : lerp(W * 0.5, W * 0.4, ease.inOutQuad(clamp((t - ev.girlIn) / 1.2)));
    Cp.person(ctx, { x: bx, y: GROUND, h, fill: '#3E4766', rim: 'rgba(255,236,210,0.55)', scarf: '#C9A86A', phone: t >= ev.idea && t < ev.yes ? clamp((t - ev.idea) / 0.3) : 0, facing: 1 });
    if (t >= ev.girlIn) {
      const k = clamp((t - ev.girlIn) / 1.6), gx = lerp(W + 160 * K, W * 0.62, ease.outCubic(k));
      Cp.person(ctx, { x: gx, y: GROUND, h: h * 0.93, fill: '#3E4766', rim: 'rgba(255,236,210,0.55)', her: true, scarf: '#D9707A', walk: k < 1 ? (t - ev.girlIn) * 2.2 : 0, facing: -1 });
    }
  }

  function captions(ctx, t) { // the narration, on screen
    for (const v of S.vo) {
      if (t < v.at - 0.05 || t > v.at + v.dur + 0.35 || v.i === 4) continue;
      const a = clamp((t - v.at + 0.05) / 0.2) * (1 - clamp((t - v.at - v.dur - 0.15) / 0.2));
      const y = H * 0.765, size = 46 * K, w = G.measure(ctx, v.text, size, JP) + 70 * K;
      ctx.save(); ctx.globalAlpha = a * 0.75; ctx.fillStyle = INK; U.rr ? null : null;
      ctx.beginPath(); ctx.roundRect ? ctx.roundRect(W / 2 - w / 2, y - size * 1.05, w, size * 1.7, 18 * K) : ctx.rect(W / 2 - w / 2, y - size * 1.05, w, size * 1.7); ctx.fill(); ctx.restore();
      G.text(ctx, v.text, W / 2, y, { size, fam: JP, color: CREAM, align: 'center', alpha: a, boil: false });
    }
  }

  function card(ctx, t) {
    const a = clamp((t - ev.card) / 0.5);
    ctx.save(); ctx.globalAlpha = a; ctx.fillStyle = INK; ctx.fillRect(0, 0, W, H);
    if (logoImg) { const s = 520 * K * (0.96 + 0.04 * ease.outCubic(a)); ctx.drawImage(logoImg, W / 2 - s / 2, H * 0.24, s, s); }
    const y0 = H * 0.24 + 600 * K;
    G.text(ctx, '〜手の届く贅沢を〜', W / 2, y0, { size: 44 * K, fam: JP, color: GOLD, align: 'center', alpha: clamp((t - ev.card - 0.5) / 0.5), boil: false });
    G.text(ctx, '全商品 一律 2,000円', W / 2, y0 + 110 * K, { size: 64 * K, fam: JP, color: CREAM, align: 'center', alpha: clamp((t - ev.card - 1.2) / 0.5), boil: false });
    G.text(ctx, 'ご購入はプロフィールのリンクから', W / 2, y0 + 200 * K, { size: 40 * K, fam: JP, color: CREAM, align: 'center', alpha: clamp((t - ev.card - 2.0) / 0.5), boil: false });
    ctx.restore();
  }

  Studio.film({
    async init() {
      await Studio.loadFont('Shippori Mincho', 'assets/ShipporiMincho-SemiBold.ttf', 600);
      ringImg = await Studio.loadImage('assets/ring.jpg');
      logoImg = await Studio.loadImage('assets/logo_circle.png');
    },
    draw(ctx, t) {
      if (t < ev.card + 0.5) {
        night(ctx, t); snow(ctx, t); { const prev = G.style; G.style = Object.assign({}, prev, { wash: false, amp: 0.3, lw: 0.8, boilFps: 12 }); people(ctx, t); G.style = prev; } bubble(ctx, t); captions(ctx, t);
        globalThis.Couple.closeUp(ctx, t, { t0: ev.give, tOpen: ev.open, img: ringImg, bokeh: ['rgba(255,190,200,A)','rgba(255,220,160,A)','rgba(200,210,255,A)'], bg: '#F3E6E6', frame: 'rgba(201,168,106,0.8)', W, H, K });
        if (t >= ev.give) captions(ctx, t);
      }
      if (t >= ev.card) card(ctx, t);
      globalThis.ProfilePing(ctx, t, { t0: ev.ping, W, H, K });
    },
    post: (t) => (t >= ev.card ? { paper: 0.2, vignette: 0.2, grain: 0.03 } : { paper: 0.7, vignette: 0.2, grain: 0.04 }),
  });
})();
