// The head: lofted from three drawn profiles (front width, face line, back line), in head heights. Chin y = 0, crown y = 1, she looks along +z.
import { clamp, lerp, TAU, smooth } from '../core.js';
import { Soup, curve, v3 } from './mesh.js'; import { MAT } from './toon.js'; import { uvOf } from './face.js';
const WID = curve([[0, .052], [.016, .090], [.045, .140], [.09, .196], [.14, .245], [.19, .282], [.25, .311], [.31, .328], [.38, .337], [.46, .342], [.56, .352], [.68, .350], [.80, .312], [.88, .252], [.95, .158], [1, .02]]);
const FRONT = curve([[0, .268], [.016, .300], [.04, .318], [.07, .325], [.10, .326], [.125, .333], [.15, .341], [.18, .348], [.22, .355], [.28, .358], [.34, .354], [.40, .348], [.46, .350], [.54, .360], [.62, .364], [.70, .354], [.80, .302], [.88, .222], [.95, .110], [1, -.05]]);
const BACK = curve([[0, .16], [.03, .08], [.08, -.02], [.14, -.10], [.20, -.18], [.28, -.30], [.36, -.40], [.46, -.475], [.56, -.505], [.66, -.505], [.76, -.465], [.86, -.375], [.94, -.245], [1, -.09]]);
const MID = curve([[0, .24], [.05, .18], [.12, .09], [.20, .01], [.30, -.05], [.5, -.06], [1, -.07]]);
const g2 = (x, y, cx, cy, sx, sy) => Math.exp(-(((x - cx) / sx) ** 2) - ((y - cy) / sy) ** 2);
// relief of the face over the loft: nose, sockets, cheeks, lips, chin
function relief(x, y) { const ax = Math.abs(x); return .042 * Math.exp(-((x / .026) ** 2)) * (y > .240 ? Math.exp(-(((y - .240) / .055) ** 2)) : Math.exp(-(((y - .240) / .019) ** 2))) + .012 * g2(x, y, 0, .33, .040, .06) - .020 * g2(ax, y, .175, .395, .085, .060) + .012 * g2(ax, y, .200, .265, .085, .060) + .007 * g2(x, y, 0, .126, .050, .016) + .006 * g2(x, y, 0, .158, .046, .012) - .004 * g2(x, y, 0, .098, .07, .014); }
const TIP = [0, 0, .228], CHIN = .018; // below CHIN the loft closes like a bowl, so the chin is round from every side
export function surf(y, f) { // f: angle from the nose, positive toward her left
  const Y = Math.max(y, CHIN), q = Math.sqrt(clamp(y / CHIN)), w = WID(Y) * q, zf = lerp(TIP[2], FRONT(Y), q), zb = lerp(TIP[2], BACK(Y), q), z0 = lerp(TIP[2], Math.min(MID(Y), FRONT(Y) - .03), q), s = Math.sin(f), c = Math.cos(f), p = c > 0 ? .86 : .98, x = w * Math.sign(s) * Math.abs(s) ** p; let z = c > 0 ? z0 + (zf - z0) * c ** .84 : z0 + (z0 - zb) * -((-c) ** .96); if (c > 0) z += relief(x, y) * smooth(c * 3); return [x, y, z];
}
export const PIV = [0, .17, -.10]; // where the head turns on the neck
export function head() {
  const S = new Soup(), ys = [], R = 120, N = 132; for (let i = 0; i < R; i++) { const u = (i - 7) / (R - 8); ys.push(u < 0 ? CHIN * ((i + 1) / 8) ** 2 : u < .60 ? lerp(CHIN, .56, u / .60) : lerp(.56, 1, 1 - (1 - (u - .60) / .40) ** 1.25)); }
  // columns crowd around the features
  const fs = Array.from({ length: N }, (_, j) => { const u = j / N * 2 - 1; return Math.sign(u) * Math.PI * (.52 * Math.abs(u) + .48 * Math.abs(u) ** 2.4); });
  S.grid(R, N, MAT.face, (i, j) => { const p = surf(ys[i], fs[j]), [u, v] = Math.abs(fs[j]) < 1.5 ? uvOf(p[0], p[1]) : [0, 0]; return [p, null, 1, u, v]; }, true);
  const b = S.vert(TIP, [0, -1, 0], MAT.face, 1, ...uvOf(0, .03)), t = S.vert([0, 1.002, -.07], [0, 1, 0], MAT.skin); for (let j = 0; j < N; j++) { S.i.push(b, j, (j + 1) % N); S.i.push(t, (R - 1) * N + j, (R - 1) * N + (j + 1) % N); }
  S.smooth();
  // painters do not shade every bump: pull the normals of the face toward an egg
  for (let q = 0; q < R * N; q++) { const p = [S.p[q * 3], S.p[q * 3 + 1], S.p[q * 3 + 2]], e = v3.unit([p[0] / .40 ** 2, (p[1] - .46) / .62 ** 2, (p[2] + .06) / .44 ** 2]), n = [S.n[q * 3], S.n[q * 3 + 1], S.n[q * 3 + 2]], k = p[2] > .02 && p[1] > .02 ? .80 * smooth((p[2] - .02) / .16) : 0, m = v3.unit(v3.mix(n, e, k)); S.n[q * 3] = m[0]; S.n[q * 3 + 1] = m[1]; S.n[q * 3 + 2] = m[2]; }
  for (const s of [-1, 1]) ear(S, s); return S;
}
function ear(S, s) {
  const c = [s * .335, .385, -.055], up = v3.unit([s * .10, 1, -.22]), out = v3.unit([s * 1, -.05, -.42]), fw = v3.cross(up, out), b = S.count;
  S.grid(7, 26, MAT.skin, (i, j) => { const a = j / 26 * TAU, r = [0, .30, .55, .78, .93, 1, .86][i], h = [.020, .020, .026, .046, .044, .022, -.012][i], ry = .098 * (1 + .10 * Math.sin(a)), rx = .058 * (Math.sin(a) > 0 ? 1.08 : .84), p = v3.mad(v3.mad(v3.mad(c, up, Math.sin(a) * ry * r), fw, Math.cos(a) * rx * r * s), out, h); return [p, null, .8]; }, true); S.smooth(b);
  S.grid(8, 12, MAT.gold, (i, j) => { const a = i / 7 * Math.PI, f = j / 12 * TAU, n = [Math.sin(a) * Math.cos(f), Math.cos(a), Math.sin(a) * Math.sin(f)]; return [v3.add([s * .352, .270, -.045], v3.mul(n, .017)), n, .8]; }, true);
}
export function neck() { const S = new Soup(); S.grid(20, 40, MAT.skin, (i, j) => { const u = i / 19, y = lerp(.20, -.42, u), r = curve([[0, .150], [.35, .146], [.7, .152], [1, .190]])(u), z = lerp(-.085, -.150, u), a = j / 40 * TAU; return [[Math.sin(a) * r * 1.0, y, z + Math.cos(a) * r * .96], [Math.sin(a), 0, Math.cos(a)], 1]; }, true); return S; }
