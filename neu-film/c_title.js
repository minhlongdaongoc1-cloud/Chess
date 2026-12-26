// Scene C5: the opening's instrument comes back. The 4th harmonic paints KINH TE QUOC DAN in its lobes; this time the words leap up and stand on the string.
import {C,E,ph,lerp,clamp,BEAT,layout,outline,serif,css} from './engine.js';
const {sin,cos,PI,abs,min,max,pow,exp,floor}=Math,TAU=2*PI;
const WORDS=['KINH','TẾ','QUỐC','DÂN'],SUB='ĐẠI HỌC',LEN=1836,FIT=.83;
export const YA=628,YS=700; // height of the string while it is plucked / while it carries the title
const env=(u,n)=>pow(abs(sin(n*PI*u)),.55);
// ---------------------------------------------------------------- letters: bodies may bend, accents and dots stay rigid (a sheared acute would turn into a grave)
export const rigid=o=>{const g={};for(const c of o){let lo=1e9,hi=-1e9,x0=1e9,x1=-1e9;for(const p of c){lo=min(lo,p[1]);hi=max(hi,p[1]);x0=min(x0,p[0]);x1=max(x1,p[0])}const top=hi<-97,bot=lo>1.5;if(top||bot){const k=c.letter+(top?'t':'b'),q=g[k]??=({x0:1e9,x1:-1e9,y:top?-1e9:1e9});q.x0=min(q.x0,x0);q.x1=max(q.x1,x1);q.y=top?max(q.y,hi):min(q.y,lo);c.acc=q}else c.acc=null}return o};
// contours through map(x,y)->[X,Y]; sx, syAt(x) = plain scale used inside rigid parts
export const warpR=(g,o,map,sx,syAt)=>{for(const c of o){let f=1;if(c.acc){const q=c.acc,ax=(q.x0+q.x1)/2,[X,Y]=map(ax,q.y),sy=syAt(ax),h=2,t=clamp((map(ax+h,q.y)[1]-map(ax-h,q.y)[1])/(2*h*sx),-.10,.10);for(const p of c){const u=(p[0]-ax)*sx,x=X+u,y=Y+(p[1]-q.y)*sy+u*t;f?g.moveTo(x,y):g.lineTo(x,y);f=0}}else for(const p of c){const[x,y]=map(p[0],p[1]);f?g.moveTo(x,y):g.lineTo(x,y);f=0}g.closePath()}};
// outline at cap 100, grouped by letter, with ink box per letter and for the word
const O=new Map(),group=(str,wd,wg)=>{const w=[...str].map((c,i)=>typeof wg=='function'?wg(i):wg),key=str+wd.toFixed(4)+w.map(v=>v.toFixed(2)).join();let r=O.get(key);if(!r){r=[];let a=1e9,b=-1e9,t=1e9,d=-1e9;
 for(const c of rigid(outline(str,100,{wd,wg:i=>w[i],step:2.2}))){const q=r[c.letter]??=({c:[],x0:1e9,x1:-1e9});q.c.push(c);for(const p of c){q.x0=min(q.x0,p[0]);q.x1=max(q.x1,p[0]);t=min(t,p[1]);d=max(d,p[1])}}
 r.forEach(q=>{q.xm=(q.x0+q.x1)/2;a=min(a,q.x0);b=max(b,q.x1)});r.a=a;r.b=b;r.t=t;r.d=d;if(O.size>300)O.clear();O.set(key,r)}return r};
let TT;const setup=()=>TT??=(()=>{
 const wd=.02,all=group('KINH TẾ QUỐC DÂN',wd,1),s=17/(all.b-all.a)*100/100,k100=1700/(all.b-all.a),x0=110-all.a*k100,L=layout('KINH TẾ QUỐC DÂN',100,{wd,wg:1});
 const pos=[0,5,8,13].map(i=>x0+L[i].x*k100),ref=WORDS.map(w=>group(w,wd,1)),base=YS-22,cap=100*k100;
 // lobe setting: every word as wide as its lobe
 let lo=1e9,hi=-1e9;for(const w of WORDS){const r=group(w,0,1);lo=min(lo,r.t);hi=max(hi,r.d)}
 const A0=290,cap2=2*A0/(hi-lo)*100,Ww=FIT*LEN/4;
 const lob=WORDS.map(w=>{let p=0,q=1;const r=Ww/cap2;for(let i=0;i<18;i++){const m=(p+q)/2;layout(w,1,{wd:m,wg:1}).W<r?p=m:q=m}const o=group(w,p,1);return{wd:p,lo:lerp(lo,o.t,.5),hi:lerp(hi,o.d,.5)}});
 // DAI HOC: one black block, ink edges exactly those of KINH
 const W=(ref[0].b-ref[0].a)*k100,dw=.30,o=group(SUB,dw,1),ds=W/(o.b-o.a),dh={wd:dw,s:ds,ref:o,x:110-o.a*ds,base:base-cap-25-o.d*ds};
 return{wd,s:k100,cap,pos,ref,lob,base,A0,dh}})();
// ---------------------------------------------------------------- the string (same recipe as the opening)
const curve=(g,n,amp,y)=>{g.beginPath();g.moveTo(-60,y);const N=n*48,x0=960-LEN/2;for(let i=0;i<=N;i++){const k=min(n-1,floor(i/48)),v=(1-cos(PI*(i-k*48)/48))/2;g.lineTo(x0+(k+v)/n*LEN,y+amp*pow(abs(sin(PI*v)),.55)*(k%2?-1:1))}g.lineTo(1980,y)};
// soft light around a curve: same energy as in the opening, in fine steps so that it does not band while the string rests
const HW=[72,62,53,45,38,32,26.5,22,18,14.5,11.5,9,7],HA=HW.map((w,i)=>{const f=r=>.56*exp(-r/7.4);return f(w/2)-(i?f(HW[i-1]/2):0)});
const halo=(g,k,ga)=>{g.strokeStyle='#ff9a1a';HW.forEach((w,i)=>{g.globalAlpha=ga*min(1,HA[i]*k);g.lineWidth=w;g.stroke()})};
function vib(g,o){const{n,A,y}=o,ga=g.globalAlpha,M=o.M??26,lw=o.lw??4.6,vis=clamp(A/(o.vis??26));g.lineJoin='round';g.lineCap='butt';
 if(A>.5){const gr=g.createLinearGradient(0,y-A,0,y+A),B=o.tone??'11,88,181',h=o.haze??.42;gr.addColorStop(0,`rgba(${B},${h*.24})`);gr.addColorStop(.5,`rgba(${B},${h})`);gr.addColorStop(1,`rgba(${B},${h*.24})`);
  g.beginPath();const x0=960-LEN/2,N=n*48,pt=(i,s)=>{const k=min(n-1,floor(i/48)),v=(1-cos(PI*(i-k*48)/48))/2;g.lineTo(x0+(k+v)/n*LEN,y+s*A*pow(abs(sin(PI*v)),.55))};for(let i=0;i<=N;i++)pt(i,1);for(let i=N;i>=0;i--)pt(i,-1);g.closePath();g.fillStyle=gr;g.globalAlpha=ga*vis;g.fill();
  g.strokeStyle=C.gold;g.lineWidth=1.6;for(let k=0;k<M;k++){const f=((k+(o.sh||0))%M+M)%M/M,s=sin(PI*(f-.5));g.globalAlpha=ga*vis*(.16+.52*s**4);curve(g,n,A*s,y);g.stroke()}
  for(const s of[-1,1]){curve(g,n,A*s,y);halo(g,o.glow??.95,ga*vis)}
  if(!o.front)for(const s of[-1,1]){curve(g,n,A*s,y);g.strokeStyle='#ffdf9b';g.globalAlpha=ga*vis;g.lineWidth=2.8;g.stroke()}}
 const P=o.words?.();if(P){g.globalAlpha=ga;g.fillStyle=C.white;g.fill(P,'nonzero');
  if(o.front&&A>2){g.save();g.clip(P,'nonzero');g.strokeStyle=C.blue;g.lineWidth=1.3;for(let k=0;k<M*2;k++){const f=((k+(o.sh||0)*2)%(M*2)+M*2)%(M*2)/M/2,s=sin(PI*(f-.5));g.globalAlpha=ga*.20*vis;curve(g,n,A*s,y);g.stroke()}g.restore()}}
 if(A>.5&&o.front)for(const s of[-1,1]){curve(g,n,A*s,y);g.strokeStyle='#ffdf9b';g.globalAlpha=ga*vis;g.lineWidth=2.8;g.stroke()}
 const h=o.hot||0,inst=A*sin(TAU*17*(o.t||0)+PI/2);curve(g,n,inst,y);if(vis<1||h>.05)halo(g,(1-vis)*1.5+3.2*h,ga);g.globalAlpha=ga*lerp(1,.8,vis);g.strokeStyle=o.col??'#fffaf0';g.lineWidth=lw*(1+.9*h);g.stroke();g.globalAlpha=ga}
// ---------------------------------------------------------------- scene
export function title(){
 return{b0:52,b1:60,N:b=>b<53.2?16:b>53.4&&b<54.1?18:b>=58?14:8,draw(b,e){const g=e.g,S=setup(),t=b-52,t8=b-58;
  g.fillStyle=css('#091e40',C.night,E.ioS(ph(b,52.2,59)));g.fillRect(0,0,1920,1080);Object.assign(e.post,{bloom:0,vg:.24,gr:.022});
  const A4=S.A0*(1-.10*(1-exp(-5*t)))*(1-E.io3(ph(t,.34,1.0)))*lerp(.3,1,E.o3(clamp(t/.05)))*(1+.05*exp(-t*14)*cos(t*40));
  const A1=t8>0?52*exp(-t8*1.45)*(1-E.ioS(ph(t8,.9,1.62)))*lerp(.3,1,clamp(t8/.04)):0;
  // the words push off: they fly up, the string recoils down
  const rec=E.io3(ph(t,.36,.86)),yS=lerp(lerp(YA,YS,rec)+7*(t>.8?exp(-(t-.8)*7)*sin((t-.8)*26):0),540,E.io3(ph(b,59.12,59.86)));
  const z=1+.045*exp(-t*9)+(.026*(t-1.2)/5.8*E.ioS(ph(t,.9,2.2)))*(1-E.io3(ph(b,59,59.86)));
  g.save();g.translate(960,540);g.scale(z,z);g.translate(-960,-540);
  // e: 0 letter i lives in its lobe, 1 it stands in the title
  const eAt=i=>{const p=(t-.33-.029*i)/.34;if(p<=0)return 0;if(p>=2)return 1;const s=1-exp(-5.2*p)*cos(p*5.4);return p<.12?s*p/.12:s};
  // the end: everything that stands on the string is reeled into it, left to right
  const qx=x=>ph(b,59.02+.15*x/1920,59.46+.15*x/1920),fold=x=>{const q=qx(x);return q<=0?1:max(0,1-pow(q,3.2)+(q<.4?.05*sin(PI*q/.4):0))},thin=x=>1-E.i2(ph(qx(x),.30,1));
  const lift=x=>A1*.80*env(clamp((x-960)/LEN+.5),1),F=(x,y)=>[x,yS+(y-YS)*fold(x)-lift(x)];
  const wordsP=()=>{const P=new Path2D();let n=0;if(b<59.63)WORDS.forEach((w,k)=>{const l=S.lob[k],rf=S.ref[k],cx=960+((k+.5)/4-.5)*LEN,i0=n;n+=w.length;const wd=lerp(l.wd,S.wd,clamp(eAt(i0+(w.length-1)/2))),X0=i=>S.pos[k]+rf[i].xm*S.s,r=group(w,wd,i=>thin(X0(i))),xc=(r.a+r.b)/2,sc=FIT*LEN/4/(r.b-r.a);
   r.forEach((q,i)=>{const ee=eAt(i0+i),lx=x=>cx+(x-xc)*sc,ev=x=>env((lx(x)-960)/LEN+.5,4);
    warpR(P,q.c,(x,py)=>{const f=F(X0(i)+(x-q.xm)*S.s,S.base+py*S.s);return ee==1?f:[lerp(lx(x),f[0],ee),lerp(yS+A4*ev(x)*((py-l.lo)/(l.hi-l.lo)*2-1),f[1],ee)]},lerp(sc,S.s,ee),x=>lerp(A4*ev(x)*2/(l.hi-l.lo),S.s*fold(X0(i)),ee))})});
   // DAI HOC: six more threads fall from above; the lower end lands, the upper end snaps down on the beat
   if(b>53.4&&b<59.63){const d=S.dh,p=i=>ph(b,53.42+.03*i,53.94+.01*i),r=group(SUB,d.wd,i=>E.i4(p(i))*thin(d.x+(d.ref[i]?.xm??0)*d.s));
    r.forEach((q,i)=>{const u=p(i);if(u<=0)return;const xm=d.x+d.ref[i].xm*d.s,drop=(1-E.i2(ph(u,0,.62)))*(d.base+60),wob=b>54?.07*exp(-(b-54)*8)*sin((b-54)*28):0,ys=lerp(15,1,E.i3(ph(u,.30,1)))+wob;
     warpR(P,q.c,(x,y)=>F(xm+(x-q.xm)*d.s,d.base-drop+(y<0?y*ys:y)*d.s),d.s,()=>d.s*fold(xm))})}
   return P};
  const gold=E.ioS(ph(t,.6,1.4))*(1-E.ioS(ph(b,59.3,59.85))),col=css('#fffaf0','#ffd684',gold);
  // light runs along the string once during the hold
  if(t8>0)vib(g,{n:1,A:A1,y:yS,t:t8*BEAT,sh:t8*2.6,hot:.8*exp(-t8*8)+.75*exp(-pow((b-59.58)/.09,2)),col,tone:'246,160,30',haze:.26,glow:1.25,vis:14,words:wordsP});
  else vib(g,{n:4,A:A4,y:yS,t:t*BEAT,sh:t*2.6,hot:exp(-t*14)*.7+.8*exp(-pow((t-.97)/.08,2)),col,front:true,words:wordsP});
  const gl=ph(b,55.6,57.7);if(gl>0&&gl<1){const x=lerp(-420,2340,E.ioS(gl)),q=g.createLinearGradient(x-420,0,x+420,0);q.addColorStop(0,'rgba(255,214,140,0)');q.addColorStop(.5,'rgba(255,246,226,1)');q.addColorStop(1,'rgba(255,214,140,0)');g.strokeStyle=q;for(const[w,a]of[[26,.10],[12,.22],[5.4,.95]]){g.globalAlpha=a;g.lineWidth=w;g.beginPath();g.moveTo(-60,yS);g.lineTo(1980,yS);g.stroke()}g.globalAlpha=1}
  // two discreet serif lines are drawn out from under the string
  const line=(s,x,al,b0)=>{const p=ph(b,b0,b0+.5);if(p<=0||b>59.5)return;const k=E.o4(p)-E.i3(ph(b,59.02,59.42));g.save();g.beginPath();g.rect(0,yS+9,1920,300);g.clip();serif(g,s,x,yS+97-(1-k)*118,46,C.white,{al,w:430});g.restore()};
  line('National Economics University',108,'left',54.72);line('1956 – 2026',1810,'right',55.05);
  g.restore();return 0}}}
