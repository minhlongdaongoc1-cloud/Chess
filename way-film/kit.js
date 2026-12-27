// Shared nature tools: noise, signed distance fields of type, even scattering, branching growth (one rule for leaf veins, bronchi, vessels, rivers, twigs), leaves, the golden drop.
import {T,C,lin,mesh,custom,Yarn,Inst,clamp,lerp,rnd,noise1,shared} from './engine.js';

// ---------------------------------------------------------------- GLSL noise (put in custom({decl:NZ+...})). Costs: vn 8 hashes, fbm 4 x vn, fbm2 4 x vn2 (4 hashes each), vor2 9 hashes
export const NZ=`
float h31(vec3 p){p=fract(p*.1031);p+=dot(p,p.zyx+31.32);return fract((p.x+p.y)*p.z);}
float h21(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
vec2 h22(vec2 p){vec3 q=fract(vec3(p.xyx)*vec3(.1031,.1030,.0973));q+=dot(q,q.yzx+33.33);return fract((q.xx+q.yz)*q.zy);}
float vn(vec3 p){vec3 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(mix(h31(i),h31(i+vec3(1,0,0)),f.x),mix(h31(i+vec3(0,1,0)),h31(i+vec3(1,1,0)),f.x),f.y),mix(mix(h31(i+vec3(0,0,1)),h31(i+vec3(1,0,1)),f.x),mix(h31(i+vec3(0,1,1)),h31(i+vec3(1,1,1)),f.x),f.y),f.z);}
float vn2(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x),f.y);}
float fbm(vec3 p){float s=0.,a=.5;for(int i=0;i<4;i++){s+=a*vn(p);p=p*2.03+7.1;a*=.5;}return s;}
float fbm2(vec2 p){float s=0.,a=.5;for(int i=0;i<4;i++){s+=a*vn2(p);p=mat2(1.6,1.2,-1.2,1.6)*p+3.7;a*=.5;}return s;}
vec2 vor2(vec2 p){vec2 i=floor(p),f=fract(p);float a=8.,b=8.;for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++){vec2 g=vec2(x,y),r=g+h22(i+g)-f;float d=dot(r,r);if(d<a){b=a;a=d;}else if(d<b)b=d;}return sqrt(vec2(a,b));}
`; // vor2 = distances to nearest and 2nd nearest cell centre: b-a = 0 on cell walls

// ---------------------------------------------------------------- signed distance field of anything drawn in black/white on a canvas
// const f=sdf(1024,576,g=>{g.fillStyle='#000';text(g,'vân',..)},{range:160}); f.at(x,y) = signed distance in px (positive INSIDE the shape); f.tex = texture, .r = clamp(dist/range*.5+.5)
export function sdf(w,h,draw,o={}){const c=document.createElement('canvas');c.width=w;c.height=h;const g=c.getContext('2d',{willReadFrequently:true});draw(g);const a=g.getImageData(0,0,w,h).data,I=1e20,out=new Float64Array(w*h),inn=new Float64Array(w*h);
 for(let i=0;i<w*h;i++){const q=a[i*4+3]/255;out[i]=q>=1?0:q<=0?I:Math.max(0,.5-q)**2;inn[i]=q>=1?I:q<=0?0:Math.max(0,q-.5)**2}
 const n=Math.max(w,h),f=new Float64Array(n),d=new Float64Array(n),v=new Int32Array(n),z=new Float64Array(n+1);
 const e1=(A,off,st,m)=>{for(let q=0;q<m;q++)f[q]=A[off+q*st];let k=0;v[0]=0;z[0]=-I;z[1]=I;for(let q=1;q<m;q++){let s;do{const r=v[k];s=(f[q]-f[r]+q*q-r*r)/(q-r)/2}while(s<=z[k]&&--k>-1);k++;v[k]=q;z[k]=s;z[k+1]=I}for(let q=0,k=0;q<m;q++){while(z[k+1]<q)k++;const r=v[k];A[off+q*st]=f[r]+(q-r)*(q-r)}};
 for(const A of[out,inn]){for(let x=0;x<w;x++)e1(A,x,w,h);for(let y=0;y<h;y++)e1(A,y*w,1,w)}
 const D=new Float32Array(w*h);for(let i=0;i<w*h;i++)D[i]=Math.sqrt(inn[i])-Math.sqrt(out[i]);
 const R=o.range??128,H=new Uint16Array(w*h);for(let i=0;i<w*h;i++)H[i]=T.DataUtils.toHalfFloat(clamp(D[i]/R*.5+.5));const tex=new T.DataTexture(H,w,h,T.RedFormat,T.HalfFloatType);tex.minFilter=tex.magFilter=T.LinearFilter;tex.flipY=false;tex.needsUpdate=true;
 return{w,h,data:D,range:R,tex, // sample tex in GLSL with texture2D(t,vec2(x/w,y/h)) where y counts DOWN from the top of the canvas; distance px = (v-.5)*2.*range
  at(x,y){x=clamp(x,0,w-1.001);y=clamp(y,0,h-1.001);const i=x|0,j=y|0,u=x-i,t=y-j,k=j*w+i;return lerp(lerp(D[k],D[k+1],u),lerp(D[k+w],D[k+w+1],u),t)}}}

// ---------------------------------------------------------------- blue-noise points (min distance r) inside(x,y) of a w x h box. Deterministic. -> [[x,y],...]
export const rng=s=>()=>{s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};
export function scatter(w,h,r,inside=()=>true,seed=1){const R=rng(seed),cs=r/Math.SQRT2,W=Math.ceil(w/cs),H=Math.ceil(h/cs),grid=new Int32Array(W*H).fill(-1),P=[],act=[];
 const add=(x,y)=>{grid[(y/cs|0)*W+(x/cs|0)]=P.length;act.push(P.length);P.push([x,y])};const ok=(x,y)=>{if(x<0||y<0||x>=w||y>=h)return false;const i=x/cs|0,j=y/cs|0;for(let b=Math.max(0,j-2);b<=Math.min(H-1,j+2);b++)for(let a=Math.max(0,i-2);a<=Math.min(W-1,i+2);a++){const q=grid[b*W+a];if(q>=0&&(P[q][0]-x)**2+(P[q][1]-y)**2<r*r)return false}return true};
 add(R()*w,R()*h);while(act.length){const k=R()*act.length|0,p=P[act[k]];let f=false;for(let t=0;t<14;t++){const a=R()*6.2832,d=r*(1+R()),x=p[0]+Math.cos(a)*d,y=p[1]+Math.sin(a)*d;if(ok(x,y)){add(x,y);f=true;break}}if(!f){act[k]=act[act.length-1];act.pop()}}
 return P.filter(p=>inside(p[0],p[1]))}

// ---------------------------------------------------------------- grow(): space colonisation. THE rule of this film: the same code grows leaf veins, bronchi, blood vessels, a river delta, twigs, roots.
// attr = points to reach [[x,y,z?],...] (e.g. scatter() inside a leaf outline / volume points inside a body), roots = start points [[x,y,z?],...], step = segment length, infl = how far a point attracts, kill = distance at which a point is reached,
// bias = constant pull [x,y,z], jit = wobble, leafR = radius of the thinnest twig, pow = pipe-model exponent (2 = area preserving, 3 = Murray's law for vessels)
// -> {n,P:Float32Array(xyz),par:Int32Array,r:Float32Array,d:Float32Array (path length from the root / longest, 0..1),kids:Uint8Array}
export function grow(o){const at=o.attr,M=at.length,step=o.step??1,kill=(o.kill??step*2)**2,infl=(o.infl??1e9)**2,max=o.max??9000,B=o.bias||[0,0,0],jit=o.jit??.12,R=rng(o.seed??7);
 const P=[],par=[],nd=new Float64Array(M).fill(1e18),ni=new Int32Array(M).fill(-1),live=[];for(let i=0;i<M;i++)live.push(i);
 const upd=k=>{const x=P[k][0],y=P[k][1],z=P[k][2];for(let q=live.length-1;q>=0;q--){const i=live[q],a=at[i],d=(a[0]-x)**2+(a[1]-y)**2+((a[2]||0)-z)**2;if(d<nd[i]){nd[i]=d;ni[i]=k;if(d<kill){live[q]=live[live.length-1];live.pop()}}}};
 for(const r of o.roots){P.push([r[0],r[1],r[2]||0]);par.push(-1);upd(P.length-1)}
 const last=[];for(let it=0;it<(o.iter??2000)&&live.length&&P.length<max;it++){const acc=new Map();for(const i of live){if(nd[i]>infl)continue;const k=ni[i],a=at[i],p=P[k],l=Math.sqrt(nd[i])||1;let s=acc.get(k);if(!s)acc.set(k,s=[0,0,0]);s[0]+=(a[0]-p[0])/l;s[1]+=(a[1]-p[1])/l;s[2]+=((a[2]||0)-p[2])/l}
  if(!acc.size)break;let grew=0;for(const[k,s]of acc){let l=Math.hypot(...s)||1;let v=[s[0]/l+B[0]+(R()-.5)*2*jit,s[1]/l+B[1]+(R()-.5)*2*jit,s[2]/l+B[2]+(o.flat?0:(R()-.5)*2*jit)];l=Math.hypot(...v)||1;const p=P[k],q=[p[0]+v[0]/l*step,p[1]+v[1]/l*step,p[2]+v[2]/l*step];
   const L=last[k];if(L&&Math.hypot(L[0]-q[0],L[1]-q[1],L[2]-q[2])<step*.35){for(let j=live.length-1;j>=0;j--)if(ni[live[j]]==k){live[j]=live[live.length-1];live.pop()}continue}
   last[k]=q;P.push(q);par.push(k);grew++;upd(P.length-1);if(P.length>=max)break}if(!grew&&!live.length)break}
 const n=P.length,kids=new Uint8Array(n),r=new Float32Array(n),d=new Float32Array(n),pw=o.pow??2.4,lr=o.leafR??.1;for(let i=n-1;i>=0;i--){if(!kids[i])r[i]=lr**pw;if(par[i]>=0){r[par[i]]+=r[i];kids[par[i]]++}}
 let mx=1e-9;for(let i=0;i<n;i++){r[i]=r[i]**(1/pw);const q=par[i];d[i]=q<0?0:d[q]+Math.hypot(P[i][0]-P[q][0],P[i][1]-P[q][1],P[i][2]-P[q][2]);mx=Math.max(mx,d[i])}for(let i=0;i<n;i++)d[i]/=mx;
 const PP=new Float32Array(n*3);P.forEach((p,i)=>PP.set(p,i*3));return{n,P:PP,par:Int32Array.from(par),r,d,kids,len:mx}}
// split a grown tree into smooth branches: [{pts:[[x,y,z,r],...],d0,d1}] (d0..d1 = distance from the root 0..1)
export function branches(t,smooth=2){const ch=Array.from({length:t.n},()=>[]);for(let i=0;i<t.n;i++)if(t.par[i]>=0)ch[t.par[i]].push(i);const S=new Float32Array(t.P);for(let s=0;s<smooth;s++){const Q=S.slice();for(let i=0;i<t.n;i++){const p=t.par[i];if(p<0||!ch[i].length)continue;let c=ch[i][0];for(const q of ch[i])if(t.r[q]>t.r[c])c=q;for(let k=0;k<3;k++)S[i*3+k]=Q[i*3+k]*.5+(Q[p*3+k]+Q[c*3+k])*.25}}
 const out=[];for(let i=0;i<t.n;i++){if(t.par[i]>=0&&ch[i].length==1)continue;for(const c of ch[i]){const L=[i,c];let k=c;while(ch[k].length==1){k=ch[k][0];L.push(k)}out.push({pts:L.map((q,j)=>[S[q*3],S[q*3+1],S[q*3+2],j?t.r[q]:t.r[c]]),d0:t.d[i],d1:t.d[k]})}}return out}
// GrowYarn: a grown tree as smooth round tubes that can GROW (uniform uG 0..1 = front travelling from the root to the tips) in one draw call.
//  o: {seg:12,tube:0|6 (0 = ribbon shaded as a cylinder, cheapest),color,scale (radius multiplier),warp:GLSL 'vec3 warp(vec3 p,vec4 A){return p;}' (sway, breathing; A = row,d0,d1,random),
//      tint:GLSL as in Yarn (distance from the root at u is mix(A.y,A.z,u*uF) -> helper float dd(float u,vec4 A)), uniforms, decl, silk, gloss}.   y.u.uG.value = front.   y.mesh -> scene
export function GrowYarn(t,o={}){const br=Array.isArray(t)?t:branches(t),seg=o.seg??12,n=br.length,w=seg+1,data=new Float32Array(w*n*4);
 br.forEach((b,i)=>{const p=b.pts,cum=[0];for(let k=1;k<p.length;k++)cum.push(cum[k-1]+Math.hypot(p[k][0]-p[k-1][0],p[k][1]-p[k-1][1],p[k][2]-p[k-1][2]));const L=cum[cum.length-1]||1;let j=0;for(let k=0;k<w;k++){const s=k/seg*L;while(j<p.length-2&&cum[j+1]<s)j++;const f=clamp((s-cum[j])/((cum[j+1]-cum[j])||1));for(let c=0;c<4;c++)data[(i*w+k)*4+c]=lerp(p[j][c],p[j+1][c],f)}});
 const tex=new T.DataTexture(data,w,n,T.RGBAFormat,T.FloatType);tex.minFilter=tex.magFilter=T.NearestFilter;tex.needsUpdate=true;
 const y=new Yarn({n,seg,tube:o.tube??0,silk:o.silk??0,gloss:o.gloss??0,ref:o.ref||[.2,.3,.93],eps:.5/seg,uniforms:{tPath:{value:tex},uG:{value:1},uRs:{value:o.scale??1},...(o.uniforms||{})},
  decl:`uniform sampler2D tPath;uniform float uG,uRs;${o.decl||''}
float gf(vec4 A){return clamp((uG-A.y)/max(A.z-A.y,1e-4),0.,1.);}
float dd(float u,vec4 A){return mix(A.y,A.z,u*gf(A));}
vec4 smp(float u,vec4 A){float x=clamp(u,0.,1.)*${seg}.;int i=int(min(x,${seg-1}.));return mix(texelFetch(tPath,ivec2(i,int(A.x+.5)),0),texelFetch(tPath,ivec2(i+1,int(A.x+.5)),0),x-float(i));}
${o.warp||'vec3 warp(vec3 p,vec4 A){return p;}'}`,
  path:'vec3 path(float u,vec4 A,vec4 B){return warp(smp(u*gf(A),A).xyz,A);}',
  thick:`float thick(float u,vec4 A,vec4 B){float f=gf(A);return f<=0.?0.:smp(u*f,A).w*uRs*(uG>=1.?1.:smoothstep(0.,.05,uG-dd(u,A)));}`,tint:o.tint});
 for(let i=0;i<n;i++)y.set(i,[i,br[i].d0,br[i].d1,rnd(i)],[0,0,0,0],o.color||C.leaf,1);y.done();y.br=br;return y}
// the same tree drawn on a 2D canvas (bake veins into a texture). map(x,y)->[px,py]
export function drawTree(g,t,map,k=1,col='#fff'){g.strokeStyle=col;g.lineCap='round';g.lineJoin='round';for(const b of Array.isArray(t)?t:branches(t)){for(let i=1;i<b.pts.length;i++){const p=map(b.pts[i-1][0],b.pts[i-1][1]),q=map(b.pts[i][0],b.pts[i][1]);g.lineWidth=Math.max(.4,(b.pts[i-1][3]+b.pts[i][3])*k);g.beginPath();g.moveTo(...p);g.lineTo(...q);g.stroke()}}}

// ---------------------------------------------------------------- leaf blade: lies in the xy plane, stalk at the origin, tip at +y = 1, width w, front face +z. fold = V along the midrib, curl = tip bends back. uv: x 0..1 across (.5 = midrib), y 0..1 along
export function leafGeo(o={}){const nx=o.nx??6,ny=o.ny??10,w=o.w??.42,fold=o.fold??.25,curl=o.curl??.35,pk=o.peak??.42,pos=[],uv=[],ix=[];const prof=o.prof||(t=>{const a=pk/(1-pk)*1.0;return Math.pow(t/pk,pk*1.6)*Math.pow((1-t)/(1-pk),(1-pk)*1.6)});
 for(let j=0;j<=ny;j++)for(let i=0;i<=nx;i++){const t=j/ny,s=i/nx*2-1,W=(j==0||j==ny?.004:prof(t))*w*.5;const x=s*W;pos.push(x,t-curl*curl*.25*t*t*t,Math.abs(x)*fold-curl*t*t*.5);uv.push(i/nx,t);if(i<nx&&j<ny){const a=j*(nx+1)+i;ix.push(a,a+1,a+nx+1,a+1,a+nx+2,a+nx+1)}}
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(pos,3));g.setAttribute('uv',new T.Float32BufferAttribute(uv,2));g.setIndex(ix);g.computeVertexNormals();return g}
// living leaf material: lit front, light shining through from behind, simple feather veins (for leaves smaller than ~300 px; close-ups need a baked grow() vein texture). Works with instancing (instanceColor tints)
export const leafMat=(o={})=>custom({side:T.DoubleSide,col:o.col||C.leaf,gloss:o.gloss??.25,uniforms:{uTr:{value:o.trans??.9},...(o.uniforms||{})},surf:o.surf,vdecl:o.vdecl,decl:'uniform float uTr;'+(o.decl||''),
 albedo:`vec3 albedo(vec3 base,vec2 q,vec3 P,vec3 n,inout float gloss,inout float emi){float a=abs(q.x-.5)*2.,m=1.-smoothstep(.0,.05,a);float s=abs(fract(q.y*${(o.veins??9).toFixed(1)}-a*1.1)-.5)*2.;float v=max(m,(1.-smoothstep(.0,.22,1.-s))*.55*(1.-a*.6));base*=1.+.35*v;gT=base*vec3(1.05,1.25,.45)*uTr*(1.-.35*v);return base*.8;}`});

// ---------------------------------------------------------------- THE GOLDEN DROP: the hero that crosses the whole film (dew, sap, nectar, light ... finally the dot under the e of "Viet"). Always use this one.
// const d=new Drop(); scene.add(d.m); d.set(x,y,z,radius,stretch=0 (0 = sphere, 1 = long teardrop),dir=[0,-1,0] direction of motion). Emissive: use e.post.bloom ~.5
export class Drop{constructor(o={}){this.u={uSt:{value:0},uGl:{value:o.glow??1}};const g=new T.SphereGeometry(1,40,28);this.mat=custom({col:'#FFC23A',gloss:1,decl:'uniform float uSt,uGl;',uniforms:this.u,surf:'void surf(inout vec3 p,inout vec3 n,vec2 q){float k=max(p.y,0.);p.xz*=mix(1.,1.-.62*k,uSt);p.y+=uSt*k*k*1.5;p.xz*=1.-.12*uSt;n=normalize(n+vec3(0.,uSt*.45*k,0.));}',
  albedo:'vec3 albedo(vec3 b,vec2 q,vec3 P,vec3 n,inout float gloss,inout float emi){vec3 v=normalize(cameraPosition-P);float f=max(dot(n,v),0.);vec3 c=mix(vec3(.75,.19,.01),vec3(1.,.62,.10),smoothstep(.05,.9,f));c=mix(c,vec3(1.25,1.02,.5),smoothstep(.72,1.,f)*.8);emi=.62;return c*uGl*1.15;}'});this.m=mesh(g,this.mat)}
 set(x,y,z,r,st=0,dir=[0,-1,0]){this.m.position.set(x,y,z);this.m.scale.setScalar(Math.max(r,1e-5));this.u.uSt.value=st;this.m.quaternion.setFromUnitVectors(new T.Vector3(0,1,0),new T.Vector3(-dir[0],-dir[1],-dir[2]).normalize());this.m.visible=r>1e-4}}

// ---------------------------------------------------------------- HAND-OFF PICTURES (1920x1080 canvas). The last frames of one module and the first frames of the next must BOTH equal these, with e.post at its defaults.
// the golden drop seen on a flat canvas (used only at hand-offs and as type marks); r = body radius px
export function baton(g,x,y,r,a=1){if(r<=0||a<=0)return;g.save();g.globalAlpha*=a;let q=g.createRadialGradient(x,y,r*.6,x,y,r*4.2);q.addColorStop(0,'rgba(255,176,40,.55)');q.addColorStop(.35,'rgba(255,160,40,.16)');q.addColorStop(1,'rgba(255,150,30,0)');g.fillStyle=q;g.fillRect(x-r*4.3,y-r*4.3,r*8.6,r*8.6);q=g.createRadialGradient(x-r*.18,y-r*.22,0,x,y,r);q.addColorStop(0,'#FFF3C2');q.addColorStop(.38,'#FFCF55');q.addColorStop(.8,'#F59A16');q.addColorStop(1,'#C65A06');g.fillStyle=q;g.beginPath();g.arc(x,y,r,0,7);g.fill();g.restore()}
const rad=(g,x,y,r,c0,c1)=>{const q=g.createRadialGradient(x,y,0,x,y,r);q.addColorStop(0,c0);q.addColorStop(1,c1);g.fillStyle=q;g.fillRect(0,0,1920,1080)};
export const pool=(g,drop=26)=>{rad(g,960,500,1150,'#1A5C61','#0A2B30');baton(g,960,540,drop)};              // H1, beat 12: still teal water from above, the drop touching it
export const warmMist=(g,drop=14)=>{rad(g,960,560,1200,'#FBF0D8','#EAD8B6');baton(g,960,640,drop)};             // H3, beat 41: warm morning mist
export const whiteMist=(g,drop=16)=>{rad(g,960,500,1200,'#F5F8EE','#E2EAD7');baton(g,960,700,drop)};            // H4, beat 46: white morning mist
// H2, beat 25: the sun standing on the horizon. o: {x,y,r sun, hor horizon y, land 0..1 amount of dark ridges}
export function dawn(g,o={}){const h=o.hor??600,x=o.x??960,y=o.y??600,r=o.r??110,q=g.createLinearGradient(0,h-600,0,h);[[0,'#0E2E36'],[.42,'#2C6067'],[.66,'#6E8F83'],[.82,'#EFA468'],[1,'#FFD48E']].forEach(c=>q.addColorStop(...c));g.fillStyle='#0E2E36';g.fillRect(0,0,1920,1080);g.fillStyle=q;g.fillRect(0,h-600,1920,1700);
 let w=g.createRadialGradient(x,y,r*.8,x,y,r*7);w.addColorStop(0,'rgba(255,214,120,.85)');w.addColorStop(.25,'rgba(255,180,90,.35)');w.addColorStop(1,'rgba(255,150,80,0)');g.fillStyle=w;g.fillRect(0,0,1920,1080);w=g.createRadialGradient(x,y,0,x,y,r);w.addColorStop(0,'#FFFDF0');w.addColorStop(.7,'#FFEFB0');w.addColorStop(1,'#FFD056');g.fillStyle=w;g.beginPath();g.arc(x,y,r,0,7);g.fill();
 const L=o.land??1;if(L>0)[['#C08A62','#F0BE8C',10,.0021,30,0,2],['#7C7A5C','#E3AE7E',40,.0033,50,3,4],['#3C5A45','#B99A72',98,.0024,70,7,8],['#143626','#5E7558',176,.0017,92,11,15],['#081C12','#06150D',300,.0011,120,17,26]].forEach(([c,m,d,f,a,s,tr])=>{const top=i=>h+(1-L)*560+d-a*(.5+.5*Math.sin(i*f*3.1+s)*Math.cos(i*f*1.3+s*2.1)+.12*Math.sin(i*f*9+s))-tr*(tr?.9*Math.abs(noise1(i/(tr*1.7),s))+.55*Math.abs(noise1(i/(tr*.62)+9,s+5))+.3*Math.abs(noise1(i/(tr*.21)+3,s+9)):0);const q=g.createLinearGradient(0,h+(1-L)*560+d-a,0,h+(1-L)*560+d+a*1.1);q.addColorStop(0,c);q.addColorStop(.45,c);q.addColorStop(1,m);g.fillStyle=q;g.beginPath();g.moveTo(0,1080);for(let i=0;i<=1920;i+=3)g.lineTo(i,top(i));g.lineTo(1920,1080);g.fill()})}
