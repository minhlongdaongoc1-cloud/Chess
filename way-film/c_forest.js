// 33-41 "cánh rừng": an endless rainforest ... that is the wing of a bird.
import {T,C,E,lin,mixc,clamp,lerp,ph,rnd,mesh,solid,spring,paintTex} from './engine.js';
import {warmMist,baton} from './kit.js';
import {cm,ss,kf,crv,N0} from './c_lib.js';
import {bird,fl,FEA,fpt,co,Pose,TAIL,tailAt,WZ} from './c_bird.js';
import {around} from './c_around.js';
import {clouds,flock,leaves,sunSky,veil,midF,viewOf,steady} from './c_sky.js';
const {sin,cos,PI,abs,max,min,floor,hypot,sqrt,exp,pow,tan}=Math;
// big letters standing in the canopy: bright faces, warm sunlit edges, hardly any haze
export const letterMat=(col,U)=>cm({nofog:true,uniforms:{uCol:{value:lin(col)},...U},decl:'uniform vec3 uCol,uFace;uniform float uFg;',frag:`float nl=max(dot(n,uL),0.),s=sh(uML,tL,vP+n*uB.x*2.5,.003),fr=smoothstep(.55,.95,dot(n,uFace));c=uCol*(uSkyC*(.30+.18*n.y)*uAmb*1.25+uKeyC*uKey*.36*nl*s);c=mix(c,uCol*1.04*(.93+.07*s),fr);float d2=1.-max(dot(n,V),0.);c+=uCol*uKeyC*.35*d2*d2*(1.-fr);c=mix(c,fogit(c,dist),uFg);`});
// a word planted in the wing: every letter follows its own spot, so the word rides the wave
export function wingWord(P,str,em,col,o){const U={uFace:{value:new T.Vector3(0,0,1)},uFg:{value:.12}},g=solid(str,em,em*.22,letterMat(col,U),{al:.5,tr:.012,bevel:em*.022,seg:2}),L=g.children,W=g.W,out=new Float32Array(6),q=new Float32Array(6),M=new T.Matrix4(),X=new T.Vector3(),Y=new T.Vector3(),Z=new T.Vector3(),UP=new T.Vector3(0,1,0);
 return{g,L,W,U,pose(rise,mark){const[x0,z0]=o.at,l=hypot(...o.dir),dx=o.dir[0]/l,dz=o.dir[1]/l; // rise(i) 0..1 how far each letter has come out of the canopy (may overshoot); mark(tag) -> {p,r,s} or null
  for(const c of L){const a=c.userData.x,b=a+c.w;P.at(1,x0+dx*a,z0+dz*a,o.h,out);P.at(1,x0+dx*b,z0+dz*b,o.h,q);X.set(q[0]-out[0],q[1]-out[1],q[2]-out[2]).normalize();Y.set(out[3]+q[3],out[4]+q[4],out[5]+q[5]).multiplyScalar(.5).lerp(UP,.72).normalize();Z.crossVectors(X,Y).normalize();Y.crossVectors(Z,X);U.uFace.value.copy(Z);
   const r=rise(c.i),k=max(r,0);M.makeBasis(X,Y,Z);c.matrixAutoUpdate=false;c.matrix.copy(M);const s=lerp(.55,1,clamp(k)),h=(k-1)*em*.92;c.matrix.scale(new T.Vector3(s,lerp(.4,1,k),s));c.matrix.setPosition(out[0]+Y.x*h+X.x*c.w*(1-s)/2,out[1]+Y.y*h+X.y*c.w*(1-s)/2,out[2]+Y.z*h+X.z*c.w*(1-s)/2);c.matrixWorldNeedsUpdate=true;c.visible=r>.002;
   for(const t in c.marks){const m=c.marks[t],w=mark(t);m.visible=!!w;if(w){m.position.copy(m.userData.home);m.position.x+=w.p[0]*em;m.position.y+=w.p[1]*em;m.position.z+=w.p[2]*em;m.rotation.set(...w.r)}}}}}}
export default function forest(eng){
 const sc=new T.Scene(),B=bird(eng),P=B.P,AR=around(eng),sky=sunSky(),cl=clouds(),LV=leaves(420),FB=flock(190),tM=paintTex(1920,1080,g=>warmMist(g,0)),VE=veil(tM),LW=leaves(230);LW.me.material.transparent=true;LW.me.renderOrder=60;sc.add(LW.me,B.G,AR.g,sky,cl,LV.me,FB.me,VE);
 const VD=WZ.V,TD=WZ.T,TC=WZ.C,em=3.55;                                     // view direction and text direction on the wing, middle of the text
 const mw=(s,c,at)=>wingWord(P,s,em,c,{dir:TD,h:.80,at}),gap=em*.40,tl=a=>[TC[0]+TD[0]*a,TC[1]+TD[1]*a],wd1=solid('cánh',em,.1,new T.MeshBasicMaterial(),{al:.5,tr:.012}).W,wd2=solid('rừng',em,.1,new T.MeshBasicMaterial(),{al:.5,tr:.012}).W,tot=wd1+gap+wd2;

 const O1={at:tl(-tot/2+wd1/2)},O2={at:tl(tot/2-wd2/2)};
 const W1=mw('cánh',C.body,O1.at),W2=mw('rừng',C.nat,O2.at);sc.add(W1.g,W2.g);
 const o6=new Float32Array(6),amp=b=>kf(b,[[33,.40],[35,.56],[36,1,E.ioS],[37,1],[38.5,1.08,E.ioS],[40,1.12],[40.5,.8]]),fold=b=>.92*E.io3(ph(b,40.10,40.62));
 const M4=new T.Matrix4(),Q=new T.Quaternion(),EU=new T.Euler(),S1=new T.Vector3(1,1,1);
 // the bird's own path (only the dive leaves the origin)
 const root=b=>{if(b<=40)return null;const t=ph(b,40,40.68),k=.35*t*t+.65*t*t*t;EU.set(.16*sin(PI*ph(b,40,40.30))-.20*ss(40.22,40.5,b),0,-.62*ss(40.16,40.56,b),'YXZ');Q.setFromEuler(EU);return M4.compose(new T.Vector3(-1.5*k,5.0*sin(PI*min(1,t*1.15))*(1-t)-3.5*k,-98*k),Q,S1)};
 const scr=b=>kf(b,[[33,0],[35,14],[36,24]])+(b>36?(b-36)*17:0);
 // ---- everything that streams off the wings: positions of the feather tips through time
 const EM=[];for(const s of[1,-1]){FEA.forEach((f,i)=>{if(f.kind==0||i%2==0)EM.push({s,p:fpt(f,.985,0),f})})}const nE=EM.length,DT=1/16,T0=34.8,nT=Math.ceil((41-T0)/DT)+1,TAB=new Float32Array(nE*nT*3),P2=new Pose();{const v=new T.Vector3();for(let k=0;k<nT;k++){const b=T0+k*DT;P2.set(b,amp(b),fold(b));const m=root(b);EM.forEach((e,i)=>{P2.at(e.s,e.p[0],e.p[1],-.2,o6);if(m){v.set(o6[0],o6[1],o6[2]).applyMatrix4(m);o6[0]=v.x;o6[1]=v.y;o6[2]=v.z}TAB.set([o6[0],o6[1],o6[2]],(k*nE+i)*3)})}}
 const tab=(e,b,c)=>{const f=clamp((b-T0)/DT,0,nT-1.001),k=f|0,t=f-k,i=(k*nE+e)*3+c;return TAB[i]+(TAB[i+nE*3]-TAB[i])*t};
const LW2=[lin(C.body),lin(C.nat)];
 const LC=[lin('#7FA62E'),lin('#C9C24A'),lin('#E8862F'),lin('#3F8A34'),lin('#F2B544')];
 // ---- camera after the words: one continuous flight around the bird
 const KP=[[35.2,[-6,19,27]],[36,[-14,30,45]],[37,[-5,21,60]],[37.65,[13,8,54]],[38.15,[31,-11,37]],[38.6,[53,-8,13]],[39.15,[46,4,-24]],[39.7,[22,10,-53]],[40.2,[9,6.5,-61]],[40.7,[8,4,-66]],[41,[8,4,-66]]],KT=[[35.1,[14,3,-3]],[36,[5,3,-6]],[37,[0,5,-10]],[37.65,[2,5,-10]],[38.15,[10,3,-6]],[38.6,[9,4,-7]],[39.15,[3,3.5,-11]],[39.7,[1,2,-12]],[40.2,[0,3,-12]],[40.7,[0,4,-14]],[41,[0,4,-14]]],KF=[[35,50],[37,46,E.ioS],[37.8,48,E.ioS],[38.5,56,E.ioS],[39.2,50,E.ioS],[40,46,E.ioS],[40.6,62,E.i2]];
 const cam=(b,e)=>{
  // first we hang over the canopy in front of the words and follow part of the swell
  const A=amp(b),fo=fold(b);P.set(b,A,fo);P.at(1,TC[0],TC[1],0,o6);const wy=lerp(3.4,o6[1],.62),up=kf(b,[[33,-2.4],[33.36,6.5,E.oX],[35.4,7.2]]),bk=lerp(13.4,14.6,ph(b,33.1,35.4));
  const A0=[TC[0]-VD[0]*bk,wy+up,TC[1]-VD[1]*bk],A1=[TC[0]+VD[0]*2.2,wy-.1,TC[1]+VD[1]*2.2],q=E.io3(ph(b,35.2,36.8)),p=crv(b,KP),t=crv(b,KT);for(let i=0;i<3;i++){p[i]=lerp(A0[i],p[i],q);t[i]=lerp(A1[i],t[i],E.ioS(ph(b,35.2,36.8)))}
  const fov=kf(b,KF),sh=b>40.4&&b<40.7?.5*sin(b*190)*(1-abs(b-40.55)/.15):0;p[1]+=sh;e.look(p,t,fov,{roll:kf(b,[[35.2,0],[36.2,.10,E.ioS],[37,.0,E.ioS],[37.9,-.16,E.ioS],[38.6,.20,E.ioS],[39.6,-.08,E.ioS],[40.2,0,E.ioS],[40.6,.25,E.i2]])});return fov};
 return{b0:33,b1:41,N:b=>b>40.28&&b<40.7?26:b>40.92?8:b>38.68&&b<38.98?50:b>35.6?18:b<33.2?20:15,scene:sc,ov:'sub',B,AR,sc,draw(b,e,s,N){if(b>=40.94){warmMist(e.g);return false}
  const bm=midF(b,s,N),fov=cam(bm,e),Vm=viewOf(e);cam(b,e);steady(Vm,e,.25,LV.u,FB.u);const px=540/tan(fov*PI/360),mi=1-ss(34.9,36.2,b);P.yaw=kf(b,[[33,0],[36.3,0],[37.0,.95,E.io3],[37.7,.8],[38.75,.80],[39.45,-.62,E.io3],[40.1,-.50],[40.45,0,E.ioS]]);P.nod=.05*sin(b*3.1)+.10*ss(38.9,39.3,b)*(1-ss(39.6,40,b));const rt=root(b);B.update(rt);
  sky.sun(-.16,.085,-1);sky.u.uCt.value=b*.012;
  const drop=b<34.98?0:b;AR.g.visible=b<36.05;
  Object.assign(e.light,{dir:kf(b,[[38.5,[-.42,.36,-.84]],[39.4,[-.40,.70,-.60],E.ioS]]),soft:.05,key:2.7,sky:0,amb:.55,keyC:'#ffd59a',skyC:'#a4cdd6',bg:'#F6D3A0',zen:'#3F8893',glow:1.3,sunC:'#ffbf6a',hf:[lerp(.0045,.022,mi),lerp(-18,-3,mi),lerp(3.4,3.4,mi)],F:{x:lerp(0,20,mi),y:2,z:lerp(0,-3,mi),r:lerp(48,30,mi),d:lerp(125,80,mi)}});if(rt){e.light.F={x:rt.elements[12],y:2,z:rt.elements[14],r:48,d:125}}
  B.mist.uT.value=AR.F.U.uT.value=b-33;B.mist.uMist.value=lerp(.10,.95,mi);AR.F.U.uMist.value=1;AR.F.U.uMh.value=.9+5*E.i2(ph(b,34.98,35.8));
  if(AR.g.visible){AR.update(P,drop);AR.F.draw(e.cam,px,s,N,{F:e.light.F,near:1e9,cut:60})}
  B.F.draw(e.cam,px,s,N,{F:e.light.F,near:1e9,cut:52});
  cl.visible=b>=34;cl.u.uY.value=kf(b,[[33,-17],[34.9,-17],[35.6,-13,E.ioS],[36.9,-23,E.ioS],[38.2,-26,E.ioS]]);cl.u.uH.value=lerp(8,13,ss(35.4,37,b));cl.u.uOf.value.set(0,-scr(b));cl.place(e.cam,s,N);
  // the words
  const fg=ss(35.2,37,b);W1.U.uFg.value=W2.U.uFg.value=lerp(.10,1,fg);
  const sk=i=>1-E.i2(ph(b,36.02+.035*i,36.34+.035*i));W1.g.visible=W2.g.visible=b<36.62;W1.pose(i=>b<33?0:spring(b-32.93-.026*i,11,7.5)*sk(i),t=>{const t0=33.31,k=(b-(t0-.17))/.17;if(k<=0)return null;if(k<1)return{p:[-.35*(1-k),1.5*(1-k*k),.25*(1-k)],r:[0,0,(1-k)*5]};const u=b-t0;return{p:[0,.13*exp(-8*u)*abs(sin(17*u)),0],r:[0,0,.30*exp(-7*u)*sin(17*u)]}});
  W2.pose(i=>b<33.88?0:spring(b-33.88-.026*i,11,7.5)*sk(i+3),t=>{const t0=34.31,k=(b-(t0-.22))/.22;if(k<=0)return null;if(k<1){const u=1-k;return{p:[1.7*u,.9*u*u+.12*sin(k*9)*u,.2*u],r:[0,0,-1.1*sin(u*4.2)*u]}}const u=b-t0;return{p:[.05*exp(-7*u)*sin(15*u),.09*exp(-8*u)*abs(sin(15*u)),0],r:[0,0,-.35*exp(-6*u)*sin(14*u)]}});
  // ---- mist and leaves off the feather tips
  const V=17;
  const bS=b;b=bm;let m=0;if(b>35)for(let i=0;i<230;i++){const pe=1.35+.5*rnd(i+.3),t0=floor((b-rnd(i)*pe)/pe)*pe+rnd(i)*pe,a=b-t0;if(t0<34.95||a>1.3)continue;const E0=floor(rnd(i*3.7+floor(t0*7))*nE),r=k=>rnd(i*5.3+k),d=.5+.5*r(1);LV.set(m++,tab(E0,t0,0)+(r(2)-.5)*5*a+.5*sin(b*7+i),tab(E0,t0,1)+(.8*a-2.6*a*a)*d+.35*sin(b*11+i*2),tab(E0,t0,2)+V*.8*a*d-2*r(3),(.16+.26*r(4))*min(1,a*8)*(1-ss(1.0,1.3,a)),b*(5+6*r(5))+i,b*(4+5*r(6)),b*3+i,LC[i%5])}
  // leaves thrown up by the two hits
  if(b<35.4)for(let i=0;i<90;i++){const j=i%2,t0=33.0+j,a=b-t0;if(a<=0||a>1.5)continue;const r=k=>rnd(i*3.1+k*7.7),wd=j?O2.at:O1.at,k=1-exp(-a*3.2);P.at(1,wd[0]+(r(1)-.5)*8,wd[1]+(r(2)-.5)*9,.6,o6);LV.set(m++,o6[0]+(r(3)-.5)*5*k,o6[1]+(2+4.5*r(4))*k-2.6*a*a*(.6+r(5))+.25*sin(b*9+i),o6[2]+(r(6)-.5)*5*k,(.09+.12*r(7))*(1-ss(1.1,1.5,a)),b*7+i,b*6*r(8)+i,b*5,LC[i%5])}
  // the letters let go: each one goes off the wing as leaves of its own colour
  if(b>36&&b<37.7)for(let i=0;i<170;i++){const j=i%2,r=k=>rnd(i*2.3+k*6.1),t0=36.03+.34*r(1),a=b-t0;if(a<=0||a>1.25)continue;const wd=j?O2.at:O1.at,q=(r(2)-.5)*8.6,k=1-exp(-a*2.4);P.at(1,wd[0]+WZ.T[0]*q,wd[1]+WZ.T[1]*q,.3+2.0*r(3),o6);LV.set(m++,o6[0]+(r(4)-.5)*6*k+.5*sin(b*8+i),o6[1]+(1.5+4.5*r(5))*k-2.2*a*a,o6[2]+8*a+9*a*a*r(6),(.34+.42*r(7))*min(1,a*14)*(1-ss(.85,1.25,a)),b*8+i,b*6*r(8)+i,b*5,LW2[j])}
  // the swirl after the dive: leaves circle in front of the lens and are drawn into one point
  b=lerp(bm,bS,.55);let w=0;if(b>40.42&&b<40.935){const c=e.cam.matrixWorld.elements,a=b-40.42,th=tan(fov*PI/360);for(let i=0;i<230;i++){const r=k=>rnd(i*2.9+k*5.1),near=i<42;let x,y,D,z;
   if(near){const t0=.02+.20*r(1),u=a-t0;if(u<0||u>.26)continue;D=1.0+1.9*r(2);const A=r(3)*6.28,sp=2.2+2.6*r(4);x=(cos(A)*.35+cos(A)*sp*u*2.6)*D;y=(sin(A)*.30+sin(A)*sp*u*1.7)*D*.8;z=(.13+.16*r(5))*D*.62*min(1,u*22)}
   else{const k=ph(b,40.52+.13*r(2),40.90);D=3+6*r(1);const R=lerp(.55+1.9*r(3),.012,E.io3(k))*D*th,an=r(4)*6.28+a*(4+3*r(5))+3.6*k*k;x=cos(an)*R*1.5;y=sin(an)*R*.95-.1852*D*th;z=(.05+.085*r(6))*D*min(1,a*8)*(1-E.i3(k))*.55}
   const X=v=>c[v]*x+c[4+v]*y-c[8+v]*D+c[12+v];LW.set(w++,X(0),X(1),X(2),z,b*9+i,b*7*r(7)+i,b*8,LC[i%5])}}LW.done(w);LW.me.visible=w>0;
  LV.done(m);LV.me.visible=m>0;
  // ---- small white birds
  b=bm;let f=0;for(let i=0;i<190;i++){const r=k=>rnd(i*4.7+k*3.3);
   if(i<70){const j=i%2,t0=33.03+j,a=b-t0;if(a<=0||b>36.2)continue;const wd=j?O2.at:O1.at,k=1-exp(-a*1.5),an=r(1)*6.28;P.at(1,wd[0]+2+cos(an)*(2+4*r(2)),wd[1]+sin(an)*(2+4*r(2)),.8,o6);FB.set(f++,o6[0]+cos(an)*9*k*r(3)+a*(5+2*r(4)),o6[1]+(2+7*r(5))*k+.3*sin(b*8+i),o6[2]+sin(an)*8*k-a*5,-.9+.7*sin(i+b),.3*(1-k),.20+.10*r(6),r(7)*6.28,28+8*r(8))}
   else{if(b<35.6)continue;const g=floor((i-70)/40),h=(i-70)%40,sd=h%2?1:-1,rk=floor(h/2)+1,G0=[[27,11,-33],[-31,-6,4],[20,-9,26]][g],w=.55+.3*r(1);let x=G0[0]+sd*rk*w*1.05+(r(2)-.5)*.9+1.2*sin(b*.9+g),y=G0[1]+.10*rk+(r(3)-.5)*1.0+.35*sin(b*2.2+i)+1.6*sin((b-.2)*6.283+g)*.25,z=G0[2]+rk*w*1.15+(r(4)-.5)*.9-(b-38)*[2.6,-2,3][g];if(b>40.1){const k=ph(b,40.12,40.7);x+=(x-0)*2.2*k*k+cos(i)*9*k;y+=(8*r(5)-1)*k}FB.set(f++,x,y,z,.1*sin(b+i),0,.42+.10*r(6),r(7)*6.28+rk*.25,21+3*r(8))}}
  b=bS;FB.u.uT.value=b;FB.done(f);FB.me.visible=f>0;
  // ---- the wall of mist: we burst out of it at 33 and the bird leaves us in it
  if(b<33.4){VE.set(1.30*(1-E.o3(ph(b,32.98,33.17))),.25,-.10-(b-33)*3.2,1.1,.55);VE.glow(.5,.69,.77*(1-ph(b,33,33.12)),.85)}else if(b>40.4)VE.glow(.5,.5,0,0),VE.set(1.55*E.io3(ph(b,40.47,40.74)),(b-40.4)*.6,-(b-40.4)*.3,1.2,.7,.2);else VE.visible=false;
  const h3=ss(40.72,40.9,b);Object.assign(e.post,{bloom:lerp(.35,0,h3),th:.9,vg:lerp(.16,.18,h3)});return true},
 overlay(b,e){const g=e.g;if(b<40.56)return;const t=ph(b,40.56,40.90);baton(g,lerp(1290,960,E.o2(t)),lerp(270,640,E.ioS(t)),lerp(170,14,E.o3(t))*E.o3(ph(b,40.555,40.595))*(1+.13*sin(PI*ph(b,40.585,40.65))),1)}}}
