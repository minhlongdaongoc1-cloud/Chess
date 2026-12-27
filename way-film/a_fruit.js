// A2 (beats 3.8-7): the drop lands on the crown of a pomegranate; lub: it is a heart; lub: the skin tears, rubies inside; we dive in.
import {T,C,custom,mesh,lin,clamp,lerp,ph,E,rnd,noise1,spring,Yarn,Inst,paintTex} from './engine.js';
import {NZ,grow,rng,Drop,GrowYarn,leafGeo,leafMat} from './kit.js';
import {sin,cos,tan,PI,TAU,abs,min,max,pow,exp,sqrt,floor,hypot,ss,key,slam,bounce,v3,BUMP,bake,wordMat,word,atPx,bez,stick} from './a_lib.js';
import {backdrop} from './a_leaf.js';
import {heart} from './cues.js';
// ---------------------------------------------------------------- tiny vector + sdf kit
const nz=v=>{const l=hypot(...v)||1;return[v[0]/l,v[1]/l,v[2]/l]},crs=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],dt=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2],sub=(a,b)=>[a[0]-b[0],a[1]-b[1],a[2]-b[2]],mad=(a,b,k)=>[a[0]+b[0]*k,a[1]+b[1]*k,a[2]+b[2]*k];
const ell=(c,ax,ry,rx,rz,zh=[0,0,1])=>{const Y=nz(ax),X=nz(crs(Y,zh)),Z=crs(X,Y);return p=>{const d=sub(p,c),x=dt(d,X)/rx,y=dt(d,Y)/ry,z=dt(d,Z)/rz,k0=hypot(x,y,z),k1=hypot(x/rx,y/ry,z/rz);return k1<1e-9?-min(rx,ry,rz):k0*(k0-1)/k1}};
const cap=(a,b,r0,r1)=>{const ab=sub(b,a),l=dt(ab,ab);return p=>{const t=clamp(dt(sub(p,a),ab)/l);return hypot(...sub(p,mad(a,ab,t)))-lerp(r0,r1,t)}};
const smin=(a,b,k)=>{const h=max(k-abs(a-b),0)/k;return min(a,b)-h*h*k/4};
const cr=(P,t)=>{const n=P.length-1,x=clamp(t)*n,i=min(floor(x),n-1),f=x-i,a=P[max(i-1,0)],b=P[i],c=P[i+1],d=P[min(i+2,n)];return b.map((_,k)=>.5*(2*b[k]+(c[k]-a[k])*f+(2*a[k]-5*b[k]+4*c[k]-d[k])*f*f+(3*b[k]-a[k]-3*c[k]+d[k])*f*f*f))};
// ---------------------------------------------------------------- the heart (viewer's left = right side of the heart). vessels: [path, r0, r1, sepal angle]
const VES=[
 {P:[[-.02,.30,.02],[-.06,.78,.10],[-.10,1.16,.09],[.05,1.47,-.02],[.34,1.50,-.18],[.55,1.22,-.36],[.58,.80,-.46]],r:[.22,.215,.21,.20,.185,.17,.16],a:1.35},   // aorta + arch
 {P:[[.12,.28,.40],[.20,.66,.40],[.27,.96,.30],[.46,1.13,.12],[.74,1.17,-.02],[1.02,1.13,-.12]],r:[.215,.205,.19,.165,.145,.135],a:.30},                        // pulmonary trunk -> left branch
 {P:[[-.56,.22,.02],[-.55,.66,.03],[-.52,1.06,.02],[-.47,1.42,.0],[-.44,1.74,-.02]],r:[.17,.155,.145,.14,.145],a:2.65},                                           // superior vena cava
 {P:[[-.06,1.30,.05],[-.12,1.52,.06],[-.20,1.74,.07],[-.30,1.98,.08]],r:[.10,.088,.082,.086],a:3.6},                                                              // three branches of the arch
 {P:[[.08,1.38,-.02],[.09,1.60,-.02],[.10,1.82,-.02],[.09,2.06,-.02]],r:[.09,.072,.067,.071],a:4.7},
 {P:[[.28,1.42,-.12],[.34,1.62,-.12],[.42,1.80,-.12],[.52,1.98,-.12]],r:[.09,.076,.070,.075],a:5.7}];
const VEX=[{P:[[-.30,.62,-.22],[-.62,.86,-.22],[-.92,.94,-.22],[-1.16,.96,-.24]],r:[.13,.12,.105,.11]},{P:[[.30,.50,-.30],[.66,.60,-.30],[.92,.66,-.34],[1.12,.74,-.36]],r:[.11,.10,.09,.095]},{P:[[-.50,-.05,-.18],[-.56,-.42,-.18],[-.58,-.74,-.16],[-.58,-1.02,-.14]],r:[.16,.145,.135,.14]}];
const BODY=[[ell([.27,-.36,.0],[.42,-1.27,.26],.80,.53,.52),0],[ell([-.10,-.20,.20],[.62,-1.0,.10],.70,.46,.44),.10],[cap([-.06,.02,.36],[.14,.46,.40],.30,.23),.12],[ell([-.60,.22,-.02],[-.1,1,0],.46,.35,.38),.07],[ell([.08,.36,-.36],[1,.15,0],.52,.34,.32),.12],[ell([-.33,.50,.30],[1,.35,.25],.27,.15,.15),.05],[ell([.55,.42,.16],[.5,.9,.2],.23,.15,.17),.05]];
const GR=[[[.30,.42,.60],[.33,.10,.66],[.37,-.25,.64],[.42,-.62,.54],[.47,-.92,.36]],[[-.10,.44,.60],[-.28,.20,.62],[-.42,-.05,.56],[-.52,-.32,.40],[-.52,-.55,.18]]];
const segd=(p,L)=>{let m=9;for(let i=0;i<L.length-1;i++){const a=L[i],ab=sub(L[i+1],a),t=clamp(dt(sub(p,a),ab)/dt(ab,ab));m=min(m,hypot(...sub(p,mad(a,ab,t))))}return m};
const bodyD=p=>{let d=BODY[0][0](p);for(let i=1;i<BODY.length;i++)d=smin(d,BODY[i][0](p),BODY[i][1]+.02);for(const g of GR)d+=.040*exp(-(segd(p,g)**2)/.0052);return d};
const vs=v=>{const n=(v.P.length-1)*3,C=[];for(let i=0;i<n;i++)C.push(cap(cr(v.P,i/n),cr(v.P,(i+1)/n),cr(v.r.map(x=>[x]),i/n)[0],cr(v.r.map(x=>[x]),(i+1)/n)[0]));const lo=[9,9,9],hi=[-9,-9,-9];v.P.forEach(p=>p.forEach((x,k)=>{lo[k]=min(lo[k],x-.3);hi[k]=max(hi[k],x+.3)}));return p=>{const q=max(lo[0]-p[0],p[0]-hi[0],lo[1]-p[1],p[1]-hi[1],lo[2]-p[2],p[2]-hi[2]);if(q>.25)return q;let d=9;for(const c of C)d=min(d,c(p));return d}};
const VD=[...VES,...VEX].map(vs);
const heartD=p=>{let d=bodyD(p);for(const v of VD)d=smin(d,v(p),.11);return d};
const grad=(f,p,e=.004)=>nz([f([p[0]+e,p[1],p[2]])-f([p[0]-e,p[1],p[2]]),f([p[0],p[1]+e,p[2]])-f([p[0],p[1]-e,p[2]]),f([p[0],p[1],p[2]+e])-f([p[0],p[1],p[2]-e])]);
const snap=(p,n=4,f=heartD)=>{for(let i=0;i<n;i++){const d=f(p);if(abs(d)<.002)break;p=mad(p,grad(f,p),-d)}return p};
// ---------------------------------------------------------------- pomegranate profile [radius,height], t 0 (inside the crown) .. 1 (bottom)
const PR=[[0,.90],[.16,.90],[.26,.95],[.305,1.06],[.325,1.19],[.352,1.185],[.352,1.07],[.40,.985],[.56,.90],[.78,.70],[.95,.40],[1.03,.02],[1.0,-.34],[.86,-.67],[.62,-.89],[.32,-1.0],[0,-1.03]];
const NU=132,NV=104,SEAM=1.28; // seam faces the camera
const pomP=(e,t)=>{const a=SEAM+e*TAU,q=cr(PR,t),y=q[1],w=ss(1.0,.5,y)*ss(-1.05,-.3,y),r=q[0]*(1+w*(.022*cos(6*a+.4)+.012*cos(3*a+1)+.008*sin(11*a)))+(y>1.0?.012*sin(6*a)*ss(1,1.15,y):0);return[r*cos(a),y+.02*sin(a*2)*w,r*sin(a)]};
const gridN=(P,W,H,wrap)=>{const N=[];const at=(i,j)=>P[clamp(j,0,H-1)*W+(wrap?(i+(W-1))%(W-1):clamp(i,0,W-1))];for(let j=0;j<H;j++)for(let i=0;i<W;i++){const x=sub(at(i+1,j),at(i-1,j)),y=sub(at(i,j+1),at(i,j-1));N.push(nz(crs(x,y)))}return N};
const BC=[.02,-.16,.02];
function bodyGeo(){const A=[],B=[],W=NU+1,H=NV+1,E0=[],F=[];const tt=j=>{const x=j/NV;return x<.34?x/.34*.44:.44+(x-.34)/.66*.56};
 for(let j=0;j<=NV;j++)for(let i=0;i<=NU;i++){const t=tt(j),e=i/NU,a=pomP(e,t);A.push(a);const th=PI*pow(t,.80),az=SEAM+e*TAU+.35*(1-t)-.1,d=nz([sin(th)*cos(az)+.18*(1-cos(th))*.5,cos(th),sin(th)*sin(az)]);let lo=0,hi=2.0;for(let k=0;k<22;k++){const m=(lo+hi)/2;bodyD(mad(BC,d,m))<0?lo=m:hi=m}let p=mad(BC,d,lo);p=snap(p,4);B.push(p);E0.push(e);F.push(t)}
 const nA=gridN(A,W,H,1),nB=B.map(p=>grad(heartD,p));for(let i=0;i<nA.length;i++){if(dt(nA[i],sub(A[i],[0,A[i][1]>.9?A[i][1]-1:0,0]))<0&&F[i]>.32)nA[i]=nA[i].map(x=>-x)}
 // orientation of the first ring (inside of the crown): the grid normal is consistent, flip all if the belly points inwards
 const k=(NV*.7|0)*W+5;if(dt(nA[k],A[k])<0)nA.forEach((n,i)=>nA[i]=n.map(x=>-x));
 const pos=[],n1=[],p2=[],n2=[],uv=[],ex=[],ix=[];const push=(i,o,layer,nn)=>{const a=mad(A[i],nA[i],-o),b=mad(B[i],nB[i],-o);pos.push(...a);p2.push(...b);n1.push(...(nn||nA[i].map(x=>layer==1?-x:x)));n2.push(...(nn||nB[i].map(x=>layer==1?-x:x)));uv.push(E0[i],F[i]);let f=0;for(const g of GR)f=max(f,exp(-((segd(B[i],g)/.16)**2)));f=max(f,.9*ss(.30,.62,B[i][1])*ss(-.5,.2,B[i][2])*(B[i][1]<.8?1:0));ex.push(layer,f)};
 for(const[o,l]of[[0,0],[.075,1]]){const b0=pos.length/3;for(let i=0;i<A.length;i++)push(i,o,l);for(let j=0;j<NV;j++)for(let i=0;i<NU;i++){const k=b0+j*W+i;l?ix.push(k,k+W,k+1,k+1,k+W,k+W+1):ix.push(k,k+1,k+W,k+1,k+W+1,k+W)}}
 for(const i of[0,NU]){const b0=pos.length/3,s=i?1:-1;for(let j=0;j<=NV;j++){const k=j*W+i,a=SEAM,nn=[s*sin(a),0,-s*cos(a)];push(k,0,2,nn);push(k,.075,2,nn);if(j<NV){const q=b0+j*2;ix.push(q,q+1,q+2,q+1,q+3,q+2)}}}
 return mkGeo(pos,n1,p2,n2,uv,ex,ix)}
const mkGeo=(pos,n1,p2,n2,uv,ex,ix)=>{const g=new T.BufferGeometry(),f=(n,a,k)=>g.setAttribute(n,new T.Float32BufferAttribute(a,k));f('position',pos,3);f('normal',n1,3);f('aP',p2,3);f('aN',n2,3);f('uv',uv,2);f('aE',ex,2);g.setIndex(ix);return g};
// sepals <-> great vessels
function vesselGeo(){const pos=[],n1=[],p2=[],n2=[],uv=[],ex=[],ix=[],SA=30,AR=22;[...VES,...VEX].forEach((v,q)=>{const b0=pos.length/3,al=v.a,out=al==null?[0,0,0]:[cos(al),0,sin(al)],tg=al==null?[0,0,0]:[-sin(al),0,cos(al)];
  for(let j=0;j<=SA;j++){const s=j/SA,c=cr(v.P,s),d=nz(sub(cr(v.P,min(s+.02,1)),cr(v.P,max(s-.02,0)))),rf=abs(d[2])>.8?[0,1,0]:[0,0,1],X=nz(crs(d,rf)),Y=crs(X,d),R=cr(v.r.map(x=>[x]),s)[0]*(1+.10*ss(.93,1,s));
   for(let i=0;i<=AR;i++){const a=i/AR*TAU,dir=mad(X.map(x=>x*sin(a)),Y,cos(a)),b1=PI-a;let p=mad(c,dir,R),n=dir;if(s<.72){p=snap(p,3);n=grad(heartD,p)}p2.push(...p);n2.push(...n);
    if(al==null){const q0=[v.P[0][0]*.55,.1,v.P[0][2]*.4];pos.push(...mad(q0,dir,.01));n1.push(...dir)}else{const w=.172*pow(1-pow(s,1.7),.8)+.003,th=.034*(1-.6*s),cu=.06*s+.40*s*s,up=.56*s-.10*s*s,bend=.10*sin(b1)*sin(b1)*(1-s),cc=[out[0]*(.315+cu-bend*.35),1.13+up-.02,out[2]*(.315+cu-bend*.35)],nd=nz([out[0]*(1-.55*s),-(.25+1.1*s),out[2]*(1-.55*s)]),p1=mad(mad(cc,tg,w*sin(b1)),nd,th*cos(b1));pos.push(...p1);n1.push(...nz(mad(tg.map(x=>x*sin(b1)/w),nd,cos(b1)/th)))}
    uv.push(i/AR,s);ex.push(3,al==null?q+1:q);if(i<AR&&j<SA){const k=b0+j*(AR+1)+i;ix.push(k,k+1,k+AR+1,k+1,k+AR+2,k+AR+1)}}}});return mkGeo(pos,n1,p2,n2,uv,ex,ix)}
// ---------------------------------------------------------------- shared deformation: beat (twist + squeeze), tear
export const BEATG=`uniform float uM,uBt,uGap,uV2;
vec3 beat(vec3 p,float k){vec3 a=vec3(-.02,.34,.0),x=normalize(vec3(.50,-1.30,.24));vec3 d=p-a;float h=dot(d,x)/1.40;vec3 r=d-x*dot(d,x);float w=smoothstep(-.12,.35,h),at=smoothstep(.05,-.25,h)*smoothstep(1.35,.6,p.y);float s=1.-.155*k*w+.075*k*at,g=.30*k*w*h;vec3 y=normalize(cross(x,vec3(0.,0.,1.))),z=cross(x,y);float c=cos(g),n=sin(g);float u=dot(r,y),v=dot(r,z);r=y*(u*c-v*n)+z*(u*n+v*c);return a+x*dot(d,x)*(1.-.055*k*w)+r*s;}
`;
const SURF=`attribute vec3 aP,aN;attribute vec2 aE;`+BEATG+`float jn(float x){float i=floor(x),f=x-i;f=f*f*(3.-2.*f);return mix(fract(sin(i*91.7)*4375.5),fract(sin((i+1.)*91.7)*4375.5),f);}
void surf(inout vec3 p,inout vec3 n,vec2 q){float m=aE.x>2.5?uV2:uM;vec3 b=beat(aP,uBt);if(aE.x>2.5&&aE.y>5.5){b=mix(p,b,clamp(m,0.,1.));}vec3 a=p*(1.+uBt*.02);
 p=mix(a,b,m);n=normalize(mix(n,aN,clamp(m,0.,1.)));
 if(aE.x<2.5&&uGap>0.){float s=q.x<.5?q.x:q.x-1.,sg=q.x<.5?1.:-1.,as=abs(s);float env=pow(sin(3.1415927*clamp((q.y-.36)/.60,0.,1.)),.75);float j=1.+.34*(jn(q.y*10.+sg*13.)-.5)+.10*(jn(q.y*27.+sg*5.)-.5);float g=uGap*env*j*exp(-as*6.5)*sg;float c=cos(g),t=sin(g);vec3 d=p-vec3(.1,0.,0.);d=vec3(d.x*c-d.z*t,d.y,d.x*t+d.z*c);float lip=uGap*env*exp(-as*17.);p=d+vec3(.1,0.,0.)+normalize(vec3(d.x,0.,d.z)+1e-5)*lip*.20;n=normalize(vec3(n.x*c-n.z*t,n.y,n.x*t+n.z*c)+vec3(sg*.8*lip*sin(1.28)*-1.,0.,0.));}
 vX=vec4(q.x,q.y,aE.x,aE.y);}`;
const skinTex=eng=>bake(eng,2048,1024,`void main(){float t=1.-u.y,a=1.28+u.x*6.2831853,th=3.1415927*pow(t,.85);vec3 d=vec3(sin(th)*cos(a),cos(th),sin(th)*sin(a));
 float n=fbm(d*2.2+3.),n2=fbm(d*vec3(9.,2.2,9.)+1.),n3=fbm(d*24.);float st=fbm(vec3(d.x*16.,d.y*1.6,d.z*16.));
 vec3 red=vec3(.42,.020,.018),dk=vec3(.20,.008,.014),gold=vec3(.80,.33,.045),pk=vec3(.62,.07,.045);
 vec3 c=mix(red,dk,smoothstep(.45,.75,n2));c=mix(c,pk,smoothstep(.50,.80,st)*.55);c=mix(c,gold,smoothstep(.52,.80,n+.25*smoothstep(.55,1.,t)+.16*smoothstep(.40,.30,t)-.05)*.85*(.55+.45*st));
 vec3 q=d*34.;vec3 i=floor(q);float sp=0.;for(int k=0;k<8;k++){vec3 g=i+vec3(mod(float(k),2.),mod(floor(float(k)/2.),2.),floor(float(k)/4.));vec3 o=vec3(h31(g),h31(g+7.),h31(g+13.))-.5;float r=h31(g+21.);sp=max(sp,smoothstep(.30*r*r+.10,.02,length(q-g-o*.8)));}
 c=mix(c,vec3(.52,.27,.10),sp*.75);float ck=abs(fbm(d*7.+9.)-.5);float crk=smoothstep(.020,.0,ck)*smoothstep(.45,.65,fbm(d*3.+20.));c=mix(c,vec3(.24,.11,.045),crk*.8);
 float h=.5+.22*(n3-.5)+.16*(n-.5)-.25*crk+.10*sp;gl_FragColor=vec4(sqrt(clamp(c,0.,1.)),h);}`,{},{wrapS:1,aniso:4});
const RIM=`uniform vec3 uRd,uRc;vec3 rimL(vec3 n,vec3 V){return uRc*pow(1.-max(dot(n,V),0.),3.)*smoothstep(-.1,.6,dot(n,uRd));}`;
const SKIN=RIM+`uniform sampler2D tS;uniform float uM,uGf,uGk,uLi,uBlu,uRim;uniform vec3 uLp;
vec3 albedo(vec3 base,vec2 q,vec3 P,vec3 n,inout float gloss,inout float emi){vec3 V=normalize(cameraPosition-P);float m=clamp(uM,0.,1.),ly=vX.z;float gl=.55;vec3 c;float h=0.;
 float d=length(P-uLp),L=uLi/(.10+d*d);
 if(ly<.5){vec4 k=texture2D(tS,vec2(vX.x,1.-vX.y));c=k.rgb*k.rgb;h=(k.a-.5)*.045;
  float fb=sin(vX.x*210.+vX.y*46.+k.a*16.)*.5+.5;vec3 mus=mix(vec3(.30,.018,.016),vec3(.55,.060,.036),.35*fb+.65*k.a);mus=mix(mus,c,.38);vec3 fat=vec3(.86,.47,.13)*(.65+.6*k.a);float f=smoothstep(.40,.95,vX.w+.35*(k.a-.5));mus=mix(mus,fat,f*.78);h=mix(h,(k.a-.5)*.03+.004*fb*(1.-f)+.010*f,m);c=mix(c,mus,m);gl=mix(.62,.80,m);
  float up=smoothstep(.36,.27,vX.y);c=mix(c,vec3(.50,.17,.035),up*.75*(1.-m));}
 else if(ly<2.5){float k=vn(P*38.);c=mix(vec3(.72,.40,.13),vec3(.90,.66,.32),k);h=.006*k;gl=.05;}
 else{float s=vX.y;float sep=vX.w;vec4 k=texture2D(tS,vec2(vX.x*.4+sep*.17,.25+s*.42));vec3 a=mix(k.rgb*k.rgb,vec3(.70,.30,.05),.30+.55*s);a=mix(a,vec3(.30,.13,.04),smoothstep(.86,1.,s)*.8);
  vec3 art=vec3(.66,.105,.050),ven=vec3(.24,.095,.155),pul=vec3(.44,.085,.110);vec3 v=(sep==2.||sep>5.5)?mix(ven,art,.25):(sep==1.?pul:art);v*=.72+.6*k.a;v=mix(v,vec3(.80,.42,.16),smoothstep(.62,.9,k.a+.35*(1.-s)-.1)*.5);c=mix(a,v,m);float fl_=vX.x*6.2832;h=mix((k.a-.5)*.03,.0022*sin(fl_*17.+k.a*5.+s*3.)+.0013*sin(fl_*41.+s*5.)+(k.a-.5)*.010,m);v*=1.+.10*sin(fl_*17.+k.a*5.+s*3.)+.06*sin(fl_*41.+s*5.);c=mix(a,v,m);gl=mix(.35,.75,m);if(!gl_FrontFacing){c*=mix(.8,.16,m);gl=.1;}}
 vec3 nb=bumpN(P,n,h);
 vec2 an_=vec2(cos(vX.x*6.2832),sin(vX.x*6.2832));float fr=1.15*(vn(vec3(an_*2.3,1.))-.62)+.85*(vn(vec3(an_*7.,4.))-.5)+.45*(vn(vec3(an_*19.,9.))-.5);float tt=ly>2.5?.30-.34*vX.y:vX.y;float g=ly<.5||ly>2.5?smoothstep(0.,.030,uGf*(1.+fr)-tt)*uGk:0.;float gb=smoothstep(.05,.0,abs(uGf*(1.+fr)-tt-.02))*uGk;
 c=mix(c,mix(c*vec3(1.6,1.25,.6)+vec3(.20,.085,.006),vec3(.95,.50,.055),gb*.8),g*.80);gl=mix(gl,1.,g);
 gT=ly>.5&&ly<2.5?vec3(.25,.10,.03):vec3(0.);
 vec3 r=shade(P,nb,V,c,gl);r+=rimL(nb,V)*(.6+.4*gl)*(ly>.5&&ly<2.5?.10:1.)*uRim;
 r+=vec3(1.,.55,.12)*(g*.16+gb*.55)*c.r;
 r+=c*vec3(1.,.42,.12)*L*(ly<.5?.10+.55*pow(1.-max(dot(n,V),0.),2.):ly<2.5?1.5*max(dot(nb,normalize(uLp-P)),0.)+.35:.12);
 emi=1.;return r;}`;
const AX=nz([.50,-1.30,.24]);export const beatJ=(p,k)=>{const a=[-.02,.34,0],d=sub(p,a),q=dt(d,AX),h=q/1.40,r=mad(d,AX,-q),w=ss(-.12,.35,h),s=1-.155*k*w,g=.30*k*w*h,y=nz(crs(AX,[0,0,1])),z=crs(AX,y),c=cos(g),n=sin(g),u=dt(r,y),v=dt(r,z);return mad(mad(mad(a,AX,q*(1-.055*k*w)),y,(u*c-v*n)*s),z,(u*n+v*c)*s)};
// ---------------------------------------------------------------- arils <-> blood cells: one geometry, two shapes
export function cellGeo(nu=26,nv=16){const g=new T.SphereGeometry(1,nu,nv),p=g.attributes.position,n=p.count,b=new Float32Array(n*3),bn=new Float32Array(n*3),q=[],qn=[];const A=(x,y,z)=>{const f=1+.05*cos(5*Math.atan2(z,x))*(1-y*y),t=y>0?1-.30*y*y:1-.05*y*y;return[x*f*t*.86,y*1.22,z*f*t*.80]};const R=(x,y,z)=>{const r=min(hypot(x,z),1),h=.5*sqrt(max(1-r*r,0))*(.38+1.95*r*r-1.20*r**4);return[x*1.06,(y<0?-1:1)*h*.95,z*1.06]};
 const nr=(f,x,y,z)=>{const e=.02,u=nz(abs(y)<.9?crs([x,y,z],[0,1,0]):crs([x,y,z],[1,0,0])),w=crs([x,y,z],u),a=f(...nz(mad([x,y,z],u,e))),a2=f(...nz(mad([x,y,z],u,-e))),c=f(...nz(mad([x,y,z],w,e))),c2=f(...nz(mad([x,y,z],w,-e)));let m=nz(crs(sub(a,a2),sub(c,c2)));return dt(m,[x,y,z])<0?m.map(k=>-k):m};
 for(let i=0;i<n;i++){const v=nz([p.getX(i),p.getY(i),p.getZ(i)]);q.push(...A(...v));qn.push(...nr(A,...v));b.set(R(...v),i*3);bn.set(nr(R,...v),i*3)}g.setAttribute('position',new T.Float32BufferAttribute(q,3));g.setAttribute('normal',new T.Float32BufferAttribute(qn,3));g.setAttribute('aP',new T.BufferAttribute(b,3));g.setAttribute('aN',new T.BufferAttribute(bn,3));return g}
export const cellMat=(U,lite)=>custom({gloss:.9,col:'#ffffff',uniforms:(U.uSp??={value:0},U),vdecl:'attribute vec3 aP,aN;uniform float uFl;',decl:'uniform vec3 uLp,uAc;uniform float uLi,uAw,uSp;',surf:'void surf(inout vec3 p,inout vec3 n,vec2 q){p=mix(p,aP,uFl);n=normalize(mix(n,aN,uFl));vX=vec4(p,uFl);}',
 albedo:`vec3 albedo(vec3 base,vec2 q,vec3 P,vec3 n,inout float gloss,inout float emi){vec3 V=normalize(cameraPosition-P);float nv=max(dot(n,V),0.),fr=1.-nv,nr=mix(1.,smoothstep(1.,6.,distance(cameraPosition,P)),uSp);vec3 L=uLp-P;float d2=dot(L,L);L/=sqrt(d2);float I=min(uLi/(.12+d2),mix(40.,1.6,vX.w));float wr=.5+.5*dot(n,L),tr=pow(max(dot(-V,L)*.5+.5,0.),2.);
 float seed=(1.-vX.w)*smoothstep(.62,.92,nv)*smoothstep(-1.1,.2,vX.y+.3);vec3 ruby=mix(vec3(.62,.010,.030),vec3(.95,.085,.055),fr);ruby=mix(ruby,vec3(.95,.42,.22),seed*.55);
 // blood cell: translucent disc, dark dimple, thin bright rim against the light
 float dm=1.-smoothstep(.10,.66,length(vX.xz)/1.06);vec3 rb=mix(vec3(.46,.010,.012),vec3(.86,.055,.022),pow(fr,1.2));rb=mix(rb,vec3(.10,.0015,.005),dm*.86);ruby=mix(ruby,rb,vX.w)*base;
 ${lite?'vec3 r_=reflect(-V,n);vec3 c=ruby*(uKeyC*uKey*(.35+.65*max(dot(n,uL),0.)))+uKeyC*envl(r_)*(.045+.5*pow(fr,5.))*.75*nr;':'vec3 c=shade(P,n,V,ruby*.55,mix(.9,.75,vX.w));'}c+=ruby*vec3(1.,.60,.38)*I*(.28*wr+1.0*tr*(.35+fr));c+=ruby*uAc*(uAw*(.35+1.4*pow(fr,1.6))*mix(1.,.55,vX.w));c+=vec3(1.,.30,.075)*vX.w*mix(pow(fr,1.7)*.22,pow(fr,4.),nr)*(.16+.75*min(I,1.3));
 vec3 H=normalize(L+V);c+=vec3(1.,.72,.38)*I*pow(max(dot(n,H),0.),70.)*.9*nr;emi=1.;return c;}`});

const farTree=()=>paintTex(1024,576,g=>{const c=document.createElement('canvas');c.width=1024;c.height=576;const q=c.getContext('2d'),R=rng(23);q.lineCap='round';
 const br=(p,w,dep)=>{const pts=[p.slice(0,2)];let[x,y,a]=p;for(let i=0;i<9;i++){a+=(R()-.5)*.42;x+=cos(a)*w*2.2;y+=sin(a)*w*2.2;pts.push([x,y])}for(const[o,col,k]of[[0,'#150d07',1],[-.26,'#4d311a',.34]]){q.strokeStyle=col;pts.forEach((u,i)=>{if(!i)return;q.lineWidth=max(2,w*k*(1-i/12));q.beginPath();q.moveTo(pts[i-1][0]+o*w,pts[i-1][1]+o*w);q.lineTo(u[0]+o*w,u[1]+o*w);q.stroke()})}if(dep)for(let i=2;i<9;i+=2)br([...pts[i],a+(R()<.5?-1:1)*(.5+.5*R())],w*.52,dep-1);if(w<24)for(let i=0;i<5;i++){const u=pts[1+floor(R()*8)],t=R()*TAU,l=17+15*R();q.fillStyle=R()<.4?'#5d7d2c':'#22361a';q.beginPath();q.ellipse(u[0]+cos(t)*l,u[1]+sin(t)*l,l,l*.36,t,0,7);q.fill()}};
 br([-30,60,.22],34,2);br([1060,30,2.75],40,2);br([1050,470,3.3],22,1);
 const fr=(x,y,r)=>{const w=q.createRadialGradient(x-r*.42,y-r*.42,r*.05,x,y,r);w.addColorStop(0,'#d8683a');w.addColorStop(.4,'#8f2414');w.addColorStop(1,'#260504');q.fillStyle=w;q.beginPath();q.arc(x,y,r,0,7);q.fill();q.fillStyle='#6b2a12';q.beginPath();q.moveTo(x-r*.30,y+r*.9);q.lineTo(x-r*.36,y+r*1.32);q.lineTo(x,y+r*1.12);q.lineTo(x+r*.36,y+r*1.32);q.lineTo(x+r*.30,y+r*.9);q.fill()};
 fr(150,250,62);fr(888,214,78);fr(720,470,40);fr(330,130,34);fr(985,400,50);g.clearRect(0,0,1024,576);g.filter='blur(21px)';g.drawImage(c,0,0);g.filter='none'},{mip:true});
export default (eng,bkTex)=>{const scene=new T.Scene(),bk=backdrop(bkTex);scene.add(bk);const far=mesh(new T.PlaneGeometry(1,1),new T.ShaderMaterial({transparent:true,depthWrite:false,uniforms:{t:{value:farTree()},k:{value:0}},vertexShader:'varying vec2 u;void main(){u=uv;gl_Position=projectionMatrix*viewMatrix*modelMatrix*vec4(position,1.);}',fragmentShader:'varying vec2 u;uniform sampler2D t;uniform float k;void main(){vec4 c=texture2D(t,u);gl_FragColor=vec4(c.rgb*c.rgb*k,smoothstep(.0,.9,c.a)*.9);}'}));far.scale.set(17.6,9.9,1);far.userData.noShadow=true;scene.add(far);const rig=new T.Group();scene.add(rig);
 const U={tS:{value:skinTex(eng)},uM:{value:0},uV2:{value:0},uBt:{value:0},uGap:{value:0},uGf:{value:0},uGk:{value:0},uLi:{value:0},uLp:{value:new T.Vector3(.1,-.15,.1)},uRd:{value:new T.Vector3(.8,.25,-.55).normalize()},uRc:{value:new T.Color(.30,.62,.85)},uBlu:{value:0},uRim:{value:1}};
 const sm=custom({side:T.DoubleSide,uniforms:U,surf:SURF,albedo:NZ+BUMP+SKIN}),body=mesh(bodyGeo(),sm),ves=mesh(vesselGeo(),sm);rig.add(body,ves);
 // coronary tree, same grow() as the veins of the leaf
 const sk=[],par=[];const line=(L,p,n=26)=>{let q=p;for(let i=0;i<=n;i++){const c=snap(cr(L,i/n),5);sk.push(c);par.push(q);q=sk.length-1}return q};line(GR[0],-1);line(GR[1],-1);line([[.33,.16,.66],[.58,.02,.44],[.74,-.22,.22],[.76,-.52,.06]],6,18);line([[-.36,.06,.60],[-.10,-.18,.66],[.02,-.46,.64]],40,14);
 const R=rng(5),at=[],pp=body.geometry.attributes.aP;for(let k=0;k<6000&&at.length<330;k++){const i=floor(R()*(NU+1)*(NV+1)),p=[pp.getX(i),pp.getY(i),pp.getZ(i)];if(p[2]<-.25||p[1]>.38)continue;if(at.every(a=>hypot(a[0]-p[0],a[1]-p[1],a[2]-p[2])>.085))at.push(p)}
 const tr=grow({attr:at,roots:sk,step:.030,kill:.05,infl:.6,jit:.22,leafR:.0062,pow:2.7,max:5000,seed:4});{for(let i=0;i<sk.length;i++)tr.par[i]=par[i];const n=tr.n,ac=new Float64Array(n);tr.kids.fill(0);for(let i=n-1;i>=0;i--){if(!tr.kids[i])ac[i]+=pow(.0062,2.7);const q=tr.par[i];if(q>=0){ac[q]+=ac[i];tr.kids[q]++}tr.r[i]=min(pow(ac[i],1/2.7),.030)}let mx=0;for(let i=0;i<n;i++){let p=[tr.P[i*3],tr.P[i*3+1],tr.P[i*3+2]];p=snap(p,4);p=mad(p,grad(heartD,p),tr.r[i]*.35);tr.P.set(p,i*3);const q=tr.par[i];tr.d[i]=q<0?0:tr.d[q]+hypot(p[0]-tr.P[q*3],p[1]-tr.P[q*3+1],p[2]-tr.P[q*3+2]);mx=max(mx,tr.d[i])}for(let i=0;i<n;i++)tr.d[i]/=mx}
 const cor=GrowYarn(tr,{seg:10,tube:7,color:'#ffffff',gloss:.85,silk:0,uniforms:{uM:U.uM,uV2:U.uV2,uBt:U.uBt,uGap:U.uGap,uGl:{value:0}},decl:'uniform float uGl;'+BEATG,warp:'vec3 warp(vec3 p,vec4 A){return beat(p,uBt);}',tint:`vec3 tint(float u,float a,vec4 A,vec4 B,vec3 c,inout float emi){float d=dd(u,A);vec3 k=mix(vec3(.62,.030,.022),vec3(.20,.045,.11),step(.62,A.w));float f=smoothstep(.10,0.,uG-d)*step(d,uG);emi=clamp(f*.9+uGl,0.,.95);return mix(k,vec3(1.6,.85,.22),clamp(f+uGl,0.,1.));}`});rig.add(cor.mesh);
 // stamens in the crown
 const st=new Yarn({n:70,seg:6,silk:.3,uniforms:{uM:U.uM},decl:'uniform float uM;',path:'vec3 path(float u,vec4 A,vec4 B){float k=1.-clamp(uM*1.6,0.,1.);return vec3(A.x*(1.+.9*u*u),.92+A.z*u*k,A.y*(1.+.9*u*u));}',thick:'float thick(float u,vec4 A,vec4 B){return (1.-clamp(uM*1.6,0.,1.))*(u>.80?2.2:1.);}',tint:'vec3 tint(float u,float a,vec4 A,vec4 B,vec3 c,inout float emi){return mix(c,vec3(.75,.42,.06),step(.8,u));}'});for(let i=0;i<70;i++){const a=i*2.39996,r=.21*sqrt((i+.5)/70);st.set(i,[cos(a)*r,sin(a)*r,.24+.12*rnd(i),0],[0,0,0,0],'#c98a3a',.0065)}st.done();rig.add(st.mesh);
 // twig and leaves that carry the fruit
 const tw=bez({col:C.bark,gloss:.1,along:40,around:12,rad:'float rad(float s,float a){return .055*(1.-.35*s)*(1.+.12*sin(s*40.+a*3.));}'});const lg=leafGeo({w:.34,peak:.45,curl:.5,fold:.3,nx:8,ny:16}),lm=leafMat({col:'#5f9a2c',trans:.7,gloss:.4}),lv=[0,1,2,3].map(i=>mesh(lg,lm)),twg=new T.Group();twg.add(tw,...lv);scene.add(twg);
 // arils
 const cU={uFl:{value:0},uLp:{value:new T.Vector3()},uLi:{value:0},uAc:{value:new T.Color(1,.30,.12)},uAw:{value:0}},cg=cellGeo(22,14),AR=[];{const Q=rng(17);for(let k=0;k<26000&&AR.length<640;k++){const p=[-.95+Q()*1.9,-1.1+Q()*1.75,-.55+Q()*1.25],d=bodyD(p);if(d>-.135)continue;const r=.076+.030*Q();if(AR.every(a=>hypot(a[0]-p[0],a[1]-p[1],a[2]-p[2])>(a[3]+r)*.80))AR.push([...p,r,Q(),d])}}
 const ar=new Inst(cg,cellMat(cU),AR.length,true);AR.forEach((a,i)=>ar.col(i,new T.Color().setScalar(.75+.5*rnd(i))));rig.add(ar.m);
 const D=new Drop(),D2=new Drop();D.m.userData.noShadow=D2.m.userData.noShadow=true;scene.add(D.m);rig.add(D2.m);
 const sp=new Inst(new T.SphereGeometry(1,12,8),D.mat,40);sp.m.userData.noShadow=true;scene.add(sp.m);
 const mT=wordMat(C.nat,{side:'#1d4a10',front:.84}),mB=wordMat(C.body,{side:'#5a1a0c',front:.84}),wt=word(scene,'trái',mT,{depth:.16}),wh=word(scene,'tim',mB,{depth:.16});for(const w of[wt,wh])w.g.traverse(o=>{o.userData.noShadow=true});
 return{b0:3.8,b1:7,N:b=>b<4.25?28:b>4.9&&b<5.2?28:b>5.95&&b<6.15?20:b>6.65?46:b>6.45?28:16,scene,ov:false,draw(b,e){
  const t=b-4,m=b<4.952?0:spring(b-4.952,17,7),m2=b<4.96?0:spring(b-4.96,14,5.5),bt=heart(b)*(b<4.9?0:1),an=ss(4.78,4.95,b)*(b<4.952?1:exp(-(b-4.952)*30));
  U.uM.value=m;U.uV2.value=m2;U.uBt.value=b<5?0:bt*.95;cor.u.uG.value=b<5?0:1.04*E.o2(ph(b,5.02,5.62));cor.mesh.visible=b>5.02;cor.u.uGl.value=b>5?.55*exp(-(b-5)*4):0;
  st.mesh.visible=b<5.4;
  // hit on the crown: nod on the twig
  const nod=t>0?exp(-2.1*t)*sin(8.6*t):0,sag=t>0?-.13*exp(-2.6*t)*sin(10*t+.2):0;const lean=lerp(.10+.12*nod,.0,clamp(m,0,1));
  rig.position.set(.10*nod*(1-m),sag*(1-clamp(m)),0);rig.rotation.set(.10*nod*(1-m)+.03*sin(b*2.2),.10*sin(b*1.3)+.10*(b>5?exp(-(b-5)*2)*sin((b-5)*8):0),lean+.02*sin(b*1.7));const sc=(1-.035*an)*(1+(b>5?.05*exp(-(b-5)*4):0));rig.scale.set(sc*(1+.03*an),sc*(1-.05*an),sc*(1+.03*an));
  // tear
  const gp=b<5.96?0:b<6.33?.30*E.o4(ph(b,5.985,6.12))+.03*ph(b,6.1,6.33):lerp(.33,.66,E.o4(ph(b,6.335,6.50)))+.55*E.i2(ph(b,6.5,6.9));U.uGap.value=gp;const gl=b<5.9?0:.10*ph(b,5.9,6)+.55*gp*(1+.5*heart(b));U.uLi.value=gl*.8;cor.mesh.visible=cor.mesh.visible&&b<6.6;
  // gold runs over the skin
  U.uGf.value=t<0?-1:.02+1.05*E.o2(ph(t,0,.62));U.uGk.value=t<0?0:1-ss(.42,1.0,t);
  // drop: falling with the camera, contact exactly at 4
  const cy=1.02,fy=t<0?cy+.062+11.0*pow(-t,1.25):cy;D.m.visible=false;if(t<0)D.set(rig.position.x-.09,fy,0,.062,.9,[0,-1,0]);else if(t<.10){D.set(-.09,cy+.03-.1*t,0,.062*(1-ph(t,.03,.10)),0);const k=E.o3(ph(t,0,.08));D.m.scale.set(.062*(1+1.2*k),.062*(1-.8*k),.062*(1+1.2*k))}
  for(let i=0;i<40;i++){const a=i/40*TAU+rnd(i),r=rnd(i+9),q=max(t,0)*(.9+.3*r),x=-.09+cos(a)*(.05+q*(.5+.7*r)),z=sin(a)*(.05+q*(.5+.7*r)),y=cy+.08+(2.3+1.6*rnd(i+3))*q-6.4*q*q;sp.set(i,x,y,z,(.006+.020*pow(rnd(i+5),2.5))*(t>0&&t<.95?min(1,t*30):0))}sp.m.visible=t>0&&t<.95;if(sp.m.visible)sp.done();
  // twig falls away when the fruit turns into a heart
  const fa=b<4.98?0:pow(ph(b,4.98,5.45),1.6);twg.visible=fa<1;twg.position.set(rig.position.x*.7+fa*1.2,rig.position.y*.8-fa*4.5,0);twg.rotation.z=-fa*1.1+.05*nod;tw.set([.05,-.98,-.05],[.35,-1.35,-.25],[1.1,-1.65,-.7],[3.4,-1.5,-1.6]);[[.45,-1.33,-.28,-2.1,.95],[.62,-1.42,-.32,.55,.8],[1.05,-1.55,-.55,-1.35,1.1],[1.55,-1.60,-.8,.15,.9]].forEach((q,i)=>{lv[i].position.set(q[0],q[1],q[2]);lv[i].rotation.set(.35+.2*i,.4*i-.5,q[3]+.06*sin(b*2+i)+.10*nod);lv[i].scale.setScalar(q[4])});
  // camera
  const z=key(b,[[3.8,3.0],[4.0,4.5,E.i2],[4.34,6.9,E.o4],[4.95,6.65],[5.25,7.55,E.o4],[5.95,7.25],[6.12,7.45,E.o3],[6.44,7.1]]),ty=t<0?lerp(fy,1.02,E.i2(ph(b,3.86,4))):key(b,[[4,1.02],[4.34,.22,E.o4],[4.95,.20],[5.3,.40,E.o4],[6.4,.38]]);
  let ps=[.25*sin((b-4)*.7),ty+.10,z],tg=[0,ty,0];ps=v3(ps,[.10,-.14,.55],pow(ph(b,6.44,7.0),2.3));tg=v3(tg,[.05,-.17,-1.2],E.ioS(ph(b,6.44,6.9)));
  const roll=.5*E.i2(ph(b,6.5,7));const dz=ps[2];const sq=1-E.ioS(ph(b,3.8,4.12));e.look(ps,tg,30+22*E.i2(ph(b,6.6,7)),{ap:b>6.5?.03:.045,fd:max(dz-.75,.35),roll,sx:.0325*sq,sy:-.011*sq}); // the drop hangs where the leaf let it go
  // arils part before the lens
  ar.m.visible=b>5.95;ar.m.userData.noShadow=b>6.5;if(ar.m.visible){const op=ph(b,6.5,7);for(let i=0;i<AR.length;i++){const a=AR[i];let x=a[0]-.09,y=a[1]+.15,q=hypot(x,y)||.01;if(a.lim===undefined){a.lim=0;for(let k=0;k<=.6;k+=.04){if(bodyD([a[0]+x/q*k,a[1]+y/q*k,a[2]])>-a[3]*.95)break;a.lim=k}} // a seed never leaves the fruit through its wall
   const push=min(op*(.55*exp(-q*2.2)),a.lim),w=op*op*(1.2+2*a[4])*3,c=beatJ(a,bt);ar.set(i,c[0]+x/q*push,c[1]+y/q*push,c[2]+op*.12*(a[4]-.5),a[3],a[3],a[3],w*(a[4]-.5)+a[4]*6,w*(rnd(i)-.5)+rnd(i+3)*6,a[4]*9+rnd(i+8))}ar.done()}
  cU.uLp.value.set(.08+rig.position.x,-.14+rig.position.y,.05-.9*ph(b,6.5,7));cU.uLi.value=gl*.62;cU.uAw.value=.10+.25*ph(b,6.4,7);U.uLp.value.copy(cU.uLp.value);D2.set(.06,-.15,.10,b>5.95&&b<6.95?.115*(1+.15*heart(b)):0,0);
  // words
  const zW=-1.3,cz=7.2,P1=atPx(372,650,zW,cz,30,0,.38),P2=atPx(1560,650,zW,cz,30,0,.38),out=E.i3(ph(b,6.36,6.62)),k1=slam(b-4,.13,.05),k2=slam(b-5.015,.045,.06),sk2=b>5?.03*exp(-(b-5)*5)*sin((b-5)*26):0;
  if(b<3.88)wt.g.visible=false;else stick(e,wt,366-(1-k1)*1250-out*820,648-sk2*200,8.4,300,.05*sin(max(0,b-4)*9)*exp(-max(0,b-4)*5)+out*.3);if(b<4.965)wh.g.visible=false;else stick(e,wh,1552+(1-k2)*1250+out*820,648,8.4,318,-.05*sin(max(0,b-5)*9)*exp(-max(0,b-5)*5)-out*.3);
  const ld=(w,i,g,t0,T1,dx,rr)=>{const o=w.mark(i,g);if(!o)return;const h=o.userData.home,l=bounce(b-t0,T1);o.position.set(h.x+(1-min(l,1))*dx,h.y+(1-l)*1.0,h.z);o.rotation.z=(1-l)*rr;o.visible=b>t0-T1};ld(wt,2,'s',4.07,.13,.3,1.8);ld(wt,3,'t',4.13,.12,.05,0);ld(wh,1,'t',5.09,.13,-.1,0);{const o=wh.mark(1,'t'),q=1+.35*(b>5.1?heart(b):0);o.scale.setScalar(q)}
  // light
  const dkk=ph(b,6.5,7);U.uRim.value=1-.88*ss(6.5,6.85,b);far.position.set(.25*sin(b*.9)-ps[0]*.8,.38+.10*sin(b*1.3)+(ps[1]-.4)*.5,-8.2);far.material.uniforms.k.value=.62*ss(3.95,4.35,b)*(1-.7*dkk);bk.u.uK.value=.05;bk.u.uG.value=lerp(.03,.22,ss(3.95,4.4,b));bk.u.uS.value.set(-.35,.10,-1).normalize();bk.u.uGc.value.set(.55,.20,.08);bk.u.uBase.value.set(.0012,.0032,.0022);
  const on=ss(3.86,4.12,b);Object.assign(e.light,{dir:[-.78,.62,.62],soft:.10,key:2.7*on*(1-.6*dkk),sky:.20*on,amb:.05,keyC:'#ffd9a8',skyC:'#9fc4d8',bg:'#020604',F:{x:0,y:.35,z:0,r:2.3,d:8}});U.uRc.value.set(.30,.62,.85).multiplyScalar(1.5*on);
  Object.assign(e.post,{bloom:.30,th:.95,vg:.32,gr:.024});return true}}};
