// The cut: thirty bars, twelve scenes, one circle that never closes.
import { T, W, H, clamp, lerp, inv, smooth, E, hit, rgba } from './core.js';
import { layer, blit } from './gl.js'; import { foliage } from './wipes.js'; import { roll } from './ui.js'; import * as Ty from './type.js';
let solo; const S = {}, busy = {};
// scene -> [first, last] second in which it may be on screen (a little early, so it is ready)
const ON = { eye: [0, 6], flight: [2.2, 9.05], run: [8.95, 12.02], drum: [11.98, 15.02], manga: [14.98, 17.65], swarm: [17.6, 24.02], lake: [23.98, 30.8], smile: [30.55, 31.64], open: [31.55, 36.2], sunrise: [35.5, 39.02], motto: [38.98, 41.66], lockup: [41.6, 45.1] };
const FOL = T(7), HAIR = .15, SHUT = T(28, 4) + .02;
const load = n => busy[n] ||= (async () => { const m = await import(`./scenes/${n}.js`); await m.init?.(new URLSearchParams()); S[n] = m; })();
export async function init(q) { const n = q.get('solo'); if (n) { solo = await import(`./scenes/${n}.js`); await solo.init?.(q); } }
export async function prepare(t) { if (!solo) for (const n in ON) if (t >= ON[n][0] && t <= ON[n][1]) await load(n); }
export const blur = t => (solo ? solo.blur?.(t) : t > T(7) + .01 && t < T(9) ? S.run.blur(t) : 1) || 1;
const over = (name, rt, fn) => { const l = layer(name); fn(l.ctx); blit(l, rt); };
export function draw(t, rt) {
  if (solo) return solo.draw(t, rt); let p;
  if (t < T(5)) { // S1 over S2: the pupil is a hole into the next scene
    const f = t > T(3) - .06 ? S.flight.draw(t, rt) : { vig: .16 }, k = smooth(inv(5.3, 5.8, t)), r = S.eye.draw(t, rt); blit(r.l, rt);
    if (t < 1.75) over('cap', rt, x => { roll(x, t, [['HÀ NỘI, 06:00', .10, 1.22]], 'black', 72, 116, H - 66, { fill: '#ffffff', stroke: 'rgba(7,20,39,.55)', lw: 13, track: 3 }); const w = E.outExpo(clamp((t - .10) / .6)) * (1 - E.inCubic(clamp((t - 1.22) / .24))); x.fillStyle = 'rgba(7,20,39,.45)'; x.fillRect(114, H - 40, 550 * w, 12); x.fillStyle = '#F8B040'; x.fillRect(116, H - 38, 546 * w, 8); });
    return { ...f, bloom: .42, th: .965, ca: lerp(.05, f.ca || .05, k), zb: lerp(0, f.zb || 0, k) + .10 * smooth(inv(5.0, 5.8, t)) * (1 - smooth(inv(5.9, 6, t))), flash: k > 0 && f.flash ? f.flash : [1, 1, 1, 0] };
  }
  if (t < T(7)) p = S.flight.draw(t, rt); else if (t < T(9)) p = S.run.draw(t, rt);
  if (Math.abs(t - FOL) < .45) over('leaves', rt, x => foliage(x, t, FOL, .45));
  if (p) return p;
  if (t < T(11)) return S.drum.draw(t, rt);
  if (t < S.manga?.LIFT || (t < T(12, 4) && S.manga)) return S.manga.draw(t, rt);
  if (t < T(17)) return S.swarm.draw(t, rt);
  if (t < T(21, 3)) { p = S.lake.draw(t, rt); const u = inv(T(21, 3) - HAIR, T(21, 3), t); if (u > 0) over('whip', rt, x => S.smile.whip(x, t, u - 1)); return p; }
  if (t < T(22) + .12) return S.smile.draw(t, rt);
  if (t < T(25) + .05) return S.open.draw(t, rt);
  if (t < T(27)) return S.sunrise.draw(t, rt);
  if (t < SHUT) return S.motto.draw(t, rt);
  return S.lockup.draw(t, rt);
}
