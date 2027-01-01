// Her face, painted by hand every frame onto the front of the head: eyes, brows, nose, mouth, blush.
import { THREE } from '../gl.js';
import { clamp, lerp, TAU, rgba } from '../core.js';
import { sample, normals, ink, clip, lin, rad } from '../draw.js';
// the painted window on the head, in head heights: x -.42..42, y .02...86 (chin = 0, crown = 1)
export const WIN = { x0: -.42, y0: .02, s: .84 }, uvOf = (x, y) => [(x - WIN.x0) / WIN.s, (y - WIN.y0) / WIN.s];
export const EYE = { x: .168, y: .374 };
export const TINT = { lash: '#1a1230', lash2: '#5b2a3c', line: '#b0584e', lip: '#a8443f', white: '#ffffff', whiteS: '#b9c4e6', iris: ['#0d1f52', '#1556a8', '#2aa3dc', '#9deef2'], ring: '#0b1a44', pupil: '#0a1236', gold: '#ffc861', glow: ['#f4ffe8', '#a9f6ee', '#7fe6f2'], brow: '#20244e', mouth: '#8d2638', tongue: '#f58d86', teeth: '#ffffff', blush: '#ff7f78' };
const K0 = '#0a0a0c'; export const INKT = { ...TINT, lash: K0, lash2: K0, line: K0, lip: K0, whiteS: '#ffffff', iris: [K0, K0, K0, '#ffffff'], ring: K0, pupil: K0, gold: '#ffffff', glow: ['#ffffff', '#ffffff', '#ffffff'], brow: K0, mouth: K0, tongue: '#e5402c', blush: '#ffffff' }; // printed page
export const NEUTRAL = { open: 1, joy: 0, smile: .35, mouth: 0, brow: 0, browIn: 0, gx: 0, gy: 0, iris: 1, blush: .6, shine: 1 };
// one lid line, inner corner to outer corner, in eye units (head heights)
const UP = [[-.099, -.026], [-.083, .024], [-.048, .061], [.002, .077], [.052, .071], [.090, .041], [.110, -.002]], LO = [[-.098, -.022], [-.078, -.050], [-.040, -.072], [.004, -.080], [.050, -.070], [.086, -.042], [.107, -.004]];
const SHUT = [[-.100, -.030], [-.078, -.048], [-.042, -.064], [.004, -.070], [.052, -.062], [.090, -.040], [.114, -.010]], JOY = [[-.104, -.040], [-.080, -.004], [-.044, .022], [.004, .032], [.052, .022], [.090, -.006], [.114, -.044]];
const mixP = (a, b, t) => a.map((p, i) => [lerp(p[0], b[i][0], t), lerp(p[1], b[i][1], t)]);
export function lids(e) { const o = clamp(e.open, 0, 1.12), shut = mixP(SHUT, JOY, e.joy), up = mixP(shut, UP, o), lo = mixP(shut, mixP(LO, LO.map(([x, y]) => [x, y + .030 * (1 - (x / .11) ** 2)]), e.joy), o); return { up, lo }; }
export function eye(c, sg, e, K) { // sg: +1 is her left eye (right on screen). c is in head heights with y up
  const { up, lo } = lids(e), o = e.open, flip = sg > 0 ? 1 : -1, U = sample(up, 36), Lw = sample(lo, 36), shape = new Path2D(); U.forEach((p, i) => i ? shape.lineTo(...p) : shape.moveTo(...p)); for (let i = Lw.length - 1; i >= 0; i--) shape.lineTo(...Lw[i]); shape.closePath();
  c.save(); c.translate(sg * EYE.x, EYE.y); c.rotate(sg * .035); c.scale(flip, 1); // from here +x always points to the temple
  if (o > .06) clip(c, shape, () => {
    c.fillStyle = lin(c, 0, .09, 0, -.06, [[0, K.whiteS], [.42, '#e9eefb'], [.7, K.white], [1, K.white]]); c.fillRect(-.14, -.12, .28, .24);
    const ix = (e.gx * flip) * .030 - .004, iy = e.gy * .020 - .001, rx = .0655 * e.iris, ry = .0825 * e.iris, ir = new Path2D(); ir.ellipse(ix, iy, rx, ry, 0, 0, TAU);
    c.fillStyle = K.ring; c.fill(ir); const inn = new Path2D(); inn.ellipse(ix, iy - .001, rx - .0062, ry - .0066, 0, 0, TAU);
    clip(c, inn, () => {
      c.fillStyle = lin(c, 0, iy + ry, 0, iy - ry, [[0, K.iris[0]], [.34, K.iris[1]], [.66, K.iris[2]], [1, K.iris[3]]]); c.fillRect(ix - rx, iy - ry, rx * 2, ry * 2);
      // spokes, brighter toward the bottom
      for (let i = 0; i < 46; i++) { const a = i / 46 * TAU + .07 * Math.sin(i * 5.1), q = .58 + .3 * Math.abs(Math.sin(i * 3.7)), dn = clamp(.5 - .5 * Math.sin(a)); c.strokeStyle = rgba(i % 2 ? '#dffbff' : '#0c3f86', (i % 2 ? .10 + .42 * dn : .26)); c.lineWidth = .0014 + .0012 * Math.abs(Math.sin(i * 2.3)); c.beginPath(); c.moveTo(ix + Math.cos(a) * rx * .42, iy + Math.sin(a) * ry * .42); c.lineTo(ix + Math.cos(a) * rx * q, iy + Math.sin(a) * ry * q); c.stroke(); }
      // the sunlit floor of the iris
      c.fillStyle = rad(c, ix, iy - ry * .78, 0, rx * 1.05, [[0, rgba(K.glow[0], .95)], [.45, rgba(K.glow[1], .55)], [1, rgba(K.glow[2], 0)]]); c.fillRect(ix - rx, iy - ry, rx * 2, ry);
      // golden corona and pupil
      c.fillStyle = rad(c, ix, iy - .004, .016, .040, [[0, rgba(K.gold, .95)], [.35, rgba(K.gold, .55)], [1, rgba(K.gold, 0)]]); c.beginPath(); c.ellipse(ix, iy - .004, .034 * e.iris, .044 * e.iris, 0, 0, TAU); c.fill();
      c.fillStyle = lin(c, 0, iy + .034, 0, iy - .040, [[0, K.pupil], [.7, K.pupil], [1, '#16357e']]); c.beginPath(); c.ellipse(ix, iy, .0225 * e.iris, .0330 * e.iris, 0, 0, TAU); c.fill();
      // lid shadow over the upper third
      c.fillStyle = lin(c, 0, iy + ry, 0, iy + ry * .12, [[0, rgba('#060c2c', .86)], [.55, rgba('#08133c', .48)], [1, rgba('#08133c', 0)]]); c.fillRect(ix - rx, iy, rx * 2, ry);
    });
    // light from her right-hand side of frame on both eyes: unmirrored highlights
    const h = flip, hx = ix + h * -.021, hy = iy + .030, q = e.shine; if (q > 0) { c.fillStyle = '#ffffff'; c.beginPath(); c.ellipse(hx, hy, .0195 * q, .0235 * q, h * .3, 0, TAU); c.fill(); c.beginPath(); c.ellipse(ix + h * .026, iy - .036, .0092 * q, .0110 * q, 0, 0, TAU); c.fill(); c.fillStyle = rgba('#ffffff', .8); c.beginPath(); c.ellipse(ix + h * -.030, iy - .016, .0040 * q, .0050 * q, 0, 0, TAU); c.fill(); }
    // cast shadow of the lashes on the eyeball
    const sh = new Path2D(); U.forEach((p, i) => i ? sh.lineTo(...p) : sh.moveTo(...p)); for (let i = U.length - 1; i >= 0; i--) sh.lineTo(U[i][0], U[i][1] - .020 * Math.sin(Math.PI * i / 36) ** .6 * Math.min(1, o)); sh.closePath(); c.fillStyle = rgba('#3a3f86', .34); c.fill(sh);
  });
  // upper lash line: a brush stroke, thin at the inner corner, heavy past the middle, flicked at the end
  const end = [lerp(.128, .132, e.joy), lerp(lerp(-.018, -.060, e.joy), .012, o)], path = [...up, end], P = sample(path, 54), Nn = normals(P), th = s => (.0045 + .0200 * Math.sin(Math.PI * clamp(s * 1.02) ** 1.25) ** .8) * lerp(.72, 1, clamp(o)) * (s > .86 ? ((1 - s) / .14) ** .8 : 1), A = [], Bq = []; P.forEach((p, i) => { const s = i / 54, w = th(s), n = Nn[i][1] > 0 ? Nn[i] : [-Nn[i][0], -Nn[i][1]]; A.push([p[0] + n[0] * w * .92, p[1] + n[1] * w * .92]); Bq.push([p[0] - n[0] * w * .16, p[1] - n[1] * w * .16]); });
  const lash = new Path2D(); A.forEach((p, i) => i ? lash.lineTo(...p) : lash.moveTo(...p)); for (let i = Bq.length - 1; i >= 0; i--) lash.lineTo(...Bq[i]); lash.closePath(); c.fillStyle = lin(c, -.10, 0, .12, 0, [[0, K.lash2], [.22, K.lash], [.9, K.lash], [1, K.lash2]]); c.fill(lash);
  // separate lashes: wedges that grow out of the stroke in its outer third
  for (const [s, l, w] of [[.615, .016, .013], [.715, .024, .016], [.805, .029, .018]]) { const i = Math.round(s * 54), p = A[i], a = lerp(1.05, .30, (s - .6) / .22) * lerp(-.5, 1, clamp(o * 1.2)), d = [Math.cos(a), Math.sin(a)], k = l * lerp(.8, 1, o), T = [-d[1], d[0]], q = [p[0] + d[0] * k, p[1] + d[1] * k]; c.fillStyle = K.lash; c.beginPath(); c.moveTo(p[0] - T[0] * w * .5 - d[0] * .008, p[1] - T[1] * w * .5 - d[1] * .008); c.quadraticCurveTo(p[0] + d[0] * k * .5 - T[0] * w * .30, p[1] + d[1] * k * .5 - T[1] * w * .30, q[0], q[1]); c.quadraticCurveTo(p[0] + d[0] * k * .4 + T[0] * w * .10, p[1] + d[1] * k * .4 + T[1] * w * .10, p[0] + T[0] * w * .5 - d[0] * .008, p[1] + T[1] * w * .5 - d[1] * .008); c.fill(); }
  // fold of the lid
  if (o > .2) ink(c, [[-.062, lerp(.02, .084, o)], [-.018, lerp(.04, .1135, o)], [.040, lerp(.035, .1120, o)], [.092, lerp(.01, .0760, o)]], .0046, K.line, { n: 20 });
  // lower lid: only the outer half is drawn, with two small lashes
  { const Lp = Lw.slice(Math.round(36 * .34)); ink(c, Lp.filter((_, i) => i % 4 === 0 || i === Lp.length - 1), .0052, K.lash2, { n: 24, prof: u => .25 + .75 * u }); for (const s of [.70, .84]) { const p = Lw[Math.round(36 * s)]; if (o > .3) ink(c, [p, [p[0] + .008, p[1] - .007], [p[0] + .017, p[1] - .010]], .0046, K.lash2, { n: 6, prof: u => 1 - u }); } }
  c.restore();
}
function brow(c, sg, e, K) { const y = .020 * e.brow, i = .022 * e.browIn; c.save(); c.translate(sg * EYE.x, EYE.y); c.scale(sg > 0 ? 1 : -1, 1); ink(c, [[-.088, .148 + y + i], [-.040, .171 + y + i * .5], [.030, .178 + y], [.104, .146 + y]], .0150, K.brow, { n: 26, prof: u => (.55 + .45 * Math.sin(Math.PI * clamp(u * .9 + .12))) * (1 - u ** 5) * Math.min(1, .5 + u * 6) }); c.restore(); }
function mouth(c, e, K) {
  const s = e.smile, m = e.mouth, w = .046 + .014 * s + .004 * m, cy = .146, up = .013 * s, L = [-w, cy + up], R = [w, cy + up];
  if (m < .04) { ink(c, [L, [-w * .55, cy - .003 - .003 * s], [0, cy - .006 * s], [w * .55, cy - .003 - .003 * s], R], .0066, K.lip, { n: 30, prof: u => .42 + .58 * Math.sin(Math.PI * u) ** .7 }); }
  else {
    const h = .018 + .062 * m, top = [[L[0], L[1]], [-w * .5, cy + .004 * s], [0, cy - .001], [w * .5, cy + .004 * s], [R[0], R[1]]], bot = [[R[0], R[1]], [w * .74, cy - h * .48], [w * .36, cy - h * .90], [0, cy - h], [-w * .36, cy - h * .90], [-w * .74, cy - h * .48], [L[0], L[1]]], T = sample(top, 24), B = sample(bot, 32), p = new Path2D(); [...T, ...B].forEach((q, i) => i ? p.lineTo(...q) : p.moveTo(...q)); p.closePath();
    c.fillStyle = K.mouth; c.fill(p); clip(c, p, () => { c.fillStyle = K.tongue; c.beginPath(); c.ellipse(0, cy - h * 1.02, w * .66, h * .46, 0, 0, TAU); c.fill(); c.fillStyle = K.teeth; const t = new Path2D(); T.forEach((q, i) => i ? t.lineTo(...q) : t.moveTo(...q)); t.lineTo(w * .78, cy - h * .16); t.quadraticCurveTo(0, cy - h * .38, -w * .78, cy - h * .16); t.closePath(); c.fill(t); });
    ink(c, top, .0072, K.lip, { n: 30, prof: u => .55 + .45 * Math.sin(Math.PI * u) }); ink(c, bot, .0052, K.lip, { n: 34, prof: u => .6 + .4 * Math.sin(Math.PI * u) });
  }
  for (const q of [-1, 1]) ink(c, [[q * w, cy + up - .004], [q * (w + .0055), cy + up + .005]], .0052, K.lip, { n: 6 });
  c.fillStyle = rgba('#e08a7c', .55); c.beginPath(); c.ellipse(0, cy - (.030 + .070 * m), .016, .0034, 0, 0, TAU); c.fill();
}
let CV = {};
export function paint(N, ex = {}, K = TINT, name = 'face') {
  const e = { ...NEUTRAL, ...ex }, mk = n => { const c = document.createElement('canvas'); c.width = c.height = N; const t = new THREE.CanvasTexture(c); t.flipY = false; t.premultiplyAlpha = true; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.colorSpace = THREE.NoColorSpace; t.anisotropy = 4; return { c, x: c.getContext('2d', { willReadFrequently: true }), t }; }, F = CV[name + N] ||= { a: mk(), b: mk(), key: '' }, key = JSON.stringify([e, K]);
  if (F.key === key) return { face: F.a.t, over: F.b.t }; F.key = key;
  for (const [o, top] of [[F.a, 0], [F.b, 1]]) {
    const c = o.x; c.setTransform(1, 0, 0, 1, 0, 0); c.globalAlpha = 1; c.clearRect(0, 0, N, N); const s = N / WIN.s; c.setTransform(s, 0, 0, s, -WIN.x0 * s, -WIN.y0 * s); // texture row 0 = y0, so up is +y
    if (!top) {
      for (const q of [-1, 1]) { c.save(); c.translate(q * .208, .246); c.scale(1, .56); c.fillStyle = rad(c, 0, 0, 0, .098, [[0, rgba(K.blush, .52 * e.blush)], [.5, rgba(K.blush, .30 * e.blush)], [1, rgba(K.blush, 0)]]); c.fillRect(-.11, -.11, .22, .22); c.restore(); for (let i = -1; i <= 1; i++) ink(c, [[q * .208 + i * .019 - .006, .234], [q * .208 + i * .019 + .006, .255]], .0040, rgba('#e0584f', .62 * e.blush), { n: 6 }); }
      // nose: a small shadow on the side away from the light, and a touch of light
      c.fillStyle = rgba('#e9a590', .85); c.beginPath(); c.moveTo(-.003, .252); c.quadraticCurveTo(-.0115, .238, -.0095, .2315); c.quadraticCurveTo(-.003, .2285, .0030, .2310); c.quadraticCurveTo(-.003, .238, -.003, .252); c.fill(); ink(c, [[-.0095, .2322], [-.002, .2285], [.0045, .2310]], .0036, K.line, { n: 8 }); c.fillStyle = rgba('#ffffff', .8); c.beginPath(); c.ellipse(.0035, .2465, .0030, .0044, 0, 0, TAU); c.fill();
      mouth(c, e, K);
    }
    for (const q of [-1, 1]) { eye(c, q, e, K); brow(c, q, e, K); }
    o.t.needsUpdate = true;
  }
  return { face: F.a.t, over: F.b.t };
}
