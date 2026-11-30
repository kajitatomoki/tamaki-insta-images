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

  const BOY = { skin: '#F4C9A8', hair: '#3A1F5C', hairStyle: 'quiff', outfit: 'hoodie', shirt: '#2D8FD6', bottoms: 'pants', shorts: '#2E2E38', build: 'slim', shoes: '#F2F2F2' };
  const GIRL = { skin: '#F7D3BC', hair: '#2A1A4A', hairStyle: 'long', outfit: 'dress', shirt: '#FF4F8B', bottoms: 'skirt', shorts: '#C8585A', build: 'slim', shoes: '#3A2A2A' };
  globalThis.CAST = { boy: { style: BOY }, girl: { style: GIRL } };

  let plate = null;
  function makePlate() { // painted once: violet-to-magenta sky, skyline with glowing gold windows, a wet street
    const c = document.createElement('canvas'); c.width = W; c.height = H; const x = c.getContext('2d');
    const g = x.createLinearGradient(0, 0, 0, H); g.addColorStop(0, '#1B1240'); g.addColorStop(0.45, '#4A1F6B'); g.addColorStop(0.62, '#C2457A'); g.addColorStop(0.72, '#F08A6A'); x.fillStyle = g; x.fillRect(0, 0, W, H);
    for (let i = 0; i < 5; i++) { const cg = x.createRadialGradient(W * G.rnd(i, 41), H * (0.12 + 0.25 * G.rnd(i, 42)), 0, W * G.rnd(i, 41), H * (0.12 + 0.25 * G.rnd(i, 42)), 260 * K); cg.addColorStop(0, 'rgba(255,170,200,0.18)'); cg.addColorStop(1, 'rgba(255,170,200,0)'); x.fillStyle = cg; x.fillRect(0, 0, W, H); }
    let bx = -20 * K; let i = 0;
    while (bx < W) { const bw = (70 + 110 * G.rnd(i, 43)) * K, bh = (260 + 520 * G.rnd(i, 44)) * K, top = GROUND - bh;
      x.fillStyle = i % 2 ? '#1A1433' : '#241A45'; x.fillRect(bx, top, bw, bh);
      for (let wy = top + 18 * K; wy < GROUND - 20 * K; wy += 26 * K) for (let wx = bx + 10 * K; wx < bx + bw - 14 * K; wx += 20 * K)
        if (G.rnd(Math.round(wx), Math.round(wy)) > 0.55) { x.fillStyle = G.rnd(Math.round(wy), Math.round(wx)) > 0.8 ? '#7FE3FF' : '#FFD27A'; x.fillRect(wx, wy, 9 * K, 12 * K); }
      bx += bw + 6 * K; i++; }
    const sg = x.createLinearGradient(0, GROUND, 0, H); sg.addColorStop(0, '#2A1E4A'); sg.addColorStop(1, '#0F0A20'); x.fillStyle = sg; x.fillRect(0, GROUND, W, H - GROUND);
    x.save(); x.globalAlpha = 0.35; x.translate(0, GROUND * 2); x.scale(1, -1); x.drawImage(c, 0, 0, W, GROUND, 0, 0, W, GROUND); x.restore(); // wet street reflection
    for (let k2 = 0; k2 < 14; k2++) { x.fillStyle = 'rgba(15,10,32,0.35)'; x.fillRect(0, GROUND + k2 * 22 * K, W, 6 * K); }
    return c;
  }
  function night(ctx, t) {
    if (!plate) plate = makePlate();
    const pan = -18 * K * (t / S.DURATION); ctx.drawImage(plate, pan, 0, W + 40 * K, H);
    // a light band sweeps across the scene every bar: "move light, not drawings"
    const ph = (t / (S.BEAT * 4)) % 1; const lx = -W * 0.5 + ph * W * 2;
    const lg = ctx.createLinearGradient(lx - 160 * K, 0, lx + 160 * K, 0); lg.addColorStop(0, 'rgba(255,120,200,0)'); lg.addColorStop(0.5, 'rgba(255,120,200,0.10)'); lg.addColorStop(1, 'rgba(255,120,200,0)');
    ctx.fillStyle = lg; ctx.fillRect(0, 0, W, H);
  }

  function snow(ctx, t) {
    for (let i = 0; i < 90; i++) {
      const sp = 40 + 60 * G.rnd(i, 4), x0 = G.rnd(i, 5) * W, ph = G.rnd(i, 6) * H;
      const y = (ph + t * sp) % (H + 40) - 20, x = x0 + Math.sin(t * 0.8 + i) * 20;
      ctx.fillStyle = 'rgba(255,255,255,0.85)'; ctx.beginPath(); ctx.arc(x, y, 3 + 3 * G.rnd(i, 9), 0, 7); ctx.fill();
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

  function people(ctx, t) {
    const bx = t < ev.girlIn ? W * 0.5 : lerp(W * 0.5, W * 0.3, ease.inOutQuad(clamp((t - ev.girlIn) / 1.2)));
    const o = { x: bx, y: GROUND, s: 1.5 * K, pose: 'stand', style: BOY, eyes: 'normal', mouth: 'flat' };
    if (t < ev.idea) { o.gesture = 'think'; o.brows = 'worried'; o.mouth = 'wavy'; o.look = -0.3; o.lookY = -0.6; }
    else if (t < ev.yes) { o.gesture = 'phone'; o.lookY = 0.3; o.brows = t > ev.found ? 'up' : 'neutral'; o.eyes = t > ev.found ? 'wide' : 'normal'; }
    else if (t < ev.give) { o.gesture = 'thumbsUp'; o.mouth = 'grin'; o.eyes = 'happy'; }
    else { o.handR = [150, -260]; o.mouth = 'smile'; o.blush = 0.6; o.look = 1; }
    Ch.person(ctx, o);
    if (t >= ev.give) giftBox(ctx, bx + 225 * K, GROUND - 375 * K, t);
    if (t >= ev.girlIn) {
      const gx = lerp(W + 200 * K, W * 0.74, ease.outCubic(clamp((t - ev.girlIn) / 1.6)));
      const walking = t < ev.girlIn + 1.6;
      const g = { x: gx, y: GROUND, s: 1.42 * K, style: GIRL, look: -1, eyes: 'normal', mouth: 'smile' };
      if (walking) Object.assign(g, Ch.walk(t, { x0: W + 200 * K, speed: -260 * K, t0: ev.girlIn, s: 1.42 * K }), { x: gx });
      else g.pose = 'stand';
      if (t >= ev.open) { const k = t - ev.open; g.eyes = k < 0.8 ? 'wide' : 'happy'; g.mouth = k < 0.8 ? 'o' : 'grin'; g.blush = 0.9; if (k > 1.0) { const c = 0.5 + 0.5 * Math.cos((k - 1.0) * 2 * Math.PI * 1.6); const gap = 8 + 34 * c; g.handL = [-gap, -232]; g.handR = [gap, -232]; } }
      Ch.person(ctx, g);
      if (t >= ev.open + 1.0) for (let i = 0; i < 3; i++) { const k = (t - ev.open - 1.0 - i * 0.4); if (k < 0) continue; const yy = GROUND - 840 * K - (k % 2.2) * 120 * K; G.heart(ctx, gx + (i - 1) * 70 * K, yy, 0.9 * K); }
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

  function title(ctx, t) {
    const a = clamp((t - 0.3) / 0.4) * (1 - clamp((t - S.T(1, 2)) / 0.4)); if (a <= 0) return;
    const flick = Math.floor(t * 12) % 7 === 0 && t < 1.2 ? 0.4 : 1;
    ctx.save(); ctx.globalAlpha = a * flick; ctx.translate(W / 2, SAFE.y + 170 * K); ctx.transform(1, 0, -0.18, 1, 0, 0);
    ctx.font = `900 italic ${120 * K}px "Arial Black", Impact, sans-serif`; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    const cg = ctx.createLinearGradient(0, -70 * K, 0, 70 * K); cg.addColorStop(0, '#9FE8FF'); cg.addColorStop(0.48, '#FFFFFF'); cg.addColorStop(0.52, '#7A4CC8'); cg.addColorStop(0.75, '#FF6FAE'); cg.addColorStop(1, '#FFD27A');
    ctx.lineWidth = 16 * K; ctx.strokeStyle = '#1A0F33'; ctx.strokeText('MERRY XMAS', 0, 0); ctx.shadowColor = '#FF4FA0'; ctx.shadowBlur = 30 * K; ctx.lineWidth = 5 * K; ctx.strokeStyle = '#FF4FA0'; ctx.strokeText('MERRY XMAS', 0, 0);
    ctx.shadowBlur = 0; ctx.fillStyle = cg; ctx.fillText('MERRY XMAS', 0, 0); ctx.restore();
  }
  function crt(ctx, t) { // videotape on a CRT: scanlines, faint RGB fringe, noise band
    ctx.save(); ctx.fillStyle = 'rgba(0,0,0,0.16)'; for (let y = 0; y < H; y += 4) ctx.fillRect(0, y, W, 1.5);
    ctx.globalCompositeOperation = 'lighter'; ctx.globalAlpha = 0.05; ctx.fillStyle = '#ff2050'; ctx.fillRect(2, 0, W, H); ctx.fillStyle = '#20a0ff'; ctx.fillRect(-2, 0, W, H);
    ctx.globalCompositeOperation = 'source-over'; ctx.globalAlpha = 1;
    const by = ((t * 0.37) % 1.2) * H; const ng = ctx.createLinearGradient(0, by - 30, 0, by + 30); ng.addColorStop(0, 'rgba(255,255,255,0)'); ng.addColorStop(0.5, 'rgba(255,255,255,0.05)'); ng.addColorStop(1, 'rgba(255,255,255,0)'); ctx.fillStyle = ng; ctx.fillRect(0, by - 30, W, 60);
    ctx.restore();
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
        night(ctx, t); snow(ctx, t); const t12 = Math.floor(t * 12) / 12; people(ctx, t12); bubble(ctx, t); title(ctx, t); captions(ctx, t);
        const f = t >= ev.open ? 0.5 * Math.exp(-(t - ev.open) * 10) : 0;
        if (f > 0.01) { ctx.fillStyle = `rgba(255,248,230,${f})`; ctx.fillRect(0, 0, W, H); }
      }
      if (t >= ev.card) card(ctx, t);
      crt(ctx, t);
    },
    post: { paper: 0, vignette: 0.5, grain: 0.06 },
  });
})();
