// Time, easing, noise and audio-curve helpers. Everything is a pure function of t.
export const FPS = 60, BPM = 160, BEAT = .375, BAR = 1.5, DUR = 45, W = 1920, H = 1080;
export const T = (bar, beat = 1) => (bar - 1) * BAR + (beat - 1) * BEAT;
export const TAU = Math.PI * 2;
export const clamp = (x, a = 0, b = 1) => (x < a ? a : x > b ? b : x);
export const lerp = (a, b, t) => a + (b - a) * t;
export const inv = (a, b, x) => clamp((x - a) / (b - a));
export const remap = (x, a, b, c, d) => lerp(c, d, inv(a, b, x));
export const smooth = x => ((x = clamp(x)), x * x * (3 - 2 * x));
export const smoother = x => ((x = clamp(x)), x * x * x * (x * (6 * x - 15) + 10));
export const mod = (a, n) => ((a % n) + n) % n;

export const E = {
  lin: x => x,
  inQuad: x => x * x, outQuad: x => 1 - (1 - x) ** 2, inOutQuad: x => x < .5 ? 2 * x * x : 1 - (-2 * x + 2) ** 2 / 2,
  inCubic: x => x ** 3, outCubic: x => 1 - (1 - x) ** 3, inOutCubic: x => x < .5 ? 4 * x ** 3 : 1 - (-2 * x + 2) ** 3 / 2,
  inQuart: x => x ** 4, outQuart: x => 1 - (1 - x) ** 4, inOutQuart: x => x < .5 ? 8 * x ** 4 : 1 - (-2 * x + 2) ** 4 / 2,
  outQuint: x => 1 - (1 - x) ** 5, inOutQuint: x => x < .5 ? 16 * x ** 5 : 1 - (-2 * x + 2) ** 5 / 2,
  inExpo: x => x <= 0 ? 0 : (2 ** (10 * x - 10) - 2 ** -10) / (1 - 2 ** -10),
  outExpo: x => x >= 1 ? 1 : (1 - 2 ** (-10 * x)) / (1 - 2 ** -10),
  inOutExpo: x => x <= 0 ? 0 : x >= 1 ? 1 : x < .5 ? 2 ** (20 * x - 10) / 2 : (2 - 2 ** (-20 * x + 10)) / 2,
  inOutSine: x => -(Math.cos(Math.PI * x) - 1) / 2, outSine: x => Math.sin(x * Math.PI / 2), inSine: x => 1 - Math.cos(x * Math.PI / 2),
  outBack: (x, s = 1.70158) => 1 + (s + 1) * (x - 1) ** 3 + s * (x - 1) ** 2,
  inBack: (x, s = 1.70158) => (s + 1) * x ** 3 - s * x * x,
};
// under-damped spring from 0 to 1, x in seconds: snaps on the hit then settles
export const spring = (x, f = 3.2, z = .42) => {
  if (x <= 0) return 0;
  const w = TAU * f, wd = w * Math.sqrt(1 - z * z);
  return 1 - Math.exp(-z * w * x) * (Math.cos(wd * x) + (z * w / wd) * Math.sin(wd * x));
};
export const seg = (t, a, b, e = E.inOutCubic) => e(clamp((t - a) / (b - a)));
// one hit envelope: instant attack, exponential release
export const hit = (t, at, rel = .18) => (t < at ? 0 : Math.exp(-(t - at) / rel));
// keyframes: [[time, value, easeInto], ...]; value may be an array
export function keys(t, k) {
  if (t <= k[0][0]) return k[0][1];
  for (let i = 1; i < k.length; i++) if (t < k[i][0]) {
    const [t0, a] = k[i - 1], [t1, b, e = E.inOutCubic] = k[i], u = e((t - t0) / (t1 - t0));
    return Array.isArray(a) ? a.map((v, j) => lerp(v, b[j], u)) : lerp(a, b, u);
  }
  return k[k.length - 1][1];
}
export function bezierEase(x1, y1, x2, y2) {
  const cx = 3 * x1, bx = 3 * (x2 - x1) - cx, ax = 1 - cx - bx, cy = 3 * y1, by = 3 * (y2 - y1) - cy, ay = 1 - cy - by;
  return x => {
    if (x <= 0) return 0; if (x >= 1) return 1;
    let u = x;
    for (let i = 0; i < 8; i++) { const e = ((ax * u + bx) * u + cx) * u - x, d = (3 * ax * u + 2 * bx) * u + cx; if (Math.abs(e) < 1e-6) break; u -= e / (d || 1e-6); }
    return ((ay * u + by) * u + cy) * u;
  };
}
// Catmull-Rom through points, u in 0..1
export function spline(P, u) {
  const n = P.length - 1, x = clamp(u) * n, i = Math.min(n - 1, Math.floor(x)), f = x - i;
  const a = P[Math.max(0, i - 1)], b = P[i], c = P[i + 1], d = P[Math.min(n, i + 2)];
  return b.map((_, k) => .5 * (2 * b[k] + (c[k] - a[k]) * f + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * f * f + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * f ** 3));
}

export function rng(seed) {
  let a = seed >>> 0;
  return () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
}
export const hash = n => { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
export const noise1 = x => { const i = Math.floor(x), f = x - i; return lerp(hash(i), hash(i + 1), f * f * (3 - 2 * f)) * 2 - 1; };
export const fbm1 = (x, o = 3) => { let s = 0, a = .5; for (let i = 0; i < o; i++) { s += a * noise1(x + i * 17.3); x *= 2.03; a *= .5; } return s; };

export const mixHex = (a, b, t) => {
  const p = h => [parseInt(h.slice(1, 3), 16), parseInt(h.slice(3, 5), 16), parseInt(h.slice(5, 7), 16)], A = p(a), B = p(b);
  return '#' + A.map((v, i) => Math.round(lerp(v, B[i], clamp(t))).toString(16).padStart(2, '0')).join('');
};
export const rgba = (h, a) => `rgba(${parseInt(h.slice(1, 3), 16)},${parseInt(h.slice(3, 5), 16)},${parseInt(h.slice(5, 7), 16)},${a})`;
export const hexv = h => [parseInt(h.slice(1, 3), 16) / 255, parseInt(h.slice(3, 5), 16) / 255, parseInt(h.slice(5, 7), 16) / 255];

export const C = {
  navy: '#102848', deep: '#071427', ink: '#0d1626', gold: '#F8B040', goldL: '#FFDC8F', goldD: '#D9791B', paper: '#F6EEDF',
  sky: '#2E8FE6', skyL: '#A9DCF7', brick: '#B84A32', red: '#E5402C', leaf: '#3E9447', grey: '#909898',
};

export const A = { env: null };
export async function loadAudioCurves(url) { A.data = await (await fetch(url)).json(); A.env = A.data.env; }
export function amp(name, t) {
  const v = A.env[name], x = clamp(t * FPS, 0, v.length - 1.001), i = Math.floor(x);
  return lerp(v[i], v[Math.min(v.length - 1, i + 1)], x - i);
}
export function spec(t, b) {
  const v = A.env.spec, x = clamp(t * FPS, 0, v.length - 1.001), i = Math.floor(x), k = clamp(b, 0, 6.999), j = Math.floor(k);
  const q = r => lerp(v[r][j], v[r][j + 1], k - j);
  return lerp(q(i), q(Math.min(v.length - 1, i + 1)), x - i);
}
// camera shake: decays from a hit, smooth noise so nothing jitters frame to frame
export const shake = (t, at, amt, rel = .22, f = 13) => { const e = hit(t, at, rel) * amt; return [fbm1(t * f + at * 7) * e, fbm1(t * f + 40 + at * 3) * e, fbm1(t * f + 80) * e]; };
// C1 camera track: cubic Hermite through unevenly spaced keys, so the move never stops at a key
export function track(t, k) {
  const n = k.length; if (t <= k[0][0]) return k[0][1].slice(); if (t >= k[n - 1][0]) return k[n - 1][1].slice();
  let i = 0; while (t >= k[i + 1][0]) i++;
  const d = (a, b, j) => (k[b][1][j] - k[a][1][j]) / (k[b][0] - k[a][0]), tan = (m, j) => { if (m === 0) return d(0, 1, j); if (m === n - 1) return d(n - 2, n - 1, j) * .4; const h0 = k[m][0] - k[m - 1][0], h1 = k[m + 1][0] - k[m][0]; return (d(m - 1, m, j) * h1 + d(m, m + 1, j) * h0) / (h0 + h1); };
  const h = k[i + 1][0] - k[i][0], u = (t - k[i][0]) / h, u2 = u * u, u3 = u2 * u;
  return k[i][1].map((p, j) => (2 * u3 - 3 * u2 + 1) * p + (u3 - 2 * u2 + u) * h * tan(i, j) + (-2 * u3 + 3 * u2) * k[i + 1][1][j] + (u3 - u2) * h * tan(i + 1, j));
}
