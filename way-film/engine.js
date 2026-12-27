// Accumulation renderer: every output frame = N jittered sub-frames averaged in linear light.
// One mechanism gives motion blur, depth of field, soft shadows, sky occlusion and anti-aliasing.
import * as T from 'three';
export {T};
export const BPM=72, BEAT=60/BPM, FPB=50;                 // resting human heart rate: 1 beat = 50 frames @60fps = .8333 s; the film is 54 beats = 45 s
export const C={night:'#050D09',forest:'#0B2417',deep:'#12382A',moss:'#4A7132',leaf:'#8CC63F',sprout:'#C9E86F',sun:'#F6B92F',amber:'#E88A2C',coral:'#FF8F62',laterite:'#A9472C',bark:'#3A281C',wood:'#C9985A',stone:'#8B8A7C',mist:'#EDF2E4',sky:'#D3E6DC',water:'#1E6E73',paper:'#EDF2E4',white:'#FFFFFF',warm:'#F3E7CF',
 // the colour code of the words: nature green, body coral, shared gold (D = darker twins for light backgrounds)
 nat:'#B4E05A',body:'#FF8F6E',both:'#F9C846',natD:'#1F5A2C',bodyD:'#CF452B',bothD:'#A8690C'};
export const lin=h=>new T.Color(h);                       // sRGB hex -> linear T.Color
export const mixc=(a,b,t)=>lin(a).lerp(lin(b),t);         // mix in linear light, returns T.Color
export const css=(a,b,t)=>'#'+mixc(a,b,Math.min(1,Math.max(0,t))).getHexString(); // same, as css string for canvas
export const V3=(x,y,z)=>new T.Vector3(x,y,z);
export const clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x));
export const ph=(b,a,z)=>clamp((b-a)/(z-a));              // phase of beat b inside [a,z], clamped 0..1
export const lerp=(a,b,t)=>a+(b-a)*t;
export const E={ // easings on 0..1
 o2:t=>1-(1-t)**2,o3:t=>1-(1-t)**3,o4:t=>1-(1-t)**4,o5:t=>1-(1-t)**5,oX:t=>t>=1?1:1-2**(-10*t),i2:t=>t*t,i3:t=>t**3,i4:t=>t**4,i5:t=>t**5,iX:t=>t<=0?0:2**(10*t-10),
 io3:t=>t<.5?4*t**3:1-(2-2*t)**3/2,io5:t=>t<.5?16*t**5:1-(2-2*t)**5/2,ioS:t=>.5-.5*Math.cos(Math.PI*t),
 ioX:t=>t<=0?0:t>=1?1:t<.5?2**(20*t-10)/2:(2-2**(-20*t+10))/2,
 back:(t,s=1.7)=>1+(s+1)*(t-1)**3+s*(t-1)**2};
export const spring=(t,w=9,d=4)=>t<=0?0:1-Math.exp(-d*t)*(Math.cos(w*t)+d/w*Math.sin(w*t)); // t in beats; settles at 1
export const kick=(b,hits,d=3)=>hits.reduce((s,h)=>s+(b>=h?Math.exp(-(b-h)*d):0),0);         // decaying pulses at the given beats
export const rnd=i=>{const x=Math.sin(i*127.1+311.7)*43758.5453;return x-Math.floor(x)};      // deterministic 0..1
export const noise1=(x,s=0)=>{const i=Math.floor(x),f=x-i,u=f*f*(3-2*f);return lerp(rnd(i+s*57),rnd(i+1+s*57),u)*2-1}; // smooth -1..1

// ---------------------------------------------------------------- lighting (shared by every 3D material)
export const LIGHT_GLSL=`
uniform float uFogA,uFogB,uSky,uKey,uAmb,uGlow,uEnv;uniform vec3 uBg,uKeyC,uSkyC,uL,uD,uZen,uSun,uSunC;uniform vec4 uHf;
vec3 gT=vec3(0.),gDir=vec3(0.,0.,-1.);
vec3 skyc(vec3 d){float s=max(dot(d,uSun),0.);return mix(uBg,uZen,pow(clamp(d.y,0.,1.),.55))+uSunC*uGlow*(.22*pow(s,5.)+.5*pow(s,70.));}
uniform mat4 uML,uMD;uniform sampler2D tL,tD;uniform vec2 uB;
float hs(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
float sh(mat4 M,sampler2D t,vec3 p,float r){vec4 q=M*vec4(p,1.);vec3 c=q.xyz*.5+.5;c.xy+=(vec2(hs(gl_FragCoord.xy+uB.y),hs(gl_FragCoord.yx+uB.y*1.7+9.))-.5)*r;if(c.x<0.||c.x>1.||c.y<0.||c.y>1.||c.z>1.)return 1.;return texture2D(t,c.xy).r<c.z?0.:1.;}
float softbox(vec2 p,vec2 c,vec2 h,float s){vec2 d=abs(p-c)-h;return smoothstep(s,-s,max(d.x,d.y));}
float envl(vec3 r){float e=0.;if(r.y>0.){vec2 q=r.xz/(r.y+.15);e+=3.2*softbox(q,vec2(-.55,.35),vec2(.42,.5),.06)+1.2*softbox(q,vec2(1.5,.2),vec2(.12,1.1),.05);}return e+.35*smoothstep(-.1,.5,r.y)+.10;}
// P: surface point, n: unit normal, V: unit vector to camera, alb: linear albedo, gloss 0..1 (lacquer reflection)
vec3 shade(vec3 P,vec3 n,vec3 V,vec3 alb,float gloss){float nl=max(dot(n,uL),0.),nd=max(dot(n,uD),0.);
 float a=nl>0.?sh(uML,tL,P+n*uB.x*3.,.004)*nl:0.;float d=nd>0.?sh(uMD,tD,P+n*uB.x*8.,.014)*nd:0.;
 vec3 col=alb*(uKeyC*(uKey*a)+uSkyC*(uSky*d)+uSkyC*uAmb*(.7+.3*n.y));
 if(gT.r+gT.g+gT.b>0.){float tl=max(-dot(n,uL),0.),td=max(-dot(n,uD),0.);float a2=tl>0.?sh(uML,tL,P-n*uB.x*3.,.004)*tl:0.;float d2=td>0.?sh(uMD,tD,P-n*uB.x*8.,.014)*td:0.;col+=gT*(uKeyC*(uKey*a2)+uSkyC*(uSky*d2));}
 if(gloss>0.){vec3 r=reflect(-V,n);float f=.045+.95*pow(1.-max(dot(n,V),0.),5.);vec3 ev=uEnv>.5?skyc(r)*1.6*smoothstep(-.35,.15,r.y):uKeyC*envl(r)*2.2;col=mix(col,col*.9+ev*f,gloss)+uKeyC*uKey*gloss*pow(max(dot(r,uL),0.),240.)*1.5*step(.01,a);}
 return col;}
vec3 fogit(vec3 c,float dist){float f=smoothstep(uFogA,uFogB,dist);if(uHf.x>0.){float t=gDir.y*dist/uHf.z,q=abs(t)<1e-3?1.:(1.-exp(-clamp(t,-30.,30.)))/t;f=1.-(1.-f)*exp(-min(uHf.x*exp(-(cameraPosition.y-uHf.y)/uHf.z)*dist*q,40.));}return mix(c,skyc(normalize(vec3(gDir.x,max(gDir.y,0.)+1e-4,gDir.z))),f);}
`;
const shared={uBg:{value:new T.Color()},uKeyC:{value:new T.Color(1,1,1)},uSkyC:{value:new T.Color(1,1,1)},uL:{value:new T.Vector3()},uD:{value:new T.Vector3()},uML:{value:new T.Matrix4()},uMD:{value:new T.Matrix4()},tL:{value:null},tD:{value:null},uB:{value:new T.Vector2(.03,0)},uFogA:{value:1e5},uFogB:{value:2e5},uGlow:{value:0},uEnv:{value:0},uZen:{value:new T.Color()},uSun:{value:new T.Vector3(0,1,0)},uSunC:{value:new T.Color(1,1,1)},uHf:{value:new T.Vector4(0,0,1,0)},uSky:{value:.8},uKey:{value:2},uAmb:{value:.12}};
export {shared};
const DEPTH_FS='void main(){gl_FragColor=vec4(1.);}';
// custom({surf,albedo,uniforms,gloss,emi,side}) -> lit material + matching shadow material (m.userData.dm).
//  surf:   GLSL 'void surf(inout vec3 p,inout vec3 n,vec2 uv0){...}'  deforms local position/normal before instance+model matrix. May write varying vec4 vX.
//  vdecl: extra GLSL for the vertex shader only (instanced attributes: 'attribute vec4 iS;' fed by inst.attr('iS',4,i=>[..])).
//  inside albedo() set gT = linear colour for light shining THROUGH thin things (leaf, petal, wing): backlit side glows. uL = key direction, uSun = same without jitter.
//  albedo: GLSL 'vec3 albedo(vec3 base,vec2 uv0,vec3 P,vec3 n,inout float gloss,inout float emi){return base;}'  linear colour. May read vX, vLocal (undeformed local pos).
export function custom(o={}){
 const u={...shared,uCol:{value:o.col?(typeof o.col=='string'?lin(o.col):o.col):new T.Color(1,1,1)},uGloss:{value:o.gloss??0},uEmi:{value:o.emi??0},...(o.uniforms||{})};
 const VS=`varying vec3 vP,vN,vC,vLocal;varying vec2 vU;varying vec4 vX;uniform vec3 uCol;${o.decl||''}${o.vdecl||''}
${o.surf||'void surf(inout vec3 p,inout vec3 n,vec2 uv0){}'}
void main(){vX=vec4(0.);vU=uv;vLocal=position;vec3 p=position,nn=normal;mat4 M=modelMatrix;vC=uCol;
#ifdef USE_INSTANCING
M=M*instanceMatrix;
#endif
#ifdef USE_INSTANCING_COLOR
vC*=instanceColor;
#endif
surf(p,nn,uv);mat3 m=mat3(M);vec3 s2=vec3(dot(m[0],m[0]),dot(m[1],m[1]),dot(m[2],m[2]));vN=m*(nn/max(s2,vec3(1e-9)));
vec4 w=M*vec4(p,1.);vP=w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}`;
 const FS=`varying vec3 vP,vN,vC,vLocal;varying vec2 vU;varying vec4 vX;uniform float uGloss,uEmi;${o.decl||''}
${LIGHT_GLSL}
${o.albedo||'vec3 albedo(vec3 base,vec2 uv0,vec3 P,vec3 n,inout float gloss,inout float emi){return base;}'}
void main(){vec3 V=cameraPosition-vP;float dist=length(V);V/=dist;gDir=-V;vec3 n=normalize(vN);if(!gl_FrontFacing)n=-n;float g=uGloss,e=uEmi;vec3 alb=albedo(vC,vU,vP,n,g,e);
vec3 c=e>.999?alb*e:mix(shade(vP,n,V,alb,g),alb,e);gl_FragColor=vec4(fogit(c,dist),1.);}`;
 const side=o.side??T.FrontSide,m=new T.ShaderMaterial({vertexShader:VS,fragmentShader:FS,side,uniforms:u,extensions:{derivatives:true}});
 m.userData.dm=new T.ShaderMaterial({vertexShader:VS,fragmentShader:DEPTH_FS,side:T.DoubleSide,colorWrite:false,uniforms:u});return m}
// plain lit material. gloss 0..1 lacquer, emi 1 = unlit flat colour (emi>1 glows into bloom)
const matCache=new Map();
export const mat=(col,o={})=>custom({col,...o});

// ---------------------------------------------------------------- instancing helper
const dummy=new T.Object3D();
export class Inst{
 constructor(geo,m,n,cols=false){this.m=new T.InstancedMesh(geo,m,n);this.m.frustumCulled=false;if(cols)for(let i=0;i<n;i++)this.m.setColorAt(i,new T.Color(1,1,1))}
 set(i,x,y,z,sx,sy=sx,sz=sx,rx=0,ry=0,rz=0){dummy.position.set(x,y,z);dummy.scale.set(sx||1e-5,sy||1e-5,sz||1e-5);dummy.rotation.set(rx,ry,rz);dummy.updateMatrix();this.m.setMatrixAt(i,dummy.matrix)}
 rod(i,a,b,r){const d=new T.Vector3().subVectors(b,a),l=d.length();dummy.position.copy(a).addScaledVector(d,.5);dummy.quaternion.setFromUnitVectors(new T.Vector3(0,1,0),d.divideScalar(l||1));dummy.scale.set(r||1e-5,l||1e-5,r||1e-5);dummy.updateMatrix();this.m.setMatrixAt(i,dummy.matrix)}
 col(i,c){this.m.setColorAt(i,typeof c=='string'?lin(c):c)}
 attr(name,k,f){if(!this.own){this.m.geometry=this.m.geometry.clone();this.own=1}const n=this.m.instanceMatrix.count,d=new Float32Array(n*k);for(let i=0;i<n;i++)d.set([].concat(f(i)),i*k);const a=new T.InstancedBufferAttribute(d,k);this.m.geometry.setAttribute(name,a);return a}
 done(n){if(n!=null)this.m.count=n;this.m.instanceMatrix.needsUpdate=true;if(this.m.instanceColor)this.m.instanceColor.needsUpdate=true}}
export const box=new T.BoxGeometry(1,1,1),sphere=new T.SphereGeometry(1,48,32),sphereL=new T.SphereGeometry(1,20,14),cylinder=new T.CylinderGeometry(1,1,1,28),plane=new T.PlaneGeometry(1,1);
export const mesh=(g,m)=>{const x=new T.Mesh(g,m);x.frustumCulled=false;return x};
export const floorOf=(col,y=0,s=400,o={})=>{const f=mesh(plane,mat(col,o));f.rotation.x=-Math.PI/2;f.scale.setScalar(s);f.position.y=y;f.userData.noShadow=true;return f};

// sky behind a 3D scene: horizon = e.light.bg, zenith = e.light.zen, sun glow = e.light.glow around e.light.dir. disc>0 draws the sun itself (angular radius in radians)
export const skyDome=(disc=0,bright=6)=>{const m=new T.ShaderMaterial({uniforms:{...shared,uDisc:{value:disc},uBr:{value:bright}},side:T.BackSide,depthWrite:false,vertexShader:'varying vec3 vD;void main(){vD=position;gl_Position=projectionMatrix*viewMatrix*vec4(position*200.+cameraPosition,1.);}',fragmentShader:LIGHT_GLSL+'varying vec3 vD;uniform float uDisc,uBr;void main(){vec3 d=normalize(vD),c=skyc(vec3(d.x,max(d.y,0.),d.z));if(uDisc>0.)c+=uSunC*uBr*smoothstep(uDisc,uDisc*.93,acos(clamp(dot(d,uSun),-1.,1.)));gl_FragColor=vec4(c,1.);}'});const q=mesh(new T.SphereGeometry(1,40,24),m);q.userData.noShadow=true;q.renderOrder=-10;return q};

// ---------------------------------------------------------------- Yarn: thousands of round, twisted, silky threads
// Each thread is a camera-facing ribbon shaded as a true cylinder (cheap: 2 vertices per segment), casts/receives soft shadows.
//  new Yarn({n,seg,path,...}): path = GLSL 'vec3 path(float u,vec4 A,vec4 B){...}' u in 0..1 along the thread; A,B = per-thread vec4 you set().
//  options: decl (extra GLSL uniform declarations/functions), uniforms, tint = GLSL 'vec3 tint(float u,float a,vec4 A,vec4 B,vec3 c,inout float emi){return c;}' (a = -1..1 across),
//           thick = GLSL 'float thick(float u,vec4 A,vec4 B){return 1.;}' radius multiplier, ply = number of strands twisted (0 = smooth, cheapest), pitch = world length of one full twist,
//           plyCols:[c1,c2,c3] = one colour per ply (overrides the thread colour), silk 0..1 sheen, gloss 0..1 lacquer, tube:k = real cylinder with k sides instead of a ribbon (use for close-ups / tightly bent threads), ref:[x,y,z] = a direction never parallel to the threads (tube only, default [0,1,0])
//  .set(i,A,B,color,r)   A,B arrays of 4; color css string or T.Color; r radius (world units)
//  .count(n)  .done() after changing instances   .mesh add to scene    .u uniforms
export class Yarn{
 constructor(o){const n=o.n,seg=o.seg??32,tk=o.tube||0,W=tk?tk+1:2;this.n=n;const g=new T.InstancedBufferGeometry();const pos=new Float32Array((seg+1)*W*3),idx=[];
  for(let i=0;i<=seg;i++)for(let j=0;j<W;j++){pos.set([i/seg,tk?j/tk*2-1:j*2-1,0],(i*W+j)*3);if(i<seg&&j<W-1){const a=i*W+j;idx.push(a,a+1,a+W,a+1,a+W+1,a+W)}}
  g.setAttribute('position',new T.BufferAttribute(pos,3));g.setIndex(idx);
  this.A=new T.InstancedBufferAttribute(new Float32Array(n*4),4);this.B=new T.InstancedBufferAttribute(new Float32Array(n*4),4);this.Co=new T.InstancedBufferAttribute(new Float32Array(n*4),4);
  g.setAttribute('iA',this.A);g.setAttribute('iB',this.B);g.setAttribute('iC',this.Co);g.instanceCount=n;
  this.u={...shared,uPly:{value:o.ply??0},uPitch:{value:o.pitch??1},uSilk:{value:o.silk??.6},uGloss:{value:o.gloss??0},uEps:{value:o.eps??1/seg},uRef:{value:new T.Vector3(...(o.ref||[0,1,0]))},uPC:{value:(o.plyCols||[C.white,C.white,C.white]).map(lin)},...(o.uniforms||{})};
  const df=(tk?'#define TUBE\n':'')+(o.plyCols?'#define PLYC\n':'');
  const VS=df+`attribute vec4 iA,iB,iC;uniform vec3 uRef;varying vec3 vAx,vS,vT,vF,vC;varying vec4 vA,vB;varying vec3 vK;uniform float uEps;${o.decl||''}
${o.path}
${o.thick||'float thick(float u,vec4 A,vec4 B){return 1.;}'}
void main(){float u=position.x,v=position.y;vec3 p=(modelMatrix*vec4(path(u,iA,iB),1.)).xyz;float a=max(u-uEps,0.),b=min(u+uEps,1.);vec3 t=mat3(modelMatrix)*(path(b,iA,iB)-path(a,iA,iB));float dl=length(t);t=dl>1e-7?t/dl:vec3(0.,1.,0.);
vec3 V=normalize(cameraPosition-p),s=cross(t,V);float sl=length(s);s=sl>1e-5?s/sl:normalize(cross(t,vec3(.31,.77,.55)));float r=iC.w*thick(u,iA,iB);
vec3 q=p+s*v*r;
#ifdef TUBE
s=normalize(cross(t,uRef));vec3 f=cross(s,t);float th=v*3.1415927;vec3 nn=s*sin(th)+f*cos(th);q=p+nn*r;vS=nn;vF=nn;
#else
vS=s;vF=cross(s,t);
#endif
vAx=p;vT=t;vC=iC.rgb;vK=vec3(u,v,r);vA=iA;vB=iB;gl_Position=projectionMatrix*viewMatrix*vec4(q,1.);}`;
  const FS=df+`varying vec3 vAx,vS,vT,vF,vC;varying vec4 vA,vB;varying vec3 vK;uniform vec3 uPC[3];uniform float uPly,uPitch,uSilk,uGloss;${o.decl||''}
${LIGHT_GLSL}
${o.tint||'vec3 tint(float u,float a,vec4 A,vec4 B,vec3 c,inout float emi){return c;}'}
void main(){float a=clamp(vK.y,-1.,1.),h=sqrt(1.-a*a);vec3 S=normalize(vS),F=normalize(vF),Tn=normalize(vT);
#ifdef TUBE
vec3 n=S;float th=vK.y*3.1415927;
#else
vec3 n=S*a+F*h;float th=asin(a);
#endif
vec3 P=vAx+n*vK.z;vec3 V=cameraPosition-P;float dist=length(V);V/=dist;gDir=-V;float emi=0.;
vec3 alb=tint(vK.x,a,vA,vB,vC,emi);if(emi>.999){gl_FragColor=vec4(fogit(alb*emi,dist),1.);return;}
vec3 D=Tn;float occ=1.;if(uPly>0.){float len=dot(vAx,Tn);float phs=uPly*(th*.15915+len/uPitch);float w=fwidth(phs);float fade=1.-smoothstep(.25,.7,w);
#ifdef PLYC
int pi=int(mod(floor(phs),3.));alb=mix((uPC[0]+uPC[1]+uPC[2])/3.,pi==0?uPC[0]:pi==1?uPC[1]:uPC[2],fade);
#endif
if(fade>0.){float f=fract(phs)-.5;vec3 cr=normalize(cross(Tn,n));D=normalize(Tn+cr*(6.2832*vK.z/uPitch));vec3 q=normalize(cross(n,D));n=normalize(n+q*f*1.7*fade);float gr=smoothstep(.30,.5,abs(f));occ=mix(1.,1.-.72*gr,fade);}else D=Tn;}
vec3 c=shade(P,n,V,alb,uGloss)*occ;
float nl=max(dot(n,uL),0.);vec3 H=normalize(uL+V);float th2=dot(D,H);float sp=pow(max(1.-th2*th2,0.),70.)*smoothstep(-.1,.35,nl);
c+=uKeyC*uKey*uSilk*(sp*(.10+.55*alb)*occ)*.55;c+=alb*uSkyC*uSky*uSilk*.35*pow(1.-max(dot(n,V),0.),3.)*occ;
c=mix(c,alb,emi);gl_FragColor=vec4(fogit(c,dist),1.);}`;
  const m=new T.ShaderMaterial({vertexShader:VS,fragmentShader:FS,side:T.DoubleSide,uniforms:this.u,extensions:{derivatives:true}});
  m.userData.dm=new T.ShaderMaterial({vertexShader:VS,fragmentShader:DEPTH_FS,side:T.DoubleSide,colorWrite:false,uniforms:this.u});
  this.mesh=mesh(g,m)}
 set(i,A,B,color,r){this.A.array.set(A,i*4);this.B.array.set(B,i*4);const c=typeof color=='string'?lin(color):color;this.Co.array.set([c.r,c.g,c.b,r],i*4)}
 count(n){this.mesh.geometry.instanceCount=n}
 done(){this.A.needsUpdate=this.B.needsUpdate=this.Co.needsUpdate=true}}
// CPU-driven yarn paths: const pt=pathTex(n,seg); write pt.data (n rows of (seg+1) xyzw), pt.done(); new Yarn({n,seg,...pt.yarn}) ; set A[0]=row index
export function pathTex(n,seg){const w=seg+1,data=new Float32Array(w*n*4),tex=new T.DataTexture(data,w,n,T.RGBAFormat,T.FloatType);tex.minFilter=tex.magFilter=T.NearestFilter;tex.needsUpdate=true;
 return{data,w,tex,put(i,k,x,y,z){const o=(i*w+k)*4;data[o]=x;data[o+1]=y;data[o+2]=z},done(){tex.needsUpdate=true},
  yarn:{uniforms:{tPath:{value:tex}},decl:'uniform sampler2D tPath;',path:`vec3 path(float u,vec4 A,vec4 B){return texelFetch(tPath,ivec2(int(u*${seg}.+.5),int(A.x+.5)),0).xyz;}`}}}

// ---------------------------------------------------------------- the renderer
const L2='vec3 l(vec3 c){return c*(c*(c*.305306011+.682171111)+.012522878);}'; // fast sRGB->linear
export class Engine{
 constructor(W,H){this.W=W;this.H=H;const cv=document.getElementById('gl');this.R=new T.WebGLRenderer({canvas:cv,antialias:false,preserveDrawingBuffer:true});const R=this.R;R.setPixelRatio(1);R.setSize(W,H);R.autoClear=false;R.outputColorSpace=T.LinearSRGBColorSpace;R.sortObjects=true;
  const rt=(w,h,type,depth)=>new T.WebGLRenderTarget(w,h,{type,depthBuffer:!!depth,minFilter:T.LinearFilter,magFilter:T.LinearFilter,generateMipmaps:false});
  this.sub=rt(W,H,T.HalfFloatType,true);this.acc=rt(W,H,T.FloatType);this.sub.texture.minFilter=this.sub.texture.magFilter=this.acc.texture.minFilter=this.acc.texture.magFilter=T.NearestFilter;
  this.b=[0,1].map(k=>[0,1].map(()=>rt(W>>(2+k),H>>(2+k),T.HalfFloatType)));this.r=[0,1].map(()=>rt(W>>2,H>>2,T.HalfFloatType));
  const sm=s=>{const t=new T.WebGLRenderTarget(s,s,{type:T.UnsignedByteType});t.depthTexture=new T.DepthTexture(s,s,T.UnsignedIntType);return t};this.sL=sm(1536);this.sD=sm(1024);
  shared.tL.value=this.sL.depthTexture;shared.tD.value=this.sD.depthTexture;
  const cvs=()=>{const c=document.createElement('canvas');c.width=W;c.height=H;const g=c.getContext('2d',{willReadFrequently:true}),t=new T.CanvasTexture(c);t.generateMipmaps=false;t.minFilter=t.magFilter=T.NearestFilter;t.premultiplyAlpha=true;t.flipY=false;t.colorSpace=T.NoColorSpace;return{c,g,t}};
  this.over=cvs();this.under=cvs();this.g=this.over.g;this.ug=this.under.g;
  this.cam=new T.PerspectiveCamera(30,W/H,.05,400);this.oc=new T.OrthographicCamera(-1,1,1,-1,0,1);this.lc=new T.OrthographicCamera(-1,1,1,-1,.1,200);
  const q=(fs,u,bl)=>{const m=new T.ShaderMaterial({vertexShader:'varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}',fragmentShader:fs,uniforms:u,depthTest:false,depthWrite:false,...(bl?{blending:T.CustomBlending,blendSrc:T.OneFactor,blendDst:T.OneFactor,transparent:true}:{})});const s=new T.Scene();const me=new T.Mesh(new T.PlaneGeometry(2,2),m);me.frustumCulled=false;s.add(me);s.u=u;return s};
  const A={a:{value:this.sub.texture},o:{value:this.over.t},w:{value:1}};
  const P='vec4 p=texture2D(o,vec2(u.x,1.-u.y));';
  this.q3=q('varying vec2 u;uniform sampler2D a;uniform float w;void main(){gl_FragColor=vec4(texture2D(a,u).rgb*w,1.);}',A,true);
  this.q2=q(`varying vec2 u;uniform sampler2D o;uniform float w;${L2}void main(){${P}gl_FragColor=vec4(p.a>.002?l(p.rgb/p.a)*(p.a*w):vec3(0.),1.);}`,A,true);
  this.q32=q(`varying vec2 u;uniform sampler2D a,o;uniform float w;${L2}void main(){${P}vec3 c=texture2D(a,u).rgb;if(p.a>.002)c=mix(c,l(p.rgb/p.a),p.a);gl_FragColor=vec4(c*w,1.);}`,A,true);
  this.qU=q(`varying vec2 u;uniform sampler2D o;uniform vec3 bg;${L2}void main(){${P}gl_FragColor=vec4(p.a>.002?mix(bg,l(p.rgb/p.a),p.a):bg,1.);}`,{o:{value:this.under.t},bg:{value:new T.Color()}});
  this.qB=q(`varying vec2 u;uniform sampler2D a;uniform vec2 d;uniform float th;void main(){vec3 s=vec3(0.);float w=0.;for(int i=-6;i<=6;i++){float g=exp(-float(i*i)/14.);vec3 c=texture2D(a,u+d*float(i)).rgb;s+=max(c-th,0.)*g;w+=g;}gl_FragColor=vec4(s/w,1.);}`,{a:{value:null},d:{value:new T.Vector2()},th:{value:0}});
  this.qR=q(`varying vec2 u;uniform sampler2D a;uniform vec2 s;uniform float th,ln;float h(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}void main(){vec2 d=(s-u)*ln/40.,p=u+d*h(gl_FragCoord.xy);vec3 c=vec3(0.);float w=1.;for(int i=0;i<40;i++){vec2 q=clamp(p,vec2(.002),vec2(.998));c+=max(texture2D(a,q).rgb-th,0.)*w*step(max(abs(p.x-.5),abs(p.y-.5)),.6);w*=.965;p+=d;}gl_FragColor=vec4(min(c/22.,vec3(4.)),1.);}`,{a:{value:this.acc.texture},s:{value:new T.Vector2()},th:{value:.6},ln:{value:1}});
  this.qF=q(`varying vec2 u;uniform sampler2D a,b0,b1,o,ra;uniform float bl,sd,vg,ca,gr,fl,so,rk;uniform vec3 fc;uniform vec2 px;float h(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}${L2}
vec3 s(vec3 c){return mix(c*12.92,1.055*pow(c,vec3(1./2.4))-.055,step(.0031308,c));}
void main(){vec2 d=u-.5;vec3 c;if(ca>.0){c.r=texture2D(a,u-d*ca).r;c.g=texture2D(a,u).g;c.b=texture2D(a,u+d*ca).b;}else c=texture2D(a,u).rgb;
if(bl>0.)c+=bl*(texture2D(b0,u).rgb*.6+texture2D(b1,u).rgb*.8);if(rk>0.)c+=rk*texture2D(ra,u).rgb;c*=1.-vg*smoothstep(.25,.95,length(d*vec2(1.15,.9)));
if(so>.5){vec4 p=texture2D(o,vec2(u.x,1.-u.y));if(p.a>.002)c=mix(c,l(p.rgb/p.a),p.a);}
c=mix(c,fc,fl);vec3 x=max(c,0.);x=mix(x,1.-exp(-(x-.75)/.25)*.25,step(.75,x));c=s(clamp(x,0.,1.));
vec2 p=floor(u/px);float n=h(p+sd*vec2(17.,59.))+h(p+sd*vec2(41.,23.)+7.)-1.;c+=n*gr*(1.-.55*dot(c,vec3(.33)));gl_FragColor=vec4(c,1.);}`,{a:{value:this.acc.texture},b0:{value:this.b[0][0].texture},b1:{value:this.b[1][0].texture},o:{value:this.over.t},ra:{value:this.r[0].texture},rk:{value:0},so:{value:0},bl:{value:0},sd:{value:0},vg:{value:.2},ca:{value:0},gr:{value:.03},fl:{value:0},fc:{value:new T.Color(1,1,1)},px:{value:new T.Vector2(1/W,1/H)}});
  this.buf=new Uint8Array(W*H*4)}
 // camera: p position, t target, fov vertical degrees; o:{sx,sy lens shift (fractions of frame), roll radians, ap aperture radius in world units (0 = no DOF), fd focus distance (default |t-p|)}
 look(p,t,fov=30,o={}){const c=this.cam;c.position.set(...p);c.fov=fov;const r=o.roll||0;c.up.set(Math.sin(r),Math.cos(r),0);if(o.up)c.up.set(...o.up);c.lookAt(...t);this.sx=o.sx||0;this.sy=o.sy||0;this.ap=o.ap||0;this.fd=o.fd||Math.hypot(p[0]-t[0],p[1]-t[1],p[2]-t[2]);this.applyProj(0,0,0,1)}
 // world -> 1920x1080 overlay pixels + view depth. Valid inside draw() after look(), and in overlay()
 proj(x,y,z){const v=new T.Vector3(x,y,z).applyMatrix4(this.viewM),d=-v.z;v.applyMatrix4(this.projM);return[(v.x*.5+.5)*1920,(.5-v.y*.5)*1080,d]}
 applyProj(jx,jy,s,N){const c=this.cam;c.updateProjectionMatrix();c.updateMatrixWorld();const e=c.projectionMatrix.elements;e[8]-=this.sx*2;e[9]-=this.sy*2;if(N==1&&s===0){this.projM=c.projectionMatrix.clone();this.viewM=c.matrixWorldInverse.clone()}
  if(this.ap>0&&N>1){const k=(s*this.perm)%N,r=Math.sqrt((k+.5)/N)*this.ap,a=k*2.399963,ox=r*Math.cos(a),oy=r*Math.sin(a),m=c.matrixWorld.elements;c.position.x+=m[0]*ox+m[4]*oy;c.position.y+=m[1]*ox+m[5]*oy;c.position.z+=m[2]*ox+m[6]*oy;e[8]-=e[0]*ox/this.fd;e[9]-=e[5]*oy/this.fd;c.updateMatrixWorld()}
  e[8]+=jx*2/this.W;e[9]+=jy*2/this.H;c.projectionMatrixInverse.copy(c.projectionMatrix).invert()}
 shadow(scene,dir,rt,M,F){const l=this.lc,r=F.r;l.left=l.bottom=-r;l.right=l.top=r;l.near=.1;l.far=F.d*2;l.position.set(F.x+dir.x*F.d,F.y+dir.y*F.d,F.z+dir.z*F.d);l.up.set(0,Math.abs(dir.y)>.95?0:1,Math.abs(dir.y)>.95?1:0);l.lookAt(F.x,F.y,F.z);l.updateMatrixWorld();l.updateProjectionMatrix();
  M.multiplyMatrices(l.projectionMatrix,l.matrixWorldInverse);const R=this.R;const sw=[];scene.traverseVisible(o=>{if(o.isMesh)sw.push(o)});for(const o of sw){o.userData._m=o.material;if(o.userData.noShadow||!o.material.userData.dm)o.visible=false;else o.material=o.material.userData.dm}
  R.setRenderTarget(rt);R.clear();R.render(scene,l);for(const o of sw){o.material=o.userData._m;o.visible=true}}
 reset(cx){cx.setTransform(1,0,0,1,0,0);cx.globalAlpha=1;cx.globalCompositeOperation='source-over';cx.filter='none';cx.clearRect(0,0,this.W,this.H);cx.setTransform(this.W/1920,0,0,this.H/1080,0,0)}
 // sc: {scene?, draw(b,eng,s,N) -> truthy if the 3D scene must be rendered, overlay?(b,eng,s), ov:'sub'|'frame'|false (when the 2D canvas is redrawn; default 'sub'), under:true if draw() paints eng.ug behind the 3D}
 frame(sc,b0,db,N){const R=this.R,S=shared,ov=sc.ov===undefined?'sub':sc.ov;R.setRenderTarget(this.acc);R.setClearColor(0,1);R.clear();
  let p=Math.max(1,Math.round(N*.618));const gcd=(a,b)=>b?gcd(b,a%b):a;while(gcd(p,N)>1)p++;this.perm=p;
  for(let s=0;s<N;s++){const b=b0+db*(s+.5)/N;const jx=((s+.5)/N)-.5,jy=((s*.61803)%1)-.5,fresh=ov=='sub'||(ov=='frame'&&s==0);
   if(fresh)this.reset(this.g);if(sc.under)this.reset(this.ug);
   this.sx=this.sy=this.ap=0;this.fd=1;this.post={bloom:0,th:.85,vg:.18,ca:0,gr:.022,flash:0,flashC:'#ffffff',ray:0,rx:960,ry:300,rth:.6,rl:.9};
   const L=this.light={dir:[-.5,1,.6],soft:.09,key:.85,sky:.5,amb:.08,keyC:'#fff4e6',skyC:'#e9efff',bg:C.paper,fa:1e5,fb:2e5,zen:null,glow:0,sunC:null,hf:null,env:0,F:{x:0,y:0,z:0,r:12,d:40}};
   const r3=sc.draw(b,this,s,N);let q=null;
   if(r3){if(sc.overlay&&fresh)sc.overlay(b,this,s);this.applyProj(jx,jy,s,Math.max(N,2));
    const kd=new T.Vector3(...L.dir).normalize(),a=s*2.39996,rr=Math.sqrt((s+.5)/N)*L.soft,u=new T.Vector3(0,1,0).cross(kd).normalize(),v=kd.clone().cross(u);
    S.uL.value.copy(kd).addScaledVector(u,Math.cos(a)*rr).addScaledVector(v,Math.sin(a)*rr).normalize();
    const z=.12+.88*Math.sqrt((s+.5)/N),qq=Math.sqrt(1-z*z),a2=a*1.7+1;S.uD.value.set(Math.cos(a2)*qq,z,Math.sin(a2)*qq);
    S.uKeyC.value.set(L.keyC);S.uSkyC.value.set(L.skyC);S.uBg.value.copy(typeof L.bg=='string'?lin(L.bg):L.bg);S.uKey.value=L.key;S.uSky.value=L.sky;S.uAmb.value=L.amb;S.uFogA.value=L.fa;S.uFogB.value=L.fb;S.uSun.value.copy(kd);S.uGlow.value=L.glow;S.uEnv.value=L.env?1:0;const cc=x=>typeof x=='string'?lin(x):x;S.uZen.value.copy(L.zen?cc(L.zen):S.uBg.value);S.uSunC.value.copy(cc(L.sunC||L.keyC));S.uHf.value.set(...(L.hf||[0,0,1]),0);S.uB.value.x=L.F.r/400;S.uB.value.y=s*37.;
    if(L.key>0)this.shadow(sc.scene,S.uL.value,this.sL,S.uML.value,L.F);if(L.sky>0)this.shadow(sc.scene,S.uD.value,this.sD,S.uMD.value,L.F);
    R.setRenderTarget(this.sub);R.setClearColor(S.uBg.value,1);R.clear();
    if(sc.under){this.under.t.needsUpdate=true;this.qU.u.bg.value.copy(S.uBg.value);R.render(this.qU,this.oc);R.clearDepth()}
    this.cam.updateMatrixWorld();R.render(sc.scene,this.cam);q=ov=='sub'?this.q32:this.q3}
   else if(ov=='sub')q=this.q2;
   if(q){if(ov=='sub')this.over.t.needsUpdate=true;q.u.w.value=1/N;R.setRenderTarget(this.acc);R.render(q,this.oc)}}
  if(ov=='frame')this.over.t.needsUpdate=true;
  const P=this.post;if(P.bloom>0){let src=this.acc.texture;for(let k=0;k<2;k++){const[A,Bb]=this.b[k],w=A.width,h=A.height;this.qB.u.th.value=k?0:P.th;this.qB.u.a.value=src;this.qB.u.d.value.set(1.3/w,0);R.setRenderTarget(Bb);R.render(this.qB,this.oc);this.qB.u.th.value=0;this.qB.u.a.value=Bb.texture;this.qB.u.d.value.set(0,1.3/h);R.setRenderTarget(A);R.render(this.qB,this.oc);src=A.texture}}
  if(P.ray>0){const r=this.qR.u;r.s.value.set(P.rx/1920,1-P.ry/1080);r.th.value=P.rth;r.ln.value=P.rl;R.setRenderTarget(this.r[1]);R.render(this.qR,this.oc);this.qB.u.th.value=0;this.qB.u.a.value=this.r[1].texture;this.qB.u.d.value.set(.7/(this.W>>2),.7/(this.H>>2));R.setRenderTarget(this.r[0]);R.render(this.qB,this.oc)}
  const u=this.qF.u;u.rk.value=P.ray;u.bl.value=P.bloom;u.vg.value=P.vg;u.ca.value=P.ca;u.gr.value=P.gr;u.fl.value=P.flash;u.fc.value.set(P.flashC);u.so.value=ov=='frame'?1:0;u.sd.value=Math.round(b0*FPB)%977;R.setRenderTarget(null);R.render(this.qF,this.oc)}
 read(){const g=this.R.getContext();g.readPixels(0,0,this.W,this.H,g.RGBA,g.UNSIGNED_BYTE,this.buf);return this.buf}}

// ---------------------------------------------------------------- type: Fraunces Soft as morphable geometry (full Vietnamese, upper + lower case; every tone/vowel mark separately addressable)
export let G;export const loadGlyphs=async()=>{G=await(await fetch('glyphs.json')).json()};
// em = font size (px or world units): x-height = .482 em, cap height = .7 em, ascender ~.75 em, descender ~-.25 em.
// op 0..1 = optical size: 0 = 144 pt (sharp, elegant), .5 = 40 pt, 1 = 9 pt (fat, blunt).   wg 0..1 = weight: 0 = 100 (hairline, a seedling) .. 1 = 900 (black, full grown)
export const XH=.482,CAPH=.7;
const wts=(op,wg)=>{const x=clamp(op),y=clamp(wg,-.04,1.06),m=.465,a=x<.5?[1-2*x,2*x,0]:[0,2-2*x,2*x-1],c=y<m?[1-y/m,y/m,0]:[0,1-(y-m)/(1-m),(y-m)/(1-m)],o=[];for(let j=0;j<3;j++)for(let i=0;i<3;i++)o.push(a[i]*c[j]);return o};
const dotk=(v,k)=>v.reduce((s,x,i)=>s+x*k[i],0);
export const gw=(ch,op=.5,wg=1)=>{const k=wts(op,wg);return ch==' '?dotk(G.space,k):dotk(G.glyphs[ch].w,k)}; // advance in font units (upm 2000)
const kern=(a,b,op,wg)=>{const q=G.kern[a+b];return q?dotk(q,wts(op,wg)):0};
function pts(ch,op,wg){const q=G.glyphs[ch],k=wts(op,wg),n=q.p[0].length,o=new Float32Array(n);for(let j=0;j<9;j++)if(k[j]){const a=q.p[j],f=k[j];for(let i=0;i<n;i++)o[i]+=a[i]*f}return o}
// contours of a glyph: [{tag,a,z}] a..z = range in the coordinate array
const cont=ch=>{const q=G.glyphs[ch];if(q.cc)return q.cc;const r=[];let i=0;for(const o of q.ops){if(o=='M'){r.push({tag:q.m[r.length],a:i,z:i});i+=2}else if(o=='L')i+=2;else if(o=='Q')i+=4;if(r.length)r[r.length-1].z=i}return q.cc=r};
const cbox=(v,c)=>{let x0=1e9,x1=-1e9,y0=1e9,y1=-1e9;for(let i=c.a;i<c.z;i+=2){x0=Math.min(x0,v[i]);x1=Math.max(x1,v[i]);y0=Math.min(y0,v[i+1]);y1=Math.max(y1,v[i+1])}return{x:(x0+x1)/2,y:(y0+y1)/2,w:x1-x0,h:y1-y0}};
// MARK TAGS: h huyen(`) s sac(´) o hoi(?) g nga(~) n nang(.) m mu(^) b breve(˘) t dot of i/j.   '' = the letter itself. (The horn of ơ/ư and the bar of đ belong to the letter.)
// where a mark sits: centre + size, relative to the glyph origin on the baseline, in em units * em, canvas orientation (y down, so negative = above the baseline)
export const markAt=(ch,tag,em,op=.5,wg=1)=>{const c=cont(ch).find(q=>q.tag==tag);if(!c)return null;const q=cbox(pts(ch,op,wg),c),s=em/G.upm;return{x:q.x*s,y:-q.y*s,w:q.w*s,h:q.h*s}};
// adds glyph ch to the current path of g, baseline-left at x,y (px), sx,sy = px per font unit.
// sel(tag) chooses/moves parts: return false = leave out, true = as is, {dx,dy,r,s} = moved by dx,dy px, rotated r rad, scaled s about its own centre
export function trace(g,ch,x,y,sx,sy,op=.5,wg=1,sel){const v=pts(ch,op,wg),ops=G.glyphs[ch].ops,cs=cont(ch);let i=0,k=-1,X,Y,on=true;
 const T0=(a,b)=>[x+a*sx,y-b*sy];let T1=T0;
 for(const o of ops){if(o=='M'){k++;const m=sel?sel(cs[k].tag):true;on=m!==false&&m!==0;T1=T0;if(on&&m&&typeof m=='object'){const q=cbox(v,cs[k]),cx=x+q.x*sx,cy=y-q.y*sy,c=Math.cos(m.r||0)*(m.s??1),n=Math.sin(m.r||0)*(m.s??1);T1=(a,b)=>{const p=T0(a,b),dx=p[0]-cx,dy=p[1]-cy;return[cx+dx*c-dy*n+(m.dx||0),cy+dx*n+dy*c+(m.dy||0)]}}
   if(on)g.moveTo(...T1(v[i],v[i+1]));i+=2}
  else if(o=='L'){if(on)g.lineTo(...T1(v[i],v[i+1]));i+=2}
  else if(o=='Q'){if(on)g.quadraticCurveTo(...T1(v[i],v[i+1]),...T1(v[i+2],v[i+3]));i+=4}
  else if(on)g.closePath()}}
const val=(v,i,c)=>typeof v=='function'?v(i,c):v;
// layout: per-letter x positions (kerned). o: op,wg (number or fn(i,char)), xs horizontal stretch, tr tracking (in em, can be fn(i)), al align 0 left .5 centre 1 right
export function layout(str,em,o={}){const s=em/G.upm,sx=s*(o.xs??1),L=[];let X=0,pv=null;[...str].forEach((c,i)=>{const op=val(o.op??.5,i,c),wg=val(o.wg??1,i,c);if(pv&&pv!=' '&&c!=' ')X+=kern(pv,c,op,wg)*sx;const w=gw(c,op,wg)*sx;L.push({c,i,x:X,w,op,wg});X+=w+val(o.tr??0,i,c)*em;pv=c});X-=val(o.tr??0,str.length-1)*em;const d=X*(o.al??0);for(const l of L)l.x-=d;L.W=X;L.s=s;L.sx=sx;return L}
// draw text. x,y = baseline anchor. extra o: fill, stroke, lw, dy(i), dx(i), ys(i) vertical stretch from the baseline, alpha(i), fills(i), sel(i,tag) as in trace() (marks:false hides all marks)
export function text(g,str,x,y,em,o={}){const L=layout(str,em,o),each=o.alpha||o.fills;const paint=()=>{if(o.fill){g.fillStyle=o.fill;g.fill()}if(o.stroke){g.strokeStyle=o.stroke;g.lineWidth=o.lw??2;g.stroke()}};if(!each)g.beginPath();
 for(const l of L){if(l.c==' ')continue;if(each)g.beginPath();trace(g,l.c,x+l.x+(o.dx?o.dx(l.i):0),y+(o.dy?o.dy(l.i):0),L.sx,L.s*(o.ys?val(o.ys,l.i,l.c):1),l.op,l.wg,o.marks===false?t=>!t:o.sel?t=>o.sel(l.i,t):null);if(each){const a=g.globalAlpha;if(o.alpha)g.globalAlpha=a*o.alpha(l.i);if(o.fills){g.fillStyle=o.fills(l.i);g.fill()}else paint();g.globalAlpha=a}}if(!each)paint();return L}
// flattened outlines for arbitrary warps: array of contours [[x,y],...] in px, baseline y=0 (above = NEGATIVE like canvas), step = max segment px. contour.letter = index, contour.tag = mark tag
export function outline(str,em,o={}){const L=layout(str,em,o),st=o.step??8,out=[];for(const l of L){if(l.c==' ')continue;const v=pts(l.c,l.op,l.wg),X=i=>l.x+v[i]*L.sx,Y=i=>-v[i]*L.s,cs=cont(l.c);let i=0,c=null,px=0,py=0,k=-1;const seg=(x,y)=>{const d=Math.hypot(x-px,y-py),n=Math.max(1,Math.ceil(d/st));for(let k=1;k<=n;k++)c.push([lerp(px,x,k/n),lerp(py,y,k/n)]);px=x;py=y};
  for(const op of G.glyphs[l.c].ops){if(op=='M'){c=[[X(i),Y(i+1)]];c.letter=l.i;c.tag=cs[++k].tag;px=X(i);py=Y(i+1);i+=2}else if(op=='L'){seg(X(i),Y(i+1));i+=2}else if(op=='Q'){const x0=px,y0=py,x1=X(i),y1=Y(i+1),x2=X(i+2),y2=Y(i+3),n=Math.max(3,Math.ceil((Math.hypot(x1-x0,y1-y0)+Math.hypot(x2-x1,y2-y1))/st));for(let k=1;k<=n;k++){const t=k/n,m=1-t;c.push([m*m*x0+2*m*t*x1+t*t*x2,m*m*y0+2*m*t*y1+t*t*y2])}px=x2;py=y2;i+=4}else{seg(c[0][0],c[0][1]);out.push(c)}}}
 out.W=L.W;out.L=L;return out}
// add warped outlines to the current path: map(x,y)->[X,Y]
export function warp(g,out,map){for(const c of out){let f=true;for(const p of c){const q=map(p[0],p[1]);f?g.moveTo(q[0],q[1]):g.lineTo(q[0],q[1]);f=false}g.closePath()}}
// caption face (Fraunces text cut). italic by default, w 100..900 (variable), px size
export const cap=(g,s,x,y,px,col,o={})=>{g.font=`${o.roman?'':'italic '}${Math.round(o.w??420)} ${px}px Way`;g.letterSpacing=((o.ls??0)*px)+'px';g.textAlign=o.al??'left';g.textBaseline='alphabetic';g.fillStyle=col;g.fillText(s,x,y);return g.measureText(s).width};
// ---- 3D letters. Black weight, clean unions, letter and marks are SEPARATE meshes so marks can fly, land, fall.
const toShapes=cs=>{const p=new T.ShapePath();for(const o of cs){o[0]=='M'?p.moveTo(o[1],o[2]):o[0]=='L'?p.lineTo(o[1],o[2]):o[0]=='Q'?p.quadraticCurveTo(o[1],o[2],o[3],o[4]):0}return p.toShapes()};
const extr=(cs,s,depth,bevel,seg)=>{const b=bevel/s,ge=new T.ExtrudeGeometry(toShapes(cs),{depth:Math.max(1,(depth-2*bevel)/s),bevelEnabled:bevel>0,bevelThickness:b,bevelSize:b,bevelOffset:-b,bevelSegments:seg??3,curveSegments:8});ge.translate(0,0,b);ge.scale(s,s,s);return ge};
// solid(str,em,depth,mat,{al,tr,bevel,markMat}) -> Group, origin on the baseline at al (0 left .5 centre 1 right), letters extruded towards +z (0..depth).
// children = one Group per letter {ch,i,w, base:Mesh, marks:{tag:Mesh}}; a mark mesh is centred on its own middle, mark.userData.home = Vector3 rest position
export function solid(str,em,depth,m,o={}){const gr=new T.Group(),s=em/G.upm;let x=0,pv=null,i=0;for(const c of str){if(c==' '){x+=G.space[7]*s+(o.tr||0)*em;pv=null;i++;continue}if(pv)x+=(G.kern[pv+c]?.[7]||0)*s;const q=G.solid[c],l=new T.Group();l.ch=c;l.i=i++;l.w=q.w*s;l.marks={};
  for(const t in q.c){const ge=extr(q.c[t],s,depth,o.bevel||0,o.seg),me=mesh(ge,t&&o.markMat||m);if(t){ge.computeBoundingBox();const b=ge.boundingBox,cx=(b.min.x+b.max.x)/2,cy=(b.min.y+b.max.y)/2,cz=(b.min.z+b.max.z)/2;ge.translate(-cx,-cy,-cz);me.position.set(cx,cy,cz);me.userData.home=me.position.clone();l.marks[t]=me}else l.base=me;l.add(me)}
  l.position.x=x;gr.add(l);x+=l.w+(o.tr||0)*em;pv=c}x-=(o.tr||0)*em;gr.children.forEach(q=>{q.position.x-=x*(o.al||0);q.userData.x=q.position.x});gr.W=x;return gr}
// geometry of ONE glyph at any op/wg (rebuild per sub-frame to make a letter grow in 3D: ~1 ms). part: 'base' | 'all' | a mark tag. Baseline-left origin, extruded 0..depth
export function glyphGeo(ch,em,depth,op=.5,wg=1,bevel=0,part='all',seg=2){const v=pts(ch,op,wg),cs=cont(ch),out=[];let i=0,k=-1,on;for(const o of G.glyphs[ch].ops){if(o=='M'){k++;on=part=='all'||(part=='base'?!cs[k].tag:cs[k].tag==part)}const n=o=='Q'?4:o=='Z'?0:2;if(on)out.push([o,...v.slice(i,i+n)]);i+=n}return extr(out,em/G.upm,depth,bevel,seg)}
// canvas painted once -> texture usable in custom()/Yarn shaders. draw(g) in w x h pixels, y down. In GLSL sample with texture2D(t,vec2(x,1.-y))
export function paintTex(w,h,draw,o={}){const c=document.createElement('canvas');c.width=w;c.height=h;const g=c.getContext('2d');draw(g);const t=new T.CanvasTexture(c);t.colorSpace=T.NoColorSpace;t.generateMipmaps=!!o.mip;t.minFilter=o.mip?T.LinearMipmapLinearFilter:T.LinearFilter;t.magFilter=o.nearest?T.NearestFilter:T.LinearFilter;if(o.nearest)t.minFilter=T.NearestFilter;if(o.wrap)t.wrapS=t.wrapT=T.RepeatWrapping;return t}
export const SRGB_GLSL=L2.replace('vec3 l(','vec3 toLin('); // include in decl to convert sampled sRGB texels
