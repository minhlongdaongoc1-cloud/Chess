// The bird whose wings are forests. Bird space: x = right wing, y up, z back (it flies towards -z). Posed on the CPU once per sub-frame.
import {T,C,E,lin,mixc,clamp,lerp,ph,rnd,noise1,mesh,shared} from './engine.js';
import {rng,scatter} from './kit.js';
import {cm,ss,crv,N0} from './c_lib.js';
import {Forest,atlas,MIST} from './c_trees.js';
const {sin,cos,PI,abs,max,min,floor,hypot,sqrt,atan2,exp,pow,sign,tan}=Math;
// where the two words stand on the right wing: middle, text direction, view direction, half width
export const WZ={C:[22.0,1.2],T:[.436,.90],V:[.90,-.436],w:9.6};export const glade=(x,z,big)=>{const a=(x-WZ.C[0])*WZ.T[0]+(z-WZ.C[1])*WZ.T[1],d=(x-WZ.C[0])*WZ.V[0]+(z-WZ.C[1])*WZ.V[1];return abs(a)<WZ.w+(big?1:0)&&d<(big?1.6:.9)&&d>(big?-7.5:-3.4)-.5*sin(a*1.3)};
export const SM=46,NJ=46;                                     // half span along the bone line, samples
const cu=(x,k)=>crv(x,k.map(([a,v])=>[a,[v]]))[0];            // smooth curve through [x,y] pairs
// ---------------------------------------------------------------- plan of the right wing (X along the span, Z chord, straight reference axis Z=0)
const LE=[[0,-3.6],[4,-4.3],[9,-4.6],[14,-5.4],[19,-7.6],[23,-9.0],[27,-8.6],[31,-6.9],[34,-5.2]],CO=[[0,5.2],[5,5.4],[11,5.2],[17,3.3],[22,.9],[27,-1.2],[31,-3.2],[34,-4.9]],BN=[[0,-.6],[6,.8],[11,1.2],[17,-1.6],[22,-4.6],[27,-5.4],[33,-5.2]];
export const le=x=>cu(x,LE),co=x=>cu(x,CO),bn=x=>cu(x,BN);
// flight feathers: base, direction (from +X towards +Z), length, width. 10 primaries, 13 secondaries, 5 tertials
export const FEA=(()=>{const L=[];const add=(x,z,a,l,w,kind,i)=>L.push({x,z,a:a*PI/180,l,w,kind,i});
 [2,11,20,29,37.5,46,54,61.5,68.5,75].forEach((a,i)=>{const t=i/9;add(lerp(32.4,21.5,t),bn(lerp(32.4,21.5,t))+lerp(.2,2.2,t),a,[13.6,15.2,16.2,16.8,16.9,16.6,15.9,15.0,14.2,13.4][i],2.25+.25*sin(t*3),0,i)});
 for(let i=0;i<13;i++){const t=(i+.6)/13,x=lerp(20.6,4.6,t);add(x,bn(x)+1.2,lerp(79,95,t),lerp(12.6,12.0,t)+.5*sin(t*PI),2.15,1,10+i)}
 for(let i=0;i<4;i++){const t=i/3,x=lerp(3.6,.4,t);add(x,bn(x)+1.5,lerp(96,101,t),lerp(11.2,9.4,t),2.0,2,23+i)}return L})();
export const wid=u=>sqrt(clamp(u*7))*(u<.72?1:sqrt(max(0,1-((u-.72)/.285)**2.4)));                        // outline of a feather
export const fpt=(f,u,s)=>{const c=cos(f.a),n=sin(f.a),bend=(f.kind?.9:1.7)*u*u*(f.kind?.5:1),d=f.l*u,w=f.w*.5*wid(u)*(f.kind?1:1-.22*ss(.35,.8,u))*s;return[f.x+c*d-n*w-n*bend*.6,f.z+n*d+c*w+c*bend*.6]};      // plan position; s -1 (leading) .. 1 (trailing)
export const fh=(f,u,s)=>-.35+.42*s*-1*(.35+.65*u)-.16*s*s-(f.kind?0:.25*(f.i%2)*u);                 // height above the wing plane: tilted like shingles, slightly arched
// ---------------------------------------------------------------- wing beat. fl: 1 = up, -1 = down; the down-stroke starts on the beat
const fl0=t=>{const p=t-floor(t),d=.44;if(p<d){const x=p/d;return 1-2*(1-pow(1-x,2.3))}const u=(p-d)/(1-d);return-cos(PI*u)};
export const fl=t=>(fl0(t-.03)+2*fl0(t-.01)+2*fl0(t+.01)+fl0(t+.03))/6;
export class Pose{constructor(){this.A=new Float32Array((NJ+1)*8);this.by=0;this.root=[1.5,1.1,-.2]}
 // b beat, amp 0..1.2 size of the beat, fold 0..1 wings swept back and closed, glide 0..1
 set(b,amp=1,fold=0,o={}){const A=this.A;let x=this.root[0],y=this.root[1],z=this.root[2];this.b=b;this.fold=fold;this.amp=amp;const dih=o.dih??0;
  for(let j=0;j<=NJ;j++){const q=j/NJ,lag=.03+.27*pow(q,1.25),v=fl(b-lag),ve=clamp((fl(b-lag-.03)-fl(b-lag+.03))*2.6,-1,1);
   const phi=((8+dih-22*q*q)+(19+17*q)*amp*v-6*amp*q*(1-v))*(1-.75*fold)*PI/180,psi=(fold*(38+92*ss(.05,.62,q))+amp*7*ss(.35,.9,q)*(.5-.5*v))*PI/180;
   A.set([x,y,z,phi,psi,(.04+.26*q)*ve*amp,ve*amp,v],j*8);const h=SM/NJ;x+=cos(psi)*cos(phi)*h;y+=cos(psi)*sin(phi)*h;z+=sin(psi)*h}
  this.by=-1.5*amp*fl(b-.16);return this}
 // plan (X,Z) + height h -> bird space. out: px,py,pz,nx,ny,nz
 at(side,X,Z,h,out,o=0){const A=this.A,f=clamp(X/SM*NJ,0,NJ-.001),j=f|0,t=f-j,k=j*8,g=i=>A[k+i]+(A[k+8+i]-A[k+i])*t,ph=g(3),ps=g(4),tw=g(5),ve=g(6),cf=cos(ph),sf=sin(ph),cp=cos(ps),sp=sin(ps);
  const zz=min(max(Z-1,0)/12,1.4),za=abs(Z),zc=min(za,13),H=h+clamp(Z,-16,16)*tw+1.5*ve*zz*zz-.0063*zc*zc-(za>13?(za-13)*.05:0),c0=-sp*cf,c1=-sp*sf,c2=cp,n0=-sf,n1=cf;const sl=tw+3*ve*zz/12-.0126*clamp(Z,-13,13);const xx=X>SM?X-SM:X<0?X:0;
  out[o]=side*(g(0)+c0*Z+n0*H+cp*cf*xx);out[o+1]=g(1)+c1*Z+n1*H+this.by+cp*sf*xx;out[o+2]=g(2)+c2*Z+sp*xx;let a=n0-c0*sl,b=n1-c1*sl,c=-c2*sl;const l=1/hypot(a,b,c);out[o+3]=side*a*l;out[o+4]=b*l;out[o+5]=c*l}}
// ---------------------------------------------------------------- body: spine curve and radii, z from the tail root (+10) to the head (-19)
const AX=[[-21.2,4.95],[-20.4,5.15],[-19.2,5.25],[-17.8,4.95],[-16.2,4.05],[-14.4,2.75],[-12.4,1.45],[-9.6,.55],[-5,.1],[2,-.1],[7,.1],[11,.4]],RA=[[-21.2,.30],[-20.7,.74],[-19.9,1.10],[-19,1.20],[-18,1.02],[-16.9,.80],[-15.4,.82],[-13.6,1.06],[-11.6,1.66],[-9.2,2.55],[-6.5,3.35],[-2.5,3.75],[1.5,3.35],[6,2.15],[9.5,1.3],[11,.55]];
export const ay=z=>cu(z,AX),ra=z=>cu(z,RA);
// neck and head turn: P.yaw (rad, + = to its right), P.nod. rotates a point and its normal that belong to the station z of the spine
const turn=(P,z,o,k)=>{const w=P.yaw||0,u=P.nod||0;if(z>-9.5||!w&&!u)return;const t=clamp((-9.5-z)/7.5),rot=(a,cx,cz)=>{const c=cos(a),s=sin(a),x=o[k]-cx,q=o[k+2]-cz;o[k]=cx+x*c-q*s;o[k+2]=cz+x*s+q*c;const n=o[k+3],m=o[k+5];o[k+3]=n*c-m*s;o[k+5]=n*s+m*c};const hd=ss(-16.6,-18.4,z);
 if(w){const a=w*.42*t*t;rot(a,0,-9.5);if(hd>0){const pz=-17.3+9.5,px=-pz*sin(w*.42),qz=-9.5+pz*cos(w*.42);rot(w*.58*hd,px,qz)}}if(u&&hd>0){o[k+1]+=u*hd*(z+17.3)*-1}};
export const body=(P,z,th,h,out,o=0)=>{const r=ra(z),e=.05,dr=(ra(z+e)-ra(z-e))/(2*e),dy=(ay(z+e)-ay(z-e))/(2*e),c=cos(th),s=sin(th),fx=lerp(1.12,.86,ss(-12,-18,z)),X=c*fx,Y=s*lerp(.92,1.12,ss(-10,-14,z)),rr=r+h;out[o]=X*rr;out[o+1]=ay(z)+Y*rr+P.by*lerp(1,.55,clamp((-10-z)/8));out[o+2]=z-dy*s*rr*.55*ss(-9,-12,z)*-1;let a=c/fx,b=s,q=-dr-dy*s;const l=1/hypot(a,b,q);out[o+3]=a*l;out[o+4]=b*l;out[o+5]=q*l;turn(P,z,out,o)};
export const headPt=(P,x,y,z,out,o=0,n=[0,1,0])=>{out[o]=x;out[o+1]=y+P.by*.55;out[o+2]=z;out[o+3]=n[0];out[o+4]=n[1];out[o+5]=n[2];turn(P,min(z,-18.6),out,o)};
// tail: a fan of 9 long feathers
export const TAIL=Array.from({length:9},(_,i)=>{const t=i/8*2-1;return{x:t*.9,z:8.2,a:(90-t*30)*PI/180,l:17-5.2*abs(t)**1.4,w:2.35,kind:1,i:i+40,tail:1,t}});
export const tailAt=(P,X,Z,h,out,o=0)=>{const d=max(Z-8,0),y=.35+.03*d-.012*d*d*.4+P.by*(1-.03*d)-.10*abs(X)+.05*d*sin(P.b*6.283-2.2)*P.amp+h;out[o]=X;out[o+1]=y;out[o+2]=Z;out[o+3]=.1*sign(X);out[o+4]=.99;out[o+5]=0};
// ---------------------------------------------------------------- the whole bird
export const GRN=['#1F4A1E','#2C6326','#3F7A2A','#5B9032','#87A93A','#B5BE4A'];
export function bird(eng,o={}){const A=atlas(eng.R),P=new Pose(),R=rng(11),N=N0(),G=new T.Group(),plan=[],bod=[],tal=[],crs=[];
 const pick=(t,v)=>{const x=clamp(t*4.6+(R()-.5)*1.5,0,4.99),i=floor(x);return mixc(GRN[i],GRN[i+1],x-i).multiplyScalar(v*(.72+.5*R()))};
 // coverts: rainforest. giants, middle storey, small ones; a river along the wing bone stays free
 const inC=(x,z)=>{const X=x,Z=z-10;return X>.2&&X<33.6&&Z>le(X)+.15&&Z<co(X)-.1&&abs(Z-bn(X)-.35*sin(X*.9))>.17+.10*sin(X*1.7)};
 for(const[r,sd,sc,lo]of[[2.5,5,.86,1],[.80,6,.50,0],[.50,7,.30,0],[.34,8,.255,0]]){for(const[x,z]of scatter(34,20,r,inC,sd)){const Z=z-10,c=(Z-le(x))/(co(x)-le(x)),n=N.at(x*.031,Z*.031),edge=ss(.74,1,c);const s=sc*(.78+.5*R()*(lo?1:.8))*(1-.25*ss(24,34,x))*(glade(x,Z)?.82:1);
   if(!lo&&R()<.05||r>.6&&glade(x,Z,1)||r<.4&&!glade(x,Z,1))continue;const low=glade(x,Z,1),k=R(),kd=low?(R()<.6?1:0):lo?(k<.55?3:k<.8?4:0):k<.34?0:k<.60?1:k<.74?2:k<.80?4:k<.89?5:k<.97?6:7,fw=edge>.55&&R()<.30||R()<.012;
   plan.push({X:x,Z,h:-.12,s,kd,ys:.9+.3*R(),col:fw?mixc('#E2672F','#F6B84A',R()*R()).multiplyScalar(.95):pick(.10+.75*n*.8+.22*edge,lo?.95:1),y:R()*6.283})}}
 // feathers: trees planted in rows like the barbs, both sides of a clear shaft; lighter towards the tips
 const FLM=()=>{const k=R();return k<.62?mixc('#D9481F','#F0722E',R()):k<.86?mixc('#F0802C','#FFC64A',R()):mixc('#F4B9B0','#FFF1E6',R())};
 for(const f of[...FEA,...TAIL]){const L=f.tail?tal:plan,u0=f.tail?.0:f.kind==0?.16:.30,sd0=f.i*3.7;for(const sd of[-1,1])for(let m=0;m<4;m++){let u=u0+R()*.02;const d0=[.20,.50,.80,1.06][m];while(u<.992){const W=f.w*.5*wid(u),tip=ss(.45,1,u),n=N.at(u*.9+sd0,sd0*.31+m*.05),big=m==0?1.28:m==1?1:.80;let s0=(.150+.115*R()+.10*n)*big*(1-.42*tip);u+=(s0*lerp(1.55,1.25,R())+.02)/f.l*(m==0?1:1.05);
   const d=d0*(1+.10*(R()-.5))*lerp(1,.80,tip);if(d>W-.03||R()<.05+.06*tip)continue;const uu=u+(d*.62+(R()-.5)*.10)/f.l,s=sd*min(1,d/max(W,.05));if(uu>.995)continue;const[X,Z]=fpt(f,uu,s);if(!f.tail&&Z<co(X)-.3&&X<33.6)continue;
   const eye=f.tail?ss(.13,.03,abs(uu-.86)):0,fl=R()<eye*.75||R()<.006||(!f.tail&&uu<.40&&R()<.10);const k=R();
   L.push({X,Z,h:fh(f,uu,s)-.05+.10*(m==0),s:s0*(fl?1.15:1),kd:fl?(R()<.5?4:0):k<.42?1:k<.66?0:k<.80?2:k<.93?6:7,ys:(m==0?1.25:.95)+.35*R(),col:fl?FLM():pick(clamp(.20+.50*n+.50*tip+(sd<0?.08:-.05)),lerp(.95,1.1,tip)),y:R()*6.283,f,u:uu,s})}}}
 // a hem of low shrubs hides the ledge between the arm and the feather bases
 for(let X=2.5;X<33.4;X+=.21)[0,-.28,-.62].forEach((h,k)=>{if(R()<.10)return;plan.push({X:X+.12*R(),Z:co(X)+[-.16,.08,.26][k]+.16*(R()-.5),h:h-.08*R(),s:(.27+.18*R())*(1-.2*X/34),kd:R()<.5?1:R()<.6?0:6,ys:.95,col:pick(.18+.5*R(),.95),y:R()*6.28})});
 for(let X=.6;X<34;X+=.24)for(const h of[0,-.45,-.95]){if(R()<.12+(h<-.6?.35:0)||h<-.2&&X>30)continue;const q=lerp(1.0,.35,X/34);plan.push({X:X+.1*R(),Z:le(X)+.10-.10*h*q+.12*R(),h:h*q-.10*R(),s:(.24+.17*R())*(1-.25*X/34),kd:R()<.5?1:R()<.5?0:6,ys:.9,col:R()<.03?FLM():pick(.15+.5*R(),.9),y:R()*6.28,edge:1})}
 // body: the same rainforest in three storeys; trees grow towards the light, bushes hang from the belly
 for(const[r,sd,big]of[[1.02,23,2],[.56,22,1],[.30,21,0]]){const w=26;for(const[a,v]of scatter(32,w,r,()=>true,sd)){const z=-20.9+a,q=ra(z),t=(v-w/2)/max(q*1.05,.3);if(abs(t)>PI||z>10.6)continue;const n=N.at(z*.035,t*.09+.3),neck=ss(-9,-13,z),head=ss(-17.2,-18.4,z),side=abs(t)/PI;if(big&&(neck>.55||side>.5)||big==1&&head>.3)continue;
   const s=(big==2?lerp(.74,.40,neck):big==1?lerp(.46,.30,neck):lerp(.27,lerp(.21,.185,head),neck))*(.78+.55*R()*R()+.18*n)*(1-.25*ss(5,11,z))*(1-.22*ss(.55,.9,side));
   bod.push({z,th:PI/2+t,h:-.10*(1-head)-.02,s,up:(1-side*1.6)*lerp(.85,.15,neck),kd:big==2?(R()<.5?3:R()<.6?1:2):R()<.45?1:R()<.55?0:R()<.7?2:6,ys:.9+.45*R(),col:R()<(big?.035:.008)*(1-head)?FLM():pick(clamp(.06+.78*n+.10*neck+.10*(1-side)),lerp(1,1.12,neck)*lerp(1,.72,ss(.5,1,side))),y:R()*6.283})}}
 // crest: seven plumes of flame trees, each on its own quill
 const PLM=[-1.15,-.72,-.34,0,.34,.72,1.15].map((a,i)=>({a,l:3.9-1.15*abs(a)**1.3,at:(q,o={})=>{const h=.92+ (3.9-1.15*abs(a)**1.3)*sin(q*1.45)*.82,z=-19.75+(3.9-1.15*abs(a)**1.3)*(1-cos(q*1.45))*1.05+.25*q;return[sin(a*.62)*h*(1+.12*q),5.22+cos(a*.62)*h*.92-.35*q*q,z]}}));
 PLM.forEach(p=>{const n=13;for(let i=0;i<n;i++){const q=.10+.90*(i+.3*R())/n,[x,y,z]=p.at(q);crs.push({x:x+(R()-.5)*.10,y:y-.16,z:z+(R()-.5)*.10,s:lerp(.17,.27,sin(q*PI*.75))*(.8+.45*R()),kd:R()<.7?1:0,ys:1,col:mixc(q<.3?'#8E1F14':'#CF3A1A',q>.80?'#FFD061':'#F47A2A',clamp(q*.9+.35*R()-.1))})}});
 for(const s of[-1,1])for(let i=0;i<15;i++){const a=i/15*6.283,up=max(0,sin(a));crs.push({x:s*(.80+.10*up),y:5.55+.36*sin(a)-.10,z:-19.9+.40*cos(a),s:.115+.07*up,kd:1,ys:1,out:s,col:mixc('#3F7A2A','#9CB84A',R()*.7+.3*up)})}
 const n2=plan.length*2+bod.length+tal.length+crs.length,F=new Forest(n2,A,{cut:2200,near:3});const ids=[[],[]];
 for(const s of[0,1])for(const p of plan)ids[s].push(F.add(p.s,p.y+s*2,p.kd,p.col,p.ys));const b0=F.k;for(const p of bod)F.add(p.s,p.y,p.kd,p.col,p.ys);const t0=F.k;for(const p of tal)F.add(p.s,p.y,p.kd,p.col,p.ys);const h0=F.k;for(const p of crs)F.add(p.s,p.y,p.kd,p.col,p.ys);F.build();G.add(F.g);
 // ---- ground under the trees: coverts as a closed thin aerofoil, feathers and tail as blades, body as a skin
 const V=[],ix=[],uv=[],ad=(v,t,a,b=0)=>{V.push(v);uv.push(t,a);return V.length-1};const NX=36,NZ=7;
 for(const side of[1,-1]){const b=V.length;for(let i=0;i<=NX;i++){const X=i/NX*33.8,a=le(X),c=co(X)+.35;for(let k=0;k<2;k++)for(let j=0;j<=NZ;j++){const q=j/NZ,Z=lerp(a,c,q),th=(k?-1:.0)*sin(PI*pow(q,.55))*lerp(1.7,.4,X/34);ad([side,X,Z,th-(k?.02:0)],k?1:0,Z-bn(X)-.35*sin(X*.9))}}
  const w=(NZ+1)*2;for(let i=0;i<NX;i++)for(let k=0;k<2;k++)for(let j=0;j<NZ;j++){const p=b+i*w+k*(NZ+1)+j,q=p+w;(side>0)==(k==0)?ix.push(p,p+1,q,p+1,q+1,q):ix.push(p,q,p+1,p+1,q,q+1)}
  for(const f of FEA){const b=V.length,NU=13,NS=4;for(let i=0;i<=NU;i++)for(let j=0;j<=NS;j++){const u=.02+.98*i/NU,s=j/NS*2-1,[X,Z]=fpt(f,u,s*.97);ad([side,X,Z,fh(f,u,s)],2+u*.99,s)}for(let i=0;i<NU;i++)for(let j=0;j<NS;j++){const p=b+i*(NS+1)+j,q=p+NS+1;side>0?ix.push(p,p+1,q,p+1,q+1,q):ix.push(p,q,p+1,p+1,q,q+1)}}}
 const tb=V.length;for(const f of TAIL){const b=V.length,NU=12,NS=4;for(let i=0;i<=NU;i++)for(let j=0;j<=NS;j++){const u=i/NU,s=j/NS*2-1,[X,Z]=fpt(f,u,s*.97);ad([0,X,Z,fh(f,u,s)],2+u*.99,s)}for(let i=0;i<NU;i++)for(let j=0;j<NS;j++){const p=b+i*(NS+1)+j,q=p+NS+1;ix.push(p,p+1,q,p+1,q+1,q)}}
 const bb=V.length,BZ=44,BT=22;for(let i=0;i<=BZ;i++)for(let j=0;j<=BT;j++)ad([2,lerp(-21.2,11,i/BZ),j/BT*2*PI,-.05],4,sin(j/BT*2*PI));for(let i=0;i<BZ;i++)for(let j=0;j<BT;j++){const p=bb+i*(BT+1)+j,q=p+BT+1;ix.push(p,q,p+1,p+1,q,q+1)}
 const n=V.length,g=new T.BufferGeometry(),pa=new T.BufferAttribute(new Float32Array(n*3),3),na=new T.BufferAttribute(new Float32Array(n*3),3);pa.setUsage(T.DynamicDrawUsage);na.setUsage(T.DynamicDrawUsage);g.setAttribute('position',pa);g.setAttribute('normal',na);g.setAttribute('uv',new T.Float32BufferAttribute(uv,2));g.setAttribute('aQ',new T.Float32BufferAttribute(V.flatMap(v=>[v[1],v[2]]),2));g.setIndex(ix);
 const skin=mesh(g,cm({side:T.DoubleSide,uniforms:{...F.U},decl:'uniform sampler2D tN;uniform float uT,uMist,uMh;uniform vec3 uMistC;varying vec2 vQ;',vdecl:'attribute vec2 aQ;',vert:'P=p;N=nn;vQ=aQ;',
  frag:`float ty=vU.x;if(ty>3.5)n=normalize(vN);vec4 t1=texture2D(tN,vQ*.11),t2=texture2D(tN,vQ*.37+.3);vec3 alb,Nn=n;float gl=0.;bool under=ty>.5&&ty<1.5||(ty>=2.&&ty<3.&&!gl_FrontFacing);bool belly=ty>3.5;
if(under){float r=abs(t1.g-.5)*2.;alb=mix(vec3(.23,.085,.04),vec3(.42,.20,.09),t1.r)*(.55+.7*t2.a);if(ty>=2.&&ty<3.){float a=abs(vU.y);float vn=smoothstep(.16,.5,abs(fract(fract(ty)*17.-a*1.5)-.5));alb=mix(vec3(.10,.17,.035),vec3(.16,.10,.045),.35)*(.6+.6*t2.a)*(1.15-.35*a);float qu=smoothstep(.13,.04,a);alb=mix(alb,vec3(.42,.27,.12),qu);float tl=max(-dot(n,uL),0.)+.12;gT=mix(vec3(.26,.40,.035),vec3(.55,.50,.05),fract(ty)*fract(ty))*(.35+.75*t1.r)*(.55+.45*vn)*(1.-.85*qu);c=lit(vP,n,V,alb,.8,.35)+gT*uKeyC*uKey*tl*(1.+1.6*pow(max(dot(-V,uL),0.),3.));}else if(ty<1.5){vec2 g=vec2(vQ.x*1.15,(vQ.y+vQ.x*.10)*.62);float best=0.,qu=0.,hh=0.;for(int k=0;k<2;k++){float rw=floor(g.y)-float(k),cx=g.x+rw*.5;vec2 f=vec2(fract(cx)-.5,g.y-rw);float w=.56*sqrt(clamp(1.-pow(abs(f.y-.62)/.98,2.),0.,1.));if(abs(f.x)<w){best=1.;qu=smoothstep(.055,.01,abs(f.x));hh=f.y;n=normalize(n+vec3(f.x*1.3,0.,.25));break;}}
alb=mix(vec3(.050,.040,.018),vec3(.16,.19,.045),clamp(hh*.6+.35*t1.r-.15,0.,1.))*(.55+.7*t2.a)*(.45+.55*smoothstep(0.,.5,hh));alb=mix(alb,vec3(.34,.24,.11),qu*.8);c=lit(vP,n,V,alb,.75,.4)+vec3(.20,.28,.03)*uKeyC*uKey*.10*smoothstep(.3,1.4,hh);}else{n=normalize(n+(t2.rgb-.45)*.8);c=lit(vP,n,V,alb,.8,.35);}}
else{alb=mix(vec3(.010,.030,.014),vec3(.035,.075,.022),t2.r);float hn=belly?1.-smoothstep(-14.5,-9.,vQ.x):0.;if(belly)alb=mix(alb,mix(vec3(.05,.10,.022),vec3(.060,.135,.026)*(.45+.95*t2.a)*(.7+.6*t1.r),hn),.55+.45*hn);float w=ty<.5?smoothstep(.26,.18,abs(vU.y+.16*(t2.r-.5))):0.;c=lit(vP,n,V,alb,.35+.5*hn,.2+.2*hn);
if(w>0.){vec3 r=reflect(-V,normalize(n+vec3(t2.a-.5,0.,t1.a-.5)*.25));vec3 wc=skyc(vec3(r.x,max(r.y,.02),r.z))*.95+vec3(.02,.06,.05);c=mix(c,wc,w);}}
${MIST('0.')}m*=under?0.:smoothstep(.45,.8,Nn.y);c=mix(c,uMistC*mg,m);`}));skin.renderOrder=5;G.add(skin);
 // beak and eye
 const bk=(()=>{const p=[],q=[],nU=14,nT=10;for(let i=0;i<=nU;i++){const u=i/nU,r=.47*pow(1-u,.62)*(1-.18*u)+.015,z=-20.35-5.4*u,y=5.05+.28*u-1.15*u*u;for(let j=0;j<=nT;j++){const a=j/nT*2*PI;p.push(cos(a)*r*.62,y+sin(a)*r,z)}}for(let i=0;i<nU;i++)for(let j=0;j<nT;j++){const a=i*(nT+1)+j,b=a+nT+1;q.push(a,b,a+1,a+1,b,b+1)}const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setIndex(q);g.computeVertexNormals();g.setAttribute('uv',new T.Float32BufferAttribute(p.flatMap((v,i)=>i%3?[]:[0,0]),2));return g})();
 const beak=mesh(bk,cm({side:T.DoubleSide,uniforms:{uOff:{value:new T.Vector3()}},decl:'uniform vec3 uOff;',vert:'P=(modelMatrix*vec4(p,1.)).xyz;N=mat3(modelMatrix)*nn;',frag:'float u=(-20.35-vL.z)/5.4;vec3 a=mix(vec3(.62,.36,.10),vec3(.09,.05,.035),smoothstep(.25,1.,u));a*=.92+.10*sin(vL.z*7.+vL.y*3.);a*=.75+.35*smoothstep(-.4,.4,n.y);c=lit(vP,n,V,a,.8,.3);c+=uKeyC*uKey*.25*pow(max(dot(reflect(-V,n),uL),0.),30.);'}));
 const eye=[-1,1].map(s=>{const m=mesh(new T.SphereGeometry(.345,22,16),cm({frag:'float ax=abs(n.x);float ir=smoothstep(.60,.70,ax)*(1.-smoothstep(.90,.93,ax));c=mix(vec3(.020,.010,.005),vec3(.20,.075,.018)*(.6+.9*max(n.y*.6+.4,0.)),ir)*(uAmb*.9+uKey*.55);vec3 h=normalize(V+vec3(0.,.55,0.));c+=vec3(1.,.66,.20)*1.5*smoothstep(.972,.984,dot(n,h));c*=smoothstep(.72,.45,n.y);'}));m.position.set(s*.76,5.55,-19.9);m.userData.s=s;return m});
 const qg=(()=>{const p=[],ix=[],nU=12;PLM.forEach(f=>{for(let i=0;i<=nU;i++){const q=i/nU,[x,y,z]=f.at(q),[X,Y,Z]=f.at(q+.02),w=.085*(1-.75*q);const t=[X-x,Y-y,Z-z],l=hypot(...t);for(let j=0;j<3;j++){const a=j/3*6.283;p.push(x+cos(a)*w,y+sin(a)*w*t[2]/l,z-sin(a)*w*t[1]/l)}if(i<nU){const b=p.length/3-3;for(let j=0;j<3;j++){const c=b+j,d=b+(j+1)%3;ix.push(c,c+3,d,d,c+3,d+3)}}}});const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setIndex(ix);g.computeVertexNormals();g.setAttribute('uv',new T.Float32BufferAttribute(new Float32Array(p.length/3*2),2));return g})();
 const quills=mesh(qg,cm({side:T.DoubleSide,frag:'c=lit(vP,n,V,vec3(.34,.07,.02),.8,.4);'}));
 const head=new T.Group();head.add(beak,quills,...eye);G.add(head);
 const o6=new Float32Array(6);
 return{G,F,P,plan,skin,head,mist:F.U,
  // write all positions for the current pose
  update(root){const p=F.pos,nn=F.nor;for(let s=0;s<2;s++){const sd=s?-1:1,I=ids[s];for(let i=0;i<plan.length;i++){const q=plan[i];P.at(sd,q.X,q.Z,q.h,o6);const k=I[i]*3;p[k]=o6[0];p[k+1]=o6[1];p[k+2]=o6[2];nn[k]=o6[3];nn[k+1]=o6[4];nn[k+2]=o6[5]}}
   bod.forEach((q,i)=>{body(P,q.z,q.th,q.h,o6);const u=max(q.up,0);let a=o6[3]*(1-.62*u),c=o6[4]*(1-.62*u)+u,d=o6[5]*(1-.62*u);const l=1/hypot(a,c,d);o6[3]=a*l;o6[4]=c*l;o6[5]=d*l;F.at3(b0+i,...o6)});crs.forEach((q,i)=>{headPt(P,q.x,q.y,q.z,o6,0,q.out?[q.out,.35,0]:[q.x*.35,1,.45]);const l=1/hypot(o6[3],o6[4],o6[5]);o6[3]*=l;o6[4]*=l;o6[5]*=l;F.at3(h0+i,...o6)});tal.forEach((q,i)=>{tailAt(P,q.X,q.Z,q.h,o6);F.at3(t0+i,...o6)});
   const a=pa.array,c=na.array;for(let i=0;i<n;i++){const v=V[i];if(i>=bb)body(P,v[1],v[2],v[3],o6);else if(i>=tb)tailAt(P,v[1],v[2],v[3],o6);else P.at(v[0],v[1],v[2],v[3],o6);if(i<tb&&uv[i*2]>=2&&uv[i*2]<3){const t=.32*uv[i*2+1];o6[3]+=0;o6[5]+=t*.5}a[i*3]=o6[0];a[i*3+1]=o6[1];a[i*3+2]=o6[2];const sg=uv[i*2]>.5&&uv[i*2]<1.5?-1:1;c[i*3]=o6[3]*sg;c[i*3+1]=o6[4]*sg;c[i*3+2]=o6[5]*sg}pa.needsUpdate=na.needsUpdate=true;// head matrix from the turn of the neck
   const M=new T.Matrix4(),q=[0,0,0,0,0,0],r=[0,0,0,0,0,0],u=[0,0,0,0,0,0];headPt(P,0,5.2,-19.5,q);headPt(P,1,5.2,-19.5,r);headPt(P,0,5.2,-20.5,u);const X=new T.Vector3(r[0]-q[0],r[1]-q[1],r[2]-q[2]).normalize(),Z=new T.Vector3(q[0]-u[0],q[1]-u[1],q[2]-u[2]).normalize(),Y=new T.Vector3().crossVectors(Z,X);M.makeBasis(X,Y,Z);M.setPosition(q[0],q[1],q[2]);M.multiply(new T.Matrix4().makeTranslation(0,-5.2,19.5));if(root)M.premultiply(root);head.matrixAutoUpdate=false;head.matrix.copy(M);head.matrixWorldNeedsUpdate=true;
   if(root){const m=root.elements,X4=(p,n,c)=>{for(let i=0;i<c;i+=3){const x=p[i],y=p[i+1],z=p[i+2],a=n[i],b=n[i+1],d=n[i+2];p[i]=m[0]*x+m[4]*y+m[8]*z+m[12];p[i+1]=m[1]*x+m[5]*y+m[9]*z+m[13];p[i+2]=m[2]*x+m[6]*y+m[10]*z+m[14];n[i]=m[0]*a+m[4]*b+m[8]*d;n[i+1]=m[1]*a+m[5]*b+m[9]*d;n[i+2]=m[2]*a+m[6]*b+m[10]*d}};X4(p,nn,F.k*3);X4(a,c,n*3)}}}}
