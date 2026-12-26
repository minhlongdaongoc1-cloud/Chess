// Module C, beats 36-60: one crossing -> 300 000 crossings -> the nation -> 70 -> the title.
import {T,C,E,ph,lerp,clamp,spring,kick,BEAT,text,layout,serif,Yarn,rnd} from './engine.js';
import {weaveQuad,rim} from './c_weave.js';
import {HN,HI,HJ,NX,NY,LABELS} from './c_map.js';
import {clothMesh,TY,CLOTH_DECL} from './c_cloth.js';
import {rosette} from './c_rose.js';
import {title,YA} from './c_title.js';
const {exp,log,pow,sin,cos,PI,abs,floor,max,min,sqrt}=Math;
const SF=.95/45,TRI=1/3; // shutter, triplet (beats)
const ss=(a,b,x)=>{const t=clamp((x-a)/(b-a));return t*t*(3-2*t)};
const jit=(s,N)=>[(s+.5)/N-.5,((s*.61803)%1)-.5];
const lens=(e,s,N)=>{const k=(s*(e.perm||1))%N,r=sqrt((k+.5)/N),a=k*2.399963;return[r*cos(a),r*sin(a)]};
const tri=(b,b0)=>{const x=(b-b0)*3+1e-9,k=floor(x);return[k,x-k]};
const surge=(x,k)=>{const i=floor(x),f=x-i;return i+(1-k)*f+k*(1-pow(1-f,3))}; // staircase with a surge on every step

export default async eng=>{
 const wv=new T.Scene(),Q=weaveQuad();wv.add(Q);const U=Q.u;
 const nightLight=e=>{Object.assign(e.light,{bg:C.night,key:1.12,sky:.34,amb:.035,keyC:'#fff0dc',skyC:'#b4ccff'});e.light.dir=[-.55,.62,.60]};
 // ---------------------------------------------------------------- C1  36-40  one crossing
 const D1=450,Z1=2.78;
 const dOf=b=>{if(b>=40)return D1;const p=ph(b,36,38.3),q=p*p/(p+.035)*1.035;return 10*pow(D1/10*.955,1-pow(1-q,3.6))*lerp(1,1/.955,ph(b,36.6,40))}; // 10 px -> 450 px, leaves the hand-off frame gently
 // the golden thread shoots across the frame far in front of the focal plane, then sinks onto the warp: contact exactly at 38. Its end is never in focus
 const tipX=b=>{const x=b-36.68;return -2.6+7.2*(1-exp(-x*3.1))+.35*x};
 const tipZ=b=>2.35*pow(1-ph(b,36.75,37.82),1.6)+.34*(1-pow(ph(b,37.66,38),2.2))*(b<38?1:0)-.06*(b>38?exp(-(b-38)*3)*cos((b-38)*17):0);
 const type1=(g,b,k,hx,hy)=>{ // both captions slide out from behind the vertical thread, clear of the golden one
  const half=b<40?dOf(b)*.5:D1/2*k,say=(L,x,y,b0,b1,side)=>{const a=ph(b,b0,b1);if(a<=0)return;const off=(1-E.o4(a))*620*side;g.save();g.beginPath();side>0?g.rect(0,0,hx-half*.97,1080):g.rect(hx+half*.97,0,1920,1080);g.clip();
   L.forEach((t,i)=>serif(g,t,hx+(x+off-960)*k,hy+(y+i*100-540)*k,88*k,C.white,{w:430}));g.restore()};
  say(['Hai người','gặp nhau'],150,142,36.16,36.68,1);say(['đã là','kinh tế.'],1400,880,38.0,38.45,-1)};
 const s1={b0:36,b1:40,N:b=>b<36.6?16:24,scene:wv,draw(b,e,s,N){const d=dOf(b);U.uRes.value=e.W/1920;U.uJ.value.set(...jit(s,N));
   U.uD_.value=d;U.uFuzz.value=ph(d,90,260);U.uP.value=Z1;U.uSolo.value=1;U.uTri.value=U.uGW.value=1;U.uFront.value=0;U.uHs.value.set(960,540);
   const zoom=ph(d,40,300),[lx,ly]=lens(e,s,N),ap=.105*zoom;U.uLens.value.set(lx*ap,ly*ap,.02,.55);
   const x=tipX(b),z=tipZ(b);U.uRate.value.set(log(dOf(b+SF/N)/d),0,0,0);U.uTip.value.set(b<36.68?-1e5:x,b<36.68?0:z,x-tipX(39.95),1/(1-min(z,3.4)/9));
   const hit=b-38,osc=hit>0?exp(-hit*3.2)*cos(hit*BEAT*2*PI*4.4):0;
   U.uVib.value.set((b<37.4?14/d*exp(-(b-36)*3.4)*sin((b-36)*BEAT*2*PI*11):0)+(hit>0?.055*exp(-hit*3.6)*sin(hit*BEAT*2*PI*5):0),hit>0?.085*(1-exp(-hit*22))*(1+.8*osc):0);
   const f=tri(b,36)[1];
   U.uGlow.value.set(hit>0?(1-exp(-hit*30))*(.34+1.25*exp(-hit*2.4)+.08*exp(-f*3)):0,hit>0?.42+.30*(1-exp(-hit*2.2)):.4,hit>0?5.2*(1-exp(-hit*1.15)):0,hit>0?1.0*exp(-hit*1.7)*(1-exp(-hit*14)):0);
   U.uLit.value.set(lerp(1.15,.92,ph(b,36,37)),lerp(3000,720,E.o3(ph(b,36.05,37.4))),0,0);
   nightLight(e);rim.uRimC.value.set(.30,.46,1.05).multiplyScalar(zoom);Object.assign(e.post,{bloom:.62*ph(b,36,37),th:.98,vg:.12,gr:.026});return 1},
  overlay(b,e){type1(e.g,b,1,960,540)}};
 // ---------------------------------------------------------------- C2  40-44  1 -> 300 000
 const T2=3.62,D2=1920/NX/1.06;
 const zt=b=>{const q=surge((b-40)*3,.42)/3;return q<T2-.16?q:T2-.16+.16*(1-pow(1-clamp((q-T2+.16)/.40),2.5))}; // tiny surge per triplet, lands at 43 2/3
 const d2=b=>D1*exp(-zt(b)/T2*log(D1/D2)),p2=b=>lerp(Z1,1.06,ss(.12,2.35,zt(b)));
 const h2=b=>{const k=ss(.25,T2,zt(b));return[lerp(960,HN[0],k),lerp(540,HN[1],k)]};
 const countAt=b=>{const w=d2(b)*p2(b),h=w*(1080/NY)/(1920/NX),[x,y]=h2(b),c=(o,L,st,home,n)=>min(home,floor(o/st+1e-6))+min(n-1-home,floor((L-o)/st+1e-6))+1;return c(x,1920,w,HI,NX)*c(y,1080,h,HJ,NY)};
 const fmt=n=>String(n).replace(/\B(?=(\d{3})+$)/g,'.');
 const FR=[0,.72,1.25,1.9,3.0,5.0,8.6,15,27,56,170,470];
 const frontAt=b=>{const[i,f]=tri(b,40);return lerp(FR[max(i-1,0)],FR[min(i,11)],1-pow(1-f,3))};
 let hold=40; // the digits never change inside one output frame
 const s2={b0:40,b1:44,N:b=>b<43.7?16:8,scene:wv,draw(b,e,s,N){if(s===0)hold=b;const d=d2(b),[hx,hy]=h2(b);U.uRes.value=e.W/1920;U.uJ.value.set(...jit(s,N));
   U.uD_.value=d;U.uFuzz.value=ph(d,150,300);U.uP.value=p2(b);U.uSolo.value=0;U.uTri.value=ph(d,8,26);U.uGW.value=ph(d,7,24);U.uHs.value.set(hx,hy);U.uFront.value=frontAt(b);
   const zoom=1-ph(b,40,40.7),[lx,ly]=lens(e,s,N),ap=.105*zoom;if(zoom>0)U.uLens.value.set(lx*ap,ly*ap,.02,.55);else U.uLens.value.set(0,0,0,0);
   const h9=h2(b+SF/N);U.uRate.value.set(log(d2(b+SF/N)/d),h9[0]-hx,h9[1]-hy,0);U.uTip.value.set(1e4,0,0,1);U.uVib.value.set(0,.085*zoom);const f=tri(b,40)[1];
   U.uGlow.value.set(.42*exp(-(b-40)*2.2),.72,9,0);
   const quiet=ph(b,43.55,43.72);U.uLit.value.set(lerp(lerp(.92,1.02,ph(b,40,41)),.50,quiet),lerp(720,1500,ph(b,40,42)),120+1250*E.o2(f),.42*(1-f)*(1-quiet));
   nightLight(e);rim.uRimC.value.set(.30,.46,1.05).multiplyScalar(ph(d,5,60));Object.assign(e.post,{bloom:.62,th:.98,vg:.12,gr:.026});return 1},
  overlay(b,e){const g=e.g,k=d2(b)/D1,[hx,hy]=h2(b);if(k>.12){g.globalAlpha=ss(.12,.34,k);type1(g,b,k,hx,hy);g.globalAlpha=1}
   const q=floor(hold*45+1e-6)/45,n=q<40.01?1:countAt(min(q+.01,43.99)),a=E.o4(ph(b,40,40.3));if(a>0)text(g,fmt(n),TY.x,TY.numY,TY.numCap,{fill:C.white,wd:TY.numWd,wg:a,ys:lerp(2.2,1,a)});
   const c=ph(b,40.12,40.5);if(c>0){g.save();g.beginPath();g.rect(0,TY.numY+14,1920,300);g.clip();serif(g,'điểm giao',TY.x+4,TY.ng-(1-E.o4(c))*96,TY.sz,C.white,{w:460});g.restore()}
   const m=d2(b)/D2;LABELS.forEach((l,i)=>{const p=E.o3(ph(b,43.36+.05*i,43.66+.02*i));if(p<=0)return;g.save();g.beginPath();g.rect(hx+(l.x-l.w/2-HN[0])*m,0,l.w*m*p,1080);g.clip();serif(g,l.t,hx+(l.x-HN[0])*m,hy+(l.y-HN[1])*m,l.sz*m,C.white,{w:520,al:'center'});g.restore()})}};
 // ---------------------------------------------------------------- the cloth, the golden threads and the engraved bed share one 3D scene
 const CD=5.4/Math.tan(PI/12),W3=new T.Scene(),CL=clothMesh(),K=CL.u,RO=rosette(K.uBend),R=RO.uni;R.uYs.value=-(YA-540)/100;
 // loose threads that trail behind the frayed end of the sheet
 const NF=260,FG=new Yarn({n:NF,seg:44,ply:0,silk:1,uniforms:Object.fromEntries(['uCalm','uT','uAmp','uRing','uRingA','uFold','uFoldA','uIn','uPull','uBend'].map(k=>[k,K[k]])),decl:CLOTH_DECL,
  path:'vec3 path(float u,vec4 A,vec4 B){return cloth(vec2(A.x+B.x*u*u+B.y*sin(u*6.+A.z)*u,1700.+u*A.y));}',thick:'float thick(float u,vec4 A,vec4 B){return 1.-.7*u*u;}'});
 for(let i=0;i<NF;i++){const x=-300+2520*(i+.5+.8*(rnd(i)-.5))/NF,far=abs(x-960)>520;FG.set(i,[x,far?600+2900*rnd(i+7):500+1100*rnd(i+7),rnd(i+3)*6.28,0],[far?90*(rnd(i+11)-.5):240*(rnd(i+11)-.5),46*(rnd(i+5)-.5),0,0],C.gold,.013+.013*rnd(i+2))}FG.done();
 W3.add(RO.bed,CL,RO.threads,FG.mesh);
 // ---------------------------------------------------------------- C3  44-48  the nation
 const pull=w=>w<=0?0:w<1?26*pow(w,2.5):26+65*(1-exp(-(w-1)*4.5))/4.5+34*pow(w-1,2.2); // units the sheet has been drawn up
 const clothState=b=>{const t=b-44,w=b-48;K.uT.value=t;
  K.uAmp.value=E.ioS(ph(t,.05,1.3))*(1+.15*ph(t,2,3.4)+.7*ss(0,.5,w));K.uRing.value=17*E.o2(ph(t,-.03,.62));K.uRingA.value=t<3?.95*exp(-max(t,0)*2.6):0;
  K.uS1.value=17*E.o2(ph(t,-.03,.5))+.2;K.uLitR.value=19*E.o2(ph(t,-.05,.42));K.uDim.value=.5;
  K.uCell.value=1-ss(.22,.48,w);K.uCalm.value=lerp(.30,1,ss(.05,.40,w));const f=ph(t,1.50,2.40);K.uFold.value=lerp(-500,2500,f);K.uFoldA.value=1.35*ss(0,.12,f)*(1-ss(.50,.70,f));K.uS2.value=(K.uFold.value-60)*.01;
  const q=ss(1.5,2.1,t);K.uSpot.value.set(lerp(1330,900,q),520,lerp(1250,1600,q),.62);
  // the wave: the sheet draws back (47.65), is pulled up along the wall and leans over us; crest at the lens 48.6, frayed end gone by 49.15
  const up=ss(-.02,.58,w),dn=ss(.90,1.40,w);K.uIn.value=1.25*E.io3(ph(w,-.38,-.02))*(1-ss(0,.3,w));
  K.uPull.value=-.6*E.io3(ph(w,-.38,0))*(1-ss(0,.3,w))+pull(w);K.uBend.value.set(w<-.02?99:lerp(lerp(8.6,-4.4,up),12,dn),lerp(6.2,4.6,up),lerp(.25,1.66,up),.10);
  R.uTop.value=-12.2+K.uPull.value};
 const silk=[-.62,.60,.52];
 const vis=(c,r,f)=>{CL.visible=c;RO.threads.visible=RO.bed.visible=r;FG.mesh.visible=f};
 const cam3=t=>{const punch=.024*(1-exp(-t*9))*(1+.9*exp(-t*3)*cos(t*11))+.012*(t>2?exp(-(t-2)*4)*sin((t-2)*9+1.2):0),mv=E.ioS(ph(t,.2,4));return{p:[-.9*mv,-.55*mv,CD*(1-punch-.004*t)],t:[-.07*mv,0,0]}};
 const s3={b0:44,b1:48,N:12,scene:W3,ov:false,draw(b,e){const t=b-44;vis(true,false,false);clothState(b);const c=cam3(t);e.look(c.p,c.t,30);
   Object.assign(e.light,{bg:C.navy,key:0,sky:0,amb:.03,soft:.05,dir:silk});Object.assign(e.post,{bloom:.45,th:1.0,vg:.20,gr:.022});return 1}};
 // ---------------------------------------------------------------- C4  48-52  seventy
 const PET=2*PI/70,HIT=[2+TRI,2+2*TRI,3,3+TRI],DIR=[0,1,-1,2,1,-1];
 const s4={b0:48,b1:52,N:b=>b>48.22&&b<49.12?30:b>51.6?20:14,scene:W3,draw(b,e){const t=b-48,cv=t<1.25;clothState(b);vis(cv,t>.5,t>.4&&t<1.8);
   R.uCv.value=E.ioS(ph(t,1.02,1.5));R.uStr.value=lerp(4,1,ss(1.05,1.35,t));R.uWind.value=t<2?pow(ph(t,1.08,2),1.25):1;
   R.uBloom.value=t<2?0:spring(t-2,13,6);
   const spun=HIT.reduce((s,h)=>s+(t>h?E.back(clamp((t-h)/.26),2.2):0),0);for(let g=0;g<6;g++)R.uSpin.value[g]=PET*DIR[g]*spun;
   const last=[2,...HIT].filter(h=>t>=h).pop();R.uDrum.value=last?.16*(last==2?1.6:1):0;R.uDrumT.value=last?t-last:9;
   const u=ph(t,3+2*TRI,4);R.uKap.value=u>0?min(.9985,max(0,1-1.05*pow(u,1.9))):1;if(u>0)R.uBloom.value*=1-E.i2(ph(t,3.68,3.96));
   RO.bed.material.uniforms.uBedA.value=E.o2(ph(t,1.96,2.4))*(1-ph(t,3.62,3.9));RO.bed.position.z=lerp(-3,-.20,E.ioS(ph(t,1,1.95)));
   const k=ss(.2,1.6,t),c=cam3(4),B=ss(.02,.58,t)*(1-ss(.80,1.5,t));
   e.look([lerp(c.p[0],0,k),lerp(c.p[1],0,k)-1.7*B,lerp(c.p[2],CD,k)-1.8*B+(t>2?-.35*exp(-(t-2)*7)-.10*(t-2):0)],[lerp(c.t[0],0,k),3.2*B,0],30,{roll:.05*B});
   const l=ss(1.0,1.5,t);Object.assign(e.light,{bg:C.navy,key:t>.5?lerp(2.6,1.75,ss(1.2,1.9,t)):0,sky:0,amb:.16,soft:.05,keyC:'#fff0d8',skyC:'#a9c4ff',F:{x:0,y:0,z:0,r:6.2,d:20},dir:silk.map((v,i)=>lerp(v,[-.6,.62,.62][i],l))});
   Object.assign(e.post,{bloom:lerp(.45,.5,l),th:lerp(1,.9,l),vg:lerp(.20,.28,l),gr:.022});return 1},
  overlay(b,e){const g=e.g,t=b-48;if(t<1.78)return;const a=E.i3(ph(t,1.80,2)),hit=t>2?exp(-(t-2)*9)*cos((t-2)*22):0,p=1+.05*hit+.022*kick(t,HIT,8),u=ph(t,3+2*TRI,4),sq=1-E.i3(ph(t,3.68,3.97)),y0=(YA-540)*E.i2(u);
   g.save();g.translate(960,540+y0);g.scale(p*(1+.8*(1-sq)),p*max(sq,.002));const L=layout('70',186,{wd:.32,wg:1});
   text(g,'70',-L.W/2,26,186,{wd:.32,wg:a,ys:lerp(3.4,1,a),alpha:()=>clamp(a*6),fill:C.white});
   const pop=(s,y,sz,w,b0)=>{g.save();g.beginPath();g.rect(-220,y-sz*.95,440,sz*1.25);g.clip();serif(g,s,0,y+(1-E.o4(ph(t,b0,b0+.24)))*sz*1.3,sz,C.white,{al:'center',w});g.restore()};
   pop('năm',98,76,440,1.95);pop('1956 – 2026',148,42,450,2.0);g.restore()}};
 return [s1,s2,s3,s4,title()];
};
