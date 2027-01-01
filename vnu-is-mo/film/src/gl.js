// WebGL2 plumbing: render targets, full-screen passes, 2D ink layers, optical post stack.
import * as THREE from 'three';
import { W, H } from './core.js';
export { THREE };
export const G = {};
const VS = `varying vec2 vUv; void main(){ vUv=position.xy*.5+.5; gl_Position=vec4(position.xy,0.,1.); }`;
export const NOISE = `
float h11(float n){return fract(sin(n*127.1+311.7)*43758.5453);}
float h21(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
vec2 h22(vec2 p){float n=h21(p);return vec2(n,h21(p+n+17.7));}
float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x),f.y);}
float fbm(vec2 p){float a=.5,s=0.;for(int i=0;i<5;i++){s+=a*vn(p);p=mat2(1.6,1.2,-1.2,1.6)*p;a*=.5;}return s;}
`;
export function mat(fs, uniforms = {}, opt = {}) {
  const u = {}; for (const k in uniforms) u[k] = { value: uniforms[k] };
  const { vs = VS, ...rest } = opt;
  return new THREE.ShaderMaterial({ vertexShader: vs, fragmentShader: `precision highp float; varying vec2 vUv;\n${fs}`, uniforms: u, depthTest: false, depthWrite: false, ...rest });
}
export const OVER = { transparent: true, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, blendSrcAlpha: THREE.OneFactor, blendDstAlpha: THREE.OneMinusSrcAlphaFactor };
export const ADD = { transparent: true, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor };
export function rt(w = W, h = H, { samples = 0, depth = false, type = THREE.HalfFloatType, filter = THREE.LinearFilter } = {}) {
  return new THREE.WebGLRenderTarget(w, h, { samples, depthBuffer: depth, type, minFilter: filter, magFilter: filter, format: THREE.RGBAFormat });
}
let tri, triScene, cam;
export function initGL(canvas) {
  THREE.ColorManagement.enabled = false;
  const r = G.r = new THREE.WebGLRenderer({ canvas, antialias: false, preserveDrawingBuffer: true, alpha: false });
  r.setPixelRatio(1); r.setSize(W, H, false); r.outputColorSpace = THREE.LinearSRGBColorSpace; r.toneMapping = THREE.NoToneMapping; r.autoClear = false;
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 3, -1, 0, -1, 3, 0]), 3));
  tri = new THREE.Mesh(g); tri.frustumCulled = false; triScene = new THREE.Scene(); triScene.add(tri); cam = new THREE.Camera();
  G.scene = rt(W, H, { depth: true }); G.a = rt(W, H, { depth: true }); G.b = rt(W, H, { depth: true }); G.acc = rt(); G.ms = rt(W, H, { samples: 4, depth: true });
  G.pool = {};
}
export function pass(m, target, clear = false) {
  G.r.setRenderTarget(target); if (clear) { G.r.setClearColor(0, 0); G.r.clear(); }
  tri.material = m; G.r.render(triScene, cam);
}
export const set = (m, o) => { for (const k in o) { const u = m.uniforms[k]; if (!u) continue; const v = o[k]; Array.isArray(v) ? (Array.isArray(u.value) ? (u.value = v) : u.value.set(...v)) : (u.value = v); } return m; };
export function clear(target, hex = 0, a = 1) { G.r.setRenderTarget(target); G.r.setClearColor(hex, a); G.r.clear(true, true, true); }

// ---- 2D ink layers -------------------------------------------------------
const layers = {};
export function layer(name, w = W, h = H) {
  let l = layers[name];
  if (!l) {
    const c = document.createElement('canvas'); c.width = w; c.height = h;
    const tex = new THREE.CanvasTexture(c); tex.flipY = false; tex.premultiplyAlpha = true; tex.generateMipmaps = false; tex.minFilter = tex.magFilter = THREE.LinearFilter; tex.colorSpace = THREE.NoColorSpace;
    l = layers[name] = { c, ctx: c.getContext('2d', { willReadFrequently: true }), tex, w, h };
  }
  l.ctx.setTransform(1, 0, 0, 1, 0, 0); l.ctx.globalAlpha = 1; l.ctx.globalCompositeOperation = 'source-over'; l.ctx.filter = 'none'; l.ctx.clearRect(0, 0, w, h);
  return l;
}
let blitM, copyM, addM;
// draw a 2D layer over a target (premultiplied), with opacity / offset / scale
export function blit(l, target, { a = 1, add = false } = {}) {
  l.tex.needsUpdate = true;
  blitM ||= mat(`uniform sampler2D t;uniform float a;void main(){gl_FragColor=texture2D(t,vec2(vUv.x,1.-vUv.y))*a;}`, { t: null, a: 1 }, OVER);
  addM ||= mat(`uniform sampler2D t;uniform float a;void main(){gl_FragColor=texture2D(t,vec2(vUv.x,1.-vUv.y))*a;}`, { t: null, a: 1 }, ADD);
  pass(set(add ? addM : blitM, { t: l.tex, a }), target);
}
export function copy(tex, target, { a = 1, alpha = false } = {}) { copyM ||= mat(`uniform sampler2D t;uniform float a,k;void main(){vec4 c=texture2D(t,vUv);gl_FragColor=vec4(c.rgb,mix(1.,c.a,k))*a;}`, { t: null, a: 1, k: 0 }, OVER); pass(set(copyM, { t: tex, a, k: +alpha }), target); }

// ---- textures ------------------------------------------------------------
export async function loadTex(url, { mip = false, repeat = false } = {}) {
  const im = new Image(); im.src = url; await im.decode();
  const c = await createImageBitmap(im, { premultiplyAlpha: 'premultiply', colorSpaceConversion: 'none' });
  const t = new THREE.Texture(c); t.flipY = false; t.premultiplyAlpha = false; t.colorSpace = THREE.NoColorSpace; t.generateMipmaps = mip; t.minFilter = mip ? THREE.LinearMipmapLinearFilter : THREE.LinearFilter; t.magFilter = THREE.LinearFilter;
  if (repeat) t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.needsUpdate = true; t.userData = { w: im.naturalWidth, h: im.naturalHeight, img: im }; return t;
}

// ---- post: bloom pyramid, lens, grade, grain -----------------------------
const P = {};
export function initPost() {
  P.mips = [2, 4, 8, 16, 32].map(k => [rt(W / k | 0, H / k | 0), rt(W / k | 0, H / k | 0)]);
  P.bright = mat(`uniform sampler2D t;uniform vec2 px;uniform float th;void main(){vec3 c=vec3(0);for(int i=0;i<4;i++){vec2 o=(vec2(float(i&1),float(i>>1))-.5)*px*1.;c+=min(texture2D(t,vUv+o).rgb,vec3(6.));}c*=.25;float l=max(c.r,max(c.g,c.b));gl_FragColor=vec4(c*smoothstep(th,th+.35,l),1.);}`, { t: null, px: new THREE.Vector2(), th: .8 });
  P.down = mat(`uniform sampler2D t;uniform vec2 px;void main(){vec3 c=texture2D(t,vUv).rgb*4.;c+=texture2D(t,vUv+px*vec2(1,1)).rgb+texture2D(t,vUv+px*vec2(-1,1)).rgb+texture2D(t,vUv+px*vec2(1,-1)).rgb+texture2D(t,vUv+px*vec2(-1,-1)).rgb;gl_FragColor=vec4(c/8.,1.);}`, { t: null, px: new THREE.Vector2() });
  P.blur = mat(`uniform sampler2D t;uniform vec2 d;void main(){vec3 c=texture2D(t,vUv).rgb*.227;c+=(texture2D(t,vUv+d*1.385).rgb+texture2D(t,vUv-d*1.385).rgb)*.316;c+=(texture2D(t,vUv+d*3.231).rgb+texture2D(t,vUv-d*3.231).rgb)*.0703;gl_FragColor=vec4(c,1.);}`, { t: null, d: new THREE.Vector2() });
  P.up = mat(`uniform sampler2D t;uniform float k;void main(){gl_FragColor=vec4(texture2D(t,vUv).rgb*k,1.);}`, { t: null, k: 1 }, ADD);
  P.final = mat(`uniform sampler2D t,b;uniform float bloom,ca,vig,grain,seed,inv,sat,con,zb;uniform vec4 flash;uniform vec3 lift,gain;uniform vec2 sh,cen;uniform float rot,zoom;
  ${NOISE}
  uvec2 pcg(uvec2 v){v=v*1664525u+1013904223u;v.x+=v.y*1664525u;v.y+=v.x*1664525u;v^=v>>16u;v.x+=v.y*1664525u;v.y+=v.x*1664525u;v^=v>>16u;return v;}
  vec3 samp(vec2 uv){return texture2D(t,clamp(uv,vec2(.0005),vec2(.9995))).rgb;}
  void main(){
    vec2 uv=vec2(vUv.x,1.-vUv.y),gr=vec2(pcg(uvec2(gl_FragCoord.xy)+uvec2(uint(seed)*1973u,uint(seed)*9277u)))/4294967295.;
    vec2 asp=vec2(16./9.,1.);vec2 q=(uv-.5)*asp;float cr=cos(rot),sr=sin(rot);q=mat2(cr,-sr,sr,cr)*q/zoom;uv=q/asp+.5+sh;
    vec2 d=uv-cen;float r2=dot(d*asp,d*asp);
    vec3 c;
    if(zb>.001){c=vec3(0);float w=0.;float j=gr.x;for(int i=0;i<12;i++){float k=(float(i)+j)/12.;vec2 u=uv-d*zb*k;c+=vec3(samp(u+d*ca*.02).r,samp(u).g,samp(u-d*ca*.02).b);w+=1.;}c/=w;}
    else if(ca>.001){vec2 o=d*ca*.02;c=vec3(samp(uv+o).r,samp(uv).g,samp(uv-o).b);}
    else c=samp(uv);
    vec3 bl=texture2D(b,uv).rgb*bloom;c=c+bl*(1.-clamp(c,0.,1.)*.55);
    c=mix(c,1.-c,inv);
    c=c*gain+lift*(1.-c);
    float l=dot(c,vec3(.299,.587,.114));c=mix(vec3(l),c,sat);c=(c-.5)*con+.5;
    c*=1.-vig*smoothstep(.25,1.25,length((vUv-.5)*asp*1.05));
    c=mix(c,flash.rgb,flash.a);
    c+=(gr.x+gr.y-1.)*grain;
    gl_FragColor=vec4(clamp(c,0.,1.),1.);
  }`, { t: null, b: null, bloom: .5, ca: 0, vig: .2, grain: .02, seed: 0, inv: 0, sat: 1, con: 1, zb: 0, flash: new THREE.Vector4(1, 1, 1, 0), lift: new THREE.Vector3(), gain: new THREE.Vector3(1, 1, 1), sh: new THREE.Vector2(), cen: new THREE.Vector2(.5, .5), rot: 0, zoom: 1 });
  P.accum = mat(`uniform sampler2D t;uniform float w;void main(){gl_FragColor=vec4(pow(max(texture2D(t,vUv).rgb,0.),vec3(2.2))*w,w);}`, { t: null, w: 1 }, ADD);
  P.unacc = mat(`uniform sampler2D t;void main(){gl_FragColor=vec4(pow(max(texture2D(t,vUv).rgb,0.),vec3(1./2.2)),1.);}`, { t: null });
}
export const accumulate = (tex, w) => pass(set(P.accum, { t: tex, w }), G.acc);
export const resolveAccum = target => pass(set(P.unacc, { t: G.acc.texture }), target);
export const POST0 = { bloom: .55, th: .78, ca: .06, vig: .18, grain: .022, inv: 0, sat: 1, con: 1, zb: 0, flash: [1, 1, 1, 0], lift: [0, 0, 0], gain: [1, 1, 1], sh: [0, 0], cen: [.5, .5], rot: 0, zoom: 1 };
export function post(src, p, seed, target = null) {
  p = { ...POST0, ...p };
  const m = P.mips; let prev = src, pw = W, ph = H;
  if (p.bloom > 0) {
    m.forEach(([a, b], i) => {
      pass(i ? set(P.down, { t: prev, px: [1 / pw, 1 / ph] }) : set(P.bright, { t: prev, px: [1 / pw, 1 / ph], th: p.th }), a);
      pass(set(P.blur, { t: a.texture, d: [1 / a.width, 0] }), b); pass(set(P.blur, { t: b.texture, d: [0, 1 / a.height] }), a);
      prev = a.texture; pw = a.width; ph = a.height;
    });
    for (let i = m.length - 1; i > 0; i--) pass(set(P.up, { t: m[i][0].texture, k: .85 }), m[i - 1][0]);
  }
  pass(set(P.final, { t: src, b: m[0][0].texture, ...p, seed: seed % 977 }), target);
}

// pan blur: what a fast tracking camera does to a painted background
let DB; export function dirBlur(tex, target, dx, dy) { DB ||= mat(`uniform sampler2D t;uniform vec2 d;${NOISE}void main(){vec4 c=vec4(0);float j=h21(gl_FragCoord.xy);for(int i=0;i<18;i++){float k=(float(i)+j)/18.-.5;c+=texture2D(t,clamp(vUv+d*k,vec2(.001),vec2(.999)));}gl_FragColor=vec4(c.rgb/18.,1.);}`, { t: null, d: new THREE.Vector2() }); pass(set(DB, { t: tex, d: [dx / W, dy / H] }), target); }
// exact shutter blur for a flat picture under a moving 2D camera. V(t) -> DOMMatrix from picture to screen
let VB; // a cut-out edge: the silhouette of a premultiplied picture, grown by r pixels
let HL; export function halo(tex, target, r, col) { HL ||= mat(`uniform sampler2D t;uniform float r;uniform vec3 c;void main(){float a=0.;for(int i=0;i<28;i++){float q=float(i)*.2243995;vec2 d=vec2(cos(q),sin(q))/vec2(${W}.,${H}.);a=max(a,max(texture2D(t,vUv+d*r).a,texture2D(t,vUv+d*r*.55).a));}a=max(a,texture2D(t,vUv).a);a=smoothstep(.25,.75,a);gl_FragColor=vec4(c*a,a);}`, { t: null, r: 8, c: new THREE.Vector3() }, OVER); HL.uniforms.c.value.set(...col); pass(set(HL, { t: tex, r }), target); }
export function viewBlur(tex, target, V, t, open = .5 / 60, flip = false) { // flip: the picture is a render target, not a 2D layer
  VB ||= mat(`uniform sampler2D t;uniform vec3 a0,b0,a1,b1;uniform float f;${NOISE}void main(){vec3 p=vec3(vUv.x*${W}.,(1.-vUv.y)*${H}.,1.);vec2 q0=vec2(dot(a0,p),dot(b0,p)),q1=vec2(dot(a1,p),dot(b1,p));vec4 c=vec4(0);float j=h21(gl_FragCoord.xy);for(int i=0;i<24;i++){vec2 q=mix(q0,q1,(float(i)+j)/24.)/vec2(${W}.,${H}.);if(f>.5)q.y=1.-q.y;c+=texture2D(t,clamp(q,vec2(.001),vec2(.999)));}gl_FragColor=c/24.;}`, { t: null, f: 0, a0: new THREE.Vector3(), b0: new THREE.Vector3(), a1: new THREE.Vector3(), b1: new THREE.Vector3() }, OVER);
  const N = V(t), m = d => N.multiply(V(t + d).inverse()), A = m(-open / 2), B = m(open / 2); pass(set(VB, { t: tex, f: +flip, a0: [A.a, A.c, A.e], b0: [A.b, A.d, A.f], a1: [B.a, B.c, B.e], b1: [B.b, B.d, B.f] }), target);
}
// out of focus: a wide, clean blur at quarter size, laid back over the picture. r in pixels
let SO; export function soft(tex, target, r) {
  SO ||= { m: mat(`uniform sampler2D t;uniform vec2 d;void main(){vec4 c=texture2D(t,vUv);float w=1.;for(int i=1;i<=11;i++){float k=float(i)/11.,g=exp(-k*k*2.6);c+=(texture2D(t,vUv+d*k)+texture2D(t,vUv-d*k))*g;w+=2.*g;}gl_FragColor=c/w;}`, { t: null, d: new THREE.Vector2() }), x: mat(`uniform sampler2D a,b;uniform float k;void main(){gl_FragColor=mix(texture2D(a,vUv),texture2D(b,vUv),k);}`, { a: null, b: null, k: 1 }), q: [0, 1].map(() => rt(W / 4, H / 4)) };
  const [a, b] = SO.q, s = Math.max(r, 5) * 1.6; pass(set(SO.m, { t: tex, d: [5 / W, 0] }), a); pass(set(SO.m, { t: a.texture, d: [0, 5 / H] }), b);
  for (const k of [1, .45]) { pass(set(SO.m, { t: b.texture, d: [s * k / W, 0] }), a); pass(set(SO.m, { t: a.texture, d: [0, s * k / H] }), b); } pass(set(SO.x, { a: tex, b: b.texture, k: clamp01(r / 5) }), target);
}
const clamp01 = x => Math.min(1, Math.max(0, x));
