// Hair as an animator thinks of it: locks with a root, a flow and a point. Each lock is a lens-shaped blade swept along its flow.
import { lerp, TAU, smooth, rng } from '../core.js';
import { Soup, v3 } from './mesh.js'; import { MAT } from './toon.js';
export const HC = [0, .590, -.065], HR = [.412, .480, .495], D = Math.PI / 180;
// the hair shell: elevation e, azimuth a (0 = nose, + = her left), k = height above the shell. Under the equator hair simply hangs.
export function shell(e, a, k = 0) { const c = e > 0 ? Math.cos(e) : 1, y = e > 0 ? Math.sin(e) : e, r = 1 + k; return [HC[0] + HR[0] * r * c * Math.sin(a), HC[1] + HR[1] * (e > 0 ? r : 1) * y, HC[2] + HR[2] * r * c * Math.cos(a)]; }
export const shellN = (e, a) => { const c = e > 0 ? Math.cos(e) : 1, y = e > 0 ? Math.sin(e) : 0; return v3.unit([c * Math.sin(a) / HR[0], y / HR[1], c * Math.cos(a) / HR[2]]); };
export const COLS = 12;
// cross-section of a lock: bulging outside, flat inside
const SEC = Array.from({ length: COLS }, (_, j) => { const a = j / COLS * TAU, x = Math.cos(a), y = Math.sin(a); return { x: Math.sign(x) * Math.abs(x) ** .85, y: y > 0 ? y ** .9 : -.45 * (-y) ** .9, nx: x, ny: y }; });
// write a lock into arrays from `o` on. P: centre line, N: outward directions, W: width, th: thickness, prof(u): width along it
export function sweep(pos, nor, o, P, N, W, th, prof, round = .8, slant = 0) {
  const n = P.length; let k = o * 3;
  for (let i = 0; i < n; i++) {
    const u = i / (n - 1), T = v3.unit(v3.sub(P[Math.min(n - 1, i + 1)], P[Math.max(0, i - 1)])); let nn = N[i]; nn = v3.unit(v3.mad(nn, T, -v3.dot(nn, T))); const B = v3.cross(T, nn), w = W * prof(u) * .5, h = th * Math.min(1, prof(u) * 1.15);
    const cut = slant * (i / (n - 1)) ** 9; for (const s of SEC) { const c = s.x * w, d = s.y * h, e = s.x * cut; pos[k] = P[i][0] + B[0] * c + nn[0] * d + T[0] * e; pos[k + 1] = P[i][1] + B[1] * c + nn[1] * d + T[1] * e; pos[k + 2] = P[i][2] + B[2] * c + nn[2] * d + T[2] * e; let x = B[0] * s.nx * round + nn[0] * s.ny, y = B[1] * s.nx * round + nn[1] * s.ny, z = B[2] * s.nx * round + nn[2] * s.ny; const l = Math.hypot(x, y, z) || 1; nor[k] = x / l; nor[k + 1] = y / l; nor[k + 2] = z / l; k += 3; }
  }
}
export const TIP = (a = .30, p = 3.2, q = .8) => u => Math.min(1, a + u * 3.2) * Math.max(0, 1 - u ** p) ** q;
// add a lock to a soup; ring(u) gives the coordinate the highlight is painted in
export function lock(S, P, N, W, th, prof, { m = MAT.hair, lw = 1, ring = () => -9, round } = {}) {
  const b = S.count, n = P.length; for (let i = 0; i < n; i++) for (const s of SEC) S.vert([0, 0, 0], [0, 0, 1], m, lw * lerp(1, .45, (i / (n - 1)) ** 3), ring(i / (n - 1), P[i]), s.nx);
  for (let i = 0; i < n - 1; i++) for (let j = 0; j < COLS; j++) { const a = b + i * COLS + j, c = b + i * COLS + (j + 1) % COLS; S.i.push(a, c, a + COLS, c, c + COLS, a + COLS); }
  sweep(S.p, S.n, b, P, N, W, th, prof, round); return b;
}
// flow over the shell from (e0, a0) to (e1, a1); bend > 1 keeps the root straight and turns late; lift raises the lock off the head along the way
export function flow(e0, a0, e1, a1, { n = 16, bend = 1.6, lift = () => 0, hug = 0, sway = 0 } = {}) { const P = [], N = []; for (let i = 0; i < n; i++) { const u = i / (n - 1), e = lerp(e0, e1, u), a = lerp(a0, a1, u ** bend) + sway * Math.sin(u * Math.PI), p = shell(e, a, lift(u)); if (e < 0) { const q = 1 + hug * e; p[0] = HC[0] + (p[0] - HC[0]) * q; p[2] = HC[2] + (p[2] - HC[2]) * q; } P.push(p); N.push(shellN(Math.max(e, 0), a)); } return [P, N]; }
const ringOf = (k = 0) => (u, p) => (p[1] - HC[1]) / HR[1] + k;
// what does not swing: crown, fringe, temples swept back to the bow
export const BOW = [0, .735, -.515];
export function cap() {
  const S = new Soup(), r = rng(11); S.grid(26, 60, MAT.hairIn, (i, j) => { const a = j / 60 * TAU, e = lerp(-.20, 1.57, i / 25), f = Math.cos(a) > .25 ? lerp(e, Math.max(e, .42), smooth((Math.cos(a) - .25) / .35)) : e, p = shell(f, a, -.055); return [p, shellN(Math.max(f, 0), a), .0, (p[1] - HC[1]) / HR[1], 0]; }, true);
  // crown: blades from the whorl, all the way round, uneven on purpose
  const nC = 26; for (let i = 0; i < nC; i++) { const a = (i + .5) / nC * 360 + (r() - .5) * 9, back = Math.cos(a * D) < .1, [P, N] = flow(85 * D, (a + 14) * D, (back ? -4 : 18) * D, a * D, { n: 16, bend: .7, lift: u => .004 + (.014 + .020 * (i % 2)) * Math.sin(u * Math.PI) ** .7 }); lock(S, P, N, .150 + .05 * r(), .030 + .008 * (i % 2), u => Math.min(1, .14 + 1.3 * u) * (1 - .5 * u ** 6), { ring: ringOf((r() - .5) * .08), lw: .8 }); }
  // temples: combed back and gathered under the bow
  for (const s of [-1, 1]) for (const [a, e, W, l, sag] of [[62, 34, .120, .040, .05], [70, 20, .130, .050, .07], [80, 4, .125, .052, .09]]) { const P = [], N = [], n = 18; for (let i = 0; i < n; i++) { const u = i / (n - 1), aa = lerp(a, 176, u), ee = lerp(e, 27, smooth(u)) - sag * 90 * Math.sin(u * Math.PI) * .22, p = shell(ee * D, s * aa * D, l * Math.sin(Math.PI * Math.min(1, u * 1.1 + .12)) ** .6 + .006); P.push(p); N.push(shellN(Math.max(0, ee * D), s * aa * D)); } lock(S, P, N, W, .034, u => Math.min(1, .30 + u * 2.2) * lerp(1, .55, u ** 3), { ring: ringOf(-.1 + (r() - .5) * .1) }); }
  // a few hairs that will not lie down
  for (const [a0, a1, e, l, W] of [[-20, -66, 66, .20, .030], [24, 74, 62, .17, .026], [150, 118, 58, .18, .030], [-150, -112, 50, .17, .028], [8, -24, 80, .15, .022]]) { const [P, N] = flow(84 * D, a0 * D, (e - 44) * D, a1 * D, { n: 14, bend: 1.1, lift: u => .03 + l * u ** 1.5 }); lock(S, P, N, W, .010, TIP(.5, 1.6, .9), { ring: () => -9, lw: .6 }); }
  return S;
}
// fringe: [root azimuth, tip azimuth, tip height, width, lift, sway, root elevation]
export const FRINGE = [
  [-58, -71, .270, .150, .030, 5, 70], [-44, -55, .365, .155, .050, 5, 72], [-29, -40, .425, .160, .066, 6, 73], [-14, -23, .415, .150, .078, 5, 74], [2, -7, .360, .135, .088, 5, 75], [16, 9, .440, .135, .078, -3, 74], [30, 30, .425, .155, .068, -6, 73], [45, 52, .375, .155, .050, -6, 72], [59, 71, .280, .150, .030, -6, 70],
  [-21, -33, .455, .048, .098, 7, 64], [8, 2, .470, .044, .104, 3, 64], [24, 19, .480, .044, .096, -5, 64], [-6, -15, .500, .040, .104, 5, 64], [37, 42, .450, .042, .082, -6, 64], [-36, -49, .430, .044, .080, 7, 64],
];
export function fringe() { const S = new Soup(), r = rng(5); FRINGE.forEach(([a0, a1, y1, W, lift, sw, e0], k) => { const e1 = (y1 - HC[1]) / HR[1], [P, N] = flow(e0 * D, a0 * D, e1, a1 * D, { n: 20, bend: 1.9, sway: sw * D, hug: .12, lift: u => lift * smooth(u * 2.1) * (1 - .34 * u ** 3) + .012 }); lock(S, P, N, W, k > 8 ? .018 : .036, TIP(.24, k > 8 ? 2.2 : 3.0, .85), { ring: ringOf((r() - .5) * .08) }); }); return S; }
// the bow: two soft fans gathered into a knot, each with its folds; tails are simulated with the long hair
export function bow() {
  const S = new Soup(), c = BOW;
  for (const s of [-1, 1]) {
    const ax = v3.unit([s, .30, -.16]), nz = v3.unit([s * .16, .10, -1]), sd = v3.unit(v3.cross(nz, ax)), L = .375, n = 26, m = 20, at = (u, v, h) => { const len = L * (1 + .10 * Math.abs(v) ** 1.5 - .035 * (1 - Math.abs(v))), sp = .034 + .150 * smooth(u * 1.15) ** .9, dr = -.030 * Math.sin(u * 2.4) ; return v3.mad(v3.mad(v3.mad(c, ax, .024 + len * u), sd, v * sp + dr * 0), nz, h + .05 * Math.sin(u * Math.PI * .8)); };
    S.grid(n, m, MAT.bow, (i, j) => { const u = i / (n - 1), a = j / m * TAU, e = Math.max(0, 1 - (Math.max(0, u - .80) / .20) ** 2.4) ** .5, v = Math.cos(a) * lerp(.55, 1, e), t = (.020 + .040 * Math.sin(Math.PI * Math.min(1, u * .9 + .1))) * e, w = .010 * Math.sin(v * 7.5) * (1 - u) * smooth(u * 5), p = at(u, v, Math.sin(a) * t + (Math.sin(a) > 0 ? w : -w)); return [p, null, 1.15]; }, true);
    const b = S.count - n * m, t0 = S.vert(at(0, 0, 0), v3.mul(ax, -1), MAT.bow), t1 = S.vert(at(1, 0, 0), ax, MAT.bow); for (let j = 0; j < m; j++) { S.i.push(t0, b + j, b + (j + 1) % m); S.i.push(t1, b + (n - 1) * m + j, b + (n - 1) * m + (j + 1) % m); } S.smooth(b); { let k = 0; for (let q = b; q < S.count; q++) { const o = v3.sub(S.p.slice(q * 3, q * 3 + 3), at(.5, 0, 0)); k += v3.dot(o, S.n.slice(q * 3, q * 3 + 3)); } if (k < 0) for (let q = b * 3; q < S.n.length; q++) S.n[q] *= -1; }
    // folds running out of the knot, always in shade
    for (const [v0, v1, l] of [[.30, .42, .62], [-.28, -.34, .50], [.02, .06, .36]]) { const P = [], N = []; for (let i = 0; i < 10; i++) { const u = i / 9; P.push(at(.04 + l * u, lerp(v0, v1, u), .034 + .026 * Math.sin(Math.PI * Math.min(1, (.04 + l * u) * .9 + .1)))); N.push(nz); } const k = S.count; lock(S, P, N, .030, .010, u => (1 - u) ** .8, { m: MAT.bow, lw: 0, ring: () => -9 }); for (let q = k * 3; q < S.n.length; q += 3) { S.n[q] = s * .2; S.n[q + 1] = -1; S.n[q + 2] = .2; } }
  }
  S.grid(14, 18, MAT.bow, (i, j) => { const a = i / 13 * Math.PI, f = j / 18 * TAU, n = [Math.sin(a) * Math.cos(f), Math.cos(a), Math.sin(a) * Math.sin(f)], q = x => Math.sign(x) * Math.abs(x) ** .8; return [[c[0] + q(n[0]) * .052, c[1] + q(n[1]) * .070, c[2] - .040 + q(n[2]) * .048], n, 1.15]; }, true); return S;
}
// long hair, side locks and ribbon tails as rest curves; the simulator moves them later
export function longLocks() {
  const L = [], r = rng(21), add = (a, e0, y1, W, th, o = {}) => { const n = o.n || 18, P = [], N = []; const [A, B] = flow(e0 * D, a * D, 0, (o.a1 ?? a) * D, { n: 6, bend: 1.3, lift: u => (o.lift ?? .02) + .012 * Math.sin(u * 3) }); P.push(...A); N.push(...B); const last = A[A.length - 1], nn = B[B.length - 1], len = last[1] - y1; for (let i = 1; i <= n - 6; i++) { const u = i / (n - 6), q = [last[0], last[1] - len * u, last[2]]; const pull = (o.pull ?? .0) * smooth(u * 2.2), out = (o.out ?? 0) * u * u; q[0] += nn[0] * (out - pull) + (o.sx || 0) * Math.sin(u * 3.0) * .5; q[2] += nn[2] * (out - pull) + (o.fz || 0) * u; P.push(q); N.push(nn); } L.push({ P, N, W, th, prof: o.prof || (u => Math.min(1, .35 + u * 2.6) * Math.max(0, 1 - u ** (o.tp || 4)) ** .85), m: o.m ?? MAT.hair, pin: 6, k: (r() - .5) * .06, kind: o.kind || 'back' }); };
  // side locks in front of the ears
  for (const s of [-1, 1]) { add(s * 70, 62, -.34, .118, .036, { kind: 'side', lift: .040, pull: .040, fz: -.02, tp: 2.8 }); add(s * 80, 58, -.16, .095, .030, { kind: 'side', lift: .024, pull: .03, tp: 2.6 }); add(s * 63, 60, -.05, .050, .020, { kind: 'side', lift: .062, pull: .03, fz: .03, tp: 2.2 }); }
  // the curtain behind: an inner layer, then an outer one with uneven widths and ends, then a few loose strands on top
  const B = [[-96, -1.62], [-112, -1.86], [-128, -1.98], [-144, -2.10], [-160, -2.02], [-176, -2.16], [168, -2.06], [152, -2.12], [136, -1.94], [120, -1.90], [104, -1.66]]; B.forEach(([a, y]) => add(a, 24, y + .10, .30, .03, { m: MAT.hairIn, lift: -.035, pull: .05 }));
  const O = [[-88, -1.16, .15], [-100, -1.62, .21], [-113, -1.98, .17], [-124, -1.84, .24], [-138, -2.22, .19], [-150, -2.04, .25], [-163, -2.40, .20], [-175, -2.14, .22], [172, -2.48, .18], [160, -2.20, .26], [147, -2.34, .18], [136, -1.96, .22], [124, -2.10, .17], [112, -1.76, .22], [100, -1.84, .16], [89, -1.20, .15]]; O.forEach(([a, y, W], i) => add(a, 50, y + (r() - .5) * .08, W, .046, { lift: .012 + .024 * (i % 2), pull: .03, out: .03, tp: 2.4 + (i % 3) * .5 }));
  for (const [a, y, W] of [[-106, -1.34, .062], [-131, -1.66, .070], [-156, -1.88, .060], [178, -1.72, .072], [154, -1.94, .060], [129, -1.58, .068], [105, -1.40, .060]]) add(a, 58, y, W, .026, { lift: .050, pull: .02, out: .05, tp: 2 });
  L.forEach((l, i) => { l.wave = [(l.kind === 'side' ? .016 : .020 + .018 * r()) * (i % 2 ? 1 : -1), 4.6 + 2.2 * r(), r() * TAU]; }); return L;
}
