// S3 (bars 7-8): late for the first drum. One unbroken take: sneakers -> face -> leap -> three strokes.
import { T, W, H, BEAT, TAU, clamp, lerp, inv, E, hit, track, smooth, rng, hash, rgba, shake } from '../core.js';
import { THREE, G, mat, pass, set, layer, blit, copy, dirBlur, rt, OVER, NOISE } from '../gl.js';
import * as CL from '../clouds.js'; import * as CA from '../campus.js'; import { SUN, LEAF } from './flight.js'; import { cam3 } from '../world.js';
import { Stage, DAY, INK, jitter } from '../g3/toon.js'; import { Girl } from '../g3/actor.js'; import * as FA from '../g3/face.js'; import { leap, RUNV } from '../g3/moves.js'; import { bones, at } from '../g3/rig.js'; import { gust } from '../g3/sim.js'; import { MALLET_TIP } from '../g3/body.js'; import { drum } from '../g3/props.js';
import { polyPath, curvePath, clip, focusLines, halftone, cel } from '../draw.js'; import * as Ty from '../type.js';
const V = (x, y, z) => new THREE.Vector3(x, y, z), K = '#0a0a0c', RED = '#E5402C', T0 = T(7), HIT = [T(8, 2), T(8, 3), T(8, 4)], PLANT = T(7, 4), OFF = PLANT + .175;
const G0 = gust([-2.3, .3, -.5], .8, 1.4, 3), GUST = t => { const w = G0(t), k = smooth(inv(HIT[0] - .125, HIT[0] - .05, t)); return [w[0] - 2.5 * k, w[1] - 6 * k, w[2] - 20 * k]; };
let B, CLD, HEDGE, bg, S, A, M, PET, STREAK, TIP, GM;
export async function init() {
  await CL.init(); B = CA.make(); bg = rt(W, H); const e = V(0, 6, 40);
  CLD = [CL.grow([...CL.tower(5, { x: -150, y: -30, z: -420, w: 170, h: 250, n: 11 }), ...CL.tower(9, { x: 150, y: -30, z: -470, w: 210, h: 330, n: 12 }), ...CL.tower(14, { x: 20, y: -40, z: -700, w: 190, h: 190, n: 9 }), ...CL.tower(21, { x: -430, y: -30, z: -300, w: 190, h: 260, n: 10 }), ...CL.tower(27, { x: -560, y: -30, z: -60, w: 200, h: 230, n: 10 })], 4, { sun: SUN, eye: e })];
  HEDGE = [CL.forest(8, { x0: -95, x1: 95, z0: 14.6, z1: 11.4, step: 2.3, r0: 1.35, tall: .5, eye: V(0, 3, 40), sun: SUN, fine: 60 })];
  M = leap({ t0: T0, plant: PLANT, off: OFF, hit: HIT[0] }); S = new Stage(); A = new Girl(S, { mallet: true, handL: ['fist', 'reach'], handR: ['grip'] });
  A.bake(T0 - .06, HIT[1] + .04, t => M.pose(Math.min(t, HIT[0])), { hair: 2.3, stiff: 2.6, sim: { pre: 1.0, wind: GUST, slow: t => t > HIT[0] ? .05 : M.slow(t) } });
  TIP = at(bones(M.pose(HIT[0])).haR, MALLET_TIP); const d = drum([TIP[0] + .03, TIP[1] - .10, TIP[2] + .068], .50, 1.12); S.add(d.soup, { hull: d.hull });
  const r = rng(99); PET = Array.from({ length: 120 }, () => ({ x: lerp(-3.4, 2.2, r()), y: r() * 3.4, z: r() * 11 - 2, a: r() * TAU, s: r() * 5 - 2.5, k: r(), w: r() }));
  STREAK = Array.from({ length: 70 }, () => ({ x: lerp(-2.6, 2.8, r()), y: lerp(.05, 2.9, r()), z: r() * 9, l: .5 + r() * 1.5, k: r() }));
}
// ---- camera: metres, she runs along +z; everything is measured from her hips' shadow on the ground
const TR = [ // azimuth, camera height, distance, look height, look ahead, fov, roll
  [T0 - .06, [-24, .13, 1.06, .155, .26, 42, .06]], [T0 + .15, [-25, .15, 1.12, .19, .24, 43, .06]], [T0 + .44, [-25, 1.00, 1.62, 1.02, .08, 42, .01]], [T0 + .72, [-26, 1.34, 1.32, 1.315, .04, 37, -.02]], [T0 + .94, [-33, 1.28, 1.42, 1.26, .05, 38, -.03]],
  [PLANT + .09, [-60, .58, 2.45, .96, .12, 43, -.05]], [OFF + .13, [-73, .50, 2.50, 1.34, .18, 46, -.08]], [HIT[0] - .17, [-84, .80, 2.42, 1.68, .40, 47, -.05]], [HIT[0], [-92, 2.10, 2.60, 1.98, .60, 46, .0]]];
const steps = [0, 1, 2].map(k => T0 + k * BEAT).concat(PLANT, OFF);
function view(t) { const [az, y, d, ly, lz, fov, roll] = track(t, TR), a = az * Math.PI / 180, z = M.pose(t).root[2], k = steps.reduce((q, b) => { const e = shake(t, b, .030, .09, 16); return [q[0] + e[0], q[1] + e[1]]; }, [0, 0]); return { az, d, c: CL.camera(V(Math.sin(a) * d + k[0], y + k[1], z + Math.cos(a) * d), V(k[0] * .4, ly + k[1] * .4, z + lz), fov, roll) }; }
// the same camera standing on the campus: she runs along the facade (+x), the lens looks at it (-z)
const campus = (c, X, Z, k = 1) => { const p = V(X + c.pos.z * k, c.pos.y, Z - c.pos.x), d = V(-c.z.z, -c.z.y, c.z.x), ro = Math.atan2(c.x.y, c.y.y); return CL.camera(p, V(p.x + d.x, p.y + d.y, p.z + d.z), c.fov, -ro); };
const light = t => { const c = view(t).c, l = V(0, 0, 0).addScaledVector(c.x, -.62).addScaledVector(c.z, .42); l.y = 0; l.normalize().multiplyScalar(.80); l.y = .62; return l.normalize(); };
const GND = () => GM ||= mat(`uniform mat3 m0,m1; uniform vec3 a0,a1; uniform float tan0,tan1; uniform sampler2D tS; uniform mat4 shM; uniform float time; ${NOISE}
  vec3 pave(vec3 p,float far){ vec2 q=p.xz/.62; q.x+=.5*mod(floor(q.y),2.); vec2 id=floor(q), f=abs(fract(q)-.5); float e=.5-max(f.x,f.y), w=.012+.03*far; vec3 c=mix(vec3(.965,.905,.79),vec3(.90,.82,.69),h21(id)*.75); c*=1.-.05*vn(p.xz*9.); c=mix(c,vec3(.62,.50,.42),(1.-smoothstep(w,w*2.,e))*(1.-.75*far));
    float lf=vn(p.xz*1.3+3.)*.6+vn(p.xz*3.1)*.3+vn(p.xz*7.)*.18, sh=smoothstep(.56,.60,lf)*smoothstep(-.2,1.4,p.x+.8); c=mix(c,c*vec3(.60,.66,.90),sh*.9); return c; }
  void main(){ vec3 c=vec3(0); float a=0., j=h21(gl_FragCoord.xy); for(int i=0;i<8;i++){ float u=(float(i)+j)/8.; mat3 m=m0*(1.-u)+m1*u; vec3 ro=mix(a0,a1,u); vec2 q=(vUv*2.-1.)*vec2(16./9.,1.)*mix(tan0,tan1,u); vec3 rd=normalize(m*vec3(q,-1.)); if(rd.y>-.004) continue; float s=-ro.y/rd.y; vec3 p=ro+rd*s; if(p.x<-16.||p.x>9.||s>60.) continue; float far=clamp(s/16.,0.,1.); vec3 k=pave(p,far); if(p.x>8.5) k=vec3(.97,.96,.92);
      vec4 h=shM*vec4(p,1.); vec3 z=h.xyz*.5+.5; if(z.x>.01&&z.y>.01&&z.x<.99&&z.y<.99&&z.z<1.){ float o=0.; for(int y=0;y<2;y++)for(int x=0;x<2;x++) o+=step(texture2D(tS,z.xy+vec2(float(x)-.5,float(y)-.5)*.0011).r,z.z-.0008); k=mix(k,k*vec3(.50,.52,.78),o*.25); }
      c+=mix(k,vec3(.82,.90,.97),far*far*.55); a+=1.; } gl_FragColor=vec4(c/8.,a/8.); }`, { m0: new THREE.Matrix3(), m1: new THREE.Matrix3(), a0: V(), a1: V(), tan0: .5, tan1: .5, tS: null, shM: new THREE.Matrix4(), time: 0 }, OVER);
function background(t, target) {
  const X = -16, c = campus(view(t).c, X, 50, 3.2), P = CL.PAL.noon;
  CL.sky(c, P, { sun: SUN, sky: { sunSize: 0, time: t } }, target);
  CL.clouds(c, P, { sun: SUN, w: 960, baseY: -30, baseH: 90, fogD: .0006 }, CLD, target);
  B.draw(c, t, { sun: SUN, fog: '#a9dcf5', eq: 0 }, null); copy(G.ms.texture, target, { alpha: true });
  CL.clouds(campus(view(t).c, -6, 23, 1.6), LEAF, { sun: SUN, w: 960, leaf: 1, wob: 1.5, vary: 1, puff: .6, bias: -.06 }, HEDGE, target);
  // what the shutter does to everything behind her
  const f = .0042, far = V(c.pos.x - c.z.x * 30, c.pos.y - c.z.y * 30, c.pos.z - c.z.z * 30), a = CL.project(campus(view(t - f).c, X, 50, 3.2), far), b = CL.project(campus(view(t + f).c, X, 50, 3.2), far), dx = clamp(b[0] - a[0], -260, 260), dy = clamp(b[1] - a[1], -160, 160); const soft = 22 * smooth(inv(T0 + .2, T0 + .5, t)) * (1 - smooth(inv(PLANT - .1, OFF, t)));
  dirBlur(target.texture, bg, dx, dy); if (soft > .5) { dirBlur(bg.texture, target, soft, soft * .58); dirBlur(target.texture, bg, soft, -soft * .58); } copy(bg.texture, target);
}
const P3 = (c, x, y, z) => CL.project(c, V(x, y, z)), px = (c, w) => H / 2 / (w * c.tanF); // pixels per metre at depth w
export function face(t) { // what she feels
  const go = smooth(inv(PLANT - .02, PLANT + .10, t)), fly = smooth(inv(OFF, OFF + .14, t)), wink = smooth(inv(T0 + .42, T0 + .56, t)) * (1 - smooth(inv(T0 + .90, T0 + 1.02, t))), blinkAt = T0 + .965, bl = Math.exp(-(((t - blinkAt) / .030) ** 2));
  return { smile: lerp(1, .55, go), mouth: lerp(lerp(.45, .78, wink), lerp(.35, 1, fly), go), open: (1.0 + .06 * fly) * (1 - .96 * bl), brow: lerp(.35, -.35, go), browIn: lerp(.1, -.75, go), gx: -.95 * wink, gy: -.1 * wink + .15 * fly, blush: .75, iris: lerp(1, .93, go) };
}
function figure(t, n, target, { pal = DAY, rim = '#fff3cf', zoom = 1, off = [0, 0], open = null, L = null, ex = null } = {}) {
  const w = view(Math.min(t, HIT[0])), U = S.U; open ??= lerp(.20, .46, Math.max(smooth(inv(PLANT, OFF, t)) * (1 - smooth(inv(OFF + .10, OFF + .20, t))), smooth(inv(HIT[0] - .12, HIT[0] - .07, t)), 1 - smooth(inv(T0 + .25, T0 + .45, t)))) / 60; S.palette(pal, { rim, ...(pal === INK ? { hi: '#ffffff', hi2: '#ffffff' } : {}) }); U.L.value.copy(L || light(t)); U.lwRef.value = w.d; U.lw.value = (pal === INK ? 5.2 : 3.9) / Math.sqrt(w.d) * zoom; U.rimW.value = 5.5 / Math.sqrt(w.d); U.rimK.value = pal === INK ? 0 : 1; U.ink.value = pal === INK ? 11 : 0; U.gradeC.value.set(.80, .87, 1.02); U.grade.value.set(1.15, .05, pal === INK ? 0 : .55, 0);
  const tx = FA.paint(1024, ex || face(t), pal === INK ? FA.INKT : FA.TINT, pal === INK ? 'ink' : 'run'); U.tF.value = tx.face; S.over.uniforms.tO.value = tx.over; S.over.uniforms.ov.value = pal === INK ? 0 : .34;
  S.begin(); for (let i = 0; i < n; i++) { const q = t + ((i + .5) / n - .5) * open, c = view(Math.min(q, HIT[0])).c, k = cam3({ ...c, fov: 2 * Math.atan(Math.tan(c.fov * Math.PI / 360) / zoom) * 180 / Math.PI }); k.near = .08; k.far = 60; k.updateProjectionMatrix(); A.set(q, { pose: M.pose(Math.min(q, HIT[0])) }); const j = jitter(i, n); S.shot(k, A.focus(1.35), { jit: [j[0] + off[0], j[1] - off[1]], shadow: i === 0 }); S.expose(1 / n); } copy(S.end().texture, target, { alpha: true });
}
// the mallet head leaves a brush stroke in the air
function swoosh(x, t, c, col, back = .085, w0 = 1) { const n = 22, O = [], I = []; for (let i = 0; i <= n; i++) { const q = t - back * (1 - i / n), b = bones(M.pose(Math.min(q, HIT[0]))).haR, u = i / n, o = at(b, [MALLET_TIP[0], MALLET_TIP[1], .425]), k = at(b, [MALLET_TIP[0], MALLET_TIP[1], lerp(.42, .24, u ** 1.4 * w0)]), a = P3(c, ...o), d = P3(c, ...k); O.push(a); I.push(d); } x.fillStyle = col; x.fill(polyPath([...O, ...I.reverse()])); }
export const blur = () => 1;
export function draw(t, target) {
  if (t >= HIT[0]) return impact(t, target);
  const { c } = view(t), pose = M.pose(t), z0 = pose.root[2], slow = smooth(inv(OFF + .02, OFF + .14, t)), s = M.tau(t) - M.tau(T0);
  background(t, target);
  // ground with her shadow on it
  { A.set(t); S.U.L.value.copy(light(t)); const f = A.focus(1.5); f[1] = Math.min(f[1], .9); S.cast(cam3(c), f); const a = view(t - .0042).c, b = view(t + .0042).c; pass(set(GND(), { m0: a.m3, m1: b.m3, a0: a.pos, a1: b.pos, tan0: a.tanF, tan1: b.tanF, tS: S.sh.depthTexture, shM: S.U.shM.value, time: t }), target); }
  const l = layer('run'), x = l.ctx;
  // wind drawn as light
  for (const q of STREAK) { const zz = ((q.z - s * 6.5 * (.7 + q.k * .6)) % 9 + 9) % 9 - 4.5, a = P3(c, q.x, q.y, z0 + zz + q.l), b = P3(c, q.x, q.y, z0 + zz); if (a[2] < .35 || b[2] < .35) continue; const e = (1 - slow * .75) * smooth((4.5 - Math.abs(zz)) / 1.2) * (.25 + .4 * q.k) * clamp((Math.min(a[2], b[2]) - .35) * 1.6), w = clamp(px(c, a[2]) * .006, .8, 7), dx = b[0] - a[0], dy = b[1] - a[1], L = Math.hypot(dx, dy) || 1, nx = -dy / L * w, ny = dx / L * w; x.fillStyle = rgba('#ffffff', e); x.beginPath(); x.moveTo(a[0], a[1]); x.lineTo(lerp(a[0], b[0], .3) + nx, lerp(a[1], b[1], .3) + ny); x.lineTo(b[0], b[1]); x.lineTo(lerp(a[0], b[0], .3) - nx, lerp(a[1], b[1], .3) - ny); x.fill(); }
  // dust on every footfall
  steps.forEach((a, k) => { const u = (t - a) / (k === 4 ? .62 : .46); if (u < 0 || u > 1) return; const sd = k % 2 ? 1 : -1, big = k === 4 ? 1.5 : 1, zf = RUNV * (a - T0) + (k === 4 ? -.30 : .36), e = E.outCubic(u), r = rng(k * 9 + 1), P = []; for (let i = 0; i < 34; i++) { const an = (r() - .5) * Math.PI * 1.05, d = (.10 + r() ** .7 * .62) * e * big, q = (.016 + r() ** 2 * .052) * Math.min(1, u * 9 + .3) * (1 - u ** 1.7) * big, p = P3(c, sd * .08 + Math.sin(an) * d * .9, .012 + q * .7 + (r() ** 2) * .30 * e * big, zf - Math.cos(an) * d * .8 - .35 * u); if (p[2] > .2) P.push([p[0], p[1], q * px(c, p[2])]); } for (const [oy, cl, g] of [[.06, '#8f7867', 1.12], [0, '#d8c3a2', 1], [-.20, '#fdf6e6', .93]]) { x.fillStyle = cl; x.beginPath(); for (const [a1, b1, q] of P) { const R = q * g; if (R > .6) { const X1 = a1 - (1 - g) * q * 2, Y1 = b1 + oy * q; x.moveTo(X1 + R, Y1); x.arc(X1, Y1, R, 0, TAU); } } x.fill(); } });
  blit(l, target);
  figure(t, t > OFF + .16 && t < HIT[0] - .13 ? 4 : 11, target);
  const g = layer('front'), y = g.ctx; const st = inv(HIT[0] - .066, HIT[0] - .02, t); if (st > 0) { swoosh(y, t, c, rgba('#ffffff', .85), .075); swoosh(y, t, c, rgba('#ff8a5a', .9), .045, .6); }
  // flamboyant petals, some of them right in the lens
  for (const q of PET) { const zz = ((q.z - s * 2.6) % 11 + 11) % 11 - 3, p = P3(c, q.x + .25 * Math.sin(s * 3 + q.a), ((q.y - s * .55 * (.6 + q.w)) % 3.4 + 3.4) % 3.4, z0 + zz); if (p[2] < .28) continue; const sz = .030 * px(c, p[2]); if (p[0] < -200 || p[0] > W + 200 || p[1] < -200 || p[1] > H + 200) continue; const al = clamp((p[2] - .28) * 3); y.save(); y.globalAlpha = al * (sz > 42 ? .82 : 1); y.translate(p[0], p[1]); y.rotate(q.a + s * q.s * 2.4); y.scale(1, .35 + .65 * Math.abs(Math.sin(s * 5 + q.a))); y.fillStyle = q.k > .5 ? '#ff6a3c' : '#e23c33'; y.beginPath(); y.moveTo(-sz, 0); y.quadraticCurveTo(0, -sz * 1.1, sz, 0); y.quadraticCurveTo(0, sz * 1.1, -sz, 0); y.fill(); y.fillStyle = rgba('#ffd9a0', .5); y.beginPath(); y.ellipse(-sz * .1, -sz * .16, sz * .5, sz * .12, .1, 0, TAU); y.fill(); y.restore(); }
  blit(g, target);
  const kick = steps.reduce((a, b) => Math.max(a, hit(t, b, .07)), 0);
  return { bloom: .34, th: .955, ca: .08 + .45 * kick, zb: .025 * kick + .10 * E.inQuart(inv(HIT[0] - .12, HIT[0], t)), cen: [.62, .42], vig: .2 };
}
// ---- impact frames -------------------------------------------------------
const jag = (cx, cy, r0, r1, n, seed) => { const r = rng(seed), p = []; for (let i = 0; i < n * 2; i++) { const a = i / (n * 2) * TAU, q = i % 2 ? r0 * (.8 + .3 * r()) : r1 * (.6 + .7 * r()); p.push([cx + Math.cos(a) * q, cy + Math.sin(a) * q]); } return polyPath(p); };
function sfx(x, str, size, cx, cy, rot, t, at, { fill = '#fff', line = K, back = RED, lw = .11, grow = 1.5 } = {}) {
  const r = Ty.run(str, 'potta', size), s = lerp(grow, 1, E.outExpo(clamp((t - at) / .16))) * (1 + .05 * (t - at)); x.save(); x.translate(cx, cy); x.rotate(rot); x.scale(s, s); x.translate(-r.w / 2, size * .34);
  const bo = i => [(hash(i * 3 + Math.floor(t * 14)) - .5) * size * .02, (hash(i * 7 + Math.floor(t * 14)) - .5) * size * .02];
  r.glyphs.forEach((g, i) => { const [a, b] = bo(i); x.save(); x.translate(g.x + a + size * .05, b + size * .06); x.lineJoin = 'round'; x.strokeStyle = x.fillStyle = back; x.lineWidth = size * lw * 1.5; x.stroke(g.p); x.fill(g.p); x.restore(); });
  r.glyphs.forEach((g, i) => { const [a, b] = bo(i); x.save(); x.translate(g.x + a, b); x.lineJoin = 'round'; x.strokeStyle = line; x.lineWidth = size * lw * 1.5; x.stroke(g.p); x.fillStyle = fill; x.fill(g.p); x.restore(); }); x.restore();
}
// the mallet as a flat print: wood, red felt, one gold band; held at the origin, head toward -y
function mallet(x) { cel(x, polyPath([[-8, 74], [-7, -196], [7, -196], [8, 74]]), '#d99a4e', '#8d5424', 4, 0, '#3a1d12', 3); cel(x, curvePath([[-22, -190], [-30, -222], [-20, -254], [0, -264], [20, -254], [30, -222], [22, -190]], true, .5), '#e8462f', '#a11f2a', 7, -8, '#3a1d12', 3.2); x.strokeStyle = '#F8B040'; x.lineWidth = 6; x.beginPath(); x.moveTo(-22, -193); x.lineTo(22, -193); x.stroke(); }
// first stroke: paper, ink and red. The pose is the one the take froze on
function stroke(t, target, { dt, boil, neg, push, sk }) {
  const c = view(HIT[0]).c, q = CL.project(c, V(TIP[0], TIP[1], TIP[2] + .05)), cx = W / 2 + (q[0] - W / 2) * push + sk[0], cy = H / 2 + (q[1] - H / 2) * push + sk[1], l = layer('imp'), x = l.ctx; x.fillStyle = '#ffffff'; x.fillRect(0, 0, W, H); focusLines(x, cx, cy, 330 * push, 2100, 150, K, boil, { jitter: .35, width: .013, sq: .92 }); halftone(x, 0, 620, W, H + 60, 22, K, (a, b) => (b - 640) / 900, .5); x.fillStyle = '#ffffff'; x.strokeStyle = K; x.lineWidth = 9; { const j = jag(cx, cy, 240 * push, 480 * push, 15, boil); x.fill(j); x.stroke(j); } blit(l, target);
  const u = V(-.80, .52, .34).normalize(); figure(HIT[0] + dt, 3, target, { pal: INK, zoom: push, off: sk, open: 0, L: u, ex: { ...face(HIT[0]), mouth: 1.1, open: 1.05 } });
  const g = layer('imp2'), y = g.ctx; y.fillStyle = '#ffffff'; y.strokeStyle = K; y.lineWidth = 6; const s = jag(cx - 4, cy, 46 * push, 150 * push, 11, boil + 5); y.fill(s); y.stroke(s); sfx(y, 'TÙNG!', 225, 1400 + sk[0], 905 + sk[1], -.08, t, HIT[0]); blit(g, target);
  return { bloom: 0, vig: 0, grain: .035, ca: .7 * hit(t, HIT[0], .08), inv: neg, zb: .05 * hit(t, HIT[0], .05) };
}
function impact(t, target) {
  const n = t >= HIT[2] ? 2 : t >= HIT[1] ? 1 : 0, at = HIT[n], dt = t - at, boil = Math.floor(t * 14), neg = dt < .034 ? 1 : 0, push = 1 + .16 * E.outExpo(clamp(dt / .3)) + .10 * dt, sk = shake(t, at, 34, .09, 21); if (n === 0) return stroke(t, target, { dt, boil, neg, push, sk }); const l = layer('imp'), x = l.ctx;
  x.save(); x.fillStyle = n === 1 ? K : '#ffffff'; x.fillRect(0, 0, W, H); x.translate(W / 2 + sk[0], H / 2 + sk[1]); x.scale(push, push); x.translate(-W / 2, -H / 2);
  if (n === 1) {
    const cx = 1010, cy = 560; focusLines(x, cx, cy, 380, 1900, 190, '#ffffff', boil, { jitter: .5, width: .012 });
    x.save(); x.translate(cx, cy); x.rotate(.05); // the skin gives way under the mallet
    const e = E.outExpo(clamp(dt / .2)), R = 1250, bend = u => -95 * Math.exp(-(u * u) / .05) * (1.15 - .15 * e) + 14 * Math.sin(u * 26 - dt * 60) * Math.exp(-Math.abs(u) * 3) * Math.exp(-dt * 6);
    const edge = []; for (let i = -40; i <= 40; i++) { const u = i / 40; edge.push([60 - bend(u), u * R]); } const sk2 = polyPath([...edge, [1700, R], [1700, -R]]); x.fillStyle = '#ffffff'; x.fill(sk2); x.strokeStyle = K; x.lineWidth = 12; x.stroke(sk2);
    clip(x, sk2, () => { x.strokeStyle = K; for (let k = 1; k < 9; k++) { x.lineWidth = 10 - k * .8; x.beginPath(); for (let i = -40; i <= 40; i++) { const u = i / 40, a = 60 - bend(u) * (1 - k * .1) + k * 74 + 10 * k; i === -40 ? x.moveTo(a, u * R) : x.lineTo(a, u * R); } x.stroke(); } halftone(x, 420, -R, 1500, R, 24, K, (a, b) => (a - 420) / 900, .6); });
    x.fillStyle = '#fff'; x.strokeStyle = K; x.lineWidth = 10; const jj = jag(120, 0, 210, 470, 17, boil + 3); x.globalCompositeOperation = 'source-over'; x.fill(jj); x.stroke(jj);
    x.save(); x.translate(150, 0); x.rotate(Math.PI / 2 - .10); x.scale(2.9, 2.9); x.translate(0, 264); mallet(x); x.restore(); x.restore();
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
