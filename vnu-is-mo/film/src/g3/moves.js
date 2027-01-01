// How she moves. Running is a loop of joint curves read off sprint footage logic (strike, load, push, heel kick, knee drive); the rest is keyed.
import { clamp, lerp, TAU, smooth, E } from '../core.js'; import { bones, at, STAND } from './rig.js';
const fr = x => x - Math.floor(x);
// periodic cubic through [phase, value]
export function loop(K) { const n = K.length, x = i => K[((i % n) + n) % n][0] + Math.floor(i / n), y = i => K[((i % n) + n) % n][1], sl = i => { const h0 = x(i) - x(i - 1), h1 = x(i + 1) - x(i), a = (y(i) - y(i - 1)) / h0, b = (y(i + 1) - y(i)) / h1; return a * b <= 0 ? 0 : (a * h1 + b * h0) / (h0 + h1); }; return p => { p = fr(p); let i = n - 1; while (i >= 0 && K[i][0] > p) i--; const x0 = i < 0 ? K[n - 1][0] - 1 : K[i][0], j = i < 0 ? -1 : i, h = x(j + 1) - x(j), t = (p - x0) / h, t2 = t * t, t3 = t2 * t; return (2 * t3 - 3 * t2 + 1) * y(j) + (t3 - 2 * t2 + t) * h * sl(j) + (-2 * t3 + 3 * t2) * y(j + 1) + (t3 - t2) * h * sl(j + 1); }; }
// own-foot phase: 0 = this foot lands, .31 = it leaves the ground
const HIP = loop([[0, 33], [.09, 20], [.19, 0], [.30, -23], [.385, -31], [.48, -17], [.60, 20], [.72, 58], [.815, 72], [.91, 58]]), KNEE = loop([[0, 17], [.105, 39], [.20, 32], [.31, 13], [.40, 44], [.51, 102], [.60, 119], [.71, 106], [.83, 74], [.93, 32]]), ANK = loop([[0, 7], [.12, 21], [.22, 13], [.325, -27], [.42, -30], [.56, -12], [.74, 3], [.90, 10]]);
const ARMF = loop([[.36, 50], [.60, 6], [.84, -56], [.10, -2]].sort((a, b) => a[0] - b[0])), ELB = loop([[.10, 84], [.36, 104], [.60, 88], [.84, 92]]), ABD = loop([[.10, 15], [.36, 8], [.60, 16], [.84, 22]]), TWI = loop([[.10, 22], [.36, 34], [.60, 20], [.84, 4]]);
const SOLE = [[0, -.0785, -.055], [0, -.0785, .060], [.02, -.066, .182], [-.02, -.066, .182]], low = B => Math.min(...['L', 'R'].flatMap(n => SOLE.map(s => at(B['ft' + n], s)[1])));
export const STANCE = .31;
// phase in strides; left foot lands at 0, right foot at .5
function gait(p, k = {}) {
  const { amp = 1, arms = 1, lean = 1 } = k, l = fr(p), r = fr(p + .5), leg = q => [HIP(q) * amp, 2.5, 3, KNEE(q) * lerp(1, amp, .7), ANK(q), 0], s = Math.cos((l - .865) * TAU), arm = q => [ARMF(q) * arms, ABD(q), TWI(q), ELB(q), 0, 0, 0];
  return { root: [.013 * Math.cos((l - .15) * TAU), .88, 0], pel: [-11 * s, 9 * lean, 4.5 * Math.cos((l - .14) * TAU)], spine: [25 * s, 9 * lean, -6 * Math.cos((l - .14) * TAU)], neck: [-7 * s, -8 * lean, 1.5 * Math.cos((l - .14) * TAU)], head: [-7 * s, -7 * lean + 2.2 * Math.cos((fr(l * 2) - .30) * TAU), 0], armL: arm(l), armR: ((a) => { a[0] = a[0] * .82 - 5; a[1] += 9; a[2] -= 12; a[3] = lerp(a[3], 78, .7); a[4] = -46; return a; })(arm(r)), clL: [3, 11 * Math.cos((l - .36) * TAU)], clR: [3, 11 * Math.cos((r - .36) * TAU)], legL: leg(l), legR: leg(r) };
}
// height of the hips over one stride: feet on the ground while they carry her, a free arc in between
const RY = (() => { const N = 96, Y = Array.from({ length: N }, (_, i) => { const p = i / N, g = gait(p), s = fr(p * 2) / 2, f = s < STANCE ? 0 : .060 * Math.sin(Math.PI * (s - STANCE) / (.5 - STANCE)); return .88 - low(bones(g)) + f; }); let S = Y; for (let q = 0; q < 3; q++) S = S.map((_, i) => (S[(i + N - 1) % N] + 2 * S[i] + S[(i + 1) % N]) / 4); return p => { const f = fr(p) * N, i = Math.floor(f); return lerp(S[i % N], S[(i + 1) % N], f - i); }; })();
export function run(p, k = {}) { const g = gait(p, k); g.root[1] = RY(p); return g; }
// ---- the leap and the stroke -----------------------------------------------
// runs in on the beat, plants the left foot, throws herself up, hangs bent like a bow, and snaps shut on the drum
export const RUNV = 3.5;
export function leap({ t0, plant, off, hit }) {
  // the clock bends once she is in the air: physical time is the integral of this
  const slow = t => 1 - .70 * smooth((t - off - .03) / .11) * (1 - smooth((t - hit + .135) / .07)), N = 600, a = t0 - 2, b = hit + 1, S = [0]; for (let i = 1; i <= N; i++) S.push(S[i - 1] + (b - a) / N * slow(a + (i - .5) / N * (b - a)));
  const tau = t => { const f = clamp((t - a) / (b - a)) * N, i = Math.min(N - 1, Math.floor(f)); return lerp(S[i], S[i + 1], f - i); }, T0 = tau(off), ph = t => (Math.min(t, off) - plant) / .75 + 2;
  const load = { pel: [8, 2, 3], spine: [-16, 10, -4], neck: [4, -12, 0], head: [6, -14, 0], armL: [-34, 20, 4, 34, 0, 0, 0], armR: [-58, 26, 0, 40, -20, 0, 0], clL: [2, -8], clR: [2, -14], legL: [30, 2, 3, 56, 22, 0], legR: [8, 3, 3, 104, -14, 0] },
    push = { pel: [-8, -4, -3], spine: [10, -8, 4], neck: [-2, -8, 0], head: [-2, -12, 0], armL: [96, 12, 6, 34, 0, 0, 0], armR: [112, 24, -10, 84, -6, 0, 0], clL: [8, 10], clR: [14, 2], legL: [-20, 3, 3, 8, -34, 0], legR: [82, 4, 3, 96, -12, 0] },
    bow = { pel: [10, -12, 2], spine: [20, -31, -7], neck: [-22, 11, 1], head: [-27, 14, 2], armL: [66, 14, 6, 10, 6, 0, 0], armR: [172, 40, -26, 100, 10, 0, 0], clL: [8, 16], clR: [26, -18], legL: [-20, 4, 4, 20, -40, 0], legR: [70, 7, 2, 96, -26, 0] },
    bow2 = { pel: [13, -15, 2], spine: [26, -37, -8], neck: [-25, 15, 1], head: [-30, 17, 2], armL: [74, 14, 6, 4, 9, 0, 0], armR: [182, 42, -30, 118, 18, 0, 0], clL: [9, 20], clR: [30, -24], legL: [-38, 5, 5, 46, -44, 0], legR: [60, 9, 2, 108, -30, 0] },
    blow = { pel: [-12, 14, -2], spine: [-28, 25, 5], neck: [6, -14, 0], head: [6, -17, 0], armL: [-20, 30, 22, 82, 0, 0, 0], armR: [134, 8, -4, 7, -66, 0, 0], clL: [4, -14], clR: [8, 24], legL: [34, 6, 3, 44, -28, 0], legR: [-16, 8, 4, 58, -40, 0] };
  const tr = (t => { // ease each span its own way: fling, float, snap
    if (t <= off) return push; if (t < off + .17) return mixPose(push, bow, E.outCubic((t - off) / .17)); if (t < hit - .125) return mixPose(bow, bow2, smooth((t - off - .17) / (hit - .125 - off - .17))); if (t < hit) { const u = (t - hit + .125) / .125; return whip(bow2, blow, u); } return blow; });
  // hips lead, then ribs, shoulder, elbow, wrist: a whip, not a lever
  const whip = (a, b, u) => { const k = (d, w) => { const x = clamp((u - d) / w); return x * x * (1.9 - .9 * x); }, o = mixPose(a, b, k(0, 1)); const put = (c, e) => { o[c] = a[c].map((v, i) => lerp(v, b[c][i], Array.isArray(e) ? e[i] : e)); }; put('pel', k(0, .80)); put('spine', k(.04, .94)); put('clR', k(.12, .80)); put('armR', [k(.18, .82), k(.18, .7), k(.2, .7), k(.30, .68), k(.42, .58), 0, 0]); put('armL', k(.04, .7)); put('legL', k(.0, .9)); put('legR', k(.0, .9)); return o; };
  const Y0 = .865, VY = 5.0, GR = 12.5, zOff = RUNV * (off - t0), pose = t => {
    let P; const g = run(ph(t)); if (t < plant - .10) P = g; else if (t < off) { const u = smooth((t - plant + .10) / .17), v = smooth((t - plant - .065) / (off - plant - .065)); P = mixPose(mixPose(g, load, u), push, v); P.root = g.root.slice(); } else P = { ...tr(t) };
    const s = tau(t) - T0; if (t >= off) P.root = [0, Y0 + VY * s - GR * s * s / 2, 0]; else if (t > plant - .1) { const q = bones({ ...P, root: [0, .88, 0] }), u = smooth((t - plant + .10) / .10), v = smooth((t - off + .05) / .05); P.root = [g.root[0] * (1 - u), lerp(lerp(g.root[1], .88 - Math.min(...SOLE.map(c => at(q.ftL, c)[1])), u), Y0, v), 0]; }
    P.root[2] = t < off ? RUNV * (t - t0) : zOff + RUNV * .86 * s; P.handL = t > off + .02 && t < hit - .07 ? 'reach' : 'fist'; P.handR = 'grip'; return P; };
  return { pose, slow, tau };
}
export const mixPose = (a, b, t) => { const o = {}; for (const k of new Set([...Object.keys(a), ...Object.keys(b)])) { const u = a[k] ?? STAND[k], v = b[k] ?? STAND[k]; o[k] = Array.isArray(u) && Array.isArray(v) ? Array.from({ length: Math.max(u.length, v.length) }, (_, i) => lerp(u[i] ?? 0, v[i] ?? 0, t)) : t < .5 ? u : v; } return o; };
