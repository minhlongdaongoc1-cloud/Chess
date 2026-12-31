// Small cel-shaded 3D kit: flat-lit boxes with inked edges, sharing camera and depth with the clouds.
import { THREE, G, set } from './gl.js';
import { W, H, hexv } from './core.js';
import { NEAR, FAR } from './clouds.js';
export function cam3(c) {
  const k = new THREE.PerspectiveCamera(c.fov, 16 / 9, NEAR, FAR); k.matrixAutoUpdate = false; k.updateProjectionMatrix();
  k.matrix.set(c.x.x, c.y.x, c.z.x, c.pos.x, c.x.y, c.y.y, c.z.y, c.pos.y, c.x.z, c.y.z, c.z.z, c.pos.z, 0, 0, 0, 1); k.matrixWorld.copy(k.matrix); k.matrixWorldInverse.copy(k.matrix).invert(); return k;
}
export const celMat = (extra = {}) => new THREE.ShaderMaterial({
  uniforms: { sun: { value: new THREE.Vector3(0, 1, 0) }, shade: { value: new THREE.Vector3(.60, .70, .95) }, fog: { value: new THREE.Vector3(.7, .87, .98) }, fogD: { value: .0008 }, ro: { value: new THREE.Vector3() }, time: { value: 0 }, lit: { value: new THREE.Vector3(1, 1, 1) }, ...extra },
  vertexShader: `attribute vec3 tint; attribute float kind; varying vec3 vN,vT,vP; varying float vK; void main(){ vec4 p=vec4(position,1.); vec3 n=normal;
    #ifdef USE_INSTANCING
    p=instanceMatrix*p; n=mat3(instanceMatrix)*n;
    #endif
    vec4 w=modelMatrix*p; vP=w.xyz; vN=normalize(mat3(modelMatrix)*n); vT=tint;
    #ifdef USE_INSTANCING_COLOR
    vT*=instanceColor;
    #endif
    vK=kind; gl_Position=projectionMatrix*viewMatrix*w; }`,
  fragmentShader: `precision highp float; uniform vec3 sun,shade,fog,ro,lit; uniform float fogD,time; varying vec3 vN,vT,vP; varying float vK;
  void main(){ float l=dot(normalize(vN),sun); vec3 c=vT*mix(shade,lit,smoothstep(-.02,.06,l)); c*=1.+.05*clamp(vN.y,0.,1.);
    if(vK>.5&&vK<1.5){ vec3 rd=normalize(vP-ro), rf=reflect(rd,normalize(vN)); float g=smoothstep(-.1,.7,rf.y); c=mix(vec3(.05,.20,.27),vec3(.36,.72,.86),g); float s=fract((vP.x+vP.y*.6)*.045-ro.x*.02+ro.z*.012); c=mix(c,vec3(.92,.99,1.),.62*step(.70,s)*step(s,.80)+.35*step(.84,s)*step(s,.86)); }
    if(vK>1.5) c=vT; 
    float d=length(vP-ro); c=mix(c,fog,1.-exp(-d*d*fogD*fogD)); gl_FragColor=vec4(c,1.); }`,
});
// merged boxes: B.box(x0,y0,z0,x1,y1,z1,'#hex',kind)
export function builder() {
  const pos = [], nor = [], tint = [], kind = [], edge = [];
  const F = [[[1, 0, 0], [[1, 0, 0], [1, 1, 0], [1, 1, 1], [1, 0, 1]]], [[-1, 0, 0], [[0, 0, 1], [0, 1, 1], [0, 1, 0], [0, 0, 0]]], [[0, 1, 0], [[0, 1, 0], [0, 1, 1], [1, 1, 1], [1, 1, 0]]], [[0, -1, 0], [[0, 0, 0], [1, 0, 0], [1, 0, 1], [0, 0, 1]]], [[0, 0, 1], [[0, 0, 1], [1, 0, 1], [1, 1, 1], [0, 1, 1]]], [[0, 0, -1], [[1, 0, 0], [0, 0, 0], [0, 1, 0], [1, 1, 0]]]];
  const b = {
    box(x0, y0, z0, x1, y1, z1, hex, k = 0, ink = true) {
      const c = hexv(hex), at = q => [x0 + (x1 - x0) * q[0], y0 + (y1 - y0) * q[1], z0 + (z1 - z0) * q[2]];
      for (const [n, q] of F) for (const i of [0, 1, 2, 0, 2, 3]) { pos.push(...at(q[i])); nor.push(...n); tint.push(...c); kind.push(k); }
      if (ink) for (const [p, q] of [[[0, 0, 0], [1, 0, 0]], [[0, 0, 1], [1, 0, 1]], [[0, 1, 0], [1, 1, 0]], [[0, 1, 1], [1, 1, 1]], [[0, 0, 0], [0, 1, 0]], [[1, 0, 0], [1, 1, 0]], [[0, 0, 1], [0, 1, 1]], [[1, 0, 1], [1, 1, 1]], [[0, 0, 0], [0, 0, 1]], [[1, 0, 0], [1, 0, 1]], [[0, 1, 0], [0, 1, 1]], [[1, 1, 0], [1, 1, 1]]]) edge.push(...at(p), ...at(q));
      return b;
    },
    build(m) {
      const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3)); g.setAttribute('tint', new THREE.Float32BufferAttribute(tint, 3)); g.setAttribute('kind', new THREE.Float32BufferAttribute(kind, 1));
      const e = new THREE.BufferGeometry(); e.setAttribute('position', new THREE.Float32BufferAttribute(edge, 3));
      const mesh = new THREE.Mesh(g, m), lines = new THREE.LineSegments(e, new THREE.LineBasicMaterial({ color: 0x1a2440, transparent: true, opacity: .55, depthWrite: false })); mesh.frustumCulled = lines.frustumCulled = false; return { mesh, lines };
    },
  };
  return b;
}
