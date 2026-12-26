// B4: the three cords meet and are braided: a true three-strand plait, x = a sin(phi), z = b sin(2 phi), strands 2pi/3 apart.
// phi only advances up to the "fell" (the point where the braid is being made); beyond it the free strands fan out and swing over each other.
import {T,C,E,ph,clamp,lerp,lin,serif,kick,Yarn} from './engine.js';
import {Rope} from './b_rope.js';
const {sin,cos,PI,tan,exp,abs,min,max,floor,hypot,sqrt,pow}=Math,TAU=2*PI;
const kf=(b,k)=>{if(b<=k[0][0])return k[0][1];for(let i=1;i<k.length;i++)if(b<k[i][0]){const[a,v]=k[i-1],[z,w,e]=k[i];return lerp(v,w,(e||(t=>t))((b-a)/(z-a)))}return k[k.length-1][1]};
export const FINAL={D:24,r:5*24/(540/tan(PI/12)),pitch:32*24/(540/tan(PI/12))};            // hand-off thread: 10 px wide, one full twist every 32 px
export function braid(){
 const sc=new T.Scene(),r=.5,a=1.02,bz=.62,La=6.4,Y0=-1.2,Ylo=-14,Yhi=30,cols=[C.gold,C.blue,C.red];                 // gold starts in the middle
 const R=new Rope(3,760,cols,{pitch:5.4,silk:.85,emi:.10});sc.add(R.mesh);
 const th=new Yarn({n:1,seg:4,ply:3,pitch:FINAL.pitch,silk:.7,plyCols:[C.blue,C.red,C.gold],path:'vec3 path(float u,vec4 A,vec4 B){return vec3(0.,A.x+(u-.5)*40.,0.);}'});th.set(0,[0,0,0,0],[0,0,0,0],C.white,FINAL.r);th.done();sc.add(th.mesh);
 const T1=35+1/3,land=f=>pow(f,2.3),N=b=>{const x=b<34?(b-32)*3:6+(b-34)*6,k=floor(x+1e-6),f=x-k;return b<32?0:min(14,k+land(f)-(k>0?.055*exp(-f*8)*sin(f*20):0))},Nl=b=>clamp(b<34?(b-32)*3:6+(b-34)*6,0,14);
 const smin=(x,y,k)=>{const h=clamp(.5+.5*(y-x)/k);return lerp(y,x,h)-k*h*(1-h)},K=TAU/La;
 function draw(b,e){const L=e.light,yf=Y0+N(b)*La/6,yl=Y0+Nl(b)*La/6,fan=E.ioS(ph(b,32.02,32.5))*(1-E.io3(ph(b,35.1,T1))),taut=b>T1?1:E.i4(ph(b,35.12,T1)),q=E.io3(ph(b,T1+.02,T1+.27));
  const enter=1-E.i3(ph(b,31.86,32)),hitV=b>32?exp(-(b-32)*6)*sin((b-32)*40)*.10:0,snap=b>T1?exp(-(b-T1)*9)*cos((b-T1)*60)*.30*(1-q):0;
  const yc=lerp(yl+.6,yl-2,E.ioS(ph(b,35,T1)));
  const sg=R.seg,shr=lerp(1,FINAL.r/(r*1.95),q);
  for(let i=0;i<3;i++){const o=i*TAU/3,sd=i==0?0:i==1?1:-1;
   R.set(i,u=>{const y=lerp(Ylo,Yhi,u),yy=yc+(y-yc)*(1-.32*taut),h=max(0,y-yf-.2),lim=max(Y0,yf);
    const ff=K*smin(max(yy,Y0),b>=T1?1e3:lerp(lim+.25*E.ioS(ph(b,32,32.25)),1e3,taut*taut),.9),p=ff-K*Y0+o;
    const A=1+fan*pow(h/2.5,1.65),Bz=1+fan*pow(h/3.4,1.5),s=1-.20*taut;
    let x=a*A*s*sin(p),z=bz*Bz*s*sin(2*p)+hitV*sd;
    if(enter>0)x+=sd*(13*enter+.06*enter*(y-2)*(y-2));
    x+=snap*sin((y-yc)*.42);
    if(q>0){const w=p+(y-yc)*q*q*9+q*5,rr=r*1.1547*shr,hx=sin(w)*rr,hz=cos(w)*rr,m=E.ioS(clamp(q*1.8));x=lerp(x*shr,hx,m);z=lerp(z*shr,hz,m)}
    return[x,y,z]},r*shr,{from:0,up:[0,0,1],lay:r})}
  R.done();const done=q>.80;R.mesh.visible=!done;th.mesh.visible=done;if(done){th.set(0,[yc,0,0,0],[0,0,0,0],C.white,FINAL.r*lerp(1.5,1,ph(q,.8,1)));th.done()}
  // ---------------- camera: rides with the fell, dives below it, orbits and rolls, then is thrown back by the snap
  const d=kf(b,[[31.86,22],[32,21],[33,9.5,E.io3],[34,7,E.ioS],[35.1,5.6,E.ioS],[T1,10,E.i2],[T1+.26,FINAL.D,E.o3]]);
  const el=kf(b,[[32.1,0],[33.1,-.26,E.ioS],[34.2,-.44,E.ioS],[35.0,-.34,E.ioS],[T1,0,E.io3]]),az=kf(b,[[32.1,0],[33.2,.55,E.ioS],[35.1,TAU*.80,E.ioS],[T1,TAU,E.io3]]),rl=kf(b,[[32.1,0],[33.3,-.38,E.ioS],[34.6,.5,E.ioS],[T1,0,E.io3]]);
  const ce=cos(el),p=[sin(az)*ce*d,yc+sin(el)*d,cos(az)*ce*d],sx=.185*E.ioS(ph(b,32,32.5))*(1-E.ioS(ph(b,33.9,34.5)));
  e.look(p,[0,yc,0],30,{roll:rl,sx,ap:b>32.3&&b<T1?.10*ph(b,32.3,33):0});
  Object.assign(L,{bg:C.night,fa:d+4,fb:d+17,key:1.55,sky:.5,amb:.05,keyC:'#fff0dc',skyC:'#a9c4ff',F:{x:0,y:yc,z:0,r:clamp(d*.55,6,11),d:50}});L.dir=[-.55,.62,.6];Object.assign(e.post,{bloom:.25,vg:.28});return 1}
 const over=(b,e)=>{const k=ph(b,32,32.22),o=ph(b,33.95,34.15);if(k<=0||o>=1)return;const g=e.g;g.save();g.beginPath();g.rect(0,840-40,1920,150);g.clip();serif(g,'Ba trường, một sợi.',118,930+(1-E.o4(k))*150-E.i3(o)*170,80,C.white,{w:430,ls:-.01});g.restore()};
 return{sc,draw,over}}
