// 「プロフィールを参照」: pops in with a "ピコーン", then blinks and bobs gently so the eye goes to the profile link.
(function () {
  const U = globalThis.U;
  globalThis.ProfilePing = (ctx, t, { t0, W, H, K, gold = '#D4B67A', cream = '#F2EADB', font = '"Shippori Mincho", serif', y = 0.745 }) => {
    if (t < t0) return;
    const a = t - t0, pop = U.ease.outBack(U.clamp(a / 0.35), 3);
    const bob = Math.sin(a * Math.PI * 2 / 1.2) * 8 * K;              // gentle up-and-down
    const blink = a < 0.35 ? 1 : (Math.floor((a - 0.35) / 0.45) % 2 === 0 ? 1 : 0.55); // ピコーン blink
    const glow = Math.exp(-((a % 0.9)) * 5);                            // a glow pulse every 0.9 s
    const cx = W / 2, cy = H * y + bob, w = 620 * K, h = 116 * K;
    ctx.save(); ctx.translate(cx, cy); ctx.scale(pop, pop); ctx.globalAlpha = blink;
    ctx.shadowColor = gold; ctx.shadowBlur = (18 + 40 * glow) * K;
    ctx.fillStyle = 'rgba(14,13,11,0.85)'; ctx.strokeStyle = gold; ctx.lineWidth = 4 * K;
    ctx.beginPath(); ctx.roundRect(-w / 2, -h / 2, w, h, h / 2); ctx.fill(); ctx.stroke(); ctx.shadowBlur = 0;
    ctx.font = `600 ${52 * K}px ${font}`; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillStyle = cream;
    ctx.fillText('プロフィールを参照', -18 * K, 2 * K);
    const ax = w / 2 - 62 * K, ay = -4 * K - Math.abs(Math.sin(a * Math.PI * 2 / 0.9)) * 10 * K; // a little arrow that hops up
    ctx.fillStyle = gold; ctx.beginPath(); ctx.moveTo(ax, ay - 22 * K); ctx.lineTo(ax + 18 * K, ay); ctx.lineTo(ax + 7 * K, ay); ctx.lineTo(ax + 7 * K, ay + 22 * K); ctx.lineTo(ax - 7 * K, ay + 22 * K); ctx.lineTo(ax - 7 * K, ay); ctx.lineTo(ax - 18 * K, ay); ctx.closePath(); ctx.fill();
    ctx.restore();
  };
})();
