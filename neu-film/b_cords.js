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
export function cords(){
 const sc=new T.Scene(),white=mat('#FFFFFF',{emi:.34});
 const uE={kEdge:{value:-99}};const flipM=custom({col:'#FFFFFF',emi:.34,uniforms:uE,decl:'uniform float kEdge;',albedo:`vec3 albedo(vec3 b,vec2 u,vec3 P,vec3 n,inout float g,inout float e){vec3 c=cameraPosition;float t=(${ZF.toFixed(2)}-c.z)/(P.z-c.z);float y=c.y+(P.y-c.y)*t;return y<kEdge?vec3(${lin(C.navy).toArray().map(x=>x.toFixed(4)).join(',')}):b;}`});
 const kinh=word(sc,'KINH',96,590,360,{wide:true,tr:42,m:white}),te=word(sc,'TẾ',1329,590,360,{wide:true,tr:42,m:white});
 const doanh=word(sc,'DOANH',1824-1344-4*42,1012,360,{wide:true,tr:42,m:white});
 const l2=word(sc,'& QUẢN LÝ ',96,1012,278,{tr:3,m:white}),cong=word(sc,'CÔNG',1287,1012,278,{tr:3,m:flipM}),nghe=word(sc,'NGHỆ',1902,1012,278,{tr:3,m:flipM});
 const red=cloth(C.red,34,19,2,0,0),blue=cloth(C.blue,46,20,5,-1,1),gold=cloth(C.gold,46,24,9,-2,0);sc.add(red,blue,gold);
 const rA=new Rope(2,220,[C.red,C.red]),rB=new Rope(1,420,[C.blue]),rC=new Rope(1,520,[C.gold]);sc.add(rA.mesh,rB.mesh,rC.mesh);
 // fringes: loose warp ends on the flying edge of the red and the blue cloth
 const fr=(col,n,vert)=>{const u={kE:{value:0},kT:{value:0},kL:{value:1}};const y=new Yarn({n,seg:14,uniforms:u,decl:'uniform float kE,kT,kL;',silk:.6,path:`vec3 path(float u,vec4 A,vec4 B){float s=u*A.y*kL,w=sin(s*2.2+kT*30.+A.z*9.)*.22*u+sin(s*3.7+kT*21.+A.w*7.)*.12*u;return ${vert?'vec3(A.x+w,kE-s,A.w*.3-1.3+w)':'vec3(kE-s,A.x+w,A.w*.3-1.3+w)'};}`});for(let i=0;i<n;i++)y.set(i,[lerp(vert?-18:-9.5,vert?28:9.5,(i+.5)/n),1.2+1.5*rnd(i+9),rnd(i),rnd(i+77)],[0,0,0,0],col,.05);y.done();y.mesh.userData.noShadow=true;sc.add(y.mesh);y.k=u;return y};
 const fA=fr(C.red,110,0),fB=fr(C.blue,170,1);
 const jaw=(W,f)=>W.L.forEach((l,i)=>f(l,i));
 const cx=X(1287+1163/2),cy=Y(1012-139);                          // centre of CÔNG NGHỆ
 function draw(b,e){const L=e.light,t1=28,t2=29+1/3,t3=30+2/3;
  // ---------------- camera: still for KINH, then it follows CÔNG down to the right and swings round it
  const pan=kf(b,[[t3-.42,0],[t3,1,E.io3]]),set=b>t3?.05*exp(-(b-t3)*6)*sin((b-t3)*18):0,k3=ph(b,t3,32),hit=kick(b,[t1,t2,t3],9);
  const yaw=lerp(.035*sin((b-28)*.9),lerp(.42,.20,E.ioS(k3))*(1-E.i2(ph(b,31.55,31.95))),pan),zoom=lerp(1+.012*(b-28),1.47,pan)*(1+.018*hit+set);
  const tx=(cx+lerp(0,.1,k3))*pan,ty=lerp(0,cy+.55,pan),d=D/zoom;e.look([tx+sin(yaw)*d,ty+.05*d*pan,cos(yaw)*d],[tx,ty,-.3*pan],30);
  // ---------------- letters: the two halves of the shed close on the cord exactly on the beat
  const a0=ph(b,27.86,t1),offA=36*E.i3(ph(b,t2-.34,t2-.02)),pullA=ph(b,t2-.34,t2-.05),offB=30*E.i3(ph(b,t3-.36,t3-.03));
  jaw(kinh,(l,i)=>{const f=i%2,s=E.i3(clamp(a0*1.35-(3-i)*.08)),th=b<t1?(1-s)*(f?1.5:-1.5):0,after=b>t1?exp(-(b-t1)*9)*sin((b-t1)*32)*.10*(f?1:-1):0,wob=pullA>0&&b<t2?-.13*pullA**2:b>=t2?-.13*exp(-(b-t2)*7)*cos((b-t2)*24):0;
   l.h.rotation.set(th+after,0,wob*(1-.1*i));const back=kf(b,[[t2-.1,0],[t2+.02,1,E.o2]]);l.h.position.set(l.x,l.y,lerp(f?.62:-.72,i%2?.30:-.30,back))});
  jaw(doanh,(l,i)=>{const f=i%2,s=E.i3(clamp(a0*1.35-i*.06)),th=b<t1?(1-s)*(f?1.5:-1.5):0,after=b>t1?exp(-(b-t1)*9)*sin((b-t1)*32)*.10*(f?1:-1):0;
   l.h.rotation.set(th+after,-.5*pullA**2,-.35*pullA**2*(.6+rnd(i)));l.h.position.set(l.x+offA,l.y,(f?.62:-.72)+pullA**2*.7)});
  kinh.visible=b<t3;doanh.visible=b<t2;
  // letters of the second name spring up behind the flying edge of the red cloth
  const edgeA=-15+offA;const pop=(l,i)=>{const s=ph(b,t2-.17+.10*clamp((l.x+9.6)/19.2),t2+.02*(i%2)),q=E.back(s,1.4);l.h.rotation.set((1-q)*-1.45,0,0);l.h.position.set(l.x,l.y+offB,(i%2?.30:-.30)-(1-min(1,s))*2);l.h.visible=b>t2-.18};
  jaw(te,pop);jaw(l2,pop);const up=ph(b,t3-.36,t3-.05);for(const w of[te,l2])jaw(w,(l,i)=>{l.h.rotation.x+=.6*up**2;l.h.rotation.z=.3*up**2*(rnd(i+3)-.5)});if(b>t3-.36)jaw(kinh,(l,i)=>{l.h.position.y=l.y+offB;l.h.rotation.x+=.6*up**2;l.h.rotation.z+=.3*up**2*(rnd(i+20)-.5)});
  te.visible=l2.visible=b>t2-.2&&b<t3;cong.visible=b>t2-.2;nghe.visible=b>t3-.22;
  const g=1-.985*E.io3(ph(b,31.58,31.98)),gx=x=>cx+(x-cx)*g;
  jaw(cong,(l,i)=>{if(b<t3-.4)pop(l,i+9);l.h.position.y=l.y;if(b>=t3-.4){const w=up>0&&b<t3?.10*up**2:b>=t3?.10*exp(-(b-t3)*7)*cos((b-t3)*24):0;l.h.rotation.set(-w,(1-g)*1.5,0);l.h.position.set(gx(l.x),l.y,(i%2?.18:-.18)*g)}});
  jaw(nghe,(l,i)=>{const s=ph(b,t3-.20+.02*i,t3),q=E.back(s,1.4);l.h.rotation.set((1-q)*-1.45,(1-g)*1.5,0);l.h.position.set(gx(l.x),l.y,((i%2?.18:-.18)-(1-min(1,s))*2)*g)});
  uE.kEdge.value=-11+offB;
  // ---------------- cloths
  red.visible=b<t2;blue.visible=b>t2-.34&&b<t3;gold.visible=b>t3-.36;
  red.u.kOff.value=offA;red.u.kRip.value=.9*pullA;red.u.kT.value=b;blue.u.kOff.value=offB;blue.u.kRip.value=.9*up;blue.u.kT.value=b;
  blue.u.kZ.value=lerp(-3.2,ZF,E.i2(ph(b,t2-.12,t2)));gold.u.kZ.value=lerp(-3.4,ZF,E.i2(ph(b,t3-.12,t3)));gold.u.kGat.value=g;gold.u.kCx.value=cx;
  fA.mesh.visible=b>t2-.34&&b<t2;fA.k.kE.value=edgeA;fA.k.kT.value=b;fB.mesh.visible=b>t3-.36&&b<t3;fB.k.kE.value=-11+offB;fB.k.kT.value=b;
  // ---------------- cords
  const vib=(t,n,u,A,w=46)=>t>0?A*sin(n*PI*u)*exp(-t*5.5)*cos(t*w):0;
  rA.mesh.visible=b<t2;if(b<t2){const lo=1-E.i3(ph(b,27.8,t1)),hd=ph(b,27.74,27.95),sl=ph(b,t2-.40,t2-.30)*(1-ph(b,t2-.30,t2-.2)),run=(b-28)*1.1+.55*sin(TAU*3*b)/TAU*.5;
   rA.set(0,u=>{const v=u*max(hd,.02),x=lerp(-13,13,v);return[x+offA*1.3,lerp(.75,1.72,v)+lo*1.9*sin(v*8+b*9)+vib(b-t1,3,v,.42)-sl*.5*sin(v*PI*2),lo*.5*cos(v*11)]},.5,{slide:run});
   rA.set(1,u=>{const v=u*max(hd,.02),x=lerp(13,-13,v);return[x+offA*1.3,lerp(-2.05,-3.35,v)-lo*1.9*sin(v*8+b*9)+vib(b-t1,3,v,-.42)-sl*.5*sin(v*PI*2),lo*.5*sin(v*11)]},.5,{slide:run});rA.done()}
  rB.mesh.visible=b>t2-.2&&b<t3;if(rB.mesh.visible){const lo=1-E.i3(ph(b,t2-.2,t2)),Z=[[-8.6,8],[-3.4,-8],[1.9,8],[7.1,-8]];
   rB.set(0,u=>{const k=u*3,i=min(2,floor(k)),f=k-i,x=lerp(Z[i][0],Z[i+1][0],f),y=lerp(Z[i][1],Z[i+1][1],f);return[x+(lo*1.6*sin(f*7+b*14+i)+vib(b-t2,3,f,.36*(i%2?-1:1))),y+offB*1.3,lo*.6*cos(f*9)]},.44,{slide:(b-t2)*1.2});rB.done()}
  rC.mesh.visible=b>t3-.25;if(rC.mesh.visible){const s=ph(b,t3-.25,t3),q=E.i2(s),lo=1-q,hd=max(.03,ph(b,t3-.25,t3-.05)),ry=lerp(4.6,1.93,q)+(b>t3?.22*exp(-(b-t3)*7)*sin((b-t3)*36):0),rz=lerp(3,.78,q),spin=(b-t3)*.9;
   rC.set(0,u=>{const v=u*hd,x=cx+lerp(-11,11,v)*1,a=v*TAU*7.5+spin+.9;return[gx(x),cy+.02+ry*sin(a),rz*cos(a)*lerp(.6,1,g)-.05]},.31,{slide:(b-t3)*1.5});rC.done()}
  // ---------------- light
  Object.assign(L,{bg:C.night,key:1.5,sky:.6,amb:.13,F:{x:tx,y:ty,z:-.4,r:lerp(11.8,9.5,pan),d:50}});L.dir=[-.55,.8,.8];L.soft=.10;return 1}
 const over=(b,e)=>{const g=e.g,k=ph(b,28-.12,28.05);if(k<=0||b>31.9)return;const gg=1-E.io3(ph(b,31.58,31.92));g.save();g.translate(960,0);g.scale(gg,1);g.translate(-960,0);g.beginPath();g.rect(60,20,560*E.o3(k),240);g.clip();
  const t3=30+2/3,edge=ph(b,t3-.2,t3-.04);serif(g,'Trường',92,178,132,edge>.45?C.navy:C.white,{w:420,ls:-.01});g.restore()};
 return{sc,draw,over}}
