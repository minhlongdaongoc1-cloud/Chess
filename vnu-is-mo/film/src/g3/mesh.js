// Little modelling bench: growing meshes, lofts, tubes and a surface-net skinner for signed distance fields.
import { clamp, lerp } from '../core.js';
export const v3 = {
  add: (a, b) => [a[0] + b[0], a[1] + b[1], a[2] + b[2]], sub: (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]], mul: (a, k) => [a[0] * k, a[1] * k, a[2] * k],
  mad: (a, b, k) => [a[0] + b[0] * k, a[1] + b[1] * k, a[2] + b[2] * k], dot: (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], len: a => Math.hypot(a[0], a[1], a[2]),
  cross: (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], unit: a => { const l = Math.hypot(a[0], a[1], a[2]) || 1; return [a[0] / l, a[1] / l, a[2] / l]; },
  mix: (a, b, t) => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t], dist: (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]),
};
// every vertex carries: position, shading normal, [material, line weight, u, v]
export class Soup {
  constructor() { this.p = []; this.n = []; this.a = []; this.i = []; }
  get count() { return this.p.length / 3; }
  vert(p, n, m = 0, lw = 1, u = 0, v = 0) { this.p.push(p[0], p[1], p[2]); this.n.push(n[0], n[1], n[2]); this.a.push(m, lw, u, v); return this.p.length / 3 - 1; }
  // rows x cols sheet; f(i, j) -> [p, n, lw, u, v]; closed joins the last column to the first
  grid(rows, cols, m, f, closed = false, flip = false) {
    const b = this.count; for (let i = 0; i < rows; i++) for (let j = 0; j < cols; j++) { const q = f(i, j); this.vert(q[0], q[1] || [0, 0, 1], m, q[2] ?? 1, q[3] ?? 0, q[4] ?? 0); }
    for (let i = 0; i < rows - 1; i++) for (let j = 0; j < (closed ? cols : cols - 1); j++) { const a = b + i * cols + j, c = b + i * cols + (j + 1) % cols, d = a + cols, e = c + cols; flip ? this.i.push(a, d, c, c, d, e) : this.i.push(a, c, d, c, e, d); }
    return b;
  }
  // area weighted normals for vertices from b on; weld: also average vertices that share a place
  smooth(b = 0, weld = false) {
    const n = this.count, N = new Float64Array(n * 3), P = this.p;
    for (let k = 0; k < this.i.length; k += 3) { const a = this.i[k], c = this.i[k + 1], d = this.i[k + 2]; if (a < b) continue; const ux = P[c * 3] - P[a * 3], uy = P[c * 3 + 1] - P[a * 3 + 1], uz = P[c * 3 + 2] - P[a * 3 + 2], vx = P[d * 3] - P[a * 3], vy = P[d * 3 + 1] - P[a * 3 + 1], vz = P[d * 3 + 2] - P[a * 3 + 2], x = uy * vz - uz * vy, y = uz * vx - ux * vz, z = ux * vy - uy * vx; for (const q of [a, c, d]) { N[q * 3] += x; N[q * 3 + 1] += y; N[q * 3 + 2] += z; } }
    if (weld) { const M = new Map(); for (let q = b; q < n; q++) { const k = Math.round(P[q * 3] * 2e4) + ',' + Math.round(P[q * 3 + 1] * 2e4) + ',' + Math.round(P[q * 3 + 2] * 2e4), o = M.get(k); o ? o.push(q) : M.set(k, [q]); } for (const g of M.values()) if (g.length > 1) { let x = 0, y = 0, z = 0; for (const q of g) { x += N[q * 3]; y += N[q * 3 + 1]; z += N[q * 3 + 2]; } for (const q of g) { N[q * 3] = x; N[q * 3 + 1] = y; N[q * 3 + 2] = z; } } }
    for (let q = b; q < n; q++) { const l = Math.hypot(N[q * 3], N[q * 3 + 1], N[q * 3 + 2]) || 1; this.n[q * 3] = N[q * 3] / l; this.n[q * 3 + 1] = N[q * 3 + 1] / l; this.n[q * 3 + 2] = N[q * 3 + 2] / l; }
    return this;
  }
  join(o, f = null) { const b = this.count; for (let q = 0; q < o.count; q++) { let p = o.p.slice(q * 3, q * 3 + 3), n = o.n.slice(q * 3, q * 3 + 3); if (f) [p, n] = f(p, n); this.p.push(...p); this.n.push(...n); } for (const x of o.a) this.a.push(x); for (const x of o.i) this.i.push(x + b); return b; }
}
// monotone-ish cubic through [x, y] pairs (Catmull-Rom on uneven knots), for profiles read off a drawing
export function curve(K) {
  const n = K.length, m = K.map((k, i) => { if (i === 0) return (K[1][1] - K[0][1]) / (K[1][0] - K[0][0]); if (i === n - 1) return (K[n - 1][1] - K[n - 2][1]) / (K[n - 1][0] - K[n - 2][0]); const a = (k[1] - K[i - 1][1]) / (k[0] - K[i - 1][0]), b = (K[i + 1][1] - k[1]) / (K[i + 1][0] - k[0]); return a * b <= 0 ? 0 : 2 * a * b / (a + b) * .5 + (a + b) * .25; });
  return x => { if (x <= K[0][0]) return K[0][1]; if (x >= K[n - 1][0]) return K[n - 1][1]; let i = 0; while (x > K[i + 1][0]) i++; const h = K[i + 1][0] - K[i][0], t = (x - K[i][0]) / h, t2 = t * t, t3 = t2 * t; return (2 * t3 - 3 * t2 + 1) * K[i][1] + (t3 - 2 * t2 + t) * h * m[i] + (-2 * t3 + 3 * t2) * K[i + 1][1] + (t3 - t2) * h * m[i + 1]; };
}
// resample a 3D polyline (or a row of spring nodes) as a smooth curve with n + 1 points
export function spline3(P, n) {
  const o = [], m = P.length - 1; for (let j = 0; j <= n; j++) { const x = j / n * m, i = Math.min(m - 1, Math.floor(x)), f = x - i, a = P[Math.max(0, i - 1)], b = P[i], c = P[i + 1], d = P[Math.min(m, i + 2)], q = [0, 0, 0]; for (let k = 0; k < 3; k++) { const a0 = i > 0 ? a[k] : 2 * b[k] - c[k], d0 = i < m - 1 ? d[k] : 2 * c[k] - b[k]; q[k] = .5 * (2 * b[k] + (c[k] - a0) * f + (2 * a0 - 5 * b[k] + 4 * c[k] - d0) * f * f + (3 * b[k] - a0 - 3 * c[k] + d0) * f ** 3); } o.push(q); } return o;
}
// ---- signed distance fields ------------------------------------------------
export const sd = {
  sph: (p, c, r) => Math.hypot(p[0] - c[0], p[1] - c[1], p[2] - c[2]) - r,
  ell: (p, c, r) => { const x = (p[0] - c[0]) / r[0], y = (p[1] - c[1]) / r[1], z = (p[2] - c[2]) / r[2], k0 = Math.hypot(x, y, z), k1 = Math.hypot(x / r[0], y / r[1], z / r[2]); return k1 < 1e-9 ? -Math.min(...r) : k0 * (k0 - 1) / k1; },
  cap: (p, a, b, ra, rb = ra) => { const x = b[0] - a[0], y = b[1] - a[1], z = b[2] - a[2], t = clamp(((p[0] - a[0]) * x + (p[1] - a[1]) * y + (p[2] - a[2]) * z) / (x * x + y * y + z * z || 1e-9)); return Math.hypot(p[0] - a[0] - x * t, p[1] - a[1] - y * t, p[2] - a[2] - z * t) - lerp(ra, rb, t); },
  box: (p, c, h, r = 0) => { const x = Math.abs(p[0] - c[0]) - h[0] + r, y = Math.abs(p[1] - c[1]) - h[1] + r, z = Math.abs(p[2] - c[2]) - h[2] + r; return Math.hypot(Math.max(x, 0), Math.max(y, 0), Math.max(z, 0)) + Math.min(0, Math.max(x, y, z)) - r; },
  min: (a, b, k) => { const h = Math.max(k - Math.abs(a - b), 0) / k; return Math.min(a, b) - h * h * k * .25; }, max: (a, b, k) => -sd.min(-a, -b, k),
};
// naive surface nets; f(p) is the field, mt(p) the material of a surface point
export function nets(soup, lo, hi, h, f, mt = () => 0, lw = () => 1) {
  const nx = Math.ceil((hi[0] - lo[0]) / h) + 1, ny = Math.ceil((hi[1] - lo[1]) / h) + 1, nz = Math.ceil((hi[2] - lo[2]) / h) + 1, D = new Float32Array(nx * ny * nz), id = (x, y, z) => x + nx * (y + ny * z), q = [0, 0, 0];
  for (let z = 0; z < nz; z++) for (let y = 0; y < ny; y++) for (let x = 0; x < nx; x++) { q[0] = lo[0] + x * h; q[1] = lo[1] + y * h; q[2] = lo[2] + z * h; D[id(x, y, z)] = f(q); }
  const V = new Int32Array(nx * ny * nz).fill(-1), b0 = soup.count, C = [[0, 0, 0], [1, 0, 0], [0, 1, 0], [1, 1, 0], [0, 0, 1], [1, 0, 1], [0, 1, 1], [1, 1, 1]], ED = [[0, 1], [0, 2], [0, 4], [1, 3], [1, 5], [2, 3], [2, 6], [3, 7], [4, 5], [4, 6], [5, 7], [6, 7]];
  for (let z = 0; z < nz - 1; z++) for (let y = 0; y < ny - 1; y++) for (let x = 0; x < nx - 1; x++) {
    let mask = 0; const d = C.map((c, k) => { const v = D[id(x + c[0], y + c[1], z + c[2])]; if (v < 0) mask |= 1 << k; return v; }); if (mask === 0 || mask === 255) continue;
    let px = 0, py = 0, pz = 0, n = 0; for (const [a, b] of ED) { if ((d[a] < 0) === (d[b] < 0)) continue; const t = d[a] / (d[a] - d[b]); px += lerp(C[a][0], C[b][0], t); py += lerp(C[a][1], C[b][1], t); pz += lerp(C[a][2], C[b][2], t); n++; }
    const p = [lo[0] + (x + px / n) * h, lo[1] + (y + py / n) * h, lo[2] + (z + pz / n) * h], e = h * .5, g = v3.unit([f([p[0] + e, p[1], p[2]]) - f([p[0] - e, p[1], p[2]]), f([p[0], p[1] + e, p[2]]) - f([p[0], p[1] - e, p[2]]), f([p[0], p[1], p[2] + e]) - f([p[0], p[1], p[2] - e])]), r = f(p);
    p[0] -= g[0] * r; p[1] -= g[1] * r; p[2] -= g[2] * r; V[id(x, y, z)] = soup.vert(p, g, mt(p, g), lw(p, g));
  }
  const Q = (a, b, c, d, s) => { if (a < 0 || b < 0 || c < 0 || d < 0) return; s ? soup.i.push(a, b, c, a, c, d) : soup.i.push(a, c, b, a, d, c); };
  for (let z = 1; z < nz - 1; z++) for (let y = 1; y < ny - 1; y++) for (let x = 1; x < nx - 1; x++) {
    const s = D[id(x, y, z)] < 0; if (s !== D[id(x + 1, y, z)] < 0) Q(V[id(x, y - 1, z - 1)], V[id(x, y, z - 1)], V[id(x, y, z)], V[id(x, y - 1, z)], s);
    if (s !== D[id(x, y + 1, z)] < 0) Q(V[id(x - 1, y, z - 1)], V[id(x - 1, y, z)], V[id(x, y, z)], V[id(x, y, z - 1)], s);
    if (s !== D[id(x, y, z + 1)] < 0) Q(V[id(x - 1, y - 1, z)], V[id(x, y - 1, z)], V[id(x, y, z)], V[id(x - 1, y, z)], s);
  }
  return b0;
}
