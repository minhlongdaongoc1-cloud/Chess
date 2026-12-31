// S6 SÁNG TẠO + S7 CÙNG THẾ GIỚI (bars 12.4-16): the page's 7,500 dots lift off and become, in turn, everything the school makes, then the world.
import { T, W, H, BEAT, TAU, clamp, lerp, inv, E, seg, spring, hit, keys, smooth, smoother, rng, noise1, fbm1, spec, amp, C, rgba, shake, mixHex } from '../core.js';
import { THREE, G, layer, blit, mat, set, pass, OVER, NOISE } from '../gl.js';
import { camera, project } from '../clouds.js'; import { cam3 } from '../world.js'; import { particles, NP } from '../parts.js'; import { dots, page, LIFT } from './manga.js'; import { gear, PAPER, PG, K } from '../manga.js'; import { lac } from '../lac.js';
import { polyPath, clip, lin, rad, star4, ink, focusLines } from '../draw.js'; import * as Ty from '../type.js';
const V = (x, y, z) => new THREE.Vector3(x, y, z), D2 = Math.PI / 180, S6 = T(13), S7 = T(15), S8 = T(17);
let PS, F = {}, R0, GLB, dk;
export const CAMZ = 3.2, FOV = 2 * Math.atan(1 / CAMZ) / D2;
const order = a => { const n = a.length / 4, id = [...Array(n).keys()].sort((i, j) => (a[i * 4] * 1.0 + a[i * 4 + 1] * .35) - (a[j * 4] * 1.0 + a[j * 4 + 1] * .35)), o = new Float32Array(n * 4); id.forEach((s, d) => o.set(a.subarray(s * 4, s * 4 + 4), d * 4)); return o; };
// sample a flat drawing: edges first, so silhouettes stay crisp
function flat(fn, w, h, depth, edge = .55, sc = 1, seed = 1) {
  const c = document.createElement('canvas'); c.width = w; c.height = h; const x = c.getContext('2d', { willReadFrequently: true }); x.translate(w / 2, h / 2); fn(x); const d = x.getImageData(0, 0, w, h).data, A = (i, j) => i < 0 || j < 0 || i >= w || j >= h ? 0 : d[(j * w + i) * 4 + 3] > 127, ed = [], fi = [];
  for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) if (A(i, j)) { const g = d[(j * w + i) * 4] > 200 && d[(j * w + i) * 4 + 2] < 120 ? 1 : 0; (A(i - 1, j) && A(i + 1, j) && A(i, j - 1) && A(i, j + 1) ? fi : ed).push([i, j, g]); }
  const r = rng(seed), o = new Float32Array(NP * 4), ne = ed.length ? Math.round(NP * edge) : 0; for (let k = 0; k < NP; k++) { const L = k < ne ? ed : fi, m = k < ne ? ne : NP - ne, q = L[Math.min(L.length - 1, Math.floor((k < ne ? k : k - ne) / m * L.length + r() * L.length / m))]; o.set([(q[0] + r() - w / 2) / (h / 2) * sc, -(q[1] + r() - h / 2) / (h / 2) * sc, depth * (k < ne ? r() * 2 - 1 : r() < .5 ? 1 : -1), q[2]], k * 4); } return order(o);
}
function build() {
  const r = rng(11), O = () => new Float32Array(NP * 4); let o;
  // bulb: a lathe with a live filament
  o = O(); for (let k = 0; k < NP; k++) { const a = r() * TAU, u = r(); let y, R, g = 0, z = 1; if (k < NP * .62) { const v = u ** .9; y = lerp(.74, -.30, v); R = v < .62 ? .47 * Math.sqrt(Math.max(0, 1 - ((y - .27) / .47) ** 2)) : lerp(.455, .185, smooth((v - .62) / .38)); } else if (k < NP * .84) { y = lerp(-.32, -.66, u); R = .185 + .018 * Math.sin(y * 92); g = 1; } else if (k < NP * .97) { const s = u * 7 * TAU; y = .16 + .05 * Math.sin(s) + .10 * (1 - Math.abs(u * 2 - 1)); o.set([(u - .5) * .36, y, .05 * Math.cos(s), 1], k * 4); continue; } else { y = lerp(-.30, .16, u); o.set([(r() < .5 ? -1 : 1) * lerp(.05, .18, u), y, 0, 1], k * 4); continue; } o.set([Math.cos(a) * R, y, Math.sin(a) * R, g], k * 4); } F.bulb = order(o);
  F.gear = flat(x => { x.fillStyle = '#ffffff'; x.fill(gear(-70, 40, 270, 12, .13, .40), 'evenodd'); x.fillStyle = '#F8B040'; x.fill(gear(272, -150, 170, 8, .10, .42), 'evenodd'); }, 1000, 760, .10, .6, 1.02, 3);
  o = O(); for (let k = 0; k < NP; k++) { const s = k % 2 ? 1 : -1; if (k < NP * .66) { const u = r(), a = u * 3.1 * TAU, q = .030 * Math.sqrt(r()), b = r() * TAU; o.set([lerp(-1.18, 1.18, u), s * Math.sin(a) * .40 + Math.cos(b) * q, s * Math.cos(a) * .40 + Math.sin(b) * q, s > 0 ? 1 : 0], k * 4); } else { const n = Math.floor(r() * 32), u = (n + .5) / 32, a = u * 3.1 * TAU, v = r() * 2 - 1; o.set([lerp(-1.18, 1.18, u), v * Math.sin(a) * .40, v * Math.cos(a) * .40, v > 0 ? 1 : 0], k * 4); } } F.dna = order(o);
  F.chip = flat(x => { x.lineJoin = 'round'; x.lineWidth = 11; x.strokeStyle = '#ffffff'; const p = new Path2D(); for (const s of [0, 1, 2, 3]) for (let i = -3; i <= 3; i++) { const q = new DOMMatrix().rotate(s * 90), at = (a, b) => { const v = q.transformPoint(new DOMPoint(a, b)); return [v.x, v.y]; }, k = i * 52, out = 300 + 28 * (Math.abs(i) % 2), e = k + Math.sign(i) * 34 * (Math.abs(i) > 1 ? 1 : 0); const a = at(k, 200), b = at(k, 240), c = at(e, 275), d = at(e, out); p.moveTo(...a); p.lineTo(...b); p.lineTo(...c); p.lineTo(...d); x.fillStyle = '#F8B040'; x.beginPath(); x.arc(...at(e, out + 10), 13, 0, TAU); x.fill(); } x.stroke(p); x.beginPath(); x.roundRect(-196, -196, 392, 392, 26); x.fillStyle = '#ffffff'; x.fill(); x.globalCompositeOperation = 'destination-out'; x.beginPath(); x.roundRect(-172, -172, 344, 344, 16); x.fill(); x.globalCompositeOperation = 'source-over'; const g = Ty.run('iS', 'black', 250); x.save(); x.translate(-g.w / 2, 90); x.fillStyle = '#F8B040'; for (const q of g.glyphs) { x.save(); x.translate(q.x, 0); x.fill(q.p); x.restore(); } x.restore(); }, 1000, 760, .05, .6, 1.06, 4);
  o = O(); for (let j = 0; j < 75; j++) for (let i = 0; i < 100; i++) { const k = j * 100 + i; o.set([(i / 99 - .5) * 4.6, -.34, (j / 74 - .62) * 4.4, 0], k * 4); } F.wave = o;
  F.word = flat(x => { x.fillStyle = '#ffffff'; const g = Ty.run('SÁNG TẠO', 'dela', 236, -2); x.translate(-g.w / 2, 60); g.glyphs.forEach((q, i) => { x.save(); x.translate(q.x, 0); x.fillStyle = i > 4 ? '#F8B040' : '#ffffff'; x.fill(q.p); x.restore(); }); }, 1920, 1080, .0, .40, 1, 5);
}
const LL = (lon, lat, R = 1) => [Math.cos(lat * D2) * Math.sin(lon * D2) * R, Math.sin(lat * D2) * R, Math.cos(lat * D2) * Math.cos(lon * D2) * R];
export const HN = [105.85, 21.03];
const UNI = [[121.3, 25.0, 'LUNGHWA', T(15, 2)], [101.67, 3.15, 'HELP', T(15, 3)], [37.7, 55.75, 'MPEI MOSCOW', T(15, 4)], [.06, 51.5, 'EAST LONDON', T(15, 4) + BEAT / 2], [-1.55, 47.2, 'NANTES', T(16)], [-77.1, 42.6, 'KEUKA', T(16) + BEAT / 2], [-85.97, 31.8, 'TROY', T(16, 2)]];
export const GR = .80, GC = [.72, -.03, 0];                      // globe radius and centre, right of frame
export const spinAt = t => keys(t, [[T(14, 3), -60], [S7, -96, E.outCubic], [T(15, 3), -92, E.inOutSine], [T(16, 1), -40, E.inOutSine], [T(16, 3), 34, E.inOutCubic], [S8, 52, E.outSine]]) * D2;
const TILT = t => keys(t, [[S7, .28], [T(16), .44, E.inOutSine], [S8, .40, E.inOutSine]]);
export function turn(p, a, b) { const c = Math.cos(a), s = Math.sin(a), x = p[0] * c + p[2] * s, z = -p[0] * s + p[2] * c, d = Math.cos(b), e = Math.sin(b); return [x, p[1] * d - z * e, p[1] * e + z * d]; }
let ready; export const init = () => ready ||= setup();
async function setup() {
  PS = particles(); build(); dk = dots(); const land = await (await fetch('/film/assets/land.json')).json(); const o = new Float32Array(NP * 4); land.forEach(([a, b], i) => o.set([...LL(a, b), 0], i * 4)); F.globe = o; const r = rng(8); R0 = Array.from({ length: NP }, () => [r(), r(), r(), r()]);
  GLB = mat(`uniform mat3 cam;uniform vec3 ro,C;uniform float tanF,R,a,spin,tilt,moon,sunk;${NOISE}void main(){vec2 uv=vUv*2.-1.;vec3 rd=normalize(cam*vec3(uv.x*tanF*16./9.,uv.y*tanF,-1.));vec3 oc=ro-C;float b=dot(oc,rd),c=dot(oc,oc)-R*R,d=b*b-c;float gl=0.;float m=sqrt(max(0.,dot(oc,oc)-b*b));gl=exp(-max(0.,m-R)*9.)*step(0.,-b)*mix(1.,mix(.10,1.,smoothstep(-.34,.42,uv.y)),moon*(1.-sunk));vec3 col=vec3(0);float al=0.;if(d>0.){vec3 p=ro+rd*(-b-sqrt(d));vec3 n=(p-C)/R;float f=pow(clamp(1.-dot(n,-rd),0.,1.),2.6);float l=clamp(dot(n,normalize(vec3(-.5,.6,.65))),0.,1.);vec3 q=vec3(n.x,n.y*cos(-tilt)-n.z*sin(-tilt),n.y*sin(-tilt)+n.z*cos(-tilt));float lon=atan(q.x,q.z)-spin,lat=asin(clamp(q.y,-1.,1.));vec2 g=abs(fract(vec2(lon,lat)/.2617994+.5)-.5);float gr=smoothstep(.030,.012,min(g.x*cos(lat),g.y));col=mix(vec3(.02,.06,.17),vec3(.07,.24,.52),smoothstep(.25,.95,l))+vec3(.10,.30,.60)*gr*.35+vec3(.45,.78,1.)*f*.95;
    if(moon>0.){float cr=fbm(n.xy*2.3+4.),k=fbm(n.xy*7.+9.);vec3 mc=mix(vec3(1.0,.97,.86),vec3(.80,.80,.84),smoothstep(.46,.62,cr)*.75+smoothstep(.6,.75,k)*.25)*(.80+.13*l);col=mix(col,mc,moon);}al=1.;}
    col=mix(col,vec3(1.06,.97,.76),sunk);col=mix(mix(vec3(.20,.50,.95),vec3(1.,.93,.75),moon),vec3(1.3,.74,.34),sunk)*gl*mix(mix(.55,.34,moon),.36,sunk)*(1.-al)+col*al;gl_FragColor=vec4(col*a,max(al,gl*.0)*a);}`, { cam: new THREE.Matrix3(), ro: V(0, 0, 3), C: V(...GC), tanF: .5, R: GR, a: 1, spin: 0, tilt: 0, moon: 0, sunk: 0 }, OVER);
}
export const orb = (target, c, o) => pass(set(GLB, { cam: c.m3, ro: c.pos, tanF: c.tanF, a: 1, moon: 0, sunk: 0, ...o }), target);
export const landAt = (i, t) => { const a = F.globe, j = i * 4; return turn([a[j], a[j + 1], a[j + 2]], spinAt(t), TILT(t)); }; export const tiltAt = t => TILT(t);
const SEQ = [['bulb', S6, 'Ý TƯỞNG'], ['gear', S6 + BEAT, 'KỸ THUẬT'], ['dna', S6 + 2 * BEAT, 'KHOA HỌC'], ['chip', S6 + 3 * BEAT, 'CÔNG NGHỆ'], ['wave', S6 + 4 * BEAT, 'DỮ LIỆU'], ['word', S6 + 5 * BEAT, null], ['globe', S7, null]];
// orientation of each solid while it is on stage
const rotOf = (n, t, t0) => { const u = t - t0; return n === 'bulb' ? [u * 2.2, .10] : n === 'gear' ? [-.55 + u * .9, .30] : n === 'dna' ? [.22 - u * .5, .12] : n === 'chip' ? [.55 - u * .8, .50] : [0, 0]; };
export function formation(n, t, t0, i, out) {
  const a = F[n], j = i * 4; let x = a[j], y = a[j + 1], z = a[j + 2], g = a[j + 3];
  if (n === 'wave') { const d = Math.hypot(x, z * .8), b = clamp(Math.abs(x) / 2.3 * 7), h = .62 * spec(t, b * 1) * (.35 + .65 * Math.sin(z * 2.4 - t * 7 + x) ** 2) + .10 * Math.sin(x * 3 + t * 5) * Math.cos(z * 3 - t * 4); y += h; g = clamp(h * 2.2 - .25); }
  else if (n === 'dna') { const c = Math.cos(t * 3.4), s = Math.sin(t * 3.4), Y = y * c - z * s; z = y * s + z * c; y = Y; const q = turn([x, y, z], .30, 0); [x, y, z] = q; const e = -.34; const X = x * Math.cos(e) - y * Math.sin(e); y = x * Math.sin(e) + y * Math.cos(e); x = X; }
  else if (n === 'globe') { const q = turn([x, y, z], spinAt(t), TILT(t)); x = q[0] * GR * 1.004 + GC[0]; y = q[1] * GR * 1.004 + GC[1]; z = q[2] * GR * 1.004 + GC[2]; }
  else if (n !== 'word') { if (n === 'gear') { const c = -.0 + (t - t0) * 0; } const [p, q] = rotOf(n, t, t0), r = turn([x, y, z], p, q); x = r[0]; y = r[1]; z = r[2]; }
  out[0] = x; out[1] = y; out[2] = z; out[3] = g; return out;
}
const a = [0, 0, 0, 0], b = [0, 0, 0, 0];
export const globeCam = t => { const s = shake(t, S6 + clamp(Math.floor((t - S6) / BEAT), 0, 7) * BEAT, .02, .1, 14); return camera(V(s[0], s[1], CAMZ), V(0, 0, 0), FOV); };
export function draw(t, target) {
  const c = globeCam(t), k3 = cam3(c), dark = E.inOutCubic(inv(LIFT + .10, S6 + .02, t));
  // ---- ground
  const l = layer('swbg'), x = l.ctx; x.fillStyle = PAPER; x.fillRect(0, 0, W, H);
  if (t < LIFT + .16) { x.save(); x.globalAlpha = 1 - smooth(inv(LIFT, LIFT + .15, t)); const s = W / PG.w * (1.012 + .02 * inv(LIFT, S6, t)); x.translate(W / 2, H / 2); x.scale(s, s); x.translate(-PG.w / 2, -PG.h / 2); page(x, t, 5); x.restore(); }
  const n = clamp(Math.floor((t - S6 + .02) / BEAT), 0, 8), glob = smooth(inv(S7 - .3, S7, t)); if (dark > 0) { x.save(); x.beginPath(); x.arc(W / 2, H / 2, 1150 * dark, 0, TAU); x.clip(); const col = ['#123a7a', '#15407c', '#0f4a6e', '#1c3a86', '#0e3f78', '#143a80', '#143a80', '#0d2f6c', '#0d2f6c'][n]; x.fillStyle = rad(x, W / 2 + 380 * glob, H * .48, 60, 1250, [[0, col], [.6, '#0a1c42'], [1, '#050d22']]); x.fillRect(0, 0, W, H); }
  if (dark > 0) { const q = SEQ[Math.min(n, 5)]; if (n <= 4 && q[2]) { const u = (t - q[1] + .02) / BEAT, sl = E.outExpo(clamp(u * 1.8)), sz = 400, run = Ty.run(q[2], 'dela', sz, 0); x.translate(W / 2, H / 2); x.rotate(-.10); for (const r of [-1, 0, 1]) for (const m of [-1, 0, 1]) { const dir = r === 0 ? 1 : -1, X = m * (run.w + 130) - run.w / 2 + dir * (lerp(1100, 0, sl) - 150 * u), Y = r * 470 + 140; if (X > 1500 || X + run.w < -1500) continue; Ty.text(x, q[2], 'dela', sz, X, Y, { fill: r === 0 ? rgba('#2a62b8', .62) : null, stroke: r === 0 ? null : rgba('#6fa8f0', .34), lw: 3 }); } } x.restore(); }
  blit(l, target);
  if (glob > 0) { pass(set(GLB, { cam: c.m3, ro: c.pos, tanF: c.tanF, a: glob, spin: spinAt(t), tilt: TILT(t), moon: 0, sunk: 0, C: GC, R: GR * lerp(.6, 1, E.outBack(glob)) }), target); }
  // ---- the 7,500
  const { pos, col, sz } = PS; let s = 0; while (s < SEQ.length - 1 && t >= SEQ[s + 1][1] - .13) s++; const cur = SEQ[s], prev = s > 0 ? SEQ[s - 1] : null, asp = 16 / 9;
  for (let i = 0; i < NP; i++) {
    const r = R0[i], j = i * 3, q = i * 4; let X, Y, Z, g, size = .0125 + .009 * r[3] ** 3, al = .62; const gi = i % 100, gj = (i / 100) | 0;
    formation(cur[0], t, cur[1], i, b);
    if (!prev) { // off the page
      const px = ((gi + .5) / 100 - .5) * 2 * asp, py = -((gj + .5) / 75 - .5) * 2, e = E.inOutCubic(inv(LIFT + .10 + .12 * r[0], S6 + .06 + .05 * r[1], t)), up = Math.sin(Math.PI * e); X = lerp(px, b[0], e) + up * .35 * Math.sin(py * 3 + r[2] * 2); Y = lerp(py, b[1], e) + up * .30 * Math.cos(px * 2); Z = lerp(0, b[2], e) + up * (.3 + 1.2 * r[2]); g = b[3]; const d0 = dk[i]; size = lerp(.0275 * Math.sqrt(clamp(d0)) * 1.25, size, e); al = lerp(d0 > .06 ? 1 : 0, 1, e);
    } else {
      const u = inv(cur[1] - .13 + .05 * r[0], cur[1] + (s >= 5 ? .16 : .07) + .05 * r[1], t), e = E.inOutCubic(u); if (e < 1) { formation(prev[0], t, prev[1], i, a); const m = Math.sin(Math.PI * e), an = r[2] * TAU + e * 3; X = lerp(a[0], b[0], e) + m * .22 * Math.cos(an); Y = lerp(a[1], b[1], e) + m * .22 * Math.sin(an); Z = lerp(a[2], b[2], e) + m * (r[3] - .3) * .9; g = lerp(a[3], b[3], e); } else { X = b[0]; Y = b[1]; Z = b[2]; g = b[3]; }
    }
    if (cur[0] === 'word') size *= .92; if (cur[0] === 'globe') { size *= 1.06; const fz = (b[2] - GC[2]) / GR, f = fz < 0 ? .06 : .05 + .95 * smooth(fz * 1.35); al *= lerp(1, 1.25 * f, E.inOutCubic(inv(S7 - .05, S7 + .2, t))) * (1 + .8 * hit(t, S7, .3)); } else if (cur[0] === 'bulb' && b[3] < .5) al *= .42; else if (cur[0] === 'bulb') al *= 1.1; else if (cur[0] === 'wave') al *= .55 + .6 * b[3];
    pos[j] = X; pos[j + 1] = Y; pos[j + 2] = Z; sz[i] = size * 1.35; const tw = .85 + .15 * Math.sin(t * 11 + r[2] * 40); const ink0 = dark < 1 && !prev ? clamp(1.0 - inv(LIFT + .16 + .14 * r[1], S6, t) * 1.2) : 0;
    col[q] = lerp(lerp(.60, 1, g), .07, ink0); col[q + 1] = lerp(lerp(.84, .66, g), .08, ink0); col[q + 2] = lerp(lerp(1, .18, g), .12, ink0); col[q + 3] = al * tw;
  }
  if (t < S6 - .02) PS.draw(k3, target, { solid: true, k: .74 }); else PS.draw(k3, target, { k: 1.25 });
  // ---- lettering and routes
  const o = layer('swfg'), y = o.ctx; if (t > S6 + 5 * BEAT) statement(y, t); if (t > S7 - .02) world(y, t, c); blit(o, target);
  const bk = S6 + clamp(Math.floor((t - S6) / BEAT), -1, 7) * BEAT, hk = t >= S6 && t < S7 + .3 ? hit(t, bk, .09) : 0;
  return { bloom: lerp(.10, .70, dark), th: lerp(.99, .97, dark), vig: .16 + .1 * dark, ca: .06 + .6 * hk, zb: .035 * hk + (t > S7 - .3 && t < S7 ? .05 : 0), grain: .022 };
}
function statement(y, t) { // the number under SÁNG TẠO
  const u = seg(t, T(14, 3), T(14, 3) + .28, E.outExpo) * (1 - seg(t, S7 - .28, S7 - .10, E.inCubic)); if (u <= 0) return; const s = '1.300+', r = Ty.run(s, 'black', 104), str = 'CÔNG BỐ KHOA HỌC WoS / SCOPUS', q = Ty.run(str, 'bold', 50, 1), w = r.w + 34 + q.w, x0 = W / 2 - w / 2, yy = 760;
  clip(y, (() => { const p = new Path2D(); p.rect(x0 - 10, yy - 110, (w + 20) * u, 150); return p; })(), () => { Ty.text(y, s, 'black', 104, x0, yy, { fill: '#F8B040' }); Ty.text(y, str, 'bold', 50, x0 + r.w + 34, yy - 4, { track: 1, fill: '#ffffff' }); });
}
const slerp = (p, q, u) => { const d = clamp(p[0] * q[0] + p[1] * q[1] + p[2] * q[2], -1, 1), w = Math.acos(d), s = Math.sin(w) || 1e-6; return p.map((v, i) => (Math.sin((1 - u) * w) * v + Math.sin(u * w) * q[i]) / s); };
export function onGlobe(p, t, h = 0) { const q = turn(p, spinAt(t), TILT(t)), R = GR * (1 + h); return [q[0] * R + GC[0], q[1] * R + GC[1], q[2] * R + GC[2]]; }
function world(y, t, c) {
  const out = 1 - smooth(inv(S8 - .12, S8 + .10, t)), h = LL(...HN), P = q => project(c, { x: q[0], y: q[1], z: q[2] }), vis = q => { const n = [q[0] - GC[0], q[1] - GC[1], q[2] - GC[2]], l = Math.hypot(...n), v = [-q[0], -q[1], CAMZ - q[2]]; const s = (n[0] * v[0] + n[1] * v[1] + n[2] * v[2]) / Math.hypot(...v); return l > GR && (s > 0 || Math.sqrt(Math.max(0, l * l - s * s)) > GR * .995); };
  y.globalAlpha = out;
  for (const [lon, lat, name, at] of UNI) {
    const u = seg(t, at - .16, at + .20, E.inOutCubic); if (u <= 0) continue; const d = LL(lon, lat), dist = Math.acos(clamp(h[0] * d[0] + h[1] * d[1] + h[2] * d[2], -1, 1)), N = 60, lift = q => .02 + .34 * Math.sin(Math.PI * q) * Math.min(1, dist / 1.6); let last = null;
    y.lineCap = 'round'; for (let i = 0; i <= N * u; i++) { const q = i / N, w = onGlobe(slerp(h, d, q), t, lift(q)), p = P(w), ok = vis(w); if (last && ok) { const f = clamp(1 - (u - q) * .35 - Math.max(0, t - at - .5) * .25, .35, 1); y.strokeStyle = rgba('#F8B040', .30 * f); y.lineWidth = 13; y.beginPath(); y.moveTo(...last); y.lineTo(p[0], p[1]); y.stroke(); y.strokeStyle = rgba('#FFE9B0', f); y.lineWidth = 3.6; y.beginPath(); y.moveTo(...last); y.lineTo(p[0], p[1]); y.stroke(); } last = ok ? [p[0], p[1]] : null; }
    if (u < 1) { const w0 = onGlobe(slerp(h, d, u), t, lift(u)), w1 = onGlobe(slerp(h, d, Math.min(1, u + .02)), t, lift(Math.min(1, u + .02))), p = P(w0), q = P(w1); if (vis(w0)) { const dx = q[0] - p[0], fl = dx < 0 ? -1 : 1; lac(y, p[0], p[1], 46, Math.atan2(q[1] - p[1], Math.abs(dx) + .5) * fl, t * 30, { flip: fl }); } }
    const w = onGlobe(d, t, .004); if (u >= 1 && vis(w)) { const p = P(w), s = spring(t - at - .18, 4, .4), z = (t - at) % .75; y.strokeStyle = rgba('#F8B040', .8 * (1 - z / .75)); y.lineWidth = 3; y.beginPath(); y.arc(p[0], p[1], 10 + 46 * z, 0, TAU); y.stroke(); y.fillStyle = '#ffffff'; y.beginPath(); y.arc(p[0], p[1], 7 * s, 0, TAU); y.fill(); }
  }
  { const w = onGlobe(h, t, .004); if (vis(w)) { const p = P(w), s = spring(t - S7, 3.4, .42), z = (t - S7) % BEAT / BEAT; y.strokeStyle = rgba('#E5402C', 1 - z); y.lineWidth = 4; y.beginPath(); y.arc(p[0], p[1], 14 + 50 * z, 0, TAU); y.stroke(); star4(y, p[0], p[1], 40 * s, '#FFE9B0', t * .8, .16); y.fillStyle = '#E5402C'; y.beginPath(); y.arc(p[0], p[1], 9 * s, 0, TAU); y.fill(); const q = Ty.run('HÀ NỘI', 'black', 34, 1); y.fillStyle = '#E5402C'; y.beginPath(); const ox = lerp(24, -q.w - 50, smooth((p[0] - 1600) / 120)); y.roundRect(p[0] + ox, p[1] + 8, q.w + 26, 46, 6); y.fill(); Ty.text(y, 'HÀ NỘI', 'black', 34, p[0] + ox + 13, p[1] + 43, { track: 1, fill: '#ffffff' }); } }
  // left column: title, then the flight board
  const s = clamp(spring(t - S7, 3.2, .5), 0, 1.3), X = 110; const up = 0;
  y.save(); y.translate(X, 0); for (const [str, yy, d] of [['CÙNG', 196, 0], ['THẾ GIỚI', 364, .07]]) { const q = clamp(spring(t - S7 - d, 3.0, .52), 0, 1.3), r = Ty.run(str, 'dela', 122, -2); if (q <= 0) continue; clip(y, (() => { const p = new Path2D(); p.rect(-20, yy - 156, 1100, 190); return p; })(), () => Ty.text(y, str, 'dela', 122, 0, yy + 170 * (1 - q), { track: -2, fill: '#ffffff' })); } y.restore();
  const big = seg(t, T(16, 3) - .04, T(16, 3) + .26, E.outExpo); UNI.forEach(([, , name, at], i) => { const e = seg(t, at, at + .22, E.outExpo); if (e <= 0) return; const yy = 470 + i * 64, go = E.inCubic(inv(T(16, 3) - .13 - i * .012, T(16, 3) - .012 - i * .012, t)); clip(y, (() => { const p = new Path2D(); p.rect(X - 10, yy - 52, 640 * e * (1 - go), 62); return p; })(), () => { y.fillStyle = '#F8B040'; y.fill(polyPath([[X, yy - 34], [X + 24, yy - 19], [X, yy - 4]])); Ty.text(y, name, 'black', 48, X + 44 + 60 * (1 - e), yy, { track: 1, fill: i === UNI.reduce((m, u, k) => t >= u[3] ? k : m, 0) ? '#F8B040' : '#cfe0fa' }); }); });
  if (big > 0) { const q = clamp(spring(t - T(16, 3) + .04, 3.2, .5), 0, 1.3); y.save(); y.translate(X, 540); clip(y, (() => { const p = new Path2D(); p.rect(-20, -158, 1200, 528); return p; })(), () => { Ty.text(y, 'GẦN', 'black', 92, 4, 74 + 200 * (1 - q), { fill: '#ffffff' }); Ty.text(y, '60', 'dela', 300, 236, 156 + 330 * (1 - q), { track: -8, fill: '#F8B040' }); const e = seg(t, T(16, 3) + .08, T(16, 3) + .36, E.outExpo); Ty.text(y, 'ĐỐI TÁC QUỐC TẾ', 'black', 74, 4 - 80 * (1 - e), 266, { track: 1, fill: rgba('#ffffff', e) }); }); y.restore(); }
  y.globalAlpha = 1;
}
