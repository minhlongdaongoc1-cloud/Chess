// S8 (bars 17-20): the globe settles over the lake as the moon; 7,500 lights drift down to the water and wait for a hand. S9a (bar 21): dawn leaves her palm.
import { T, W, H, TAU, clamp, lerp, inv, E, hit, keys, smooth, smoother, rng, noise1, amp, rgba, mixHex } from '../core.js';
import { THREE, G, layer, blit, copy, clear, mat, set, pass, soft, OVER, NOISE } from '../gl.js';
import * as CL from '../clouds.js'; import { cam3 } from '../world.js'; import { particles, NP } from '../parts.js'; import * as SW from './swarm.js';
import * as SH from '../g3/shore.js'; import { petals } from '../petals.js'; import { cel, curvePath, polyPath, sample, clip, lin, rad, star4 } from '../draw.js'; import { roll } from '../ui.js'; import { lac } from '../lac.js'; import * as Ty from '../type.js';
const V = (x, y, z) => new THREE.Vector3(x, y, z), A0 = T(17), RISE = T(20), DAWN = T(21), FL = 540 / Math.tan(20 * Math.PI / 180), HZ = .75;
let NEAR, PS, L, WAT, MIX, CLD, SUN0, ready;
CL.PAL.morn = { sky: ['#2b4fa0', '#8f86cc', '#ffbf86', '#f7a58a'], sun: '#ffd89a', cl: ['#fff3da', '#ffcba2', '#e096ae', '#9a78b4'], rim: '#ffe6a8', fog: '#ffbf94' };
export const init = () => ready ||= setup();
async function setup() {
  await CL.init(); await SW.init(); await SH.make(); PS = particles(); const r = rng(1707);
  L = Array.from({ length: NP }, () => { const d = 3.2 * (352 / 3.2) ** (r() ** 1.05), Z = HZ * FL / d; return { X: (lerp(-260, W + 260, r()) - W / 2) / FL * Z, Z, a: r(), b: r(), c: r(), p: r() * TAU, k: r() }; });
  NEAR = Array.from({ length: 30 }, (_, i) => { const d = 46 * (300 / 46) ** ((i + .2 + .6 * r()) / 30), Z = HZ * FL / d; let sx; do { sx = lerp(-40, W + 40, r()); } while (Math.abs(sx - W / 2 - PIER(Z) / Z * FL) < 1.0 * FL / Z + 40); return { X: (sx - W / 2) / FL * Z, Z, a: r(), b: r(), p: r() * TAU }; }).sort((a, b) => b.Z - a.Z);
  const c = cam0(T(19)); SUN0 = dirOf(c, 1349, 430); const eye = V(0, .75, 0), g = (l, s) => CL.grow(l, s, { n1: 15, n2: 8, sun: SUN0, eye, scud: .05 });
  CLD = [g([...CL.tower(5, { x: -600, y: -6, z: -900, w: 230, h: 205, n: 9, skirt: 7, lean: .10 }), ...CL.tower(9, { x: -205, y: -6, z: -960, w: 150, h: 92, n: 7, skirt: 6 })], 21), g([...CL.tower(14, { x: 600, y: -6, z: -930, w: 180, h: 210, n: 8, skirt: 7, lean: -.1 }), ...CL.tower(15, { x: 60, y: -10, z: -980, w: 200, h: 80, n: 6, skirt: 9 })], 33)];
  WAT = mat(`uniform sampler2D t;uniform float hy,time,gl,calm,eh,ww;uniform vec2 m;uniform vec3 deep,spk;${NOISE}void main(){float d=hy-vUv.y;if(d<0.)discard;float z=eh/(d+.0008);vec2 w=vec2((vUv.x-.5)*ww*z,z);
    float at=clamp(9./z,.12,1.);float n1=vn(w*vec2(1.1,2.2)+vec2(time*.35,time*.55)),n2=vn(w*vec2(3.1,6.6)+vec2(-time*.5,time*.9)),n3=vn(w*vec2(.35,1.1)+vec2(time*.12,-time*.2));float q=floor((n1*.6+n2*.4)*7.)/7.-.5;
    vec2 s=vec2(vUv.x+(q*.030+(n3-.5)*.018)*at,hy+d*1.02+(q*.055+(n3-.5)*.03)*at*smoothstep(0.,.10,d));vec3 r=texture2D(t,clamp(s,vec2(.002),vec2(.998))).rgb;float f=mix(.86,.40,smoothstep(0.,.33,d));vec3 c=mix(deep,r,f);
    float col=exp(-pow((vUv.x-m.x)/(.045+d*.30),2.));float da=smoothstep(.60,.66,vn(vec2(w.x*2.2+n3*2.,w.y*8.+time*1.1)))*smoothstep(.45,.6,n1);c+=spk*da*(col*.95+.10)*gl*smoothstep(.0,.03,d);c=mix(c,c+spk*.10,smoothstep(.004,.0,d));gl_FragColor=vec4(c,1.);}`, { t: null, hy: .3, time: 0, gl: 1, calm: 0, eh: 1, ww: 1, m: new THREE.Vector2(), deep: V(0, 0, 0), spk: V(1, 1, 1) }, OVER);
  MIX = mat(`uniform sampler2D a,b;uniform vec2 c;uniform float r,k;${NOISE}void main(){vec2 p=(vUv-c)*vec2(1.7778,1.);float d=length(p)-r,wob=(vn(normalize(p+1e-4)*3.+r*3.)-.5)*.05*r;d+=wob;float ring=exp(-abs(d)*26.),push=ring*.035*k;vec2 q=vUv-normalize(p+1e-4)/vec2(1.7778,1.)*push;vec3 A=texture2D(a,q).rgb,B=texture2D(b,q).rgb;vec3 o=mix(B,A,smoothstep(-.006,.006,d));o+=vec3(1.3,.95,.5)*ring*k+vec3(1.,.8,.45)*k*.16*smoothstep(.0,-.5,d)*smoothstep(-1.2,-.2,d);gl_FragColor=vec4(o,1.);}`, { a: null, b: null, c: new THREE.Vector2(), r: 0, k: 1 });
}
const dirOf = (c, x, y) => { const u = (x / W * 2 - 1) * c.tanF * 16 / 9, v = (1 - y / H * 2) * c.tanF; return new THREE.Vector3().addScaledVector(c.x, u).addScaledVector(c.y, v).addScaledVector(c.z, -1).normalize(); };
const cam0 = t => { const p = keys(t, [[A0 - .001, .512], [T(18) + .1, .1307, E.inOutCubic]]), z = lerp(-.35, .45, smoother((t - A0) / 6.6)), pos = V(.06 * Math.sin(t * .7), HZ, z); return Object.assign(CL.camera(pos, V(pos.x, HZ + Math.tan(p) * 10, z - 10), 40, .004 * Math.sin(t * .9)), { pitch: p }); };
// once the sun is up the lens flies to her in one breath while she turns round: her head is steered along a path on the screen
const HEAD = [], END = { yaw: .105, pitch: .135, fl: 540 / Math.tan(11.5 * Math.PI / 180), d: 1.17, x: 1080, y: 520 }, near = t => keys(t, [[DAWN + .04, 0], [DAWN + .82, .95, E.inOutCubic], [DAWN + 1.35, 1, E.outCubic]]);
export function cam(t) {
  const p = near(t), c = cam0(Math.min(t, DAWN + 1)); if (p <= 0) return c; HEAD[0] ||= SH.toWorld(SH.headAt(DAWN)); HEAD[1] ||= SH.toWorld(SH.headAt(DAWN + 1.2));
  const h = HEAD[0].clone().lerp(HEAD[1], smooth(p)), q = CL.project(c, h), k = Math.log, D = Math.exp(lerp(k(q[2]), k(END.d), p)), fl = Math.exp(lerp(k(FL), k(END.fl), p)), sx = lerp(q[0], END.x, smooth(p)) + 5 * p * Math.sin(t * 1.9), sy = lerp(q[1], END.y, smooth(p)) + 4 * p * Math.sin(t * 2.3 + 1), yaw = END.yaw * p, pit = lerp(c.pitch, END.pitch, p), dir = V(Math.sin(yaw) * Math.cos(pit), Math.sin(pit), -Math.cos(yaw) * Math.cos(pit)), fov = 2 * Math.atan(540 / fl) * 180 / Math.PI, o = CL.camera(V(0, 0, 0), dir, fov, .004 * Math.sin(t * .9) - .035 * p);
  const pos = h.addScaledVector(o.x, -(sx - W / 2) / fl * D).addScaledVector(o.y, -(H / 2 - sy) / fl * D).addScaledVector(o.z, D); return { ...o, pos };
}
const moon0 = t => ({ x: 1349, y: keys(t, [[A0, 556], [T(18), 424, E.inOutCubic], [DAWN, 408, E.inOutSine]]), r: keys(t, [[A0, 432], [T(18) + .2, 322, E.inOutCubic], [DAWN, 332, E.inOutSine]]) });
let SD; const moonAt = (t, c) => { if (t <= DAWN) return moon0(t); const m = moon0(DAWN), k = 540 / c.tanF; SD ||= dirOf(cam0(DAWN), m.x, m.y); const q = CL.project(c, { x: c.pos.x + SD.x * 1e5, y: c.pos.y + SD.y * 1e5, z: c.pos.z + SD.z * 1e5 }); return { x: q[0], y: q[1], r: m.r * k / FL }; };
const PIER = Z => .655 + (Z - 1.8) * .185, HZ0 = SH.HZ, HX = SH.HX, DECK = SH.DECK;
const ridge = (x, k) => k === 0 ? 40 + 205 * Math.exp(-(((x - 470) / 92) ** 2)) + 165 * Math.exp(-(((x - 300) / 100) ** 2)) + 172 * Math.exp(-(((x - 655) / 104) ** 2)) + 60 * Math.exp(-(((x - 480) / 330) ** 2)) + 34 * Math.exp(-(((x - 1700) / 260) ** 2)) + 9 * noise1(x * .021) + 5 * noise1(x * .06) : k === 1 ? 26 + 30 * (.5 + .5 * noise1(x * .0052 + 4)) + 24 * Math.exp(-(((x - 60) / 260) ** 2)) + 40 * Math.exp(-(((x - 1860) / 240) ** 2)) + 4 * noise1(x * .05) : 9 + 11 * Math.abs(noise1(x * .045 + 2)) + 9 * Math.abs(noise1(x * .11)) + 14 * clamp(noise1(x * .008 + 9));
function land(x, hy, dawn, t) {
  const col = dawn ? [['#a884c8', '#ffb9a0'], ['#7a5fa8', '#c98aa8'], ['#33295f', '#4a3a78']] : [['#24509c', '#6da0e0'], ['#122f6a', '#2f5fae'], ['#071433', '#0c1f4a']];
  for (let k = 0; k < 3; k++) { const p = new Path2D(); p.moveTo(-10, hy + 4); for (let X = -10; X <= W + 10; X += 6) p.lineTo(X, hy - ridge(X, k)); p.lineTo(W + 10, hy + 4); p.closePath(); x.fillStyle = lin(x, 0, hy - [250, 80, 30][k], 0, hy, [[0, col[k][0]], [1, col[k][1]]]); x.fill(p); if (k === 0) clip(x, p, () => { x.fillStyle = rgba(dawn ? '#ffd0a0' : '#8db6f2', .35); for (const [cx, w, h] of [[470, 92, 205], [300, 100, 165], [655, 104, 172]]) x.fill(polyPath([[cx, hy - h - 130], [cx + w * 1.5, hy - 20], [cx + w * .55, hy - 20], [cx + w * .20, hy - h * .5], [cx + w * .30, hy - h * .8]])); }); }
  const r = rng(77); for (let i = 0; i < 46; i++) { const X = r() * W, w = 2 + r() * 4; x.fillStyle = rgba('#ffd48a', (.35 + .5 * r()) * (dawn ? .5 : 1)); x.fillRect(X, hy - 5 - r() * 9, w, 3); }
}
// lotus lanterns close to the lens
function lotus(x, X, Y, s, t, ph, up) { x.save(); x.translate(X, Y); x.rotate(.05 * Math.sin(t * 1.3 + ph)); x.scale(s, s); x.globalCompositeOperation = 'lighter'; x.fillStyle = rad(x, 0, -16, 0, 120, [[0, rgba('#ff9b3d', .20 * up)], [1, rgba('#ff7a20', 0)]]); x.fillRect(-120, -136, 240, 240); x.globalCompositeOperation = 'source-over'; const pet = (a, l, w, lit, shd) => { x.save(); x.rotate(a); const p = curvePath([[0, 4], [-w, -l * .42], [-w * .55, -l * .82], [0, -l], [w * .55, -l * .82], [w, -l * .42]], true, .5); cel(x, p, lit, shd, -3, 5, '#5a1838', 1.6); x.restore(); };
  for (const a of [-.95, .95, -.5, .5, 0]) pet(a, 52, 13, '#ff9fb8', '#d84f86'); x.fillStyle = rad(x, 0, -18, 0, 30, [[0, rgba('#fff6d0', up)], [.5, rgba('#ffc35a', .9 * up)], [1, rgba('#ff9a3a', 0)]]); x.fillRect(-32, -50, 64, 60); for (const a of [-1.32, 1.32, -.78, .78, -.26, .26]) pet(a, 36, 11, '#ffc4d2', '#ee6f9c'); x.fillStyle = '#2f7a56'; x.beginPath(); x.ellipse(0, 4, 44, 9, 0, 0, TAU); x.fill(); x.strokeStyle = '#0d3a33'; x.lineWidth = 1.6; x.stroke(); x.restore(); }
// a flat shape in the world, cut at the lens before it is projected
function flat(c, P, n = .08) { const q = P.map(([X, Y, Z]) => { const d = [X - c.pos.x, Y - c.pos.y, -Z - c.pos.z], o = a => a.x * d[0] + a.y * d[1] + a.z * d[2]; return [o(c.x), o(c.y), -o(c.z)]; }), o = []; q.forEach((a, i) => { const b = q[(i + 1) % q.length]; if (a[2] > n) o.push(a); if ((a[2] > n) !== (b[2] > n)) { const t = (n - a[2]) / (b[2] - a[2]); o.push([lerp(a[0], b[0], t), lerp(a[1], b[1], t), n]); } }); return o.length > 2 ? polyPath(o.map(p => [W / 2 + p[0] / (p[2] * c.tanF) * H / 2, H / 2 - p[1] / (p[2] * c.tanF) * H / 2])) : null; }
function pier(x, c, dawn, k) {
  const hw = .62, z1 = 5.0, lit = dawn ? '#f3bfa0' : '#4a68b0', mid = dawn ? '#c9949c' : '#2c468c', dk = dawn ? '#5a4478' : '#0d1c46', ln = dawn ? '#33235a' : '#060f2a', put = (P, col) => { const p = flat(c, P); if (p) { x.fillStyle = col; x.fill(p); } return p; };
  for (const Z of [4.9, 3.4, 2.2]) for (const s of [-1, 1]) { const X = PIER(Z) + s * hw * .92, p = flat(c, [[X - .06, DECK, Z], [X + .06, DECK, Z], [X + .06, -.35, Z], [X - .06, -.35, Z]]); if (p) cel(x, p, mid, dk, -4, 0, ln, 2); }
  put([[PIER(z1) - hw, DECK - .10, z1], [PIER(.95) - hw, DECK - .10, .95], [PIER(.95) - hw, DECK, .95], [PIER(z1) - hw, DECK, z1]], dk);
  for (let Z = z1; Z > .95; Z -= .22) { const g = .018, Y = Z - .22 + g, p = put([[PIER(Z) - hw, DECK, Z], [PIER(Z) + hw, DECK, Z], [PIER(Y) + hw, DECK, Y], [PIER(Y) - hw, DECK, Y]], (Math.round(Z / .22) % 3) ? mid : mixHex(mid, lit, .35)); if (!p) continue; x.strokeStyle = ln; x.lineWidth = 2; x.stroke(p); const e = [-hw, hw].map(h => CL.project(c, { x: PIER(Z) + h, y: DECK, z: -Z })); if (Math.min(e[0][2], e[1][2]) < .1) continue; x.strokeStyle = rgba(lit, .9); x.lineWidth = 2.4; x.beginPath(); x.moveTo(e[0][0], e[0][1]); x.lineTo(e[1][0], e[1][1]); x.stroke(); }
  // her shadow runs down the planks toward us
  const fade = 1 - smooth(inv(.15, .5, k)); if (fade <= 0) return; const L = [], Q = [], S = (v, w) => [HX - .255 * v + w, DECK, HZ0 + .05 - v], K = [[-.05, .08], [.06, .15], [.5, .17], [1.2, .20], [1.9, .22], [2.3, .15], [2.6, .11], [2.9, .12], [3.2, .10]]; for (const [v, w] of sample(K, 40)) { L.push(S(v, -w)); Q.unshift(S(v, w)); }
  const top = flat(c, [[PIER(z1) - hw, DECK, z1], [PIER(z1) + hw, DECK, z1], [PIER(.95) + hw, DECK, .95], [PIER(.95) - hw, DECK, .95]]), sh = flat(c, [...L, ...Q]), a = CL.project(c, { x: HX, y: DECK, z: -HZ0 }); if (top && sh) clip(x, top, () => { x.fillStyle = lin(x, a[0], a[1], a[0], a[1] + 330, dawn ? [[0, rgba('#4f2f78', .62 * fade)], [1, rgba('#4f2f78', .10 * fade)]] : [[0, rgba('#050d2c', .75)], [1, rgba('#050d2c', .10)]]); x.fill(sh); });
}
// nine Lạc birds cross the moon while the water keeps still
const WING = Array.from({ length: 9 }, (_, i) => ({ k: Math.ceil(i / 2), s: i % 2 ? 1 : -1, ph: i * 1.7 }));
function flock(x, t, m) {
  const u = (t - T(19) - .12) / 2.55; if (u > 0 && u < 1.3) for (const b of WING) { const at = v => { const q = v - .034 * b.k; return [lerp(400, W + 210, q), 644 - 520 * Math.max(0, q) ** 1.12 + b.s * b.k * 31 + 9 * Math.sin(t * 1.9 + b.ph)]; }, p = at(u), n = at(u + .01); if (p[0] > W + 130 || u - .034 * b.k < 0) continue; lac(x, p[0], p[1], 68 - 3 * b.k, Math.atan2(n[1] - p[1], n[0] - p[0]), t * 12.5 + b.ph); }
}
const HAND = { x: 0, y: 0 }, riseUp = t => 560 * (1 - E.outCubic(inv(A0 - .1, A0 + 1.25, t)));
// the light on her: from the moon or the sun behind; as she faces us it wraps round to her cheek
const KEY = { night: (c, t) => c.x.clone().multiplyScalar(.66).addScaledVector(c.y, .40).addScaledVector(c.z, -.58), dawn: (c, t) => { const k = smooth(inv(DAWN + .25, DAWN + .78, t)); return c.x.clone().multiplyScalar(lerp(.64, .60, k)).addScaledVector(c.y, lerp(.42, .46, k)).addScaledVector(c.z, lerp(-.60, .62, k)); } };
const quick = t => t > DAWN + .22 && t < DAWN + .66 ? 12 : t > DAWN - .04 && t < DAWN + .95 ? 7 : t > SH.LIFT - .1 && t < SH.UP + .1 ? 4 : 2;
export function her(t, target, dawn, lens = null) {
  const sw = smooth(inv(RISE + .3, DAWN, t)), yo = riseUp(t), k = near(t), lamp = t < SH.CATCH - 1.3 ? 0 : dawn ? 1.1 * Math.exp(-(t - DAWN) / .16) : lerp(.55, .85, smooth(inv(SH.CATCH - .5, SH.CATCH + .1, t))) * (1 + .12 * Math.sin(t * 7)) + 1.1 * sw;
  SH.figure(t, target, { cam, pal: dawn ? SH.MORN : SH.NIGHT, rim: dawn ? '#fff0c0' : '#eaf1ff', hi: dawn ? '#a58ae0' : '#4f74c8', hi2: dawn ? '#ffdcd6' : '#b9cffb', L: dawn ? KEY.dawn : KEY.night, n: quick(t), open: t > DAWN ? lerp(.5, .32, k) / 60 : .5 / 60, focus: k > .02 ? q => [...SH.headAt(q), lerp(1.35, .36, smooth(k))] : null, rimA: lerp(.65, .35, k), lens, lamp, off: [0, yo], tint: dawn ? SH.MTINT : SH.NTINT, tag: dawn ? 'morn' : 'night', N: k > .3 ? 2048 : 1024, grade: dawn ? [1.0, .1, .30 * (1 - k)] : [1.0, .1, .42], gradeC: dawn ? [.86, .78, .98] : [.66, .74, 1], over: lerp(.3, .36, k) });
}
// the one light: a warm ember with a halo; while it falls it leaves a few sparks
function ember(x, t, c) {
  if (t < SH.CATCH - 1.56 || t > DAWN + .22) return; const at = q => CL.project(c, SH.toWorld(SH.light(q))), p = at(t), u = clamp((SH.CATCH - t) / 1.55), sw = smooth(inv(RISE + .3, DAWN, t)), pop = hit(t, SH.CATCH, .16), out = 1 - inv(DAWN, DAWN + .22, t), r = (9 + 4 * pop + 9 * sw + 1.2 * Math.sin(t * 11)) * (u > 0 ? 1 - .25 * u : 1);
  x.save(); x.globalAlpha = out; if (u > 0) for (let i = 1; i < 12; i++) { const q = t - i * .035, s = at(q), a = (1 - i / 12); if (q < SH.CATCH - 1.55) break; x.fillStyle = rgba(i % 2 ? '#ffb84a' : '#fff1c4', .75 * a); x.beginPath(); x.arc(s[0] + 5 * Math.sin(i * 2.4), s[1] - 2 * i, 4.2 * a + .5, 0, TAU); x.fill(); }
  const h = (70 + 50 * pop + 150 * sw) * (1 + .05 * Math.sin(t * 9)); x.fillStyle = rad(x, p[0], p[1], 0, h, [[0, rgba('#ffb040', .85)], [.25, rgba('#ff9a30', .42)], [1, rgba('#ff8a20', 0)]]); x.beginPath(); x.arc(p[0], p[1], h, 0, TAU); x.fill();
  star4(x, p[0], p[1], r * (3.6 + 2.5 * pop + 3 * sw), '#ffdf8a', .5 + t * .7, .10); x.fillStyle = '#ffb02e'; x.beginPath(); x.arc(p[0], p[1], r * 1.28, 0, TAU); x.fill(); x.fillStyle = '#fffbe8'; x.beginPath(); x.arc(p[0], p[1], r, 0, TAU); x.fill();
  if (pop > .03 && t >= SH.CATCH) { const e = (t - SH.CATCH) / .4, k = E.outCubic(clamp(e)); x.strokeStyle = rgba('#ffe2a0', 1 - clamp(e)); x.lineWidth = 6 * (1 - clamp(e)); x.beginPath(); x.ellipse(p[0], p[1] + 8, 16 + 80 * k, (16 + 80 * k) * .36, 0, 0, TAU); x.stroke(); }
  x.restore();
}
// petals between us and her, out of focus
export function drift3(t, target, k, put = null) { const l = layer('ptn'); petals(l.ctx, t, true, k); const a = G.p1 ||= newRT(), b = G.p2 ||= newRT(); clear(a, 0, 0); blit(l, a); soft(a.texture, b, 6.5); put ? put(b.texture) : copy(b.texture, target, { alpha: true }); }
export function scene(t, target, dawn, { figure = true, fore = true } = {}) {
  const c = cam(t), k3 = cam3(c), m = moonAt(t, c), fl = 540 / c.tanF, zoom = fl / FL, pal = dawn ? CL.PAL.morn : CL.PAL.night, sun = dirOf(c, m.x, m.y), hz = CL.project(c, { x: c.pos.x, y: c.pos.y, z: c.pos.z - 1e5 })[1], in0 = smooth(inv(A0, A0 + .5, t)), U = G.a, k = near(t);
  { const q = CL.project(c, SH.toWorld(SH.light(t))); HAND.x = q[0]; HAND.y = q[1]; }
  CL.sky(c, pal, { sun, sky: { sunSize: 0, stars: dawn ? 0 : 1.7 * in0, streak: dawn ? .5 : .10, time: t, halo: dawn ? 1.1 : .55 } }, U);
  if (in0 < 1) { const l = layer('lk0'), x = l.ctx; x.fillStyle = rad(x, W / 2 + 380, H * .48, 60, 1250, [[0, '#0d2f6c'], [.6, '#0a1c42'], [1, '#050d22']]); x.fillRect(0, 0, W, H); blit(l, U, { a: 1 - in0 }); }
  const gc = SW.globeCam(T(17, 2)), oC = [(m.x - 960) / 540, (540 - m.y) / 540, 0], oR = m.r / 540 * .985; SW.orb(U, gc, { C: oC, R: oR, moon: smooth(inv(A0 + .05, A0 + .75, t)), sunk: dawn ? 1 : 0, spin: SW.spinAt(t), tilt: SW.tiltAt(t) });
  if (t > A0 + .3) CL.clouds(c, pal, { sun: SUN0, w: k > .6 ? 960 : 1440, fogD: .0004, rim: dawn ? .8 : .55, puff: .5, bias: dawn ? .04 : .02, baseY: 4, baseH: 90, a: smooth(inv(A0 + .3, A0 + 1.1, t)) }, CLD, U);
  if (hz < H + 260) { const l = layer('land'), x = l.ctx; flock(x, t, m); x.translate(m.x - 1349 * zoom, hz * (1 - zoom)); x.scale(zoom, zoom); land(x, hz, dawn, t); blit(l, U); }
  const B = k > .01 ? (G.d2 ||= newRT()) : target;
  copy(U.texture, B); if (hz < H) pass(set(WAT, { t: U.texture, hy: 1 - hz / H, time: t, eh: c.pos.y * fl / H, ww: W / fl, m: [m.x / W, 1 - m.y / H], gl: dawn ? 1.2 : 1, deep: dawn ? [.42, .27, .52] : [.015, .05, .17], spk: dawn ? [1.0, .72, .42] : [.75, .85, 1.0] }), B);
  lights(t, c, k3, m, B, dawn);
  const l = layer('lkfg'), x = l.ctx, yo = riseUp(t); x.translate(0, yo); if (hz < H + 200) { for (const q of NEAR) { const on = smooth(inv(0, 1, (t - arrive(q)) / .25)) * (1 - smooth(inv(RISE, RISE + .5, t)) * .75); if (on <= 0) continue; const p = CL.project(c, { x: q.X + drift(q, t), y: .02, z: -q.Z }), s = .30 * fl / p[2] / 100; if (s < .05 || p[2] < .4) continue; lotus(x, p[0], p[1], s, t, q.p, on); } pier(x, c, dawn, k); }
  blit(l, B); if (B !== target) { const r = 34 * smooth(k) ** 1.5; r > .5 ? soft(B.texture, target, r) : copy(B.texture, target); }
  if (k > .25) { const l = layer('ptl'); petals(l.ctx, t, false, smooth(inv(.25, .8, k))); blit(l, target); }
  if (figure) { her(t, target, dawn); const l = layer('emb'), x = l.ctx; x.translate(0, yo); ember(x, t, c); blit(l, target); } if (fore && k > .25) drift3(t, target, smooth(inv(.25, .8, k)));
  return { c, m, hz, k };
}
const drift = (q, t) => .035 * q.Z * Math.sin(t * .35 + q.p), arrive = q => A0 + .15 + .55 * q.a + 1.0 + .5 * q.b;
function lights(t, c, k3, m, target, dawn) {
  const { pos, col, sz } = PS, bau = amp('bau', t), un = (sx, sy, D) => { const u = (sx - W / 2) / 540 * c.tanF * D, v = (H / 2 - sy) / 540 * c.tanF * D; return [c.pos.x + c.x.x * u + c.y.x * v - c.z.x * D, c.pos.y + c.x.y * u + c.y.y * v - c.z.y * D, c.pos.z + c.x.z * u + c.y.z * v - c.z.z * D]; };
  for (let i = 0; i < NP; i++) {
    const q = L[i], j = i * 3, k = i * 4, t0 = A0 + .02 + .55 * q.a, u = clamp((t - t0) / (arrive(q) - t0)), e = E.inOutQuad(u), lx = q.X + drift(q, t), ly = .05 + .012 * Math.sin(t * 1.7 + q.p), lz = -q.Z; let px, R = 1, Gc, B, A; const D = 14;
    const pl = clamp(.135 * FL / q.Z, 2.4, 30) * (1 + .22 * Math.sin(t * 3 + q.p) * q.k + .35 * bau * (q.k > .5 ? 1 : 0));
    if (e < 1) { const g = SW.landAt(i, t), gx = m.x + g[0] * m.r, gy = m.y - g[1] * m.r, S = un(gx, gy, D), w = Math.sin(Math.PI * u); pos[j] = lerp(S[0], lx, e) + w * .9 * Math.sin(q.p + u * 5); pos[j + 1] = Math.max(.03, lerp(S[1], ly, e) + w * 1.0 * (q.c - .15)); pos[j + 2] = lerp(S[2], lz, e); px = lerp(9.6 + 6.9 * q.b ** 3, pl, e); const f = g[2] < 0 ? .06 : .05 + .95 * smooth(g[2] * 1.35), h = smooth(u * 2.2); A = lerp(.62 * 1.25 * f, .75, smooth(u * 3)); R = lerp(.60, 1, h); Gc = lerp(.84, .60, h); B = lerp(1, .22, h); const dep = c.pos.distanceTo(new THREE.Vector3(pos[j], pos[j + 1], pos[j + 2])); sz[i] = px * c.tanF * dep / 540; }
    else { pos[j] = lx; pos[j + 1] = ly; pos[j + 2] = lz; px = pl; Gc = lerp(.42, .66, q.c); B = lerp(.06, .24, q.c * q.c); A = lerp(.30, .85, q.k ** 2); sz[i] = px * c.tanF * (q.Z + c.pos.z) / 540; }
    if (t > RISE - .05) { const dl = .50 * clamp(Math.hypot(lx - HX, (q.Z - HZ0) * .25) / 16) + .28 * q.b, v = E.inOutCubic(clamp((t - RISE - dl) / .72)); if (v > 0) {
      const bl = t > DAWN ? E.outCubic(clamp((t - DAWN) / .6)) : 0, ph = q.p + (t - RISE) * (1.2 + 1.8 * (1 - q.a)) + 3.2 * (1 - v), rr = (70 + 1050 * q.a ** .85) * lerp(1.25, 1 - .10 * inv(DAWN - .4, DAWN, t), v) * (1 + 1.6 * bl), a2 = ph + Math.log(rr / 70) * 1.35, ex = Math.cos(a2) * rr, ey = Math.sin(a2) * rr * .56, cs = Math.cos(-.22), sn = Math.sin(-.22), S = un(HAND.x + ex * cs - ey * sn, HAND.y + ex * sn + ey * cs, D);
      pos[j] = lerp(pos[j], S[0], v); pos[j + 1] = Math.max(.03, lerp(pos[j + 1], S[1], v)); pos[j + 2] = lerp(pos[j + 2], S[2], v); const dep = -(((pos[j] - c.pos.x) * c.z.x + (pos[j + 1] - c.pos.y) * c.z.y + (pos[j + 2] - c.pos.z) * c.z.z)); px = lerp(px, 7 + 15 * q.k ** 4 + 5 * Math.sin(t * 9 + q.p), v); sz[i] = px * c.tanF * Math.max(.5, dep) / 540; Gc = lerp(Gc, .84, v * q.c); B = lerp(B, .60, v * q.c); A = lerp(A, .9, v) * (1 - bl); } }
    col[k] = R; col[k + 1] = Gc; col[k + 2] = B; col[k + 3] = A;
  }
  PS.draw(k3, target, { mirror: true, a: dawn ? .10 : .20, k: 1.25 }); PS.draw(k3, target, { a: dawn ? .6 : 1 });
}
// "7 500" waits for its dot: a falling star brings it, and the dot stays lit like one more lantern
const LAND = T(18, 3), DOT = () => { const g = Ty.run('7.500', 'dela', 236, -8).glyphs[1]; return [106 + g.x + g.cx, 306 + g.cy]; };
// tapered ribbon along points, thin and clear at the far end
function tail(x, P, w, c) {
  const n = P.length - 1, L = [], R = []; P.forEach(([px, py], i) => { const a = P[Math.max(0, i - 1)], b = P[Math.min(n, i + 1)], dx = b[0] - a[0], dy = b[1] - a[1], m = Math.hypot(dx, dy) || 1, h = w / 2 * (i / n) ** 1.15; L.push([px - dy / m * h, py + dx / m * h]); R.unshift([px + dy / m * h, py - dx / m * h]); });
  x.fillStyle = lin(x, ...P[0], ...P[n], [[0, rgba(c, 0)], [.55, rgba(c, .85)], [1, c]]); x.fill(polyPath([...L, ...R]));
}
function number(x, t) {
  const d = t - LAND, k = d > 0 ? 9 * Math.exp(-d * 9) * Math.sin(d * 34) : 0;
  roll(x, t, [['7.500', T(18), RISE - .1], ['1', RISE + .02]], 'dela', 236, 106, 306 + k, { track: -8, step: .05, fill: (i, g) => g.ch === '.' ? '#F8B040' : '#ffffff', each: (c, g) => {
    if (g.ch !== '.') return true; if (d <= 0) return false; const s = 1 + .75 * Math.exp(-d * 9) * Math.cos(d * 30); c.translate(g.cx, g.cy); c.scale(s, s); c.translate(-g.cx, -g.cy);
  } });
  const [X, Y] = DOT(), at = u => { const v = 1 - u; return [v * v * 1250 + 2 * v * u * (X + 90) + u * u * X, v * v * -24 + 2 * v * u * 6 + u * u * Y]; };
  if (d > -.62 && d <= .10) { // the fall: slow to notice, fast to land
    const h = d > 0 ? .84 - 1.4 * d : E.inQuad(clamp((d + .62) / .62)), g = Math.min(h - .01, E.inQuad(clamp((d + .44) / .62))), n = 26, P = Array.from({ length: n + 1 }, (_, i) => at(lerp(g, h, i / n))), a = P[n];
    const f = 1 - Math.max(0, d) / .10; tail(x, P, 40 * f, '#0b1c40'); tail(x, P, 28 * f, '#F8B040'); if (d <= 0) tail(x, P.slice(8), 11, '#FFF3CF');
    if (d <= 0) { const s = clamp((d + .62) / .12); star4(x, a[0], a[1], 66 * s, '#0b1c40', t * 5, .30); star4(x, a[0], a[1], 54 * s, '#F8B040', t * 5, .26); star4(x, a[0], a[1], 30 * s, '#ffffff', t * 5, .34); }
  }
  for (let i = 0; i < 9; i++) { // glints shaken loose along the way
    const h = .30 + .07 * i, u = (d + .62 * (1 - Math.sqrt(h))) / .55; if (u <= 0 || u >= 1) continue; const [px, py] = at(h), a = i * 2.4;
    star4(x, px + Math.cos(a) * 46 * E.outCubic(u), py + Math.sin(a) * 26 * E.outCubic(u) + 60 * u * u, (12 + 7 * (i % 3)) * Math.sin(Math.PI * u ** .6), i % 2 ? '#FFE3A0' : '#ffffff', a + u * 2, .18);
  }
  if (d > 0 && d < .6) { const u = d / .6, e = E.outCubic(u); for (const [c, w] of [['#0b1c40', 12], ['#F8B040', 0]]) { // cel style: the burst gets thinner, never pale
      const lw = 15 * (1 - e) ** 1.1 + (w && u < .8 ? w * (1 - u) : 0); if (lw > .3) { x.strokeStyle = c; x.lineWidth = lw; x.beginPath(); x.arc(X, Y, lerp(24, 142, e), 0, TAU); x.stroke(); }
      for (let i = 0; i < 9; i++) { const a = i / 9 * TAU + .3, r0 = lerp(34, 168, E.inOutQuad(u)) - w * .3, r1 = lerp(52, 214 + 34 * Math.sin(i * 2.1), e) + w * .3, b = (13 * (1 - u) + w * (1 - u) * .8) / 2, C = Math.cos(a), S = Math.sin(a); if (r1 > r0) { x.fillStyle = c; x.fill(polyPath([[X + C * r0, Y + S * r0], [X + C * (r0 + (r1 - r0) * .35) - S * b, Y + S * (r0 + (r1 - r0) * .35) + C * b], [X + C * r1, Y + S * r1], [X + C * (r0 + (r1 - r0) * .35) + S * b, Y + S * (r0 + (r1 - r0) * .35) - C * b]])); } }
    } }
}
export function draw(t, target) {
  const dawn = t >= DAWN - .001, R = dawn ? E.outCubic(clamp((t - DAWN) / .62)) * 1.75 : 0;
  if (!dawn) scene(t, target, false); else if (R > 1.72) scene(t, target, true); else { scene(t, G.b, true); scene(t, G.scene === target ? (G.c2 ||= newRT()) : G.scene, false); pass(set(MIX, { a: G.c2.texture, b: G.b.texture, c: [HAND.x / W, 1 - HAND.y / H], r: R, k: 1 - inv(DAWN + .25, DAWN + .62, t) }), target); }
  const l = layer('lktx'), x = l.ctx, out = 1 - inv(DAWN - .06, DAWN + .10, t); if (out > 0) { x.globalAlpha = out; number(x, t); roll(x, t, [['SINH VIÊN, HỌC VIÊN', T(18) + .16, T(19) - .10], ['NGỌN ĐÈN', T(19) + .02, RISE - .25], ['BẦU TRỜI', RISE + .12]], 'black', 73, 116, 408, { fill: '#F8B040', stroke: rgba('#0a1c42', .55), lw: 10, track: 1, step: .012 }); blit(l, target); }
  const sw = t > RISE ? inv(RISE, DAWN, t) : 0, fl = dawn ? hit(t, DAWN, .085) : 0;
  return { bloom: dawn ? .34 : .55 + .25 * sw, th: .96, vig: .24, ca: .05 + .5 * fl, zb: .10 * sw ** 3 * (dawn ? 0 : 1) + .08 * fl, cen: [HAND.x / W || .7, HAND.y / H || .3], gain: [1 + 1.9 * fl, 1 + 1.45 * fl, 1 + .8 * fl], flash: [1, .95, .80, .97 * fl ** 3], grain: .024 };
}
const newRT = () => new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType, depthBuffer: true });
