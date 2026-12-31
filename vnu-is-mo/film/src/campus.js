// HT1, the Hòa Lạc building, after the school's own photograph: white slabs, brick-red cores, grey louvres.
import { THREE, G, rt } from './gl.js';
import { W, H, hexv, clamp, lerp, spec, noise1 } from './core.js';
import { cam3, celMat, builder } from './world.js';
export const FL = 3.7, BASE = 4.4, TOP = BASE + FL * 4, ZF = 9;
const SEC = [[-48, -27], [-15, 26], [35, 49]];             // louvred bays, in metres along the facade
export function make() {
  const m = celMat(), b = builder(), WHT = '#f7f5ee', BRK = '#c9533a', BRD = '#a83f2c', GRY = '#c9ced6', DK = '#5d6b80';
  // brick plinth with white-framed windows
  b.box(-50, 0, -9, 50, BASE, ZF - 1, BRK); for (let i = 0; i < 26; i++) { const x = -47 + i * 3.7; b.box(x, 1, ZF - 1, x + 1.9, 3.7, ZF - .85, '#2a5a6a', 1); }
  // main volume and recessed window wall
  b.box(-50, BASE, -9, 50, TOP + 1.2, ZF - 2.2, WHT);
  b.box(-51, BASE - .1, -9.6, -48.6, TOP + 2.2, ZF + .4, WHT); b.box(49, BASE - .1, -9.6, 50.6, TOP + 1.4, ZF + .4, WHT);
  for (let f = 0; f < 4; f++) for (const [a, c] of SEC) { const y = BASE + f * FL; b.box(a, y + .9, ZF - 2.2, c, y + 3.1, ZF - 2.05, '#2a5a6a', 1); const n = Math.round((c - a) / 4.2); for (let i = 0; i <= n; i++) { const x = lerp(a, c, i / n); b.box(x - .35, y, ZF - 2.2, x + .35, y + FL, ZF - 1.9, WHT, 0, false); } }
  for (let f = 0; f <= 4; f++) for (const [a, c] of SEC) { const y = BASE + f * FL; b.box(a - .6, y - .28, ZF - 2.2, c + .6, y + .28, ZF + .15, WHT); }
  for (const [a, c] of SEC) { b.box(a - .6, TOP + 1.4, ZF - 3, c + .6, TOP + 2, ZF + .7, WHT); }
  // brick cores with a glass strip
  for (const [a, c, g0, g1] of [[-27, -15, -20.4, -16.6], [26, 35, 27.4, 30.4]]) { b.box(a, 0, -10, c, TOP + 3, ZF + .9, BRK); b.box(g0, BASE + 1, ZF + .9, g1, TOP + .6, ZF + 1.02, '#2a5a6a', 1); for (let f = 0; f < 5; f++) b.box(g0 - .1, BASE + 1 + f * FL * .98, ZF + .9, g1 + .1, BASE + 1.2 + f * FL * .98, ZF + 1.15, WHT, 0, false); for (let f = 0; f < 4; f++) b.box(g0 > 0 ? c - 2.6 : a + 1.6, BASE + 1 + f * FL, ZF + .9, g0 > 0 ? c - 1.4 : a + 2.8, BASE + 2.7 + f * FL, ZF + 1.02, '#2a5a6a', 1); }
  b.box(-38, BASE + .1, ZF, -27.4, BASE + 4, ZF + .9, WHT); b.box(-37.2, BASE + .7, ZF + .9, -28.2, BASE + 3.5, ZF + 1, '#2a5a6a', 1);
  b.box(-4, 0, ZF - 1, 12, BASE + .2, ZF + 7, WHT); b.box(-3.2, .1, ZF + 7, 11.2, BASE - .8, ZF + 7.05, '#2a5a6a', 1);
  for (let f = 0; f < 4; f++) for (const z of [-5, -1, 3]) b.box(-51.12, BASE + 1 + f * FL, z, -51, BASE + 3 + f * FL, z + .9, '#2a5a6a', 1);
  b.box(-130, -.4, ZF + 7, 130, .02, ZF + 26, '#d9cfae', 0, false); b.box(-2600, -1.2, -3600, 2600, -.45, 700, '#3f9a55', 0, false); b.box(-6, 0, ZF + 6, 14, .06, ZF + 60, '#e9dfc4', 0, false);
  const { mesh, lines } = b.build(m);
  // louvres: one instance per fin, two storeys each
  const fins = []; for (const [a, c] of SEC) for (let x = a + .4; x < c; x += .78) for (let k = 0; k < 2; k++) fins.push([x + (k ? .3 : 0), BASE + .35 + k * FL * 2, FL * 2 - .5, k]);
  const g = new THREE.BoxGeometry(1, 1, 1); g.translate(0, .5, 0); const n = g.getAttribute('position').count; g.setAttribute('tint', new THREE.BufferAttribute(new Float32Array(n * 3).fill(1), 3)); g.setAttribute('kind', new THREE.BufferAttribute(new Float32Array(n), 1));
  const im = new THREE.InstancedMesh(g, m, fins.length); im.frustumCulled = false; im.instanceColor = new THREE.InstancedBufferAttribute(new Float32Array(fins.length * 3), 3);
  const sc = new THREE.Scene(); sc.add(mesh, lines, im);
  // equaliser beams rising out of the roof
  const bars = []; for (const [a, c] of SEC) for (let x = a + 1; x < c; x += 2.1) bars.push(x);
  const dt = rt(W >> 1, H >> 1, { depth: true }); dt.depthTexture = new THREE.DepthTexture(W >> 1, H >> 1, THREE.UnsignedIntType);
  const mt = new THREE.Matrix4(), col = new THREE.Color();
  return {
    bars, depth: dt.depthTexture,
    draw(c, t, { sun, fog, fogD = .0008, eq = 1, shade }, target) {
      const u = m.uniforms; u.sun.value.copy(sun); u.fog.value.set(...hexv(fog)); u.fogD.value = fogD; u.ro.value.copy(c.pos); u.time.value = t; if (shade) u.shade.value.set(...hexv(shade));
      fins.forEach(([x, y, h, k], i) => { const l = clamp(spec(t, (x + 50) / 100 * 7)) * eq, s = lerp(1, .22 + .95 * l, eq); mt.makeScale(.17, h * Math.min(1, s), .62); mt.setPosition(x, y, ZF - .35); im.setMatrixAt(i, mt); const g = eq * clamp(l * 1.5 - .15); col.setRGB(lerp(.80, 1.0, g), lerp(.83, .70, g), lerp(.88, .20, g)); im.setColorAt(i, col); }); im.instanceMatrix.needsUpdate = im.instanceColor.needsUpdate = true;
      const k = cam3(c); G.r.setRenderTarget(dt); G.r.setClearColor(0, 0); G.r.clear(true, true, true); lines.visible = false; G.r.render(sc, k);
      lines.visible = true; G.r.setRenderTarget(G.ms); G.r.setClearColor(0, 0); G.r.clear(true, true, true); G.r.render(sc, k); return k;
    },
  };
}
