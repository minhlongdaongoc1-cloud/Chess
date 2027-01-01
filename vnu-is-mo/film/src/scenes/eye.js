// S1 (bars 1-4): the eye opens; iris becomes the O of "MỞ"; we fall through the pupil.
import { T, W, H, BEAT, TAU, clamp, lerp, inv, E, seg, spring, hit, keys, smooth, smoother, rng, fbm1, noise1, amp, C, rgba, mixHex } from '../core.js';
import { layer } from '../gl.js';
import { curvePath, polyPath, sample, normals, ink, ribbon, glint, clip, lin, rad } from '../draw.js';
import * as Ty from '../type.js'; import { lac } from '../lac.js'; import * as FA from '../g3/face.js';

const IR = { x: 10, y: 16, rx: 298, ry: 350 };
let fib, glyph;
// the eye is the very one of her face, 4.550 pixels to the head height
const KX = IR.rx / .0655, O0 = [IR.x + .004 * KX, IR.y - .001 * KX], TC = Math.cos(.035), TS = Math.sin(.035), px = ([x, y]) => [O0[0] + KX * (x * TC - y * TS), O0[1] - KX * (x * TS + y * TC)];
const lidPath = o => { const { up, lo } = FA.lids({ open: o, joy: 0 }), p = new Path2D(); curvePath(up.map(px), false, .5, p); curvePath(lo.map(px).reverse(), false, .5, p, false); p.closePath(); return p; };

function polar(cmds, cx, cy, which) {          // radius(theta) of a glyph contour around a centre
  const cs = []; let cur, px, py;
  for (const c of cmds) {
    if (c.type === 'M') { cur = [[c.x, c.y]]; cs.push(cur); } else if (c.type === 'L') cur.push([c.x, c.y]);
    else if (c.type === 'Q') for (let i = 1; i <= 12; i++) { const u = i / 12, v = 1 - u; cur.push([v * v * px + 2 * v * u * c.x1 + u * u * c.x, v * v * py + 2 * v * u * c.y1 + u * u * c.y]); }
    else if (c.type === 'C') for (let i = 1; i <= 16; i++) { const u = i / 16, v = 1 - u; cur.push([v ** 3 * px + 3 * v * v * u * c.x1 + 3 * v * u * u * c.x2 + u ** 3 * c.x, v ** 3 * py + 3 * v * v * u * c.y1 + 3 * v * u * u * c.y2 + u ** 3 * c.y]); }
    if (c.type !== 'Z') { px = c.x; py = c.y; }
  }
  const area = p => Math.abs(p.reduce((s, q, i) => { const r = p[(i + 1) % p.length]; return s + q[0] * r[1] - r[0] * q[1]; }, 0)) / 2;
  cs.sort((a, b) => area(b) - area(a));
  const P = cs[which], N = 180, out = [];
  for (let k = 0; k < N; k++) {
    const a = k / N * TAU, dx = Math.cos(a), dy = Math.sin(a); let best = 0;
    for (let i = 0; i < P.length; i++) { const p = P[i], q = P[(i + 1) % P.length], ex = q[0] - p[0], ey = q[1] - p[1], den = dx * ey - dy * ex; if (Math.abs(den) < 1e-9) continue; const s = ((p[0] - cx) * ey - (p[1] - cy) * ex) / den, u = ((p[0] - cx) * dy - (p[1] - cy) * dx) / den; if (s > 0 && u >= 0 && u <= 1) best = Math.max(best, s); }
    out.push(best);
  }
  return out;
}

export function init() {
  const r = rng(7); fib = [];
  for (let i = 0; i < 420; i++) fib.push({ a: r() * TAU, r0: .40 + r() * .16, r1: .62 + r() * .36, w: .4 + r() * 2.2, k: r(), b: (r() - .5) * .09 });
  const S = 760, word = Ty.run('MỞ', 'dela', S), O = Ty.run('MO', 'dela', S).glyphs[1], bb = O.bb;
  glyph = { S, word, O, cx: (bb.x1 + bb.x2) / 2, cy: (bb.y1 + bb.y2) / 2 };
  glyph.outer = polar(O.cmds, glyph.cx, glyph.cy, 0); glyph.inner = polar(O.cmds, glyph.cx, glyph.cy, 1);
}

export const ringPath = (cx, cy, fr) => { const p = new Path2D(), N = 180; for (let k = 0; k < N; k++) { const a = k / N * TAU, q = fr(k, a); k ? p.lineTo(cx + Math.cos(a) * q, cy + Math.sin(a) * q) : p.moveTo(cx + Math.cos(a) * q, cy + Math.sin(a) * q); } p.closePath(); return p; };
export const ell = (a, rx, ry) => 1 / Math.sqrt((Math.cos(a) / rx) ** 2 + (Math.sin(a) / ry) ** 2);

// iris painted inside radius functions; g = 0 natural eye, 1 = letter O
export function iris(ctx, cx, cy, fo, fi, t, g, dil, flare = 0) {
  const out = ringPath(cx, cy, fo);
  clip(ctx, out, () => {
    ctx.fillStyle = lin(ctx, 0, cy - 310, 0, cy + 310, [[0, '#071330', '#0a1a48'], [.24, '#0d2c68', '#103f8c'], [.50, '#176ab8', '#1b7ccb'], [.70, '#2fa9dc', '#35b2e4'], [.86, '#86dcee', '#7fe3f0'], [.95, '#ffd98c', '#c8faf0'], [1, '#f8b040', '#e8fff0']].map(([u, o, e]) => [u, mixHex(e, o, g)])); ctx.fillRect(cx - 460, cy - 460, 920, 920);
    ctx.save(); ctx.translate(cx, cy);
    const spin = t * .05;
    for (const f of fib) {
      const a = f.a + spin * (f.k - .5), k = ((a / TAU * 180 | 0) % 180 + 180) % 180, ro = fo(k, k / 180 * TAU), c = Math.cos(a), s = Math.sin(a), low = clamp(s * .5 + .5);
      const x0 = c * ro * f.r0, y0 = s * ro * f.r0, x1 = Math.cos(a + f.b) * ro * f.r1, y1 = Math.sin(a + f.b) * ro * f.r1;
      ctx.strokeStyle = f.k > .55 ? rgba(low > .6 ? '#FFF3C9' : '#9FE4FF', .16 + .34 * low) : rgba('#04102a', .30); ctx.lineWidth = f.w; ctx.beginPath(); ctx.moveTo(x0, y0); ctx.quadraticCurveTo((x0 + x1) / 2 - s * 8 * f.b * 20, (y0 + y1) / 2 + c * 8 * f.b * 20, x1, y1); ctx.stroke();
    }
    // golden corona hugging the pupil: the school's colour lives here
    ctx.beginPath(); const N = 64; for (let i = 0; i <= N * 2; i++) { const a = i / (N * 2) * TAU, k = (i / (N * 2) * 180 | 0) % 180, ri = fi(k, k / 180 * TAU), q = ri * (i % 2 ? 1.10 + .05 * flare : 1.36 + .16 * noise1(i * 1.7 + t * .8) + flare * (.30 + .22 * Math.sin(i * 2.4))); ctx.lineTo(Math.cos(a) * q, Math.sin(a) * q); } ctx.closePath();
    ctx.fillStyle = rad(ctx, 0, 0, 100, 250 + 90 * flare, [[0, '#FFE3A0'], [.5, rgba('#F8B040', .85)], [1, rgba('#F8B040', 0)]]); ctx.fill(); ctx.restore();
    // limbal ring and lid shadow with a hard cel edge
    ctx.lineWidth = lerp(46, 20, g); ctx.strokeStyle = '#050d22'; ctx.stroke(out); ctx.lineWidth = lerp(88, 34, g); ctx.strokeStyle = rgba(mixHex('#0c4fae', '#071a3f', g), .46); ctx.stroke(out);
    ctx.globalAlpha = 1 - g; ctx.fillStyle = rgba('#030a1e', .62); ctx.beginPath(); ctx.moveTo(cx - 460, cy - 460); ctx.lineTo(cx + 460, cy - 460); ctx.lineTo(cx + 460, cy - 96); ctx.quadraticCurveTo(cx + 40, cy - 214, cx - 460, cy - 60); ctx.fill(); ctx.globalAlpha = 1;
    // caustic crescent
    ctx.globalCompositeOperation = 'lighter'; ctx.fillStyle = rad(ctx, cx + 20, cy + 190, 10, 210, [[0, rgba('#FFE0A0', .42)], [.5, rgba('#ffcf70', .16)], [1, rgba('#ffcf70', 0)]]); ctx.fillRect(cx - 460, cy - 100, 920, 560); ctx.globalCompositeOperation = 'source-over';
  });
}

export function highlights(ctx, cx, cy, t, k) {
  const pop = (d, f = 3.4, z = .5) => clamp(spring(t - T(2) - d, f, z), 0, 1.4) * k, dot = (x, y, rx, ry, r, s, a = 1) => { if (s <= 0) return; ctx.save(); ctx.translate(cx + x, cy + y); ctx.rotate(r); ctx.scale(s, s); ctx.fillStyle = rgba('#ffffff', a); ctx.beginPath(); ctx.ellipse(0, 0, rx, ry, 0, 0, TAU); ctx.fill(); ctx.restore(); }, j = .05 * Math.sin((t - T(2)) * 26) * Math.exp(-(t - T(2)) * 3.2), q = 1 + .05 * hit(t, T(2, 3), .14) + .08 * hit(t, T(2, 4), .16);
  { const s = pop(.04) * q; if (s > 0) { ctx.save(); ctx.translate(cx - 104, cy - 138); ctx.rotate(.30); ctx.scale(s * (1 + j), s * (1 - j)); ctx.fillStyle = lin(ctx, -30, -100, 46, 116, [[0, '#ffffff'], [.62, '#ffffff'], [1, '#cfe3ff']]); ctx.beginPath(); ctx.ellipse(0, 0, 92, 112, 0, 0, TAU); ctx.fill(); ctx.restore(); } }
  dot(118, 168, 44 * (1 - j), 52 * (1 + j), .30, pop(.11) * q); dot(-142, 62, 18, 23, .2, pop(.17) * q, .9); dot(64, 232, 13, 16, .3, pop(.20) * q, .85);
}

// what the eye sees first: light runs out through the iris on the plucked notes, then nine Lạc birds cross the curve of the cornea
function sight(ctx, cx, cy, fo, fi, t, k) {
  clip(ctx, ringPath(cx, cy, fo), () => {
    ctx.globalCompositeOperation = 'lighter';
    for (const [b, a, d] of [[T(2) + .07, .75, .46], [T(2, 2.5), .65, .40], [T(2, 4), .95, .40]]) { const u = (t - b) / d; if (u <= 0 || u >= 1) continue; const e = E.outCubic(u); ctx.strokeStyle = rgba('#FFD98A', a * k * (1 - u) ** 1.3); ctx.lineWidth = lerp(54, 8, e); ctx.stroke(ringPath(cx, cy, (k, q) => lerp(fi(k, q) * 1.03, fo(k, q), e))); }
    ctx.globalCompositeOperation = 'source-over';
    for (const i of [8, 0, 7, 1, 6, 2, 5, 3, 4]) { // the leader last, on top
      const at = v => { const X = lerp(-1.32, 1.32, v), b = 1 - .42 * X * X; return [cx + X * IR.rx * .98, cy + lerp(196, -150, v) - 74 * Math.sin(Math.PI * clamp(v)) + (i - 4) * 74 * b, b]; };
      const u = (t - T(2, 3) + .03 - Math.abs(i - 4) * .048) / .66; if (u <= 0 || u >= 1) continue; const v = lerp(u, smooth(u), -.45), p = at(v), n = at(v + .02), s = (i === 4 ? 88 : 66) * Math.max(.25, p[2]);
      lac(ctx, p[0], p[1], s, Math.atan2(n[1] - p[1], n[0] - p[0]), t * 23 + i * 1.1, { a: .97 * k });
    }
  });
}

// fringe: root x, tip x, tip y, width, bow, layer. Heavy lens-shaped locks in the cut of her own fringe, loose hairs between them
const LOCKS = [[-1150, -930, 470, 330, -60, 0], [-960, -684, 196, 310, -50, 1], [-800, -592, -84, 150, -40, 0], [-660, -396, -26, 275, -46, 1], [-470, -258, -236, 150, -30, 0], [-350, -126, -206, 255, -28, 1], [-170, 34, -326, 160, -12, 0], [-34, 172, -250, 275, 2, 1], [176, 322, -318, 150, 14, 0], [268, 478, -40, 232, 34, 1], [486, 640, 78, 165, 46, 0], [620, 812, 330, 285, 68, 1], [850, 930, 640, 280, 84, 0], [1010, 1075, 980, 340, 90, 1], [-880, -632, 92, 46, -50, 2], [-560, -292, -128, 38, -30, 2], [-84, 104, -214, 32, 0, 2], [420, 604, -8, 40, 40, 2], [590, 764, 190, 44, 56, 2], [770, 880, 500, 50, 80, 2]].map(([x, tx, ty, w, b, z], i) => ({ x, tx, ty, w, b, z, i, ph: i * .83 }));
const LENS = u => { const a = clamp((u - .30) / .70); return (1 - a ** 1.9) ** .96; }, ROOT = -900, RING = x => -430 + 200 * (x / 1000) ** 2;
// a breath of wind runs down every lock; when the eye opens the whole fringe is thrown and swings back
const kick = t => { const q = t - T(2) + .02; return q < 0 ? 0 : Math.exp(-q * 2.7) * Math.sin(q * 8.2) * 1.15; };
function strand(h, t) { const g = kick(t), at = u => { const a = u * u, s = (Math.sin(t * 1.9 - u * 1.5 + h.ph) * 17 + Math.sin(t * 3.1 - u * 2.1 + h.ph * 2.3) * 7) * a + g * (88 + 22 * Math.sin(h.ph * 2)) * a; return [lerp(h.x, h.tx, u ** 1.7) + h.b * Math.sin(Math.PI * u) + s, lerp(ROOT, h.ty, u) - Math.abs(g) * 46 * a]; }; return ribbon([0, .2, .4, .6, .8, 1].map(at), h.w, LENS, 44); }
function hair(ctx, t, shadow) {
  for (const h of [...LOCKS].sort((a, b) => a.z - b.z)) {
    const rb = strand(h, t), m = rb.mid, n = m.length - 1, off = (i, e) => { const w = h.w * LENS(i / n) * e; return [m[i][0] + rb.nm[i][0] * w, m[i][1] + rb.nm[i][1] * w]; }, line = (e0, e1, a, b) => { const o = []; for (let i = Math.round(a * n); i <= Math.round(b * n); i++) o.push(off(i, lerp(e0, e1, i / n))); return o; };
    if (shadow) { ctx.save(); ctx.translate(-34, 58); ctx.fillStyle = shadow; ctx.fill(rb.path); ctx.restore(); continue; }
    const fine = h.z === 2; ctx.fillStyle = lin(ctx, 0, -620, 0, h.ty, [[0, '#151c48'], [.55, h.z ? '#262f68' : '#1e2758'], [1, h.z ? '#3a4a90' : '#2c3974']]); ctx.fill(rb.path);
    if (!fine) clip(ctx, rb.path, () => {
      const pen = (e, a, b, w, c, q = .5) => ink(ctx, line(e, e * .45, a, b), w, c, { smoothPts: false, prof: u => Math.sin(Math.PI * clamp(u, .02, .98)) ** q });
      ctx.fillStyle = rgba('#121840', .78); ctx.fill(polyPath([...line(-.20, -.06, 0, 1), ...line(-.75, -.75, 0, 1).reverse()])); // the side turned from the light
      pen(.33, .1, .90, 4, rgba('#0a0e28', .75)); pen(.10, .25, .97, 5, rgba('#0a0e28', .75)); pen(-.12, .1, .84, 4, rgba('#0a0e28', .7)); pen(-.34, .3, .95, 4, rgba('#0a0e28', .7)); pen(.22, .45, .96, 5, rgba('#5b70c6', .6)); pen(.425, .34, .95, 9, rgba('#7e97ea', .66), .8);
      // the ring of light round her crown: needles along the hair, only on the lit half of every lock
      let c = 1; for (let i = 1; i < n; i++) if (m[i][1] - RING(m[i][0]) <= 0) c = i; const r = rng(h.i * 17 + 5), st = Math.hypot(m[c + 1][0] - m[c][0], m[c + 1][1] - m[c][1]), q = (e, d) => { const f = clamp(c + d / st, 0, n - .001), i = Math.floor(f), A = off(i, e), B = off(i + 1, e); return [lerp(A[0], B[0], f - i), lerp(A[1], B[1], f - i)]; };
      const N = Math.max(3, Math.round(h.w / 34)), cutAt = Array.from({ length: N + 1 }, (_, i) => lerp(.47, -.15, clamp((i + (i && i < N ? .7 * (r() - .5) : 0)) / N))), mid = k => 1 - (2 * (k + .5) / N - 1) ** 2, teeth = Array.from({ length: N }, (_, k) => ({ up: 22 + 30 * mid(k) + 34 * r(), dn: (30 + 52 * mid(k) + 30 * r()) * (r() > .7 ? 1.7 : 1) }));
      const band = (k, e0, e1, base) => { const X = e => lerp(e0, e1, (e - .47) / -.62), p = new Path2D(), go = (a, b, d, v) => { const x = (a + b) / 2; p.quadraticCurveTo(...q(lerp(a, x, .72), lerp(v, d, .30)), ...q(x, d)); p.quadraticCurveTo(...q(lerp(b, x, .72), lerp(v, d, .30)), ...q(b, v)); }; p.moveTo(...q(X(cutAt[0]), -base)); for (let i = 0; i < N; i++) go(X(cutAt[i]), X(cutAt[i + 1]), -base - teeth[i].up * k, -base); for (let i = N - 1; i >= 0; i--) { if (i === N - 1) p.lineTo(...q(X(cutAt[N]), base)); go(X(cutAt[i + 1]), X(cutAt[i]), base + teeth[i].dn * k, base); } p.closePath(); return p; };
      ctx.fillStyle = '#4c68cf'; ctx.fill(band(1, .47, -.15, 15)); ctx.fillStyle = '#86a2f2'; ctx.fill(band(.56, .44, -.04, 9)); ctx.fillStyle = '#dbe6ff'; ctx.fill(band(.26, .38, .10, 4));
    });
    ctx.strokeStyle = '#090c20'; ctx.lineWidth = fine ? 3.4 : 5.5; ctx.lineJoin = 'round'; ctx.stroke(rb.path);
  }
}

// lash line: one heavy brush stroke along the lid, flicked out past the corner, wedge lashes growing out of its outer half
function lashes(ctx, o, t, top = false) { // top: only the stroke, for what shows through the fringe
  const { up, lo } = FA.lids({ open: Math.max(0, o), joy: 0 }), U = up.map(px), L = lo.map(px), k = clamp(o), I = U[0], C = U[6], Z = L[6], N = 84, sp = sample([[I[0] - lerp(16, 8, k), I[1] + lerp(-14, 30, k)], ...U], N), nn = normals(sp), W = lerp(52, 80, k);
  const w = u => W * Math.sin(Math.PI * clamp(u * .66)) ** 1.3 * clamp(u / .05), A = sp.map((q, i) => [q[0] - nn[i][0] * w(i / N), q[1] - nn[i][1] * w(i / N)]), e = Math.round(lerp(.975, .86, k) * N), tip = [C[0] + lerp(146, 172, k), C[1] + lerp(-74, -84, k)], tg = [sp[e + 1][0] - sp[e - 1][0], sp[e + 1][1] - sp[e - 1][1]], tl = lerp(54, 128, k) / Math.hypot(...tg);
  if (!top) {
    const fold = k < .25 ? [[-.072, -.006], [-.020, -.022], [.044, -.016], [.100, .012]] : [[-.064, lerp(.02, .082, o)], [-.018, lerp(.04, .1125, o)], [.040, lerp(.035, .1115, o)], [.094, lerp(.01, .0750, o)]]; ink(ctx, fold.map(px), 17, rgba('#a8524c', k < .25 ? .75 * (1 - smooth(inv(.12, .25, k))) : .95 * smooth(inv(.25, .45, k))), { n: 34, prof: u => Math.sin(Math.PI * clamp(u, .01, .99)) ** .6 }); // fold of the lid
    if (k > .1) { // lower lid, from corner to corner, and its lashes
      const a = smooth(inv(.1, .5, k)), Lp = sample([[I[0] - 2, I[1] + 8 * k], ...L.slice(1)], 60); ink(ctx, Lp, 15, rgba('#5b2a3c', a), { smoothPts: false, prof: u => (.30 + .70 * u ** 1.5) * clamp(u / .04 + .15) });
      for (const [u, l] of [[.50, 22], [.585, 32], [.67, 43], [.755, 52], [.84, 50]]) { const q = Lp[Math.round(u * 60)], b = lerp(1.35, .55, (u - .5) / .36); ink(ctx, [q, [q[0] + Math.cos(b) * l * .6, q[1] + Math.sin(b) * l * .6], [q[0] + Math.cos(b - .35) * l * 1.1, q[1] + Math.sin(b - .35) * l * 1.1]], 14, rgba('#4a2238', a), { n: 10, prof: v => 1 - v }); }
    }
    // lashes first, so the stroke sits on their roots
    for (const [list, LL, WW] of [[[.52, .605, .69, .77, .845, .915], 1, 46], [[.565, .65, .73, .81, .88], .60, 30]]) for (const u of list) {
      const j = Math.round(u * N), b = [lerp(sp[j][0], A[j][0], .55), lerp(sp[j][1], A[j][1], .55)], tr = Math.sin(t * 31 + u * 20) * .05 * (t < T(2) ? smooth(inv(.8, 1.3, t)) : 0), a = lerp(lerp(2.0, .42, u - .12), lerp(-2.05, -.30, (u - .50) / .46), smooth(k)) + tr, l = (70 + 112 * Math.sin(Math.PI * clamp((u - .36) / .95)) ** 1.5) * LL + 34, bend = lerp(-.60, .55, smooth(k));
      ink(ctx, [b, [b[0] + Math.cos(a) * l * .52, b[1] + Math.sin(a) * l * .52], [b[0] + Math.cos(a) * l * .66 + Math.cos(a + bend) * l * .40, b[1] + Math.sin(a) * l * .66 + Math.sin(a + bend) * l * .40]], WW + 12 * u, '#140f2c', { n: 18, prof: v => (1 - v) ** .95 });
    }
  }
  ctx.fillStyle = lin(ctx, I[0], 0, tip[0], 0, [[0, '#7a3a4c'], [.12, '#2b1838'], [.28, '#140f2c'], [.80, '#140f2c'], [1, '#3a2144']]);
  ctx.beginPath(); sp.forEach((q, i) => i ? ctx.lineTo(...q) : ctx.moveTo(...q)); ctx.lineTo(Z[0] - 6, Z[1] - 4); ctx.lineTo(Z[0] + 5, Z[1] + 13 * k); ctx.quadraticCurveTo(C[0] + lerp(30, 48, k), C[1] + lerp(-34, 2, k), ...tip); ctx.quadraticCurveTo(A[e][0] + tg[0] * tl, A[e][1] + tg[1] * tl, ...A[e]); for (let i = e - 1; i >= 0; i--) ctx.lineTo(...A[i]); ctx.closePath(); ctx.fill();
  ink(ctx, sp.slice(24, 62).map((q, i) => { const a = A[i + 24]; return [lerp(q[0], a[0], .60), lerp(q[1], a[1], .60)]; }), 15 * (.4 + .6 * k), rgba('#5a55a8', .9), { smoothPts: false }); // a cool sheen on it
}
export function openness(t) {
  const tr = t < T(2) ? .035 * smooth(inv(.85, 1.35, t)) * (1 + .5 * Math.sin(t * 40)) : 0; // lashes tremble before waking
  return tr + (t >= T(2) ? spring(t - T(2), 2.5, .56) : 0);
}

export function draw(t, target, skyTex) {
  const l = layer('eye'), ctx = l.ctx, o = openness(t);
  const m = smoother(inv(T(3) - .22, T(3) + .10, t));                       // natural iris -> letter O
  const z4 = inv(T(4), T(5), t);
  const logS = keys(t, [[0, Math.log(1.10)], [T(2), Math.log(1.0), E.inOutSine], [T(3) - .35, Math.log(1.10), E.inOutSine], [T(3) + .05, Math.log(1.36), E.inOutCubic], [T(4), Math.log(1.47), E.inOutSine]]) + E.inQuart(z4) * 5.2;
  const S = Math.exp(logS);
  // camera: keep the iris where the word needs it, then centre it for the fall
  const Ox = glyph.word.glyphs[1].x + glyph.cx - glyph.word.w / 2, k0 = 1.36, bx = lerp(0, Ox, seg(t, T(3) - .3, T(3) + .05, E.inOutCubic)) * (1 - E.inOutCubic(inv(T(4), T(4) + .8, t)));
  const drift = (1 - m) * 1;
  const camX = W / 2 + bx + (fbm1(t * .5) * 14 + lerp(-26, 10, smooth(inv(0, 3, t)))) * drift, camY = H / 2 + lerp(36, 30, m) + fbm1(t * .5 + 9) * 10 * drift - 14 * Math.sin(t * 1.9) * drift * .3;
  const sac = keys(t, [[T(2), [-54, 26]], [T(2, 1.9), [-54, 26]], [T(2, 2.1), [0, 0], E.outExpo], [99, [0, 0]]]).map(v => v * (1 - m));
  const dil = 1 + .20 * hit(t, T(2), .30) - .05 * hit(t, T(2, 2), .3) - .10 * hit(t, T(2, 3), .14) + .09 * hit(t, T(2, 4), .16) + .035 * amp('trong', t), flare = .55 * hit(t, T(2, 2.5), .13) + 1.0 * hit(t, T(2, 4), .17);
  const face = 1 - smooth(inv(T(3) - .28, T(3) + .06, t));

  ctx.fillStyle = '#071427'; ctx.fillRect(0, 0, W, H);
  ctx.save(); ctx.translate(camX, camY); ctx.scale(S, S); ctx.translate(-IR.x, -IR.y);
  const cx = IR.x + sac[0], cy = IR.y + sac[1];
  // radius functions, blended into the letterform (glyph is laid out at S = 760 for scale k0)
  const gs = 1 / k0;
  const fo = (k, a) => lerp(ell(a, IR.rx, IR.ry), glyph.outer[k] * gs, m);
  const fi = (k, a) => lerp(ell(a, IR.rx * .42 * dil, IR.ry * .42 * dil), glyph.inner[k] * gs * (1 + .05 * amp('trong', t)), m);

  if (face > .001) {
    const squeeze = t < T(2) ? smooth(inv(T(2) - .17, T(2) - .03, t)) : 0; // the lids press together for a moment before they part
    ctx.save();
    // --- skin: flat, with a warm cheek
    ctx.fillStyle = lin(ctx, -900, -500, 700, 700, [[0, '#fbd3bd'], [.35, '#ffe2cf'], [1, '#ffecdd']]); ctx.fillRect(-1500, -1000, 3000, 2000);
    ctx.fillStyle = rad(ctx, 210, 590, 20, 620, [[0, rgba('#ff8f83', .58)], [.5, rgba('#ff9a8b', .26)], [1, rgba('#ff9a8b', 0)]]); ctx.fillRect(-1500, -100, 3000, 1200);
    for (let i = -1; i <= 1; i++) ink(ctx, [[236 + i * 78 + 20, 424], [236 + i * 78 - 20, 494]], 14, rgba('#e0584f', .46), { n: 10 });
    hair(ctx, t, rgba('#efac96', .95));
    // --- the eye, lids and lashes drawn by the same hand as her face
    const B = ctx.getTransform(); if (squeeze) { ctx.translate(0, 9 * squeeze); ctx.translate(40, 300); ctx.scale(1 - .018 * squeeze, 1 + .05 * squeeze); ctx.translate(-40, -300); }
    if (o > .07) clip(ctx, lidPath(Math.max(0, o)), () => { ctx.save(); ctx.setTransform(B);
      ctx.fillStyle = lin(ctx, 0, -360, 0, 330, [[0, '#aab7e2'], [.34, '#dfe6f8'], [.62, '#ffffff'], [1, '#f3f5ff']]); ctx.fillRect(-700, -460, 1400, 900);
      ctx.save(); ctx.translate(cx, cy); ctx.scale(dil ** .25, dil ** .25); ctx.translate(-cx, -cy); iris(ctx, cx, cy, fo, fi, t, m, dil, flare); ctx.restore(); ctx.restore();
      const { up, lo } = FA.lids({ open: Math.max(0, o), joy: 0 }), U = sample(up.map(px), 40), sh = new Path2D(); U.forEach((q, i) => i ? sh.lineTo(...q) : sh.moveTo(...q)); for (let i = 40; i >= 0; i--) sh.lineTo(U[i][0], U[i][1] + (20 + 84 * Math.sin(Math.PI * i / 40) ** .7) * clamp(o)); sh.closePath(); ctx.fillStyle = rgba('#3a3f86', .36); ctx.fill(sh); // shadow of the lashes
      ink(ctx, sample(lo.map(px), 40).slice(5, 34).map(([x, y]) => [x, y - 13]), 8, rgba('#ffffff', .85 * smooth(inv(.25, .8, o))), { smoothPts: false }); });
    lashes(ctx, o, t);
    // sun band travelling across the face before waking
    const bx0 = lerp(-1700, 1500, E.inOutSine(inv(-.1, 2.6, t)));
    ctx.setTransform(B); ctx.globalCompositeOperation = 'soft-light'; ctx.save(); ctx.transform(1, 0, -.45, 1, 0, 0); ctx.fillStyle = lin(ctx, bx0 - 420, 0, bx0 + 420, 0, [[0, rgba('#ffd890', 0)], [.35, rgba('#ffd493', .62)], [.65, rgba('#ffd493', .62)], [1, rgba('#ffd890', 0)]]); ctx.fillRect(-3000, -1200, 6000, 2400); ctx.restore(); ctx.globalCompositeOperation = 'source-over';
    hair(ctx, t); ctx.globalAlpha = .24; lashes(ctx, o, t, true); ctx.globalAlpha = 1; // her lashes stay readable through the fringe
    // pre-dawn blue that lifts as the eye opens
    const nt = 1 - smooth(inv(.2, T(2) + .25, t)); ctx.globalCompositeOperation = 'multiply'; ctx.fillStyle = rgba('#4a5ba6', .80 * nt); ctx.fillRect(-1600, -1100, 3200, 2200); ctx.globalCompositeOperation = 'source-over';
    ctx.restore();
    if (face < 1) { ctx.fillStyle = rgba('#071427', 1 - face); ctx.fillRect(-2000, -1500, 4000, 3000); }
  }
  // the O rings like a struck drum: one ripple a beat
  if (t > T(3)) for (let b = 0; b < 6; b++) { const u = (t - T(3) - b * BEAT) / .95; if (u <= 0 || u >= 1) continue; const e = E.outCubic(u), big = b === 0 || b === 4 ? 1 : .62; ctx.strokeStyle = rgba(b % 2 ? '#1f4fae' : '#2f74de', .85 * big * (1 - u) ** 1.4); ctx.lineWidth = lerp(30, 3, e) * big; ctx.stroke(ringPath(cx, cy, (k, a) => fo(k, a) * (1 + (1.5 + .9 * big) * e))); }
  if (t > T(3) - .2) marks(ctx, cx - glyph.cx * gs, cy - glyph.cy * gs, gs, t);
  if (m > .001) { // the letter O stands alone
    ctx.save(); ctx.globalAlpha = 1 - face; iris(ctx, cx, cy, fo, fi, t, m, dil, flare); ctx.restore();
  }
  // pupil: a hole into the next scene
  const pupil = ringPath(cx, cy, fi), vis = o > .3 ? 1 : 0, portal = E.outCubic(inv(T(3) - .03, T(3) + .50, t));
  if (vis) {
    clip(ctx, m > .5 ? (() => { const q = new Path2D(); q.rect(-1e5, -1e5, 2e5, 2e5); return q; })() : lidPath(o), () => {
      ctx.fillStyle = lin(ctx, 0, cy - 150, 0, cy + 170, [[0, '#040a18'], [.55, '#040a18'], [1, mixHex('#1a3f92', '#040a18', m)]]); ctx.fill(pupil);
      if (portal >= 1) { ctx.globalCompositeOperation = 'destination-out'; ctx.fill(pupil); ctx.globalCompositeOperation = 'source-over'; }
      else if (portal > 0) clip(ctx, pupil, () => { // eight blades swing away from the light
        let R = 0; for (let k = 0; k < 180; k += 6) R = Math.max(R, fi(k, k / 180 * TAU)); const r = R * 1.14 * portal, rot = -1.5 * (1 - portal), P = i => { const a = rot + i * TAU / 8; return [cx + Math.cos(a) * r, cy + Math.sin(a) * r]; }, hole = polyPath(Array.from({ length: 8 }, (_, i) => P(i)));
        for (let i = 0; i < 8; i++) { const a = P(i), b = P(i + 1), u = [cx + Math.cos(rot + (i + 1.6) * TAU / 8) * R * 1.3, cy + Math.sin(rot + (i + 1.6) * TAU / 8) * R * 1.3], v = [b[0] + (b[0] - a[0]) / r * R * 2.2, b[1] + (b[1] - a[1]) / r * R * 2.2]; ctx.fillStyle = i % 2 ? '#0d2350' : '#132f68'; ctx.fill(polyPath([b, v, u])); ctx.strokeStyle = rgba('#5f8fe0', .9); ctx.lineWidth = 3.4; ctx.beginPath(); ctx.moveTo(...a); ctx.lineTo(...v); ctx.stroke(); }
        ctx.globalCompositeOperation = 'destination-out'; ctx.fill(hole); ctx.globalCompositeOperation = 'source-over'; ctx.strokeStyle = rgba('#FFDC8F', 1 - portal * .6); ctx.lineWidth = 6; ctx.stroke(hole);
      });
      ctx.lineWidth = 9; ctx.strokeStyle = rgba('#040a18', .9); ctx.stroke(pupil);
    });
    if (o > .3 && m < 1) clip(ctx, lidPath(o), () => { sight(ctx, cx, cy, fo, fi, t, 1 - m); highlights(ctx, cx, cy, t, 1 - m); });
  }
  // --- the word
  if (t > T(3) - .2) {
    const ox = cx - glyph.cx * gs, oy = cy - glyph.cy * gs, M = glyph.word.glyphs[0], dx = -glyph.word.glyphs[1].x * gs;
    ctx.save(); ctx.translate(ox, oy); ctx.scale(gs, gs);
    const s = spring(t - T(3), 2.7, .5), im = inv(T(3) - .16, T(3), t);
    if (im > 0) { // M arrives as a smear, lands with a squash
      const px = t < T(3) ? lerp(-1500, 40, E.inCubic(im)) : 40 * (1 - s), sx = t < T(3) ? 1.5 - .4 * im : 1 + .14 * (1 - s), sy = t < T(3) ? .82 : 1 - .10 * (1 - s);
      ctx.save(); ctx.translate(dx / gs * 1 + M.cx + px, 0); ctx.scale(sx, sy); ctx.translate(-M.cx, 0); ctx.fillStyle = '#ffffff'; ctx.fill(M.p); ctx.restore();
    }
    ctx.restore();
  }
  ctx.restore();
  // glints at the instant of opening
  const g = t - T(2);
  if (g > 0 && g < .7) for (const [x, y, r, d] of [[1210, 300, 150, 0], [760, 430, 70, .06], [1330, 640, 60, .1]]) { const u = clamp((g - d) / .5); if (u > 0) glint(ctx, x, y, r * 1.5 * Math.sin(Math.PI * u) ** .7, rgba('#ffffff', .95), .12 + u * .5); }
  return { l, S, cx: camX + (sac[0]) * S, cy: camY + sac[1] * S, m, z4 };
}
// horn (dấu móc) and hook (dấu hỏi) of "Ở", landing on beats 2 and 3
function marks(ctx, ox, oy, gs, t) {
  const k = glyph.S / 1000, HORN = 'M440 -700L475 -747Q576 -747 622 -761Q668 -775 668 -811L668 -876L925 -876L925 -800Q925 -756 895 -722Q865 -688 807 -661L700 -560Z', HOOK = 'M426 -759L393 -800Q408 -807 418 -818Q427 -830 427 -841Q427 -852 420 -858Q412 -865 398 -865Q384 -865 366 -857Q348 -849 330 -833L330 -924Q385 -957 436 -957Q476 -957 501 -935Q525 -913 525 -871Q525 -838 501 -809Q476 -780 426 -759Z';
  ctx.save(); ctx.translate(ox, oy); ctx.scale(gs * k, gs * k); ctx.fillStyle = C.gold;
  for (const [d, at, px, py, rot, f] of [[HORN, T(3, 2), 720, -640, .9, 3.0], [HOOK, T(3, 3), 426, -740, -1.3, 3.2]]) {
    const s = clamp(spring(t - at, f, .44), 0, 1.5); if (s <= 0) continue;
    ctx.save(); ctx.translate(px, py - (t - at < .5 ? 90 * (1 - s) : 0)); ctx.rotate((1 - s) * rot); ctx.scale(s, s); ctx.translate(-px, -py); ctx.fill(new Path2D(d)); ctx.restore();
  }
  ctx.restore();
}
