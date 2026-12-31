// Cumulus built the way background painters build them: big lobes, florets on lobes, florets on florets,
// one light over the whole mass, four flat tones, then a gouache pass. Plus the sky they live in.
import { THREE, G, mat, pass, set, rt, NOISE, OVER } from './gl.js';
import { W, H, TAU, hexv, rng, lerp, clamp, smooth, noise1 } from './core.js';
let tex, M, K, SKY, TAN, UPS, geo; const RT = {};
const V3 = () => new THREE.Vector3(), v = h => new THREE.Vector3(...(typeof h === 'string' ? hexv(h) : h));
export const NEAR = .5, FAR = 4000;

export async function init() {
  if (tex) return;
  const b = new Uint8Array(await (await fetch('/film/assets/gen/noise96.bin')).arrayBuffer());
  tex = new THREE.Data3DTexture(b, 96, 96, 96); tex.format = THREE.RGBAFormat; tex.type = THREE.UnsignedByteType; tex.wrapS = tex.wrapT = tex.wrapR = THREE.RepeatWrapping; tex.minFilter = tex.magFilter = THREE.LinearFilter; tex.unpackAlignment = 1; tex.needsUpdate = true;
  geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0]), 3)); geo.setIndex([0, 1, 2, 0, 2, 3]);
  M = mat(`precision highp sampler3D;
  uniform sampler3D N; uniform sampler2D tD; uniform mat3 cam; uniform vec3 ro,sun,cLit,cMid,cShd,cDeep,cRim,cFog; uniform vec3 cB[4]; uniform float vary,leaf,cs,cst; uniform vec2 res; uniform vec2 dpx; uniform float front,fogD,rim,hasD,side,wob,soft,baseY,baseH,puff,bias;
  varying vec2 vD; varying vec4 vC,vNS,vM;
  void main(){
    float r=vC.w; vec3 wp=vC.xyz+(cam[0]*vD.x+cam[1]*vD.y)*r;
    vec3 q0=wp/(r*7.)+vM.x*3.1; vec4 a=texture(N,q0),b=texture(N,q0*mix(2.3,5.1,leaf)+.37);
    float e=1.+((a.g-.5)*.52+(b.g-.5)*.26)*wob; float q=length(vD)/e; if(q>1.) discard;
    float z=sqrt(1.-q*q); vec3 n=cam*vec3(vD/e,z); vec3 p=wp+cam[2]*z*r;
    float dz=dot(ro-p,cam[2]); if(dz<${NEAR.toFixed(1)}) discard;
    gl_FragDepth=(1./dz-1./${NEAR.toFixed(1)})/(1./${FAR.toFixed(1)}-1./${NEAR.toFixed(1)});
    if(hasD>.5){ vec2 u=gl_FragCoord.xy/res; float l=texture2D(tD,u).r;
      // front pass: only what covers a solid shape, grown by a pixel so the shape's own soft edge is covered too
      if(front>.5&&l>=1.){ for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++) l=min(l,texture2D(tD,u+vec2(float(i),float(j))*dpx).r); if(l>=1.) discard; }
      if(gl_FragDepth>l) discard; }
    float g=texture(N,p/23.).g*.6+b.b*.4-.5;
    float lp=dot(vNS.xyz,sun),ln=dot(n,sun);
    float L=.5+.5*(lp*(1.-puff)+ln*puff); L=L*mix(.42,1.,vNS.w)+n.y*.07+g*.20+bias;
    vec3 A=cDeep,B=cShd,C=cMid,D=cLit; if(vM.z>.5){A=cB[3];B=cB[2];C=cB[1];D=cB[0];} float vr=(vM.w-.5)*vary; L+=vr*.10; if(cs>0.) L-=cs*smoothstep(.50,.56,texture(N,vec3(p.x/620.+cst,p.z/620.,.3)).a);
    vec3 c=mix(A,B,smoothstep(.20-soft,.20+soft,L)); c=mix(c,C,smoothstep(.40-soft,.40+soft,L)); c=mix(c,D,smoothstep(.56-soft,.56+soft,L)); c*=1.+vec3(.16,.02,-.10)*vr;
    vec3 rd=normalize(p-ro); float mu=max(dot(rd,sun),0.);
    c+=cRim*rim*pow(mu,5.)*smoothstep(.62,.05,z)*mix(.25,1.,vNS.w);            // silver lining
    float hz=smoothstep(baseY+baseH,baseY,p.y+(a.a-.5)*baseH*.9); c=mix(c,cFog,hz*.92);
    float f=1.-exp(-dz*dz*fogD*fogD); c=mix(c,cFog,f);
    gl_FragColor=vec4(c,1.);
  }`, { N: tex, tD: null, cam: new THREE.Matrix3(), ro: V3(), sun: V3(), cLit: V3(), cMid: V3(), cShd: V3(), cDeep: V3(), cRim: V3(), cFog: V3(), fogD: .002, rim: .5, hasD: 0, front: 0, dpx: new THREE.Vector2(), side: 0, wob: 1, soft: .012, baseY: -1e5, baseH: 1, puff: .45, bias: 0, tanF: .5, cB: [V3(), V3(), V3(), V3()], vary: 0, leaf: 0, cs: 0, cst: 0, res: new THREE.Vector2(1, 1) },
  { depthTest: true, depthWrite: true, side: THREE.DoubleSide, vs: `attribute vec4 iC,iN,iM; uniform mat3 cam; uniform vec3 ro; uniform float tanF; varying vec2 vD; varying vec4 vC,vNS,vM;
  void main(){ vD=position.xy*1.42; vC=iC; vNS=iN; vM=iM; vec3 p=(iC.xyz-ro)*cam; p.xy+=vD*iC.w; float w=-p.z; if(w<.3) w=-1.;
    gl_Position=w<0.?vec4(2.,2.,2.,1.):vec4(p.x/(tanF*16./9.),p.y/tanF,0.,w); }` });
  // Kuwahara: flat dabs with firm edges
  K = mat(`uniform sampler2D t;uniform vec2 px;uniform float r;void main(){
    vec4 m[4];vec3 s[4];for(int k=0;k<4;k++){m[k]=vec4(0);s[k]=vec3(0);}
    for(int j=-3;j<=3;j++)for(int i=-3;i<=3;i++){vec4 c=texture2D(t,vUv+vec2(float(i),float(j))*px*r);vec3 q=c.rgb*c.rgb;
      if(i<=0&&j<=0){m[0]+=c;s[0]+=q;}if(i>=0&&j<=0){m[1]+=c;s[1]+=q;}if(i<=0&&j>=0){m[2]+=c;s[2]+=q;}if(i>=0&&j>=0){m[3]+=c;s[3]+=q;}}
    vec4 o=vec4(0);float w=0.;for(int k=0;k<4;k++){m[k]/=16.;s[k]=abs(s[k]/16.-m[k].rgb*m[k].rgb);float v=1./(1e-5+pow((s[k].r+s[k].g+s[k].b)*90.,3.));o+=m[k]*v;w+=v;}
    gl_FragColor=o/w;}`, { t: null, px: new THREE.Vector2(), r: 1 });
  // which way each brush edge runs (structure tensor, stored as a doubled angle so it can be interpolated)
  TAN = mat(`uniform sampler2D t;uniform vec2 px;void main(){vec4 X=vec4(0),Y=vec4(0);for(int j=-2;j<=2;j++)for(int i=-2;i<=2;i++){vec2 o=vec2(float(i),float(j));vec4 c=texture2D(t,vUv+o*px)*exp(-dot(o,o)/3.2);X+=c*o.x;Y+=c*o.y;}gl_FragColor=vec4(dot(X,X)-dot(Y,Y),2.*dot(X,Y),0.,1.);}`, { t: null, px: new THREE.Vector2() });
  // enlarge by pulling the paint along those edges: no pixel stairs, still a firm outline
  UPS = mat(`uniform sampler2D t,g;uniform float a;uniform vec2 px;void main(){vec4 o=texture2D(t,vUv);vec2 d=texture2D(g,vUv).xy;float s=length(d);
    if(s>2e-3){float h=.5*atan(d.y,d.x);vec2 T=vec2(-sin(h),cos(h))*px;vec4 m=o;float w=1.;for(int k=1;k<=4;k++){float f=float(k)*.85,q=exp(-f*f/5.);m+=(texture2D(t,vUv+T*f)+texture2D(t,vUv-T*f))*q;w+=2.*q;}o=mix(o,m/w,smoothstep(2e-3,2e-2,s));}gl_FragColor=o*a;}`, { t: null, g: null, a: 1, px: new THREE.Vector2() }, OVER);
  SKY = mat(`uniform mat3 cam;uniform float tanF,time,stars,sunSize,streak,halo;uniform vec3 sun,cTop,cMid,cHor,cSun,cLow;${NOISE}
  void main(){vec2 uv=vUv*2.-1.;vec3 rd=normalize(cam*vec3(uv.x*tanF*16./9.,uv.y*tanF,-1.));
    float y=rd.y;vec3 c=mix(cHor,cMid,smoothstep(-.02,.22,y));c=mix(c,cTop,smoothstep(.16,.75,y));c=mix(c,cLow,smoothstep(.0,-.25,y));
    float mu=dot(rd,sun);c+=cSun*halo*(pow(max(mu,0.),6.)*.22+pow(max(mu,0.),48.)*.34+pow(max(mu,0.),600.)*.5);
    float ds=acos(clamp(mu,-1.,1.));c=mix(c,vec3(1.3,1.24,1.08)*mix(vec3(1),cSun,.18),smoothstep(sunSize,sunSize*.93,ds)*step(.0001,sunSize));
    if(streak>0.&&y>.02){vec2 p=rd.xz/(y+.12);float n=fbm(vec2(p.x*.9+p.y*.5,p.y*3.2)+time*.01);float m=smoothstep(.56,.78,n)*smoothstep(.04,.2,y);c=mix(c,mix(vec3(1),cSun,.25)*1.02,m*streak);}
    if(stars>0.){vec3 q=rd*170.;vec3 id=floor(q);float h=fract(sin(dot(id,vec3(12.9898,78.233,37.719)))*43758.5453);vec3 f=fract(q)-.5;float s=smoothstep(.17,.0,length(f))*step(.965,h);float tw=.6+.4*sin(time*3.+h*900.);
      float band=smoothstep(.42,.0,abs(dot(rd,normalize(vec3(.55,.62,.35)))-.05))*fbm(rd.xy*6.+3.);c+=stars*(s*tw*(1.+3.*fract(h*77.))*vec3(.85,.93,1.)+band*band*vec3(.42,.46,.75)*.55);}
    gl_FragColor=vec4(c,1.);}`, { cam: new THREE.Matrix3(), tanF: .5, time: 0, stars: 0, sunSize: .03, streak: 0, halo: 1, sun: V3(), cTop: V3(), cMid: V3(), cHor: V3(), cSun: V3(), cLow: V3() });
}
export const PAL = {
  night: { sky: ['#030a22', '#0b2560', '#3a6fb8', '#16305f'], sun: '#dfe9ff', cl: ['#b7d0fa', '#6c93d8', '#36589f', '#1a2f69'], rim: '#f4f1e2', fog: '#2f5596' },
  noon: { sky: ['#0d57c9', '#3a9bee', '#b9e6fa', '#d8eef6'], sun: '#fff2c8', cl: ['#ffffff', '#dbeafb', '#9dc0ea', '#7299d2'], rim: '#fff6dc', fog: '#b4defa' },
  dawn: { sky: ['#1f3f86', '#7a78c0', '#ffc08a', '#f7a58a'], sun: '#ffd89a', cl: ['#fff0d2', '#ffc39c', '#c088b6', '#7566ac'], rim: '#ffd890', fog: '#ffbf94' },
  gold: { sky: ['#1b4c9c', '#6fa4d8', '#ffdca0', '#ffcf9a'], sun: '#ffe3a0', cl: ['#fffaf0', '#ffdcae', '#cfa0b2', '#8d82bb'], rim: '#ffe7a8', fog: '#ffd9a6' },
};
export function camera(pos, target, fov, roll = 0) {
  const z = new THREE.Vector3().subVectors(pos, target).normalize(), x = new THREE.Vector3(Math.sin(roll), Math.cos(roll), 0).cross(z).normalize(), y = new THREE.Vector3().crossVectors(z, x);
  return { m3: new THREE.Matrix3().set(x.x, y.x, z.x, x.y, y.y, z.y, x.z, y.z, z.z), tanF: Math.tan(fov * Math.PI / 360), pos, x, y, z, fov };
}
export const project = (c, p) => { const d = [p.x - c.pos.x, p.y - c.pos.y, p.z - c.pos.z], dot = a => a.x * d[0] + a.y * d[1] + a.z * d[2], w = -dot(c.z); return [W / 2 + dot(c.x) / (w * c.tanF) * H / 2, H / 2 - dot(c.y) / (w * c.tanF) * H / 2, w]; };

// ---- growing ---------------------------------------------------------------
const fibo = (i, n) => { const y = 1 - 2 * (i + .5) / n, r = Math.sqrt(1 - y * y), a = i * 2.399963; return [Math.cos(a) * r, y, Math.sin(a) * r]; };
// lobes of one towering cumulus; returns [x, y, z, r]
export function tower(seed, { x = 0, y = 0, z = 0, w = 40, h = 70, n = 9, lean = 0, skirt = 7, taper = .5 }) {
  const r = rng(seed), L = [];
  for (let i = 0; i < n; i++) { const u = (i + .35) / n, R = w * .5 * lerp(1, taper, u ** .9) * (.82 + .36 * r()), a = r() * TAU, k = w * .30 * (1 - u * .55) * (.4 + r()); L.push([x + Math.cos(a) * k + lean * u * h, y + u * (h - R) + R * .3, z + Math.sin(a) * k * .7, R]); }
  for (let i = 0; i < skirt; i++) { const s = (i / Math.max(1, skirt - 1) * 2 - 1), R = w * (.17 + .16 * r()) * (1.15 - .4 * Math.abs(s)); L.push([x + s * w * (.95 + .25 * r()), y + R * (.35 + .5 * r()), z + (r() - .3) * w * .5, R]); }
  return L;
}
// scatter florets over lobes. eye: cull what the camera can never see
export function grow(L0, seed, { n1 = 17, n2 = 9, sun, eye = null, density = 1, minR = 0, up = .35, scud = 0 } = {}) {
  const r = rng(seed), out = [], S = [sun.x, sun.y, sun.z]; let cur = 0;
  const inside = (p, q, L, skip) => { for (let i = 0; i < L.length; i++) { if (i === skip) continue; const s = L[i], d = Math.hypot(p[0] - s[0], p[1] - s[1], p[2] - s[2]); if (d + q * .25 < s[3] * .97) return true; } return false; };
  const near = p => { const o = []; for (const s of L0) { const d = Math.hypot(p[0] - s[0], p[1] - s[1], p[2] - s[2]); if (d < s[3] * 3.2) o.push([s, d]); } return o; };
  const add = (p, q, n1v, lvl) => {
    const nb = near(p); let nx = 0, ny = 0, nz = 0; for (const [s, d] of nb) { const w = Math.exp(-((d / s[3]) ** 2) * 1.5) / s[3]; nx += (p[0] - s[0]) * w; ny += (p[1] - s[1]) * w; nz += (p[2] - s[2]) * w; }
    let l = Math.hypot(nx, ny, nz) || 1; nx = nx / l * .72 + n1v[0] * .28; ny = ny / l * .72 + n1v[1] * .28; nz = nz / l * .72 + n1v[2] * .28; l = Math.hypot(nx, ny, nz) || 1; nx /= l; ny /= l; nz /= l;
    if (eye) { const ex = eye.x - p[0], ey = eye.y - p[1], ez = eye.z - p[2], el = Math.hypot(ex, ey, ez); if ((nx * ex + ny * ey + nz * ez) / el < -.42) return; }
    let dep = 0; for (const s of L0) { const ox = p[0] - s[0], oy = p[1] - s[1], oz = p[2] - s[2], b = ox * S[0] + oy * S[1] + oz * S[2], c = ox * ox + oy * oy + oz * oz - (s[3] * .92) ** 2, D = b * b - c; if (D <= 0) continue; const h = Math.sqrt(D), t0 = Math.max(0, -b - h), t1 = -b + h; if (t1 > 0) dep += Math.min(t1 - t0, s[3] * 1.3) / s[3]; }
    out.push([...p, q, nx, ny, nz, Math.exp(-Math.max(0, dep - .28) * 1.5), r(), lvl, L0[cur]?.[4] || 0, L0[cur]?.[5] ?? .5]);
  };
  const L1 = [];
  L0.forEach((s, i) => {
    cur = i; add([s[0], s[1], s[2]], s[3] * .98, [0, 0, 1], 0);
    const n = Math.round(n1 * density); for (let k = 0; k < n; k++) { const d = fibo(k, n); if (d[1] < -up - r() * .3) continue; const j = d.map(q => q + (r() - .5) * .5), jl = Math.hypot(...j), q = s[3] * (.30 + .28 * r() ** 1.5), f = s[3] * (.80 + .14 * r()), p = [s[0] + j[0] / jl * f, s[1] + j[1] / jl * f, s[2] + j[2] / jl * f]; if (q < minR || inside(p, q, L0, i)) continue; L1.push([...p, q, j[0] / jl, j[1] / jl, j[2] / jl, i]); }
  });
  L1.forEach((s, i) => {
    cur = s[7]; add([s[0], s[1], s[2]], s[3], [s[4], s[5], s[6]], 1);
    const n = Math.round(n2 * density); for (let k = 0; k < n; k++) { const d = fibo(k, n), j = d.map(q => q + (r() - .5) * .6), jl = Math.hypot(...j); if ((j[0] * s[4] + j[1] * s[5] + j[2] * s[6]) / jl < -.05) continue; const q = s[3] * (.28 + .26 * r()), f = s[3] * (.84 + .16 * r()), p = [s[0] + j[0] / jl * f, s[1] + j[1] / jl * f, s[2] + j[2] / jl * f]; if (q < minR || inside(p, q, L0, -1)) continue; add(p, q, [j[0] / jl, j[1] / jl, j[2] / jl], 2);
      if (r() < scud) { const g = s[3] * (1.5 + r() * .8), h = q * .55; add([s[0] + j[0] / jl * g, s[1] + j[1] / jl * g, s[2] + j[2] / jl * g], h, [j[0] / jl, j[1] / jl, j[2] / jl], 3); } }
  });
  return mesh(out);
}
// an endless billowing floor between z0 and z1 (camera looks down -z)
export function sea(seed, { z0 = 20, z1 = -900, spread = 1.1, tanF = .5, y = 0, amp = 9, sun, x0 = 0, step = 7, grow: gr = .02, r0 = 6 }) {
  const r = rng(seed), out = [], hf = (x, z) => amp * (1.1 * noise1(x * .021 + 7 + noise1(z * .017) * 2.2) + .9 * noise1(z * .027 + 31 + noise1(x * .019 + 5) * 2.) + .5 * noise1(x * .06 + z * .05) + .35 * noise1(x * .05 - z * .07 + 9));
  for (let z = z0; z > z1;) {
    const dist = Math.max(8, z0 - z), st = step * (1 + dist * gr), half = (dist + 40) * tanF * 16 / 9 * spread + 30;
    for (let x = x0 - half; x < x0 + half; x += st * .8) {
      const px = x + (r() - .5) * st * .9, pz = z + (r() - .5) * st, e = st * .5, h = hf(px, pz), gx = (hf(px + e, pz) - hf(px - e, pz)) / (2 * e), gz = (hf(px, pz + e) - hf(px, pz - e)) / (2 * e), R = r0 * (1 + dist * gr) * (.6 + .8 * r()), l = Math.hypot(gx, 1, gz);
      let sh = 0; for (const k of [1.2, 3, 6]) { const s = st * k; sh += Math.max(0, hf(px + sun.x * s, pz + sun.z * s) - (h + sun.y * s + R * .5)) / (amp * .8); }
      out.push([px, y + h - R * .35, pz, R, -gx / l * 1.0, 1 / l, -gz / l, Math.exp(-sh * 1.3), r(), 1, 0, 0]);
      for (let k = 0; k < 2; k++) { const a = r() * TAU, u = .4 + r() * .5, q = R * (.34 + .24 * r()), cx = Math.cos(a) * u, cz = Math.sin(a) * u, cy = Math.sqrt(Math.max(0, 1 - u * u)), nl = Math.hypot(-gx / l + cx * .6, 1 / l + cy * .4, -gz / l + cz * .6); out.push([px + cx * R * .92, y + h - R * .35 + cy * R * .92, pz + cz * R * .92, q, (-gx / l + cx * .6) / nl, (1 / l + cy * .4) / nl, (-gz / l + cz * .6) / nl, Math.exp(-sh * 1.3), r(), 2, 0, 0]); }
    }
    z -= st * .8;
  }
  return mesh(out);
}
export function mesh(P) {
  const n = P.length, c = new Float32Array(n * 4), nn = new Float32Array(n * 4), m = new Float32Array(n * 4); P.forEach((p, i) => { c.set(p.slice(0, 4), i * 4); nn.set(p.slice(4, 8), i * 4); m.set(p.slice(8, 12), i * 4); });
  const g = new THREE.InstancedBufferGeometry(); g.index = geo.index; g.setAttribute('position', geo.getAttribute('position')); g.instanceCount = n;
  g.setAttribute('iC', new THREE.InstancedBufferAttribute(c, 4)); g.setAttribute('iN', new THREE.InstancedBufferAttribute(nn, 4)); g.setAttribute('iM', new THREE.InstancedBufferAttribute(m, 4));
  const o = new THREE.Mesh(g, M); o.frustumCulled = false; const s = new THREE.Scene(); s.add(o); return { scene: s, n, c };
}
// ---- drawing ---------------------------------------------------------------
export function sky(c, pal, o, target) {
  pass(set(SKY, { cam: c.m3, tanF: c.tanF, sun: o.sun, cTop: v(pal.sky[0]), cMid: v(pal.sky[1]), cHor: v(pal.sky[2]), cLow: v(pal.sky[3]), cSun: v(pal.sun), sunSize: .032, stars: 0, streak: .7, time: 0, halo: 1, ...(o.sky || {}) }), target);
}
const dummy = new THREE.Camera();
export function clouds(c, pal, o, sets, target, depth = null) {
  const w = o.w || 1600, h = Math.round(w * 9 / 16), R = RT[w] ||= [rt(w, h, { depth: true }), rt(w, h), rt(w, h)];
  set(M, { ro: c.pos, cam: c.m3, tanF: c.tanF, sun: o.sun, tD: depth, hasD: depth ? 1 : 0, front: o.front ? 1 : 0, dpx: depth ? [1 / depth.image.width, 1 / depth.image.height] : [0, 0], cLit: v(pal.cl[0]), cMid: v(pal.cl[1]), cShd: v(pal.cl[2]), cDeep: v(pal.cl[3]), cRim: v(pal.rim), cFog: v(o.fog || pal.fog), fogD: o.fogD ?? .0016, rim: o.rim ?? .5, wob: o.wob ?? 1, soft: o.soft ?? .014, baseY: o.baseY ?? -1e5, baseH: o.baseH ?? 1, puff: o.puff ?? .45, bias: o.bias ?? 0, vary: o.vary ?? 0, leaf: o.leaf ?? 0, cs: o.cs ?? 0, cst: o.cst ?? 0, res: [w, h], ...(pal.b ? { cB: pal.b.map(v) } : {}) });
  G.r.setRenderTarget(R[0]); G.r.setClearColor(0, 0); G.r.clear(true, true, true); for (const s of sets) G.r.render(s.scene, dummy);
  for (const x of o.more || []) { set(M, { cLit: v(x.pal.cl[0]), cMid: v(x.pal.cl[1]), cShd: v(x.pal.cl[2]), cDeep: v(x.pal.cl[3]), cFog: v(x.fog || x.pal.fog), wob: 1, vary: 0, leaf: 0, cs: 0, baseY: -1e5, baseH: 1, ...(x.u || {}), ...(x.pal.b ? { cB: x.pal.b.map(v) } : {}) }); G.r.setRenderTarget(R[0]); for (const s of x.sets) G.r.render(s.scene, dummy); }
  pass(set(K, { t: R[0].texture, r: o.dab ?? 1.1, px: [1 / w, 1 / h] }), R[1], true); pass(set(TAN, { t: R[1].texture, px: [1 / w, 1 / h] }), R[2], true); pass(set(UPS, { t: R[1].texture, g: R[2].texture, a: o.a ?? 1, px: [1 / w, 1 / h] }), target);
}
// tree crowns from the same florets. ok(x,z) keeps clearings; tintAt(rand,x,z) returns 0 / 1 for the flowering palette
export function forest(seed, { x0, x1, z0, z1, step = 9, ok = () => true, tint = () => 0, eye, sun, r0 = 5.2, hgt = () => 0, fine = 160, tall = 1, scale = () => 1 }) {
  const r = rng(seed), out = [], P = [];
  for (let z = z0; z > z1; z -= step * .82) for (let x = x0; x < x1; x += step) { const px = x + (r() - .5) * step * .9, pz = z + (r() - .5) * step * .9, a = r(), b = r(), c = r(), d = r(); if (!ok(px, pz, a)) continue; const k = scale(px, pz); P.push([px, hgt(px, pz) + r0 * k * (.45 + 1.1 * b * tall), pz, r0 * k * (.72 + .62 * c), tint(d, px, pz), a]); }
  const S = [sun.x, sun.y, sun.z];
  for (const s of P) {
    const D = Math.hypot(s[0] - eye.x, s[1] - eye.y, s[2] - eye.z), n = D < fine ? 26 : D < fine * 2 ? 15 : D < fine * 4 ? 8 : 4, vr = r();
    out.push([s[0], s[1] - s[3] * .25, s[2], s[3], 0, 1, 0, .35, r(), 0, s[4], vr]);
    for (let k = 0; k < n; k++) {
      const d = fibo(k, n), j = [d[0] + (r() - .5) * .5, d[1] * .8 + .22 + (r() - .5) * .4, d[2] + (r() - .5) * .5], l = Math.hypot(...j), q = s[3] * (.34 + .24 * r()) * (n < 9 ? 1.3 : 1), f = s[3] * .78, nx = j[0] / l, ny = j[1] / l, nz = j[2] / l;
      if (ny < -.35) continue; const ex = eye.x - s[0], ey = eye.y - s[1], ez = eye.z - s[2]; if ((nx * ex + ny * ey + nz * ez) / D < -.5) continue;
      const lo = clamp((ny + .35) / 1.1); out.push([s[0] + nx * f, s[1] + ny * f * .86, s[2] + nz * f, q, nx, ny, nz, clamp(.18 + .95 * lo ** .8) * (.75 + .25 * clamp(.5 + (nx * S[0] + nz * S[2]) * .9)), r(), 1, s[4], vr]);
      if (D < fine * .55) for (let m = 0; m < 3; m++) { const e = [nx + (r() - .5) * 1.1, ny + (r() - .3) * 1.1, nz + (r() - .5) * 1.1], el = Math.hypot(...e), g = q * (.42 + .22 * r()); out.push([s[0] + nx * f + e[0] / el * q * .9, s[1] + ny * f * .86 + e[1] / el * q * .9, s[2] + nz * f + e[2] / el * q * .9, g, e[0] / el, e[1] / el, e[2] / el, clamp(.25 + .9 * lo), r(), 2, s[4], vr]); }
    }
  }
  return mesh(out);
}
