// Foreground foliage that sweeps the lens: the cut hides inside a leaf.
import { W, H, TAU, lerp, clamp, rng, inv, E, rgba } from './core.js';
import { clip, ink } from './draw.js';
export function leaf(ctx, L, wd, lit, shd, line, bend = .18, veins = 7) {      // base at origin, pointing along +x
  const p = new Path2D(), h = wd / 2, m = u => -bend * L * Math.sin(Math.PI * u) * .5;
  const e = (u, s) => m(u) + s * h * Math.sin(Math.PI * u ** .82) ** .85;
  p.moveTo(0, 0); for (let i = 1; i <= 26; i++) p.lineTo(L * i / 26, e(i / 26, -1)); for (let i = 25; i >= 0; i--) p.lineTo(L * i / 26, e(i / 26, 1)); p.closePath();
  ctx.fillStyle = shd; ctx.fill(p);
  clip(ctx, p, () => { ctx.fillStyle = lit; ctx.beginPath(); ctx.moveTo(0, 0); for (let i = 0; i <= 26; i++) ctx.lineTo(L * i / 26, m(i / 26)); ctx.lineTo(L, -h * 3); ctx.lineTo(0, -h * 3); ctx.fill();
    ctx.strokeStyle = rgba('#ffffff', .16); ctx.lineWidth = Math.max(1.5, wd * .012); for (let i = 1; i <= veins; i++) { const u = i / (veins + 1); for (const s of [-1, 1]) { ctx.beginPath(); ctx.moveTo(L * u, m(u)); ctx.quadraticCurveTo(L * (u + .06), m(u) + s * h * .5, L * (u + .16), m(u) + s * h * 1.05); ctx.stroke(); } } });
  ctx.beginPath(); for (let i = 0; i <= 26; i++) { const u = i / 26; i ? ctx.lineTo(L * u, m(u)) : ctx.moveTo(0, 0); } ctx.strokeStyle = line; ctx.lineWidth = wd * .028; ctx.stroke(); ctx.lineWidth = wd * .014; ctx.stroke(p);
}
const LV = (() => { const r = rng(2024), o = []; for (let j = 0; j < 5; j++) for (let i = 0; i < 9; i++) o.push({ x: lerp(-150, W + 150, (i + .5 + (r() - .5) * .7) / 9), y: lerp(-80, H + 80, (j + .5 + (r() - .5) * .8) / 5), L: 620 + r() * 560, w: 230 + r() * 190, a: r() * TAU, v: .75 + r() * .8, s: (r() - .5) * 2.4, k: r(), z: r() }); return o.sort((a, b) => a.z - b.z); })();
// mid = instant of full cover; half = seconds to sweep in and out
export function foliage(ctx, t, mid, half) {
  const u = (t - mid) / half; if (Math.abs(u) >= 1) return;
  const s = Math.sign(u) * Math.abs(u) ** 1.5;
  for (const l of LV) {
    const x = l.x - s * 3400 * l.v, y = l.y + s * 260 * (l.k - .5), a = l.a + l.s * s; if (x < -1300 || x > W + 1300) continue;
    const d = l.z, c = l.k; ctx.save(); ctx.translate(x, y); ctx.rotate(a); ctx.translate(-l.L / 2, 0);
    leaf(ctx, l.L, l.w, d < .4 ? '#0f5648' : c < .5 ? '#3f9a4a' : '#7cc052', d < .4 ? '#0a3a3c' : c < .5 ? '#1f6f4d' : '#3a8f49', '#062a2e'); ctx.restore();
  }
}
