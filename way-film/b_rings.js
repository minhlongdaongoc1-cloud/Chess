// 12-17: water -> tree rings -> (b_finger.js) fingertip. One phase field Phi (distance from the pith and from the words, blended into the outline further out); its level lines are ripples and growth rings.
import {T,C,E,ph,clamp,lerp,lin,mesh,custom,solid,rnd,XH,text} from './engine.js';
import {NZ,sdf,baton,pool,Drop} from './kit.js';
import {RINGS} from './cues.js';
import {print,finger} from './b_finger.js';
import {sin,cos,PI,TAU,exp,abs,min,max,floor,hypot,pow,sqrt,log,kf,sm,hit,pop,cam,pass,D0} from './b_kit.js';
export const EM=3.3,GAP=1.05,BASE=-XH*EM/2,SP=.65;               // size of the words, half the gap round the pith, baseline, how much further apart they stand on the finger
const rw=p=>p*2.62+.30*sin(p*1.9+.6)+.13*sin(p*4.3+2)-.2876;     // Phi -> ring coordinate of the wood (0 at Phi = 0): good years, bad years
const rwi=r=>{let a=0,b=9;for(let i=0;i<40;i++){const m=(a+b)/2;rw(m)<r?a=m:b=m}return(a+b)/2};
const PMAX=rwi(13),RNG=2.6,PX=64;                                // 12 rings + bark
export function rings(e){
 const sc=new T.Scene(),nul={beginPath(){},moveTo(){},lineTo(){},quadraticCurveTo(){},closePath(){},fill(){}},w=t=>({s:t,W:text(nul,t,0,0,EM).W}),Wv=w('vân'),Wg=w('gỗ'),Wt=w('tay');
 const B=(w,x)=>{const W=Math.ceil((w.W+4.8)*PX),H=Math.ceil((EM*1.35+4.8)*PX),f=sdf(W,H,g=>{text(g,w.s,2.4*PX,(EM*1.02+2.4)*PX,EM*PX,{fill:'#000'})},{range:RNG*PX});return{tex:f.tex,b:new T.Vector4(x-2.4,BASE+EM*1.02+2.4,W/PX,H/PX)}};
 const V=B(Wv,-GAP-Wv.W),Gq=B(Wg,GAP),Tq=B(Wt,GAP);
 // ---------------- the field, at half resolution, only for the visible rectangle
 const fu={tV:{value:V.tex},tG:{value:Gq.tex},bV:{value:V.b},bG:{value:Gq.b},kK:{value:new T.Vector3(0,14,14)},kR:{value:new T.Vector4(-10,-6,20,12)},kO:{value:new T.Vector4(9.35,5.35,5.35,-.8)},kFar:{value:1},kRs:{value:new T.Vector2(e.W>>1,e.H>>1)}};
 const F=pass(e,e.W>>1,e.H>>1,`uniform sampler2D tV,tG;uniform vec4 bV,bG,kR,kO;uniform vec3 kK;uniform float kFar;uniform vec2 kRs;
float wd(sampler2D t,vec4 b,vec2 p){vec2 q=vec2((p.x-b.x)/b.z,(b.y-p.y)/b.w),c=clamp(q,vec2(.004),vec2(.996));return (.5-texture2D(t,c).r)*${(2*RNG).toFixed(2)}+length((q-c)*b.zw);}
void main(){vec2 p0=kR.xy+u*kR.zw,p=p0+(.25+.75*kFar)*vec2(.13*sin(p0.y*1.15+1.3)+.05*sin(p0.y*2.7+p0.x*.8)-.125,.12*sin(p0.x*1.05+.4)+.05*sin(p0.x*2.9-p0.y*.7+2.)-.09);
 float a=wd(tV,bV,p0),b=wd(tG,bG,p0);const float K=.42;float r=length(p),f=-K*log(exp(-(r+kK.x)/K)+exp(-(max(a,-.3)+kK.y)/K)+exp(-(max(b,-.3)+kK.z)/K));
 vec2 q=vec2(p.x-kO.w,p.y)/vec2(kO.x,p.y>0.?kO.y:kO.z);float E=length(q)*(1.+(.028*sin(6.9*q.x+1.7)*sin(5.8*q.y+.6)+.012*sin(13.*q.x+7.*q.y)));
 float w=smoothstep(.05,2.1,f);f=mix(f,${PMAX.toFixed(4)}*E,w*w*(3.-2.*w)*kFar);float dl=min(a+kK.y,b+kK.z);
 gl_FragColor=vec4(f,dFdx(f)*kRs.x/kR.z,dFdy(f)*kRs.y/kR.w,dl);}`,fu,{type:T.HalfFloatType});
 // ---------------- end-grain detail: pores (r), soft noise (g), fine noise (b); rays and bark fibres in polar coordinates
 const det=pass(e,1024,1024,NZ+`void main(){vec2 p=u*20.;vec2 v=vor2(p*4.);float pore=1.-smoothstep(.10,.24,v.x);gl_FragColor=vec4(pore,fbm2(p*.35+3.),fbm2(p*3.1+9.),1.);}`,{},{mip:true,wrap:T.MirroredRepeatWrapping}).run();
 const ray=pass(e,2048,256,NZ+`void main(){float a=vn2(vec2(u.x*900.,u.y*5.)),b=vn2(vec2(u.x*260.,u.y*2.+7.));gl_FragColor=vec4(smoothstep(.62,.95,a),smoothstep(.55,.9,b),a,1.);}`,{},{mip:true,wrap:T.RepeatWrapping}).run();
 // ---------------- the surface: water outside the youngest ring, wood inside
 const U={tF:{value:F.tex},tD0:{value:det.tex},tRy:{value:ray.tex},kR:fu.kR,kO:fu.kO,kFr:{value:0},kBk:{value:0},kGl:{value:1},kSn:{value:0},kWv:{value:Array.from({length:5},()=>new T.Vector3())},kCr:{value:new T.Vector3()},kPx:{value:new T.Vector2(1920/e.W,1080/e.H)}};
 const M=custom({uniforms:U,decl:`uniform sampler2D tF,tD0,tRy;uniform vec4 kR,kO;uniform float kFr,kBk,kGl,kSn;uniform vec3 kWv[5],kCr;uniform vec2 kPx;
vec3 L3(vec3 c){return c*(c*(c*.305306011+.682171111)+.012522878);}`,surf:`void surf(inout vec3 p,inout vec3 n,vec2 q){vX=vec4(p.xy,0.,1.);}`,
 albedo:`float hW(float x){x=fract(x);return smoothstep(.10,.88,x)*(1.-smoothstep(.93,1.,x));}
vec3 albedo(vec3 base,vec2 uv0,vec3 P,inout vec3 n,inout float gloss,inout float emi){emi=1.;gloss=0.;vec2 p=vX.xy;vec4 F=texture2D(tF,(p-kR.xy)/kR.zw);float Phi=F.x,dl=F.w;vec2 gP=F.yz;vec3 V=normalize(cameraPosition-P);
 float r0=length(p),th=atan(p.y,p.x)*.1591549,f=Phi*2.62+.30*sin(Phi*1.9+.6)+.13*sin(Phi*4.3+2.)-.2876,dw=2.62+.57*cos(Phi*1.9+.6)+.559*cos(Phi*4.3+2.);vec2 g=clamp(gP*dw,vec2(-9.),vec2(9.));
 vec4 dt=texture2D(tD0,p*.195),d2=texture2D(tD0,p*.62+.3);float wat=smoothstep(kFr+kBk-.03,kFr+kBk+.03,f);
 // ---------- water: the hand-off picture, plus ripples
 vec2 px=vec2(gl_FragCoord.x*kPx.x,1080.-gl_FragCoord.y*kPx.y);vec3 cw=L3(mix(vec3(.1020,.3608,.3804),vec3(.0392,.1686,.1882),clamp(length(px-vec2(960.,500.))/1150.,0.,1.)));
 {float dh=0.;for(int i=0;i<5;i++){float x=(Phi-kWv[i].x)/kWv[i].z;dh+=kWv[i].y*exp(-x*x)*cos((Phi-kWv[i].x)*17.);}
  vec2 gn=normalize(gP+1e-5)*dh;float q=dot(gn,vec2(-.622,.783));cw*=max(1.+2.6*q,.12);cw+=vec3(.42,.66,.62)*pow(max(q,0.),1.6)*1.1+vec3(1.,.55,.12)*pow(max(dot(gn,-p/max(r0,.01)),0.),2.)*.5*exp(-r0*.55);
  float dist=(f-kFr-kBk)/max(length(gP)*dw,.5),sd=dot(normalize(gP+1e-5),normalize(uL.xy));cw*=1.-.62*(1.-smoothstep(.0,.16+.30*max(-sd,0.),dist))*step(.05,kFr);}
 // ---------- wood
 float bark=smoothstep(kFr-.02,kFr+.02,f),amp=(1.-bark)*(1.+kSn)*.080,h=hW(f)*amp,dh=(hW(f+.02)-hW(f-.02))*25.*amp,x=fract(f),rnd1=hs(vec2(floor(f),3.));vec2 gh=g*dh;
 vec4 b1=texture2D(tRy,vec2(th*.9,f*.12)),b2=texture2D(tD0,vec2(th*9.,f*.35));float bk=.55*b2.g+.45*b1.b;gh+=(normalize(gP+1e-5)*(bk-.5)*1.6+vec2(-p.y,p.x)/max(r0,1.)*(b2.b-.5)*2.4)*bark;       // bark: deep fissures across the rim
 float ck=0.;vec2 cg=vec2(0.);for(int i=0;i<3;i++){float o=i==0?kCr.x:i==1?kCr.y:kCr.z;vec2 dr=i==0?vec2(.0707,.9975):i==1?vec2(.1896,-.9819):vec2(-.2852,-.9585),pr=vec2(-dr.y,dr.x);float s=dot(p,dr),t=dot(p,pr)+.10*sin(s*2.3+float(i)*2.)+.05*sin(s*6.1)+(d2.g-.5)*.18,w=o*.17*smoothstep(.25,2.2,s)*smoothstep(5.6,4.2,s);float on=step(.002,w);ck=max(ck,on*smoothstep(w,w*.55,abs(t)));cg+=on*pr*sign(t)*smoothstep(w+.09,w,abs(t))*smoothstep(w*.4,w,abs(t))*.9;}
 ck*=1.-bark*.4;gh-=cg;n=normalize(vec3(-gh-(d2.gb-.5)*.30,1.));
 // light: raking key with self shadow of the rings
 vec2 l2=uL.xy;float ll=max(length(l2),1e-3),te=uL.z/ll,gl=dot(g,l2/ll),jt=.7+.6*hs(gl_FragCoord.xy+uB.y),oc=max(max(smoothstep(0.,.028,hW(f+gl*.06*jt)*amp-h-.06*jt*te),smoothstep(0.,.028,hW(f+gl*.13*jt)*amp-h-.13*jt*te)),smoothstep(0.,.028,hW(f+gl*.23*jt)*amp-h-.23*jt*te));
 float nl=max(dot(n,uL),0.),nd=max(dot(n,uD),0.),a=sh(uML,tL,P+vec3(0.,0.,uB.x*3.),.004)*nl*(1.-oc*.9),d=sh(uMD,tD,P+vec3(0.,0.,uB.x*8.),.014)*nd,cav=mix(.35,1.,smoothstep(0.,1.,h/.08));
 vec3 c=mix(vec3(.105,.036,.013),vec3(.52,.235,.070),smoothstep(1.15,3.0,Phi+.5*(dt.g-.5)));c=mix(c,vec3(.80,.50,.21),smoothstep(3.1,4.4,Phi));
 float late=smoothstep(.30,.96,x);late=late*late*(1.-smoothstep(.965,1.,x));c*=mix(1.12,.34,late)*(.80+.4*rnd1)*(.72+.56*dt.g)*(.86+.28*d2.b);
 vec4 ry=texture2D(tRy,vec2(th,Phi*.13));c*=1.+.30*ry.r*(1.-late)+.10*ry.g;c*=1.-.60*dt.r*(1.-late*.6)*smoothstep(.0,.2,x);c=mix(c,mix(vec3(.040,.018,.009),vec3(.185,.090,.045),bk),bark);
 float z1=(f-kFr+.10)/.16,hot=exp(-z1*z1)*(1.-bark);                          // the youngest ring is still wet
 c*=smoothstep(-.4,.75,dl)*.72+.28;c*=mix(mix(.42,1.,smoothstep(.0,.62,dl)),1.,smoothstep(1.2,2.4,dl));      // words sit in their own shade
 vec3 o=c*(uKeyC*(uKey*a)+uSkyC*(uSky*d*cav)+uSkyC*uAmb*cav);float sp=max(dot(n,normalize(uL+V)),0.);o+=uKeyC*uKey*step(.001,a)*(1.-oc)*(.05*pow(sp,18.)+hot*.5*pow(sp,40.))*(1.-ck);o*=1.-.93*ck;
 o+=kGl*vec3(1.,.40,.055)*exp(-r0*1.5)*.30*(.35+.65*cav);return mix(o,cw,wat);}`});
 const disc=mesh(new T.PlaneGeometry(60,40),M);disc.userData.noShadow=true;sc.add(disc);
 // ---------------- the words: solid letters lying in the surface
 const LM=col=>custom({col,gloss:.30,emi:.30}),mk=(t,al,x,c)=>{const g=solid(t,EM,.6,LM(c),{al,bevel:.085,seg:3});g.position.set(x,BASE,0);sc.add(g);return g};
 const vân=mk('vân',1,-GAP,C.both),gỗ=mk('gỗ',0,GAP,C.nat),tay=mk('tay',0,GAP,C.body),hoa=mk('hoa',1,-3.3,C.nat);
 const fg=finger(e,sc,print(e,V,Tq,[SP,SP])),FU=fg.U,drop=new Drop();sc.add(drop.m);
 const LET=.24-.6,ls=(i,b,t0)=>lerp(-1.15,LET,hit(b-t0-i*.012,.30,15,6));   // rest height of the letters (top .24 above the surface)
 // a word is pushed up out of the surface; its marks fall on to it a little later
 const rise=(g,b,t0,mk=[])=>{const t=b-t0;g.visible=t>-.02;g.position.z=LET;g.children.forEach((l,i)=>{l.position.z=ls(i,b,t0)-LET;let k=0;for(const m in l.marks){const q=l.marks[m],tt=t-(mk[k]??.07+.05*k);k++;const f=ph(tt,-.13,0);q.position.z=q.userData.home.z+(tt<0?7*(1-f*f):.42*exp(-tt*9)*abs(sin(tt*17)));q.visible=tt>-.13;q.rotation.z=tt<0?(1-f)*1.3:.10*exp(-tt*9)*sin(tt*30)}})};
 const iv=new T.Matrix4();
 function rect(){iv.multiplyMatrices(e.projM,e.viewM).invert();let x0=1e9,x1=-1e9,y0=1e9,y1=-1e9;for(const[a,b]of[[-1,-1],[1,-1],[-1,1],[1,1]]){const p=new T.Vector3(a,b,-1).applyMatrix4(iv),q=new T.Vector3(a,b,1).applyMatrix4(iv),t=(0-p.z)/(q.z-p.z),x=lerp(p.x,q.x,t),y=lerp(p.y,q.y,t);x0=min(x0,x);x1=max(x1,x);y0=min(y0,y);y1=max(y1,y)}const m=.05;fu.kR.value.set(x0-(x1-x0)*m,y0-(y1-y0)*m,(x1-x0)*(1+2*m),(y1-y0)*(1+2*m))}
 // everything that is a function of the beat, 12-20
 function state(b){
  // growth: one ring per cue, bark at the end
  let fr=0;RINGS.forEach(t=>{fr+=hit(b-t,.16,20,8)});U.kFr.value=fr-.045*(1-ph(b,12,12.02));U.kBk.value=E.ioS(ph(b,13.9,14.62))*(1+.06*pop(b-14.625,20,7));U.kSn.value=.55*RINGS.reduce((s,t)=>s+pop(b-t,26,9),0);
  let k=0;for(let i=0;i<5;i++)U.kWv.value[i].set(0,0,1);for(let i=RINGS.length-1;i>=0&&k<5;i--)if(b>=RINGS[i]){const t=b-RINGS[i];U.kWv.value[k++].set(rwi(min(i+1,12.9))+t*3.6,(i?.34:.62)*exp(-t*2.1)*min(1,t/.03),.28+t*.75)}
  const inf=t0=>14*(1-hit(b-t0,.012,9,5));fu.kK.value.set(0,inf(12.5),inf(13));fu.kFar.value=E.ioS(ph(b,12.3,13.1));                                        // words push the rings aside when they arrive
  U.kCr.value.set(hit(b-13,.1,14,6)*.8+.2*hit(b-14,.1,14,6),hit(b-14,.12,14,6),.7*hit(b-14.5,.1,14,6));U.kGl.value=(b<12.03?0:hit(b-12.02,.3,10,4));
  // 15.0 same lines, new body: the trunk snaps into a fingertip that is thrown against the glass; 16.0 it presses
  const f1=hit(b-15,.16,13,6),pr=hit(b-16,.05,9,4.5),on=b>=15;disc.visible=!on;fg.m.visible=on;fg.bg.visible=on;fg.bg.u.kB.value=E.ioS(ph(b,15,15.5));fg.bg.u.kD.value=0;FU.kDk.value=FU.kZ.value=FU.kY.value=0;FU.kPl.value=9;FU.kShd.value=ph(b,15,15.1);
  FU.kO.value.set(lerp(9.2,5.25,f1),lerp(5.2,4.80,f1),lerp(5.4,16,min(1,f1)),lerp(-.8,0,f1));FU.kEc.value=lerp(lerp(.90,.16,min(1,f1)),.60,pr);FU.kSk.value=lerp(.2,14,E.o3(ph(b,15,15.16)));FU.kPz.value=lerp(.25,1,clamp(pr));FU.kGl.value=.8+.5*pop(b-15,12,5)+.4*pop(b-16,12,5);
  FU.kAm.value=1+.8*pop(b-15,24,8);const m=b-16;FU.kMoi.value.set(m>0?min(1,m/.03)*lerp(.95,.30,E.o3(clamp(m))):0,.16+.16*E.o3(clamp(m*1.3)),.10+.10*clamp(m));
  for(const g of[vân,gỗ,tay])g.scale.setScalar(1);tay.position.y=BASE;rise(vân,b,12.5,[.07]);rise(gỗ,b,13,[.06,.13]);rise(tay,b,15);hoa.visible=false;
  if(b>14.92){const k=ph(b,14.92,15.0);gỗ.children.forEach(l=>l.position.z-=1.5*E.i2(k));if(k>=1)gỗ.visible=false}
  vân.position.set(-GAP-SP*hit(b-16,.06,10,5),BASE,LET);vân.rotation.set(0,0,0);tay.position.x=GAP+SP;
  drop.set(0,0,.10,.20*hit(b-12.03,.4,16,6)*(1+.12*pop(b-15,12,5)),0)}
 function draw(b,e){const L=e.light;state(b);
  // camera: macro of the impact, thrown back by the first rings, slow turn; a punch on 15 and 16
  const S=exp(kf(b,[[12,log(1.95)],[12.5,log(1.42),E.o2],[13,log(1.16),E.o2],[14.96,log(.95),E.o2],[15,log(1.0)],[17,log(1.045)]]))*(1+.05*pop(b-15,11,5)+.03*pop(b-16,11,5));
  const x=kf(b,[[12,0],[12.5,-1.5,E.ioS],[13,-1.0,E.ioS],[14.9,-.8],[15.12,-.35,E.o3]]),y=kf(b,[[12,0],[13,.15,E.ioS],[15.2,.1],[16,-.12]]);
  cam(e,{S,x,y,az:kf(b,[[12,0],[13,.10,E.ioS],[14.9,-.12,E.ioS],[15.3,-.10,E.ioS],[17,.07,E.ioS]]),el:kf(b,[[12,0],[13,-.14,E.ioS],[14.9,-.20,E.ioS],[15.5,-.05,E.ioS],[17,-.02]]),roll:kf(b,[[12,0],[13,.05,E.ioS],[14.95,-.045,E.ioS],[15.4,0,E.ioS]])});
  const q=sm(14.98,15.1,b);Object.assign(L,{key:2.5,sky:lerp(.55,.42,q),amb:lerp(.10,.10,q),keyC:'#ffe6c4',skyC:'#cfe6e2',bg:'#0A2B30',soft:.07,F:{x:-.5,y:0,z:-.5,r:10.5,d:40}});L.dir=[lerp(-.72,-.80,q),lerp(.52,.46,q),lerp(.50,.47,q)];Object.assign(e.post,{bloom:b<12.02?0:.22,th:.9});if(disc.visible){rect();F.run()}return 1}
 const over=(b,e)=>{const t=b-12,g=e.g,r=26*(1-E.i2(clamp(t/.075)));if(t<=0)return pool(g);                                                                                          // first frame = the hand-off picture itself
  if(t<.08&&r>0){baton(g,960,540,r,.35);g.save();g.beginPath();g.arc(960,540,r+.5,0,7);g.clip();baton(g,960,540,r);g.restore()}};
 return{sc,BASE,draw,over,state,disc,drop,fg,FU,LET,words:{vân,gỗ,tay,hoa}}}
