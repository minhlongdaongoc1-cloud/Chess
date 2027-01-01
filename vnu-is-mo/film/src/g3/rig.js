// Skeleton: joint angles in, bones out. Metres; she stands on y = 0, looks along +z, her left is +x.
import { clamp, lerp } from '../core.js'; import { v3 } from './mesh.js';
export const HU = .243, D = Math.PI / 180;
// 3x3 rotations, row major
export const rx = a => { const c = Math.cos(a), s = Math.sin(a); return [1, 0, 0, 0, c, -s, 0, s, c]; }, ry = a => { const c = Math.cos(a), s = Math.sin(a); return [c, 0, s, 0, 1, 0, -s, 0, c]; }, rz = a => { const c = Math.cos(a), s = Math.sin(a); return [c, -s, 0, s, c, 0, 0, 0, 1]; };
export const mm = (a, b) => [a[0] * b[0] + a[1] * b[3] + a[2] * b[6], a[0] * b[1] + a[1] * b[4] + a[2] * b[7], a[0] * b[2] + a[1] * b[5] + a[2] * b[8], a[3] * b[0] + a[4] * b[3] + a[5] * b[6], a[3] * b[1] + a[4] * b[4] + a[5] * b[7], a[3] * b[2] + a[4] * b[5] + a[5] * b[8], a[6] * b[0] + a[7] * b[3] + a[8] * b[6], a[6] * b[1] + a[7] * b[4] + a[8] * b[7], a[6] * b[2] + a[7] * b[5] + a[8] * b[8]];
export const mv = (m, v) => [m[0] * v[0] + m[1] * v[1] + m[2] * v[2], m[3] * v[0] + m[4] * v[1] + m[5] * v[2], m[6] * v[0] + m[7] * v[1] + m[8] * v[2]], mt = (m, v) => [m[0] * v[0] + m[3] * v[1] + m[6] * v[2], m[1] * v[0] + m[4] * v[1] + m[7] * v[2], m[2] * v[0] + m[5] * v[1] + m[8] * v[2]];
export const at = (b, l) => { const q = mv(b.R, l); return [b.p[0] + q[0], b.p[1] + q[1], b.p[2] + q[2]]; };
export const eul = e => mm(ry((e[0] || 0) * D), mm(rx((e[1] || 0) * D), rz((e[2] || 0) * D))); // yaw, pitch (forward +), roll (to her right +), degrees
// rest joints, offsets from the parent joint
export const J = { sp: [0, .105, -.006], ch: [0, .120, -.006], nk: [0, .193, -.024], hd: [0, .096, .012], cl: [.024, .134, -.010], sh: [.089, -.004, -.013], el: .252, wr: .222, hip: [.076, -.036, 0], kn: .392, an: .400, hand: .0 };
export const STAND = {
  root: [0, .901, 0], pel: [0, 0, 0], spine: [0, 0, 0], neck: [0, 0, 0], head: [0, 0, 0], look: 0,
  // arms: flex (forward +), abduct (out +), twist (in +), elbow, wrist flex, wrist bend, hand twist; clav: raise, forward
  armL: [4, 9, 14, 14, 0, 0, 0], armR: [4, 9, 14, 14, 0, 0, 0], clL: [0, 0], clR: [0, 0],
  // legs: flex (forward +), abduct, twist (out +), knee, ankle (toes up +), toe
  legL: [0, 2, 4, 0, 0, 0], legR: [0, 2, 4, 0, 0, 0],
};
export function bones(P) {
  const B = {}, put = (n, R, p) => (B[n] = { R, p }), o = { ...STAND, ...P };
  put('pel', eul(o.pel), o.root); const s = o.spine; put('sp', mm(B.pel.R, eul([s[0] * .45, s[1] * .45, s[2] * .45])), at(B.pel, J.sp)); put('ch', mm(B.sp.R, eul([s[0] * .55, s[1] * .55, s[2] * .55])), at(B.sp, J.ch));
  put('nk', mm(B.ch.R, eul(o.neck)), at(B.ch, J.nk)); { const R = mm(B.nk.R, eul(o.head)); put('hd', R, at(B.nk, J.hd)); }
  for (const [n, sg] of [['L', 1], ['R', -1]]) {
    const c = o['cl' + n], a = o['arm' + n], l = o['leg' + n]; put('cl' + n, mm(B.ch.R, mm(ry(-sg * c[1] * D), rz(sg * c[0] * D))), at(B.ch, [sg * J.cl[0], J.cl[1], J.cl[2]]));
    const S = at(B['cl' + n], [sg * J.sh[0], J.sh[1], J.sh[2]]), Ra = mm(mix3(B.ch.R, B['cl' + n].R, .6), mm(rx(-a[0] * D), mm(rz(sg * a[1] * D), ry(-sg * a[2] * D)))); put('ar' + n, Ra, S); put('fo' + n, mm(Ra, rx(-a[3] * D)), at(B['ar' + n], [0, -J.el, 0])); put('ha' + n, mm(B['fo' + n].R, mm(ry(-sg * (a[6] || 0) * D), mm(rx(-(a[4] || 0) * D), rz(sg * (a[5] || 0) * D)))), at(B['fo' + n], [0, -J.wr, 0]));
    const H = at(B.pel, [sg * J.hip[0], J.hip[1], J.hip[2]]), Rl = mm(B.pel.R, mm(rx(-l[0] * D), mm(rz(sg * l[1] * D), ry(sg * l[2] * D)))); put('th' + n, Rl, H); put('sh' + n, mm(Rl, rx(l[3] * D)), at(B['th' + n], [0, -J.kn, 0])); put('ft' + n, mm(B['sh' + n].R, rx(-(l[4] || 0) * D)), at(B['sh' + n], [0, -J.an, 0]));
  }
  return B;
}
// blend two rotations and square the result up again
export function mix3(a, b, t) { const m = a.map((v, i) => lerp(v, b[i], t)), x = v3.unit([m[0], m[3], m[6]]); let y = [m[1], m[4], m[7]]; y = v3.unit(v3.mad(y, x, -v3.dot(x, y))); const z = v3.cross(x, y); return [x[0], y[0], z[0], x[1], y[1], z[1], x[2], y[2], z[2]]; }
// one line of acting: hips, how far they sink, then every joint from the ground up
export const act = (root, look, pel, spine, neck, head, armL, clL, armR, clR) => ({ root, look, pel, spine, neck, head, armL, armR, clL, clR });
// mix poses channel by channel
export function blend(a, b, t) { const o = {}; for (const k of new Set([...Object.keys(a), ...Object.keys(b)])) { const u = a[k] ?? STAND[k], v = b[k] ?? STAND[k]; o[k] = Array.isArray(u) ? u.map((q, i) => lerp(q, v[i] ?? 0, t)) : typeof u === 'number' ? lerp(u, v, t) : t < .5 ? u : v; } return o; }
// keyed poses on a smooth track: [[time, pose], ...], every channel is a C1 curve through its keys; [time, pose, 'hold'] stops dead
export function poseTrack(K) {
  const ch = [...new Set(K.flatMap(k => Object.keys(k[1])))].filter(c => Array.isArray(STAND[c]) || typeof STAND[c] === 'number'), val = (i, c, j) => { const v = K[i][1][c] ?? STAND[c]; return Array.isArray(v) ? v[j] ?? 0 : v; }, n = K.length;
  return t => { const o = {}; if (t <= K[0][0]) return { ...STAND, ...K[0][1] }; if (t >= K[n - 1][0]) return { ...STAND, ...K[n - 1][1] }; let i = 0; while (t >= K[i + 1][0]) i++; const h = K[i + 1][0] - K[i][0], u = (t - K[i][0]) / h, u2 = u * u, u3 = u2 * u;
    const tan = (m, c, j) => { if (K[m][2] === 'hold' || m === 0 || m === n - 1) return 0; const h0 = K[m][0] - K[m - 1][0], h1 = K[m + 1][0] - K[m][0], d0 = (val(m, c, j) - val(m - 1, c, j)) / h0, d1 = (val(m + 1, c, j) - val(m, c, j)) / h1; return d0 * d1 <= 0 ? 0 : (d0 * h1 + d1 * h0) / (h0 + h1); };
    for (const c of ch) { const len = Array.isArray(STAND[c]) ? STAND[c].length : 1, r = []; for (let j = 0; j < len; j++) r.push((2 * u3 - 3 * u2 + 1) * val(i, c, j) + (u3 - 2 * u2 + u) * h * tan(i, c, j) + (-2 * u3 + 3 * u2) * val(i + 1, c, j) + (u3 - u2) * h * tan(i + 1, c, j)); o[c] = Array.isArray(STAND[c]) ? r : r[0]; } for (const k in K[i][1]) if (!(k in o)) o[k] = K[i][1][k]; return o; };
}
// two-bone IK: returns {dir of first bone, dir of second, bend angle}; pole: where the joint points
// a path through joints with rounded corners: pts, corner radii, and for every sample its position along the chain (joint index + fraction)
export function joints(pts, cut) {
  const seg = pts.slice(1).map((p, i) => v3.dist(p, pts[i])), dir = pts.slice(1).map((p, i) => v3.unit(v3.sub(p, pts[i])));
  return s => { const i = Math.min(seg.length - 1, Math.floor(s)), f = s - i, x = f * seg[i]; for (const k of [i, i + 1]) { if (k < 1 || k >= pts.length - 1) continue; const c = Math.min(cut[k] || 0, seg[k - 1] * .5, seg[k] * .5), g = k === i ? x : x - seg[i]; if (Math.abs(g) < c) { const q = (g + c) / (2 * c), a = v3.mad(pts[k], dir[k - 1], -c), b = v3.mad(pts[k], dir[k], c); return [0, 1, 2].map(j => (1 - q) ** 2 * a[j] + 2 * q * (1 - q) * pts[k][j] + q * q * b[j]); } } return v3.mad(pts[i], dir[i], x); };
}
// rotation-minimising frames down a centre line, starting from side vector x0
export function frames(C, x0) { const n = C.length, F = []; let x = x0; for (let i = 0; i < n; i++) { const t = v3.unit(v3.sub(C[Math.min(n - 1, i + 1)], C[Math.max(0, i - 1)])); x = v3.unit(v3.mad(x, t, -v3.dot(x, t))); F.push([x, v3.cross(t, x), t]); } return F; }
// Feet first: give the ground plan of each foot {x, z, yaw, h: heel lift, y: height of the whole foot} and the legs follow. Hips hang as high as the legs allow, less `drop`
const LEG = (J.kn + J.an) * .9985, BALL = .075, SOLEY = .0785;
export function plant(P, F, drop = 0) {
  const R = eul(P.pel || [0, 0, 0]), T = {}; let top = 1e9; for (const [n, sg] of [['L', 1], ['R', -1]]) { const f = F[n], a = f.yaw * D, ank = v3.add([f.x + Math.sin(a) * BALL, f.y || 0, f.z + Math.cos(a) * BALL], mv(mm(ry(a), rx((f.h || 0) * D)), [0, SOLEY, -BALL])), h = mv(R, [sg * J.hip[0], J.hip[1], J.hip[2]]), dx = ank[0] - P.root[0] - h[0], dz = ank[2] - P.root[2] - h[2]; T[n] = { ank, h }; top = Math.min(top, ank[1] + Math.sqrt(Math.max(.01, LEG * LEG - dx * dx - dz * dz)) - h[1]); }
  P.root = [P.root[0], top - drop, P.root[2]];
  for (const [n, sg] of [['L', 1], ['R', -1]]) {
    const f = F[n], d = mt(R, v3.sub(T[n].ank, v3.add(P.root, T[n].h))), L = clamp(v3.len(d), .25, J.kn + J.an - 1e-4), k = Math.PI - Math.acos(clamp((J.kn ** 2 + J.an ** 2 - L * L) / (2 * J.kn * J.an), -1, 1)), tw = clamp((f.yaw - (P.pel?.[0] || 0)) * sg, -20, 45), u = mv(ry(sg * tw * D), [0, -J.kn - J.an * Math.cos(k), -J.an * Math.sin(k)]), r = Math.hypot(u[0], u[1]), A = -Math.acos(clamp(d[0] / r, -1, 1)) - Math.atan2(u[1], u[0]), y = Math.sin(A) * u[0] + Math.cos(A) * u[1]; let th = Math.atan2(d[2], d[1]) - Math.atan2(u[2], y); th = Math.atan2(Math.sin(th), Math.cos(th));
    const Rs = mm(mm(R, mm(rx(th), mm(rz(A), ry(sg * tw * D)))), rx(k)), q = Math.hypot(Rs[4], Rs[5]), ph = Math.atan2(Rs[4], Rs[5]), e = Math.acos(clamp(-Math.sin((f.h || 0) * D) / q, -1, 1)), a1 = ph + e, a2 = ph - e, w = x => Math.abs(Math.atan2(Math.sin(x), Math.cos(x))), an = w(a1) < w(a2) ? a1 : a2; P['leg' + n] = [-th / D, sg * A / D, tw, k / D, Math.atan2(Math.sin(an), Math.cos(an)) / D, 0];
  } return P;
}
