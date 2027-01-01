// Three short appearances of the same girl: the runner on the poster, the talker in the manga panel, the small figure who waves from the top of a letter.
import { T, W, H, BEAT, TAU, clamp, lerp, inv, smooth, fbm1 } from '../core.js';
import { THREE, G, rt, mat, pass, set, copy, halo } from '../gl.js'; import * as CL from '../clouds.js'; import { cam3 } from '../world.js';
import { Stage, DAY, INK, jitter } from './toon.js'; import { Girl } from './actor.js'; import * as FA from './face.js'; import { run } from './moves.js'; import { act, plant, poseTrack } from './rig.js';
const V = (x, y, z) => new THREE.Vector3(x, y, z), M4 = new THREE.Matrix4();
class Part {
  constructor(o, t0, t1, pose, bake) { this.S = new Stage(); this.A = new Girl(this.S, o); this.A.bake(t0, t1, pose, bake); }
  // cam(t): the lens in her own space; zoom, off: what the page does around her. Returns the picture, and lays it over target
  draw(t, target, { cam, L, face = {}, tint = FA.TINT, tag = 'cameo', N = 1024, pal = DAY, rim = '#fff3cf', hi, hi2, n = 4, open = .5 / 60, lw = 1, over = .34, rimK = 1, rimA = 0, ink = 0, grade = [1.15, .05, .55], gradeC = [.80, .87, 1.02], zoom = () => 1, off = () => [0, 0], focus = null, edge = null }) {
    const { S, A } = this, U = S.U, d = cam(t).pos.distanceTo(V(0, 1.2, 0)), z0 = zoom(t); S.palette(pal, { rim, ...(hi ? { hi, hi2 } : {}) }); U.lwRef.value = d; U.lw.value = 3.9 / Math.sqrt(d) * lw * z0; U.rimW.value = Math.max(1, 5.2 / Math.sqrt(d) * z0); U.rimK.value = rimK; U.rimA.value = rimA; U.ink.value = ink; U.gradeC.value.set(...gradeC); U.grade.value.set(...grade, 0); U.L.value.copy(L).normalize();
    const tx = FA.paint(N, face, tint, tag); U.tF.value = tx.face; S.over.uniforms.tO.value = tx.over; S.over.uniforms.ov.value = over;
    S.begin(); for (let i = 0; i < n; i++) { const q = t + ((i + .5) / n - .5) * open, c = cam(q), k = cam3(c), z = zoom(q), o = off(q), j = jitter(i, n); k.near = .05 * Math.max(1, d / 4); k.far = d + 12; k.updateProjectionMatrix(); k.projectionMatrix.premultiply(M4.set(z, 0, 0, 2 * o[0] / W, 0, z, 0, -2 * o[1] / H, 0, 0, 1, 0, 0, 0, 0, 1)); A.set(q); S.shot(k, focus ? focus(A) : A.focus(1.35), { jit: [j[0], j[1]], shadow: i === 0 }); S.expose(1 / n); }
    U.rimA.value = U.ink.value = 0; const o = S.end(); if (target) { if (edge) halo(o.texture, target, ...edge); copy(o.texture, target, { alpha: true }); } return o;
  }
}
// ---- TẬP: one stride, burst open on the stroke and held in the air ---------------------
let RUN; const RT = T(27, 2), stride = t => { const u = t - RT; return u < 0 ? .08 + u * 2 : .08 + .25 * (1 - Math.exp(-u / .045)) + .07 * u / BEAT; };
export const runner = () => RUN ||= new Part({ mallet: true, handL: 'fist', handR: 'grip' }, RT - .03, RT + BEAT + .05, t => { const P = run(stride(t), { lean: 1.2, amp: 1.12, arms: 1.25 }); P.neck[0] -= 12; P.head[0] -= 15; P.head[2] += 5; P.handL = 'fist'; P.handR = 'grip'; return P; }, { hair: 5.2, floor: false, sim: { pre: 1.1, wind: t => [-.4 + .7 * fbm1(t * 5), .5 + .6 * fbm1(t * 4 + 9), -5.4 + 1.2 * fbm1(t * 6 + 3)] } });
export function sprint(t, target, page) {
  const u = t - RT, cam = q => { const v = q - RT, a = lerp(-50, -58, clamp(v / BEAT)) * Math.PI / 180, d = 2.35; return CL.camera(V(Math.sin(a) * d, .62, Math.cos(a) * d), V(.0, .86, .0), 43, .10); };
  return runner().draw(t, target, { cam, L: V(-.55, .62, .42), face: { smile: 1, mouth: .85, open: 1.06, brow: .05, browIn: -.35, blush: .7, gx: .15 }, tag: 'sprint', rim: '#ffd9a0', n: u < .1 ? 8 : 4, zoom: q => page.zoom(q), off: q => { const o = page.off(q), v = q - RT; return [o[0] - 610 + 330 * (v - .19), o[1] + 12]; }, edge: [9, [1, .965, .886]] });
}
// ---- NGÔN NGỮ ANH: ink on paper, two languages in one breath --------------------------
let TALK, BUF8, TOB, TC; const P0 = T(11, 4) - .02, say = t => Math.abs(Math.sin(Math.PI * 2 * (t - T(12)) / BEAT));
const talker = () => TALK ||= new Part({ body: false }, P0 - .05, T(12, 4) + .06, t => { const s = Math.sin(TAU * (t - T(12)) / BEAT); return { root: [0, .901, 0], pel: [-6, 0, 0], spine: [-10, 2, 2], clL: [4, 4], clR: [2, 0], neck: [6, -3 + 1.5 * s, 2], head: [8, -6 + 3.5 * s, 5 + 2.5 * Math.sin(TAU * (t - T(12)) / BEAT / 2)] }; }, { hair: 1.5, floor: false, sim: { pre: 1.1, wind: t => [1.2 + .8 * fbm1(t * 3), .6 + .6 * fbm1(t * 4 + 9), -3.4 + 1.2 * fbm1(t * 5 + 3)] } });
// her head as a transparent drawing, W x H, for the printed page
export function speaking(t) {
  const a = -38 * Math.PI / 180, d = 1.5, cam = () => CL.camera(V(Math.sin(a) * d, 1.50, Math.cos(a) * d), V(-.01, 1.475, .0), 14.6, -.03), o = talker().draw(t, null, { cam, L: V(-.30, .62, .74), pal: INK, hi: '#ffffff', hi2: '#ffffff', tint: { ...FA.INKT, iris: FA.TINT.iris, ring: FA.TINT.ring, pupil: FA.TINT.pupil, gold: FA.TINT.gold, glow: FA.TINT.glow }, tag: 'talk', ink: 10, rimK: 0, over: 0, lw: 2.2, n: 3, open: 0, grade: [1, .1, 0], face: { smile: 1, mouth: .22 + .70 * say(t), open: 1.05, brow: .45, browIn: .1, blush: 0, gx: .35, gy: .05 }, focus: () => [0, 1.42, 0, .45] });
  TOB ||= mat(`uniform sampler2D t;void main(){vec4 c=texture2D(t,vec2(vUv.x,1.-vUv.y));gl_FragColor=vec4(c.rgb/max(c.a,1e-4),c.a);}`, { t: null }); BUF8 ||= rt(W, H, { type: THREE.UnsignedByteType }); pass(set(TOB, { t: o.texture }), BUF8, true);
  TC ||= (() => { const c = document.createElement('canvas'); c.width = W; c.height = H; const x = c.getContext('2d'); return { c, x, d: x.createImageData(W, H) }; })(); G.r.readRenderTargetPixels(BUF8, 0, 0, W, H, new Uint8Array(TC.d.data.buffer)); TC.x.putImageData(TC.d, 0, 0); return TC.c;
}
// ---- on the letter T: it lifts her out of the clouds, she hops with the drum, and waves to the birds ----
const Q0 = T(25), HOP = T(26), YAW = -62, arms = (l, cl, r, cr) => [l, cl, r, cr], stand = (drop, lean, up, a) => act([0, 0, 0], drop, [0, lean, -2], [-4, -3 - lean * .4, 4], [-7, -6 - up * .4, 0], [-15, -7 - up * .6, 3], ...a);
const low = arms([6, 22, 14, 30, 0, 4, -8], [1, 0], [2, 24, 14, 32, 0, 4, -8], [0, 0]), wide = arms([-6, 74, 4, 20, 0, -18, 0], [10, 0], [-6, 78, 4, 18, 0, -18, 0], [10, 0]), back = arms([-38, 26, 6, 34, 0, 0, 0], [-2, -10], [-44, 26, 6, 40, 0, 0, 0], [-2, -12]), up = arms([-14, 44, 10, 26, 0, 10, 0], [4, -6], [158, 26, 0, 8, 0, 0, 0], [30, 8]), hi = arms([16, 34, 46, 88, 0, 0, 0], [4, 2], [152, 30, 0, 18, 0, 0, 0], [26, 6]);
const STANDQ = poseTrack([[Q0 - .4, stand(.10, 6, 0, low)], [Q0 + .06, stand(.13, 9, -4, low)], [Q0 + .20, stand(.0, -4, 8, wide)], [Q0 + .34, stand(.11, 8, 0, wide)], [Q0 + .58, stand(.006, 0, 6, low)], [HOP - .42, stand(.006, -1, 10, low)], [HOP - .08, stand(.10, 12, 0, back)], [HOP + .07, stand(.0, -5, 14, up)], [HOP + .24, stand(.055, 3, 10, up)], [HOP + .42, stand(.004, -2, 12, hi)], [T(27), stand(.004, -2, 12, hi)]]);
function onLetter(t) {
  const P = STANDQ(t); for (const k in P) if (Array.isArray(P[k])) P[k] = P[k].slice(); const a = YAW, w = smooth(inv(HOP + .2, HOP + .36, t)) * Math.sin(Math.PI * (t - HOP) / BEAT + Math.PI / 2); P.armR[1] += 30 * w; P.armR[3] += 14 * (1 - Math.abs(w)); P.spine[2] += 3 * w; P.head[2] -= 3 * w; P.pel[0] += a;
  const c = Math.cos(a * Math.PI / 180), s = Math.sin(a * Math.PI / 180), f = (x, z) => ({ x: x * c + z * s, z: -x * s + z * c }), air = Math.sin(Math.PI * clamp((t - HOP) / .22)), fly = Math.sin(Math.PI * clamp((t - Q0 - .12) / .20)), h = 30 * air + 24 * fly; return plant(P, { L: { ...f(.085, .02), yaw: a + 10, h, y: .13 * air + .05 * fly }, R: { ...f(-.085, -.01), yaw: a - 9, h: h * .9, y: .13 * air + .05 * fly } }, P.look);
}
let WAVE; export const QM = 17; // world units per metre up there
const waver = () => WAVE ||= new Part({ handL: 'rest', handR: 'open' }, Q0 - .05, 39.02, onLetter, { hair: 3.0, air: 1.15, front: .7, sim: { pre: 1.1, wind: t => { const r = smooth(inv(Q0, Q0 + .05, t)) * (1 - smooth(inv(Q0 + .14, Q0 + .2, t))), f = Math.exp(-(((t - Q0 - .25) / .07) ** 2)) + .7 * Math.exp(-(((t - HOP - .13) / .07) ** 2)), g = 1 + .3 * Math.sin(t * 6.2) + .35 * fbm1(t * 2 + 4); return [4.2 * g, .5 - 7 * r + 7 * f + .6 * fbm1(t * 3), -1.4 * g]; } } });
// cam(t): the camera of the sunrise, in world units; foot(t): where she stands. She looks away from us, so her space is the world turned half round
export function wave(t, target, cam, foot) {
  const turn = v => V(-v.x, v.y, -v.z), loc = q => { const c = cam(q), a = foot(q); return { ...c, pos: V((a.x - c.pos.x) / QM, (c.pos.y - a.y) / QM, (a.z - c.pos.z) / QM), x: turn(c.x), y: turn(c.y), z: turn(c.z) }; };
  waver().draw(t, target, { cam: loc, L: V(.50, .60, -.55), face: { smile: 1, mouth: .6, open: 1, brow: .4, gx: 0, gy: .2 }, N: 256, tag: 'wave', rim: '#fff0c4', rimA: .9, n: 6, lw: 1.25, grade: [.9, .0, .45], gradeC: [1.0, .84, .90] });
}
