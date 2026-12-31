// S5 (bars 11-12) HỌC TẬP: a spread read at one panel per beat; then its screentone lets go of the paper.
import { T, W, H, BEAT, TAU, clamp, lerp, inv, E, seg, spring, hit, keys, smooth, rng, noise1, C, rgba, shake, mod } from '../core.js';
import { layer, blit, viewBlur } from '../gl.js';
import { polyPath, clip, halftone, focusLines } from '../draw.js'; import { PANELS, PG, TITLE, panel, K, PAPER, GOLD, RED } from '../manga.js'; import * as Ty from '../type.js';
const A0 = T(11), OUT = T(12, 2), NS = 5;
export const LIFT = T(12, 4);
//  centre x, y, zoom, rotation — one stop per beat, last one is the whole spread
const cen = i => { const q = PANELS[i].q; return [q.reduce((s, p) => s + p[0], 0) / 4, q.reduce((s, p) => s + p[1], 0) / 4]; };
const STOP = [0, 1, 2, 3, 4].map((i, k) => [...cen(i), [1.92, 2.0, 1.94, 2.08, 1.98, 1.96][k], [-.05, .045, -.04, .05, -.045, .04][k]]); STOP.push([PG.w / 2, PG.h / 2, W / PG.w, 0]);
function view(t) {
  const k = clamp(Math.floor((t - A0) / BEAT), 0, NS), dt = (t - A0 - k * BEAT) / BEAT, drift = (i, d) => { const s = STOP[i]; return i === NS ? [s[0], s[1], s[2] * (1 + .012 * d), 0] : [s[0] + (i % 2 ? -26 : 26) * d, s[1], s[2] * (1 + .055 * d), s[3] * (1 - .35 * d)]; };
  let v = drift(k, dt); if (k > 0) { const a = drift(k - 1, 1), u = E.outExpo(clamp(dt / (k === NS ? 1.1 : .62))); v = v.map((q, i) => i === 2 ? Math.exp(lerp(Math.log(a[2]), Math.log(q), u)) : lerp(a[i], q, u)); if (k < NS) v[2] *= 1 - .22 * Math.sin(Math.PI * u) ** 2 * (u < .5 ? 1 : .6); }
  const s = shake(t, A0 + k * BEAT, 12, .08, 20); return { x: v[0], y: v[1], s: v[2], r: v[3], k, dt, sh: s };
}
export function page(x, t, k) {
  x.fillStyle = PAPER; x.fillRect(-400, -400, PG.w + 800, PG.h + 800);
  PANELS.forEach((p, i) => { if (i > k && k < NS) { x.fillStyle = '#fff'; x.fill(polyPath(p.q)); x.strokeStyle = K; x.lineWidth = 13; x.stroke(polyPath(p.q)); return; } panel(x, i, t, i < NS ? clamp((t - A0 - i * BEAT) / .30 + .15) : clamp((t - OUT) / .3)); });
  // title field: 100 x 75 = 7,500 dots
  const tp = polyPath(TITLE); clip(x, tp, () => { x.fillStyle = GOLD; x.fillRect(700, 500, 1500, 700); focusLines(x, 1450, 840, 330, 1100, 110, '#ffffff', 3 + (t * 12 | 0) % 3, { jitter: .35, width: .012, sq: .55 }); halftone(x, 790, 900, 2110, 1090, 21, K, (a, b) => clamp((b - 905) / 230), .5); });
  x.strokeStyle = K; x.lineWidth = 13; x.stroke(tp);
  const s = spring(t - OUT, 3.4, .46); if (s > 0) { x.save(); x.translate(1450, 822); x.scale(s * .86, s * .86); x.rotate(-.03); const r = Ty.run('HỌC TẬP', 'dela', 300, -6); for (const [dx, dy, c, lw] of [[14, 16, K, 34], [0, 0, K, 34], [0, 0, '#ffffff', 0]]) Ty.text(x, 'HỌC TẬP', 'dela', 300, dx, dy + 74, { align: 'center', track: -6, fill: c, stroke: lw ? c : null, lw }); x.restore(); }
  const e = E.outExpo(clamp((t - OUT - .16) / .4)); if (e > 0) { x.save(); x.translate(1450, 1036); x.rotate(-.03); const str = '30 CHƯƠNG TRÌNH ĐÀO TẠO', r = Ty.run(str, 'black', 66, 1), w = r.w + 60; x.beginPath(); x.rect(-w / 2, -70, w * e, 96); x.clip(); x.fillStyle = K; x.fillRect(-w / 2, -70, w, 96); Ty.text(x, str, 'black', 66, 0, 2, { align: 'center', track: 1, fill: '#ffffff', each: (c, g, i) => { if (i < 2) { c.fillStyle = GOLD; c.fill(g.p); return false; } } }); x.restore(); }
}
const VM = t => { const v = view(t); return new DOMMatrix().translate(W / 2 + v.sh[0], H / 2 + v.sh[1]).rotate(v.r * 180 / Math.PI).scale(v.s).translate(-v.x, -v.y); };
export function draw(t, target) {
  const v = view(t), l = layer('page'), x = l.ctx, m = VM(t); x.fillStyle = PAPER; x.fillRect(0, 0, W, H); x.setTransform(m); page(x, t, v.k); x.setTransform(1, 0, 0, 1, 0, 0);
  l.tex.needsUpdate = true; if (t - A0 - v.k * BEAT < .2 && v.k > 0) viewBlur(l.tex, target, VM, t); else blit(l, target);
  return { bloom: .08, th: .99, vig: .10, grain: .026, ca: .5 * hit(t, A0 + v.k * BEAT, .06), flash: [1, 1, 1, 1 - smooth(inv(A0, A0 + .13, t))], zb: .05 * hit(t, A0, .1) };
}
// darkness of the finished spread on a 100 x 75 grid, for the particles that carry on
export function dots() { const c = document.createElement('canvas'); c.width = 400; c.height = 300; const x = c.getContext('2d', { willReadFrequently: true }); x.scale(400 / PG.w, 300 / PG.h); page(x, LIFT, NS); const d = x.getImageData(0, 0, 400, 300).data, o = new Float32Array(7500); for (let j = 0; j < 75; j++) for (let i = 0; i < 100; i++) { let s = 0; for (let b = 0; b < 4; b++) for (let a = 0; a < 4; a++) { const q = ((j * 4 + b) * 400 + i * 4 + a) * 4; s += (d[q] * .3 + d[q + 1] * .59 + d[q + 2] * .11) / 255; } o[j * 100 + i] = 1 - s / 16; } return o; }
