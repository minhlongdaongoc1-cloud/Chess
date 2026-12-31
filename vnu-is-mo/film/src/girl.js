// Her face, close. A 2.5D head: every feature sits on an ellipsoid and slides round it as she turns to us.
import { lerp, clamp, TAU, rgba, smooth, noise1, E, inv } from './core.js';
import { curvePath, polyPath, ribbon, ink, clip, lin, rad, sample } from './draw.js';
import { iris, ringPath, ell } from './scenes/eye.js';
export const WARM = { skin: '#ffe7d8', skinS: '#f4b4a4', skinD: '#dd8d86', line: '#8f3f48', hair: '#232a5c', hairS: '#141838', hairL: '#8f86dd', hairM: '#3f4a92', lash: '#12142f', rib: '#F8B040', ribS: '#c9701f', cloth: '#fff6ea', clothS: '#d9b0cc', clothD: '#a97cb0', ink: '#1a1840', rim: '#fff0c4' };
const AX = 218, BZ = 205;                                            // half width, half depth of the head
export const slide = (X, th) => { const s = clamp(X / AX, -1, 1), a = Math.asin(s) + th; return { x: AX * Math.sin(a) * .99, k: Math.max(.05, Math.cos(a) / Math.max(.3, Math.cos(Math.asin(s)))) }; };
// one eye. s: -1 = viewer's left (outer corner left), +1 = viewer's right. o: 0 closed in a smile .. 1 open
export function eyeFront(ctx, cx, cy, w, h, s, o, t, P, { punch = false, lx = 0 } = {}) {
  const at = ([x, y]) => [cx - s * -1 * x * w, cy + y * h], mixY = (a, b) => a.map((p, i) => [lerp(b[i][0], p[0], o), lerp(b[i][1], p[1], o)]);   // unit space: x -1 = outer … handled by sign
  const S = s < 0 ? 1 : -1, m = p => [cx + S * p[0] * w, cy + p[1] * h], UPo = [[-1.06, .10], [-.92, -.40], [-.48, -.84], [.06, -.95], [.58, -.72], [.90, -.28], [1.02, .10]], UPc = [[-1.04, .34], [-.80, .02], [-.42, -.18], [.02, -.22], [.46, -.12], [.78, .10], [.98, .34]], LOo = [[1.02, .10], [.80, .46], [.36, .72], [-.16, .78], [-.62, .64], [-.92, .40], [-1.04, .12]], LOc = [[.98, .34], [.76, .20], [.46, .02], [.02, -.08], [-.42, -.04], [-.80, .14], [-1.04, .34]];
  const up = mixY(UPo, UPc).map(m), lo = mixY(LOo, LOc).map(m);
  if (o > .06) {
    const eye = curvePath([...up, ...lo.slice(1, -1)], true, .5); ctx.fillStyle = '#ffffff'; ctx.fill(eye);
    clip(ctx, eye, () => {
      ctx.fillStyle = '#cfc6e2'; ctx.fill(curvePath([...up, m([.9, .02]), m([.3, -.34]), m([-.4, -.30]), m([-.9, .2])], true, .4));
      const k = w * .70 / 298, ky = h * 1.12 / 350; ctx.save(); ctx.translate(cx + lx * w, cy + .02 * h); ctx.scale(k, ky); const fo = (i, a) => ell(a, 298, 350), fi = (i, a) => ell(a, 128, 156); iris(ctx, 0, 0, fo, fi, t, .0, 0);
      ctx.fillStyle = '#050b1e'; ctx.fill(ringPath(0, 0, fi)); ctx.fillStyle = rgba('#050b22', .30); ctx.fillRect(-460, -460, 920, 330); ctx.restore();
      if (punch) { ctx.save(); ctx.globalCompositeOperation = 'destination-out'; ctx.translate(cx + lx * w, cy + .02 * h); ctx.scale(k, ky); ctx.fill(ringPath(0, 0, fi)); ctx.restore(); }
      const q = punch === true ? 0 : 1; ctx.save(); ctx.translate(cx + lx * w, cy + .02 * h); ctx.scale(k, ky); ctx.fillStyle = '#ffffff'; ctx.beginPath(); ctx.ellipse(-104, -150, 92, 100, -.2, 0, TAU); ctx.fill(); ctx.beginPath(); ctx.ellipse(128, 176, 46, 40, -.5, 0, TAU); ctx.fill(); ctx.beginPath(); ctx.arc(60, 236, 17, 0, TAU); ctx.fill(); ctx.restore();
    });
    ink(ctx, lo.slice(1, -1), 5 + 2 * o, P.line, { n: 24, prof: u => .25 + .75 * Math.sin(Math.PI * u) });
  }
  // upper lash line: one confident brush stroke, heaviest at the outer third
  const T0 = h * lerp(.26, .20, o); ink(ctx, up, T0, P.lash, { n: 44, prof: u => { const v = S > 0 ? u : u; return .22 + .78 * Math.sin(Math.PI * clamp(.10 + v * .86)) ** .7 * (1.18 - .5 * v); } });
  const sp = (x, y, dx, dy, wd) => { const a = m([x, y]), b = m([x + dx * .55, y + dy * .35]), c = m([x + dx, y + dy]); ink(ctx, [a, b, c], wd * h, P.lash, { n: 12, prof: u => (1 - u) ** .8 + .02 }); }, y0 = lerp(.30, .10, o);
  sp(-.98, y0, -.30, -.10 - .16 * o, .17); sp(-.93, y0 - .16 - .16 * o, -.27, -.20 - .10 * o, .15); sp(-.76, y0 - .26 - .34 * o, -.19, -.24, .12); if (o > .5) { sp(-.95, .30, -.14, .10, .07); }
  if (o > .3) { ctx.save(); ctx.globalAlpha *= smooth((o - .3) / .5); ink(ctx, [[-.86, -.66], [-.46, -1.12], [.06, -1.22], [.56, -1.0], [.84, -.66]].map(m), h * .050, P.line, { n: 26 }); ctx.restore(); }
}
const wave = (t, u, ph, a) => Math.sin(t * 6.4 - u * 4.2 + ph) * a * u ** 1.1 + Math.sin(t * 3.7 - u * 2.4 + ph * 1.7) * a * .5 * u;
function lock(ctx, pts, w, P, { back = false, hl = true, prof, seed = 0, lw = 3.4 } = {}) {
  const pr = prof || (u => (.62 + .38 * Math.sin(Math.PI * Math.min(1, u * 1.2 + .12))) * (1 - u ** 2.6)), rb = ribbon(pts, w, pr, 40); ctx.fillStyle = back ? P.hairS : P.hair; ctx.fill(rb.path);
  clip(ctx, rb.path, () => { const at = (i, o) => [rb.mid[i][0] + rb.nm[i][0] * w * o * pr(i / 40), rb.mid[i][1] + rb.nm[i][1] * w * o * pr(i / 40)], run = (a, b, o) => { const q = []; for (let i = a; i <= b; i += 3) q.push(at(Math.min(40, i), o)); return q; }; ctx.fillStyle = P.hairS; ink(ctx, run(2, 40, .30), w * .34, back ? '#0c0f28' : P.hairS, { n: 26 }); ctx.strokeStyle = back ? '#0c0f28' : P.hairS; ctx.lineWidth = 2.4; for (const o of [-.26, .02]) { ctx.beginPath(); run(0, 40, o).forEach(q => ctx.lineTo(...q)); ctx.stroke(); }
    if (hl && !back) for (const [a, b, o, k] of [[9, 21, -.30, .15], [11, 18, -.10, .08], [24, 33, -.24, .08]]) ink(ctx, run(a, b, o), w * k, P.hairL, { n: 18 }); });
  ctx.strokeStyle = P.ink; ctx.lineWidth = lw; ctx.lineJoin = 'round'; ctx.stroke(rb.path); return rb;
}
export function face(ctx, t, P, { th = .15, open = 1, smile = 1, wind = 1, punch = false, tilt = 0 } = {}) {
  const f = (X, th2 = th) => slide(X, th2), sn = Math.sin(th);
  ctx.save(); ctx.rotate(tilt);
  // ---- hair behind, carried off to the left by the morning wind
  for (const [x, y, L, d, w, ph] of [[60, -300, 1250, 240, 210, .2], [-20, -200, 1300, 330, 230, 1.1], [40, -100, 1250, 470, 230, 2.0], [-40, 40, 1150, 560, 200, 2.9], [-60, 150, 1000, 640, 170, 3.7], [-60, -330, 1350, 90, 170, .8]]) { const pts = []; for (let i = 0; i <= 7; i++) { const u = i / 7; pts.push([x - L * u * wind, y + d * u ** 1.3 + wave(t, u, ph, 74) + (1 - wind) * 500 * u]); } lock(ctx, pts, w, P, { back: ph < 1.5 && ph > .5, prof: u => (.8 + .35 * Math.sin(Math.PI * u)) * (1 - u ** 3) }); }
  for (const [x, y, L, d, w, ph] of [[-80, -260, 1100, 30, 34, .5], [-120, 0, 1180, 420, 40, 2.4], [-100, 180, 900, 760, 44, 4.1], [-120, -120, 1240, 250, 30, 5.2], [-40, 220, 760, 760, 36, .9]]) { const pts = []; for (let i = 0; i <= 7; i++) { const u = i / 7; pts.push([x - L * u * wind, y + d * u ** 1.3 + wave(t, u, ph, 120)]); } lock(ctx, pts, w, P, { hl: false, lw: 2.6 }); }
  // right-hand fall behind the cheek
  { const pts = []; for (let i = 0; i <= 6; i++) { const u = i / 6; pts.push([176 + 30 * Math.sin(u * 2.2) - 230 * u ** 2.2 * wind, -200 + 900 * u + wave(t, u, 1.3, 26)]); } lock(ctx, pts, 150, P, { back: true, prof: u => .8 + .4 * Math.sin(Math.PI * u) }); }
  // ribbon flying behind
  { const pts = []; for (let i = 0; i <= 6; i++) { const u = i / 6; pts.push([-150 - 760 * u * wind, -330 - 60 * u + wave(t, u, .4, 90)]); } const rb = ribbon(pts, 74, u => .8 + .3 * u, 30); ctx.strokeStyle = P.ink; ctx.lineWidth = 6; ctx.stroke(rb.path); ctx.fillStyle = P.ribS; ctx.fill(rb.path); clip(ctx, rb.path, () => { ctx.save(); ctx.translate(4, -16); ctx.fillStyle = P.rib; ctx.fill(rb.path); ctx.restore(); }); }
  // ---- neck, collar, shoulders
  ctx.save(); ctx.translate(0, -58);
  const nx = 24 * sn + 6; { const nk = polyPath([[nx - 82, 190], [nx + 84, 190], [nx + 88, 470], [nx - 92, 470]]); ctx.fillStyle = P.skinS; ctx.fill(nk); ctx.fillStyle = P.skinD; ctx.fill(curvePath([[nx - 100, 230], [nx + 100, 230], [nx + 92, 330], [nx + 20, 392], [nx - 60, 362]], true, .4)); ctx.strokeStyle = P.line; ctx.lineWidth = 3.4; ctx.beginPath(); ctx.moveTo(nx - 84, 260); ctx.lineTo(nx - 92, 470); ctx.moveTo(nx + 86, 260); ctx.lineTo(nx + 90, 470); ctx.stroke(); }
  { const sh = curvePath([[nx - 120, 474], [nx - 260, 540], [nx - 430, 620], [nx - 520, 900], [nx + 540, 900], [nx + 440, 610], [nx + 260, 536], [nx + 124, 474]], true, .4); ctx.fillStyle = P.clothS; ctx.fill(sh); clip(ctx, sh, () => { ctx.fillStyle = P.cloth; ctx.fill(curvePath([[nx - 60, 470], [nx + 140, 470], [nx + 300, 560], [nx + 470, 640], [nx + 520, 900], [nx + 60, 900], [nx - 20, 640]], true, .4)); ink(ctx, [[nx + 26, 520], [nx + 10, 640], [nx - 60, 760]], 7, P.clothD, { n: 20 }); }); ctx.strokeStyle = P.ink; ctx.lineWidth = 4.4; ctx.stroke(sh);
    const co = curvePath([[nx - 104, 402], [nx - 40, 446], [nx + 20, 452], [nx + 74, 440], [nx + 108, 398], [nx + 126, 482], [nx + 60, 528], [nx - 30, 530], [nx - 122, 486]], true, .34); ctx.fillStyle = P.clothS; ctx.fill(co); clip(ctx, co, () => { ctx.fillStyle = P.cloth; ctx.fill(curvePath([[nx - 30, 430], [nx + 130, 390], [nx + 140, 500], [nx + 20, 540]], true, .3)); }); ctx.stroke(co); ink(ctx, [[nx + 12, 452], [nx + 20, 492], [nx + 16, 528]], 5, P.clothD, { n: 10 }); ctx.fillStyle = P.rib; ctx.beginPath(); ctx.arc(nx + 18, 490, 9, 0, TAU); ctx.fill(); ctx.lineWidth = 3; ctx.stroke(); }
  ctx.restore();
  // ---- ear on the near side
  { const e = f(-216, th * .6), ex = -206 + 34 * sn; const p = curvePath([[ex + 16, 10], [ex - 18, -6], [ex - 36, 32], [ex - 26, 88], [ex + 2, 122], [ex + 20, 104]], true, .5); ctx.fillStyle = P.skinS; ctx.fill(p); ctx.strokeStyle = P.line; ctx.lineWidth = 3.4; ctx.stroke(p); ink(ctx, [[ex + 6, 26], [ex - 18, 36], [ex - 10, 82]], 4, P.line, { n: 12 }); ctx.fillStyle = P.rib; ctx.beginPath(); ctx.arc(ex - 4, 126, 8, 0, TAU); ctx.fill(); ctx.stroke(); }
  // ---- face plate
  const c = 118 * sn, R = 196 - 14 * sn, fp = curvePath([[-196 + 10 * sn, -160], [-204 + 14 * sn, -20], [-200 + 18 * sn, 78], [-176 + 26 * sn, 172], [-114 + 50 * sn, 246], [-46 + c * .8, 298], [2 + c, 310], [48 + c * .9, 297], [112 + 62 * sn, 242], [166 + 34 * sn, 166], [R - 6, 84], [R - 16 * sn, 20], [R + 6, -60], [R, -160], [100, -300], [-100, -300]], true, .46);
  ctx.fillStyle = P.skin; ctx.fill(fp);
  clip(ctx, fp, () => {
    ctx.fillStyle = P.skinS; ctx.fill(curvePath([[-240, -330], [260, -330], [240, -40], [176, -74], [120, -18], [60, -62], [4, -6], [-70, -66], [-120, 4], [-168, -40], [-240, 40]], true, .4));      // shadow of the fringe
    ctx.fill(curvePath([[-240, 20], [-178 + 20 * sn, 40], [-170 + 20 * sn, 130], [-122 + 40 * sn, 218], [-32 + c * .8, 290], [-10 + c, 340], [-240, 340]], true, .5));                                     // side plane, away from the sun
    ctx.strokeStyle = rgba(P.rim, .95); ctx.lineWidth = 15; ctx.stroke(curvePath([[R + 6, -60], [R - 16 * sn, 20], [R - 6, 84], [166 + 34 * sn, 166], [112 + 62 * sn, 242], [48 + c * .9, 297]], false, .46));
    for (const X of [-122, 128]) { const q = f(X); ctx.fillStyle = rad(ctx, q.x, 156, 4, 74, [[0, rgba('#ff6f74', .52)], [1, rgba('#ff6f74', 0)]]); ctx.fillRect(q.x - 90, 80, 180, 150); ctx.strokeStyle = rgba('#d64a5a', .62); ctx.lineWidth = 3.6; ctx.lineCap = 'round'; for (const o of [-24, -6, 12]) { ctx.beginPath(); ctx.moveTo(q.x + (o + 9) * q.k, 140); ctx.lineTo(q.x + (o - 5) * q.k, 164); ctx.stroke(); } }
  });
  ctx.strokeStyle = P.line; ctx.lineWidth = 4; ctx.lineJoin = 'round'; ctx.stroke(curvePath([[-204 + 14 * sn, -20], [-200 + 18 * sn, 78], [-176 + 26 * sn, 172], [-114 + 50 * sn, 246], [-46 + c * .8, 298], [2 + c, 310], [48 + c * .9, 297], [112 + 62 * sn, 242], [166 + 34 * sn, 166], [R - 6, 84], [R - 16 * sn, 20], [R + 6, -60]], false, .46));
  // nose and mouth
  { const n = 205 * sn * 1.12 + 2; ink(ctx, [[n + 7, 150], [n + 15, 166], [n + 2, 172]], 6, P.skinD, { n: 12 }); ctx.fillStyle = rgba('#ffffff', .85); ctx.beginPath(); ctx.ellipse(n - 1, 142, 4.5, 9, .1, 0, TAU); ctx.fill(); }
  { const mx = 190 * sn + 2, k = lerp(1, .93, Math.abs(sn)), w = lerp(34, 58, smile) * k, h = lerp(6, 62, smile), y = 204, p = curvePath([[mx - w, y - 8], [mx - w * .5, y + 1], [mx, y + 3], [mx + w * .5, y + 1], [mx + w, y - 8], [mx + w * .74, y + h * .55], [mx + w * .1, y + h], [mx - w * .66, y + h * .60]], true, .48);
    if (smile > .2) { ctx.fillStyle = '#8f2435'; ctx.fill(p); clip(ctx, p, () => { ctx.fillStyle = '#ffffff'; ctx.fill(curvePath([[mx - w, y - 14], [mx + w, y - 14], [mx + w * .8, y + 15], [mx, y + 20], [mx - w * .8, y + 15]], true, .4)); ctx.fillStyle = '#f07f86'; ctx.beginPath(); ctx.ellipse(mx - 2, y + h * 1.02, w * .62, h * .42, 0, 0, TAU); ctx.fill(); }); ctx.strokeStyle = P.line; ctx.lineWidth = 3.6; ctx.stroke(p); }
    ink(ctx, [[mx - w - 9, y - 15], [mx - w * .5, y + 1], [mx, y + 3], [mx + w * .5, y + 1], [mx + w + 9, y - 15]], 6.4, P.line, { n: 26, prof: u => .45 + .55 * Math.sin(Math.PI * u) }); ink(ctx, [[mx - 16, y + h + 20], [mx, y + h + 24], [mx + 16, y + h + 19]], 4.4, P.skinD, { n: 10 }); }
  // eyes
  const EY = 52, eL = f(-101), eR = f(103); for (const [e, s] of [[eL, -1], [eR, 1]]) eyeFront(ctx, e.x, EY, 74 * lerp(1, e.k, .9), 74, s, open, t + (s > 0 ? .3 : 0), P, { punch: punch && s < 0, lx: -.02 + .10 * sn * (s < 0 ? 1 : .6) });
  // ---- hair in front
  const cap = curvePath([[-214, 60], [-236, -60], [-222, -220], [-140, -372], [10, -432], [150, -386], [226, -240], [234, -80], [214, 40], [190, -60], [120, -190], [20, -250], [-90, -200], [-180, -70]], true, .5); ctx.fillStyle = P.hair; ctx.fill(cap);
  clip(ctx, cap, () => { ctx.strokeStyle = P.hairS; ctx.lineWidth = 3.4; for (let i = 0; i < 17; i++) { const u = i / 16 * 2 - 1; ctx.beginPath(); ctx.moveTo(36 + u * 24, -430); ctx.quadraticCurveTo(36 + u * 190, -330, 10 + u * 236, -40); ctx.stroke(); } ctx.fillStyle = P.hairS; ctx.fill(curvePath([[-260, -160], [-190, -190], [-150, -70], [-210, 90], [-260, 80]], true, .4)); });
  ctx.strokeStyle = P.ink; ctx.lineWidth = 4.4; ctx.stroke(curvePath([[-214, 60], [-236, -60], [-222, -220], [-140, -372], [10, -432], [150, -386], [226, -240], [234, -80], [214, 40]], false, .5));
  const g = wind * 1; const w1 = i => Math.sin(t * 6.2 + i * 1.3) * 9; const px = 36 + 30 * sn;      // fringe grows from one parting
  for (const [pts, w, i] of [
    [[[px + 30, -400], [px + 134, -300], [px + 190, -140], [px + 176 - 20 * g, 4 + w1(1)]], 88, 1], [[[px - 40, -404], [px - 170, -300], [px - 236, -130], [px - 262 - 40 * g, 66 + w1(2)]], 104, 2],
    [[[px + 12, -404], [px + 76, -290], [px + 86, -140], [px + 34 - 26 * g, 6 + w1(3)]], 92, 3], [[[px - 24, -408], [px - 112, -290], [px - 150, -140], [px - 196 - 30 * g, 10 + w1(4)]], 96, 4], [[[px - 6, -408], [px - 40, -290], [px - 48, -150], [px - 104 - 26 * g, -14 + w1(5)]], 90, 5]]) lock(ctx, pts, w, P, { prof: u => (.42 + .62 * Math.sin(Math.PI * Math.min(1, u * .95 + .08))) * (1 - u ** 2.8) });
  // side locks
  { const pts = [], q = []; for (let i = 0; i <= 6; i++) { const u = i / 6; pts.push([-206 + 10 * sn - 330 * u ** 1.5 * g, -130 + 560 * u - 90 * u * u * g + wave(t, u, 2.2, 34)]); q.push([226 + 26 * Math.sin(u * 3) - 70 * u ** 2 * g, -170 + 610 * u + wave(t, u, .7, 18)]); } lock(ctx, pts, 78, P); lock(ctx, q, 52, P); }
  // ring of light on the crown, sun on the right edge
  clip(ctx, cap, () => { const N = 34, up = [], dn = []; for (let i = 0; i <= N; i++) { const u = i / N * 2 - 1, e = Math.sqrt(1 - Math.min(1, Math.abs(u)) ** 3), jag = (i % 2 ? 1 : .32) * (24 + 26 * Math.abs(Math.sin(i * 1.9))); up.push([36 + u * 196, -330 + 120 * u * u - 6 * e - (i % 2 ? 0 : 9) * e]); dn.push([36 + u * 203, -322 + 122 * u * u + jag * e]); } ctx.fillStyle = P.hairL; ctx.fill(polyPath([...up, ...dn.reverse()])); ctx.strokeStyle = P.hairS; ctx.lineWidth = 3; for (let i = 0; i < 9; i++) { const u = i / 8 * 2 - 1; ctx.beginPath(); ctx.moveTo(36 + u * 150, -380 + 90 * u * u); ctx.quadraticCurveTo(36 + u * 190, -310 + 110 * u * u, 30 + u * 214, -200 + 130 * u * u); ctx.stroke(); } }); ink(ctx, [[120, -408], [196, -330], [230, -200], [234, -80], [220, 20]], 11, P.rim, { n: 30 });
  // brows read through the fringe
  for (const [X, s] of [[-103, -1], [104, 1]]) { const q = f(X), k = 66 * q.k; ctx.save(); ctx.globalAlpha *= .9; ink(ctx, [[q.x - k, -44 + (s < 0 ? 10 : 0)], [q.x - k * .2, -62], [q.x + k, -46 + (s > 0 ? 10 : 0)]], 10, P.hairS, { n: 20, prof: u => .4 + .6 * Math.sin(Math.PI * (s < 0 ? u : 1 - u) * .8 + .5) }); ctx.restore(); }
  ctx.restore(); return { eye: [eL.x + (-.02 + .10 * sn) * 74, EY + 1.5], rx: 74 * lerp(1, eL.k, .9) * .70 * 128 / 298, ry: 74 * 1.12 * 156 / 350 };
}
