// S3 (bars 7-8): late for the first drum. One tracking take: sneakers -> face -> leap -> three strokes.
import { T, W, H, BEAT, TAU, clamp, lerp, inv, E, seg, spring, hit, keys, track, smooth, smoother, rng, fbm1, noise1, hash, amp, C, rgba, shake } from '../core.js';
import { THREE, G, layer, blit, copy, clear, dirBlur, rt } from '../gl.js';
import * as CL from '../clouds.js'; import * as CA from '../campus.js'; import { SUN, LEAF } from './flight.js';
import * as Q from '../heroine.js'; import { schoolDrum } from '../schooldrum.js';
import { curvePath, polyPath, clip, lin, rad, star4, ink, focusLines, speedLines, halftone } from '../draw.js';
import * as Ty from '../type.js';
const V = (x, y, z) => new THREE.Vector3(x, y, z), D = Math.PI / 180, K = '#0a0a0c', RED = '#E5402C', T0 = T(7), HIT = [T(8, 2), T(8, 3), T(8, 4)];
let B, CLD, bg, PET, HEDGE;
export async function init() {
  await CL.init(); B = CA.make(); const s2 = V(.55, .42, -.72).normalize(); bg = rt(W, H);
  CLD = [CL.grow([...CL.tower(5, { x: -120, y: -30, z: -420, w: 150, h: 230, n: 11 }), ...CL.tower(9, { x: 250, y: -30, z: -520, w: 200, h: 330, n: 12 }), ...CL.tower(14, { x: 60, y: -40, z: -700, w: 190, h: 200, n: 9 })], 4, { sun: SUN, eye: V(0, 6, 0) })];
  HEDGE = [CL.forest(8, { x0: -95, x1: 95, z0: 14.6, z1: 11.4, step: 2.3, r0: 1.35, tall: .5, eye: V(0, 3, 40), sun: SUN, fine: 60 })]; const r = rng(99); PET = Array.from({ length: 90 }, () => ({ x: r(), y: r(), z: .4 + r() * 1.4, a: r() * TAU, s: r() * 3 - 1.5, k: r() }));
}
// run phase: feet land on every beat; the last stride becomes the leap
const LEAP = T(8) + .02;
function pose(t) {
  const ph = (Math.min(t, LEAP + .16) - T0) / (BEAT * 2), p = Q.runPose(ph), w = smooth(inv(LEAP + .02, LEAP + .20, t)); p.stick = -1.25;
  if (w <= 0) return { p, air: 0 };
  const u = inv(LEAP + .02, HIT[0], t), air = E.outQuad(u), st = E.inQuart(inv(HIT[0] - .17, HIT[0], t)), mix = (a, b) => lerp(a, b, w);
  const wind = { near: { a: -40 * D, b: -78 * D, f: -64 * D }, far: { a: 82 * D, b: -14 * D, f: -28 * D }, lean: -13 * D, armN: [158 * D, 66 * D], armF: [84 * D, 14 * D], stick: -1.75 }, strike = { near: { a: -46 * D, b: -116 * D, f: -84 * D }, far: { a: 58 * D, b: -44 * D, f: -40 * D }, lean: 24 * D, armN: [87 * D, 5 * D], armF: [22 * D, 60 * D], stick: -2.72 };
  const m = (a, b) => typeof a === 'number' ? lerp(a, b, st) : Array.isArray(a) ? a.map((v, i) => m(v, b[i])) : Object.fromEntries(Object.keys(a).map(k => [k, m(a[k], b[k])])), z = m(wind, strike);
  p.near = { a: mix(p.near.a, z.near.a), b: mix(p.near.b, z.near.b), f: mix(p.near.f, z.near.f) }; p.far = { a: mix(p.far.a, z.far.a), b: mix(p.far.b, z.far.b), f: mix(p.far.f, z.far.f) };
  p.lean = mix(p.lean, z.lean); p.armN = p.armN.map((v, i) => mix(v, z.armN[i])); p.armF = p.armF.map((v, i) => mix(v, z.armF[i])); p.stick = mix(-1.25, z.stick);
  p.hip = [p.hip[0] + 330 * air, lerp(p.hip[1], -Q.HIP - 236 * Math.sin(air * Math.PI * .5), w)]; return { p, air };
}
// slow motion bends the clock, never the direction: the integral of (1 - .82 slow)
const clock = t => { const u = clamp((t - LEAP) / .25), q = Math.max(0, t - LEAP - .25); return t - .82 * (.25 * (u ** 3 - u ** 4 / 2) + q); };
const DR = { x: 930, y: -900, R: 210 };
function focus(t) { // [figure x, figure y, zoom, screen x, screen y]
  return track(t, [[T0 - .1, [40, -92, 2.9, 900, 640]], [T0 + .42, [46, -112, 2.6, 960, 640]], [T0 + .80, [30, -520, 1.72, 940, 600]], [T0 + 1.10, [70, -812, 1.86, 980, 560]], [T0 + 1.40, [78, -800, 1.62, 900, 560]], [T0 + 1.64, [430, -640, .82, 930, 600]], [HIT[0], [560, -760, .92, 960, 560]]]);
}
const xf = (x, t) => { const [fx, fy, s, sx, sy] = focus(t), k = [T0, T0 + BEAT, T0 + 2 * BEAT, T0 + 3 * BEAT, LEAP].reduce((a, b) => { const q = shake(t, b, 16, .10, 16); return [a[0] + q[0], a[1] + q[1]]; }, [0, 0]); x.translate(sx + k[0], sy + k[1]); x.scale(s, s); x.translate(-fx, -fy); return s; };
// twenty exposures for the figure; the background is painted once a frame, its pan is already one long brush stroke
export const blur = t => t < HIT[0] ? 20 : 1; let painted = -1;
const slowAt = t => smooth(inv(LEAP, LEAP + .25, t));
function background(t, target) { // sky, clouds, campus and hedge, dragged sideways by the pan; the result stays in bg
  const slow = slowAt(t), cx = -66 + 40 * (t - T0) - 14 * slow * (t - LEAP), py = keys(t, [[T0, 1.0], [T0 + .45, 1.2, E.inOutSine], [T0 + 1.05, 3.2, E.inOutCubic], [T0 + 1.4, 3.3], [T0 + 1.7, 2.0, E.inOutCubic]]), ay = keys(t, [[T0, .2], [T0 + .4, .6], [T0 + 1.05, 5.4, E.inOutCubic], [T0 + 1.4, 5.8], [T0 + 1.75, 9.6, E.inOutCubic]]), fov = keys(t, [[T0, 34], [T0 + 1.05, 40, E.inOutCubic], [T0 + 1.4, 40], [T0 + 1.75, 62, E.inOutCubic]]);
  const c = CL.camera(V(cx, py, 26 + 10 * slow), V(cx + lerp(4, 11, slow), ay, 0), fov, -.05 - .06 * slow), P = CL.PAL.noon;
  CL.sky(c, P, { sun: SUN, sky: { sunSize: 0, time: t } }, target);
  CL.clouds(c, P, { sun: SUN, w: 960, baseY: -30, baseH: 90, fogD: .0006 }, CLD, target);
  B.draw(c, t, { sun: SUN, fog: '#a9dcf5', eq: 0 }, null); copy(G.ms.texture, target, { alpha: true });
  CL.clouds(c, LEAF, { sun: SUN, w: 960, leaf: 1, wob: 1.5, vary: 1, puff: .6, bias: -.06 }, HEDGE, target, B.depth);
  dirBlur(target.texture, bg, lerp(150, 26, slow), 4);
}
export function draw(t, target) {
  if (t >= HIT[0]) return impact(t, target);
  const slow = slowAt(t), f = focus(t), key = Math.round(t * 60); if (key !== painted) { painted = key; background(key / 60, target); } copy(bg.texture, target);
  // ground, petals, dust, girl, drum
  const l = layer('run'), x = l.ctx; const [fx, fy, s, sx, sy] = f;
  const gy = sy - fy * s; if (gy < H + 40) { x.fillStyle = lin(x, 0, gy - 60 * s, 0, gy + 200 * s, [[0, '#efe3c6'], [.4, '#dcc79c'], [1, '#b99a6b']]); x.fillRect(0, gy - 34 * s, W, H); x.save(); x.beginPath(); x.rect(0, gy - 34 * s, W, H); x.clip(); speedLines(x, W, H, 60, rgba('#ffffff', .5), 5, clock(t), { v: 5200, lmin: 300, lmax: 1400, tmin: 2, tmax: 12 }); speedLines(x, W, H, 40, rgba('#8d6c45', .35), 6, clock(t), { v: 5200, lmin: 300, lmax: 1400, tmin: 2, tmax: 9 }); x.restore(); }
  speedLines(x, W, H, Math.round(34 * (1 - slow)), rgba('#ffffff', .55), 9, clock(t), { v: 6400, lmin: 260, lmax: 1100, tmin: 1, tmax: 5 });
  const { p, air } = pose(t);
  x.save(); xf(x, t);
  // contact shadow
  x.fillStyle = rgba('#5a4a66', .42 * (1 - air * .6)); x.beginPath(); x.ellipse(p.hip[0] - 10, 10, 190 - 60 * air, 20, 0, 0, TAU); x.fill();
  if (t > LEAP - .3) { x.save(); x.translate(DR.x, DR.y); schoolDrum(x, DR.R, t); x.restore(); }
  x.restore();
  // girl on her own layer so light can wash over her alone
  const g = layer('girl'), y = g.ctx; y.save(); xf(y, t); Q.runner(y, p, t, Q.PALT.day, { smile: lerp(.6, 1.2, slow) }); y.restore();
  y.globalCompositeOperation = 'source-atop'; y.fillStyle = lin(y, W * .75, 0, W * .2, H, [[0, rgba('#ffe7ae', .34)], [.45, rgba('#ffe7ae', 0)], [1, rgba('#3f59b0', .26)]]); y.fillRect(0, 0, W, H); y.globalCompositeOperation = 'source-over';
  x.drawImage(g.c, 0, 0);
  // dust kicked up on each beat + flamboyant petals
  const z = x; z.save(); xf(z, t);
  for (let k = 0; k < 5; k++) { const a = k < 4 ? T0 + k * BEAT : LEAP, u = (t - a) / .36; if (u < 0 || u > 1) continue; const e = E.outCubic(u), P2 = []; const r = rng(k * 9 + 1); for (let i = 0; i < 16; i++) { const an = Math.PI * (1.02 + .55 * r()), d = (30 + r() * 230) * e, q = (18 + r() * 36) * (1 - u ** 2.2) * (1 - .4 * d / 260); P2.push([120 + Math.cos(an) * d - 420 * u, 8 + Math.sin(an) * d * .62, q]); }
    for (const [ox, oy, cl, g] of [[0, 0, '#8f7a6a', 3.5], [0, 0, '#d9c4a0', 0], [5, -8, '#fff9ea', -5]]) { z.fillStyle = cl; z.beginPath(); for (const [px, py, q] of P2) { const R = Math.max(0, q + g); if (R > 0) { z.moveTo(px + ox + R, py + oy); z.arc(px + ox, py + oy, R, 0, TAU); } } z.fill(); } }
  z.restore();
  const tc = clock(t); for (const q of PET) { const px = (((q.x * 2600 - (tc - T0) * 2600 * q.z) % 2600) + 2600) % 2600 - 300, yy = ((q.y * 1300 + (tc - T0) * 120 * q.z + 40 * Math.sin(tc * 5 + q.a)) % 1300) - 100, sz = 13 * q.z; z.save(); z.translate(px, yy); z.rotate(q.a + tc * q.s * 4); z.scale(1, .35 + .65 * Math.abs(Math.sin(tc * 6 + q.a))); z.fillStyle = q.k > .5 ? '#ff6a3c' : '#e23c33'; z.beginPath(); z.moveTo(-sz, 0); z.quadraticCurveTo(0, -sz * 1.1, sz, 0); z.quadraticCurveTo(0, sz * 1.1, -sz, 0); z.fill(); z.restore(); }
  blit(l, target);
  const kick = [0, 1, 2, 3, 4].reduce((a, k) => Math.max(a, hit(t, T0 + k * BEAT, .07)), 0);
  return { bloom: .36, th: .955, ca: .1 + .5 * kick, zb: .03 * kick + .10 * E.inQuart(inv(HIT[0] - .12, HIT[0], t)), cen: [.62, .45], vig: .2, rot: -.012 * Math.sin((t - T0) * 8) };
}
// ---- impact frames -------------------------------------------------------
const jag = (cx, cy, r0, r1, n, seed) => { const r = rng(seed), p = []; for (let i = 0; i < n * 2; i++) { const a = i / (n * 2) * TAU, q = i % 2 ? r0 * (.8 + .3 * r()) : r1 * (.6 + .7 * r()); p.push([cx + Math.cos(a) * q, cy + Math.sin(a) * q]); } return polyPath(p); };
function sfx(x, str, size, cx, cy, rot, t, at, { fill = '#fff', line = K, back = RED, lw = .11, grow = 1.5 } = {}) {
  const r = Ty.run(str, 'potta', size), s = lerp(grow, 1, E.outExpo(clamp((t - at) / .16))) * (1 + .05 * (t - at)); x.save(); x.translate(cx, cy); x.rotate(rot); x.scale(s, s); x.translate(-r.w / 2, size * .34);
  const bo = i => [(hash(i * 3 + Math.floor(t * 14)) - .5) * size * .02, (hash(i * 7 + Math.floor(t * 14)) - .5) * size * .02];
  r.glyphs.forEach((g, i) => { const [a, b] = bo(i); x.save(); x.translate(g.x + a + size * .05, b + size * .06); x.lineJoin = 'round'; x.strokeStyle = x.fillStyle = back; x.lineWidth = size * lw * 1.5; x.stroke(g.p); x.fill(g.p); x.restore(); });
  r.glyphs.forEach((g, i) => { const [a, b] = bo(i); x.save(); x.translate(g.x + a, b); x.lineJoin = 'round'; x.strokeStyle = line; x.lineWidth = size * lw * 1.5; x.stroke(g.p); x.fillStyle = fill; x.fill(g.p); x.restore(); }); x.restore();
}
function impact(t, target) {
  const n = t >= HIT[2] ? 2 : t >= HIT[1] ? 1 : 0, at = HIT[n], dt = t - at, boil = Math.floor(t * 14), l = layer('imp'), x = l.ctx, neg = dt < .034 ? 1 : 0, push = 1 + .16 * E.outExpo(clamp(dt / .3)) + .10 * dt, sk = shake(t, at, 34, .09, 21);
  x.save(); x.fillStyle = n === 1 ? K : '#ffffff'; x.fillRect(0, 0, W, H); x.translate(W / 2 + sk[0], H / 2 + sk[1]); x.scale(push, push); x.translate(-W / 2, -H / 2);
  if (n === 0) {
    const cx = 1085, cy = 420; focusLines(x, cx, cy, 330, 1900, 150, K, boil, { jitter: .35, width: .013, sq: .92 });
    halftone(x, 0, 620, W, H + 60, 22, K, (a, b) => (b - 640) / 900, .5); x.fillStyle = '#ffffff'; x.fill(jag(cx, cy, 210, 420, 15, boil)); x.strokeStyle = K; x.lineWidth = 9; x.stroke(jag(cx, cy, 210, 420, 15, boil));
    x.save(); const { p } = pose(HIT[0] - .001); x.translate(cx, cy); x.scale(1.0, 1.0); x.translate(-DR.x + 6, -DR.y - 6); x.save(); x.translate(DR.x, DR.y); schoolDrum(x, DR.R, t, { bw: true, hitK: .9 }); x.restore(); Q.runner(x, p, HIT[0] - .02 + dt * .25, Q.PALT.ink, { smile: 1.4 }); x.restore();
    x.fillStyle = '#fff'; x.fill(jag(cx - 6, cy + 4, 40, 128, 11, boil + 5)); x.lineWidth = 6; x.stroke(jag(cx - 6, cy + 4, 40, 128, 11, boil + 5));
    sfx(x, 'TÙNG!', 215, 1385, 880, -.08, t, at);
  } else if (n === 1) {
    const cx = 1010, cy = 560; focusLines(x, cx, cy, 380, 1900, 190, '#ffffff', boil, { jitter: .5, width: .012 });
    x.save(); x.translate(cx, cy); x.rotate(.05); // the skin gives way under the mallet
    const e = E.outExpo(clamp(dt / .2)), R = 1250, bend = u => -95 * Math.exp(-(u * u) / .05) * (1.15 - .15 * e) + 14 * Math.sin(u * 26 - dt * 60) * Math.exp(-Math.abs(u) * 3) * Math.exp(-dt * 6);
    const edge = []; for (let i = -40; i <= 40; i++) { const u = i / 40; edge.push([60 - bend(u), u * R]); } const sk2 = polyPath([...edge, [1700, R], [1700, -R]]); x.fillStyle = '#ffffff'; x.fill(sk2); x.strokeStyle = K; x.lineWidth = 12; x.stroke(sk2);
    clip(x, sk2, () => { x.strokeStyle = K; for (let k = 1; k < 9; k++) { x.lineWidth = 10 - k * .8; x.beginPath(); for (let i = -40; i <= 40; i++) { const u = i / 40, a = 60 - bend(u) * (1 - k * .1) + k * 74 + 10 * k; i === -40 ? x.moveTo(a, u * R) : x.lineTo(a, u * R); } x.stroke(); } halftone(x, 420, -R, 1500, R, 24, K, (a, b) => (a - 420) / 900, .6); });
    x.fillStyle = '#fff'; x.strokeStyle = K; x.lineWidth = 10; const jj = jag(120, 0, 210, 470, 17, boil + 3); x.globalCompositeOperation = 'source-over'; x.fill(jj); x.stroke(jj);
    x.save(); x.translate(150, 0); x.rotate(Math.PI / 2 - .10); x.scale(2.9, 2.9); x.translate(0, 264); Q.mallet(x, null); x.restore(); x.restore();
    sfx(x, 'TÙNG!', 330, 745, 808, -.06, t, at, { fill: '#ffffff', line: K });
  } else {
    const cx = W / 2, cy = H / 2, e = E.outExpo(clamp(dt / .25)), z = lerp(1, 1.16, E.inCubic(dt / .375)); focusLines(x, cx, cy, 560, 1900, 230, K, boil, { jitter: .22, width: .010 });
    const R = 470 * z; x.fillStyle = '#ffffff'; x.strokeStyle = K; const wob = (r, a, b) => { x.lineWidth = b; x.beginPath(); for (let i = 0; i <= 120; i++) { const q = i / 120 * TAU, rr = r + a * Math.sin(q * 9 + boil * 2) * (1 - e * .7); x.lineTo(cx + Math.cos(q) * rr, cy + Math.sin(q) * rr); } x.closePath(); }; wob(R, 14, 30); x.fill(); x.stroke(); for (const [k, w] of [[.90, 8], [.72, 5], [.55, 11], [.40, 5], [.26, 9]]) { wob(R * k * (.8 + .2 * e), 16, w); x.stroke(); }
    for (let i = 0; i < 40; i++) { const a = i / 40 * TAU; x.fillStyle = K; x.beginPath(); x.arc(cx + Math.cos(a) * R * .95, cy + Math.sin(a) * R * .95, 11, 0, TAU); x.fill(); }
    sfx(x, 'TÙNG!!', 430, cx, cy + 10, -.05, t, at, { fill: RED, line: '#ffffff', back: K, lw: .09, grow: 1.7 });
  }
  x.restore(); blit(l, target);
  return { bloom: 0, vig: 0, grain: .035, ca: .7 * hit(t, at, .08), inv: neg, zb: .05 * hit(t, at, .05) };
}
