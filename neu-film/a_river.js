// A3 (beats 8-11.667): the threads of the red bar are a river; the shuttle is the boat; the river contracts into TẾ.
import {T,C,G,clamp,lerp,ph,E,kick,lin,outline,serif} from './engine.js';
import {shuttle} from './a_shuttle.js';
const {sin,cos,PI,abs,min,max,pow,exp,log}=Math,tri=1/3;
export const Q=145,HW=53,CX=c=>235+Q*c,RY=r=>395+Q*r;           // the thread grid of the poster (px)
// ------------------------------------------------------------------ TẾ as points: L3 = Saira black extended, L4 = the same letters stretched onto the thread grid
export const CAP3=500,BASE3=872;const s3=CAP3/688;
let _L;export const lay=()=>_L??=(()=>{const t=outline('T',688,{wd:1,wg:1,step:1e9})[0],e=outline('Ế',688,{wd:1,wg:1,step:1e9});const wT=695,wE=709,ex=225,tot=wT+wE+2*ex+ex*1.2,x0=960-tot*s3/2;
 const P=(p,x)=>[x+p[0]*s3,BASE3+p[1]*s3];
 const T3=t.slice(0,8).map((p,i)=>{const q=P(p,x0+ex*s3);if(i==2||i==3)q[0]-=ex*s3;if(i==4||i==5)q[0]+=ex*s3;return q}),xe=x0+(wT+2*ex)*s3;
 const E3=e[0].slice(0,12).map((p,i)=>{const q=P(p,xe);if([2,3,6,7,10,11].includes(i))q[0]+=ex*1.2*s3;return q}),sh=ex*.6*s3;
 const C3=e[1].slice(0,9).map(p=>{const q=P(p,xe);q[0]+=sh;return q}),A3=e[2].slice(0,6).map(p=>{const q=P(p,xe);q[0]+=sh;return q});
 const a=RY(0)-HW,b=RY(0)+HW,m0=RY(2)-HW,m1=RY(2)+HW,z0=RY(4)-HW,z1=RY(4)+HW,s0=CX(3)-HW,s1=CX(3)+HW,e0=CX(7)-HW,e1=CX(7)+HW,L=-60,R=1980;
 const T4=[[s0,z1],[s0,b],[L,b],[L,a],[1146,a],[1146,b],[s1,b],[s1,z1]],E4=[[e0,z1],[e0,a],[R,a],[R,b],[e1,b],[e1,m0],[R,m0],[R,m1],[e1,m1],[e1,z0],[R,z0],[R,z1]];
 return{T3,E3,C3,A3,T4,E4,C4:circ4()}})();
export const CIRC={x:1500,y:213,w:176,h:86,t:60};              // circumflex on the poster: apex centre, half width, rise, stroke
function circ4(){const{x,y,w,h,t}=CIRC;return[[x-w,y+h+t/2],[x-w,y+h-t/2+4],[x-14,y-t/2],[x+14,y-t/2],[x+w,y+h-t/2+4],[x+w,y+h+t/2],[x+w-6,y+h+t/2],[x,y+t/2+4],[x-w+6,y+h+t/2]]}
export const ACC={x:1742,y:122,rot:.565,s:1.46};                // the acute = the shuttle (px centre, angle, half-length in units)
export const poly=(g,p)=>{p.forEach((q,i)=>i?g.lineTo(q[0],q[1]):g.moveTo(q[0],q[1]));g.closePath()};
const mixP=(a,b,t)=>a.map((p,i)=>[lerp(p[0],b[i][0],t),lerp(p[1],b[i][1],t)]);
// ------------------------------------------------------------------ river
const n=30,YH=84,K=1052,ST=[8,8+2*tri,9+tri],DX=[930,830,1650];
export const boatX=b=>-330+ST.reduce((s,t,k)=>s+(b>t?DX[k]*(1-exp(-3.1*(b-t))):0),0)+60*(b-8);
const camX=b=>760*(b-8)+ST.reduce((s,t)=>s+(b>t?620*(1-exp(-3.1*(b-t))):0),0)-1500*exp(-5*(b-8));
const calm=b=>E.ioS(ph(b,8.0,8.5))*(1-E.io3(ph(b,9.36,9.72)));
const Yi=i=>lerp(YH+58,1150,pow(i/(n-1),1.62)),IB=17.4;                    // boat rides between line 17 and 18
function height(X,Zd,b){const f=min(1,2.6/Zd);return .56*sin(X*.0039+Zd*.95+b*2.2)+.30*f*sin(X*.0075-Zd*1.25+b*3.7+1.3)+.16*f*f*sin(X*.0151+Zd*2.3+b*5.9)}
export function lineY(i,x,b){const y0=Yi(i),S=(y0-YH)/K,X=(x-960)/S+camX(b);let h=height(X,1/S,b)*50*S*calm(b);
 const d=(i-IB)/3.1,bx=boatX(b),u=x-bx,near=exp(-d*d),str=.55+kick(b,ST,2.6);
 h+=near*calm(b)*(-20*str*exp(-pow((u-150)/90,2))+16*str*exp(-pow((u+30)/150,2))+(u<-120?15*str*sin((u+120)*.030)*exp((u+120)/560):0));return y0+h}
const bands=()=>{const L=lay(),s=s3,b=y=>BASE3-y*s;return[[b(1072),b(984),3],[b(906),b(748),6],[b(688),b(510),7],[b(434),b(261),7],[b(178),b(0),7]]};
let TG;const target=i=>(TG??=bands().flatMap(([a,z,k])=>Array.from({length:k},(_,j)=>({y:a+(j+.5)/k*(z-a),h:(z-a)/k}))))[i];
function drawLine(g,i,b,fillBelow){const q=E.io3(ph(b,9.46+.010*abs(i-15),9.86)),S=(Yi(i)-YH)/K,t=target(i),v0=1-E.o3(ph(b,8,8.42)),uy=(i+.5)*36,lw=lerp(lerp(1.5,13.5,pow(S,1.05)),2.6,v0)*(1-q)+(t.h+1.2)*pow(q,2.2);
 g.beginPath();const st=calm(b)<=0?1920:12;for(let x=-40;x<=1960;x+=st){const y=lerp(lerp(lineY(i,x,b),uy,v0),t.y,q);x>-40?g.lineTo(x,y):g.moveTo(x,y)}if(st>100){g.lineTo(1960,lerp(lerp(lineY(i,1960,b),uy,v0),t.y,q))}
 g.strokeStyle=C.white;g.lineWidth=lw;g.globalAlpha=lerp(lerp(.62,1,S),1,q);g.stroke();g.globalAlpha=1}
// golden thread behind the boat
function wake(g,b){const bx=boatX(b)-150,tail=lerp(-60,2300,E.i3(ph(b,9.42,9.78)));if(tail>bx)return;const p=()=>{g.beginPath();for(let x=tail;x<bx+30;x+=16)g.lineTo(x,lineY(IB,x,b)+4);g.lineTo(bx+30,lineY(IB,bx+30,b)+4)};g.strokeStyle=C.gold;g.lineCap='round';p();g.lineWidth=9;g.stroke();g.strokeStyle='#ffe3a3';p();g.lineWidth=3;g.stroke();g.lineCap='butt'}

const BAR=[11,11+tri],DOCK=10+tri,DK=[142,137,.52,1.60];
// bar i shoots past the frame edge on its beat and springs back
const shoot=(b,T)=>b<T?E.i3(ph(b,T-.20,T)):(1-E.io3(ph(b,T+.02,T+.27)));
export function drawTe(g,b,acute){const L=lay(),m=E.i3(ph(b,11.44,11.667)),lx=E.io3(ph(b,9.86,10)); let xs=1;
 if(b<10)xs=exp(log(260)*(1-pow(ph(b,9.80,10),1.25)));else xs=1-.10*exp(-8*(b-10))*cos((b-10)*27);
 const mv=(p,ids,d)=>p.map((q,i)=>ids.includes(i)?[q[0]+d,q[1]]:q);
 let t=mixP(L.T3,L.T4,m),e=mixP(L.E3,L.E4,m),c=mixP(L.C3,L.C4,m);
 const a1=shoot(b,BAR[0]),a2=shoot(b,BAR[1]);t=mv(t,[2,3],-900*a1);e=mv(e,[6,7],900*a1);e=mv(e,[2,3,10,11],900*a2);t=mv(t,[2,3],-900*a2*0);
 const xt=(L.T3[6][0]+L.T3[5][0])/2,xe=(L.E3[4][0]+L.E3[6][0])/2,sx=(p,c)=>xs==1?p:p.map(q=>[c+(q[0]-c)*xs,q[1]]);
 poly(g,sx(t,xt));poly(g,sx(e,xe));poly(g,sx(c,xe));if(acute>0){const A=L.A3,cx=(A[0][0]+A[3][0])/2,cy=(A[0][1]+A[3][1])/2;poly(g,sx(A.map(q=>{const u=q[0]-cx,v=q[1]-cy;return[cx+u*acute,cy+v*lerp(.6,1,acute)]}),xe))}}

export default eng=>{const scene=new T.Scene(),boat=shuttle();scene.add(boat);
 // where the shuttle docks as the accent of Ế while the word is in its A3 layout
 const dockPos=b=>{const A=lay().A3,m=E.i3(ph(b,11.44,11.667));return{x:lerp((A[0][0]+A[3][0])/2+DK[0],ACC.x,m),y:lerp(DK[1],ACC.y,m),r:lerp(DK[2],ACC.rot,m),s:lerp(DK[3],ACC.s,m)}};
 return{b0:8,b1:11.667-1e-4,N:b=>b<8.35?22:b>9.7&&b<10.12?24:(b>10.75||(b>10.15&&b<10.45))?18:13,scene,under:true,draw(b,e){const g=e.ug;g.fillStyle=C.red;g.fillRect(0,0,1920,1080);e.post.vg=.20;e.post.bloom=0;
  const river=b<9.86,sail=b<9.9;
  if(river){for(let i=0;i<n;i++)if(i<IB||b>9.75)drawLine(g,i,b);if(b<9.8)wake(g,b)}
  else{const hit=b>10?10*exp(-7*(b-10))*cos((b-10)*36):0,z=1+.016*E.o2(ph(b,10,11.6))*(1-E.i3(ph(b,11.44,11.667)));g.save();g.translate(960+hit,540);g.scale(z,z);g.translate(-960,-540);g.beginPath();drawTe(g,b,1-E.i2(ph(b,DOCK-.05,DOCK+.03)));g.fillStyle=C.white;g.fill();
   const cp=ph(b,9.89,10.06),out=E.i3(ph(b,11.585,11.665));if(cp>0){const xs=exp(log(12)*(1-E.o3(cp)))*exp(log(14)*out),x0=lay().T3[2][0];g.save();g.beginPath();g.rect(0,900,1920,180);g.clip();g.translate(x0,996);g.scale(xs,1);g.globalAlpha=1-out;const w=serif(g,'tế',0,0,80,C.white,{w:700});serif(g,'(đgt.) qua sông, sang ngang; cứu giúp',w+24,0,80,C.white,{w:430});g.restore()}g.restore()}
  // the boat
  let x,y,r,tilt,s,glow=.10;if(sail){x=boatX(b);y=lineY(IB,x,b);const sl=(lineY(IB,x+150,b)-lineY(IB,x-150,b))/300;r=-Math.atan(sl)*.9+.17*kick(b,ST,5)*(1-exp(-18*max(0,b-ST.filter(t=>t<=b).pop())));y-=16;tilt=.92;s=2.35}
  else{const d=dockPos(b),t=ph(b,DOCK-.36,DOCK),q=E.i2(t);if(t<=0){x=2600;y=300;r=0;tilt=PI/2;s=2.35}else{const k=1-q;x=d.x+1500*k;y=d.y-90*sin(PI*q)*k-160*k*k;r=lerp(-.55,d.r,E.io3(t));tilt=lerp(1.0,PI/2,E.ioS(t));s=lerp(2.35,d.s,q);
    const v=b-DOCK;if(v>0){r+=.20*exp(-7*v)*sin(v*30);s*=1+.10*exp(-9*v)*cos(v*30)}for(const T of BAR)if(b>T)r+=.05*exp(-9*(b-T))*sin((b-T)*34)}}
  boat.position.set((x-960)/100,(540-y)/100,.4);boat.scale.setScalar(s);boat.rotation.set(0,0,0);boat.rotation.order='ZXY';boat.rotation.z=r;boat.rotation.x=tilt;boat.userData.glow.value=glow;
  e.look([0,0,30.63],[0,0,0],20,{up:[0,1,0]});Object.assign(e.light,{bg:C.red,key:1.55,sky:.75,amb:.16,soft:.12,dir:[-.5,.75,.62],F:{x:boat.position.x,y:boat.position.y,z:1,r:3.2,d:12}});return 1},
  overlay(b,e){if(b<9.75)for(let i=Math.ceil(IB);i<n;i++)drawLine(e.g,i,b)}}}
