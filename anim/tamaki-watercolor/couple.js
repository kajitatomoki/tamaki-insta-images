// Faceless, elegant storytelling for the gift films: two silhouettes from a distance, then a close-up of the real ring.
// Shared by tamaki-watercolor and tamaki-anime80s. Pure functions of t. Theme decides the colours.
(function () {
  const U = globalThis.U, G = globalThis.G;
  const { clamp, ease, lerp } = U;
  const C = {};

  // one silhouette: coat, legs, head; long hair for her. Drawn with plain fills so every part moves as one body.
  C.person = (ctx, { x, y, h, fill, rim, her = false, walk = 0, scarf = null, phone = 0, facing = 1 }) => {
    // fashion-plate proportions (about 8 heads): small head, long tailored coat, slim legs; smooth curves only
    const bob = walk ? Math.abs(Math.sin(walk * Math.PI)) * h * 0.01 : 0, top = y - h - bob;
    const hr = h * 0.058, hy = top + hr * 1.05, neckY = hy + hr * 1.15, shY = neckY + h * 0.02;
    const sw = h * (her ? 0.15 : 0.185), waistW = h * (her ? 0.1 : 0.15), hemW = h * (her ? 0.24 : 0.2);
    const hemY = y - h * (her ? 0.3 : 0.34), waistY = shY + h * 0.2;
    const sway = walk ? Math.sin(walk * Math.PI) : 0;
    ctx.save(); ctx.fillStyle = fill; ctx.strokeStyle = rim; ctx.lineWidth = Math.max(2, h * 0.004); ctx.lineJoin = ctx.lineCap = 'round';
    for (const sd of [-1, 1]) { // slim tapered legs and small shoes
      const off = sd * h * 0.032 + sd * sway * h * 0.035, lx = x + off;
      ctx.beginPath(); ctx.moveTo(lx - h * 0.024, hemY - h * 0.02); ctx.lineTo(lx + h * 0.024, hemY - h * 0.02); ctx.lineTo(lx + h * 0.014, y - h * 0.012); ctx.lineTo(lx - h * 0.014, y - h * 0.012); ctx.closePath(); ctx.fill();
      ctx.beginPath(); ctx.ellipse(lx + facing * h * 0.012, y - h * 0.008, h * 0.026, h * 0.01, 0, 0, Math.PI * 2); ctx.fill(); }
    ctx.beginPath(); // coat: shoulders → waist → flared hem, curved sides
    ctx.moveTo(x - sw / 2, shY + h * 0.012); ctx.quadraticCurveTo(x - sw / 2, shY - h * 0.006, x - sw * 0.3, shY - h * 0.01); ctx.lineTo(x + sw * 0.3, shY - h * 0.01); ctx.quadraticCurveTo(x + sw / 2, shY - h * 0.006, x + sw / 2, shY + h * 0.012);
    ctx.quadraticCurveTo(x + waistW / 2 + h * 0.01, waistY, x + waistW / 2, waistY); ctx.quadraticCurveTo(x + hemW / 2, hemY - h * 0.08, x + hemW / 2, hemY);
    ctx.quadraticCurveTo(x, hemY + h * 0.012, x - hemW / 2, hemY); ctx.quadraticCurveTo(x - hemW / 2, hemY - h * 0.08, x - waistW / 2, waistY); ctx.quadraticCurveTo(x - waistW / 2 - h * 0.01, waistY, x - sw / 2, shY + h * 0.012);
    ctx.closePath(); ctx.fill(); ctx.stroke();
    ctx.lineWidth = h * 0.034; ctx.strokeStyle = fill; // arms: soft sleeves close to the body
    for (const sd of [-1, 1]) { const swing = -sd * sway * h * 0.03; ctx.beginPath(); ctx.moveTo(x + sd * sw * 0.44, shY + h * 0.02); ctx.quadraticCurveTo(x + sd * sw * 0.62, waistY - h * 0.02, x + sd * sw * 0.5 + swing, waistY + h * 0.09); ctx.stroke(); }
    ctx.lineWidth = Math.max(2, h * 0.004); ctx.strokeStyle = rim;
    ctx.fillRect(x - h * 0.014, hy + hr * 0.6, h * 0.028, neckY - hy);
    if (her) { ctx.beginPath(); ctx.moveTo(x - hr * 0.95, hy - hr * 0.2); ctx.bezierCurveTo(x - hr * 1.25, hy + hr * 1.6, x - hr * 1.05, hy + hr * 2.4, x - hr * 0.5, hy + hr * 2.7); ctx.lineTo(x + hr * 0.5, hy + hr * 2.7); ctx.bezierCurveTo(x + hr * 1.05, hy + hr * 2.4, x + hr * 1.25, hy + hr * 1.6, x + hr * 0.95, hy - hr * 0.2); ctx.closePath(); ctx.fill(); }
    ctx.beginPath(); ctx.ellipse(x, hy, hr * 0.86, hr, 0, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
    if (scarf) { ctx.fillStyle = scarf; ctx.beginPath(); ctx.ellipse(x, shY - h * 0.002, sw * 0.26, h * 0.016, 0, 0, Math.PI * 2); ctx.fill();
      ctx.beginPath(); ctx.moveTo(x + facing * sw * 0.08, shY); ctx.lineTo(x + facing * sw * 0.2, shY); ctx.lineTo(x + facing * sw * 0.16, shY + h * 0.09); ctx.lineTo(x + facing * sw * 0.06, shY + h * 0.085); ctx.closePath(); ctx.fill(); }
    if (phone > 0) {
      const px = x + facing * sw * 0.2, py = shY + h * 0.06;
      const g = ctx.createRadialGradient(px, hy, 0, px, hy, h * 0.2); g.addColorStop(0, `rgba(190,225,255,${0.4 * phone})`); g.addColorStop(1, 'rgba(190,225,255,0)');
      ctx.fillStyle = g; ctx.fillRect(px - h * 0.22, hy - h * 0.2, h * 0.44, h * 0.44);
      ctx.fillStyle = `rgba(220,240,255,${phone})`; ctx.fillRect(px - h * 0.013, py - h * 0.022, h * 0.026, h * 0.044);
    }
    ctx.restore();
  };

  C.lamp = (ctx, x, y, h, t, color) => { // a street lamp with a soft pool of light
    const g = ctx.createRadialGradient(x, y - h, 0, x, y - h, h * 0.9); g.addColorStop(0, color.replace('A', '0.45')); g.addColorStop(1, color.replace('A', '0'));
    ctx.fillStyle = g; ctx.fillRect(x - h, y - h * 1.9, h * 2, h * 2);
    const pg = ctx.createRadialGradient(x, y, 0, x, y, h * 0.7); pg.addColorStop(0, color.replace('A', '0.25')); pg.addColorStop(1, color.replace('A', '0'));
    ctx.save(); ctx.scale(1, 0.25); ctx.fillStyle = pg; ctx.fillRect(x - h, (y - h * 0.7) * 4, h * 2, h * 1.4 * 4); ctx.restore();
    ctx.fillStyle = '#1B1A26'; ctx.fillRect(x - 5, y - h, 10, h); ctx.beginPath(); ctx.ellipse(x, y - h, 26, 14, 0, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = color.replace('A', '1'); ctx.beginPath(); ctx.ellipse(x, y - h + 8, 16, 7, 0, 0, Math.PI * 2); ctx.fill();
  };

  // the close-up: the real ring photo, slowly pushed in, a light sweep across it, sparkles when the box "opens"
  C.closeUp = (ctx, t, { t0, tOpen, img, bokeh, bg, frame, W, H, K }) => {
    const a = clamp((t - t0) / 0.35); if (a <= 0) return;
    ctx.save(); ctx.globalAlpha = a; ctx.fillStyle = bg; ctx.fillRect(0, 0, W, H);
    for (let i = 0; i < 22; i++) { const x = G.rnd(i, 61) * W, y = G.rnd(i, 62) * H, r = (40 + 90 * G.rnd(i, 63)) * K; const col = bokeh[i % bokeh.length];
      const gl = ctx.createRadialGradient(x, y, 0, x, y, r); gl.addColorStop(0, col.replace('A', String(0.28 + 0.12 * Math.sin(t * 1.3 + i)))); gl.addColorStop(1, col.replace('A', '0')); ctx.fillStyle = gl; ctx.fillRect(x - r, y - r, 2 * r, 2 * r); }
    if (img) {
      const z = 1 + 0.06 * clamp((t - t0) / 6), w = W * 0.84, h = w * 1.0, x = (W - w) / 2, y = H * 0.21;
      ctx.save(); ctx.beginPath(); ctx.roundRect(x, y, w, h, 28 * K); ctx.clip();
      const sw = img.width / z, sh = img.width / z, sx = (img.width - sw) / 2, sy = Math.max(0, (img.height - sh) / 2);
      ctx.drawImage(img, sx, sy, sw, sh, x, y, w, h);
      const ph = clamp((t - t0 - 0.6) / 1.6); const lx = x - w * 0.5 + ph * w * 2; // light sweep
      const lg = ctx.createLinearGradient(lx - w * 0.15, y, lx + w * 0.15, y + h); lg.addColorStop(0, 'rgba(255,255,255,0)'); lg.addColorStop(0.5, 'rgba(255,255,255,0.35)'); lg.addColorStop(1, 'rgba(255,255,255,0)'); ctx.fillStyle = lg; ctx.fillRect(x, y, w, h);
      const fl = t >= tOpen ? 0.7 * Math.exp(-(t - tOpen) * 9) : 0; if (fl > 0.01) { ctx.fillStyle = `rgba(255,252,240,${fl})`; ctx.fillRect(x, y, w, h); }
      ctx.restore();
      ctx.strokeStyle = frame; ctx.lineWidth = 3 * K; ctx.beginPath(); ctx.roundRect(x, y, w, h, 28 * K); ctx.stroke();
      if (t >= tOpen) for (let i = 0; i < 9; i++) { const k = t - tOpen - i * 0.12; if (k < 0) continue; const ang = G.rnd(i, 71) * Math.PI * 2, d = (0.18 + 0.3 * G.rnd(i, 72)) * w;
        const sx2 = W / 2 + Math.cos(ang) * d, sy2 = y + h * 0.5 + Math.sin(ang) * d * 0.8, s = (10 + 14 * G.rnd(i, 73)) * K * (0.6 + 0.4 * Math.sin(t * 5 + i));
        ctx.save(); ctx.globalAlpha = a * clamp(1 - k / 2.5); G.star(ctx, sx2, sy2, s, { fill: '#FFF4D6', seed: 80 + i }); ctx.restore(); }
    }
    ctx.restore();
  };

  globalThis.Couple = C;
})();
