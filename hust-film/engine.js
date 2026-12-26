// Accumulation renderer: every output frame = N jittered sub-frames in linear light.
// One mechanism gives motion blur, soft area shadows, sky occlusion and anti-aliasing.
import * as T from 'three';
export const BPM=144, BEAT=60/BPM;
export const C={red:'#D01022',ink:'#0D0C0F',paper:'#EFE8DB',gold:'#FFB81C'};
export const lin=h=>new T.Color(h);            // three converts sRGB hex -> linear
export const clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x));
export const ph=(b,a,z)=>clamp((b-a)/(z-a));
export const lerp=(a,b,t)=>a+(b-a)*t;
export const E={ o3:t=>1-(1-t)**3,o4:t=>1-(1-t)**4,o5:t=>1-(1-t)**5,oX:t=>t>=1?1:1-2**(-10*t),i2:t=>t*t,i3:t=>t**3,i4:t=>t**4,iX:t=>t<=0?0:2**(10*t-10),
 io3:t=>t<.5?4*t**3:1-(2-2*t)**3/2,io5:t=>t<.5?16*t**5:1-(2-2*t)**5/2,ioS:t=>.5-.5*Math.cos(Math.PI*t)};
export const spring=(t,w=9,d=4)=>t<=0?0:1-Math.exp(-d*t)*(Math.cos(w*t)+d/w*Math.sin(w*t));
export const kick=(b,hits,d=3)=>hits.reduce((s,h)=>s+(b>=h?Math.exp(-(b-h)*d):0),0);
export const rnd=i=>{const x=Math.sin(i*127.1+311.7)*43758.5453;return x-Math.floor(x)};
const VS=`#ifdef USE_INSTANCING
attribute float aEmi; varying float vEmi;
#endif
varying vec3 vP,vN,vC;uniform vec3 uCol;
void main(){mat4 M=modelMatrix;vC=uCol;
#ifdef USE_INSTANCING
M=M*instanceMatrix;
#endif
#ifdef USE_INSTANCING_COLOR
vC*=instanceColor;
#endif
mat3 m=mat3(M);vec3 s2=vec3(dot(m[0],m[0]),dot(m[1],m[1]),dot(m[2],m[2]));vN=m*(normal/max(s2,vec3(1e-9)));
vec4 w=M*vec4(position,1.);vP=w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}`.replace('attribute float aEmi; varying float vEmi;','');
const FS=`varying vec3 vP,vN,vC;uniform float uGloss,uEmi,uFogA,uFogB,uSky,uKey,uAmb;uniform vec3 uBg,uKeyC,uSkyC,uL,uD;uniform mat4 uML,uMD;uniform sampler2D tL,tD;uniform vec2 uB;
float hs(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
float sh(mat4 M,sampler2D t,vec3 p,float r){vec4 q=M*vec4(p,1.);vec3 c=q.xyz*.5+.5;float a=hs(gl_FragCoord.xy+uB.y)*6.2832,m=sqrt(hs(gl_FragCoord.yx+uB.y*1.7+9.));c.xy+=vec2(cos(a),sin(a))*r*m;if(c.x<0.||c.x>1.||c.y<0.||c.y>1.||c.z>1.)return 1.;return texture2D(t,c.xy).r<c.z?0.:1.;}
float box(vec2 p,vec2 c,vec2 h,float s){vec2 d=abs(p-c)-h;return smoothstep(s,-s,max(d.x,d.y));}
void main(){vec3 V=cameraPosition-vP;float dist=length(V);V/=dist;vec3 n=normalize(vN);if(!gl_FrontFacing)n=-n;
vec3 c=vC*uEmi;
if(uEmi<.999){vec3 P=vP+n*uB.x*3.,P2=vP+n*uB.x*8.;float nl=max(dot(n,uL),0.),nd=max(dot(n,uD),0.);
float a=nl>0.?sh(uML,tL,P,.0025)*nl:0.;float d=nd>0.?sh(uMD,tD,P2,.009)*nd:0.;
vec3 li=uKeyC*(uKey*a)+uSkyC*(uSky*d)+uSkyC*uAmb*(.7+.3*n.y);vec3 col=vC*li;
if(uGloss>0.){vec3 r=reflect(-V,n);float f=.045+.95*pow(1.-max(dot(n,V),0.),5.);
float env=0.;if(r.y>0.){vec2 q=r.xz/(r.y+.15);env+=3.2*box(q,vec2(-.55,.35),vec2(.42,.5),.06)+1.2*box(q,vec2(1.5,.2),vec2(.12,1.1),.05);}env+=.35*smoothstep(-.1,.5,r.y)+.10;
col=mix(col,col*.9+uKeyC*env*f*2.2,uGloss)+uKeyC*uKey*uGloss*pow(max(dot(r,uL),0.),240.)*1.5*step(.01,a);}
c=mix(col,vC*1.0,uEmi)+c*0.;}
float g=smoothstep(uFogA,uFogB,dist);gl_FragColor=vec4(mix(c,uBg,g),1.);}`;
const shared={uBg:{value:new T.Color()},uKeyC:{value:new T.Color(1,1,1)},uSkyC:{value:new T.Color(1,1,1)},uL:{value:new T.Vector3()},uD:{value:new T.Vector3()},uML:{value:new T.Matrix4()},uMD:{value:new T.Matrix4()},tL:{value:null},tD:{value:null},uB:{value:new T.Vector2(.03,0)},uFogA:{value:1e5},uFogB:{value:2e5},uSky:{value:.8},uKey:{value:2},uAmb:{value:.12}};
export const mat=(col,o={})=>new T.ShaderMaterial({vertexShader:VS,fragmentShader:FS,side:o.side??T.FrontSide,uniforms:{...shared,uCol:{value:typeof col=='string'?lin(col):col},uGloss:{value:o.gloss??0},uEmi:{value:o.emi??0}}});
const depthM=new T.ShaderMaterial({vertexShader:`void main(){mat4 M=modelMatrix;
#ifdef USE_INSTANCING
M=M*instanceMatrix;
#endif
gl_Position=projectionMatrix*viewMatrix*M*vec4(position,1.);}`,fragmentShader:`void main(){gl_FragColor=vec4(1.);}`,side:T.DoubleSide,colorWrite:false});
const dummy=new T.Object3D();
export class Inst{ // instanced helper
 constructor(geo,m,n,cols=false){this.m=new T.InstancedMesh(geo,m,n);this.m.frustumCulled=false;if(cols){for(let i=0;i<n;i++)this.m.setColorAt(i,new T.Color(1,1,1))}}
 set(i,x,y,z,sx,sy=sx,sz=sx,rx=0,ry=0,rz=0){dummy.position.set(x,y,z);dummy.scale.set(sx||1e-5,sy||1e-5,sz||1e-5);dummy.rotation.set(rx,ry,rz);dummy.updateMatrix();this.m.setMatrixAt(i,dummy.matrix)}
 rod(i,a,b,r){const d=new T.Vector3().subVectors(b,a),l=d.length();dummy.position.copy(a).addScaledVector(d,.5);dummy.quaternion.setFromUnitVectors(new T.Vector3(0,1,0),d.divideScalar(l||1));dummy.scale.set(r||1e-5,l||1e-5,r||1e-5);dummy.updateMatrix();this.m.setMatrixAt(i,dummy.matrix)}
 col(i,c){this.m.setColorAt(i,c)}
 done(n){if(n!=null)this.m.count=n;this.m.instanceMatrix.needsUpdate=true;if(this.m.instanceColor)this.m.instanceColor.needsUpdate=true}}
export class Engine{
 constructor(W,H){this.W=W;this.H=H;const cv=document.getElementById('gl');this.R=new T.WebGLRenderer({canvas:cv,antialias:false,preserveDrawingBuffer:true});const R=this.R;R.setPixelRatio(1);R.setSize(W,H);R.autoClear=false;R.outputColorSpace=T.LinearSRGBColorSpace;
  const rt=(w,h,type,depth)=>new T.WebGLRenderTarget(w,h,{type,depthBuffer:!!depth,minFilter:T.LinearFilter,magFilter:T.LinearFilter});
  this.sub=rt(W,H,T.HalfFloatType,true);this.acc=rt(W,H,T.FloatType);this.acc.texture.minFilter=this.acc.texture.magFilter=T.NearestFilter;
  this.b=[0,1].map(k=>[0,1].map(()=>rt(W>>(2+k),H>>(2+k),T.HalfFloatType)));
  const sm=()=>{const t=new T.WebGLRenderTarget(1536,1536,{type:T.UnsignedByteType});t.depthTexture=new T.DepthTexture(1536,1536,T.UnsignedIntType);return t};this.sL=sm();this.sD=sm();
  shared.tL.value=this.sL.depthTexture;shared.tD.value=this.sD.depthTexture;
  this.ov=document.createElement('canvas');this.ov.width=W;this.ov.height=H;this.g=this.ov.getContext('2d',{willReadFrequently:true});
  this.ot=new T.CanvasTexture(this.ov);this.ot.generateMipmaps=false;this.ot.minFilter=this.ot.magFilter=T.LinearFilter;this.ot.premultiplyAlpha=true;this.ot.colorSpace=T.NoColorSpace;
  this.cam=new T.PerspectiveCamera(30,W/H,.05,400);this.oc=new T.OrthographicCamera(-1,1,1,-1,0,1);this.lc=new T.OrthographicCamera(-1,1,1,-1,.1,200);
  const q=(fs,u,bl)=>{const m=new T.ShaderMaterial({vertexShader:'varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}',fragmentShader:fs,uniforms:u,depthTest:false,depthWrite:false,...(bl?{blending:T.CustomBlending,blendSrc:T.OneFactor,blendDst:T.OneFactor,transparent:true}:{})});const s=new T.Scene();const me=new T.Mesh(new T.PlaneGeometry(2,2),m);me.frustumCulled=false;s.add(me);s.u=u;return s};
  this.qA=q(`varying vec2 u;uniform sampler2D a,o;uniform float w,h3,ho;vec3 l(vec3 c){return mix(c/12.92,pow((c+.055)/1.055,vec3(2.4)),step(.04045,c));}
void main(){vec3 c=h3>.5?texture2D(a,u).rgb:vec3(0.);if(ho>.5){vec4 p=texture2D(o,u);if(p.a>.002)c=mix(c,l(clamp(p.rgb/p.a,0.,1.)),p.a);}gl_FragColor=vec4(c*w,1.);}`,{a:{value:this.sub.texture},o:{value:this.ot},w:{value:1},h3:{value:1},ho:{value:1}},true);
  this.qB=q(`varying vec2 u;uniform sampler2D a;uniform vec2 d;uniform float th;void main(){vec3 s=vec3(0.);float w=0.;for(int i=-6;i<=6;i++){float g=exp(-float(i*i)/14.);vec3 c=texture2D(a,u+d*float(i)).rgb;s+=max(c-th,0.)*g;w+=g;}gl_FragColor=vec4(s/w,1.);}`,{a:{value:null},d:{value:new T.Vector2()},th:{value:0}});
  this.qF=q(`varying vec2 u;uniform sampler2D a,b0,b1;uniform float bl,sd,vg,ca,gr,fl;uniform vec2 px;float h(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
vec3 s(vec3 c){return mix(c*12.92,1.055*pow(c,vec3(1./2.4))-.055,step(.0031308,c));}
void main(){vec2 d=u-.5;vec3 c;if(ca>.0){c.r=texture2D(a,u-d*ca).r;c.g=texture2D(a,u).g;c.b=texture2D(a,u+d*ca).b;}else c=texture2D(a,u).rgb;
c+=bl*(texture2D(b0,u).rgb*.6+texture2D(b1,u).rgb*.8);c*=1.-vg*smoothstep(.25,.95,length(d*vec2(1.15,.9)));
c=mix(c,vec3(1.),fl);vec3 x=max(c,0.);x=mix(x,1.-exp(-(x-.75)/.25)*.25,step(.75,x));c=s(clamp(x,0.,1.));
vec2 p=floor(u/px);float n=h(p+sd*vec2(17.,59.))+h(p+sd*vec2(41.,23.)+7.)-1.;c+=n*gr*(1.-.55*dot(c,vec3(.33)));gl_FragColor=vec4(c,1.);}`,{a:{value:this.acc.texture},b0:{value:this.b[0][0].texture},b1:{value:this.b[1][0].texture},bl:{value:0},sd:{value:0},vg:{value:.2},ca:{value:0},gr:{value:.03},fl:{value:0},px:{value:new T.Vector2(1/W,1/H)}});
  this.buf=new Uint8Array(W*H*4)}
 look(p,t,fov=30,sx=0,sy=0,roll=0){const c=this.cam;c.position.set(...p);c.fov=fov;c.up.set(Math.sin(roll),Math.cos(roll),0);c.lookAt(...t);this.sx=sx;this.sy=sy}
 proj(x,y,z){const v=new T.Vector3(x,y,z);this.cam.updateMatrixWorld();v.applyMatrix4(this.cam.matrixWorldInverse);const d=-v.z;v.applyMatrix4(this.projM);return [(v.x*.5+.5)*1920,(.5-v.y*.5)*1080,d]}
 applyProj(jx,jy){const c=this.cam;c.updateProjectionMatrix();const e=c.projectionMatrix.elements;e[8]-=this.sx*2;e[9]-=this.sy*2;this.projM=c.projectionMatrix.clone();e[8]+=jx*2/this.W;e[9]+=jy*2/this.H;c.projectionMatrixInverse.copy(c.projectionMatrix).invert()}
 shadow(scene,dir,rt,M,F){const l=this.lc,r=F.r;l.left=l.bottom=-r;l.right=l.top=r;l.near=.1;l.far=F.d*2;l.position.set(F.x+dir.x*F.d,F.y+dir.y*F.d,F.z+dir.z*F.d);l.up.set(0,Math.abs(dir.y)>.95?0:1,Math.abs(dir.y)>.95?1:0);l.lookAt(F.x,F.y,F.z);l.updateMatrixWorld();l.updateProjectionMatrix();
  M.multiplyMatrices(l.projectionMatrix,l.matrixWorldInverse);const R=this.R;scene.overrideMaterial=depthM;R.setRenderTarget(rt);R.clear();R.render(scene,l);scene.overrideMaterial=null}
 frame(sc,b0,db,N){const R=this.R,S=shared;R.setRenderTarget(this.acc);R.setClearColor(0,1);R.clear();
  for(let s=0;s<N;s++){const b=b0+db*(s+.5)/N;const jx=((s+.5)/N)-.5,jy=((s*.61803)%1)-.5;
   this.g.setTransform(1,0,0,1,0,0);this.g.globalAlpha=1;this.g.globalCompositeOperation='source-over';this.g.clearRect(0,0,this.W,this.H);this.g.setTransform(this.W/1920,0,0,this.H/1080,0,0);
   this.sx=this.sy=0;this.post={bloom:0,th:.85,vg:.18,ca:0,gr:.028,flash:0};
   const L=this.light={dir:[-.5,1,.6],soft:.09,key:.85,sky:.5,amb:.08,keyC:'#fff4e6',skyC:'#e9efff',bg:C.paper,fa:1e5,fb:2e5,F:{x:0,y:0,z:0,r:12,d:40}};
   const r3=sc.draw(b,this,s,N);
   if(r3){this.applyProj(jx,jy);if(sc.overlay)sc.overlay(b,this,s);
    const kd=new T.Vector3(...L.dir).normalize(),a=s*2.39996,rr=Math.sqrt((s+.5)/N)*L.soft,u=new T.Vector3(0,1,0).cross(kd).normalize(),v=kd.clone().cross(u);
    S.uL.value.copy(kd).addScaledVector(u,Math.cos(a)*rr).addScaledVector(v,Math.sin(a)*rr).normalize();
    const z=.12+.88*Math.sqrt((s+.5)/N),q=Math.sqrt(1-z*z),a2=a*1.7+1;S.uD.value.set(Math.cos(a2)*q,z,Math.sin(a2)*q);
    S.uKeyC.value.set(L.keyC);S.uSkyC.value.set(L.skyC);S.uBg.value.copy(typeof L.bg=='string'?lin(L.bg):L.bg);S.uKey.value=L.key;S.uSky.value=L.sky;S.uAmb.value=L.amb;S.uFogA.value=L.fa;S.uFogB.value=L.fb;S.uB.value.x=L.F.r/400;S.uB.value.y=s*37.;
    this.shadow(sc.scene,S.uL.value,this.sL,S.uML.value,L.F);this.shadow(sc.scene,S.uD.value,this.sD,S.uMD.value,L.F);
    R.setRenderTarget(this.sub);R.setClearColor(S.uBg.value,1);R.clear();this.cam.updateMatrixWorld();R.render(sc.scene,this.cam)}
   if(sc.usesOverlay!==false)this.ot.needsUpdate=true;this.qA.u.h3.value=r3?1:0;this.qA.u.ho.value=sc.usesOverlay!==false?1:0;this.qA.u.w.value=1/N;R.setRenderTarget(this.acc);R.render(this.qA,this.oc)}
  const P=this.post;if(P.bloom>0){let src=this.acc.texture;for(let k=0;k<2;k++){const[A,Bb]=this.b[k],w=A.width,h=A.height;this.qB.u.th.value=k?0:P.th;this.qB.u.a.value=src;this.qB.u.d.value.set(1.3/w,0);R.setRenderTarget(Bb);R.render(this.qB,this.oc);this.qB.u.th.value=0;this.qB.u.a.value=Bb.texture;this.qB.u.d.value.set(0,1.3/h);R.setRenderTarget(A);R.render(this.qB,this.oc);src=A.texture}}
  const u=this.qF.u;u.bl.value=P.bloom;u.vg.value=P.vg;u.ca.value=P.ca;u.gr.value=P.gr;u.fl.value=P.flash;u.sd.value=Math.round(b0*25)%977;R.setRenderTarget(null);R.render(this.qF,this.oc)}
 read(){const g=this.R.getContext();g.readPixels(0,0,this.W,this.H,g.RGBA,g.UNSIGNED_BYTE,this.buf);return this.buf}}
// ---- glyph geometry
export let G;export const loadGlyphs=async()=>{G=await(await fetch('glyphs.json')).json()};
const UP=1000,CAP=686;
export const gw=(ch,wd,wg=1)=>{const w=G.glyphs[ch].w;return lerp(lerp(w[0],w[1],wd),lerp(w[2],w[3],wd),wg)};
export function trace(g,ch,x,y,sx,sy,wd,wg=1,noDot=false){ // draws path at baseline x,y; sx,sy = px per unit. returns dot-below centre
 const q=G.glyphs[ch],[a,b,c,d]=q.p,k0=(1-wd)*(1-wg),k1=wd*(1-wg),k2=(1-wd)*wg,k3=wd*wg;let i=0,dot=null;const n=()=>{const v=a[i]*k0+b[i]*k1+c[i]*k2+d[i]*k3;i++;return v};
 let cur=[],my=-1e9,x0=1e9,x1=-1e9,y0=1e9;const flush=()=>{if(my<0){dot=[x+(x0+x1)/2*sx,y-(y0+my)/2*sy,(my-y0)/2*sy];if(noDot){cur=[];}}for(const o of cur){o[0]=='M'?g.moveTo(o[1],o[2]):o[0]=='L'?g.lineTo(o[1],o[2]):o[0]=='Q'?g.quadraticCurveTo(o[1],o[2],o[3],o[4]):g.closePath()}cur=[];my=-1e9;x0=1e9;x1=-1e9;y0=1e9};
 const pt=()=>{const X=n(),Y=n();my=Math.max(my,Y);y0=Math.min(y0,Y);x0=Math.min(x0,X);x1=Math.max(x1,X);return[x+X*sx,y-Y*sy]};
 for(const o of q.ops){if(o=='Z'){cur.push(['Z']);flush()}else if(o=='Q')cur.push(['Q',...pt(),...pt()]);else cur.push([o,...pt()])}return dot}
export function text(g,str,x,y,cap,o={}){ // cap = cap height px
 const s=cap/CAP,sx=s*(o.xs??1),wd=o.wd??.5,wg=o.wg??1,tr=(o.tr??0)*cap;let W=0;const f=i=>typeof wd=='function'?wd(i):wd;[...str].forEach((c,i)=>W+=(c==' '?230*sx:gw(c,f(i),wg)*sx)+tr);W-=tr;let X=x-W*(o.al??0);const dots=[];g.beginPath();
 [...str].forEach((c,i)=>{if(c!=' '){const yy=y+(o.dy?o.dy(i):0),sc=o.sc?o.sc(i):1;const d=trace(g,c,X,yy,sx,s*sc,f(i),wg,o.noDot);if(d)dots.push(d);X+=gw(c,f(i),wg)*sx+tr}else X+=230*sx+tr});
 if(o.stroke){g.strokeStyle=o.stroke;g.lineWidth=o.lw??2;g.stroke()}if(o.fill){g.fillStyle=o.fill;g.fill()}return{W,dots,x:x-W*(o.al??0)}}
export const mono=(g,s,x,y,sz,col,al='left',ls=.04)=>{g.font=`500 ${sz}px Mono`;g.letterSpacing=(ls*sz)+'px';g.textAlign=al;g.fillStyle=col;g.textBaseline='alphabetic';g.fillText(s,x,y)};
export function shapeOf(ch){const p=new T.ShapePath();for(const o of G.solid[ch].c){o[0]=='M'?p.moveTo(o[1],o[2]):o[0]=='L'?p.lineTo(o[1],o[2]):o[0]=='Q'?p.quadraticCurveTo(o[1],o[2],o[3],o[4]):0}return p.toShapes()}
export function solid(str,cap,depth,m,al=0,tr=0){const gr=new T.Group(),s=cap/CAP;let x=0;for(const c of str){if(c==' '){x+=230*s;continue}const ge=new T.ExtrudeGeometry(shapeOf(c),{depth:depth/s,bevelEnabled:false,curveSegments:10});const me=new T.Mesh(ge,m);me.scale.setScalar(s);me.position.x=x;me.frustumCulled=false;gr.add(me);x+=G.solid[c].w*s+tr}gr.children.forEach(k=>k.position.x-=x*al);gr.W=x;return gr}
export {T};
