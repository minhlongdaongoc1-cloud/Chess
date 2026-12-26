// flat study of the beat-12 poster: every stroke of KINH/TẾ sits on a thread grid
import {C,clamp,lerp,ph,E} from './engine.js';
const Q=145,CX=c=>235+Q*c,RY=r=>395+Q*r;
export default async eng=>[0,1,2,3].map(v=>({b0:v,b1:v+1,N:4,draw(b,e){const g=e.g;g.fillStyle=C.paper;g.fillRect(0,0,1920,1080);
 const w=[125,112,100,125][v];
 // strokes: [word, kind, a0,b0,a1,b1] warp: x at y ; weft: y at x
 const S=[];const warp=(k,x0,y0,x1,y1,ww=w)=>S.push({k,t:0,p:[[x0-ww/2,y0],[x0+ww/2,y0],[x1+ww/2,y1],[x1-ww/2,y1]]});const weft=(k,x0,y0,x1,y1,ww=w)=>S.push({k,t:1,p:[[x0,y0-ww/2],[x1,y1-ww/2],[x1,y1+ww/2],[x0,y0+ww/2]]});
 const T=-20,B=1100;
 warp('b',CX(0),T,CX(0),B);warp('b',CX(0)+w*.62,540,CX(1)+40,T,w*1.0);warp('b',CX(0)+w*.62,540,CX(1)+40,B,w*1.0);
 warp('b',CX(2),T,CX(2),B);warp('b',CX(4),T,CX(4),B);warp('b',CX(4),T,CX(6),B,w*1.05);warp('b',CX(6),T,CX(6),B);warp('b',CX(8),T,CX(8),B);warp('b',CX(10),T,CX(10),B);weft('b',CX(8),RY(1),CX(10),RY(1),w*.86);
 weft('r',-20,RY(0),CX(7)-w/2-34,RY(0));warp('r',CX(3),RY(0),CX(3),RY(4)+w/2);warp('r',CX(7),RY(0)-w/2,CX(7),RY(4)+w/2);weft('r',CX(7),RY(0),1940,RY(0));weft('r',CX(7),RY(2),1940,RY(2));weft('r',CX(7),RY(4),1940,RY(4));
 weft('r',CX(9)-190,RY(-1)+20,CX(9)-10,RY(-1)-70,w*.62);weft('r',CX(9)-10,RY(-1)-70,CX(9)+170,RY(-1)+20,w*.62);
 const path=(s)=>{g.beginPath();s.p.forEach((q,i)=>i?g.lineTo(...q):g.moveTo(...q));g.closePath()};
 const all=k=>{g.beginPath();for(const s of S)if(s.k==k){s.p.forEach((q,i)=>i?g.lineTo(...q):g.moveTo(...q));g.closePath()}};
 const over=(x,y)=>Math.cos(Math.PI/2*((x-235)/Q+(y-395)/Q-.5))>0;
 const sh=(k,f)=>{g.save();g.shadowColor='rgba(6,13,31,.5)';g.shadowBlur=22*e.W/1920;g.shadowOffsetX=8*e.W/1920;g.shadowOffsetY=10*e.W/1920;all(k);g.fillStyle=f;g.fill('nonzero');g.restore();};
 sh('r',C.red);
 sh('b',C.blue);
 // cells where red is over
 const cells=()=>{g.beginPath();for(let c=-3;c<14;c++)for(let r=-1;r<7;r++){const x=CX(c),y=RY(r);if((((c+r)%4)+4)%4<2&&r>=0)g.rect(x-Q/2,y-Q/2,Q,Q)}};
 g.save();cells();g.clip();sh('r',C.red);g.restore();
 // diacritics always on top
 g.save();g.beginPath();g.rect(0,0,1920,RY(0)-w/2-1);g.clip();sh('r',C.red);g.restore();
 // golden shuttle as the acute
 g.save();g.translate(CX(9)+205,RY(-2)+10);g.rotate(-.62);g.shadowColor='rgba(6,13,31,.45)';g.shadowBlur=20*e.W/1920;g.shadowOffsetY=10*e.W/1920;g.beginPath();g.moveTo(-150,0);g.quadraticCurveTo(0,-62,150,0);g.quadraticCurveTo(0,62,-150,0);g.fillStyle=C.gold;g.fill();g.restore();
 return 0}}));
