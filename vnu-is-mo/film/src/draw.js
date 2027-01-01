// Cel-animation ink kit on Canvas2D: smooth shapes, tapered pen lines, hair ribbons, manga tones.
import { lerp, clamp, TAU, rng } from './core.js';

// Catmull-Rom -> cubic Bezier path (tension 0..1, .5 = classic)
export function curvePath(pts, closed = false, k = .5, path = new Path2D(), move = true) {
  const n = pts.length, g = i => closed ? pts[(i + n) % n] : pts[clamp(i, 0, n - 1)];
  if (move) path.moveTo(pts[0][0], pts[0][1]);
  for (let i = 0; i < (closed ? n : n - 1); i++) {
    const a = g(i - 1), b = g(i), c = g(i + 1), d = g(i + 2), s = k / 3 * 2;
    path.bezierCurveTo(b[0] + (c[0] - a[0]) * s / 2, b[1] + (c[1] - a[1]) * s / 2, c[0] - (d[0] - b[0]) * s / 2, c[1] - (d[1] - b[1]) * s / 2, c[0], c[1]);
  }
  if (closed) path.closePath();
  return path;
}
export const polyPath = (pts, closed = true) => { const p = new Path2D(); pts.forEach((q, i) => i ? p.lineTo(q[0], q[1]) : p.moveTo(q[0], q[1])); if (closed) p.closePath(); return p; };
// sample a smooth curve through points
export function sample(pts, n = 40) {
  const o = [], m = pts.length - 1;
  for (let j = 0; j <= n; j++) {
    const x = j / n * m, i = Math.min(m - 1, Math.floor(x)), f = x - i, a = pts[Math.max(0, i - 1)], b = pts[i], c = pts[i + 1], d = pts[Math.min(m, i + 2)];
    o.push([0, 1].map(k => .5 * (2 * b[k] + (c[k] - a[k]) * f + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * f * f + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * f ** 3)));
  }
  return o;
}
export function normals(p) {
  return p.map((q, i) => { const a = p[Math.max(0, i - 1)], b = p[Math.min(p.length - 1, i + 1)], dx = b[0] - a[0], dy = b[1] - a[1], l = Math.hypot(dx, dy) || 1; return [-dy / l, dx / l]; });
}
// pen line: width follows a profile function w(u)
export function ink(ctx, pts, w, color, { n = 36, prof = u => Math.sin(Math.PI * clamp(u, .02, .98)) ** .6, smoothPts = true } = {}) {
  const p = smoothPts ? sample(pts, n) : pts, nm = normals(p), m = p.length - 1, L = [], R = [];
  p.forEach((q, i) => { const h = w * prof(i / m) / 2; L.push([q[0] + nm[i][0] * h, q[1] + nm[i][1] * h]); R.push([q[0] - nm[i][0] * h, q[1] - nm[i][1] * h]); });
  ctx.fillStyle = color; ctx.beginPath(); L.forEach((q, i) => i ? ctx.lineTo(q[0], q[1]) : ctx.moveTo(q[0], q[1])); for (let i = R.length - 1; i >= 0; i--) ctx.lineTo(R[i][0], R[i][1]); ctx.closePath(); ctx.fill();
}
// ribbon path around a centre line; returns {path, L, R, mid}
export function ribbon(pts, w, prof, n = 28) {
  const p = sample(pts, n), nm = normals(p), L = [], R = [];
  p.forEach((q, i) => { const h = w * prof(i / n) / 2; L.push([q[0] + nm[i][0] * h, q[1] + nm[i][1] * h]); R.push([q[0] - nm[i][0] * h, q[1] - nm[i][1] * h]); });
  return { path: polyPath([...L, ...R.reverse()]), mid: p, nm };
}

export function star4(ctx, x, y, r, color, rot = 0, pinch = .12) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.fillStyle = color; ctx.beginPath();
  for (let i = 0; i < 4; i++) { const a = i * TAU / 4, b = a + TAU / 8; ctx.lineTo(Math.cos(a) * r, Math.sin(a) * r); ctx.quadraticCurveTo(Math.cos(b) * r * pinch, Math.sin(b) * r * pinch, Math.cos(a + TAU / 4) * r, Math.sin(a + TAU / 4) * r); }
  ctx.fill(); ctx.restore();
}
// a glint: four needles of light and hardly any body
export function glint(ctx, x, y, r, color, rot = 0, w = .05) { ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.fillStyle = color; ctx.beginPath(); ctx.moveTo(r, 0); for (let i = 0; i < 4; i++) { ctx.quadraticCurveTo(r * .16, r * w * .62, r * w, r * w); ctx.quadraticCurveTo(r * w * .62, r * .16, 0, r); ctx.rotate(Math.PI / 2); } ctx.fill(); ctx.restore(); }
// radial focus lines (shūchūsen): triangles from the frame edge to an uneven inner rim
export function focusLines(ctx, cx, cy, r0, r1, n, color, seed = 1, { jitter = .25, width = .012, sq = 1 } = {}) {
  const r = rng(seed); ctx.fillStyle = color; ctx.beginPath();
  for (let i = 0; i < n; i++) {
    const a = (i + r()) / n * TAU, w = width * (.3 + r() * 1.4), q = r0 * (1 + (r() - .5) * 2 * jitter), c = Math.cos, s = Math.sin;
    ctx.moveTo(cx + c(a) * q, cy + s(a) * q * sq); ctx.lineTo(cx + c(a - w) * r1, cy + s(a - w) * r1); ctx.lineTo(cx + c(a + w) * r1, cy + s(a + w) * r1); ctx.closePath();
  }
  ctx.fill();
}
export function speedLines(ctx, w, h, n, color, seed, t, { ang = 0, lmin = 200, lmax = 900, tmin = 1, tmax = 7, v = 5000 } = {}) {
  const r = rng(seed); ctx.save(); ctx.translate(w / 2, h / 2); ctx.rotate(ang); ctx.fillStyle = color; const D = Math.hypot(w, h);
  for (let i = 0; i < n; i++) {
    const y = (r() - .5) * D, l = lerp(lmin, lmax, r()), th = lerp(tmin, tmax, r() ** 2), sp = v * (.7 + r() * .6), span = D + l * 2, x = D / 2 + l - ((r() * span + t * sp) % span);
    ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x + l * .8, y - th / 2); ctx.lineTo(x + l, y); ctx.lineTo(x + l * .8, y + th / 2); ctx.closePath(); ctx.fill();
  }
  ctx.restore();
}
// halftone field; size(x,y) in 0..1
export function halftone(ctx, x0, y0, x1, y1, step, color, size, ang = Math.PI / 4) {
  ctx.fillStyle = color; ctx.beginPath(); const c = Math.cos(ang), s = Math.sin(ang), cx = (x0 + x1) / 2, cy = (y0 + y1) / 2, R = Math.hypot(x1 - x0, y1 - y0) / 2;
  for (let u = -R; u <= R; u += step) for (let v = -R; v <= R; v += step) {
    const x = cx + u * c - v * s, y = cy + u * s + v * c; if (x < x0 - step || x > x1 + step || y < y0 - step || y > y1 + step) continue;
    const r = clamp(size(x, y)) * step * .72; if (r > .4) { ctx.moveTo(x + r, y); ctx.arc(x, y, r, 0, TAU); }
  }
  ctx.fill();
}
export const clip = (ctx, path, fn, rule = 'nonzero') => { ctx.save(); ctx.clip(path, rule); fn(); ctx.restore(); };
export const lin = (ctx, x0, y0, x1, y1, stops) => { const g = ctx.createLinearGradient(x0, y0, x1, y1); stops.forEach(([o, c]) => g.addColorStop(o, c)); return g; };
export const rad = (ctx, x, y, r0, r1, stops) => { const g = ctx.createRadialGradient(x, y, r0, x, y, r1); stops.forEach(([o, c]) => g.addColorStop(o, c)); return g; };
// flat two-tone fill: the lit shape is the same shape moved toward the light, inside its own outline
export function cel(ctx, p, lit, shd, dx, dy, line, lw) { if (lw) { ctx.strokeStyle = line; ctx.lineWidth = lw * 2; ctx.lineJoin = 'round'; ctx.stroke(p); } ctx.fillStyle = shd; ctx.fill(p); ctx.save(); ctx.clip(p); ctx.translate(dx, dy); ctx.fillStyle = lit; ctx.fill(p); ctx.restore(); }
