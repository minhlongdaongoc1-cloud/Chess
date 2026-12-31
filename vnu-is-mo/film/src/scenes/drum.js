// S4 (bars 9-10): the skin she struck turns to bronze. The school's name is beaten up through the metal, one syllable a beat.
import { T, W, H, BEAT, TAU, clamp, lerp, inv, E, seg, spring, hit, keys, smooth, smoother, rng, fbm1, noise1, amp, C, rgba, shake } from '../core.js';
import { THREE, G, layer, blit, clear } from '../gl.js';
import { camera } from '../clouds.js'; import { cam3 } from '../world.js'; import * as DR from '../drum.js'; import { particles, NP } from '../parts.js';
import { focusLines, rad } from '../draw.js';
const V = (x, y, z) => new THREE.Vector3(x, y, z), B0 = T(9), GATE = T(10, 3); let PS, sp, W1, W2, W3, W4;
export async function init() {
  DR.init(); W1 = DR.press('d1', [['TRƯỜNG', 2300, 900]]); W2 = DR.press('d2', [['QUỐC', 2200, 1010]]); W3 = DR.press('d3', [['TẾ', 1560, 1130]]); W4 = DR.press('d4', [['TRƯỜNG', 1900, 545], ['QUỐC TẾ', 1900, 985], ['ĐẠI HỌC QUỐC GIA HÀ NỘI', 1830, 1190, 'black', 3]]);
  PS = particles(); const r = rng(4242); sp = Array.from({ length: NP }, (_, i) => ({ a: r() * TAU, v: .25 + 2.4 * r() ** 2, z: r() ** 1.6, b: i % 4, s: r(), k: r(), w: r() * TAU }));
}
//            distance azim  elev  roll   tx    ty   fov
const CAM = [[2.33, 0, 0, 0, 0, .0, 46], [1.42, -.62, -.50, .16, .02, -.06, 52], [1.18, .58, .40, -.20, -.02, .02, 54], [2.16, .10, -.16, .0, 0, -.02, 46]];
const DRIFT = [[-.42, .02, .02, -.05, 0, 0, 0], [-.10, .16, .05, .06, 0, 0, 0], [-.16, -.18, -.04, -.05, 0, 0, 0], [-.20, -.16, .10, 0, 0, .01, 0]];
function cam(t) {
  const at = k => (d => CAM[k].map((v, i) => v + DRIFT[k][i] * d)); const k = clamp(Math.floor((t - B0) / BEAT), 0, 3), dt = (t - B0 - k * BEAT) / BEAT, now = at(k)(k === 3 ? Math.min(dt, 5) * .55 : dt), u = E.outExpo(clamp(dt / .55)); let c = now;
  if (k > 0) { const prev = at(k - 1)(1); c = now.map((v, i) => lerp(prev[i], v, u)); }
  const g = E.inQuart(inv(GATE - .02, T(11), t)), d = lerp(c[0], .10, g), sh = shake(t, B0 + k * BEAT, .035, .10, 15); const az = c[1] * (1 - g), el = c[2] * (1 - g);
  return camera(V(d * Math.sin(az) * Math.cos(el) + sh[0], d * Math.sin(el) + c[5] + sh[1], d * Math.cos(az) * Math.cos(el)), V(c[4], c[5] * (1 - g), 0), lerp(c[6], 70, g), c[3]);
}
const beats = t => { let s = 0; for (let k = 0; k < 8; k++) s += spring(t - B0 - k * BEAT, 3.4, .52); return s; };
export function draw(t, target) {
  const c = cam(t), dt = t - B0, k = clamp(Math.floor(dt / BEAT), 0, 3), n = beats(t), g = inv(GATE, T(11), t);
  const l = layer('drumbg'), x = l.ctx; x.fillStyle = rad(x, W / 2, H / 2, 80, 1150, [[0, '#5a2408'], [.45, '#1b1430'], [1, '#050b1c']]); x.fillRect(0, 0, W, H);
  x.save(); x.translate(W / 2, H / 2); x.rotate(-t * .16); x.translate(-W / 2, -H / 2); focusLines(x, W / 2, H / 2, 420, 1600, 90, rgba('#F8B040', .50), 5 + k, { jitter: .3, width: .010 }); focusLines(x, W / 2, H / 2, 520, 1600, 60, rgba('#FFE9B0', .55), 15 + k, { jitter: .3, width: .005 }); x.restore();
  if (g > 0) { const e = E.outCubic(g); x.globalCompositeOperation = 'lighter'; x.fillStyle = rad(x, W / 2, H / 2, 0, lerp(200, 1500, e), [[0, rgba('#ffffff', 1)], [.4, rgba('#ffe9b8', .95 * e)], [1, rgba('#f8b040', 0)]]); x.fillRect(0, 0, W, H); x.globalCompositeOperation = 'source-over'; }
  blit(l, target);
  const pr = k < 3 ? spring(t - B0 - k * BEAT, 4.2, .40) : spring(t - B0 - 3 * BEAT, 3.4, .42), tex = [W1, W2, W3, W4][k], st = [14, 40, 48, 96, 18, 76, 20, 160, 18, 118, 1, 220];
  const rot = st.map((q, i) => (i === 10 ? -.115 + .5 * 0 + n * .012 + dt * .010 : (i % 2 ? -1 : 1) * n * (i < 2 ? 1 / 14 : i === 3 || i === 8 ? 1 / 18 : i === 5 ? 1 / 20 : .02)));
  const la = -t * 2.6; const pulse = hit(t, B0 + Math.floor(dt / BEAT) * BEAT, .16), hot = 1.35 * E.outCubic(clamp((dt % BEAT) / (BEAT * .92)));
  DR.drawDrum(c, { time: t, rot, Ld: [Math.cos(la) * .8, Math.sin(la) * .8 + .25, .85], X: tex, lift: Math.min(1.25, pr), box: [-1.15, -.575, 2.3, 1.15], glow: .16 + .42 * pulse, hot, open: 1.45 * E.inOutCubic(inv(GATE, T(11) - .04, t)) }, target);
  // sparks
  const { pos, col, sz } = PS; for (let i = 0; i < NP; i++) {
    const p = sp[i], b = B0 + p.b * BEAT, u = t - b, j = i * 3, q = i * 4; if (u < 0) { sz[i] = 0; col[q + 3] = 0; continue; }
    const e = 1 - Math.exp(-u * 3.2), R = .06 + p.v * e + .05 * u, sw = p.a + .5 * u * (1 - p.k) + (1 - e) * .8; let X = Math.cos(sw) * R, Y = Math.sin(sw) * R - .05 * u * u * p.k, Z = .03 + 1.5 * p.z * e + .06 * Math.sin(t * 2 + p.w);
    if (g > 0) { const s = E.inCubic(clamp(g * 1.25 - p.k * .25)); X = lerp(X, X * .12, s); Y = lerp(Y, Y * .20, s); Z = lerp(Z, -1.6 - p.k * 2, s); }
    pos[j] = X; pos[j + 1] = Y; pos[j + 2] = Z; const f = .55 + .45 * Math.sin(t * 16 * (.4 + p.k) + p.w); sz[i] = (.008 + .026 * p.s ** 6); col[q] = 1; col[q + 1] = lerp(.62, .92, p.k); col[q + 2] = lerp(.18, .70, p.k * p.k); col[q + 3] = f * lerp(.16, .85, smooth(u * 5)) * (k > 0 && dt - k * BEAT < .3 ? .7 : 1);
  }
  PS.draw(cam3(c), target);
  const fl = dt < .10 ? 1 - dt / .10 : 0, wh = E.inQuad(inv(T(11) - .20, T(11) - .01, t));
  return { bloom: .42 + .25 * pulse, th: .93, ca: .1 + .8 * pulse, zb: .10 * hit(t, B0 + k * BEAT, .06) + .16 * E.inCubic(inv(GATE + .3, T(11), t)), vig: .22, flash: wh > 0 ? [1, 1, 1, wh] : [1, .96, .82, fl], con: 1.03 };
}
