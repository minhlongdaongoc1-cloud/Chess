// Trống trường: the red barrel drum whose first strokes open a Vietnamese school year.
import { TAU, lerp, clamp, rgba } from './core.js';
import { curvePath, polyPath, clip, lin, ink } from './draw.js';
import { cel } from './heroine.js';
// side view, struck face at x = 0 looking left; R = face radius; hitK bends the skin inwards
export function schoolDrum(ctx, R, t, { hitK = 0, bw = false } = {}) {
  const L = R * 2.25, red = bw ? '#ffffff' : '#d8402c', redS = bw ? '#0a0a0c' : '#8f1d2a', ln = bw ? '#0a0a0c' : '#3a1220', gold = bw ? '#ffffff' : '#F8B040', skin = bw ? '#ffffff' : '#ffeec9', skinS = bw ? '#0a0a0c' : '#e0b98a', wood = bw ? '#0a0a0c' : '#6b3a22', woodS = bw ? '#0a0a0c' : '#40200f', rx = R * .30, w = R * .022;
  for (const [x, k] of [[L * .84, 0], [L * .20, 1]]) { cel(ctx, polyPath([[x - 14 * R / 200, -R * .4], [x + 14 * R / 200, -R * .4], [x + (k ? -8 : 60) * R / 200, R * 4.1], [x + (k ? -44 : 24) * R / 200, R * 4.1]]), wood, woodS, 6, 0, ln, w); }
  cel(ctx, polyPath([[-R * .1, R * 1.42], [L + R * .1, R * 1.42], [L + R * .1, R * 1.56], [-R * .1, R * 1.56]]), wood, woodS, 0, -5, ln, w);
  const body = new Path2D(); body.moveTo(0, -R); body.bezierCurveTo(L * .25, -R * 1.28, L * .75, -R * 1.28, L, -R); body.ellipse(L, 0, rx, R, 0, -Math.PI / 2, Math.PI / 2); body.bezierCurveTo(L * .75, R * 1.28, L * .25, R * 1.28, 0, R); body.closePath();
  cel(ctx, body, red, redS, 0, -R * .42, ln, w * 1.2);
  clip(ctx, body, () => { ctx.strokeStyle = bw ? '#0a0a0c' : rgba('#5a0f1c', .55); ctx.lineWidth = w; for (let i = -3; i <= 3; i++) { ctx.beginPath(); ctx.moveTo(0, i * R / 3.6); ctx.quadraticCurveTo(L / 2, i * R / 2.75, L, i * R / 3.6); ctx.stroke(); }
    ctx.fillStyle = bw ? '#0a0a0c' : gold; for (const x of [L * .10, L * .90]) { ctx.beginPath(); ctx.ellipse(x, 0, rx, R * 1.12, 0, -Math.PI / 2, Math.PI / 2); ctx.ellipse(x + R * .08, 0, rx, R * 1.12, 0, Math.PI / 2, -Math.PI / 2, true); ctx.fill(); }
    if (!bw) { ctx.fillStyle = rgba('#ffd9b0', .38); ctx.fill(polyPath([[L * .1, -R * .98], [L * .9, -R * .98], [L * .84, -R * .80], [L * .16, -R * .80]])); } });
  const f = new Path2D(); f.ellipse(0, 0, rx, R, 0, 0, TAU); cel(ctx, f, skin, skinS, -8, -8, ln, w * 1.2);
  clip(ctx, f, () => { ctx.strokeStyle = bw ? '#0a0a0c' : rgba('#a86a3c', .75); ctx.lineWidth = w; for (const k of [.88, .34]) { ctx.beginPath(); ctx.ellipse(0, 0, rx * k, R * k, 0, 0, TAU); ctx.stroke(); }
    if (hitK > 0) for (let i = 1; i < 6; i++) { ctx.globalAlpha = hitK; ctx.beginPath(); ctx.ellipse(-rx * .1, -R * .1, rx * (.15 * i + .1 * (1 - hitK)), R * (.15 * i + .1 * (1 - hitK)), 0, 0, TAU); ctx.stroke(); } ctx.globalAlpha = 1; });
  ctx.fillStyle = gold; ctx.strokeStyle = ln; ctx.lineWidth = w * .6; for (let i = 0; i < 26; i++) { const a = i / 26 * TAU, x = Math.cos(a) * rx * 1.02 + R * .035, y = Math.sin(a) * R * 1.0; if (Math.cos(a) > .25) continue; ctx.beginPath(); ctx.arc(x, y, R * .028, 0, TAU); ctx.fill(); ctx.stroke(); }
}
