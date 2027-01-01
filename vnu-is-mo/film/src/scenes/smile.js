// S9b (bar 21, beats 3-4): still the same shot. She has turned to us with her eyes closed; on the beat she opens them, and we fall into one.
import { T, W, H, clamp, lerp, inv, E, hit, smooth } from '../core.js';
import { THREE, layer, blit, mat, pass, set, rt, clear, viewBlur, OVER } from '../gl.js'; import { glint } from '../draw.js';
import * as LAKE from './lake.js'; import * as OPEN from './open.js'; import * as SH from '../g3/shore.js'; import * as FA from '../g3/face.js'; import * as HD from '../g3/head.js'; import { HU, bones, at } from '../g3/rig.js';
export const INTO = T(22), LOOK = T(21, 4), FALL = LOOK + .17, SG = -1; // SG: the eye on the left of the screen
let HOLE, FB, BB;
export async function init() {
  await LAKE.init(); await OPEN.init(); FB = rt(); BB = rt();
  HOLE = mat(`uniform sampler2D t;uniform vec3 a,b;uniform float k,w;void main(){vec3 p=vec3(vUv.x*${W}.,(1.-vUv.y)*${H}.,1.);float d=length(vec2(dot(a,p),dot(b,p)));float m=mix(1.,smoothstep(1.-w,1.+w,d),k);vec3 c=texture2D(t,vUv).rgb;c=mix(c,vec3(1.,.80,.38),k*exp(-abs(d-1.)*26.)*.9);gl_FragColor=vec4(c*m,m);}`, { t: null, a: new THREE.Vector3(), b: new THREE.Vector3(), k: 0, w: .03 }, OVER);
}
// the painted eye as it sits on the screen: a flat map from face units (head heights, up is +y) to pixels
const onHead = (x, y) => { let lo = -1.3, hi = 1.3; for (let i = 0; i < 26; i++) { const m = (lo + hi) / 2; HD.surf(y, m)[0] < x ? lo = m : hi = m; } const p = HD.surf(y, (lo + hi) / 2); return [(p[0] - HD.PIV[0]) * HU, (p[1] - HD.PIV[1]) * HU, (p[2] - HD.PIV[2]) * HU]; };
export function eyeMap(t) {
  const c = SH.local(LAKE.cam(t)), B = bones(SH.pose(t)).hd, x0 = SG * FA.EYE.x, y0 = FA.EYE.y, h = .05, P = (x, y) => { const q = at(B, onHead(x, y)), d = [q[0] - c.pos.x, q[1] - c.pos.y, q[2] - c.pos.z], o = a => a.x * d[0] + a.y * d[1] + a.z * d[2], w = -o(c.z); return [W / 2 + o(c.x) / (w * c.tanF) * H / 2, H / 2 - o(c.y) / (w * c.tanF) * H / 2]; };
  const e = P(x0, y0), r = P(x0 + h, y0), l = P(x0 - h, y0), u = P(x0, y0 + h), d = P(x0, y0 - h), a = [(r[0] - l[0]) / h / 2, (r[1] - l[1]) / h / 2], b = [(u[0] - d[0]) / h / 2, (u[1] - d[1]) / h / 2]; return new DOMMatrix([a[0], a[1], b[0], b[1], e[0] - a[0] * x0 - b[0] * y0, e[1] - a[1] * x0 - b[1] * y0]);
}
const iris = (M, ex) => M.translate(SG * FA.EYE.x, FA.EYE.y).rotate(SG * .035 * 180 / Math.PI).scale(SG, 1).translate((ex.gx * SG) * .030 - .004, ex.gy * .020 - .001);
// the fall: a zoom about the iris, which drifts to the middle of the frame
function view(t) {
  const M = eyeMap(t), I = iris(M, SH.face(t)), e = [I.e, I.f], r0 = Math.hypot(I.a, I.b) * .0655, want = 1248 * Math.exp(OPEN.LN_S * OPEN.pos(t)) * lerp(.9, 1.5, smooth(inv(INTO, INTO + .12, t))), z = t < FALL ? 1 : Math.max(1 + .10 * smooth(inv(FALL, INTO, t)), want / r0), c = E.inOutCubic(clamp((t - FALL) / .24)), p = [lerp(e[0], W / 2, c), lerp(e[1], H / 2, c)];
  return { M, I, z, V: new DOMMatrix([z, 0, 0, z, p[0] - e[0] * z, p[1] - e[1] * z]) };
}
export function draw(t, target) {
  const into = t >= FALL; if (!into) {
    LAKE.scene(t, target, true); const g = hit(t, LOOK, .09); if (t > LOOK && g > .05) { const { M } = view(t), a = M.transformPoint(new DOMPoint(SG * FA.EYE.x - .022, FA.EYE.y + .034)), b = M.transformPoint(new DOMPoint(-SG * FA.EYE.x - .022, FA.EYE.y + .034)), l = layer('smile'), x = l.ctx; for (const [p, s] of [[a, 1], [b, .7]]) glint(x, p.x, p.y, 150 * g * s, '#ffffff', .12 + (t - LOOK) * .9); blit(l, target); }
    return { bloom: .30, th: .97, vig: .14, ca: .05 + .25 * hit(t, LOOK, .08), con: 1.02, gain: [1 + .10 * hit(t, LOOK, .12), 1 + .08 * hit(t, LOOK, .12), 1 + .05 * hit(t, LOOK, .12)] };
  }
  const { M, I, z, V } = view(t), ex = SH.face(t); OPEN.draw(t, target);
  // what lies behind her, then her, both through the same zoom; then the eye again as clean line work
  LAKE.scene(t, BB, true, { figure: false, fore: false }); clear(FB, 0, 1); viewBlur(BB.texture, FB, q => view(q).V, t, .5 / 60, true);
  LAKE.her(t, FB, true, (k, q) => { const v = view(q).V, s = v.a, ox = s - 1 + 2 * v.e / W, oy = 1 - s - 2 * v.f / H; k.projectionMatrix.premultiply(new THREE.Matrix4().set(s, 0, 0, ox, 0, s, 0, oy, 0, 0, 1, 0, 0, 0, 0, 1)); return s; });
  if (z > 2.2) { const l = layer('smile'), x = l.ctx; x.setTransform(V.multiply(M)); FA.eye(x, SG, { ...FA.NEUTRAL, ...ex }, SH.MTINT); blit(l, FB, { a: smooth(inv(2.2, 4, z)) }); }
  if (z < 9) LAKE.drift3(t, FB, 1, tex => viewBlur(tex, FB, q => view(q).V, t, .5 / 60, true));
  const h = lerp(.32, 1.0, smooth(inv(FALL + .06, INTO - .02, t))), N = V.multiply(I).scale(.0655 * h, .0825 * h).inverse(), on = smooth(inv(FALL + .03, FALL + .09, t));
  pass(set(HOLE, { t: FB.texture, a: [N.a, N.c, N.e], b: [N.b, N.d, N.f], k: on, w: .02 }), target);
  return { bloom: .28, th: .975, vig: .12, ca: .05 + .3 * smooth(inv(FALL, INTO, t)), zb: .20 * smooth(inv(FALL + .05, INTO, t)), con: 1.02 };
}
