// S2 (bars 4-6): through the pupil, down a canyon of cumulus, out over Hòa Lạc, where HT1 plays the music.
import { T, W, H, BEAT, TAU, clamp, lerp, inv, E, seg, spring, hit, keys, track, smooth, smoother, rng, fbm1, noise1, amp, spec, C, rgba, mixHex, shake } from '../core.js';
import { THREE, G, layer, blit, copy } from '../gl.js';
import * as CL from '../clouds.js'; import * as CA from '../campus.js'; import { lac } from '../lac.js';
import { curvePath, polyPath, clip, lin, rad, star4, ink } from '../draw.js';
import * as Ty from '../type.js';
const V = (x, y, z) => new THREE.Vector3(x, y, z), P = CL.PAL.noon;
export const LEAF = { cl: ['#b2d963', '#56a94e', '#207252', '#0f474c'], b: ['#ffb070', '#f4572f', '#bd2f3a', '#6b2347'], rim: '#fff6c0', fog: '#a9dcf5' };
export const SUN = V(-.80, .50, .36).normalize();
let F, B, CLD, ridge;
export async function init() {
  await CL.init(); B = CA.make(); const eye = V(-40, 46, 150);
  const ok = (x, z) => !(Math.abs(x) < 58 && z > -14 && z < 24) && !(x > -9 && x < 17 && z >= 20 && z < 90) && !(x < -62 && x > -112 && z > 34 && z < 84), scale = (x, z) => Math.abs(x) < 90 && z > 0 && z < 80 ? lerp(.42, 1, inv(26, 86, z)) : 1;
  F = [CL.forest(4, { x0: -280, x1: 280, z0: 260, z1: -160, step: 8.4, r0: 4.6, ok, scale, tint: d => d > .965 ? 1 : 0, eye, sun: SUN }), CL.forest(5, { x0: -760, x1: 760, z0: -160, z1: -1150, step: 26, r0: 13, tall: .5, eye, sun: SUN }), CL.forest(6, { x0: -520, x1: 520, z0: 620, z1: 262, step: 15, r0: 8, tall: .7, eye: V(0, 120, 500), sun: SUN })];
  const e2 = V(40, 190, 1200), tw = []; const add = (s, o) => tw.push(CL.grow(CL.tower(s, o), s, { sun: SUN, eye: e2 }));
  add(5, { x: -150, y: 60, z: 960, w: 120, h: 210, n: 11 }); add(9, { x: 215, y: 40, z: 860, w: 140, h: 250, n: 12, lean: .08 }); add(12, { x: -240, y: 40, z: 600, w: 170, h: 260, n: 12 }); add(21, { x: 250, y: 40, z: 520, w: 150, h: 190, n: 10 });
  add(33, { x: 46, y: 96, z: 640, w: 74, h: 62, n: 6, skirt: 9 }); add(41, { x: -56, y: 100, z: 560, w: 70, h: 46, n: 5, skirt: 8 });
  const far = []; for (const [s, x, z, w, h] of [[51, -620, -1500, 420, 460], [52, 520, -1700, 520, 640], [53, 60, -2100, 460, 380], [54, -1300, -2000, 560, 620], [55, 1300, -1900, 560, 500]]) far.push(CL.grow(CL.tower(s, { x, y: 60, z, w, h, n: 11 }), s, { sun: SUN, eye }));
  CLD = { near: tw, far }; const r = rng(77); ridge = [0, 1, 2].map(k => Array.from({ length: 90 }, (_, i) => r()));
  if (typeof console !== 'undefined') console.log('#flight', F.map(x => x.n), tw.map(x => x.n), far.map(x => x.n));
}
const POS = [[3.9, [30, 205, 1260]], [5.2, [34, 184, 840]], [6.0, [28, 142, 520]], [6.75, [-14, 84, 262]], [7.5, [-62, 38, 126]], [8.25, [-84, 15, 66]], [9.0, [-92, 11, 44]], [9.4, [-94, 10, 38]]];
const AIM = [[3.9, [0, 170, 800]], [5.2, [6, 150, 420]], [6.0, [0, 62, 40]], [6.75, [0, 20, 0]], [7.5, [-4, 13, 0]], [8.25, [-10, 15, 4]], [9.0, [-20, 16, 6]], [9.4, [-22, 16, 6]]];
export function cameraAt(t) {
  const p = track(t, POS), a = track(t, AIM), s = shake(t, T(5), 1.2, .5), roll = keys(t, [[4, .10], [5.4, -.09, E.inOutSine], [6.4, .10, E.inOutSine], [7.6, -.03, E.inOutSine], [9, .02, E.inOutSine]]);
  return CL.camera(V(p[0] + s[0], p[1] + s[1], p[2]), V(...a), keys(t, [[4, 62], [6, 56, E.inOutSine], [7.5, 46, E.inOutSine], [9, 60, E.inOutSine]]), roll);
}
// Ba Vì: three summits on the western horizon
function mountains(ctx, c) {
  const Pk = [[-1500, 150, 500], [-980, 250, 420], [-330, 470, 420], [60, 610, 330], [430, 500, 380], [900, 250, 480], [1500, 170, 600], [2300, 110, 700]], hz = (x, k) => { let h = 0; for (const [a, b, w] of Pk) { const d = Math.abs(x - a - k * 180) / w; h = Math.max(h, b * (1 - d * .92) * (1 - .30 * k)); } return lerp(-60, Math.max(20, h + 34 * noise1(x * .012 + k * 9) + 14 * noise1(x * .04 + k * 5)), smooth(inv(4200, 2500, Math.abs(x)))); };
  for (const [k, z, col, sh] of [[0, -5200, '#8fc3ec', '#7fb5e4'], [1, -4300, '#7bb8dd', '#69a8d2'], [2, -3600, '#74b9c4', '#5da7b6']]) {
    const top = []; for (let x = -4200; x <= 4200; x += 60) top.push([x, hz(x, k)]); const q = top.map(([x, y]) => CL.project(c, V(x, y, z))), b0 = CL.project(c, V(4200, -60, z)), b1 = CL.project(c, V(-4200, -60, z)); if (q[0][2] < 1) return;
    const p = polyPath([...q, b0, b1]); ctx.fillStyle = col; ctx.fill(p);
    clip(ctx, p, () => { ctx.fillStyle = sh; for (const [a, b, w] of Pk) { const s = x => CL.project(c, V(x[0], x[1], z)); const X = a + k * 180, h = hz(X, k); ctx.fill(polyPath([s([X, h + 30]), s([X + 40, h * .72]), s([X - 14, h * .50]), s([X + 46, h * .28]), s([X + 10, -60]), s([X + w * 1.1, -60])])); } });
  }
}
// giant sound columns standing on the roof
function beams(ctx, c, t) {
  const on = seg(t, T(6) - .06, T(6) + .25, E.outExpo) * (1 - seg(t, 8.8, 9.05, E.inQuad)); if (on <= 0) return;
  B.bars.forEach((x, i) => {
    const l = clamp(spec(t, (x + 50) / 100 * 7)) * on, h = 3 + 46 * l ** 1.15, y0 = CA.TOP + 2.2, q = (dx, y) => CL.project(c, V(x + dx, y, 2)), a = q(-.66, y0), b = q(.66, y0), u = q(-.66, y0 + h), v = q(.66, y0 + h); if (a[2] < 1) return;
    ctx.fillStyle = lin(ctx, a[0], a[1], u[0], u[1], [[0, rgba('#FFF4D6', .98 * on)], [.16, rgba('#FFD071', .96 * on)], [.75, rgba('#F8B040', .92 * on)], [1, rgba('#F59A1E', .85 * on)]]); ctx.fill(polyPath([a, b, v, u]));
    // peak-hold cap floats above its column
    let pk = l; for (let k = 1; k < 16; k++) pk = Math.max(pk, clamp(spec(t - k / 40, (x + 50) / 100 * 7)) * on - (k / 40) ** 2 * 2.6); const y1 = y0 + 3 + 46 * pk ** 1.15 + 1.6, m = q(-.66, y1), n = q(.66, y1), o = q(.66, y1 + .9), r = q(-.66, y1 + .9); ctx.fillStyle = rgba('#ffffff', .95 * on); ctx.fill(polyPath([m, n, o, r]));
  });
}
const BIRDS = [ // camera-space flight of the three birds: [x, y, depth] keys
  { k: [[4.55, [-9, -6, 5]], [5.0, [-4.2, -2.2, 9]], [5.7, [1.2, 1.5, 17]], [6.4, [2.8, 1.2, 40]], [7.3, [-1, 5.5, 92]], [8.1, [6, 12, 130]]], ph: 0 },
  { k: [[4.75, [13, 4, 7]], [5.3, [7, 3.4, 13]], [6.0, [5.4, 3.0, 26]], [6.8, [6, 5, 66]], [7.6, [12, 11, 120]], [8.2, [22, 18, 150]]], ph: 1.4 },
  { k: [[5.0, [-15, 5, 10]], [5.6, [-8, 3.6, 18]], [6.2, [-5.5, 3.0, 32]], [7.0, [-10, 6.5, 84]], [7.8, [-16, 13, 130]], [8.4, [-24, 20, 160]]], ph: 2.7 }];
function birds(ctx, c, t) {
  for (const b of BIRDS) {
    if (t < b.k[0][0]) continue; const at = u => { const [x, y, d] = track(u, b.k); return [W / 2 + x / (d * c.tanF) * H / 2, H / 2 - y / (d * c.tanF) * H / 2, H / 2 / (d * c.tanF)]; };
    const p = at(t), q = at(t + .02), v = [q[0] - p[0], q[1] - p[1]], fl = v[0] < 0 ? -1 : 1, rot = clamp(Math.atan2(v[1], Math.abs(v[0]) + 3), -.75, .75) * fl, s = p[2] * 2.1, fade = 1 - smooth(inv(7.9, 8.4, t)); if (fade <= 0) continue;
    // light trail
    for (let i = 0; i < 26; i++) { const u = t - i * .016; if (u < b.k[0][0]) break; const a = at(u), n = noise1(i * 3.1 + b.ph * 9) * .3; ctx.fillStyle = rgba('#FFE3A0', .55 * (1 - i / 26) * fade); ctx.beginPath(); ctx.arc(a[0], a[1] + n * a[2], Math.max(.6, a[2] * .055 * (1 - i / 26)), 0, TAU); ctx.fill(); }
    lac(ctx, p[0], p[1], s, rot, t / BEAT * TAU * .5 + b.ph, { flip: fl, a: fade });
  }
}
function flag(ctx, c, t) { // place name pinned to the roof
  const k = seg(t, T(5, 2), T(5, 3) + .1, E.outExpo) * (1 - seg(t, 8.35, 8.7, E.inCubic)); if (k <= 0) return;
  const base = CL.project(c, V(31, CA.TOP + 3, 0)), h = 250 * k, x = base[0], y = base[1] - h; if (base[2] < 1) return;
  ctx.fillStyle = '#ffffff'; ctx.fillRect(x - 1.5, y, 3, h); ctx.beginPath(); ctx.arc(base[0], base[1], 6 * k, 0, TAU); ctx.fill();
  const r = Ty.run('HÒA LẠC', 'black', 76, 1); clip(ctx, (() => { const p = new Path2D(); p.rect(x + 14, y - 30, r.w + 40, 186); return p; })(), () => {
    Ty.text(ctx, 'HÒA LẠC', 'black', 76, x + 22, y + 66 + 120 * (1 - seg(t, T(5, 2) + .08, T(5, 3) + .15, E.outExpo)), { track: 1, fill: '#ffffff', stroke: rgba('#0b3f8f', .20), lw: 10 });
    Ty.text(ctx, 'HÀ NỘI', 'black', 46, x + 24, y + 126 + 150 * (1 - seg(t, T(5, 2) + .16, T(5, 3) + .25, E.outExpo)), { track: 9, fill: '#ffffff', stroke: rgba('#0b3f8f', .34), lw: 10 });
  });
}
export function draw(t, target) {
  const c = cameraAt(t), hz = P.fog, wide = smooth(inv(5.4, 6.1, t));
  CL.sky(c, P, { sun: SUN, sky: { sunSize: 0, time: t } }, target);
  CL.clouds(c, P, { sun: SUN, w: 960, baseY: 40, baseH: 260, fogD: .00036 }, CLD.far, target);
  if (t > 5.62) { const m = layer('ridge'); mountains(m.ctx, c); blit(m, target); }
  const land = t > 5.62; if (land) { B.draw(c, t, { sun: SUN, fog: LEAF.fog, fogD: .0010, eq: seg(t, T(6) - .1, T(6) + .2) }, null); copy(G.ms.texture, target, { alpha: true }); }
  const sh = { leaf: 1, wob: 1.5, vary: 1.2, cs: .30, cst: t * .02 };
  if (land) CL.clouds(c, LEAF, { sun: SUN, w: 1600, ...sh, fogD: .00125, puff: .62, bias: -.10, dab: .8 }, t < 6.6 ? F : F.slice(0, 2), target, B.depth);
  if (t < 6.35) CL.clouds(c, P, { sun: SUN, w: 1600, baseY: 60, baseH: 90, fogD: .00045, rim: .2 }, CLD.near, target);
  const l = layer('flight'), x = l.ctx; birds(x, c, t); flag(x, c, t); blit(l, target);
  if (t > T(6) - .1) { const g = layer('beams'); beams(g.ctx, c, t); blit(g, target); }
  // white-out as we punch through the last cloud, right on bar 5
  const veil = Math.max(0, 1 - Math.abs(t - 5.86) / .34) ** 1.5, sp = smooth(inv(4.6, 5.8, t)) * (1 - smooth(inv(6.1, 6.9, t)));
  return { bloom: .34, th: .965, flash: [1, 1, 1, .86 * veil], zb: .10 * sp + .10 * hit(t, T(5), .25), cen: [.5, .5], ca: .05 + .5 * sp, vig: .16 };
}
