// The 7,500: one spark for every student of the school. They are never created or destroyed, only rearranged.
import { THREE, G, ADD, OVER } from './gl.js';
import { W, H } from './core.js';
export const NP = 7500;
export function particles(n = NP) {
  const g = new THREE.BufferGeometry(), pos = new Float32Array(n * 3), col = new Float32Array(n * 4), sz = new Float32Array(n);
  const ap = new THREE.BufferAttribute(pos, 3), ac = new THREE.BufferAttribute(col, 4), as = new THREE.BufferAttribute(sz, 1); g.setAttribute('position', ap); g.setAttribute('aC', ac); g.setAttribute('aS', as);
  const mk = (blend, core) => new THREE.ShaderMaterial({ ...blend, depthTest: true, depthWrite: false, uniforms: { k: { value: 1 }, mir: { value: 1 }, a: { value: 1 } }, vertexShader: `attribute vec4 aC; attribute float aS; uniform float k,mir,a; varying vec4 vC; void main(){ vC=vec4(aC.rgb,aC.a*a); vec4 p=modelViewMatrix*vec4(position.x,position.y*mir,position.z,1.); gl_Position=projectionMatrix*p; gl_PointSize=clamp(aS*k*${(H / 2).toFixed(1)}*projectionMatrix[1][1]/-p.z,1.2,400.); }`, fragmentShader: `precision highp float; varying vec4 vC; void main(){ float d=length(gl_PointCoord-.5)*2.; if(d>1.) discard; float a=${core}; gl_FragColor=vec4(vC.rgb*a*vC.a,${blend === OVER ? 'a*vC.a' : 'a*vC.a'}); }` });
  const glow = mk(ADD, 'pow(1.-d,2.6)*.9+smoothstep(.34,.20,d)*1.1'), dot = mk(OVER, 'smoothstep(1.,.86,d)');
  const pts = new THREE.Points(g, glow); pts.frustumCulled = false; const sc = new THREE.Scene(); sc.add(pts);
  return { n, pos, col, sz, draw(cam, target, { solid = false, k = 1, count = n, mirror = false, a = 1 } = {}) { ap.needsUpdate = ac.needsUpdate = as.needsUpdate = true; g.setDrawRange(0, count); pts.material = solid ? dot : glow; Object.assign(pts.material.uniforms.k, { value: k }); pts.material.uniforms.mir.value = mirror ? -1 : 1; pts.material.uniforms.a.value = a; G.r.setRenderTarget(target); G.r.render(sc, cam); } };
}
