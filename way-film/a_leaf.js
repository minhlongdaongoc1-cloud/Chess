// A1 (beats 0-3.8): a drop lands on a leaf; the leaf hangs in the sun; it opens like a book and is a pair of lungs; it breathes out; the drop runs down and falls.
import {T,C,custom,mesh,lin,clamp,lerp,ph,E,rnd,noise1,spring,paintTex,text,layout,Yarn,Inst,shared} from './engine.js';
import {NZ,scatter,grow,rng,Drop} from './kit.js';
import {sin,cos,tan,PI,TAU,abs,min,max,pow,exp,sqrt,floor,hypot,ss,key,slam,bounce,v3,BUMP,bake,wordMat,word,atPx,bez,stick} from './a_lib.js';
const {log,round}=Math;
// ---------------------------------------------------------------- shape
export const LL=3.0,HW=.96;
const prof=v=>pow(max(sin(PI*pow(clamp(v),1.42)),0),.78);
const leafP=(u,v)=>{const x=u*HW*prof(v);return[x,-v*LL,.20*pow(abs(x),1.35)+.030*u*u*sin(v*21+(u>0?0:1.9))-.20*v*v]};
const crv=K=>v=>{let i=0;while(i<K.length-2&&v>K[i+1][0])i++;const a=K[max(i-1,0)],b=K[i],c=K[i+1],d=K[min(i+2,K.length-1)],t=clamp((v-b[0])/(c[0]-b[0])),r=[];for(let k=1;k<3;k++){const m1=(c[k]-a[k])/((c[0]-a[0])||1)*(c[0]-b[0]),m2=(d[k]-b[k])/((d[0]-b[0])||1)*(c[0]-b[0]),t2=t*t,t3=t2*t;r.push((2*t3-3*t2+1)*b[k]+(t3-2*t2+t)*m1+(3*t2-2*t3)*c[k]+(t3-t2)*m2)}return r};
// lung lobes in coordinates relative to the fork of the windpipe, X outward. lateral edge, medial edge, main bronchus
const LAT=crv([[0,.27,-.44],[.07,.24,-.05],[.16,.30,.36],[.26,.52,.62],[.37,.82,.56],[.48,1.10,.18],[.60,1.32,-.42],[.72,1.46,-1.12],[.83,1.51,-1.78],[.92,1.44,-2.30],[1,1.12,-2.56]]);
const MED=[crv([[0,.27,-.70],[.15,.21,-.95],[.35,.19,-1.35],[.60,.22,-1.80],[.80,.36,-2.14],[.92,.68,-2.40],[1,1.12,-2.56]]),crv([[0,.27,-.70],[.15,.25,-.95],[.32,.46,-1.28],[.50,.66,-1.62],[.66,.55,-1.96],[.82,.46,-2.22],[.93,.72,-2.44],[1,1.12,-2.56]])];
const MID=crv([[0,.27,-.58],[.3,.46,-1.10],[.6,.74,-1.72],[1,1.12,-2.56]]);
const lungP=(s,u,v)=>{const ul=s*u,B=(ul>0?LAT:MED[s>0?1:0])(v),M=MID(v),k=pow(abs(u),1.12);return[s*lerp(M[0],B[0],k),lerp(M[1],B[1],k),.10-.10*v]};
const thick=(s,u,v)=>.46*pow(max(1-pow(abs(u),2.6),0),.55)*pow(min(1,(1-v)*3.2),.6)*min(1,.35+v*3);
// ---------------------------------------------------------------- veins: skeleton (midrib + side veins) + grow() -> also the bronchi
export const IMP=[0,.56]; // where the drop lands (u,v)
function veins(){const sk=[],par=[],add=(x,y,p)=>{sk.push([x,y,0]);par.push(p);return sk.length-1},mid=[];let p=-1;for(let k=0;k<=90;k++){p=add(.010*sin(k*.13),-k/90*LL*.985,p);mid.push(p)}
 for(let i=0;i<11;i++)for(const s of[-1,1]){const v0=.05+.080*i+(s>0?.026:0)+.012*(rnd(i*2+(s>0?1:0))-.5);if(v0>.88)continue;const dv=.165*(1-.5*v0)+.015,n=36;let q=mid[round(v0/.985*90)];for(let k=1;k<=n;k++){const t=k/n,v=v0+dv*(.35*t+.65*pow(t,1.9)),u=s*.955*pow(sin(t*PI/2),.95);q=add(u*HW*prof(min(v,.99))+.006*sin(k*.9+i),-v*LL,q)}}
 const pts=scatter(2,LL,.052,(x,y)=>abs(x-1)<.955*HW*prof(y/LL),3).map(([x,y])=>[x-1,-y,0]);
 const t=grow({attr:pts,roots:sk,step:.022,kill:.037,infl:.5,jit:.18,flat:1,max:9000,seed:5}),n=t.n,pw=2.6,lr=.0030;for(let i=0;i<sk.length;i++)t.par[i]=par[i];
 t.kids.fill(0);t.r.fill(0);const acc=new Float64Array(n);for(let i=n-1;i>=0;i--){if(!t.kids[i])acc[i]+=pow(lr,pw);if(t.par[i]>=0){acc[t.par[i]]+=acc[i];t.kids[t.par[i]]++}}for(let i=0;i<n;i++)t.r[i]=pow(acc[i],1/pw);
 const seg=i=>{const q=t.par[i];return hypot(t.P[i*3]-t.P[q*3],t.P[i*3+1]-t.P[q*3+1])},D=new Float32Array(n).fill(-1);let mx=0;for(let i=0;i<n;i++){t.d[i]=t.par[i]<0?0:t.d[t.par[i]]+seg(i);mx=max(mx,t.d[i])}t.len=mx;
 let k0=0,bd=9;const ip=leafP(...IMP);for(let i=0;i<=90;i++){const d=abs(t.P[i*3+1]-ip[1]);if(d<bd){bd=d;k0=i}}let q=k0,a=0;D[k0]=0;while(t.par[q]>=0){a+=seg(q);q=t.par[q];D[q]=a}for(let i=0;i<n;i++)if(D[i]<0)D[i]=D[t.par[i]]+seg(i);t.D=D;t.Dl=D.reduce((s,x)=>max(s,x),0);return t}
const TW=1536,TH=2304;
function veinTex(t){const S=TW/2,mp=i=>[(t.P[i*3]+1)*S,-t.P[i*3+1]*S],rm=t.r[0],ord=[...Array(t.n).keys()].filter(i=>t.par[i]>=0).sort((a,b)=>t.r[a]-t.r[b]);
 const ln=(g,i,w)=>{const a=mp(t.par[i]),b=mp(i);g.lineWidth=w;g.beginPath();g.moveTo(...a);g.lineTo(...b);g.stroke()};
 const tV=paintTex(TW,TH,g=>{g.fillStyle='#000';g.fillRect(0,0,TW,TH);g.lineCap='round';for(const[f,l]of[[1.75,.10],[1.35,.24],[1.05,.45],[.85,.62],[.65,.77],[.45,.89],[.22,1]]){for(const i of ord){const pk=.30+.70*pow(t.r[i]/rm,.42),c=round(255*l*pk);g.strokeStyle=`rgb(${c},${c},${c})`;g.globalCompositeOperation='lighten';ln(g,i,max(1,2*t.r[i]*S*f))}}},{mip:true});
 const tD=paintTex(TW>>1,TH>>1,g=>{g.scale(.5,.5);g.fillStyle='#000';g.fillRect(0,0,TW,TH);g.lineCap='round';for(const e of[90,40,10])for(const i of ord){g.strokeStyle=`rgb(${round(255*t.d[i]/t.len)},${round(255*t.D[i]/t.Dl)},0)`;ln(g,i,2*t.r[i]*S+e)}},{mip:true});
 return{tV,tD}}
// tileable cell net: r big cells (0 on walls), g small cells, b random per cell, a soft noise
export const netTex=eng=>bake(eng,1024,1024,`vec3 vp(vec2 p,float N){vec2 i=floor(p),f=fract(p);float a=8.,b=8.,id=0.;for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++){vec2 g=vec2(x,y),c=mod(i+g,N),r=g+.08+.84*h22(c+3.)-f;float d=dot(r,r);if(d<a){b=a;a=d;id=h21(c+9.);}else if(d<b)b=d;}return vec3(sqrt(a),sqrt(b),id);}
float vnp(vec2 p,float N){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h21(mod(i,N)),h21(mod(i+vec2(1,0),N)),f.x),mix(h21(mod(i+vec2(0,1),N)),h21(mod(i+vec2(1,1),N)),f.x),f.y);}
void main(){vec2 w=vec2(vnp(u*24.,24.),vnp(u*24.+7.,24.))-.5;vec3 a=vp(u*14.+w*.35,14.),b=vp(u*52.+w*.6,52.);gl_FragColor=vec4(a.y-a.x,b.y-b.x,a.z,.5*vnp(u*8.,8.)+.3*vnp(u*32.,32.)+.2*vnp(u*128.,128.));}`,{},{wrapS:1,wrapT:1,aniso:4});
// soft forest of light discs far behind (sqrt encoded)
export const bokehTex=eng=>bake(eng,2048,1024,`vec3 lay(vec2 p,float N,float R,float s,float th){vec2 q=p*N,i=floor(q),f=fract(q);vec3 c=vec3(0.);for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++){vec2 g=vec2(x,y),k=i+g;k.x=mod(k.x,2.*N);vec2 h=h22(k+s);float m=fbm2(vec2(k.x/N*2.6,k.y/N*2.6)+s*3.1);float a=smoothstep(th,th+.22,m)*(.25+.75*h21(k+s+4.));float d=length(g+h-f)/(R*(.55+.45*h21(k+s+8.)));float e=smoothstep(1.,.90,d)*(.55+.45*smoothstep(.3,1.,d));c+=a*e*mix(vec3(.06,.20,.05),vec3(.75,.50,.10),pow(h21(k+s+2.),2.2));}return c;}
void main(){vec2 p=vec2(u.x*2.,u.y);float v=smoothstep(.05,.5,u.y);vec3 c=vec3(.004,.013,.008)*(.6+1.2*fbm2(p*vec2(5.,4.)));c+=lay(p,9.,.62,1.,.52)*.16+lay(p,16.,.60,5.,.50)*.20+lay(p,30.,.55,9.,.52)*.22;gl_FragColor=vec4(sqrt(c*(.35+.65*v)),1.);}`,{},{wrapS:1});
export function backdrop(tex){const u={tB:{value:tex},uS:{value:new T.Vector3(0,0,-1)},uGc:{value:new T.Color(1,.62,.22)},uK:{value:1},uG:{value:1},uBase:{value:new T.Color(0,0,0)}},m=new T.ShaderMaterial({uniforms:u,side:T.BackSide,depthWrite:false,vertexShader:'varying vec3 vD;void main(){vD=position;gl_Position=projectionMatrix*viewMatrix*vec4(position*150.+cameraPosition,1.);}',
 fragmentShader:'varying vec3 vD;uniform sampler2D tB;uniform vec3 uS,uGc,uBase;uniform float uK,uG;void main(){vec3 d=normalize(vD);vec2 e=vec2(atan(d.x,-d.z)/6.2831853+.5,asin(clamp(d.y,-1.,1.))/3.1415927+.5);vec3 c=texture2D(tB,e,0.).rgb;c=c*c*uK+uBase;float s=max(dot(d,uS),0.);c+=uGc*uG*(.10*pow(s,4.)+.22*pow(s,18.)+.55*pow(s,110.)+2.2*pow(s,1500.));gl_FragColor=vec4(c,1.);}'});const q=mesh(new T.SphereGeometry(1,40,24),m);q.userData.noShadow=true;q.renderOrder=-10;q.u=u;return q}

// ---------------------------------------------------------------- the living blade: leaf <-> lung
const NU=72,NV=120;
function lobeGeo(s){const pos=[],p2=[],n1=[],n2=[],n3=[],at=[],ix=[],uv=[],eps=1e-3,W=NU+1;const nrm=(f,u,v)=>{const a=f(min(u+eps,1),v),b=f(max(u-eps,-1),v),c=f(u,min(v+eps,1)),d=f(u,max(v-eps,0)),x=[a[0]-b[0],a[1]-b[1],a[2]-b[2]],y=[c[0]-d[0],c[1]-d[1],c[2]-d[2]];let n=[y[1]*x[2]-y[2]*x[1],y[2]*x[0]-y[0]*x[2],y[0]*x[1]-y[1]*x[0]];const l=hypot(...n)||1;n=n.map(q=>q/l);return n[2]<0?n.map(q=>-q):n};
 for(const sh of[1,-1]){const o=pos.length/3;for(let j=0;j<=NV;j++)for(let i=0;i<=NU;i++){const u=sin((i/NU*2-1)*PI/2)*.6+(i/NU*2-1)*.4,v=.5-.5*cos(PI*pow(j/NV,.92)),v1=clamp(v,.004,.996),a=leafP(u,v),b=lungP(s,u,v),nl=nrm(leafP,clamp(u,-.98,.98),v1),bu=clamp(u,-.985,.985),nb=nrm((x,y)=>{const q=lungP(s,x,y);return[q[0],q[1],q[2]+thick(s,x,y)]},bu,clamp(v,.01,.985));
   pos.push(...a);p2.push(...b);n1.push(...nl);n3.push(nb[0],nb[1],nb[2]*1);at.push(a[0]/2+.5,v,sh,thick(s,u,v));uv.push(u,v);if(i<NU&&j<NV){const k=o+j*W+i;sh>0?ix.push(k,k+W,k+1,k+1,k+W,k+W+1):ix.push(k,k+1,k+W,k+1,k+W+1,k+W)}}}
 const g=new T.BufferGeometry(),f=(n,a,k)=>g.setAttribute(n,new T.Float32BufferAttribute(a,k));f('position',pos,3);f('normal',n1,3);f('aP',p2,3);f('aN',n3,3);f('aT',at,4);f('uv',uv,2);g.setIndex(ix);return g}
const DIP=`uniform vec4 uIm,uIw;float dip(vec2 p){float r=length(p-uIm.xy);return uIm.z*exp(-r*r*uIm.w)+uIw.x*exp(-r*uIw.y)*sin(r*uIw.z-uIw.w)*smoothstep(0.,.03,uIw.w-r*uIw.z+3.);}`;
function bladeMat(U){return custom({side:T.DoubleSide,col:'#ffffff',gloss:.22,uniforms:U,decl:`uniform sampler2D tV,tQ,tN,tW;uniform vec4 uGo,uRo,uCor,uWo;uniform vec3 uWc;uniform float uWa,uWz,uBr;`,
 vdecl:`attribute vec3 aP,aN;attribute vec4 aT;uniform float uM,uI,uSd;`+DIP,
 surf:`void surf(inout vec3 p,inout vec3 n,vec2 q){float m=clamp(uM-(1.-uM)*uM*1.2*(.5-abs(q.x)*.5),0.,1.2);vec3 a=p;a.z+=aT.z*.003+dip(p.xy);vec3 b=aP;float I=uI*(.8+.2*aT.y);b.x*=1.+.085*(uI-.6)*aT.y;b.y+=.10*(uI-.6)*smoothstep(-.9,.5,aP.y)-.05*(uI-.6)*smoothstep(-1.4,-2.6,aP.y);b.z+=aT.z*(.004+aT.w*I);
 p=mix(a,b,m);vec3 nb=normalize(mix(vec3(0.,0.,1.),aN,clamp(I*1.1,0.,1.)));n=normalize(mix(n,nb,clamp(m,0.,1.)))*aT.z;vX=vec4(aT.x,aT.y,q.x,clamp(m,0.,1.));}`,
 albedo:BUMP+`vec3 albedo(vec3 base,vec2 q,vec3 P,vec3 n,inout float gloss,inout float emi){vec2 t=vec2(vX.x,1.-vX.y);float R=texture2D(tV,t).r;vec2 ds=texture2D(tQ,t).rg;vec2 pl=vec2((vX.x-.5)*2.,vX.y*3.);vec4 nt=texture2D(tN,pl*.95),nf=texture2D(tN,pl*4.3+.31);
 float vm=smoothstep(.06,.34,R),c1=smoothstep(.0,.30,nt.r),c2=smoothstep(0.,.42,nt.g),c3=smoothstep(0.,.35,nf.g);float net=((1.-c1)*.75+(1.-c2)*.42)*(1.-vm);
 float h=.030*R*R+.0035*(1.-c1)*(1.-vm)-.0010*c2*(1.-vm)+.0007*nf.r+.00035*nf.g;vec3 nb=bumpN(P,n,h);
 float edge=smoothstep(.90,1.,abs(vX.z)),m=vX.w,cb=uCor.x*smoothstep(0.,.30,uCor.y-ds.r);
 float th=1.15*R+.62*net+.10*(1.-c3)+.16*(nt.a-.5);
 vec3 lam=mix(vec3(.30,.50,.035),vec3(.46,.55,.04),nt.b*.6+.3*nf.a);lam=mix(lam,vec3(.62,.42,.03),edge*.6);vec3 Tg=lam*exp(-vec3(1.5,1.15,1.6)*th*1.55);
 vec3 lung=mix(vec3(.62,.085,.045),vec3(.80,.17,.085),nt.b*.7+.3*nf.a);vec3 Tc=lung*exp(-vec3(.35,1.1,1.2)*(net*1.35+.25*(1.-c3)));float br=smoothstep(.10,.42,R);Tc=mix(Tc,vec3(1.0,.47,.20),br*.85);
 gT=mix(Tg,Tc,cb)*uBr;
 if(uWa>0.){vec3 d=P-cameraPosition;float k=(uWz-cameraPosition.z)/d.z;vec2 w=(cameraPosition.xy+d.xy*k-uWo.xy)*uWo.zw;if(w.x>0.&&w.x<1.&&w.y>0.&&w.y<1.&&k>1.){float g=texture2D(tW,vec2(w.x,w.y)).r;gT*=1.-.45*uWa*g;emi=g;}}
 float wg=emi*uWa;vec3 alb=mix(vec3(.030,.085,.018)*(.7+.6*nt.b)+vec3(.05,.07,.02)*vm,vec3(.34,.050,.032)+vec3(.16,.09,.05)*br,cb);
 vec3 V=normalize(cameraPosition-P);float gl=mix(.55,.42,m)*(1.-.4*vm);vec3 c=shade(P,nb,V,alb,gl);
 c+=uWc*wg*exp(-1.25*th)*(1.-.35*cb);
 float f=uGo.x-ds.g,lit=smoothstep(0.,.035,f)*(exp(-max(f,0.)*uGo.z)+uGo.w)*uGo.y;float fr=uRo.x-ds.r;lit+=smoothstep(0.,.05,fr)*(exp(-max(fr,0.)*uRo.z)+uRo.w)*uRo.y;
 c+=vec3(1.,.60,.13)*lit*(1.9*smoothstep(.07,.30,R)+.05+.35*(1.-c1)*(1.-vm))+vec3(1.,.95,.7)*lit*lit*smoothstep(.3,.8,R)*.8;
 emi=1.;return c;}`})}

export default (eng,bkTex,tN)=>{const scene=new T.Scene(),t=veins(),{tV,tD}=veinTex(t),bk=backdrop(bkTex);scene.add(bk);
 // the word seen through the blade (blurred mask of the letters in the plane behind)
 const WM={w:512,h:320,x:.10,y:.24};const tW=paintTex(512,320,g=>{g.fillStyle='#000';g.fillRect(0,0,512,320);g.filter='blur(3px)';text(g,'lá',256,268,300,{al:.5,fill:'#fff'})});
 const J=[0,1.35,0],U={tV:{value:tV},tQ:{value:tD},tN:{value:tN},tW:{value:tW},uGo:{value:new T.Vector4(-1,0,3,0)},uRo:{value:new T.Vector4(-1,0,3,0)},uCor:{value:new T.Vector4(0,0,0,0)},uWo:{value:new T.Vector4()},uWc:{value:lin(C.nat)},uWa:{value:0},uWz:{value:-1},uBr:{value:1},uM:{value:0},uI:{value:0},uIm:{value:new T.Vector4()},uIw:{value:new T.Vector4()}};
 const bm=bladeMat(U),rig=new T.Group();scene.add(rig);const A=mesh(lobeGeo(-1),bm),B=mesh(lobeGeo(1),bm);for(const q of[A,B]){q.userData.noShadow=true;rig.add(q)}
 // stalk -> windpipe with rings and two bronchi
 const uT={uM:U.uM,uCo:{value:0},uGl:{value:0}},pipe=(r0,r1,N)=>bez({uniforms:uT,gloss:.45,along:120,around:36,decl:'uniform float uCo,uGl;',rad:`uniform float uM;float rad(float s,float a){float k=.5+.5*cos(s*${N.toFixed(1)}*6.2831853);k=smoothstep(.15,.85,k);return mix(${r0},${r1}*(1.+.10*k),clamp(uM,0.,1.1));}`,
  albedo:`vec3 albedo(vec3 b,vec2 q,vec3 P,vec3 n,inout float gloss,inout float emi){float k=.5+.5*cos(vX.x*${N.toFixed(1)}*6.2831853);k=smoothstep(.15,.85,k);float s=vn2(vec2(vX.y*9.,vX.x*60.));vec3 g=mix(vec3(.10,.16,.03),vec3(.20,.13,.04),s*.6);vec3 l=mix(vec3(.42,.07,.04),vec3(.86,.50,.30),k);gT=mix(vec3(.10,.14,.02),vec3(.55,.20,.09)*(.5+.8*k),uCo);emi=0.;vec3 c=shade(P,n,normalize(cameraPosition-P),mix(g,l,uCo),.5)+vec3(1.,.55,.12)*uGl*(.25+.9*k);emi=1.;return c;}`.replace('vn2(','hs('),});
 const TR=pipe('.036','.150',15),BA=pipe('.030','.098',7),BB=pipe('.030','.098',7);for(const q of[TR,BA,BB]){q.userData.noShadow=true;rig.add(q)}
 // words
 const mL=wordMat(C.nat,{side:'#1d4a10',front:.86}),mP=wordMat(C.body,{side:'#5a1a0c',front:.86}),mS=custom({col:C.nat,gloss:.8,emi:.7}),wl=word(scene,'lá',mL,{depth:.16}),wp=word(scene,'phổi',mP,{depth:.16});for(const w of[wl,wp])w.g.traverse(o=>{o.userData.noShadow=true});
 const D=new Drop();D.m.userData.noShadow=true;scene.add(D.m);
 // crown of droplets, motes in the beam, pollen of the first breath
 const gm=custom({col:'#FFC23A',emi:1.25}),dgeo=new T.SphereGeometry(1,14,10),NC=46,cr=new Inst(dgeo,D.mat,NC),NM=420,mo=new Inst(new T.IcosahedronGeometry(1,1),gm,NM),NPp=1500,po=new Inst(new T.IcosahedronGeometry(1,1),custom({col:'#FFC94A',emi:1.35}),NPp);for(const q of[cr,mo,po]){q.m.userData.noShadow=true;scene.add(q.m)}
 // the first drop, seen as close as an eye can get: amber body, caustic at the foot, the net of the leaf upside down inside it
 const hd=mesh(new T.SphereGeometry(1,64,48),custom({gloss:0,col:'#ffffff',uniforms:{tN:{value:tN}},albedo:'uniform sampler2D tN;vec3 albedo(vec3 b,vec2 q,vec3 P,vec3 n,inout float gloss,inout float emi){vec3 V=normalize(cameraPosition-P);float nv=max(dot(n,V),0.);vec3 r=refract(-V,n,.75);vec4 k=texture2D(tN,(P.xy+r.xy*.16)*5.5);vec3 c=mix(vec3(.50,.13,.006),vec3(1.,.50,.055),smoothstep(.05,.85,nv));c*=.70+.42*smoothstep(0.,.30,k.r);float ca=max(dot(n,normalize(-uSun+V*.75)),0.);c+=vec3(1.05,.72,.22)*pow(ca,3.)*.85;c*=mix(.30,1.,smoothstep(0.,.50,nv));c+=vec3(1.,.93,.75)*pow(max(dot(reflect(-V,n),uSun),0.),60.)*2.2+vec3(.45,.60,.42)*pow(1.-nv,3.)*.35*max(n.z,0.);emi=1.;return c;}'}));hd.userData.noShadow=true;scene.add(hd);
 // hairs of the leaf near the drop
 const ip=leafP(...IMP),NH=2600,hair=new Yarn({n:NH,seg:5,silk:0,gloss:0,uniforms:{uIm:U.uIm,uIw:U.uIw,uJ:{value:new T.Vector3(...J)},uHa:{value:1}},decl:'uniform vec3 uJ;uniform float uHa;'+DIP,path:'vec3 path(float u,vec4 A,vec4 B){return uJ+A.xyz+vec3(B.xy*(u*.55+u*u*.45),u*B.z)+vec3(0.,0.,dip(A.xy));}',thick:'float thick(float u,vec4 A,vec4 B){return (1.-.85*u)*uHa;}',tint:'vec3 tint(float u,float a,vec4 A,vec4 B,vec3 c,inout float emi){emi=1.;return c*(.35+.65*u)*(.5+.5*A.w);}'});hair.mesh.userData.noShadow=true;scene.add(hair.mesh);
 {const R=rng(11);let k=0;for(let i=0;i<NH;i++){const r=pow(R(),1.7)*1.1+.03,a=R()*TAU,x=ip[0]+cos(a)*r*.75,y=ip[1]+sin(a)*r;const v=-y/LL,w=HW*prof(v);if(v<=0||v>=1||abs(x)>w*.97)continue;const z=leafP(x/w,v)[2],l=.020+.030*R(),b=R()*TAU,q=.5+.5*R();hair.set(k++,[x,y,z,R()],[cos(b)*l*.7,sin(b)*l*.7+.012,l,0],lin('#fff1cc').multiplyScalar(1.5*q),.00050)}hair.count(k);hair.done()}
 // dew beads
 const ND=70,dew=new Inst(new T.SphereGeometry(1,24,16),custom({gloss:1,col:'#ffffff',albedo:`vec3 albedo(vec3 b,vec2 q,vec3 P,vec3 n,inout float gloss,inout float emi){vec3 V=normalize(cameraPosition-P);float f=pow(1.-max(dot(n,V),0.),3.);vec3 r=refract(-V,n,.75);float s=pow(max(dot(r,uL),0.),6.);vec3 c=vec3(.05,.11,.02)*(.4+.8*max(dot(n,V),0.))+uKeyC*(s*1.6)*vec3(1.,.85,.35)+vec3(.5,.55,.35)*f*.5;c+=uKeyC*3.*pow(max(dot(reflect(-V,n),normalize(vec3(uL.x,uL.y,.6))),0.),90.);emi=1.;return c;}`}),ND);dew.m.userData.noShadow=true;scene.add(dew.m);
 const DW=[];{const R=rng(23);while(DW.length<ND){const r=.10+pow(R(),1.4)*1.1,a=R()*TAU,x=ip[0]+cos(a)*r*.7,y=ip[1]+sin(a)*r,v=-y/LL,w=HW*prof(v);if(v<.05||v>.97||abs(x)>w*.93)continue;DW.push([x,y,leafP(x/w,v)[2],(.004+.016*pow(R(),3))*(.7+r*.5),R()])}}
 const lobeAt=(s,u,v)=>{const b=lungP(s,u,v),i=U.uI.value;return[b[0]*(1+.085*(i-.6)*v),b[1]+.10*(i-.6)*ss(-.9,.5,b[1])-.05*(i-.6)*ss(-1.4,-2.6,b[1]),b[2]+thick(s,u,v)*i*(.8+.2*v)]};
 const Y0=1.35;
 return{b0:0,b1:3.8,N:b=>b<.4?28:b<.9?22:b>1.95&&b<2.3?28:b>2.95&&b<3.45?24:b>3.55?28:18,scene,ov:false,draw(b,e,s,N){
  // --- state
  const open=b<2?0:spring(b-2,10.5,6.2),pre=-.05*sin(PI*ph(b,1.78,2))*(b<2?1:0),m=clamp(b<2?0:open,0,1.12);
  const inh=b<2.05?0:b<3?E.ioS(ph(b,2.05,2.94))*1.12:lerp(1.12,.30,spring(b-3,10.5,5)),inf=b<2?0:.10+.9*inh*ph(b,2.02,2.3);
  U.uM.value=m;U.uI.value=inf;uT.uCo.value=ss(1.98,2.35,b);
  // impact: dip, rebound, ring wave
  const b_=max(b-.019,0),dip=-.055*exp(-3.6*b_)*sin(min(b_*26,PI/2)+max(b_-.0604,0)*17)*(b<1.6?1:0);U.uIm.value.set(ip[0],ip[1],dip,7);U.uIw.value.set(-.020*exp(-3.2*b_)*ph(b_,0,.03),1.6,16,b_*30);
  rig.position.set(...J);const sw=b<1?0:exp(-(b-1)*1.6)*sin((b-1)*7)*.05;rig.rotation.set(.015*sin(b*1.7)+sw*.5,(b<2?.10*sin(b*1.1+.4)*ph(b,.6,1.2)+sw:0)*(1-ph(b,2,2.2)),.014*sin(b*1.35)+sw*.3-(b<2?0:0));
  const yl=lerp(0,-.42,E.o5(ph(b,2,2.5)))-(b>3?.05*(1-exp(-(b-3)*5)):0);rig.position.y+=yl;
  B.rotation.y=PI*(1-(b<2?0:open))+pre*2;A.rotation.y=pre;B.position.z=-.012*(1-ph(b,2,2.05));B.visible=b>1.7;A.position.x=0;
  const mv=clamp(m,0,1.1),hA=MID(0),end=q=>[q*hA[0]*mv,hA[1]*mv,.10*mv];TR.set([.16*(1-mv),3.6,-.5*(1-mv)],[.05*(1-mv),2.1,-.1],[0,.9,.0],[0,-.005,.01]);BA.set([0,.02,.01],[-.02*mv,-.18*mv-.002,.03*mv],[-.14*mv,-.40*mv-.004,.08*mv],end(-1.02));BB.set([0,.02,.01],[.02*mv,-.18*mv-.002,.03*mv],[.14*mv,-.40*mv-.004,.08*mv],end(1.02));BA.visible=BB.visible=mv>.02;
  // light in the veins
  const go=b<1.2?.02+1.25*E.o2(ph(b,.0,1.05)):-1;U.uGo.value.set(go,1.25*(1-ph(b,.72,1.15)),lerp(9,3.2,ph(b,0,.6)),.12*(1-ph(b,.6,1.1)));
  const r1=b>2?lerp(-.1,1.5,E.o2(ph(b,2.02,2.9))):-1,r2=b>3.12;U.uRo.value.set(r2?lerp(1.05,-.05,E.ioS(ph(b,3.12,3.42))):r1,r2?0:.55*(1-ph(b,2.7,3.05)),4.5,.10);U.uCor.value.set(1,b<2?-.1:lerp(-.05,.98,E.o2(ph(b,2.02,2.85))),0,0);
  uT.uGl.value=.35*exp(-max(b-2,0)*4)*(b>2?1:0)+.45*exp(-pow((b-3.36)/.09,2));
  U.uBr.value=lerp(1,1.05,m)*(1+.25*(b>2?exp(-(b-2)*5):0))*(b>3?lerp(1,.62,ph(b,3,3.5)):1);
  // --- camera
  const p=E.ioS(pow(ph(b,0,1),.82))*.55+.45*E.o3(ph(b,0.02,1)),I=[J[0]+ip[0],J[1]+ip[1],J[2]+ip[2]];
  let tg,ps,fov=30,ap=0,fd,sx=0,up=[0,1,0];
  if(b<1){const d=exp(lerp(log(.52),log(7.4),p)),el=lerp(.235,PI/2,pow(p,1.15)),az=lerp(-.36,0,ss(0,.8,p));tg=v3([I[0]-.055,I[1]+.12,I[2]+.035],[0,-.12,0],pow(p,1.6));ps=[tg[0]+d*cos(el)*sin(az),tg[1]-d*cos(el)*cos(az),tg[2]+d*sin(el)];fov=lerp(34,30,p);up=[0,sin(el),cos(el)];fd=hypot(ps[0]-I[0],ps[1]-I[1],ps[2]-I[2]);ap=lerp(.0042,.05,pow(p,1.3))}
  else{const z=key(b,[[1,7.4],[1.8,7.18],[2.26,8.7,E.o4],[2.95,8.35,E.ioS],[3.12,8.72,E.o3],[3.45,8.6]]);const az=b<2?0:-.20*ss(2.0,2.4,b)+.42*E.ioS(ph(b,2.25,3.0))-.22*E.o3(ph(b,3.0,3.5));sx=lerp(.193,-.103,E.o4(ph(b,2,2.26)))*(1-ss(3.45,3.72,b));tg=[.06*sin((b-1)*.9),-.12+.04*(b-1),0];ps=[tg[0]*-2.2+z*sin(az),tg[1]+.12*(b-1)-.05,z*cos(az)];ap=.05;fd=z}
  // drop: touches at 0, sinks into the leaf; reborn at the fork, runs down the right lobe, falls
  D.set(0,-90,0,.05,0,[0,-1,0]);D.m.visible=false;hd.visible=false;const rd=.050;
  if(b<.17){const k=E.o3(ph(b,.019,.14)),q=1-ph(b,.06,.17);hd.visible=true;hd.position.set(I[0],I[1],I[2]+rd*lerp(.985,.2,k)+dip);hd.scale.set(rd*(1+.75*k)*q,rd*(1+.75*k)*q,rd*lerp(1,.18,k)*q+1e-5)}
  const T0=3.42,T1=3.66;let dp=null;if(b>3.40){const w=pow(ph(b,T0,T1),1.9);let q=lobeAt(1,.0,min(w,1));q=[q[0]+J[0],q[1]+J[1]+yl,q[2]+J[2]+.045];const f=max(b-T1,0),tp=q;const y=tp[1]-1.2*f-26*f*f;dp=[tp[0],y,tp[2]];const rr=.062*E.o3(ph(b,3.40,3.47));D.set(dp[0],dp[1],dp[2],rr,clamp(.25+w*.5+f*4,0,.9)*ph(b,3.44,3.5),[0,-1,0])}
  if(b>3.45&&dp){const k=E.ioS(ph(b,3.45,3.72)),c=[dp[0],dp[1]-.0,dp[2]+3.0];tg=v3(tg,[dp[0],dp[1]+.22*(1-ph(b,3.66,3.8)),dp[2]],k);ps=v3(ps,c,k);ap=lerp(.05,.04,k);fd=lerp(fd,ps[2]-dp[2],k)}
  if(b<1)sx=.193*E.ioS(ph(b,.55,1)); // the leaf makes room for its word
  e.look(ps,tg,fov,{ap,fd,up,roll:0,sx});
  // --- words
  const zW=-1.0;{const cz=7.3,P1=atPx(318,812,zW,cz),P2=atPx(222+198,650,zW,8.5),k=slam(b-1,.15,.05),k2=b<2?0:spring(b-2,11,6.5),em1=800*P1[3],em2=300*P2[3],out=E.i3(ph(b,3.02,3.42)),bl=b>3?1-exp(-(b-3)*7):0;
   const z=lerp(-34,zW,k);wl.put(P1[0],P1[1],z,b<.84?0:em1,0,0);if(b>=2){const o=wl.g.position.clone(),q=stick(e,wl,222-bl*26-out*900,660-out*60,9.5,300,-.09*bl-out*.5);const kk=E.o4(ph(b,2,2.28)),ks=E.o4(ph(b,2,2.17));wl.g.position.set(lerp(o.x,q[0],kk),lerp(o.y,q[1],kk),lerp(o.z,q[2],min(kk,1)));wl.g.scale.setScalar(lerp(em1,q[3],ks))}
   const sm=wl.mark(1,'s'),h=sm.userData.home,l=bounce(b-1.07,.17);sm.position.set(h.x+(1-min(l,1))*.10,h.y+(1-l)*1.1,h.z);sm.rotation.z=(1-l)*1.6+.10*exp(-max(b-1.07,0)*5)*sin((b-1.07)*24);sm.visible=b>.90;
   const Q=atPx(1500+198,650,zW,8.5),j=slam(b-2,.13,.05),em=300*Q[3];if(b<1.86)wp.g.visible=false;else stick(e,wp,1500+(1-j)*1500+bl*22+out*1100,660-out*50,9.5,300,.07*bl+out*.45);
   const ld=(i,g,t0,T1,dx,rr)=>{const o=wp.mark(i,g);if(!o)return;const h=o.userData.home,l=bounce(b-t0,T1);o.position.set(h.x+(1-min(l,1))*dx,h.y+(1-l)*1.0,h.z);o.rotation.z=(1-l)*rr;o.visible=b>t0-T1};ld(2,'m',2.05,.12,-.1,-.8);ld(2,'o',2.12,.14,.25,2.4);ld(3,'t',2.17,.13,.12,0);
   // through the blade
   const S=wl.g.scale.x,wx=wl.g.position.x,wy=wl.g.position.y,hh=320/300*S,ww=512/300*S;U.uWa.value=b>.86&&b<2.6?1:0;U.uWz.value=wl.g.position.z+.1;U.uWo.value.set(wx-ww/2,wy-(320-268)/300*S,1/ww,1/hh)}
  // --- crown
  for(let i=0;i<NC;i++){const a=i/NC*TAU+rnd(i)*.25,r=rnd(i+50),sp=.55+.5*r,t=b*(.8+.3*r),vz=1.35+1.1*rnd(i+90),g=5.2,x=I[0]+cos(a)*(.045+sp*t),y=I[1]+sin(a)*(.045+sp*t),z=I[2]+.012+vz*t-g*t*t,sc=.0030+.0085*pow(rnd(i+20),2.2),al=b<.9&&t>0?min(1,t*30)*(z>I[2]-.3?1:0):0;cr.set(i,x,y,z,sc*al)}cr.m.visible=b<.9;if(cr.m.visible)cr.done();
  dew.m.visible=b<1.7;if(dew.m.visible){for(let i=0;i<ND;i++){const q=DW[i],r=hypot(q[0]-ip[0],q[1]-ip[1]),t=max(b-r*.16,0),j=q[4]>.35?1:.0,hz=j*(.75*t-3.2*t*t),z=q[2]+(hz>0?hz:0)+dip*exp(-r*r*7);const sq=1;dew.set(i,J[0]+q[0]+(hz>0?(q[0]-ip[0])*.35*t:(q[0]-ip[0])*.05*j),J[1]+q[1],J[2]+z+q[3]*.5,q[3],q[3],q[3]*.78)}dew.done()}
  hair.mesh.visible=b<1.4;hair.u.uHa.value=1;
  // motes in the beam
  {const near=b<1?1-p:0,R=b>3.45?ph(b,3.45,3.7):0;for(let i=0;i<NM;i++){const a=rnd(i),c=rnd(i+400),f=rnd(i+800);let x=(a-.5)*8+.25*sin(b*.8+i),y=(c-.5)*5.5+.2*sin(b*.6+i*1.7)+.15*b,z=-3+6.0*f,q=.006+.012*pow(rnd(i+1200),3);if(i<150){x=I[0]+(a-.5)*1.5+.04*sin(b*1.1+i);y=I[1]+c*2.2-.3;z=I[2]+.06+f*.75+.03*b;q=.0016+.0022*rnd(i+1200);if(b>.7)q*=1-ph(b,.7,.9)}else if(b<.35)q*=.0;if(b>3.5&&i>=150){y=ps[1]+((c-.5)*5.5+(b-3.5)*0)}mo.set(i,x,y,z,q*(b>3.62?0:1))}mo.done()}
  // the breath
  po.m.visible=b>2.99&&b<3.62;if(po.m.visible){const t=b-3+.004;for(let i=0;i<NPp;i++){const s=i%2?1:-1,u=(rnd(i)*2-1)*.8,v=.08+.86*rnd(i+700),q=lungP(s,u,v),k=1-exp(-t*(3.2+2*rnd(i+300))),dz=(2.2+6.6*pow(rnd(i+900),1.3)),x=q[0]*(1+k*(.7+.9*rnd(i+31)))+.25*sin(i+t*5)*k,y=J[1]+yl+q[1]+k*(.35+.9*(rnd(i+77)-.35))+(q[1]+1)*k*.5,z=.25+dz*k,r=(.007+.020*pow(rnd(i+555),4))*min(1,t*14)*(1-ph(b,3.40,3.60));po.set(i,x,y,z,r)}po.done()}
  // --- light
  const lt=ss(.05,.85,b);const dir=v3([.10,1,-.40],[.34,.50,-1],lt),L=hypot(...dir);bk.u.uS.value.set(dir[0]/L,dir[1]/L,dir[2]/L);
  const dk=ph(b,3.45,3.72);bk.u.uG.value=lerp(lerp(.95,.55,lt),0,dk);bk.u.uK.value=lerp(lerp(.5,1.0,lt),.05,dk);bk.u.uBase.value.set(.0012,.0032,.0022);
  Object.assign(e.light,{dir,soft:.05,key:lerp(lerp(3.0,3.0,lt),1.9,dk),sky:0,amb:lerp(.34,.30,lt),keyC:'#ffe2a6',skyC:'#a9d8c4',bg:'#020604',F:{x:0,y:0,z:0,r:4,d:14}});
  Object.assign(e.post,{bloom:lerp(lerp(.16,.50,ss(.02,.12,b)),.24,ss(1.9,2.1,b)),th:lerp(.92,1.05,ss(1.9,2.1,b)),vg:.30,gr:.024,ray:lerp(lerp(.50,.28,lt),.14,ss(1.9,2.1,b))*(1-dk),rth:.55,rl:.85});const sp=e.proj(ps[0]+dir[0]*50,ps[1]+dir[1]*50,ps[2]+dir[2]*50);e.post.rx=clamp(sp[0],-600,2500);e.post.ry=clamp(sp[1],-900,1900);
  return true}}};
