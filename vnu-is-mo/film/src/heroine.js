// The student. White áo dài, navy backpack, gold ribbon, sneakers. Drawn as cel animation: flat light, one shade, one pen line.
import { lerp, clamp, TAU, rgba, noise1, inv, smooth, E } from './core.js';
import { curvePath, polyPath, sample, normals, ribbon, ink, clip, lin, rad } from './draw.js';
export const PALT = {
  day: { skin: '#ffe3cf', skinS: '#f2bda6', skinL: '#a85a4c', cloth: '#fffdf6', clothS: '#b9c8ec', clothD: '#8fa4d6', line: '#1b2a52', hair: '#17284f', hairS: '#0c1734', hairL: '#4f86cf', bag: '#1d3f7c', bagS: '#12294f', rib: '#F8B040', ribS: '#c9761c', sole: '#F8B040', rim: '#fff3cf' },
  ink: { skin: '#ffffff', skinS: '#ffffff', skinL: '#0a0a0c', cloth: '#ffffff', clothS: '#0a0a0c', clothD: '#0a0a0c', line: '#0a0a0c', hair: '#0a0a0c', hairS: '#0a0a0c', hairL: '#ffffff', bag: '#0a0a0c', bagS: '#0a0a0c', rib: '#E5402C', ribS: '#0a0a0c', sole: '#E5402C', rim: '#ffffff' },
  night: { skin: '#a9a6cf', skinS: '#6f6ea6', skinL: '#40406f', cloth: '#c3d3f7', clothS: '#6d7fbe', clothD: '#4d5c9b', line: '#0c1534', hair: '#101b3c', hairS: '#091128', hairL: '#3a63a8', bag: '#142a58', bagS: '#0c1a38', rib: '#e0a24a', ribS: '#8f5a20', sole: '#e0a24a', rim: '#ffd9a0' },
};
const A2 = (x, y) => [x, y], add = (a, b) => [a[0] + b[0], a[1] + b[1]], pol = (l, a) => [Math.sin(a) * l, Math.cos(a) * l]; // angle from straight down, + = forward
// flat colour + offset light copy + pen line
export function cel(ctx, p, lit, shd, dx, dy, line, lw) { if (lw) { ctx.strokeStyle = line; ctx.lineWidth = lw * 2; ctx.lineJoin = 'round'; ctx.stroke(p); } ctx.fillStyle = shd; ctx.fill(p); ctx.save(); ctx.clip(p); ctx.translate(dx, dy); ctx.fillStyle = lit; ctx.fill(p); ctx.restore(); }
// periodic cubic through [[phase, value], ...]
const cyc = (k, p) => { const n = k.length; p = ((p % 1) + 1) % 1; let i = 0; while (i < n - 1 && p >= k[i + 1][0]) i++; const g = j => { const m = ((j % n) + n) % n; return [k[m][0] + Math.floor(j / n), k[m][1]]; }, a = g(i - 1), b = g(i), c = g(i + 1), d = g(i + 2), h = c[0] - b[0], u = (p - b[0]) / h, m0 = (c[1] - a[1]) / (c[0] - a[0]) * h, m1 = (d[1] - b[1]) / (d[0] - b[0]) * h, u2 = u * u, u3 = u2 * u; return (2 * u3 - 3 * u2 + 1) * b[1] + (u3 - 2 * u2 + u) * m0 + (3 * u2 - 2 * u3) * c[1] + (u3 - u2) * m1; };
const D = Math.PI / 180, THIGH = [[0, 34], [.15, 10], [.34, -30], [.48, -14], [.62, 26], [.78, 62], [.91, 50]], KNEE = [[0, 16], [.14, 40], [.33, 12], [.48, 84], [.62, 114], [.78, 82], [.92, 26]], FOOT = [[0, 14], [.10, 0], [.22, -4], [.34, -52], [.48, -78], [.62, -52], [.80, -16], [.93, 12]], BOB = [[0, 0], [.14, 20], [.34, 2], [.44, -20]];
export const HIP = 512;
export function runPose(ph) {   // ph in cycles; a foot lands at ph = 0 (near) and .5 (far)
  const p = ((ph % .5) + .5) % .5, leg = q => { const a = cyc(THIGH, q) * D, b = a - cyc(KNEE, q) * D; return { a, b, f: cyc(FOOT, q) * D }; };
  const sw = Math.cos(ph * TAU);
  return { hip: [0, -HIP + cyc(BOB.map(([x, v]) => [x * 2, v]), p * 2)], near: leg(ph), far: leg(ph + .5), lean: 15 * D + .02 * Math.cos(p * 4 * Math.PI), armN: [(-6 - 46 * sw) * D, 96 * D], armF: [(-2 + 48 * sw) * D, 92 * D], tw: sw };
}
export function shoe(ctx, x, y, a, P, near) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(-a); const dk = near ? 0 : .5;
  const up = curvePath([[-27, 30], [-29, 6], [-24, -18], [-2, -22], [20, -20], [30, -10], [54, 8], [80, 17], [95, 28], [96, 40], [-26, 40]], true, .42);
  cel(ctx, up, near ? '#ffffff' : P.clothS, near ? P.clothS : P.clothD, 6, -9, P.line, 3);
  clip(ctx, up, () => { ctx.fillStyle = P.sole; ctx.fill(polyPath([[-2, 42], [18, -8], [32, -4], [16, 42]])); ctx.fill(polyPath([[-34, 6], [-14, 6], [-14, -14], [-34, -14]])); ctx.fillStyle = near ? '#ffffff' : P.clothS; ctx.beginPath(); ctx.ellipse(98, 40, 32, 22, 0, 0, TAU); ctx.fill(); ctx.strokeStyle = P.line; ctx.lineWidth = 2; ctx.stroke(); });
  ctx.strokeStyle = P.line; ctx.lineWidth = 2.6; for (let i = 0; i < 4; i++) { ctx.beginPath(); ctx.moveTo(24 + i * 11, -13 + i * 7); ctx.lineTo(34 + i * 10, 2 + i * 6); ctx.stroke(); }
  const so = curvePath([[-31, 34], [30, 37], [98, 33], [106, 42], [98, 53], [30, 53], [-28, 54], [-36, 44]], true, .4); cel(ctx, so, near ? '#ffffff' : P.clothS, P.clothD, 0, -7, P.line, 3); ctx.strokeStyle = P.bag; ctx.lineWidth = 3; ctx.beginPath(); ctx.moveTo(-32, 46); ctx.lineTo(102, 45); ctx.stroke();
  ctx.restore();
}
function leg(ctx, hip, L, P, near, lag) {
  const k = add(hip, pol(236, L.a)), an = add(k, pol(222, L.b)), d = [an[0] - k[0], an[1] - k[1]], l = Math.hypot(...d);
  shoe(ctx, an[0] + d[0] / l * 16, an[1] + d[1] / l * 16, L.f, P, near);
  const hem = [an[0] - lag * 26, an[1] - 4], pts = [add(hip, [0, -14]), [lerp(hip[0], k[0], .55) + 5 * Math.cos(L.a), lerp(hip[1], k[1], .55)], k, [lerp(k[0], hem[0], .5) - lag * 8, lerp(k[1], hem[1], .5)], hem], w = u => u < .5 ? lerp(108, 76, u * 2) : lerp(76, 104, (u - .5) * 2), rb = ribbon(pts, 1, w, 26);
  cel(ctx, rb.path, near ? P.cloth : P.clothS, near ? P.clothS : P.clothD, near ? 15 : 12, -7, P.line, 3.4);
  // knee and hem folds
  const f = (i, o0, o1, c, wd) => { const q = rb.mid[i], n = rb.nm[i], h = w(i / 26) / 2; ink(ctx, [[q[0] - n[0] * h * o0, q[1] - n[1] * h * o0], [q[0] + 6, q[1] + 10], [q[0] + n[0] * h * o1, q[1] + n[1] * h * o1 + 12]], wd, c, { n: 10 }); };
  f(12, -.9, -.1, P.clothD, 5); f(14, -.9, .1, P.clothD, 6); f(16, -.9, -.3, P.clothD, 4); f(22, .8, .2, P.clothD, 5);
}
export function arm(ctx, sh, a, e, P, near, { hold = null, fist = 1 } = {}) { // a: upper-arm angle, e: elbow bend forward
  const el = add(sh, pol(140, a)), wr = add(el, pol(128, a + e)), hd = add(el, pol(154, a + e));
  if (hold) { ctx.save(); ctx.translate(...hd); ctx.rotate(-(a + e) + hold.a); mallet(ctx, P, hold.s || 1); ctx.restore(); }
  ctx.save(); ctx.translate(...hd); ctx.rotate(-(a + e)); const h = curvePath([[-15, -22], [13, -22], [21, -4], [19, 14], [6, 23], [-12, 19], [-19, 0]], true, .5); cel(ctx, h, near ? P.skin : P.skinS, P.skinS, 4, -5, P.line, 2.8); ctx.strokeStyle = P.skinL; ctx.lineWidth = 2; for (const o of [-6, 2, 10]) { ctx.beginPath(); ctx.moveTo(20 - Math.abs(o) * .2, o); ctx.lineTo(6, o + 2); ctx.stroke(); } ctx.restore();
  const w = u => u < .5 ? lerp(62, 50, u * 2) : lerp(50, 46, (u - .5) * 2), rb = ribbon([sh, [lerp(sh[0], el[0], .5), lerp(sh[1], el[1], .5)], el, [lerp(el[0], wr[0], .5), lerp(el[1], wr[1], .5)], wr], 1, w, 22);
  cel(ctx, rb.path, near ? P.cloth : P.clothS, near ? P.clothS : P.clothD, 9, -9, P.line, 3.2);
  for (const [i, o] of [[9, .1], [11, .3], [13, 0]]) { const q = rb.mid[i], n = rb.nm[i]; ink(ctx, [[q[0] + n[0] * 24, q[1] + n[1] * 24], [q[0] + n[0] * 4, q[1] + n[1] * 4 + 4], [q[0] - n[0] * 20 * o, q[1] - n[1] * 20 * o]], 4.5, P.clothD, { n: 8 }); }
  return { el, wr, hd };
}
export function mallet(ctx, P, s = 1) { // drum stick with a red cloth, held at the origin, head towards -y
  ctx.save(); ctx.scale(s, s); const st = polyPath([[-8, 74], [-7, -196], [7, -196], [8, 74]]); cel(ctx, st, '#d99a4e', '#8d5424', 4, 0, '#3a1d12', 3); const hd = curvePath([[-22, -190], [-30, -222], [-20, -254], [0, -264], [20, -254], [30, -222], [22, -190]], true, .5); cel(ctx, hd, '#e8462f', '#a11f2a', 7, -8, '#3a1d12', 3.2); ctx.strokeStyle = '#F8B040'; ctx.lineWidth = 6; ctx.beginPath(); ctx.moveTo(-22, -193); ctx.lineTo(22, -193); ctx.stroke(); ctx.restore();
}
// hair as flowing ribbons. roots in head space, wind in px, phase t
function strands(ctx, list, t, P, { wind = 1, up = 0, rim = null } = {}) {
  for (const s of list) {
    const N = 6, pts = []; for (let i = 0; i <= N; i++) { const u = i / N, w = Math.sin(t * 9.2 - u * 4.6 + s.ph) * s.amp * u ** 1.2 + Math.sin(t * 5.1 - u * 2.6 + s.ph * 2.1) * s.amp * .5 * u; pts.push([s.x - s.L * u * wind + s.c * u * (1 - u), s.y + (s.d + up * .6) * u ** 1.3 * 1 + w + (1 - wind) * s.L * u]); }
    const rb = ribbon(pts, s.w, u => (.5 + .5 * Math.sin(Math.PI * Math.min(1, u * 1.25 + .15))) * (1 - u ** 2.6) ** .8, 30);
    ctx.fillStyle = s.z ? P.hair : P.hairS; ctx.fill(rb.path);
    clip(ctx, rb.path, () => { const m = rb.mid; ctx.strokeStyle = P.hairS; ctx.lineWidth = 2.4; for (const o of [-.2, .16]) { ctx.beginPath(); m.forEach((q, i) => ctx.lineTo(q[0] + rb.nm[i][0] * s.w * o * (1 - i / 31), q[1] + rb.nm[i][1] * s.w * o * (1 - i / 31))); ctx.stroke(); }
      if (s.z) for (const [o, a, b, k] of [[.25, 5, 14, .10], [.13, 7, 12, .06], [.27, 17, 23, .07]]) { const q = []; for (let i = a; i <= b; i++) q.push([m[i][0] + rb.nm[i][0] * s.w * o, m[i][1] + rb.nm[i][1] * s.w * o]); ink(ctx, q, s.w * k, P.hairL, { n: 14 }); } });
    ctx.strokeStyle = P.line; ctx.lineWidth = 2.4; ctx.stroke(rb.path);
  }
}
const LONG = [[-10, -70, 300, 30, 120, 22, .1, 0], [-40, 10, 330, 96, 104, 26, 1.2, 0], [-30, -84, 400, -58, 62, 32, .3, 0], [-66, 40, 290, 120, 52, 30, 1.8, 0], [-34, -96, 330, -74, 46, 30, .9, 1], [-58, -58, 440, -26, 84, 36, .1, 1], [-70, -18, 430, 24, 88, 36, .7, 1], [-68, 22, 350, 78, 66, 32, 1.4, 1], [-58, 52, 220, 118, 34, 26, 2.1, 1]].map(([x, y, L, d, w, amp, ph, z]) => ({ x, y, L, d, w, amp, ph, z, c: 0 }));
export function bow(ctx, x, y, s, t, P, wind = 1) {
  ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
  for (const [o, d, w] of [[0, 40, 26], [1.3, 74, 22]]) { const pts = [0, .25, .5, .75, 1].map(u => [-16 - 190 * u * wind, 6 + d * u + Math.sin(t * 9.6 - u * 4.4 + o) * 26 * u + (1 - wind) * 170 * u]), rb = ribbon(pts, w, u => .7 + .5 * u, 20); cel(ctx, rb.path, P.rib, P.ribS, 0, -6, P.line, 2.6); }
  for (const f of [-1, 1]) { const l = curvePath([[0, 0], [-34, f * 40 - 10], [-70, f * 46 - 8], [-74, f * 12 - 4], [-30, f * 4]], true, .5); cel(ctx, l, P.rib, P.ribS, 5, -7, P.line, 2.8); ink(ctx, [[-10, f * 6], [-34, f * 18], [-54, f * 26]], 5, P.ribS, { n: 8 }); }
  const k = curvePath([[10, -13], [-10, -15], [-15, 0], [-10, 15], [10, 12], [14, 0]], true, .5); cel(ctx, k, P.rib, P.ribS, 3, -5, P.line, 2.6); ctx.restore();
}
// head in profile, facing right; origin at the skull centre, skull radius 100
export function headSide(ctx, t, P, { smile = 1, blink = 0, wind = 1, up = 0, look = 0 } = {}) {
  strands(ctx, LONG.filter(s => !s.z), t, P, { wind, up }); strands(ctx, LONG.filter(s => s.z), t, P, { wind, up });
  // face
  const f = curvePath([[40, -92], [74, -62], [89, -36], [93, -16], [89, -2], [94, 9], [105, 21], [101, 28], [94, 31], [97.5, 38], [94, 43], [96, 49], [89.5, 55], [90, 67], [80, 80], [58, 82], [32, 70], [8, 46], [-8, 20], [-20, -40], [0, -90]], true, .44);
  cel(ctx, f, P.skin, P.skinS, 0, 0, P.skinL, 2.3);
  clip(ctx, f, () => { ctx.fillStyle = P.skinS; ctx.fill(curvePath([[-30, -30], [22, -26], [18, 20], [26, 48], [50, 70], [84, 83], [50, 104], [-20, 66]], true, .5)); ctx.fill(curvePath([[30, -100], [104, -60], [100, -24], [74, -34], [46, -26], [20, -10], [10, -60]], true, .5)); ctx.fillStyle = rad(ctx, 62, 40, 2, 26, [[0, rgba('#ff7b72', .55)], [1, rgba('#ff7b72', 0)]]); ctx.fillRect(30, 10, 64, 60); ctx.strokeStyle = rgba('#d9564f', .55); ctx.lineWidth = 2; for (const o of [0, 8, 16]) { ctx.beginPath(); ctx.moveTo(56 + o, 36); ctx.lineTo(51 + o, 45); ctx.stroke(); } });
  // mouth
  if (smile > 0) { const m = curvePath([[93.5, 41.5], [86, 43], [77, 40], [78.5, 47 + 5 * smile], [86, 53 + 4 * smile], [92.5, 49]], true, .4); ctx.fillStyle = '#93303c'; ctx.fill(m); clip(ctx, m, () => { ctx.fillStyle = '#ffffff'; ctx.fillRect(66, 36, 32, 10.5); ctx.fillStyle = '#ee7f7f'; ctx.beginPath(); ctx.ellipse(86, 60, 11, 8, 0, 0, TAU); ctx.fill(); }); ctx.strokeStyle = P.skinL; ctx.lineWidth = 2.4; ctx.stroke(m); ink(ctx, [[79, 43], [75, 40], [73.5, 37]], 2.8, P.skinL, { n: 6 }); }
  // eye
  const o = 1 - blink, eye = curvePath([[50, 6], [62, -8 * o + 8 * blink], [77, -9 * o + 10 * blink], [84, 3], [84, 18], [80, 29], [66, 31], [54, 22]], true, .5);
  ctx.fillStyle = '#ffffff'; ctx.fill(eye); clip(ctx, eye, () => { ctx.fillStyle = '#c5d3ee'; ctx.fillRect(40, -14, 60, 13); const ir = new Path2D(); ir.ellipse(73 + look, 12, 12.5, 20, .04, 0, TAU); ctx.fillStyle = lin(ctx, 0, -8, 0, 32, [[0, '#071634'], [.4, '#0f4591'], [.75, '#2f9fdc'], [1, '#ffd98c']]); ctx.fill(ir); ctx.strokeStyle = '#06112a'; ctx.lineWidth = 2.6; ctx.stroke(ir); ctx.fillStyle = '#050d20'; ctx.beginPath(); ctx.ellipse(74 + look, 11, 5.4, 9.5, .04, 0, TAU); ctx.fill(); ctx.fillStyle = '#ffffff'; ctx.beginPath(); ctx.ellipse(69 + look, 2, 5, 6.4, -.2, 0, TAU); ctx.fill(); ctx.beginPath(); ctx.arc(78 + look, 22, 2.8, 0, TAU); ctx.fill(); });
  ink(ctx, [[42, 12], [50, 1], [62, -9], [77, -11], [87, -2], [90, 6]], 9.5, '#0a1024', { n: 26, prof: u => .25 + .75 * Math.sin(Math.PI * clamp(u * .85 + .12)) }); for (const [x, y, dx, dy] of [[86, -4, 11, -7], [80, -10, 9, -9], [46, 6, -9, -1]]) ink(ctx, [[x, y], [x + dx * .6, y + dy * .4], [x + dx, y + dy]], 6, '#0a1024', { n: 8, prof: v => 1 - v }); ink(ctx, [[58, 30], [68, 33], [80, 30]], 3.2, P.skinL, { n: 10 });
  ink(ctx, [[48, -24], [66, -34], [82, -35], [92, -29]], 6, P.hairS, { n: 14, prof: u => .3 + .7 * Math.sin(Math.PI * clamp(u * .9)) }); ink(ctx, [[101, 28], [96, 28], [94, 25]], 2.6, P.skinL, { n: 6 });
  // skull cap, ear lock, bangs blown back
  const cap = curvePath([[84, -58], [72, -92], [34, -118], [-18, -122], [-72, -98], [-104, -50], [-104, 4], [-84, 48], [-56, 64], [-34, 40], [-16, 8], [6, -20], [40, -44], [62, -50]], true, .5);
  ctx.fillStyle = P.hair; ctx.fill(cap); clip(ctx, cap, () => { ctx.fillStyle = P.hairS; ctx.fill(curvePath([[-110, -30], [-60, -14], [-20, -30], [0, -10], [-30, 60], [-120, 80]], true, .5)); ctx.strokeStyle = P.hairS; ctx.lineWidth = 2.6; for (let i = 0; i < 8; i++) { const u = i / 7; ctx.beginPath(); ctx.moveTo(lerp(70, 10, u), lerp(-70, -118, u)); ctx.quadraticCurveTo(lerp(10, -70, u), lerp(-96, -100, u), lerp(-70, -104, u), lerp(20, -40, u)); ctx.stroke(); }
    for (const [a, b, r, w] of [[-2.42, -2.06, 90, 9], [-2.0, -1.70, 93, 11], [-1.64, -1.16, 95, 11], [-1.10, -.94, 94, 6], [-2.26, -1.90, 76, 6], [-1.56, -1.28, 81, 6]]) ink(ctx, [0, .25, .5, .75, 1].map(u => [Math.cos(lerp(a, b, u)) * r, -14 + Math.sin(lerp(a, b, u)) * r]), w, P.hairL, { n: 12 }); });
  ctx.strokeStyle = P.line; ctx.lineWidth = 3; ctx.stroke(cap);
  const w1 = Math.sin(t * 9.2 + .4) * 7, w2 = Math.sin(t * 9.2 + 1.6) * 8;
  for (const [pts, w] of [[[[36, -96], [66, -84], [90, -58], [84, -24 + w1 * .5]], 40], [[[20, -98], [48, -76], [62, -44], [44, -6 + w1]], 44], [[[2, -88], [26, -58], [28, -22], [2, 16 + w2]], 40], [[[14, -60], [22, -14], [10, 34], [-34, 84 + w2]], 30], [[[54, -96], [86, -82], [104, -60], [112, -38 + w2 * .6]], 22]]) { const rb = ribbon(pts, w, u => (.55 + .45 * Math.sin(Math.PI * Math.min(1, u * 1.1 + .2))) * (1 - u ** 2.2), 22); ctx.fillStyle = P.hair; ctx.fill(rb.path); { const q = []; for (let i = 4; i < 11; i++) q.push([rb.mid[i][0] - rb.nm[i][0] * w * .16, rb.mid[i][1] - rb.nm[i][1] * w * .16]); ink(ctx, q, w * .13, P.hairL, { n: 10 }); } ctx.strokeStyle = P.line; ctx.lineWidth = 2.6; ctx.stroke(rb.path); }
  bow(ctx, -78, -58, .95, t, P, wind);
}
// full figure, side view; feet touch y = 0 at contact
export function runner(ctx, pose, t, P = PALT.day, { hold = true, smile = 1, blink = 0 } = {}) {
  const { hip, near, far, lean } = pose, up = (l, o = 0) => [hip[0] + Math.sin(lean) * l + Math.cos(lean) * o, hip[1] - Math.cos(lean) * l + Math.sin(lean) * o], chest = up(178), neck = up(252, 4), shN = up(222, -12), shF = up(224, 16), v = pose.tw || 0;
  const fl = (x0, y0, L, d, w0, ph, amp, n = 7) => { const pts = []; for (let i = 0; i < n; i++) { const u = i / (n - 1); pts.push([x0 - L * u, y0 + d * u ** 1.4 + Math.sin(t * 9.4 - u * 5.2 + ph) * amp * u ** 1.1]); } return ribbon(pts, w0, u => .78 + .42 * u, 32); };
  arm(ctx, shF, ...pose.armF, P, false);
  leg(ctx, add(hip, [6, 0]), far, P, false, .8);
  // rear panel of the áo dài, streaming
  const back = fl(hip[0] - 14, hip[1] - 60, 400, 96, 120, .3, 46); cel(ctx, back.path, P.cloth, P.clothS, 4, -26, P.line, 3.4); folds(ctx, back, 120, P);
  // backpack
  ctx.save(); const bp = up(140, -78); ctx.translate(bp[0], bp[1] + 7 * Math.sin(t * TAU / .375 * 1 + 2)); ctx.rotate(lean + .06); const bg = curvePath([[36, -92], [-26, -96], [-66, -66], [-76, 10], [-64, 72], [-10, 86], [38, 78]], true, .42); cel(ctx, bg, P.bag, P.bagS, 10, -14, P.line, 3.4); ctx.strokeStyle = P.bagS; ctx.lineWidth = 4; ctx.beginPath(); ctx.moveTo(-70, -8); ctx.quadraticCurveTo(-20, 6, 36, -4); ctx.stroke(); const pk = curvePath([[-62, 14], [8, 20], [6, 66], [-52, 62]], true, .3); ctx.fillStyle = P.bagS; ctx.fill(pk); ctx.stroke(pk);
  ctx.fillStyle = P.rib; for (const s of [-1, 1]) ctx.fill(polyPath([[-20, -50], [-20 + s * 22, -58], [-20 + s * 22, -30], [-20, -22]])); ctx.restore();
  leg(ctx, hip, near, P, true, 1);
  // front panel lies on the leading thigh, then the wind takes it
  const kn = add(hip, pol(236, near.a)), fw = Math.max(0, Math.sin(near.a)), pt = [up(66, 0), [lerp(hip[0], kn[0], .30) + 10 + 18 * fw, lerp(hip[1], kn[1], .34)], [lerp(hip[0], kn[0], .62) - 6 + 16 * fw, lerp(hip[1], kn[1], .74) + 6], [lerp(hip[0], kn[0], .55) - 74, lerp(hip[1], kn[1], .96) + 26 + Math.sin(t * 9.4 - 1.2) * 12], [lerp(hip[0], kn[0], .4) - 176, lerp(hip[1], kn[1], .98) + 34 + Math.sin(t * 9.4 - 2.4) * 26]], fr = ribbon(pt, 1, u => lerp(84, 150, u ** .7) + 10 * Math.sin(t * 9.4 - u * 4), 34);
  cel(ctx, fr.path, P.cloth, P.clothS, 16, -18, P.line, 3.4); folds(ctx, fr, 126, P);
  // torso
  const to = curvePath([up(256, -22), up(226, -44), up(160, -46), up(96, -32), up(52, -42), up(20, -48), up(14, 40), up(60, 36), up(104, 36), up(160, 56), up(206, 46), up(246, 28)], true, .46); cel(ctx, to, P.cloth, P.clothS, 16, -8, P.line, 0); for (const sd of [[[256, -22], [226, -44], [160, -46], [96, -32], [52, -42], [30, -46]], [[246, 28], [206, 46], [160, 56], [104, 36], [60, 36], [34, 40]]]) { ctx.strokeStyle = P.line; ctx.lineWidth = 3.4; ctx.stroke(curvePath(sd.map(q => up(...q)), false, .46)); }
  clip(ctx, to, () => { ink(ctx, [up(246, 14), up(214, 12), up(186, -30)], 4, P.clothD, { n: 14 }); for (const [a, b] of [[[96, -30], [90, 24]], [[84, -34], [74, 10]], [[110, 34], [100, 0]]]) ink(ctx, [up(...a), up((a[0] + b[0]) / 2 - 5, (a[1] + b[1]) / 2), up(...b)], 5, P.clothS, { n: 10 }); });
  // backpack strap
  const st = ribbon([up(232, -40), up(214, 6), up(168, 14), up(128, -22), up(112, -46)], 20, () => 1, 18); cel(ctx, st.path, P.bag, P.bagS, 4, -4, P.line, 2.8);
  // neck, collar, head
  const hd = up(338, 24), nk = polyPath([up(300, -20), up(252, -24), up(250, 20), up(300, 26)]); ctx.fillStyle = P.skinS; ctx.fill(nk); const co = curvePath([up(268, -28), up(246, -30), up(244, 26), up(272, 30)], true, .3); cel(ctx, co, P.cloth, P.clothS, 9, -3, P.line, 3); 
  ctx.save(); ctx.translate(...hd); ctx.rotate(lean * .25 + .02 * v); ctx.scale(.86, .86); headSide(ctx, t, P, { smile, blink }); ctx.restore();
  const h = arm(ctx, shN, ...pose.armN, P, true, hold ? { hold: { a: pose.stick ?? -1.25, s: .92 } } : {});
  return { head: hd, hand: h.hd, chest };
}
function folds(ctx, rb, w, P) { clip(ctx, rb.path, () => { for (const [o, a, b, k] of [[-.18, 2, 24, 8], [.12, 5, 30, 10], [.32, 1, 18, 6]]) { const q = []; for (let i = a; i <= b; i += 4) q.push([rb.mid[i][0] + rb.nm[i][0] * w * o, rb.mid[i][1] + rb.nm[i][1] * w * o]); ink(ctx, q, k, P.clothS, { n: 20 }); } }); }
