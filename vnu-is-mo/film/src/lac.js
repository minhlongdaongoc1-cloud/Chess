// The Lạc bird from the Đông Sơn drums, alive: engraved gold, long bill, trailing crest, fanned tail.
import { lerp, clamp, TAU, rgba } from './core.js';
import { curvePath, polyPath, clip, lin, ink, sample } from './draw.js';
const GOLD = '#F8B040', LIT = '#FFE3A0', DK = '#8A4508';
function wing(ctx, f, far, c0, c1, line) {                       // f: +1 up-stroke … -1 down-stroke
  const up = f, tip = [-.34 - .22 * (1 - Math.abs(up)), -1.02 * up], lead = [.20 + .05 * up, -.46 * up - .05], tr = [[-.42, -.80 * up], [-.40, -.60 * up], [-.36, -.40 * up], [-.30, -.20 * up]];
  const p = new Path2D(); p.moveTo(.16, -.03); p.quadraticCurveTo(lead[0], lead[1], tip[0], tip[1]);
  let a = tip; for (const q of tr) { p.quadraticCurveTo((a[0] + q[0]) / 2 + .05, (a[1] + q[1]) / 2 + .07 * Math.sign(up || 1), q[0], q[1]); a = q; } p.lineTo(-.20, 0); p.closePath();
  ctx.fillStyle = lin(ctx, 0, 0, tip[0], tip[1], [[0, c0], [1, c1]]); ctx.fill(p);
  clip(ctx, p, () => { ctx.strokeStyle = line; ctx.lineWidth = .016; for (let i = 0; i < 7; i++) { const u = i / 6; ctx.beginPath(); ctx.moveTo(lerp(.12, -.16, u), 0); ctx.quadraticCurveTo(lerp(lead[0] * .8, -.22, u), lerp(lead[1], -.24 * up, u), lerp(tip[0] + .05, -.36, u), lerp(tip[1], tr[2][1], u)); ctx.stroke(); }
    ctx.lineWidth = .02; ctx.beginPath(); ctx.moveTo(.2, -.17 * up); ctx.quadraticCurveTo(-.05, -.24 * up, -.4, -.22 * up); ctx.stroke(); });
  ctx.lineWidth = .012; ctx.strokeStyle = line; ctx.stroke(p);
}
export function lac(ctx, x, y, s, rot, flap, { flip = 1, a = 1, dark = 0 } = {}) {
  const f = Math.sin(flap), ff = Math.sin(flap - .35), G = GOLD, D = DK, sway = .05 * Math.cos(flap);
  ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s * flip, s); ctx.globalAlpha *= a; ctx.lineJoin = 'round'; ctx.translate(0, .05 * f);
  wing(ctx, ff * .92 + .06, true, '#B5650F', '#D98A22', D);
  // tail
  const tail = new Path2D(); tail.moveTo(-.22, -.05); tail.quadraticCurveTo(-.6, -.12 + sway, -1.22, -.16 + sway * 2); tail.lineTo(-1.12, -.02 + sway * 2); tail.lineTo(-1.24, .06 + sway * 2); tail.lineTo(-1.08, .14 + sway * 2); tail.quadraticCurveTo(-.6, .12 + sway, -.22, .07); tail.closePath();
  ctx.fillStyle = lin(ctx, -.2, 0, -1.2, 0, [[0, G], [1, LIT]]); ctx.fill(tail); clip(ctx, tail, () => { ctx.strokeStyle = D; ctx.lineWidth = .015; for (const o of [-.07, -.01, .05]) { ctx.beginPath(); ctx.moveTo(-.2, o * .5); ctx.quadraticCurveTo(-.6, o + sway, -1.25, o * 1.5 + sway * 2); ctx.stroke(); } ctx.lineWidth = .02; for (const u of [-.52, -.80]) { ctx.beginPath(); ctx.moveTo(u, -.3); ctx.lineTo(u - .03, .3); ctx.stroke(); } }); ctx.lineWidth = .012; ctx.strokeStyle = D; ctx.stroke(tail);
  // crest ribbons
  for (const [k, w] of [[0, .055], [1, .04]]) ink(ctx, [[.52, -.05], [.38, -.16 - .03 * k], [.12, -.20 - .05 * k + sway], [-.20 - .12 * k, -.15 - .10 * k + sway * 2]], w, k ? '#E79A2B' : G, { n: 18, prof: u => (1 - u) ** .6 });
  // body, neck, head, bill
  const body = curvePath([[.62, -.015], [.52, -.07], [.40, -.055], [.26, -.085], [.02, -.10], [-.26, -.05], [-.26, .07], [.02, .115], [.26, .07], [.42, .04], [.54, .045]], true);
  ctx.fillStyle = lin(ctx, 0, -.1, 0, .12, [[0, LIT], [.45, G], [1, '#C9741A']]); ctx.fill(body); ctx.lineWidth = .013; ctx.strokeStyle = D; ctx.stroke(body);
  ctx.beginPath(); ctx.moveTo(.58, -.05); ctx.quadraticCurveTo(.86, -.05, 1.18, .05); ctx.quadraticCurveTo(.86, .035, .56, .035); ctx.closePath(); ctx.fillStyle = G; ctx.fill(); ctx.stroke(); ctx.beginPath(); ctx.moveTo(.60, -.004); ctx.quadraticCurveTo(.86, -.004, 1.15, .046); ctx.lineWidth = .008; ctx.stroke();
  ctx.beginPath(); ctx.arc(.525, -.018, .026, 0, TAU); ctx.fillStyle = '#FFF6DC'; ctx.fill(); ctx.lineWidth = .012; ctx.stroke(); ctx.beginPath(); ctx.arc(.53, -.018, .010, 0, TAU); ctx.fillStyle = D; ctx.fill();
  ctx.lineWidth = .010; for (let i = 0; i < 6; i++) { ctx.beginPath(); ctx.arc(-.12 + i * .075, .012, .022, 0, TAU); ctx.stroke(); }
  wing(ctx, f, false, G, LIT, D);
  ctx.restore();
}
