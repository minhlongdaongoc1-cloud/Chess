// S1 (bars 1-4): the eye opens; iris becomes the O of "MỞ"; we fall through the pupil.
import { T, W, H, BEAT, TAU, clamp, lerp, inv, E, seg, spring, hit, keys, smooth, smoother, rng, fbm1, noise1, amp, C, rgba, mixHex } from '../core.js';
import { layer, blit, pass, mat, set, OVER } from '../gl.js';
import { curvePath, polyPath, sample, normals, ink, ribbon, taperTip, star4, clip, lin, rad, lerpPts } from '../draw.js';
import * as Ty from '../type.js'; import { lac } from '../lac.js';

const UP = [[-522, 196], [-432, 6], [-262, -204], [4, -300], [276, -252], [458, -92], [560, 84]];
const UC = [[-522, 196], [-402, 292], [-202, 352], [40, 364], [290, 322], [462, 218], [560, 104]];
const LO = [[-522, 196], [-392, 304], [-192, 364], [50, 376], [290, 332], [460, 222], [560, 84]];
const IR = { x: 10, y: 16, rx: 298, ry: 350 };
let fib, glyph;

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
  const R = 262, out = ringPath(cx, cy, fo);
  clip(ctx, out, () => {
    ctx.fillStyle = lin(ctx, 0, cy - 310, 0, cy + 310, [[0, '#071330'], [.24, '#0d2c68'], [.50, '#176ab8'], [.70, '#2fa9dc'], [.86, '#86dcee'], [.95, '#ffd98c'], [1, '#f8b040']]); ctx.fillRect(cx - 460, cy - 460, 920, 920);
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
    ctx.lineWidth = lerp(46, 20, g); ctx.strokeStyle = '#050d22'; ctx.stroke(out); ctx.lineWidth = lerp(86, 34, g); ctx.strokeStyle = rgba('#071a3f', .42); ctx.stroke(out);
    ctx.globalAlpha = 1 - g; ctx.fillStyle = rgba('#030a1e', .62); ctx.beginPath(); ctx.moveTo(cx - 460, cy - 460); ctx.lineTo(cx + 460, cy - 460); ctx.lineTo(cx + 460, cy - 96); ctx.quadraticCurveTo(cx + 40, cy - 214, cx - 460, cy - 60); ctx.fill(); ctx.globalAlpha = 1;
    // caustic crescent
    ctx.globalCompositeOperation = 'lighter'; ctx.fillStyle = rad(ctx, cx + 20, cy + 190, 10, 210, [[0, rgba('#FFE0A0', .42)], [.5, rgba('#ffcf70', .16)], [1, rgba('#ffcf70', 0)]]); ctx.fillRect(cx - 460, cy - 100, 920, 560); ctx.globalCompositeOperation = 'source-over';
  });
}

export function highlights(ctx, cx, cy, t, k) {
  const pop = d => clamp(spring(t - T(2) - d, 3.4, .5), 0, 1.4) * k;
  ctx.save(); ctx.translate(cx - 128, cy - 142); ctx.rotate(-.14); ctx.scale(pop(.05), pop(.05));
  // the big catch-light is the louvred facade of HT1, bent by the cornea
  ctx.fillStyle = '#ffffff'; const w = 208, h = 196, nb = 5; for (let i = 0; i < nb; i++) { const u0 = i / nb, u1 = (i + 1) / nb, f = u => Math.sin(Math.PI * (u * .86 + .07)) ** .55, sh = .44 * (w / nb) * Math.sin(Math.PI * clamp((t - T(2, 4) + .04 - i * .035) / .26)), x0 = (u0 - .5) * w + 3 + sh, x1 = (u1 - .5) * w - 3 - sh; ctx.beginPath(); ctx.moveTo(x0, -h / 2 * f(u0 + .02)); ctx.quadraticCurveTo((x0 + x1) / 2, -h / 2 * f((u0 + u1) / 2) - 3, x1, -h / 2 * f(u1 - .02)); ctx.lineTo(x1, h / 2 * f(u1 - .02)); ctx.quadraticCurveTo((x0 + x1) / 2, h / 2 * f((u0 + u1) / 2) + 3, x0, h / 2 * f(u0 + .02)); ctx.fill(); }
  ctx.restore();
  ctx.save(); ctx.translate(cx + 142, cy + 158); ctx.scale(pop(.12), pop(.12)); ctx.fillStyle = '#fff'; ctx.beginPath(); ctx.ellipse(0, 0, 36, 30, -.5, 0, TAU); ctx.fill(); ctx.beginPath(); ctx.arc(-54, 50, 12, 0, TAU); ctx.fill(); ctx.restore();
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

const HAIR = (() => { // root x, tip dx, tip y, width, bend, layer, sway phase
  const o = [], r = rng(31);
  const L = [[-980, 150, -30, 210, -90], [-820, 190, -120, 190, -70], [-640, 210, -210, 170, -60], [-470, 200, -270, 150, -40], [-300, 170, -300, 150, -30], [-130, 130, -318, 140, -20], [30, 100, -306, 150, 10], [200, 90, -262, 160, 20], [370, 130, -170, 170, 30], [540, 170, 40, 180, 50], [700, 190, 330, 190, 70], [860, 170, 620, 210, 90], [1010, 120, 860, 230, 80]];
  L.forEach((l, i) => { o.push({ x: l[0], dx: l[1], y: l[2], w: l[3], b: l[4], ph: i * .7, z: i % 2 }); o.push({ x: l[0] + 60 + r() * 60, dx: l[1] * .9 + r() * 60, y: l[2] - 40 + r() * 130, w: l[3] * .34, b: l[4] * 1.3, ph: i * .7 + 1.3, z: 2 }); });
  return o;
})();
// the halo of light every anime head wears: one toothed band, bent round the skull, cut again by each lock
function gleam(ctx, rb, h) {
  const m = rb.mid, ring = x => -452 + 250 * (x / 1000) ** 2, r = rng(Math.round(h.x * 7 + 9000)); let c = 1; for (let i = 1; i < m.length - 2; i++) { const a = m[i][1] - ring(m[i][0]), b = m[i + 1][1] - ring(m[i + 1][0]); if (a <= 0) c = i + clamp(a / (a - b)); }
  const l = Math.floor(c), step = Math.hypot(m[l + 1][0] - m[l][0], m[l + 1][1] - m[l][1]), at = (e, d) => { const q = clamp(c + d / step, 0, m.length - 1.001), i = Math.floor(q), u = q - i, w = h.w * 1.06 * (1 - (q / m.length) ** 2.4); return [lerp(m[i][0], m[i + 1][0], u) + lerp(rb.nm[i][0], rb.nm[i + 1][0], u) * e * w, lerp(m[i][1], m[i + 1][1], u) + lerp(rb.nm[i][1], rb.nm[i + 1][1], u) * e * w]; };
  const n = Math.max(2, Math.round(h.w / 27)), T0 = [], B0 = []; for (let k = 0; k <= n * 2; k++) { const s = .55 + .9 * r(); T0.push(k % 2 ? -44 * s : -6); B0.push(k % 2 ? 92 * s : 20 + 10 * r()); }
  for (const [f, dy, col, al] of [[1, 0, '#3f76c4', .90], [.50, -3, '#97c4f6', .92]]) { const p = new Path2D(), N = n * 2; for (let k = 0; k <= N; k++) { const q = at(k / N - .5, T0[k] * f + dy); k ? p.lineTo(...q) : p.moveTo(...q); } for (let k = N; k >= 0; k--) p.lineTo(...at(k / N - .5, B0[k] * f + dy)); p.closePath(); ctx.fillStyle = rgba(col, al); ctx.fill(p); }
}
function hair(ctx, t, gust, shadow) {
  const S = [...HAIR].sort((a, b) => a.z - b.z);
  for (const h of S) {
    const sw = (Math.sin(t * 1.35 + h.ph) * 16 + Math.sin(t * 2.3 + h.ph * 2) * 7) + gust * (70 + h.ph * 10), top = -900;
    const P = [[h.x, top], [h.x + h.dx * .16 + h.b * .5, lerp(top, h.y, .42)], [h.x + h.dx * .55 + h.b * .6 + sw * .35, lerp(top, h.y, .78)], [h.x + h.dx + sw, h.y - gust * 60]];
    const rb = ribbon(P, h.w, taperTip(.1, .8), 30);
    if (shadow) { ctx.save(); ctx.translate(-26, 44); ctx.fillStyle = shadow; ctx.fill(rb.path); ctx.restore(); continue; }
    ctx.fillStyle = lin(ctx, 0, -760, 0, h.y, [[0, '#0a1326'], [.55, '#12213f'], [1, h.z === 2 ? '#2b4a78' : '#1b3259']]); ctx.fill(rb.path);
    clip(ctx, rb.path, () => {
      gleam(ctx, rb, h);
      const m = rb.mid; ctx.strokeStyle = rgba('#070d1b', .55); ctx.lineWidth = 3;
      for (const o of [-.28, .05, .3]) { ctx.beginPath(); m.forEach((q, i) => { const e = h.w * o * (1 - (i / m.length) ** 2.4); i ? ctx.lineTo(q[0] + rb.nm[i][0] * e, q[1] + rb.nm[i][1] * e) : ctx.moveTo(q[0] + rb.nm[i][0] * e, q[1] + rb.nm[i][1] * e); }); ctx.stroke(); }
    });
    ctx.strokeStyle = '#060c19'; ctx.lineWidth = 3.2; ctx.stroke(rb.path);
  }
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
  const gs = 1 / k0, wide = inv(1, 1.12, dil) * 8;
  const fo = (k, a) => lerp(ell(a, IR.rx, IR.ry), glyph.outer[k] * gs, m), pr = lerp(.42, 1, m) * dil;
  const fi = (k, a) => lerp(ell(a, IR.rx * .42 * dil, IR.ry * .42 * dil), glyph.inner[k] * gs * (1 + .05 * amp('trong', t)), m);

  if (face > .001) {
    ctx.save();
    // --- skin
    ctx.fillStyle = lin(ctx, -900, -700, 900, 800, [[0, '#f2c5aa'], [.5, '#fad9c3'], [1, '#ffe4d1']]); ctx.fillRect(-1400, -1000, 2800, 2000);
    ctx.fillStyle = rad(ctx, 420, 640, 40, 620, [[0, rgba('#f58f7d', .55)], [1, rgba('#f58f7d', 0)]]); ctx.fillRect(-1400, -200, 2800, 1300);
    // bridge of the nose and socket, flat cel shadow
    ctx.fillStyle = rgba('#dd9b86', .55); ctx.fill(curvePath([[-1500, -900], [-820, -900], [-760, -420], [-700, -120], [-735, 160], [-800, 420], [-860, 760], [-1500, 900]], true));
    ctx.fillStyle = rgba('#e3a48d', .5); ctx.fill(curvePath([[-760, -330], [-420, -470], [40, -540], [420, -470], [700, -230], [640, -120], [470, -300], [250, -410], [0, -446], [-280, -372], [-500, -170], [-640, 60]], true));
    hair(ctx, t, .35 * hit(t, T(2), .5), rgba('#d08a78', .55));
    // --- eyeball
    const up = lerpPts(UC, UP, o), lo = lerpPts(LO.map(([x, y], i) => [x, y - (i > 0 && i < 6 ? 14 : 0)]), LO, clamp(o)), eye = new Path2D(); curvePath(up, false, .5, eye); curvePath([...lo].reverse(), false, .5, eye, false); eye.closePath();
    const crease = 1 - .25 * clamp(o);
    if (o > .02) clip(ctx, eye, () => {
      ctx.fillStyle = lin(ctx, 0, -330, 0, 330, [[0, '#93a9cb'], [.30, '#cfdcec'], [.7, '#eef3f9'], [1, '#e4ebf5']]); ctx.fillRect(-700, -420, 1400, 860);
      ctx.fillStyle = rgba('#e8a59a', .5); ctx.beginPath(); ctx.ellipse(-556, 182, 74, 44, .3, 0, TAU); ctx.fill();
      ctx.save(); ctx.translate(cx, cy); ctx.scale(dil ** .25, dil ** .25); ctx.translate(-cx, -cy);
      iris(ctx, cx, cy, fo, fi, t, m, dil, flare);
      ctx.restore();
      // hard shadow from the upper lid across the white
      ctx.fillStyle = rgba('#5e78a8', .42); const sh = up.map(([x, y], i) => [x, y + 74 * Math.sin(i / 6 * Math.PI) + 18]); const p = new Path2D(); curvePath(up, false, .5, p); curvePath([...sh].reverse(), false, .5, p, false); p.closePath(); ctx.fill(p);
    });
    // --- lids, creases, lashes
    const cr = up.map(([x, y], i) => [x * 1.02 + (i === 0 ? 34 : 0), y - lerp(20, 86, Math.sin((i + .4) / 6.8 * Math.PI)) * crease - (i === 0 ? -10 : 0)]);
    ink(ctx, cr, 13, '#7a3a3a', { prof: u => Math.sin(Math.PI * clamp(u, .01, .99)) ** .5 });
    ink(ctx, lo.slice(1), 9, '#5a2b33', { prof: u => .15 + .85 * u });
    const lash = [...up.slice(0, 6), [lerp(592, 584, o), lerp(132, 2, o)], [lerp(706, 716, o), lerp(70, 44, o)]], sp = sample(lash, 84), nn = normals(sp), hO = [], w = u => 9 + 58 * Math.sin(Math.PI * clamp(u * .90 + .01)) ** 1.25 * (u > .80 ? lerp(1, .02, ((u - .80) / .20) ** .8) : 1);
    sp.forEach((q, i) => hO.push([q[0] + nn[i][0] * -w(i / 84), q[1] + nn[i][1] * -w(i / 84)])); // band grows away from the eyeball
    const corner = new Path2D(); corner.moveTo(...sp[60]); for (let i = 60; i < 73; i++) corner.lineTo(...sp[i]); corner.lineTo(up[6][0] + 2, up[6][1] + 2); corner.lineTo(...sample(up, 60)[52]); corner.closePath(); ctx.fillStyle = '#0a1024'; ctx.fill(corner);
    ctx.fill(polyPath([...sp, ...hO.reverse()])); hO.reverse();
    // thin blue sheen inside the band
    const s0 = [], s1 = []; for (let i = 20; i <= 62; i++) { const e = Math.sin(Math.PI * (i - 20) / 42), k = w(i / 84); s0.push([sp[i][0] - nn[i][0] * k * .34, sp[i][1] - nn[i][1] * k * .34]); s1.push([sp[i][0] - nn[i][0] * k * (.34 + .24 * e), sp[i][1] - nn[i][1] * k * (.34 + .24 * e)]); }
    ctx.fillStyle = '#2b4f90'; ctx.fill(polyPath([...s0, ...s1.reverse()]));
    for (const [n0, u0, u1, LL, WW, sk] of [[9, .30, .92, 1, 44, 0], [8, .36, .88, .62, 26, .5]]) for (let i = 0; i < n0; i++) {
      const u = lerp(u0, u1, (i + sk) / n0), j = Math.round(u * 84), b = [lerp(sp[j][0], hO[j][0], .8), lerp(sp[j][1], hO[j][1], .8)], tr = Math.sin(t * 31 + i) * 2.5 * (t < T(2) ? smooth(inv(.8, 1.3, t)) : 0);
      const a = lerp(lerp(2.05, .35, u), lerp(-2.0, -.12, u), clamp(o)) + tr * .02, L = (58 + 108 * u ** 1.5) * LL * lerp(1.1, 1, o), bend = lerp(-.55, .62, clamp(o));
      ink(ctx, [b, [b[0] + Math.cos(a) * L * .55, b[1] + Math.sin(a) * L * .55], [b[0] + Math.cos(a) * L * .72 + Math.cos(a - bend) * L * .34, b[1] + Math.sin(a) * L * .72 + Math.sin(a - bend) * L * .34]], WW + 10 * u, '#0a1024', { n: 16, prof: v => (1 - v) ** .9 });
    }
    for (let i = 0; i < 7; i++) { const q = sample(lo, 60)[31 + i * 4], a = lerp(1.9, .75, i / 6), L = 20 + i * 5; ink(ctx, [q, [q[0] + Math.cos(a) * L * .6, q[1] + Math.sin(a) * L * .6], [q[0] + Math.cos(a - .3) * L, q[1] + Math.sin(a - .3) * L]], 9, '#3a1f2c', { n: 8, prof: v => 1 - v }); }
    // sun band travelling across the face before waking
    const bx0 = lerp(-1700, 1500, E.inOutSine(inv(-.1, 2.6, t)));
    ctx.globalCompositeOperation = 'soft-light'; ctx.save(); ctx.transform(1, 0, -.45, 1, 0, 0); ctx.fillStyle = lin(ctx, bx0 - 420, 0, bx0 + 420, 0, [[0, rgba('#ffd890', 0)], [.35, rgba('#ffd493', .62)], [.65, rgba('#ffd493', .62)], [1, rgba('#ffd890', 0)]]); ctx.fillRect(-3000, -1200, 6000, 2400); ctx.restore(); ctx.globalCompositeOperation = 'source-over';
    // eyebrow
    for (let i = 0; i < 46; i++) { const u = i / 45, x = lerp(-430, 560, u), y = -520 - 86 * Math.sin(u * Math.PI * .92) + 60 * u - 10 * o, h = 48 * Math.sin(Math.PI * (u * .9 + .08)) + 8; ink(ctx, [[x, y + h / 2], [x + 38, y - 4], [x + 78, y - h / 2 + 8 * u]], 17, '#1a2036', { n: 8, prof: v => (1 - v) ** .7 }); }
    hair(ctx, t, .35 * hit(t, T(2), .5));
    // pre-dawn blue that lifts as the eye opens
    const nt = 1 - smooth(inv(.2, T(2) + .25, t)); ctx.globalCompositeOperation = 'multiply'; ctx.fillStyle = rgba('#46619c', .80 * nt); ctx.fillRect(-1600, -1100, 3200, 2200); ctx.globalCompositeOperation = 'source-over';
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
    clip(ctx, m < 1 ? (() => { const up = lerpPts(UC, UP, o), e = new Path2D(); curvePath(up, false, .5, e); curvePath([...LO].reverse(), false, .5, e, false); e.closePath(); return m > .5 ? (() => { const q = new Path2D(); q.rect(-4000, -4000, 8000, 8000); return q; })() : e; })() : (() => { const q = new Path2D(); q.rect(-1e5, -1e5, 2e5, 2e5); return q; })(), () => {
      ctx.fillStyle = '#040a18'; ctx.fill(pupil);
      if (portal >= 1) { ctx.globalCompositeOperation = 'destination-out'; ctx.fill(pupil); ctx.globalCompositeOperation = 'source-over'; }
      else if (portal > 0) clip(ctx, pupil, () => { // eight blades swing away from the light
        let R = 0; for (let k = 0; k < 180; k += 6) R = Math.max(R, fi(k, k / 180 * TAU)); const r = R * 1.14 * portal, rot = -1.5 * (1 - portal), P = i => { const a = rot + i * TAU / 8; return [cx + Math.cos(a) * r, cy + Math.sin(a) * r]; }, hole = polyPath(Array.from({ length: 8 }, (_, i) => P(i)));
        for (let i = 0; i < 8; i++) { const a = P(i), b = P(i + 1), u = [cx + Math.cos(rot + (i + 1.6) * TAU / 8) * R * 1.3, cy + Math.sin(rot + (i + 1.6) * TAU / 8) * R * 1.3], v = [b[0] + (b[0] - a[0]) / r * R * 2.2, b[1] + (b[1] - a[1]) / r * R * 2.2]; ctx.fillStyle = i % 2 ? '#0d2350' : '#132f68'; ctx.fill(polyPath([b, v, u])); ctx.strokeStyle = rgba('#5f8fe0', .9); ctx.lineWidth = 3.4; ctx.beginPath(); ctx.moveTo(...a); ctx.lineTo(...v); ctx.stroke(); }
        ctx.globalCompositeOperation = 'destination-out'; ctx.fill(hole); ctx.globalCompositeOperation = 'source-over'; ctx.strokeStyle = rgba('#FFDC8F', 1 - portal * .6); ctx.lineWidth = 6; ctx.stroke(hole);
      });
      ctx.lineWidth = 9; ctx.strokeStyle = rgba('#040a18', .9); ctx.stroke(pupil);
    });
    if (o > .3 && m < 1) { const e = new Path2D(); curvePath(lerpPts(UC, UP, o), false, .5, e); curvePath([...LO].reverse(), false, .5, e, false); e.closePath(); clip(ctx, e, () => { sight(ctx, cx, cy, fo, fi, t, 1 - m); highlights(ctx, cx, cy, t, 1 - m); }); }
  }
  // --- the word
  if (t > T(3) - .2) {
    const ox = cx - glyph.cx * gs, oy = cy - glyph.cy * gs, M = glyph.word.glyphs[0], U = glyph.word.glyphs[1], dx = -glyph.word.glyphs[1].x * gs;
    const fly = E.inQuart(inv(T(4), T(5), t));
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
  if (g > 0 && g < .7) for (const [x, y, r, d] of [[1210, 300, 150, 0], [760, 430, 70, .06], [1330, 640, 60, .1]]) { const u = clamp((g - d) / .5); if (u > 0) star4(ctx, x, y, r * Math.sin(Math.PI * u) ** .7, rgba('#ffffff', .95), .15 + u * .5, .05); }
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
