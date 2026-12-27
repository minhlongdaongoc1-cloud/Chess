// 20-25 mắt -> mặt -> mặt trời: stamens are iris fibres; the accent of "mắt" (the golden drop, the glint of the eye) falls, lands as the dot of "mặt", and the pupil ignites into the sun.
import {T,C,E,ph,clamp,lerp,lin,css,mesh,custom,Yarn,text,layout,trace,markAt,outline,rnd,noise1,G} from './engine.js';
import {NZ,dawn,baton,rng} from './kit.js';
import {heart} from './cues.js';
import {sin,cos,PI,TAU,exp,abs,min,max,floor,hypot,pow,sqrt,log,atan2,kf,sm,hit,pop,cam,pass,glow} from './b_kit.js';
const W1='mắt',W2='mặt',W3='trời';
const RP=3.45,RI=6.7;
export const ACC={x:1070,y:365};                                              // rest place of the golden accent (px): the drop of the flower flies there
// ---------------- fibres of the iris, painted once in polar coordinates (x = angle, y = pupil .. limbus)
export function fibres(e){const W=4096,H=512,mk=()=>{const c=document.createElement('canvas');c.width=W;c.height=H;return c},A=mk(),B=mk(),g=A.getContext('2d',{willReadFrequently:true}),B0=mk(),q=B0.getContext('2d',{willReadFrequently:true}),R=rng(5);
 g.fillStyle='#2c2c2c';g.fillRect(0,0,W,H);q.fillStyle='#000';q.fillRect(0,0,W,H);
 const col=x=>.27+.05*noise1(x/W*23,3)+.035*noise1(x/W*71,4),wrap=(c,f)=>{for(const d of[-W,0,W]){c.save();c.translate(d,0);f();c.restore()}};
 const cr=[];for(let i=0;i<64;i++)cr.push({x:(i+.2+.6*R())/64*W,t:.36+.24*R()*R()+(R()<.2?.18:0),w:12+34*R(),h:.05+.10*R()});
 const push=(x,t)=>{for(const c of cr){let d=x-c.x;if(d>W/2)d-=W;if(d<-W/2)d+=W;const k=(t-c.t)/(c.h*1.5);if(abs(k)<1&&abs(d)<c.w*2.2)x+=(d>0?1:-1)*c.w*(1-k*k)*exp(-abs(d)/c.w)*.95}return x};      // strands part round the crypts
 const line=(x0,t0,t1,am,f,s,w,cl,al,b)=>{g.beginPath();for(let k=0;k<=16;k++){const t=lerp(t0,t1,k/16),x=push(x0+am*(noise1(t*f,s)+.4*noise1(t*f*2.7,s+3)),t);k?g.lineTo(x,t*H):g.moveTo(x,t*H)}g.lineWidth=w;g.strokeStyle=cl;g.globalAlpha=al;g.stroke()};
 g.lineCap='round';g.lineJoin='round';
 const strands=(n,ins,w0,w1,lo,hi)=>{for(let i=0;i<n;i++){const x=R()*W,c=col(x),t0=ins?-.03:c-.02+.02*R(),t1=ins?c+.03*R():(R()<.7?1.04:c+(1-c)*(.35+.6*R())),w=w0+(w1-w0)*R()*R(),v=lo+(hi-lo)*R(),am=ins?9:22,f=ins?5:3.2,s=(i*7+(ins?1:0))%997,G1=k=>{const z=Math.round(255*k);return`rgb(${z},${z},${z})`};
  const go=()=>{line(x,t0,t1,am,f,s,w*2.0,'#000',.34);line(x,t0,t1,am,f,s,w,G1(v*.62),.85);line(x-w*.12,t0,t1,am,f,s,w*.45,G1(v),.95)};wrap(g,go)}};
 strands(900,false,3,9,.25,.55);strands(700,true,2,5,.25,.6);strands(620,false,4,12,.45,.95);strands(420,true,2.5,5,.55,1);
 // collarette: a frayed ridge
 for(let p=0;p<3;p++)wrap(g,()=>{g.beginPath();for(let x=0;x<=W;x+=5){const y=(col(x)+.010*sin(x*.11+p*2)+.012*(rnd(x+p*9)-.5))*H;x?g.lineTo(x,y+p*2):g.moveTo(x,y)}g.globalAlpha=p==0?.4:.5;g.strokeStyle=p==0?'#000':p==1?'#a8a8a8':'#f2f2f2';g.lineWidth=[16,8,2.6][p];g.stroke()});
 // crypts: holes in the stroma
 for(const c of cr)wrap(q,()=>{q.beginPath();const x=c.x,y=c.t*H,h=c.h*H*1.25,w=c.w*.72;q.moveTo(x,y-h);q.bezierCurveTo(x+w*1.3,y-h*.3,x+w*1.1,y+h*.4,x+w*.1,y+h);q.bezierCurveTo(x-w*1.2,y+h*.5,x-w*1.25,y-h*.4,x,y-h);q.fillStyle='#fff';q.globalAlpha=.9;q.fill()});
 {const z=B.getContext('2d',{willReadFrequently:true});z.fillStyle='#000';z.fillRect(0,0,W,H);z.filter='blur(3px)';z.drawImage(B0,0,0)}
 const tx=c=>{const t=new T.CanvasTexture(c);t.colorSpace=T.NoColorSpace;t.generateMipmaps=false;t.minFilter=t.magFilter=T.LinearFilter;t.wrapS=T.RepeatWrapping;return t};
 return pass(e,W,H,NZ+'uniform sampler2D a,b;void main(){float h=texture2D(a,vec2(u.x,1.-u.y)).r,c=texture2D(b,vec2(u.x,1.-u.y)).r;float n=vn2(vec2(u.x*60.,u.y*4.)),m=vn2(vec2(u.x*17.,u.y*3.+5.));gl_FragColor=vec4(clamp(h*(1.-.85*c),0.,1.),n,c,m);}',{a:{value:tx(A)},b:{value:tx(B)}},{wrap:T.RepeatWrapping,wrapT:T.ClampToEdgeWrapping}).run().tex}
const LID='uniform float kLw;float lid(float x,vec2 k){return k.x*pow(max(1.-x*x*kLw,0.),k.y);}';
export const irisU=tI=>({tI:{value:tI},kC:{value:new T.Vector4(0,0,RP,RI)},kIg:{value:new T.Vector3(0,0,-1)},kGo:{value:0},kSk:{value:0},kLU:{value:new T.Vector2(6,.75)},kLL:{value:new T.Vector2(-6.2,.8)},kLw:{value:1/150},kRf:{value:1},kSc:{value:1},kRo:{value:0},kCut:{value:0},kSh:{value:0}});
export const irisM=U=>glow(`uniform sampler2D tI;uniform vec4 kC;uniform vec3 kIg;uniform float kGo,kSk,kRf,kSc,kRo,kCut,kSh;uniform vec2 kLU,kLL;${LID}
void main(){vec2 pw=vP.xy*kSc,p=pw-kC.xy;float r=length(p),an=atan(p.y,p.x),th=(an+kRo)*.1591549+.5,t=(r-kC.z)/(kC.w-kC.z),q=clamp(t,.003,.997);
 vec4 a=texture2D(tI,vec2(th,q));float h=a.r,hx=texture2D(tI,vec2(th+.00045,q)).r-h,hy=texture2D(tI,vec2(th,q+.007)).r-h;
 vec2 er=p/max(r,.01),et=vec2(-er.y,er.x);vec3 n=normalize(vec3(-(et*hx*2.1+er*hy*.9),.62));
 float fu=0.;fu+=smoothstep(.030,.0,abs(t-.60-.02*sin(an*5.)))*.5;fu+=smoothstep(.032,.0,abs(t-.74-.018*sin(an*4.+2.)))*.6;fu+=smoothstep(.034,.0,abs(t-.87-.012*sin(an*7.+1.)))*.5;
 // colours: chocolate ruff, amber, olive, deep green, dark limbus
 vec3 c=mix(vec3(.95,.36,.045),vec3(.82,.50,.10),smoothstep(.05,.28,t+.12*(a.a-.5)));c=mix(c,vec3(.27,.36,.075),smoothstep(.22,.46,t+.16*(a.a-.5)));c=mix(c,vec3(.060,.215,.120),smoothstep(.48,.86,t+.12*(a.g-.5)));
 c*=.22+1.55*h*h+.45*h;c*=.75+.5*a.g;c=mix(c,vec3(.020,.016,.006),a.b*.80);c*=1.-.35*fu;
 float nl=max(dot(n,normalize(vec3(-.55,.62,.75))),0.),ca=smoothstep(-.35,1.05,dot(p/kC.w,normalize(vec2(.62,-.70))));     // light bent by the cornea gathers on the far side
 c*=.42+1.05*nl+1.15*ca*smoothstep(1.,.55,t);c+=vec3(1.,.72,.35)*pow(max(n.x*-.5+n.y*.6,0.),2.)*h*.22;
 c=mix(vec3(.035,.012,.004),c,smoothstep(.0,.045,t+.02*(a.g-.5)));                                                        // ruff
 float lim=smoothstep(.80,1.0,t);c=mix(c,vec3(.006,.020,.022),lim*lim*.96);
 // the white of the eye: warm, wet, with a few hair-fine vessels
 vec3 sv=mix(vec3(.90,.80,.69),vec3(.80,.60,.50),smoothstep(6.8,11.5,length(p*vec2(1.,.8))));
 float w1=p.y+.55*sin(p.x*.9+1.)+.22*sin(p.x*2.7+p.y)+.08*sin(p.x*7.1),v1=smoothstep(.055,.012,abs(fract(w1*.62)-.5))*smoothstep(.35,.75,sin(w1*2.1+p.x*.4+2.)*.5+.5),w2=p.y-.4*sin(p.x*1.3+2.)-.16*sin(p.x*4.1),v2=smoothstep(.035,.008,abs(fract(w2*.47+.3)-.5));
 sv=mix(sv,vec3(.70,.13,.08),(v1*.42+v2*.30)*smoothstep(7.2,9.8,abs(p.x)));sv+=.10*smoothstep(.5,0.,abs(length((p-vec2(sign(p.x)*8.1,.6))*vec2(.55,1.))-.2));
 c=mix(c,sv,smoothstep(.975,1.10,t));
 float up=lid(pw.x,kLU)-pw.y,lo=pw.y-lid(pw.x,kLL);c*=mix(vec3(.10,.035,.025),vec3(1.),smoothstep(-.2,2.1,up))*mix(vec3(.42,.22,.16),vec3(1.),smoothstep(-.1,1.1,lo));                        // warm shade under the lids
 c+=vec3(1.,.90,.76)*kRf*exp(-pow((lo-.30-.05*sin(pw.x*1.7))/.055,2.))*(.20+.45*smoothstep(-.2,.7,sin(pw.x*2.9+.6)+.4*sin(pw.x*7.3)))*smoothstep(.98,1.06,t);                             // tear film on the lower rim
 float pu=smoothstep(.02,-.02,r-kC.z);c=mix(c,vec3(.0012,.0016,.0014),pu);
 // sky and trees mirrored in the wet cornea
 float ph=(an-1.92)/1.02,v=(r-kC.z-.28)/2.25;float win=smoothstep(0.,.07,ph)*smoothstep(1.,.93,ph)*smoothstep(0.,.05,v)*smoothstep(1.,.80,v);float tr=.20+.10*sin(ph*9.+1.)+.05*sin(ph*31.)+.035*sin(ph*77.+2.);
 vec3 sky=mix(vec3(.95,.86,.66),vec3(.40,.66,.72),smoothstep(.1,1.,v));c+=kRf*win*sky*mix(.04,.62,smoothstep(tr,tr+.05,v));
 float p2=(an+.95)/.55,v3=(r-kC.w*.74)/.55;c+=kRf*vec3(.40,.55,.52)*.16*smoothstep(0.,.3,p2)*smoothstep(1.,.7,p2)*smoothstep(0.,.3,v3)*smoothstep(1.,.6,v3);
 // ignition: light runs out from the dot; the fibres are lit from behind, part, and become rays
 float d=length(pw-kIg.xy),al=1.;if(kIg.z>0.){float fr=smoothstep(kIg.z,kIg.z-.35,d);al=mix(1.,1.-pu,fr);float w=smoothstep(kIg.z+.5,kIg.z-1.5,d);vec3 au=mix(vec3(1.5,.92,.34),vec3(1.1,.42,.10),smoothstep(0.,1.,t))*(.10+1.7*h*h);c=mix(c,au*(1.-pu),w*kGo*(1.-.65*lim));c+=vec3(1.,.72,.30)*exp(-max(r-kC.z,0.)*1.5)*.9*w*(1.-pu);}
 if(kSh>0.)c*=mix(vec3(1.),vec3(.085,.165,.175),kSh*smoothstep(.6,3.3,pw.y+.10*abs(pw.x)));                                                       // the sky darkens from above, where the new words land
 if(kSk>0.){float f=kSk*2.7-.55*(1.-min(t,1.))+.40*smoothstep(.98,1.15,t);float m=smoothstep(f-.55,f+.25,h);float k=mix(1.,m,smoothstep(0.,.25,kSk));k*=1.-smoothstep(.55,1.,kSk);al*=k;}
 if(kCut>0.)al*=smoothstep(1.03,.985,t);
 gl_FragColor=vec4(c*al,al);}`,U,{pre:true,geo:new T.PlaneGeometry(60,40),ro:1});
export function eye(e,tI){
 const sc=new T.Scene(),U=irisU(tI),iris=irisM(U);sc.add(iris);
 // ---------------- two coral petals are the eyelids
 const lidM=s=>{const nx=90,ny=30,pos=[],uv=[],nr=[],ix=[];for(let j=0;j<=ny;j++)for(let i=0;i<=nx;i++){pos.push((i/nx*2-1)*12.2,j/ny,0);uv.push(i/nx,j/ny);nr.push(0,0,1);if(i<nx&&j<ny){const a=j*(nx+1)+i;s>0?ix.push(a,a+1,a+nx+1,a+1,a+nx+2,a+nx+1):ix.push(a,a+nx+1,a+1,a+1,a+nx+1,a+nx+2)}}
  const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(pos,3));g.setAttribute('uv',new T.Float32BufferAttribute(uv,2));g.setAttribute('normal',new T.Float32BufferAttribute(nr,3));g.setIndex(ix);
  const m=custom({side:T.DoubleSide,gloss:.12,uniforms:{kL:s>0?U.kLU:U.kLL,kLw:U.kLw},decl:`uniform vec2 kL;${LID}
vec3 LP(float x,float v){float y0=lid(x,kL),y=y0+${s.toFixed(1)}*(v*v*7.5+.06*sin(x*1.7+${s>0?'0.':'2.'})+.03*sin(x*4.3));float R=60.;float z=sqrt(R*R-x*x-y*y)-R+1.45+.60*(1.-exp(-v*9.))-.40*exp(-v*36.)+.16*sin(x*1.3+v*4.)*v;return vec3(x,y,z);}`,
   surf:`void surf(inout vec3 p,inout vec3 n,vec2 q){float x=p.x,v=p.y;vec3 a=LP(x,v),b=LP(x+.05,v)-LP(x-.05,v),c=LP(x,min(v+.01,1.))-LP(x,max(v-.01,0.));p=a;n=normalize(cross(b,c))*${s.toFixed(1)};vX=vec4(x,v,0.,0.);}`,
   albedo:`vec3 albedo(vec3 base,vec2 q,vec3 P,inout vec3 n,inout float gloss,inout float emi){float x=vX.x,v=vX.y;float k=x/(1.+1.9*v)*2.6+.25*sin(v*9.+x*.6);float ve=smoothstep(.70,1.,abs(fract(k)-.5)*2.),vf=smoothstep(.6,1.,abs(fract(k*3.+.4)-.5)*2.);vec3 c=mix(vec3(1.,.52,.36),vec3(.93,.20,.11),smoothstep(.0,.42,v));c=mix(c,vec3(.70,.07,.035),smoothstep(.4,1.,v));c*=1.-.25*ve*smoothstep(.02,.2,v)-.13*vf;c=mix(c,vec3(1.,.72,.56),smoothstep(.035,.0,v)*.6);gT=c*vec3(.9,.35,.22)*.8;emi=.05;return c*.85;}`});
  const q=mesh(g,m);sc.add(q);return q},lu=lidM(1),ll=lidM(-1);
 // lashes: the stamens of the flower
 const nl=96,la=new Yarn({n:nl,seg:14,silk:.5,uniforms:{kLU:U.kLU,kLL:U.kLL,kLw:U.kLw},decl:'uniform vec2 kLU,kLL;'+LID,path:`vec3 path(float u,vec4 A,vec4 B){vec2 k=A.y>0.?kLU:kLL;float x=A.x,y=lid(x,k),o=clamp((abs(k.x)-.8)/4.,0.,1.),z=1.62+sqrt(3600.-x*x-y*y)-60.;
 vec3 a=normalize(vec3(x*.05+B.x,-A.y*.75,1.)),b=vec3(x*.07+B.x*.6,A.y*mix(-.75,1.35,o),-.10);return vec3(x,y+A.y*.05,z)+A.z*(u*a*.8+u*u*b);}`,
  thick:'float thick(float u,vec4 A,vec4 B){return mix(1.1,.55,u)+1.7*smoothstep(.84,.90,u)*smoothstep(1.02,.96,u);}',tint:'vec3 tint(float u,float a,vec4 A,vec4 B,vec3 c,inout float emi){emi=.10;return mix(vec3(.80,.16,.03)*mix(.5,1.,u),vec3(1.,.56,.10)*(.7+.5*B.w),smoothstep(.80,.88,u));}'});
 for(let i=0;i<nl;i++){const s=i<60?1:-1,k=s>0?(i+.5)/60:(i-60+.5)/36;la.set(i,[(k*2-1)*11+.22*(rnd(i)-.5),s,(s>0?1.25:.85)*(.8+.4*rnd(i+50)),rnd(i+9)],[.30*(rnd(i+70)-.5),0,0,rnd(i+20)],C.sun,.034)}la.done();sc.add(la.mesh);
 // ---------------- type and the falling accent, on the 2D canvas
 const EM0=290,X0=960-text0(W1,EM0)/2,Y0=630;function text0(s,em){return layout(s,em).W}
 const res=(ch,tag,n=72)=>{const o=outline(ch,1000,{step:4}).find(c=>c.tag==tag);let x=0,y=0;for(const p of o){x+=p[0];y+=p[1]}x/=o.length;y/=o.length;const A=o.map(p=>[atan2(p[1]-y,p[0]-x),hypot(p[0]-x,p[1]-y)]).sort((a,b)=>a[0]-b[0]);const r=[];for(let i=0;i<n;i++){const a=-PI+(i+.5)/n*TAU;let k=A.findIndex(q=>q[0]>=a);if(k<0)k=0;const p=A[(k-1+A.length)%A.length],q=A[k];let da=q[0]-p[0];if(da<=0)da+=TAU;let f=a-p[0];if(f<0)f+=TAU;r.push(lerp(p[1],q[1],clamp(f/da))/1000)}return{x:x/1000,y:y/1000,r}};
 const aS=res('ắ','s'),aN=res('ặ','n'),bS=markAt('ắ','b',1),bN=markAt('ặ','b',1);
 // golden body: polar outline r[] around x,y (px), em px, stretched st along direction di
 const gold=(g,x,y,em,R,o={})=>{const sx=o.sx??1,sy=o.sy??1,rm=R.reduce((a,b)=>a+b,0)/R.length*em,gl=o.glow??1;if(gl>0){const q=g.createRadialGradient(x,y,rm*.5,x,y,rm*(3.8+(o.big||0)));q.addColorStop(0,`rgba(255,176,40,${.60*gl})`);q.addColorStop(.35,`rgba(255,160,40,${.18*gl})`);q.addColorStop(1,'rgba(255,150,30,0)');g.fillStyle=q;g.beginPath();g.arc(x,y,rm*(3.8+(o.big||0)),0,7);g.fill()}
  g.save();g.translate(x,y);g.scale(sx,sy);const q=g.createRadialGradient(-rm*.2,-rm*.25,0,0,0,rm*1.5);const dp=o.deep||0;q.addColorStop(0,css('#FFF6D0','#FFE27A',dp));q.addColorStop(.35,css('#FFD45E','#F9A01C',dp));q.addColorStop(.75,css('#F8A41F','#DF5F0C',dp));q.addColorStop(1,css('#CF6408','#A02E08',dp));g.fillStyle=o.fill||q;g.beginPath();R.forEach((r,i)=>{const a=-PI+(i+.5)/R.length*TAU;i?g.lineTo(cos(a)*r*em,sin(a)*r*em):g.moveTo(cos(a)*r*em,sin(a)*r*em)});g.closePath();g.fill();g.restore()};
 const T0=22,T1=22.5,FL=(b)=>clamp((b-T0)/(T1-T0));
 function state(b){                                                       // where the word is
  const m=E.io3(ph(b,22.82,23)),k=m+(b>23?.012*pop(b-23,18,7):0);return{x:lerp(X0,925-text0(W2,300),k),y:lerp(Y0,330,k),em:lerp(EM0,300,k)}}
 const sun=b=>({x:960,y:kf(b,[[22.5,540],[22.80,540],[23,672,E.io3],[24.7,600,E.ioS]]),r:kf(b,[[22.5,345],[22.80,345],[23,238,E.io3],[24.7,110,E.ioS]])});
 function words(b,e){const g=e.g,s=state(b),L=layout(W2,s.em),a=L[1],ink=(c,h)=>{ // ink() draws the coral parts
   const land=pop(b-T1,24,7);g.fillStyle=c;g.beginPath();
   for(const l of L){const dy=(l.i==1?1:.45)*9*land*(b>=T1?1:0);trace(g,l.c,s.x+l.x,s.y+dy,L.sx,L.s,.5,1,t=>{if(!t)return true;if(t=='n')return b>=23.35?true:false;if(t=='b'){const f=E.o3(ph(b,T0,T0+.12)),up=1-FL(b);return{dx:(bS.x-bN.x)*s.em*(b<T1?1-0*f:0)*up,dy:(bS.y-bN.y)*s.em*up-6*pop(b-T0,20,6)}}return true})}g.fill()};
  if(b<22.5){const x0=e.proj(-13,0,0)[0];g.save();g.beginPath();const U1=U.kLU.value,U2=U.kLL.value,lid=(x,k)=>k.x*pow(max(1-x*x*U.kLw.value,0),k.y);for(let i=0;i<=40;i++){const x=-12+24*i/40,q=e.proj(x,lid(x,U1)-.05,1.3);i?g.lineTo(q[0],q[1]):g.moveTo(q[0],q[1])}for(let i=40;i>=0;i--){const x=-12+24*i/40,q=e.proj(x,lid(x,U2)+.05,1.3);g.lineTo(q[0],q[1])}g.closePath();g.clip()}
  const nI=E.o3(ph(b,20.0,20.14));
  if(b<20.3){g.save();g.translate(960,540);const z=exp(-.174*exp(-(b-20)*26));g.scale(z,z);g.translate(-960,-540)}
  ink(C.body);
  if(b>T1){const q=sun(b),R=U.kIg.value.z*100,dx=dot0.x,dy=dot0.y;g.save();g.beginPath();g.arc(q.x,q.y,q.r+1,0,7);g.clip();g.beginPath();g.arc(dx,dy,max(R-20,0),0,7);g.clip();ink(C.bodyD);g.restore()}
  if(b<20.3)g.restore();
  // the accent
  const ax=s.x+a.x+aS.x*s.em,ay=s.y+(aS.y-.062)*s.em,nx=s.x+a.x+aN.x*s.em,ny=s.y+aN.y*s.em,f=FL(b);
  const K0=1.32,wob=b<T0?sin((b-21.6)*26)*.10*E.i2(ph(b,21.62,21.98)):0,lift=b<T0?-10*E.ioS(ph(b,21.8,21.97)):0,tw=1+.10*heart(b)+.06*sin(b*2.1);
  if(b<T0){g.save();g.translate(ax,ay+lift);g.rotate(wob);g.translate(-ax,-ay-lift);gold(g,ax,ay+lift,s.em*K0,aS.r,{glow:.60*tw,sy:1+.10*E.ioS(ph(b,21.8,21.97))});g.restore()}
  else if(b<T1){const y=lerp(ay-10,ny,f*f),m=sm(0,.55,f),R=aS.r.map((r,i)=>lerp(r,aN.r[i],m)),v=f;{const q=g.createRadialGradient(lerp(ax,nx,sm(0,.8,f)),y,0,lerp(ax,nx,sm(0,.8,f)),y,s.em*.19);q.addColorStop(0,'rgba(20,3,0,.75)');q.addColorStop(.45,'rgba(20,3,0,.5)');q.addColorStop(1,'rgba(20,3,0,0)');g.fillStyle=q;g.beginPath();g.arc(lerp(ax,nx,sm(0,.8,f)),y,s.em*.19,0,7);g.fill()}
   gold(g,lerp(ax,nx,sm(0,.8,f)),y,s.em*lerp(K0,1,sm(.3,1,f)),R,{glow:.8,sx:1-.24*v*(f<.97?1:.5),sy:1+.62*v})}
  else if(b<23.35){const t=b-T1,sq=.42*exp(-t*9)*cos(t*30);gold(g,nx,ny+9*pop(t,24,7)*0,s.em,aN.r,{glow:max(0,1.2*exp(-t*3.2)),big:5*exp(-t*5),sx:1+sq,sy:1-sq*.9,deep:ph(t,.03,.10)*(1-ph(t,.44,.58)),fill:t>.58?css('#F8A41F',C.body,ph(t,.58,.84)):null})}
  if(b<22.5)g.restore();
  // trời
  if(b>22.86){const t=b-23,f=ph(b,22.86,23),q=E.i3(f),dx=t<0?(1-q)*1250:16*pop(t,20,7);text(g,W3,985+dx,330,300,{fill:C.nat,sel:(i,m)=>{if(!m)return true;const tt=t-(i==2?.07:.12);if(tt<-.14)return false;const k=ph(tt,-.14,0);return{dy:tt<0?-420*(1-k*k):-34*exp(-tt*9)*abs(sin(tt*19)),r:tt<0?(1-k)*(i==2?-1.2:1):0}}})}}
 let dot0={x:960,y:690};{const s={x:X0,y:Y0,em:EM0},a=layout(W2,EM0)[1];dot0={x:s.x+a.x+aN.x*EM0,y:s.y+aN.y*EM0}}
 const LA=b=>kf(b,[[23.1,0],[24,.60,E.ioS],[24.55,.93,E.ioS],[24.86,1,E.ioS]]);      // the hills rise and arrive on the chords
 {const a=layout(W2,EM0)[1];ACC.x=X0+a.x+aS.x*EM0;ACC.y=Y0+(aS.y-.062)*EM0}
 function setLight(e){Object.assign(e.light,{key:2.2,sky:.8,amb:.16,keyC:'#ffe9cc',skyC:'#d4e8e4',bg:'#0A2B30',soft:.12,F:{x:0,y:0,z:0,r:12,d:40}});e.light.dir=[-.5,.75,.8];Object.assign(e.post,{bloom:.22,th:.9})}
 function drawA(b,e){const h=heart(b),S=exp(-.174*exp(-(b-20)*26));setLight(e);
  U.kC.value.set(0,0,RP*(1-.075*h+.012*sin(b*3)),RI);U.kIg.value.z=-1;U.kGo.value=U.kSk.value=0;U.kRf.value=1;
  // 20.0 the petals round the heart of the flower are the lids: they open sideways; 20.96 / 21.17 the blink
  const cl=b<21.08?E.i2(ph(b,20.93,21.03)):1-hit(b-21.13,.06,10,6),o=1-cl,q=hit(b-20,.10,9,5);U.kLw.value=1/lerp(40,lerp(40,150,q),1);
  U.kLU.value.set(lerp(-.7,lerp(6.6,6.05,q)+.10*sin(b*1.7),o),lerp(1,.75,o));U.kLL.value.set(lerp(-.85,lerp(-6.8,-6.25,q),o),lerp(1,.8,o));lu.visible=ll.visible=la.mesh.visible=true;U.kRo.value=.10*E.o3(ph(b,20,20.6));
  cam(e,{S:S*(1+.02*ph(b,20,22.5)),x:0,y:0,az:.035*sin((b-20)*1.1),el:.02*sin((b-20)*.9+1),roll:lerp(-.14,0,E.o3(ph(b,20,20.5))),ap:.55});return 1}
 function drawB(b,e){setLight(e);const t=b-T1,q=sun(b);cam(e,{S:1});
  U.kC.value.set(0,(540-q.y)/100,q.r/100,kf(b,[[22.5,RI],[22.80,RI*.985],[23,RI*.93,E.io3],[24.5,46,E.i3]]));U.kIg.value.set((dot0.x-960)/100,(540-dot0.y)/100,15*E.o3(ph(b,T1,22.90))+.02);U.kGo.value=E.ioS(ph(b,22.52,23));U.kSk.value=ph(b,22.97,24.2);U.kSh.value=.85*E.ioS(ph(b,22.80,23.0));U.kLw.value=1/150;U.kRf.value=1-ph(b,22.55,22.8);
  const o=E.i2(ph(b,22.6,23.3));U.kLU.value.set(6.05+.10*sin(b*1.7)+9*o,.75);U.kLL.value.set(-6.25-9*o,.8);lu.visible=ll.visible=la.mesh.visible=o<1;iris.visible=b<24.25;
  dawn(e.ug,{x:q.x,y:q.y,r:q.r,hor:lerp(760,600,E.ioS(ph(b,23,24.7))),land:LA(b)});
  const f=ph(b,24.3,24.9);Object.assign(e.post,{bloom:.22*(1-f),th:.9});if(f>=1)Object.assign(e.post,{bloom:0,th:.85});return 1}
 return[{b0:20,b1:22.5,N:16,scene:sc,draw:drawA,overlay:words,ov:'sub'},{b0:22.5,b1:25,N:16,scene:sc,draw:drawB,overlay:words,ov:'sub',under:true}]}
