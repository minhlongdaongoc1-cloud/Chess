// Ngọc Lũ bronze drum face as a lit relief: 14-ray star, dancers, deer, eighteen Lạc birds, and the school's name in its outer ring.
import { THREE, G, mat, pass, set, OVER, ADD, NOISE } from './gl.js';
import { TAU, lerp, clamp, rgba } from './core.js';
import { curvePath, polyPath, ink, clip } from './draw.js';
import { lac } from './lac.js'; import * as Ty from './type.js';
const TW = 6144, TH = 1536; let polar, M;
export const RINGS = [.20, .275, .31, .42, .455, .56, .60, .74, .78, .90, .94];   // boundaries; each band turns on its own
function person(x, k) { // feathered dancer
  x.lineCap = 'round'; x.lineJoin = 'round'; x.strokeStyle = '#ddd'; x.fillStyle = '#eee';
  x.lineWidth = .010; x.beginPath(); x.moveTo(-.004, -.012); x.lineTo(-.016, .020); x.lineTo(-.012, .046); x.moveTo(.004, -.012); x.lineTo(.018, .018); x.lineTo(.024, .044); x.stroke();
  x.beginPath(); x.moveTo(-.013, -.040); x.lineTo(.011, -.040); x.lineTo(.016, -.004); x.lineTo(.030, .014); x.lineTo(-.024, .014); x.lineTo(-.013, -.006); x.closePath(); x.fill();
  x.lineWidth = .007; x.beginPath(); x.moveTo(.008, -.034); x.lineTo(.028, -.026); x.lineTo(.036, -.044); x.moveTo(-.010, -.034); x.lineTo(-.024, -.022); x.stroke(); x.lineWidth = .005; x.beginPath(); x.moveTo(.036, .040); x.lineTo(.036, -.080 - .006 * (k % 3)); x.stroke();
  x.beginPath(); x.arc(0, -.050, .010, 0, TAU); x.fill(); x.lineWidth = .0045; for (let i = 0; i < 6; i++) { const a = -1.9 + i * .22; x.beginPath(); x.moveTo(-.002, -.056); x.quadraticCurveTo(Math.cos(a) * .024, -.056 + Math.sin(a) * .024, Math.cos(a - .3) * .046, -.052 + Math.sin(a - .3) * .040); x.stroke(); }
}
function house(x) { x.strokeStyle = '#e5e5e5'; x.fillStyle = '#e5e5e5'; x.lineWidth = .009; x.beginPath(); x.moveTo(-.078, -.060); x.quadraticCurveTo(0, -.012, .078, -.060); x.stroke(); x.lineWidth = .006; for (const k of [0, 1, 2]) { x.beginPath(); x.moveTo(-.060 + k * .008, -.038 + k * .012); x.quadraticCurveTo(0, -.002 + k * .012, .060 - k * .008, -.038 + k * .012); x.stroke(); } x.fillRect(-.040, .012, .080, .006); for (const p of [-.036, -.012, .012, .036]) x.fillRect(p - .003, -.004, .006, .050); x.beginPath(); x.arc(-.080, -.064, .007, 0, TAU); x.arc(.080, -.064, .007, 0, TAU); x.fill(); }
function deer(x) { x.fillStyle = '#e8e8e8'; x.strokeStyle = '#e8e8e8'; x.lineWidth = .007; x.lineCap = 'round'; x.fill(curvePath([[.046, -.030], [.030, -.014], [-.036, -.014], [-.046, .002], [-.030, .010], [.024, .010], [.038, -.006], [.056, -.020]], true, .5)); x.beginPath(); for (const [a, b] of [[-.034, -.040], [-.024, -.018], [.018, .012], [.028, .036]]) { x.moveTo(a, .004); x.lineTo(b, .040); } x.stroke(); x.fill(curvePath([[.044, -.034], [.056, -.044], [.074, -.032], [.056, -.022]], true, .5)); x.lineWidth = .005; x.beginPath(); x.moveTo(.052, -.040); x.quadraticCurveTo(.030, -.050, .034, -.074); x.moveTo(.040, -.054); x.lineTo(.024, -.058); x.moveTo(.054, -.042); x.quadraticCurveTo(.058, -.060, .072, -.070); x.moveTo(.060, -.058); x.lineTo(.076, -.054); x.stroke(); }
export function init() {
  if (M) return;
  const c = document.createElement('canvas'); c.width = TW; c.height = TH; const x = c.getContext('2d'); x.fillStyle = '#000'; x.fillRect(0, 0, TW, TH);
  const at = (rm, u, fn, flip = true) => { for (const o of [-1, 0, 1]) { const px = (u + o) * TW; if (px < -500 || px > TW + 500) continue; x.save(); x.translate(px, rm * TH); x.scale(TW / (TAU * rm), flip ? -TH : TH); fn(); x.restore(); } };
  const ring = (r0, r1, n, fn, flip) => { for (let k = 0; k < n; k++) at((r0 + r1) / 2, (k + .5) / n, () => fn(k), flip); }, line = (r, w, g = '#ddd') => { x.fillStyle = g; x.fillRect(0, (r - w / 2) * TH, TW, w * TH); };
  const saw = (r0, r1, n) => { x.fillStyle = '#d8d8d8'; for (let k = 0; k < n; k++) { const a = k / n * TW, b = (k + 1) / n * TW; x.beginPath(); x.moveTo(a, r0 * TH); x.lineTo((a + b) / 2, r1 * TH); x.lineTo(b, r0 * TH); x.fill(); } };
  const circ = (r0, r1, n) => ring(r0, r1, n, () => { const R = (r1 - r0) * .36; x.strokeStyle = '#ddd'; x.lineWidth = R * .30; x.beginPath(); x.arc(0, 0, R, 0, TAU); x.stroke(); x.fillStyle = '#fff'; x.beginPath(); x.arc(0, 0, R * .30, 0, TAU); x.fill(); x.lineWidth = R * .22; const s = TAU * (r0 + r1) / 2 / n / 2; x.beginPath(); x.moveTo(R * .7, R * .7); x.lineTo(s * 2 - R * .7, -R * .7); x.stroke(); });
  // star
  x.fillStyle = '#fff'; for (let k = 0; k < 14; k++) { const u = (k + .5) / 14; x.beginPath(); for (let i = 0; i <= 40; i++) { const r = lerp(0, .196, i / 40), h = r < .062 ? .5 / 14 : .5 / 14 * clamp((.198 - r) / .136) ** 1.05 * (.062 / r) ** .25; x.lineTo((u - h) * TW, r * TH); } for (let i = 40; i >= 0; i--) { const r = lerp(0, .196, i / 40), h = r < .062 ? .5 / 14 : .5 / 14 * clamp((.198 - r) / .136) ** 1.05 * (.062 / r) ** .25; x.lineTo((u + h) * TW, r * TH); } x.fill(); at(.150, (k + 1) / 14, () => { x.strokeStyle = '#cfcfcf'; x.lineWidth = .0045; for (let i = 0; i < 4; i++) { x.beginPath(); x.moveTo(-.024 + i * .006, .036); x.lineTo(0, -.030 + i * .016); x.lineTo(.024 - i * .006, .036); x.stroke(); } x.fillStyle = '#e0e0e0'; x.beginPath(); x.arc(0, .036, .006, 0, TAU); x.fill(); }); }
  for (const r of [.20, .275, .31, .42, .455, .56, .60, .74, .78, .90, .94]) line(r, .0045); line(.985, .030, '#e8e8e8'); line(.955, .004);
  circ(.203, .238, 40); circ(.238, .272, 48); saw(.281, .305, 96);
  ring(.31, .42, 18, k => k % 9 === 4 ? house(x) : person(x, k));
  circ(.422, .453, 76); ring(.455, .56, 20, k => { if (k % 2) deer(x); else { x.save(); x.scale(.040, -.040); x.scale(1, -1); lac(x, 0, 0, 1, 0, 1.2); x.restore(); } });
  saw(.565, .580, 160); x.save(); saw(.597, .582, 160); x.restore();
  ring(.60, .74, 18, () => lac(x, -.004, .012, .098, .06, 1.05));
  circ(.742, .778, 118);
  // outer inscription
  const str = 'TRƯỜNG QUỐC TẾ  ·  ĐẠI HỌC QUỐC GIA HÀ NỘI  ·  HỌC TẬP VÀ SÁNG TẠO CÙNG THẾ GIỚI  ·  ', rn = Ty.run(str, 'black', 1, .05), circL = TAU * .835, sz = circL / rn.w; at(.835, 0, () => { x.save(); x.scale(sz, sz); x.translate(0, .30); x.fillStyle = '#fff'; for (const g of rn.glyphs) { if (g.ch === ' ') continue; for (const o of [0, rn.w]) { x.save(); x.translate(g.x + o, 0); x.fill(g.p); x.restore(); } } x.restore(); });
  saw(.905, .936, 220);
  // soften edges a touch so the relief has slopes
  const d = document.createElement('canvas'); d.width = TW; d.height = TH; const y = d.getContext('2d'); y.filter = 'blur(2px)'; y.drawImage(c, 0, 0);
  polar = new THREE.CanvasTexture(d); polar.flipY = false; polar.colorSpace = THREE.NoColorSpace; polar.wrapS = THREE.RepeatWrapping; polar.generateMipmaps = true; polar.minFilter = THREE.LinearMipmapLinearFilter; polar.magFilter = THREE.LinearFilter; polar.anisotropy = 1;
  M = mat(`uniform sampler2D P,X; uniform mat3 cam; uniform vec3 ro,Ld; uniform float tanF,rot[12],lift,open,time,glow,hot,px; uniform vec4 box; uniform vec3 c0,c1,c2,c3;${NOISE}
  float ringRot(float r){ float a=rot[0]; ${RINGS.map((r, i) => `if(r>${r.toFixed(3)}) a=rot[${i + 1}];`).join('')} return a; }
  float H(vec2 p,float lod){ float r=length(p); if(r>1.) return 0.; float th=atan(p.y,p.x); return textureLod(P,vec2(fract(-th/6.2831853+ringRot(r)),r),lod).r; }
  vec3 X3(vec2 p){ vec2 u=vec2((p.x-box.x)/box.z,(p.y-box.y)/box.w); if(u.x<0.||u.x>1.||u.y<0.||u.y>1.) return vec3(0.); return texture2D(X,vec2(u.x,1.-u.y)).rgb; } float X1(vec2 p){ return X3(p).r; }
  vec4 face(vec2 p,vec3 rd,float dist){
    float r=length(p); if(r>1.) return vec4(0);
    float foot=dist*tanF*2./1080.; float lod=clamp(log2(max(foot*${(TH).toFixed(1)}*.9,.001)),0.,6.); float e=max(.0011,foot*.8);
    float h=H(p,lod),hx=H(p+vec2(e,0),lod),hy=H(p+vec2(0,e),lod);
    float x=lift>0.?X1(p):0.,xx=0.,xy=0.; if(lift>0.){ xx=X1(p+vec2(e*1.5,0)); xy=X1(p+vec2(0,e*1.5)); }
    vec3 n=normalize(vec3(-(hx-h)/e*.0042,-(hy-h)/e*.0042,1.));
    float dome=1.-.12*r*r; vec3 hv=normalize(Ld-rd); float ld=dot(n,normalize(Ld)); float sp=pow(max(dot(n,hv),0.),26.);
    float an=atan(p.y,p.x); float brush=vn(vec2(r*420.,an*3.))*.10+fbm(p*7.)*.22; // polished in circles, oxidised in patches
    float sweep=pow(max(0.,cos(an*1.-time*2.2)),18.)+pow(max(0.,cos(an-time*2.2+3.14159)),18.);
    float L=.27+.33*h+.27*ld*dome+sp*.62+brush-.16+sweep*.30*(.35+.65*h); 
    vec3 c=mix(c0,c1,smoothstep(.34,.40,L)); c=mix(c,c2,smoothstep(.56,.62,L)); c=mix(c,c3,smoothstep(.92,.98,L)); c=mix(c,c*vec3(.55,.95,.95)+vec3(0.,.05,.06),(1.-h)*smoothstep(.55,.75,fbm(p*4.+3.))*.55);
    float st=smoothstep(.20,.0,r); c+=vec3(1.,.72,.30)*glow*(st*1.8*h+exp(-r*r*14.)*.7+.25*h*exp(-pow((r-hot)*9.,2.)));
    c+=vec3(1.,.8,.42)*1.4*h*exp(-pow((r-hot)*16.,2.))*step(.001,hot);
    if(lift>0.){ vec3 xt=X3(p); c*=mix(vec3(1.),vec3(.40,.30,.30),smoothstep(.0,.62,xt.g)*clamp(lift,0.,1.)); float k=x*lift; vec3 tn=normalize(vec3(-(xx-x)/(e*1.5)*.030*lift,-(xy-x)/(e*1.5)*.030*lift,1.)); float tl=dot(tn,normalize(Ld)); vec3 f=mix(vec3(.98,.70,.24),vec3(1.,.97,.88),max(xt.b,smoothstep(-.35,.45,(p.y-box.y)/box.w*2.-1.))); vec3 sd=mix(vec3(.30,.10,.02),vec3(1.,.72,.28),smoothstep(.3,.95,tl)); vec3 t=mix(sd,f,smoothstep(.90,.985,x)); t+=vec3(1.,.95,.8)*pow(max(dot(tn,hv),0.),60.)*.16*step(.9,x); float cover=smoothstep(.04,.12,x)*clamp(lift*4.,0.,1.); c=mix(c,vec3(.10,.03,.0),smoothstep(.0,.04,x)*clamp(lift*4.,0.,1.)*.9); c=mix(c,t,cover); }
    return vec4(c,smoothstep(1.,1.-foot*1.5,r));
  }
  void main(){
    vec2 uv=vUv*2.-1.; vec3 rd=normalize(cam*vec3(uv.x*tanF*16./9.,uv.y*tanF,-1.)); vec4 o=vec4(0); float best=1e9;
    if(open<=0.001){ float t=-ro.z/rd.z; if(t>0.){ o=face((ro+rd*t).xy,rd,t); } }
    else for(int s=0;s<2;s++){ float g=s==0?1.:-1.; float a=open; vec3 q=ro-vec3(-g,0,0); float ca=cos(a),sa=sin(a)*g; // gate leaves hinged on the rim
      vec3 lo=vec3(q.x*ca+q.z*-sa*-1.*-1.,q.y,q.x*sa+q.z*ca),ld=vec3(rd.x*ca-rd.z*sa,rd.y,rd.x*sa+rd.z*ca); lo.x=q.x*ca-q.z*sa; float t=-lo.z/ld.z; if(t<=0.||t>best) continue; vec3 h=lo+ld*t; float lx=h.x*g; if(lx<0.||lx>1.) continue; vec4 f=face(vec2(-g+h.x,h.y),rd,t); if(f.a>.01){ if(ld.z>0.) f.rgb*=.35; f.rgb+=vec3(1.,.9,.7)*smoothstep(.10,.0,1.-lx)*.9; best=t; o=f; } }
    gl_FragColor=vec4(o.rgb*o.a,o.a);
  }`, { P: polar, X: null, cam: new THREE.Matrix3(), ro: new THREE.Vector3(), Ld: new THREE.Vector3(.4, .5, .8), tanF: .5, rot: new Array(12).fill(0), lift: 0, open: 0, time: 0, glow: 0, hot: 0, px: 1, box: new THREE.Vector4(-1, -.5, 2, 1), c0: new THREE.Vector3(.20, .075, .03), c1: new THREE.Vector3(.60, .29, .07), c2: new THREE.Vector3(.95, .63, .20), c3: new THREE.Vector3(1.0, .93, .68) }, OVER);
}
// bevelled lettering that can be pushed up through the metal; lines: [[text, size, y], ...] in a 2048x1024 field
const txc = new Map();
export function press(key, lines, fk = 'dela') {
  if (txc.has(key)) return txc.get(key); const c = document.createElement('canvas'); c.width = 2560; c.height = 1280; const x = c.getContext('2d'); x.fillStyle = '#000'; x.fillRect(0, 0, 2560, 1280); x.lineJoin = 'round';
  const N = 30; for (let i = 0; i <= N; i++) { const g = Math.round(255 * i / N); for (const [s, wd, y, f = fk, tr = 0] of lines) { const z = 100 * wd / Ty.run(s, f, 100, tr * .01).w; Ty.text(x, s, f, z, 1280, y, { align: 'center', track: tr * z / 10000, fill: `rgb(${g},${g},${g})`, stroke: `rgb(${g},${g},${g})`, lw: (N - i) * .3 * Math.max(1.6, z * .008) + .01 }); } }
  const cv = () => { const d = document.createElement('canvas'); d.width = 2560; d.height = 1280; return [d, d.getContext('2d')]; }, tint = (y, k) => { y.globalCompositeOperation = 'multiply'; y.fillStyle = k; y.fillRect(0, 0, 2560, 1280); y.globalCompositeOperation = 'source-over'; };
  { const [d, u] = cv(); u.filter = 'blur(1.5px)'; u.drawImage(c, 0, 0); x.drawImage(d, 0, 0); } // melt the thirty strokes into one slope
  const [g, y] = cv(); y.filter = 'blur(34px)'; y.drawImage(c, 0, 0); y.filter = 'none'; y.globalCompositeOperation = 'lighter'; y.drawImage(g, 0, 0); tint(y, '#00ff00');
  const [b, w] = cv(); w.fillStyle = '#000'; w.fillRect(0, 0, 2560, 1280); w.fillStyle = '#0000ff'; for (const [s, wd, Y, f = fk, tr] of lines) if (tr) { const z = 100 * wd / Ty.run(s, f, 100, tr * .01).w; w.fillRect(0, Y - z * 1.02, 2560, z * 1.4); }
  tint(x, '#ff0000'); x.globalCompositeOperation = 'lighter'; x.drawImage(g, 0, 0); x.drawImage(b, 0, 0);
  const t = new THREE.CanvasTexture(c); t.flipY = false; t.colorSpace = THREE.NoColorSpace; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; txc.set(key, t); return t;
}
export function drawDrum(c, o, target) { pass(set(M, { cam: c.m3, ro: c.pos, tanF: c.tanF, time: 0, glow: 0, hot: 0, lift: 0, open: 0, ...o }), target); }

// the same face drawn only with light: a floor of gold lines that spreads from the centre
let LM; export function light(c, target, o) { init(); LM ||= mat(`uniform sampler2D P; uniform mat3 cam; uniform vec3 ro; uniform float tanF,rot[12],rev,a,far;
  float ringRot(float r){ float a=rot[0]; ${RINGS.map((r, i) => `if(r>${r.toFixed(3)}) a=rot[${i + 1}];`).join('')} return a; }
  void main(){ vec2 uv=vUv*2.-1.; vec3 rd=normalize(cam*vec3(uv.x*tanF*16./9.,uv.y*tanF,-1.)); float t=-ro.z/rd.z; gl_FragColor=vec4(0); if(t<=0.) return; vec2 p=(ro+rd*t).xy; float r=length(p); if(r>1.) return;
    float foot=t*tanF*2./1080./max(.12,abs(rd.z)); float lod=clamp(log2(max(foot*${TH}.*.62,.001)),0.,6.); float h=textureLod(P,vec2(fract(-atan(p.y,p.x)/6.2831853+ringRot(r)),r),lod).r;
    float front=exp(-pow((r-rev)*11.,2.)),vis=smoothstep(rev+.02,rev-.05,r); vec3 g=mix(vec3(1.,.56,.13),vec3(1.,.90,.62),clamp(front+.25*h,0.,1.)); float I=(h*(.80*vis+2.4*front)+front*.16+.10*vis*exp(-r*r*5.))*a*mix(1.,far,smoothstep(-.2,1.,p.y)); gl_FragColor=vec4(g*I,clamp(I*.9,0.,1.)); }`, { P: polar, cam: new THREE.Matrix3(), ro: new THREE.Vector3(), tanF: .5, rot: new Array(12).fill(0), rev: 0, a: 1, far: 1 }, OVER); pass(set(LM, { cam: c.m3, ro: c.pos, tanF: c.tanF, ...o }), target); }
