// B3: three schools. Three cloths lie on top of each other: red, blue, gold. The cord of each school is pulled tight through giant
// letters, then yanks its cloth away - and the word both names share stays standing: KINH doanh > KINH tế & quản lý CÔNG > CÔNG nghệ.
import {T,C,G,E,ph,clamp,lerp,lin,css,mesh,mat,custom,solid,serif,plane,spring,kick,noise1,rnd,Yarn} from './engine.js';
import {Rope} from './b_rope.js';
const {sin,cos,PI,tan,exp,abs,min,max,floor,hypot}=Math,TAU=2*PI;
const X=x=>(x-960)/100,Y=y=>(540-y)/100;                       // layout pixels -> world
export const D=5.4/tan(PI/12),ZF=-1.35;                         // camera distance at which 100 px = 1 unit (fov 30); depth of the cloth behind the letters
const kf=(b,k)=>{if(b<=k[0][0])return k[0][1];for(let i=1;i<k.length;i++)if(b<k[i][0]){const[a,v]=k[i-1],[z,w,e]=k[i];return lerp(v,w,(e||(t=>t))((b-a)/(z-a)))}return k[k.length-1][1]};
// a word as separate 3D letters, each on its own hinge at the baseline. L[i] = {h hinge, x centre, w width}
function word(sc,str,x,y,cap,o={}){const g=solid(str,cap/100,.5,o.m,0,(o.tr||0)/100,o.wide,.035),L=[],out=new T.Group();
 for(const m of [...g.children]){m.geometry.computeBoundingBox();const b=m.geometry.boundingBox,q=m.scale.x,x0=m.position.x+b.min.x*q,x1=m.position.x+b.max.x*q,h=new T.Group(),c=(x0+x1)/2;m.position.x-=c;m.position.z=-.25;h.add(m);h.position.set(X(x)+c,Y(y),0);out.add(h);L.push({h,x:X(x)+c,y:Y(y),w:x1-x0,cap:cap/100})}
 sc.add(out);out.L=L;out.W=g.W*100;return out}
// a cloth: big plane with a flying edge. kOff displacement, kRip ripple height, kGat 0..1 pleats gathered towards kCx
function cloth(col,w,h,cx,cy,dir){const u={kOff:{value:0},kRip:{value:0},kGat:{value:1},kCx:{value:0},kT:{value:0},kZ:{value:ZF}},V=dir?'q.y':'q.x';
 const surf=`uniform float kOff,kRip,kGat,kCx,kT,kZ;float hh(vec2 q){float s=${dir?`(q.y+${(h/2).toFixed(1)})`:`(q.x+${(w/2).toFixed(1)})`};float e=exp(-s*.16);return kRip*e*(.55*sin(s*1.15-kT*21.+q.${dir?'x':'y'}*.35)+.3*sin(s*2.3-kT*33.-q.${dir?'x':'y'}*.8)+.35*sin(q.${dir?'x':'y'}*1.3+s*.5));}
float pl(float x){float k=1.-kGat;return k*k*(.75*sin(x*2.1+.4)+.35*sin(x*4.7+1.)+.25*sin(x*.9));}
void surf(inout vec3 p,inout vec3 n,vec2 uv0){vec2 q=p.xy;float e=.05,z=hh(q)+pl(q.x),zx=(hh(q+vec2(e,0.))+pl(q.x+e)-z)/e,zy=(hh(q+vec2(0.,e))+pl(q.x)-z)/e;
 float X=q.x+${cx.toFixed(2)};X=kCx+(X-kCx)*kGat;p=vec3(X${dir?'':'+kOff'},q.y+${cy.toFixed(2)}${dir?'+kOff':''},z+kZ);n=normalize(vec3(-zx/max(kGat,.02),-zy,1.));}`;
 const m=custom({surf,uniforms:u,col,emi:.22,side:T.DoubleSide,albedo:`vec3 albedo(vec3 b,vec2 uv0,vec3 P,vec3 n,inout float g,inout float e){float w=sin(vLocal.x*70.)*sin(vLocal.y*70.);return b*(1.+.035*w);}`});
 const f=mesh(new T.PlaneGeometry(w,h,dir?40:150,dir?90:36),m);f.u=u;return f}
// rounded 3D polyline by arc length: f(u) -> [x,y,z,i,t], i = straight run (-1 in a bend), t = position on that run
function poly(P,rd){const n=P.length,S=[];let A=P[0],L=0;const d=(a,b)=>hypot(a[0]-b[0],a[1]-b[1],a[2]-b[2])||1e-6,mx=(a,b,t)=>[lerp(a[0],b[0],t),lerp(a[1],b[1],t),lerp(a[2],b[2],t)];
 for(let i=1;i<n;i++){const c=P[i];if(i<n-1){const l0=d(P[i-1],c),l1=d(c,P[i+1]),a=mx(c,P[i-1],min(rd,l0*.5)/l0),b=mx(c,P[i+1],min(rd,l1*.5)/l1);S.push([0,A,a,L,L+=d(A,a),i-1]);S.push([1,a,b,L,L+=(d(a,c)+d(c,b)+d(a,b))*.5,c]);A=b}else S.push([0,A,c,L,L+=d(A,c),i-1])}
 return u=>{const s=u*L;let k=0;while(k<S.length-1&&s>S[k][4])k++;const q=S[k],t=clamp((s-q[3])/max(1e-6,q[4]-q[3]));if(!q[0])return[...mx(q[1],q[2],t),q[5],t];return[...mx(mx(q[1],q[5],t),mx(q[5],q[2],t),t),-1,0]}}
export function cords(){
 const sc=new T.Scene(),white=mat('#FFFFFF',{emi:.34});
 const uE={kEdge:{value:-99}};const flipM=custom({col:'#FFFFFF',emi:.34,uniforms:uE,decl:'uniform float kEdge;',albedo:`vec3 albedo(vec3 b,vec2 u,vec3 P,vec3 n,inout float g,inout float e){vec3 c=cameraPosition;float t=(${ZF.toFixed(2)}-c.z)/(P.z-c.z);float y=c.y+(P.y-c.y)*t;return y<kEdge?vec3(${lin(C.navy).toArray().map(x=>x.toFixed(4)).join(',')}):b;}`});
 // layout in pixels. Letter boxes: K 100-328 I 399-478 N 569-788 H 879-1096 T 1291-1498 E 1570-1746 | & 100 Q 328 U 471 A 611 N 766-888 L 984-1037(-1069) Y 1078-1212 | C 1292-1380 O 1399-1519 N 1544-1666 G 1691-1809
 const C1=348,C2=272,kinh=word(sc,'KINH',77,602,C1,{wide:true,tr:44,m:white}),te=word(sc,'TẾ',1286,602,C1,{wide:true,tr:44,m:white}),doanh=word(sc,'DOANH',369,1012,C1,{wide:true,tr:44,m:white});
 const l2=word(sc,'& QUẢN LÝ ',89,1012,C2,{tr:6,m:white}),cong=word(sc,'CÔNG',1285,1012,C2,{tr:6,m:flipM}),nghe=word(sc,'NGHỆ',1892.5,1012,C2,{tr:6,m:flipM});
 const SP=30,gaps=[1531.5-2*SP,1856.5,2182.5+2*SP],cx=X(1865),cy=Y(876);           // CÔNG NGHỆ: the lashing pushes the letters apart by SP px and runs through three gaps
 const red=cloth(C.red,34,19,2,0,0),blue=cloth(C.blue,46,20,5,-1,1),gold=cloth(C.gold,46,24,9,-2,0);sc.add(red,blue,gold);
 const rA=new Rope(2,220,[C.red,C.red],{gain:1.30,rim:'#C2404E'}),rB=new Rope(1,520,[C.blue],{gain:1.5,rim:'#3E7FE0'}),rC=new Rope(1,560,[C.gold],{gain:1.14,rim:'#D9A93C'});sc.add(rA.mesh,rB.mesh,rC.mesh);
 // fringes: loose warp ends on the flying edge of the red and the blue cloth
 const fr=(col,n,vert)=>{const u={kE:{value:0},kT:{value:0},kL:{value:1}};const y=new Yarn({n,seg:14,uniforms:u,decl:'uniform float kE,kT,kL;',silk:.6,path:`vec3 path(float u,vec4 A,vec4 B){float s=u*A.y*kL,w=sin(s*2.2+kT*30.+A.z*9.)*.22*u+sin(s*3.7+kT*21.+A.w*7.)*.12*u;return ${vert?'vec3(A.x+w,kE-s,A.w*.3-1.3+w)':'vec3(kE-s,A.x+w,A.w*.3-1.3+w)'};}`});for(let i=0;i<n;i++)y.set(i,[lerp(vert?-18:-9.5,vert?28:9.5,(i+.5)/n),1.2+1.5*rnd(i+9),rnd(i),rnd(i+77)],[0,0,0,0],col,.05);y.done();y.mesh.userData.noShadow=true;sc.add(y.mesh);y.k=u;return y};
 const fA=fr(C.red,110,0),fB=fr(C.blue,170,1);
 const jaw=(W,f)=>W.L.forEach((l,i)=>f(l,i));
 function draw(b,e){const L=e.light,t1=28,t2=29+1/3,t3=30+2/3;
  // ---------------- camera: still for KINH, then it follows CÔNG down to the right and swings round it
  const pan=kf(b,[[t3-.42,0],[t3,1,E.io3]]),set=b>t3?.04*exp(-(b-t3)*6)*sin((b-t3)*18):0,k3=ph(b,t3,32),hit=kick(b,[t1,t2,t3],9);
  const gt=E.io3(ph(b,31.6,31.95)),yaw=lerp(.030*sin((b-28)*.9),lerp(.30,.15,E.ioS(k3))*(1-E.ioS(ph(b,31.5,31.95))),pan),zoom=lerp(1+.010*(b-28),1.285,pan)*(1+.014*hit+set);
  const tx=(cx+2.5*yaw)*pan,ty=lerp(0,cy+.52,pan),d=D/zoom;e.look([tx+sin(yaw)*d,ty+.05*d*pan*(1-gt),cos(yaw)*d],[tx,ty,0],30);
  // ---------------- letters: the two halves of the shed close on the cord exactly on the beat
  const a0=ph(b,27.86,t1),offA=36*E.i3(ph(b,t2-.34,t2-.02)),pullA=ph(b,t2-.34,t2-.05),offB=30*E.i3(ph(b,t3-.36,t3-.03)),up=ph(b,t3-.36,t3-.05),cinch=b>t2?exp(-(b-t2)*8)*cos((b-t2)*26):0;
  jaw(kinh,(l,i)=>{const f=i%2,s=E.i3(clamp(a0*1.35-(3-i)*.08)),th=b<t1?(1-s)*(f?1.5:-1.5):0,after=b>t1?exp(-(b-t1)*9)*sin((b-t1)*32)*.10*(f?1:-1):0,wob=pullA>0&&b<t2?-.13*pullA**2:b>=t2?-.13*exp(-(b-t2)*7)*cos((b-t2)*24):0;
   l.h.rotation.set(th+after,0,wob*(1-.1*i)-(i==1?.05*cinch:0));const back=kf(b,[[t2-.12,0],[t2,1,E.o2]]);l.h.position.set(l.x,l.y,(f?.70:-.70)*(1-back))});
  jaw(doanh,(l,i)=>{const f=i%2,s=E.i3(clamp(a0*1.35-i*.06)),th=b<t1?(1-s)*(f?1.5:-1.5):0,after=b>t1?exp(-(b-t1)*9)*sin((b-t1)*32)*.10*(f?1:-1):0;
   l.h.rotation.set(th+after,-.5*pullA**2,-.35*pullA**2*(.6+rnd(i)));l.h.position.set(l.x+offA,l.y,(f?.70:-.70)+pullA**2*.7)});
  kinh.visible=b<t3;doanh.visible=b<t2;
  // letters of the second name spring up behind the flying edge of the red cloth
  const edgeA=-15+offA,pop=(l,i)=>{const s=ph(b,t2-.17+.10*clamp((l.x+9.6)/19.2),t2+.01*(i%2)),q=E.back(s,1.2);l.h.rotation.set((1-q)*-1.45,0,0);l.h.position.set(l.x,l.y+offB,-(1-min(1,s))*2);l.h.visible=b>t2-.18};
  jaw(te,pop);jaw(l2,pop);l2.L[5].h.rotation.z=.05*cinch;for(const w of[te,l2])jaw(w,(l,i)=>{l.h.rotation.x+=.6*up**2;l.h.rotation.z+=.3*up**2*(rnd(i+3)-.5)});if(b>t3-.36)jaw(kinh,(l,i)=>{l.h.position.y=l.y+offB;l.h.rotation.x+=.6*up**2;l.h.rotation.z+=.3*up**2*(rnd(i+20)-.5)});
  te.visible=l2.visible=b>t2-.2&&b<t3;cong.visible=b>t2-.2&&b<31.94;nghe.visible=b>t3-.22&&b<31.94;
  // CÔNG NGHỆ: letters are pushed apart by the lashing; at the end they turn edge-on and sink into the folds
  const g=1-.994*gt,gx=x=>cx+(x-cx)*g,sp=E.o3(ph(b,t3-.32,t3))*SP/100,sx=(l,j)=>gx(l.x+(j-3.5)*sp),sink=E.i2(ph(b,31.6,31.86));
  jaw(cong,(l,i)=>{if(b<t3-.4)pop(l,i+9);l.h.position.y=l.y;if(b>=t3-.4){const w=up>0&&b<t3?.10*up**2:b>=t3?.10*exp(-(b-t3)*7)*cos((b-t3)*24):0;l.h.rotation.set(-w,sink*1.45,0);l.h.position.set(sx(l,i),l.y,-1.5*sink)}});
  jaw(nghe,(l,i)=>{const s=ph(b,t3-.20+.015*i,t3),q=E.back(s,1.2);l.h.rotation.set((1-q)*-1.45,sink*1.45,0);l.h.position.set(sx(l,i+4),l.y,-(1-min(1,s))*2-1.5*sink)});
  uE.kEdge.value=-11+offB;
  // ---------------- cloths
  red.visible=b<t2;blue.visible=b>t2-.34&&b<t3;gold.visible=b>t3-.36;
  red.u.kOff.value=offA;red.u.kRip.value=.9*pullA;red.u.kT.value=b;blue.u.kOff.value=offB;blue.u.kRip.value=.9*up;blue.u.kT.value=b;
  blue.u.kZ.value=lerp(-3.2,ZF,E.i2(ph(b,t2-.12,t2)));gold.u.kZ.value=lerp(-3.4,ZF,E.i2(ph(b,t3-.12,t3)));gold.u.kGat.value=g;gold.u.kCx.value=cx;
  fA.mesh.visible=b>t2-.34&&b<t2;fA.k.kE.value=edgeA;fA.k.kT.value=b;fB.mesh.visible=b>t3-.36&&b<t3;fB.k.kE.value=-11+offB;fB.k.kT.value=b;
  // ---------------- cords
  const vib=(t,n,u,A,w=46)=>t>0?A*sin(n*PI*u)*exp(-t*5.5)*cos(t*w):0,W=(x,y,z)=>[X(x),Y(y),z];
  // red: two horizontals (the weft) through the lower third of both words
  rA.mesh.visible=b<t2;if(b<t2){const lo=1-E.i3(ph(b,27.8,t1)),hd=ph(b,27.74,27.95),sl=ph(b,t2-.40,t2-.30)*(1-ph(b,t2-.30,t2-.2)),run=(b-28)*.7+.45*sin(TAU*3*b)/TAU*.5;
   rA.set(0,u=>{const v=u*max(hd,.02),x=lerp(-13,13,v);return[x+offA*1.3,.25+.03*x+lo*1.9*sin(v*8+b*9)+vib(b-t1,3,v,.32)-sl*.4*sin(v*PI*2),lo*.5*cos(v*11)]},.44,{slide:run});
   rA.set(1,u=>{const v=u*max(hd,.02),x=lerp(13,-13,v);return[x+offA*1.3,-3.88+.03*x-lo*1.9*sin(v*8+b*9)+vib(b-t1,3,v,-.32)-sl*.4*sin(v*PI*2),lo*.5*sin(v*11)]},.44,{slide:run});rA.done()}
  // (each new cord waits behind the old cloth, z shift, and is uncovered by its flying edge)
  // blue: one cord, hitched once round the I and once round the L, taut and behind the letters everywhere else
  rB.mesh.visible=b>t2-.2&&b<t3;if(rB.mesh.visible){const lo=1-E.i3(ph(b,t2-.2,t2)),q=1+lo*2.2,z=.68*(1+lo),H=(cx,cy,p)=>p.map(([x,y,s])=>W(cx+(x-cx)*q,cy+(y-cy)*q,s*z));
   const f=poly([W(905-lo*300,-520,-.68),...H(438,430,[[523,400,-1],[523,408,1],[353,446,1],[353,454,-1]]),...H(1010,888,[[1078,868,-1],[1078,873,1],[942,902,1],[942,908,-1]]),W(2350,590+lo*260,-.68)],.58);
   rB.set(0,u=>{const p=f(u),w=p[3]>=0&&p[3]%4==0?sin(PI*p[4])*(b>t2?.22*exp(-(b-t2)*6)*cos((b-t2)*46+p[3]):0):0;const x=p[0]+lo*1.1*sin(u*23+b*14)+w*.5;return[x,p[1]+lo*1.3*sin(u*17-b*12)+w+offB*1.3,p[2]-(b<t2?4.4*(1-E.ioS(clamp((edgeA-x)/4.5))):0)]},.38,{slide:(b-t2)*.5,from:0});rB.done()}
  // gold: three lashings, vertical in front (through the gaps), diagonal behind; at the end the turns run off and all strands fall into one
  rC.mesh.visible=b>t3-.25;if(rC.mesh.visible){const s=ph(b,t3-.25,t3),q=E.i2(s),lo=1-q+(b>t3?.10*exp(-(b-t3)*7)*sin((b-t3)*36):0),o=lo*3.2+gt*gt*14,zf=lerp(.56+lo*2,.5,gt),zb=-lerp(.56+lo*1.6,-.45,gt),yt=Y(730)+o,yb=Y(1022)-o,ex=zf*tan(yaw);
   const G=gaps.map(x=>gx(X(x))),F=(i,y)=>[G[i]+ex,y,zf],K=(i,y)=>[G[i],y,zb],far=5+gt*12;
   const f=poly([F(0,yb-far),F(0,yt),K(0,yt),K(1,yb),F(1,yb),F(1,yt),K(1,yt),K(2,yb),F(2,yb),F(2,yt+far)],.55);
   rC.set(0,u=>{const p=f(u);return[p[0]+lo*.8*sin(u*31+b*13),p[1],p[2]-(b<t3?5.4*(1-E.ioS(clamp((offB-11-p[1])/4.5))):0)]},lerp(.27,.345,gt),{slide:(b-t3)*.5,up:[0,0,1]});rC.done()}
  // ---------------- light
  Object.assign(L,{bg:C.night,key:1.5,sky:.6,amb:.13,F:{x:tx,y:ty,z:-.4,r:lerp(11.8,9.5,pan),d:50}});L.dir=[-.55,.8,.8];L.soft=.10;return 1}
 const over=(b,e)=>{const g=e.g,k=ph(b,28-.12,28.05);if(k<=0||b>31.93)return;const gg=1-E.io3(ph(b,31.6,31.93));g.save();g.translate(960,0);g.scale(gg,1);g.translate(-960,0);g.beginPath();g.rect(60,20,560*E.o3(k),240);g.clip();
  const t3=30+2/3,edge=ph(b,t3-.2,t3-.04);serif(g,'Trường',92,178,132,edge>.45?C.navy:C.white,{w:420,ls:-.01});g.restore()};
 return{sc,draw,over}}
