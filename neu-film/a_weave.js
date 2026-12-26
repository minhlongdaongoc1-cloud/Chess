// A4 (beats 11.667-15.667): KINH x TẾ as woven ribbons on a thread grid; every stroke straightens into a thread; the threads become cloth.
// World: cloth lies in the xz plane, y = height. Poster pixel (px,py) = ((px-960)/100, (py-540)/100). Grid pitch q, column c = x/q+5, row r = z/q+1.
import {T,C,LIGHT_GLSL,shared,clamp,lerp,ph,E,kick,lin,mixc,mesh,rnd,noise1} from './engine.js';
import {shuttle} from './a_shuttle.js';import {ACC,CIRC} from './a_river.js';
const {sin,cos,PI,abs,min,max,pow,exp,log,hypot}=Math,tri=1/3,q=1.45,HW=.53;
export const DECL=`uniform float uH,uRound,uTwist,uStrand,uQ,uFlat,uY;uniform vec4 uExt;
float fld(vec2 p){vec4 e=smoothstep(vec4(-1.6),vec4(.4),vec4(p.x-uExt.x,uExt.y-p.x,p.y-uExt.z,uExt.w-p.y));return 1.41421*cos(1.5707963*(p.x/uQ+p.y/uQ+5.5))*min(min(e.x,e.y),min(e.z,e.w));}`;
// Threads that can be flat bands (uRound 0) or round yarn (1). sides>2: real tube (needed while flat); sides 0: camera-facing strip shaded as the same cylinder (7x cheaper, round only).
// iA: kind(0 warp along z,1 weft along x), cross0, cross1, half width; iB: along0, along1, sign, lift; iC: rgb, weave amount
export class Ribbons{constructor(n,seg,sides){this.n=n;const strip=!sides,g=new T.InstancedBufferGeometry(),pos=[],idx=[],W=strip?2:sides+1;for(let i=0;i<=seg;i++)for(let j=0;j<W;j++){pos.push(i/seg,strip?j*2-1:j/sides*2*PI,0);if(i<seg&&j<W-1){const a=i*W+j;idx.push(a,a+1,a+W,a+1,a+W+1,a+W)}}
  g.setAttribute('position',new T.Float32BufferAttribute(pos,3));g.setIndex(idx);for(const k of['iA','iB','iC']){this[k]=new T.InstancedBufferAttribute(new Float32Array(n*4),4);g.setAttribute(k,this[k])}g.instanceCount=n;
  this.u={...shared,uH:{value:.1},uRound:{value:0},uTwist:{value:0},uStrand:{value:.5},uQ:{value:q},uFlat:{value:.012},uUnlit:{value:0},uY:{value:1},uExt:{value:new T.Vector4(-99,99,-99,99)}};
  const df=strip?'#define STRIP\n':'';
  const VS=df+`attribute vec4 iA,iB,iC;varying vec3 vP,vS,vN0,vT,vC,vX;varying vec4 vK;${DECL}
vec3 cen(float u){float s=mix(iB.x,iB.y,u),k=mix(iA.y,iA.z,u);vec2 p=iA.x<.5?vec2(k,s):vec2(s,k);return vec3(p.x,uH*iB.z*iC.w*fld(p)+iB.w,p.y);}
void main(){float u=position.x,th=position.y;vec3 p=cen(u);float L=max(iB.y-iB.x,1e-3),ep=.12/L;vec3 t=normalize(cen(u+ep)-cen(u-ep));vec3 S=iA.x<.5?vec3(1.,0.,0.):vec3(0.,0.,1.);vec3 Sp=normalize(S-t*dot(S,t));vec3 N=cross(t,Sp);if(N.y<0.)N=-N;
#ifdef STRIP
S=Sp;vec3 V=normalize(cameraPosition-vec3(p.x,p.y*uY,p.z)),x=cross(t,V);float xl=length(x);x=xl>1e-4?x/xl:S;p+=x*th*iA.w;vX=x;vK=vec4(th,iA.w,iA.w,mix(iB.x,iB.y,u));
#else
S=normalize(mix(S,Sp,uRound));float hh=mix(uFlat,iA.w,uRound);p+=S*(cos(th)*iA.w)+N*(sin(th)*hh);vX=S;vK=vec4(th,hh,iA.w,mix(iB.x,iB.y,u));
#endif
p.y*=uY;vP=p;vS=S;vN0=N;vT=t;vC=iC.rgb;gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`;
  const FS=df+`varying vec3 vP,vS,vN0,vT,vC,vX;varying vec4 vK;uniform float uUnlit;${DECL}
${LIGHT_GLSL}
void main(){vec3 S=normalize(vS),N=normalize(vN0),Tn=normalize(vT);vec3 V=cameraPosition-vP;float dist=length(V);V/=dist;
#ifdef STRIP
float av=clamp(vK.x,-1.,1.);vec3 X=normalize(vX),Fv=cross(X,Tn);if(dot(Fv,V)<0.)Fv=-Fv;vec3 n=normalize(X*av+Fv*sqrt(1.-av*av));float ang=atan(dot(n,N),dot(n,S)),st=1.,rn=1.;
#else
float ct=cos(vK.x),st=sin(vK.x),rn=uRound;if(st<-.03&&uRound<.4)discard;vec3 n=normalize(S*(ct*vK.y)+N*(st*vK.z));float ang=mix((1.-ct)*1.5707963,vK.x,step(.5,uRound));
#endif
float phs=(12.*(ang*.1591549)+uTwist*vK.w*1.15);float w=min(fwidth(phs),fwidth(fract(phs)));float fade=(1.-smoothstep(.22,.6,w))*uStrand;float occ=1.;vec3 D=Tn;
if(fade>0.){float f=fract(phs)-.5;vec3 cr=normalize(cross(Tn,n));D=normalize(Tn+cr*(uTwist*vK.z*.62));vec3 qv=normalize(cross(n,D));n=normalize(n+qv*f*.85*fade);occ=1.-.34*fade*smoothstep(.26,.5,abs(f));}
vec3 alb=vC;float nl=max(dot(n,uL),0.),nd=max(dot(n,uD),0.);
float a=nl>0.?sh(uML,tL,vP+N*uB.x*1.6,.003)*nl:0.;float d=nd>0.?sh(uMD,tD,vP+N*uB.x*3.2,.010)*nd:0.;
vec3 col=alb*(uKeyC*(uKey*a)+uSkyC*(uSky*d)+uSkyC*uAmb*(.7+.3*n.y))*occ;
vec3 H=normalize(uL+V);float th2=dot(D,H);float sp=pow(max(1.-th2*th2,0.),60.)*smoothstep(-.1,.35,nl)*step(.001,a);
col+=uKeyC*uKey*sp*(.05+.45*alb)*occ*.42*rn;col=mix(col,alb,uUnlit);
gl_FragColor=vec4(fogit(col,dist),1.);}`;
  const m=new T.ShaderMaterial({vertexShader:VS,fragmentShader:FS,side:T.DoubleSide,uniforms:this.u,extensions:{derivatives:true}});m.userData.dm=new T.ShaderMaterial({vertexShader:VS,fragmentShader:'void main(){gl_FragColor=vec4(1.);}',side:T.DoubleSide,colorWrite:false,uniforms:this.u});this.mesh=mesh(g,m)}
 // s: {k,c0,c1,hw,a0,a1,sg,li,col(T.Color),am}
 set(i,s){this.iA.array.set([s.k,s.c0,s.c1,s.hw],i*4);this.iB.array.set([s.a0,s.a1,s.sg,s.li||0],i*4);this.iC.array.set([s.col.r,s.col.g,s.col.b,s.am??1],i*4)}
 done(n){this.iA.needsUpdate=this.iB.needsUpdate=this.iC.needsUpdate=true;this.mesh.geometry.instanceCount=n;this.mesh.visible=n>0}}

// ------------------------------------------------------------------ the letters as strokes: letter state -> thread state
const X=c=>q*(c-5),Z=r=>q*(r-1),px=x=>(x-960)/100,pz=y=>(y-540)/100,TOP=-5.75,BOT=5.75;
const W=(c0,z0,c1,z1,hw,sg,li=0)=>({k:0,c0,c1,hw,a0:z0,a1:z1,sg,li}),F=(z0,x0,z1,x1,hw,sg,li=0)=>({k:1,c0:z0,c1:z1,hw,a0:x0,a1:x1,sg,li});
const FULL=60;
const strokes=(()=>{const L=[],B='b',R='r',add=(col,l,t,o={})=>L.push({col,l,t,...o});
 for(const c of[0,2,4,6,8,10])add(B,W(X(c),TOP,X(c),BOT,HW,-1),W(X(c),-FULL,X(c),FULL,HW,-1),{stem:c});
 const jx=X(0)+HW+.10;add(B,W(X(1)+.20,TOP,jx,0,HW*.98,-1,-.012),W(X(1),-FULL,X(1),0,HW,-1),{arm:-1});add(B,W(jx,0,X(1)+.20,BOT,HW*.98,-1,-.012),W(X(1),0,X(1),FULL,HW,-1),{arm:1});
 add(B,W(X(4),TOP,X(6),BOT,HW*1.04,-1,-.012),W(X(5),-FULL,X(5),FULL,HW,-1),{diag:1});
 add(B,F(Z(1),X(8)+HW-.04,Z(1),X(10)-HW+.04,HW*.86,-1,-.012),F(Z(1),-FULL,Z(1),FULL,HW,1),{hbar:1});
 add(R,F(Z(0),-10.2,Z(0),px(1146),HW,1),F(Z(0),-FULL,Z(0),X(7),HW,1));
 add(R,F(Z(0),X(7)-HW,Z(0),10.2,HW,1),F(Z(0),X(7),Z(0),FULL,HW,1));
 add(R,W(X(3),Z(0)+HW-.02,X(3),Z(4)+HW,HW,1,-.01),W(X(3),-FULL,X(3),FULL,HW,-1));
 add(R,W(X(7),Z(0)+HW-.02,X(7),Z(4)+HW,HW,1,-.01),W(X(7),-FULL,X(7),FULL,HW,-1));
 add(R,F(Z(2),X(7)+HW-.02,Z(2),10.2,HW,1),F(Z(2),-FULL,Z(2),FULL,HW,1));
 add(R,F(Z(4),X(7)+HW-.02,Z(4),10.2,HW,1),F(Z(4),-FULL,Z(4),FULL,HW,1));
 const{x,y,w,h,t}=CIRC;add(R,F(pz(y+h),px(x-w),pz(y),px(x),t/200,0,.42),F(Z(-1),-FULL,Z(-1),X(9),HW,1));add(R,F(pz(y),px(x),pz(y+h),px(x+w),t/200,0,.42),F(Z(-1),X(9),Z(-1),FULL,HW,1));
 return L})();
// extra threads: every batch lands on a triplet, both sides of the cloth at once, so the weave grows with the music
const BT=[13,13+tri,13+2*tri,14,14+tri,14+2*tri,15,15+1/6,15+tri,15.5],BN=[1,2,4,6,9,13,17,20,24,28],NMAX=28;
const landing=n=>{for(let k=0;k<BN.length;k++)if(n<=BN[k])return BT[k];return 99};
const grown=b=>{let n=0;for(let k=0;k<BN.length;k++)n+=(BN[k]-(k?BN[k-1]:0))*E.io3(ph(b,BT[k]-.12,BT[k]));return n};
const GOLD={3:[12.70,13,-1],1:[13+tri,13+2*tri,1],[-1]:[14,14+tri,-1],5:[14+2*tri,15,1]};  // row -> [throw, arrival, direction]: the shuttle turns these wefts to gold
const extras=(()=>{const L=[];for(let c=-NMAX;c<=10+NMAX;c++){if(c>=0&&c<=10&&c!=9)continue;const n=c<0?-c:c>10?c-10:1,m=((c%7)+7)%7;L.push({k:0,i:c,t:c==9?13:landing(n),dir:rnd(c+90)<.5?1:-1,col:m==2?'n':m==5?'s':'b'})}
 for(let r=-1-NMAX;r<=4+NMAX;r++){if([-1,0,1,2,4].includes(r))continue;const n=r<-1?-1-r:r>4?r-4:1,m=((r%6)+6)%6;L.push({k:1,i:r,t:r==3?13:landing(n),dir:r%2?1:-1,col:m==2?'p':m==5?'d':'r'})}return L})();
// monotone cubic track through [beat,value] keys
export const track=(K)=>{const n=K.length,d=[],m=[];for(let i=0;i<n-1;i++)d.push((K[i+1][1]-K[i][1])/(K[i+1][0]-K[i][0]));m.push(d[0]);for(let i=1;i<n-1;i++)m.push(d[i-1]*d[i]<=0?0:2*d[i-1]*d[i]/(d[i-1]+d[i]));m.push(d[n-2]);
 return x=>{if(x<=K[0][0])return K[0][1];if(x>=K[n-1][0])return K[n-1][1];let i=0;while(x>K[i+1][0])i++;const h=K[i+1][0]-K[i][0],t=(x-K[i][0])/h,t2=t*t,t3=t2*t;return(2*t3-3*t2+1)*K[i][1]+(t3-2*t2+t)*h*m[i]+(-2*t3+3*t2)*K[i+1][1]+(t3-t2)*h*m[i+1]}};
// camera: WD = width of the frame at the target (world units), FO = lens. The poster is shot from far away with a long lens, then the lens opens while we fall in: flat becomes deep
export const LENS=8,dist=(w,fov)=>w/1.77778/2/Math.tan(fov*PI/360),D0=dist(19.2,LENS),XL=X(-NMAX)-HW;
const EL=track([[12.55,90],[12.8,84],[13,72],[14,56],[15,43],[15.36,22],[15.667,0]]),AZ=track([[12.55,0],[12.8,-3],[13,-9],[14,-34],[15,-62],[15.36,-82],[15.667,-90]]),FO=track([[12.5,LENS],[13.05,24],[14,26],[15,30],[15.667,35]]),
 WD=track([[12,19.2],[12.6,18.75],[13,25],[14,44],[15,80],[15.36,64],[15.667,22]]),TX=track([[13.6,0],[14.2,-1],[15,-9],[15.36,-31],[15.667,XL]]);

export default eng=>{const scene=new T.Scene(),A=new Ribbons(strokes.length*4,200,12),Bn=new Ribbons((extras.length+strokes.length)*3,260,0),boat=shuttle();scene.add(A.mesh,Bn.mesh,boat);
 // the sheet of paper under the threads: exactly the field colour, plus their soft shadows
 const gm=new T.ShaderMaterial({uniforms:{...shared,uK:{value:1}},vertexShader:'varying vec3 vP;void main(){vec4 w=modelMatrix*vec4(position,1.);vP=w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}',fragmentShader:`varying vec3 vP;uniform float uK;${LIGHT_GLSL}
void main(){float a=sh(uML,tL,vP,.004),d=sh(uMD,tD,vP,.012);gl_FragColor=vec4(uBg*(1.-uK*(1.-(.42*a+.58*d))),1.);}`}),paper=mesh(new T.PlaneGeometry(1,1),gm);paper.rotation.x=-PI/2;paper.scale.set(60,40,1);paper.userData.noShadow=true;scene.add(paper);
 const COL={b:lin(C.blue),n:lin(C.navy).lerp(lin(C.blue),.30),s:lin(C.blue).lerp(lin(C.sky),.42),r:lin(C.red),d:lin(C.red).multiplyScalar(.62),p:lin(C.paper),w:lin(C.white),g:lin(C.gold)};
 const gx=(row,b)=>{const G=GOLD[row];if(!G)return null;const[t0,t1,d]=G;if(b<t0)return null;const p=E.io3(ph(b,t0,t1));return{x:d*lerp(-46,46,p),d}};
 // the shuttle's path: accent -> thrown back and forth -> comes to rest on the last thread
 const TH=[[12.62,px(ACC.x),pz(ACC.y),.6,ACC.rot],[12.74,9.6,-2.2,1.9,.1],[13,-9.5,2.9,1.5,0],[13.17,-11.5,2.2,1.6,0],[13+tri,-10.5,0,1.5,0],[13+2*tri,14.5,0,1.5,0],[13.85,17,-1.6,1.7,0],[14,15.5,-2.9,1.6,0],[14+tri,-17,-2.9,1.6,0],[14.5,-19.5,1.5,1.9,0],[14+2*tri,-18,5.8,1.7,0],[15,21,5.8,1.7,0],[15.12,22,5,2.6,.25],[15.36,-14,2,3.4,1.1],[15.667,XL-1.4,0,0,PI/2]];
 const tr=[1,2,3,4].map(k=>track(TH.map(p=>[p[0],p[k]]))),SC=track([[12.62,ACC.s],[13,2.9],[14,3.7],[15,6.2],[15.36,5.4],[15.667,2.45]]);
 return{b0:11.667-1e-4,b1:15.667-1e-4,N:b=>b<12.06?20:b<12.6?12:18,scene,ov:false,draw(b,e){
  const pre=b<12,m=E.io3(ph(b,12.62,13)),rd=E.io3(ph(b,12.60,13.04)),taut=E.i3(ph(b,15.30,15.667));
  const H=lerp(.115,HW*1.03,E.io3(ph(b,12.62,13.0)))*(1+(pre?0:.5*exp(-10*(b-12))*cos((b-12)*30)*(b<12.6?1:0))+.13*kick(b,BT.slice(0,8),9)),nG=grown(b),far=b<12.62?60:0;
  const ext=[X(0)-nG*q-far,X(10)+nG*q+far,Z(-1)-nG*q-far,Z(4)+nG*q+far];
  for(const Y of[A,Bn]){const u=Y.u;u.uH.value=H;u.uRound.value=Y===A?rd:1;u.uTwist.value=E.ioS(ph(b,12.62,13.3));u.uStrand.value=lerp(.22,.9,rd);u.uExt.value.set(...ext);u.uY.value=lerp(1,.045,taut)}
  const over=E.i2(ph(b,15.2,15.5)),x0=lerp(-FULL,XL,over);             // selvedge: the loose ends of the weft are drawn in before we land there
  let n=0,nb=0;const round=rd>=1,put=(R,o,row)=>{const G=o.k&&row!=null?gx(row,b):null;if(o.k)o.a0=max(o.a0,x0);if(o.a1-o.a0<.02)return;if(!G){R.set(R===A?n++:nb++,o);return}const x=clamp(G.x,o.a0,o.a1),g1={...o,col:COL.g},g2={...o};if(G.d>0){g1.a1=x;g2.a0=x}else{g1.a0=x;g2.a1=x}for(const o of[g1,g2])if(o.a1-o.a0>.02)R.set(R===A?n++:nb++,o)};
  // letters: before 12 they fall in, then hold as the poster, then every stroke straightens into a thread
  strokes.forEach((st,i)=>{const l={...st.l},t=st.t;
   if(pre){if(st.stem!=null){const k=E.i2(clamp(ph(b,11.74,12)*1.10-.02*((st.stem*7)%5)));l.a1=lerp(TOP-1.2,BOT,k);if(l.a1<=l.a0)return}else if(st.arm){const k=E.i3(ph(b,11.86,12));if(st.arm<0){l.a1=lerp(TOP,0,k);l.c1=lerp(l.c0,l.c1,k)}else{l.a0=lerp(BOT,0,k);l.c0=lerp(l.c1,l.c0,k)}}else if(st.diag){const k=E.i3(ph(b,11.84,12));l.a1=lerp(TOP,BOT,k);l.c1=lerp(l.c0,l.c1,k)}else if(st.hbar){l.a1=lerp(l.a0,l.a1,E.i3(ph(b,11.88,12)))}}
   const o={k:l.k,sg:lerp(l.sg,t.sg,m),li:lerp(l.li,t.li,m)+(l.sg*t.sg<=0?1.25*E.io3(ph(b,12.57,12.65))*(1-E.io3(ph(b,12.78,13))):0)};for(const f of['c0','c1','hw'])o[f]=lerp(l[f],t[f],m);const ex=E.i2(ph(b,12.62,13)),lim=round?FULL:23,end=(u,v)=>abs(v)>=FULL?lerp(u,Math.sign(v)*lim,ex):lerp(u,v,m);o.a0=end(l.a0,t.a0);o.a1=end(l.a1,t.a1);
   const c0=st.col=='r'?(pre?COL.w:COL.r):COL.b,c1=t.k?COL.r:COL.b;const R=round?Bn:A,row=t.k?Math.round(t.c0/q+1):null;
   if(c0===c1||pre){o.col=c0;put(R,o,row)}else{const e=E.i2(ph(b,12.66,12.97)),mid=(l.a0+l.a1)/2,r0=lerp(l.a0,mid,e),r1=lerp(l.a1,mid,e),at=(x)=>lerp(o.c0,o.c1,clamp((x-o.a0)/(o.a1-o.a0||1))),cut=(u,v,col)=>{if(v-u>.02)put(R,{...o,a0:u,a1:v,c0:at(u),c1:at(v),col},row)};cut(o.a0,r0,c1);cut(r0,r1,c0);cut(r1,o.a1,c1)}});A.done(n);
  for(const x of extras){const T0=.30,t=b-x.t+(x.k?0:.06);if(t<-T0)continue;const p=ph(t,-T0,0),fall=E.i2(ph(t,-.12,0)),o={k:x.k,c0:x.k?Z(x.i):X(x.i),hw:HW,sg:x.k?1:-1,am:fall,li:(1-fall)*(x.k?4.4:2.2),col:COL[x.col]};o.c1=o.c0;const head=lerp(-FULL,FULL,.35*p+.65*E.io3(p));if(x.dir>0){o.a0=-FULL;o.a1=head}else{o.a0=-head;o.a1=FULL}put(Bn,o,x.k?x.i:null)}Bn.done(nb);
  // shuttle
  const[bx,bz,by,br]=tr.map(f=>f(b)),still=b<12.62?.02*(kick(b,[12],8)*sin((b-12)*44)+kick(b,[12+tri],9)*sin((b-12-tri)*50)):0,bk=E.ioS(ph(b,12.62,12.95));boat.position.set(bx,by*lerp(1,SC(b)/2.2,bk),bz);boat.scale.setScalar(SC(b));boat.rotation.order='YXZ';boat.rotation.set(-.35*bk*(1-taut)-PI*0,br+still*2,0);boat.userData.glow.value=.10+.22*bk;
  // camera
  const el=EL(b)*PI/180,az=AZ(b)*PI/180,fov=FO(b),D=dist(WD(b),fov)*(1-.022*kick(b,BT.slice(0,7),7)),shk=b>12?.14*exp(-9*(b-12))*cos((b-12)*42):0,tg=[TX(b),0,shk];
  const dir=[cos(el)*sin(az),sin(el),cos(el)*cos(az)],up=[-sin(el)*sin(az),cos(el),-sin(el)*cos(az)];
  e.look([tg[0]+dir[0]*D,tg[1]+dir[1]*D,tg[2]+dir[2]*D],tg,fov,{up,ap:D*.0105*E.ioS(ph(b,12.75,13.4))*(1-E.i2(ph(b,15.4,15.667))),fd:D});
  paper.position.y=lerp(-.36,-9,m);gm.uniforms.uK.value=(pre?lerp(0,.62,ph(b,11.70,12)):.62)*(1-E.i2(ph(b,12.62,12.9)));paper.visible=b<12.9;
  const lit=E.ioS(ph(b,12.6,13.05)),r=lerp(10.6,WD(b)*.62,E.ioS(ph(b,12.6,13)));
  Object.assign(e.light,{bg:pre?C.red:C.paper,key:lerp(.565,.98,lit),sky:lerp(.62,.72,lit),amb:.12,keyC:mixc('#ffffff','#fff1dc',lit).getStyle(),skyC:'#ffffff',soft:lerp(.16,.10,lit),dir:[-.52,1,-.55],fa:D*1.35,fb:D*2.7,F:{x:tg[0],y:0,z:0,r,d:60}});e.post.vg=lerp(.20,.17,ph(b,11.667,12));return 1}}}
