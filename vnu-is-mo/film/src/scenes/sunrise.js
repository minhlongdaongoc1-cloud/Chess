// S10b (bars 25-26): out of the last ring into morning. The name stands up out of a sea of cloud, a letter for every drum.
import { T, W, H, BEAT, TAU, clamp, lerp, inv, E, seg, spring, hit, keys, track, smooth, rng, fbm1, noise1, amp, rgba, shake, hexv } from '../core.js';
import { THREE, G, layer, blit, copy, rt } from '../gl.js'; import * as CL from '../clouds.js'; import { cam3, celMat } from '../world.js'; import { lac } from '../lac.js'; import { rad, lin, ink, clip } from '../draw.js'; import { backView } from '../back.js'; import { PALT } from '../heroine.js'; import * as Ty from '../type.js';
const V = (x, y, z) => new THREE.Vector3(x, y, z), A0 = T(25), KEY = V(-.42, .50, -.58).normalize(), FRONT = V(-.45, .55, .70).normalize();
CL.PAL.rise = { sky: ['#2467cf', '#74b2ee', '#ffe2ae', '#ffd2a2'], sun: '#ffdf9a', cl: ['#fff6e2', '#ffd3ac', '#f0a4b0', '#a98bd2'], rim: '#fff2cc', fog: '#ffe0b4' };
let SD; const ZIN = 38.56;
let LET, SC, M, LN, DT, CLD, ready; export const init = () => ready ||= setup();
function word(str, capH, x0, y0, z, D, t0, dt) {
  const s = Ty.shapes(str, 'dela', 100, 1), k = capH / s.cap, out = []; s.letters.forEach((l, i) => {
    const g = new THREE.ExtrudeGeometry(l.shapes, { depth: D / k, bevelEnabled: true, bevelThickness: 2.4, bevelSize: 2.0, bevelSegments: 1, curveSegments: 10 }); const ng = g.index ? g.toNonIndexed() : g, n = ng.getAttribute('normal'), c = new Float32Array(n.count * 3), front = hexv('#17398c'), side = hexv('#F8B040'), low = hexv('#e08b2a'); for (let j = 0; j < n.count; j++) c.set(n.getZ(j) > .75 ? front : n.getZ(j) > .2 ? hexv('#ffe9ae') : n.getY(j) < -.3 ? low : side, j * 3); ng.setAttribute('tint', new THREE.BufferAttribute(c, 3)); ng.setAttribute('kind', new THREE.BufferAttribute(new Float32Array(n.count), 1));
    const o = new THREE.Mesh(ng, M), e = new THREE.LineSegments(new THREE.EdgesGeometry(ng, 34), LN), grp = new THREE.Group(); grp.add(o, e); o.frustumCulled = e.frustumCulled = false; grp.scale.setScalar(k); SC.add(grp); LET.push({ grp, e, x: x0 - s.w * k / 2 + l.x * k, y: y0, z, h: capH, t: t0 + i * dt, w: l.w * k, ch: l.ch }); }); return s.w * k;
}
async function setup() {
  await CL.init(); M = celMat(); M.polygonOffset = true; M.polygonOffsetFactor = 1; M.polygonOffsetUnits = 2; LN = new THREE.LineBasicMaterial({ color: 0x16224a }); SC = new THREE.Scene(); LET = [];
  const wd = (s, h) => { const r = Ty.run(s, 'dela', 100, 1); return r.w * h / r.cap; }, h2 = 43, wQ = wd('QUỐC', h2), wT = wd('TẾ', h2), all = wQ + 17 + wT;
  word('TRƯỜNG', 62, 0, 97, -300, 26, T(25), .045); word('QUỐC', h2, -all / 2 + wQ / 2, 30, -205, 22, T(25, 3), .04); word('TẾ', h2, all / 2 - wT / 2, 30, -205, 22, T(25, 4), .05);
  { const o = LET[3], k = o.h / Ty.shapes('O', 'dela', 100, 1).cap, h = Ty.outline('O', 'dela', 100, 8)[1], xs = h.map(q => q[0]), ys = h.map(q => q[1]); SD = V(o.x + (Math.min(...xs) + Math.max(...xs)) / 2 * k, o.y - (Math.min(...ys) + Math.max(...ys)) / 2 * k, o.z + 14).sub(V(...track(39, POS))).normalize(); }
  DT = rt(W >> 1, H >> 1, { depth: true }); DT.depthTexture = new THREE.DepthTexture(W >> 1, H >> 1, THREE.UnsignedIntType);
  const eye = V(0, 40, 120), g = (o, s, d = 1) => CL.grow(CL.tower(s, o), s, { sun: KEY, eye, density: d }), many = (L, s) => CL.grow(L.flatMap(([q, o]) => CL.tower(q, o)), s, { sun: KEY, eye, n1: 15, n2: 8 });
  CLD = [CL.sea(3, { z0: 380, z1: -1700, amp: 8, sun: KEY, step: 7.5, grow: .0062, r0: 6.5, tanF: .56 }),
    many([[61, { x: -215, y: -4, z: -318, w: 130, h: 66, n: 7, skirt: 8 }], [62, { x: -70, y: -6, z: -326, w: 140, h: 58, n: 7, skirt: 8 }], [63, { x: 80, y: -6, z: -322, w: 140, h: 60, n: 7, skirt: 8 }], [64, { x: 220, y: -4, z: -316, w: 130, h: 70, n: 7, skirt: 8 }]], 71),
    many([[65, { x: -190, y: -5, z: -186, w: 60, h: 14, n: 4, skirt: 6 }], [66, { x: -60, y: -7, z: -182, w: 66, h: 10, n: 4, skirt: 7 }], [67, { x: 70, y: -7, z: -182, w: 66, h: 10, n: 4, skirt: 7 }], [68, { x: 196, y: -5, z: -188, w: 60, h: 15, n: 4, skirt: 6 }]], 72),
    g({ x: -820, y: -10, z: -1500, w: 430, h: 460, n: 11, lean: .08 }, 81), g({ x: 860, y: -10, z: -1560, w: 460, h: 520, n: 12, lean: -.06 }, 82), g({ x: -330, y: -10, z: -1720, w: 330, h: 190, n: 8 }, 83), g({ x: 380, y: -10, z: -1700, w: 340, h: 170, n: 8 }, 84),
    g({ x: -400, y: -6, z: -150, w: 110, h: 96, n: 8 }, 85), g({ x: 400, y: -6, z: -170, w: 120, h: 110, n: 8 }, 86)];
}
const POS = [[34.9, [-46, 74, 372]], [35.6, [-40, 56, 290]], [36.0, [-92, 40, 96]], [36.4, [-126, 38, -34]], [36.75, [-122, 38, -36]], [37.2, [-70, 43, 24]], [37.8, [0, 52, 96]], [38.5, [10, 57, 88]], [39.1, [16, 60, 66]]];
const AIM = [[34.9, [0, 74, -300]], [35.6, [0, 70, -300]], [36.0, [-62, 100, -300]], [36.4, [-46, 120, -300]], [36.75, [-34, 108, -300]], [37.2, [2, 88, -290]], [37.8, [0, 86, -290]], [38.5, [0, 88, -290]], [39.1, [0, 88, -290]]];
export function cam(t) { const p = track(t, POS), a = track(t, AIM); let s = [0, 0, 0]; for (const [b, k] of [[T(25), 2.4], [T(25, 3), 1.8], [T(25, 4), 1.6], [T(26), 1.2]]) { const q = shake(t, b, k, .16, 14); s = s.map((v, i) => v + q[i]); } const P0 = V(p[0] + s[0], p[1] + s[1], p[2]), zi = E.inExpo(inv(ZIN, 39, t)), A = V(...a), za = smooth(inv(ZIN - .25, 38.9, t)); if (SD && za > 0) { const d = A.clone().sub(P0).normalize().lerp(SD, za).normalize(); A.copy(P0).addScaledVector(d, 400); } const f0 = keys(t, [[35, 50], [36, 66, E.inOutSine], [36.7, 64], [37.8, 47, E.inOutCubic], [39.1, 45, E.inOutSine]]), tf = Math.tan(f0 * Math.PI / 360) * Math.exp(-3.5 * zi); return CL.camera(P0, A, Math.atan(tf) * 360 / Math.PI, keys(t, [[35, .06], [36, -.10, E.inOutSine], [36.7, .13, E.inOutSine], [37.7, 0, E.inOutCubic], [39.1, -.012]])); }
const FLOCK = Array.from({ length: 9 }, (_, i) => ({ i, dx: (i % 2 ? 1 : -1) * Math.ceil(i / 2) * 17, dz: Math.ceil(i / 2) * 11, ph: i * 1.3 }));
// a V of Lạc birds comes over the camera, clears the top of the letters, drops behind them and melts into the sun inside the Ờ
function birds(x, c, t, far) {
  const P0 = V(...track(39, POS)), PATH = [[0, [-34, 62, 70]], [.17, [-24, 100, -92]], [.37, [6, 194, -300]], [1, [P0.x + SD.x * 1080, P0.y + SD.y * 1080, P0.z + SD.z * 1080]]];
  for (const b of FLOCK) {
    const u = (t - 36.95 - .02 * b.i) / 1.75; if (u < 0 || u > 1) continue;
    const at = v => { const q = track(v, PATH); return [q[0] + b.dx * (1 + .2 * v), q[1] + 4 * Math.sin(v * 9 + b.ph) * (1 - v), q[2] + b.dz]; }, q = at(u); if ((q[2] < -300) !== far) continue;
    const r = at(Math.min(1, u + .02)), p = CL.project(c, V(...q)), n = CL.project(c, V(...r)); if (p[2] < 6) continue; const s = 11 * H / 2 / (p[2] * c.tanF); if (s > 420) continue;
    const dx = n[0] - p[0], fl = dx < 0 ? -1 : 1; lac(x, p[0], p[1], s, clamp(Math.atan2(n[1] - p[1], Math.abs(dx) + 2), -.7, .7) * fl, t * 17 + b.ph, { flip: fl, a: 1 - smooth(inv(.78, .96, u)) });
  }
}
export function draw(t, target) {
  const c = cam(t), pal = CL.PAL.rise, S = SD;
  CL.sky(c, pal, { sun: S, sky: { sunSize: 0, streak: .75, time: t, halo: .62 } }, target);
  { const l = layer('rsun'), x = l.ctx, p = CL.project(c, V(c.pos.x + S.x * 9000, c.pos.y + S.y * 9000, c.pos.z + S.z * 9000)), R = .150 / c.tanF * H / 2; if (p[2] > 0) { x.fillStyle = rad(x, p[0], p[1], R * .9, R * 3.4, [[0, rgba('#ffdf94', .62)], [.35, rgba('#ffcf80', .24)], [1, rgba('#ffc070', 0)]]); x.fillRect(0, 0, W, H); x.fillStyle = rad(x, p[0], p[1] - R * .3, 0, R * 1.3, [[0, '#fff0b8'], [.7, '#ffd878'], [1, '#ffc152']]); x.beginPath(); x.arc(p[0], p[1], R, 0, TAU); x.fill(); } blit(l, target); }
  // the letters
  const k3 = cam3(c), u = M.uniforms; u.sun.value.copy(FRONT); u.shade.value.set(.74, .66, .86); u.lit.value.set(1, 1, 1); u.fog.value.set(...hexv(pal.fog)); u.fogD.value = .00055; u.ro.value.copy(c.pos); u.time.value = t; let any = false;
  for (const l of LET) { const q = spring(t - l.t + .02, 2.3, .46), hop = 2.2 * hit(t, T(26) + 0, .16) + 1.6 * hit(t, T(26, 3), .16); l.grp.visible = q > 0; l.grp.position.set(l.x, l.y - (l.h + 52) * (1 - q) + hop, l.z); l.grp.rotation.set(-.05 * (1 - q), 0, .10 * (1 - q)); any ||= l.grp.visible; }
  // all the cloud behind, then the letters with their own clean edges, then only the cloud that passes in front of them
  const sea = { sun: KEY, w: 1440, fogD: .00062, rim: .2, puff: .5, bias: .07, soft: .016 }; CL.clouds(c, pal, sea, CLD, target);
  if (t > 37.4 && t < 38.95) { const l = layer('rsfar'); birds(l.ctx, c, t, true); blit(l, target); }
  if (any) { SC.updateMatrixWorld(true); for (const l of LET) l.e.visible = false; G.r.setRenderTarget(DT); G.r.setClearColor(0, 0); G.r.clear(true, true, true); G.r.render(SC, k3); for (const l of LET) l.e.visible = true; G.r.setRenderTarget(G.ms); G.r.setClearColor(0, 0); G.r.clear(true, true, true); G.r.render(SC, k3); copy(G.ms.texture, target, { alpha: true }); CL.clouds(c, pal, { ...sea, front: 1 }, CLD, target, DT.depthTexture); }
  const l = layer('rsfg'), x = l.ctx; { const q = LET[6], e = spring(t - T(25, 3) + .02, 2.3, .46); if (e > .9) { const g = LET[6], a = V(g.x + g.w * .50, g.grp.position.y + g.h * 1.033, g.z + 11), p = CL.project(c, a); if (p[2] > 10) { const s = 17 / 1000 * H / 2 / (p[2] * c.tanF); x.save(); x.translate(p[0], p[1]); x.scale(s, s); backView(x, t, PALT.day, { raise: seg(t, 37.5, 37.9, E.outBack), wind: 1.1 }); x.restore(); } } }
  x.fillStyle = lin(x, 0, H * .60, 0, H, [[0, rgba('#f08aa6', 0)], [.45, rgba('#f08aa6', .20)], [1, rgba('#c06fc0', .52)]]); x.fillRect(0, H * .60, W, H * .4); birds(x, c, t, false); blit(l, target); const kb = [T(25), T(25, 3), T(25, 4), T(26), T(26, 3)].reduce((m, b) => Math.max(m, hit(t, b, .08)), 0);
  return { bloom: .30, th: .985, vig: .12, ca: .05 + .35 * kb, zb: .04 * hit(t, A0, .12) + .20 * smooth(inv(ZIN + .12, 39, t)), con: 1.02 };
}
