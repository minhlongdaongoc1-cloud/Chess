// Module B: beats 20-36. B1 names on slats + B2 atrium (b_tower.js, b_atrium.js), B3 three cords (b_cords.js), B4 braid (b_braid.js)
import {T,C,E,ph,clamp,lerp,css,mixc,lin,mesh,mat,plane,kick,spring} from './engine.js';
import {slats,wallState,R} from './b_tower.js';
import {atrium,H,RO,NF} from './b_atrium.js';
import {cords} from './b_cords.js';
import {braid} from './b_braid.js';
const {sin,cos,PI,tan,exp,abs,min,max,floor,hypot,pow}=Math;
// keyframes: [[beat,value,ease into this key],...]
export const kf=(b,k)=>{if(b<=k[0][0])return k[0][1];for(let i=1;i<k.length;i++)if(b<k[i][0]){const[a,v]=k[i-1],[z,w,e]=k[i];return lerp(v,w,(e||(t=>t))((b-a)/(z-a)))}return k[k.length-1][1]};
const notch=b=>{const t=b*3+1e-6,k=floor(t),f=t-k;return k+f**3.2-.10*exp(-f*7)*sin(f*20)};   // one click per triplet, landing on it
export default async eng=>{
 const sc=new T.Scene(),s=slats(),at=atrium(),au=at.u,TR=1/3;sc.add(s.mesh,s.fins,at.g);
 const fov=30,D=5.4/tan(fov*PI/360),e0=1/(tan(fov*PI/360)*16/9),yF=i=>1.95+(i-15)*H,yb=yF(10)-6;
 for(let i=0;i<NF;i++)au.kY.value[i]=yF(i);
 const hoopAt=i=>i<=9?23.98:24+(i-10)/3,floorAt=i=>i<20||i>24?23.9:25+TR+(i-20)/12;       // beat on which a ring is wound shut: one hoop per triplet in the shaft, then the great rings of the atrium
 const sh=(b,k)=>{const f=floor(b*45+1e-4)/45;return f+(b-f)*k};                                   // shorter shutter for the fastest camera moves
 function tower(b,e){if(b>25.36&&b<26)b=sh(b,.92);const L=e.light,wall=b<23.6;
  wallState(s,b);s.u.kTop.value=1e3;s.mesh.position.y=0;s.mesh.visible=b<24.1;s.fins.visible=!s.mesh.visible;
  if(wall){at.g.visible=false;const cx=lerp(-4,4,(b-20)/4);e.look([cx,0,-R+D],[cx,0,-R],fov,{sx:e0*cx/D/2});s.u.kWrap.value=s.u.kFin.value=0;
   Object.assign(L,{bg:C.night,key:1.0,sky:.55,amb:.12,F:{x:0,y:0,z:-R,r:11.5,d:40}});L.dir=[-.55,.62,.8];e.post.bloom=.12;return 1}
  // ---- 23.6-24 the wall bends round us while we rush in and tip up; 24 the fins snap open
  s.u.kWrap.value=kf(b,[[23.62,0],[23.96,1,E.io3]]);s.u.kFin.value=kf(b,[[23.88,0],[24,1,E.i2]]);
  const y0=yb-1.2;s.mesh.position.y=s.fins.position.y=y0;s.u.kTop.value=-y0;
  const y=b<24?y0+kf(b,[[23.6,0],[24,1.2,E.i2]]):kf(b,[[24,yb],[25,yb+3*H],[25+TR,.6,E.i2],[26,7,E.ioS],[27,11,E.io3],[27.62,11.5],[27.86,1.35,E.i3]]);
  const pit=kf(b,[[23.7,0],[24,PI/2,E.io3],[25.44,PI/2],[26,-PI/2,E.io3]]);
  const cz=kf(b,[[23.6,D-R],[23.9,1.1,E.io3],[25.2,.4],[25.44,0,E.ioS]]),fv=kf(b,[[23.6,30],[23.92,80,E.io3],[25.4,80],[26,50,E.ioS]]);
  const yw=b<24?0:-(notch(b)-72)*PI/24,cp=cos(pit),sp=sin(pit),d=[-cp*sin(yw),sp,-cp*cos(yw)],up=[sp*sin(yw),cp,sp*cos(yw)],rt=[cos(yw),0,-sin(yw)]; // turning = yaw about the shaft, so the horizon stays level in the flip
  e.look([0,y,cz],[d[0],y+d[1],cz+d[2]],fv,{up});
  const upk=E.ioS(clamp((sin(pit)+.35)/1.1));
  Object.assign(L,{bg:mixc(C.navy,'#7FA9E8',upk),key:lerp(1.1,.85,upk),sky:lerp(.6,.5,upk),amb:lerp(.35,.4,upk),skyC:'#b9d2ff',fa:lerp(17,24,upk),fb:lerp(46,120,upk),F:{x:0,y:y+(pit>0?7:-10)*abs(sin(pit)),z:0,r:13,d:60}});{const w=E.ioS(ph(b,23.6,23.98)),q=(a,z)=>lerp(a,z,w);L.dir=[q(-.55,-.16),q(.62,1),q(.8,.12)];L.soft=q(.09,.16);if(w<1){L.key=q(1,L.key);L.sky=q(.55,L.sky);L.amb=q(.12,L.amb);L.skyC=mixc('#e9efff','#b9d2ff',w);L.bg=mixc(C.night,L.bg,w)}}   // the light tips over with the camera
  // ---- floors are wound on, one per triplet
  at.g.visible=b>23.86;at.sky.visible=pit>-.2;
  for(let i=0;i<NF;i++){const t=floorAt(i),h=hoopAt(i),A=i<15?h:t;au.kSw.value[i]=b>=t?1:E.i2(ph(b,t-.34,t));au.kHot.value[i]=b>=t&&t>25?exp(-(b-t)*8):0;at.uH.kSw.value[i]=b>=h?1:pow(ph(b,h-1/3,h),1.7);at.uH.kHot.value[i]=b>=h?exp(-(b-h)*8):0;
   au.kA0.value[i]=i*2.4+(i%2?1:-1)*max(0,b-A)*.22}
  const lo=b<25.2?9:7,hi=b<26?NF:18;au.kOff.value=lo;at.floors.count=at.rails.count=hi-lo;
  at.hoops.visible=b<25.5;at.hoops.count=max(0,14-lo);
  // the label plugs the shaft at 26, the blue annulus is wound on at 26 1/3, the red ramp at 26 2/3
  const ty=b<26?-20*(1-E.i2(ph(b,25.55,26))):.3*exp(-(b-26)*10)*sin((b-26)*30);
  at.lab.visible=b>25.6;au.kY.value[NF+1]=ty+.02;const q=1.9*(1-E.o3(ph(b,25.6,26.02))),l=hypot(rt[0],rt[2])||1;au.kRot.value.set((rt[0]*cos(q)-rt[2]*sin(q))/l,(rt[2]*cos(q)+rt[0]*sin(q))/l);
  const an=26+TR,ra=26+2*TR;at.ann.visible=b>an-.34;au.kSw.value[NF]=E.i2(ph(b,an-.34,an));au.kHot.value[NF]=b>=an?exp(-(b-an)*8):0;
  at.ramp.visible=b>ra-.34;au.kSw.value[NF+2]=E.i2(ph(b,ra-.34,ra));au.kHot.value[NF+2]=b>=ra?exp(-(b-ra)*8):0;au.kY.value[NF+2]=-.4;au.kA0.value[NF+2]=-.08-(b-27)*.35;
  // ---- 27 2/3: the rails unwind, the red ring of the label closes like dye and we fall into it: the disc becomes the red field of B3
  const un=ph(b,27.62,27.86);for(let i=0;i<NF;i++)au.kSw.value[i]!==undefined&&(at.uR.kSw.value[i]=au.kSw.value[i]*(1-E.i2(clamp((un*1.5-(15-i)*.07)))));
  au.kDye.value=un>0?1-E.i2(ph(b,27.64,27.83)):1;au.kDy2.value=E.i2(ph(b,27.64,27.82));if(un>0)L.bg=mixc(C.navy,C.red,E.i2(un));
  au.kEmi.value=.78;at.floors.userData.noShadow=b<25.9;e.post.bloom=.25;return 1}
 const cd=cords(),br=braid();
 return [{b0:20,b1:27.86,N:b=>b>23.62&&b<24?30:b>25.4&&b<26?72:b>27.6?20:b<20.2?14:10,scene:sc,ov:false,draw:tower},
  {b0:27.86,b1:31.96,N:b=>(b>28.98&&b<29.32)||(b>30.28&&b<30.65)?32:b>31.62?20:12,scene:cd.sc,draw:cd.draw,overlay:cd.over},
  {b0:31.96,b1:36,N:b=>b<32.02||(b>35.32&&b<35.6)?24:14,scene:br.sc,draw:br.draw,overlay:br.over}]};
