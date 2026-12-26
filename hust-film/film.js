import {T,Engine,Inst,C,BEAT,lin,clamp,ph,lerp,E,spring,kick,rnd,mat,text,trace,mono,solid,gw,loadGlyphs,G} from './engine.js';
import {draw as CELL} from './cells.js';
const {sin,cos,PI,abs,floor,max,min,exp,sqrt,hypot}=Math,TAU=2*PI;
const Q=new URLSearchParams(location.search),W=+(Q.get('w')||1920),H=W*9/16;
await loadGlyphs();await document.fonts.load('500 20px Mono','ĐạiABC');await document.fonts.ready;
const env=await(await fetch('env.json')).json();const A=(k,b)=>{const f=clamp(b*25,0,2399);return env[k][floor(f)]};
const eng=new Engine(W,H);const V=(x,y,z)=>new T.Vector3(x,y,z);
const box=new T.BoxGeometry(1,1,1),sph=new T.SphereGeometry(1,48,32),sphL=new T.SphereGeometry(1,20,14),cyl=new T.CylinderGeometry(1,1,1,20),plane=new T.PlaneGeometry(1,1);
const mk=(g,m)=>{const x=new T.Mesh(g,m);x.frustumCulled=false;return x};
const floorOf=(col,y=0,s=400)=>{const f=mk(plane,mat(col));f.rotation.x=-PI/2;f.scale.setScalar(s);f.position.y=y;return f};
const mix=(a,b,t)=>lin(a).lerp(lin(b),t);
const fill=(g,c)=>{g.fillStyle=c;g.fillRect(0,0,1920,1080)};
const RB=.45; // the ball

// ============ 1. NAY - the ball stamps 1 9 5 6
const S1=(()=>{const scene=new T.Scene(),SP=3.75,HH=4,hit=[1,3,5,6],gG=6.4; // gG: arc height of a 2-beat bounce *? h=gG*(D/2)^2/2
 const fl=floorOf(C.paper);scene.add(fl);const dm=mat(C.ink,{gloss:.25});const D=[...'1956'].map((c,i)=>{const s=solid(c,HH,1.5,dm,.5);const g=new T.Group();s.position.z=-.75;g.add(s);g.position.x=i*SP;scene.add(g);return g});
 const ball=mk(sph,mat(C.red,{gloss:1}));scene.add(ball);const tr=new Inst(sphL,mat(C.red),160);scene.add(tr.m);
 const g2=6.4;const sc=(i,b)=>{const h=hit[i],t=b-h,r=spring(b-(h-.8),11,6.5);if(t<0)return max(r,.0001);if(i<3)return 1-.3*exp(-3.4*t)*sin(9*t);return t<.5?1-.52*sin(PI*min(1,t/.5)**.8):1+.16*exp(-4*(t-.5))*sin(12*(t-.5))};
 const pos=b=>{let x,y;if(b<1){const t=b;x=-SP/2+ (b)*SP/2;y=HH+g2*(1-t*t)*.5}else if(b<6){const i=b<3?0:b<5?1:2,a=hit[i],z=hit[i+1],t=b-a,d=z-a;x=(i+t/d)*SP;y=HH+g2*.5*t*(d-t)}else if(b<6.5){x=3*SP;y=HH*sc(3,b)}else{const t=b-6.5;x=3*SP;y=HH+26*t+3*t*t}return[x,y+RB]};
 return{scene,pos,draw(b,e){const L=e.light,p=pos(b),k=kick(b,hit,5);D.forEach((g,i)=>{const s=sc(i,b);g.scale.set(1+(1-s)*.35,s,1+(1-s)*.35);g.visible=s>.002});
  const q=pos(b-.02),vy=(p[1]-q[1])/.02,st=clamp(abs(vy)*.013,0,.3),sq=.38*kick(b,[1,3,5],14);ball.position.set(p[0],p[1]-sq*RB*.7,0);ball.scale.set(RB*(1-st*.4+sq*.5),RB*(1+st-sq),RB*(1-st*.4+sq*.5));
  let n=0;for(let i=0;i<150;i++){const bb=i/12;if(bb<b-.09&&bb<6.05){const z=pos(bb);tr.set(n++,z[0],z[1],-0,.055*spring(b-bb-.09,14,7))}}tr.done(n);
  const up=E.io3(ph(b,6.45,8)),w=E.io3(ph(b,4.6,6.1));let cx=lerp(-1.2,1.5*SP,E.ioS(ph(b,.2,6)))*1,dist=lerp(19,25,w);cx=lerp(lerp(p[0]*.72+.2,p[0]*.55+1.9,ph(b,0,4)),1.5*SP,w);let ty=lerp(3.9,3.5,w);
  const f=E.i2(ph(b,6.5,6.9));cx=lerp(cx,p[0],up);ty=lerp(ty,p[1],f);const cy=lerp(4.6,3.4,w);
  const sh=k*.09;e.look([cx-lerp(3.2,0,w)*(1-up)+sin(b*90)*sh,lerp(cy,p[1]-1.2,f)+cos(b*77)*sh,lerp(dist,14,up)],[cx,ty,0],28,0,0,(1-w)*-.025*sin(b*1.1));
  const n8=E.ioS(ph(b,6.7,7.9));L.bg=mix(C.paper,C.ink,n8);L.fa=lerp(26,16,n8);L.fb=70;L.dir=[-.75,1,.75];L.soft=.1;L.key=.92;L.F={x:cx,y:3,z:0,r:14,d:40};e.post.vg=.16;fl.visible=b<7.4;D.forEach(d=>d.visible=d.visible&&b<7.5);tr.m.visible=b<7.5;return 1},
 overlay(b,e){const g=e.g,a=E.o4(ph(b,5.4,6))*(1-ph(b,6.5,6.8));if(a>0){g.globalAlpha=a;const y=e.proj(1.5*SP,0,1)[1]+74;mono(g,'NGHỊ ĐỊNH 147/NĐ',e.proj(-SP*.42,0,.8)[0],y,22,C.ink);mono(g,'06.03.1956',e.proj(3.42*SP,0,.8)[0],y,22,C.ink,'right');g.globalAlpha=1}
  hit.slice(0,3).forEach((h,i)=>{const m=h+(i<2?1:.5),t=ph(b,m-.12,m+.2)*(1-ph(b,m+.55,m+.9));if(t>0&&i<2){const p=pos(m),q=e.proj(p[0],p[1]+.1,0);g.globalAlpha=t;g.strokeStyle=C.ink;g.lineWidth=1.5;g.beginPath();g.moveTo(q[0]-46*t,q[1]-46);g.lineTo(q[0]+46*t,q[1]-46);g.stroke();mono(g,['v = 0','y″ = −g'][i],q[0],q[1]-62,20,C.ink,'center');g.globalAlpha=1}})}}})();

// ============ the gate: true proportions 8 m x 12.5 m, U-channel vault with coffers and round lamps
const AH=12.5,AW=4,arch=u=>{const x=-AW+2*AW*u;return[x,AH*(1-(x/AW)**2)]},anor=u=>{const x=-AW+2*AW*u,s=-2*AH*x/(AW*AW),l=hypot(1,s);return[-s/l,1/l]}; // outward normal
const arcU=(()=>{const N=2000,c=[0];for(let i=1;i<=N;i++){const a=arch((i-1)/N),b=arch(i/N);c.push(c[i-1]+hypot(b[0]-a[0],b[1]-a[1]))}return s=>{const t=s*c[N];let lo=0,hi=N;while(hi-lo>1){const m=(lo+hi)>>1;c[m]<=t?lo=m:hi=m}return(lo+(t-c[lo])/(c[hi]-c[lo]))/N}})();
const NS=26,DP=1.5;
function makeGate(){const gr=new T.Group(),seg=[],white=mat('#F4EFE6',{side:T.DoubleSide}),lampM=()=>mat('#FFE2B0',{emi:1});
 const prof=(t)=>[[0,-DP],[0,DP],[-.62*t,DP],[-.62*t,DP-.34],[-.2*t,DP-.34],[-.2*t,-DP+.34],[-.62*t,-DP+.34],[-.62*t,-DP]];
 for(let i=0;i<NS;i++){const pos=[],K=5,ring=j=>{const u=arcU((i+j/K)/NS),p=arch(u),n=anor(u),t=1+.55*(1-p[1]/AH);return prof(t).map(([a,z])=>[p[0]+n[0]*a,p[1]+n[1]*a,z])};const tri=(a,b,c)=>pos.push(...a,...b,...c);
  for(let j=0;j<K;j++){const a=ring(j),b=ring(j+1);for(let k=0;k<8;k++){const m=(k+1)%8;tri(a[k],b[k],b[m]);tri(a[k],b[m],a[m])}}
  for(const j of[0,K]){const r=ring(j);for(const[a,b,c,d]of[[0,1,4,5],[1,2,3,4],[0,5,6,7]]){tri(r[a],r[b],r[c]);tri(r[a],r[c],r[d])}}
  const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(pos,3));g.computeVertexNormals();const o=new T.Group();o.add(mk(g,white));
  const u0=arcU((i+.03)/NS),p0=arch(u0),n0=anor(u0),rib=mk(box,white);rib.position.set(p0[0]-n0[0]*.38,p0[1]-n0[1]*.38,0);rib.rotation.z=Math.atan2(n0[1],n0[0])-PI/2;rib.scale.set(.14,.4,2*DP-.6);o.add(rib);
  const u=arcU((i+.5)/NS),p=arch(u),n=anor(u),t=1+.55*(1-p[1]/AH);const lm=mk(cyl,lampM());lm.position.set(p[0]-n[0]*(.2*t+.05),p[1]-n[1]*(.2*t+.05),0);lm.rotation.z=Math.atan2(n[1],n[0])-PI/2;lm.scale.set(.3,.07,.3);o.add(lm);o.userData={n,p,lm};seg.push(o);gr.add(o)}
 return{gr,seg}}

// ============ 2. CONG PARABOL
const S2=(()=>{const scene=new T.Scene(),{gr,seg}=makeGate();scene.add(gr);const fl=floorOf('#1a181d');scene.add(fl);const ball=mk(sph,mat(C.red,{gloss:1}));scene.add(ball);const N=240,ln=new Inst(box,mat(lin(C.red).multiplyScalar(1.9),{emi:1}),N);scene.add(ln.m);
 const ord=i=>i<NS/2?i:NS-1-i;const segT=i=>12.35+ord(i)*(1.95/(NS/2-1)); // both feet race to the crown
 const camAt=b=>{const s=S1.pos(8),o=[0,-1.2,14],p=arch(clamp((b-8)/4)),t=E.io3(ph(b,8.1,10.6)),orb=E.ioS(ph(b,10,14.2)),dive=E.io3(ph(b,14.25,15.9)),tq=E.io3(ph(b,13.6,14.8));
   let P=[lerp(p[0],lerp(-5,9.5,orb),t),lerp(p[1]+RB-1.2,lerp(5.2,3.2,orb),t),lerp(14,lerp(32,27,orb),t)],K=[lerp(p[0],0,t),lerp(p[1]+RB,5.9,t),0];
   P=[lerp(P[0],0,tq),lerp(P[1],1.9,tq),lerp(lerp(P[2],24,tq),-7,dive)];const up=sin(PI*clamp(ph(b,14.3,15.35)))**1.2;K=[lerp(K[0],0,tq),lerp(K[1],6,tq)+up*3.2,lerp(K[2],P[2]-22,tq)];return[P,K]};
 return{scene,draw(b,e){const L=e.light,u=clamp((b-8)/4),[P,K]=camAt(b);
  let n=0;const fade=1;for(let i=0;i<N;i++){const a=i/N,c=(i+1)/N;if(a<u){const p=arch(a),q=arch(min(c,u));const w=.055*(b<12.3?1:1);ln.rod(n++,V(p[0]+anor(a)[0]*.08,p[1]+anor(a)[1]*.08,DP*ph(b,12.2,13)),V(q[0]+anor(a)[0]*.08,q[1]+anor(a)[1]*.08,DP*ph(b,12.2,13)),w*(1-ph(b,14,14.8))+.0001)}}ln.done(n);
  seg.forEach((o,i)=>{const t=segT(i),k=spring(b-t,10,6),d=o.userData;o.visible=b>t;o.scale.set(1,1,max(.001,k));o.position.set(d.n[0]*3.2*(1-E.o4(ph(b,t,t+.45))),d.n[1]*3.2*(1-E.o4(ph(b,t,t+.45))),0);const lt=E.o3(ph(b,13.6+ord(i)*.06,13.75+ord(i)*.06)),fl2=exp(-max(0,b-13.6-ord(i)*.06)*4);d.lm.material.uniforms.uCol.value.set('#FFD9A0').multiplyScalar(.12+lt*(1.1+2.5*fl2));});
  let bp;if(b<12){const p=arch(u);bp=[p[0]+anor(u)[0]*0,p[1]+RB,0]}else if(b<14){const t=(b-12)/2;bp=[lerp(AW,0,t),RB+4*4.2*t*(1-t),lerp(0,-9,t)]}else{const t=E.i4(ph(b,14,15.5)),h=ph(b,14,15.5);const dz=-26*exp(-3.85*ph(b,14.5,15.47));bp=[lerp(0,P[0],t),lerp(RB,P[1]+(K[1]-P[1])*(-dz/22),E.i2(h))+2.2*4*h*(1-h)*(1-t),lerp(-9,P[2]+dz,E.i2(ph(b,14.2,15.2)))]}
  ball.material.uniforms.uEmi.value=.8*ph(b,14.4,15.1);const sq=.35*kick(b,[12,14],12);ball.position.set(bp[0],bp[1]-sq*RB,bp[2]);ball.scale.set(RB*(1+sq*.5),RB*(1-sq),RB*(1+sq*.5));
  const k=kick(b,[12],4)*.35;e.look([P[0]+sin(b*80)*k*.5,P[1]+cos(b*71)*k,P[2]],K,lerp(28,lerp(30,58,E.i2(ph(b,14.3,15.9))),ph(b,8.2,10.5)),.1*E.io3(ph(b,11.4,12.8))*(1-E.io3(ph(b,13.7,14.7))));
  L.bg=C.ink;L.fa=26;L.fb=95;L.dir=[-.9,.75,.62];L.key=1.15;L.sky=.34;L.amb=.05;L.skyC='#cfd8ff';L.F={x:0,y:5,z:-1,r:13,d:40};e.post.bloom=.5;e.post.vg=.35;fl.visible=b>8.3;
  if(b>15.5){return 1}return 1},
 overlay(b,e){const g=e.g,P=C.paper,o=(1-ph(b,14.3,14.7));if(b>15.48){fill(g,C.red)}
  if(b>10.6&&o>0){g.lineWidth=1.6;g.strokeStyle=P;const t=E.o5(ph(b,12,12.8)),t2=E.o5(ph(b,12.5,13.3));g.globalAlpha=o;
   const a=e.proj(-4,0,DP+.9),c=e.proj(4,0,DP+.9);if(t>0){const m=[lerp(a[0],c[0],.5),lerp(a[1],c[1],.5)];g.beginPath();g.moveTo(lerp(m[0],a[0],t),lerp(m[1],a[1],t));g.lineTo(lerp(m[0],c[0],t),lerp(m[1],c[1],t));for(const z of[a,c]){g.moveTo(z[0],z[1]-9*t);g.lineTo(z[0],z[1]+9*t)}g.stroke();mono(g,(8*t).toFixed(0)+' m',m[0],m[1]+36,24,P,'center')}
   const q=e.proj(5.6,0,0),r=e.proj(5.6,12.5,0);if(t2>0){g.globalAlpha=o;g.beginPath();g.moveTo(q[0],q[1]);g.lineTo(lerp(q[0],r[0],t2),lerp(q[1],r[1],t2));g.moveTo(q[0]-9,q[1]);g.lineTo(q[0]+9,q[1]);g.moveTo(lerp(q[0],r[0],t2)-9,lerp(q[1],r[1],t2));g.lineTo(lerp(q[0],r[0],t2)+9,lerp(q[1],r[1],t2));g.stroke();mono(g,(12.5*t2).toFixed(1).replace('.',',')+' m',(q[0]+r[0])/2+22,(q[1]+r[1])/2,24,P)}
   const s='y = 12,5 − 0,78x²',k=floor(ph(b,10.7,11.7)*s.length);g.globalAlpha=(1-ph(b,12,12.3));mono(g,s.slice(0,k),1290,360,30,P);g.globalAlpha=1;
   if(b>12.5){const f=E.o5(ph(b,12.5,13.4));g.save();g.beginPath();g.rect(60,320,760,350);g.clip();g.globalAlpha=o;text(g,'CỔNG',96,520+190*(1-f),92,{fill:P,wd:lerp(0,.9,f)});text(g,'PARABOL',96,648+190*(1-E.o5(ph(b,12.75,13.6))),92,{fill:P,wd:lerp(0,.3,E.o5(ph(b,12.75,13.6)))});g.restore();g.globalAlpha=o*ph(b,13.1,13.4);mono(g,'KHÁNH THÀNH 1965',98,712,22,P);g.globalAlpha=1}}}}})();

// ============ 3. BACH KHOA - accordion of black widths, hard on the grid
const S3=(()=>{const gz=(g,str,y,h,wts,col,skewY=0)=>{const n=str.length,wd=wts.map(w=>w),raw=[...str].map((c,i)=>gw(c,wd[i])),mg=26,tot=raw.reduce((a,b)=>a+b),sx=(1920-2*mg)/tot;let x=mg;const X=[];g.fillStyle=col;[...str].forEach((c,i)=>{g.beginPath();trace(g,c,x,y,sx,h/686,wd[i]);g.fill();X.push([x,raw[i]*sx]);x+=raw[i]*sx});return X};
 const foc=(b,seq,i,ch)=>{const lo=ch=='H'?.02:-.32;let w=lo;for(let k=0;k<seq.length;k++){const[t,j]=seq[k],nx=seq[k+1]?.[0]??1e9;if(j===i||j===-1){const a=spring(b-t,10,7.5),z=E.io3(ph(b,nx-.02,nx+.22));w=max(w,lerp(lo,j===-1?.5:1.25,a*(1-z)))}}return w};
 return{draw(b,e){const g=e.g,hit=b>=18&&b<20;let bg=C.red,fg=C.paper;if(b>=18&&b<19.0){bg=C.ink;fg=C.red}else if(b>=19&&b<20){bg=C.paper;fg=C.ink}
  if(b<20)fill(g,bg);const sh=kick(b,[16,18],6)*14;g.save();g.translate(sin(b*95)*sh,cos(b*83)*sh);
  const s1=[[16,0],[17,1],[18,2],[19,3]],s2=[[20,0],[20.75,1],[21.5,2],[22,3]];
  const wv=(b,i,o)=>.42+.75*sin((b*.5-i*.16-o)*TAU);
  const m=E.io3(ph(b,22.2,22.6));
  if(b<20.0){const pop=lerp(1.25,1,E.oX(ph(b,16,16.7)));g.translate(960,540);g.scale(pop,pop);g.translate(-960,-540);gz(g,'BÁCH',1000,745,[0,1,2,3].map(i=>foc(b,s1,i,'BÁCH'[i])),fg)}
  else{const z=E.i3(ph(b,22.95,24)),s=exp(z*3.9);const push=E.oX(ph(b,20,20.55)),half=E.io5(ph(b,22,22.55));const Y=lerp(1080*(1-push),540,half);
   const w2=[0,1,2,3].map(i=>lerp(foc(b,s2,i,'KHOA'[i]),wv(b,i,.1),m)),w1=[0,1,2,3].map(i=>lerp(foc(20,s1,i,'BÁCH'[i]),wv(b,i,0),m));
   const wo=E.io3(ph(b,22.9,23.35));w2[2]=lerp(w2[2],1,wo);
   // O centre for the dive
   const raw=[...'KHOA'].map((c,i)=>gw(c,w2[i])),tot=raw.reduce((a,b)=>a+b),sx=1868/tot,ox=26+(raw[0]+raw[1]+raw[2]/2)*sx,hR=lerp(745,408,half),oy=Y+lerp(1000,474,half)-hR/2;
   g.translate(lerp(0,960-ox,min(1,z*3)),lerp(0,540-oy,min(1,z*3)));g.translate(ox,oy);g.scale(s,s);g.translate(-ox,-oy);
   g.fillStyle=C.red;g.fillRect(-4000,-4000,9920,Y+4000);const h1=lerp(745,344,half);if(Y>10){g.save();g.beginPath();g.rect(-4000,-4000,9920,Y+4000);g.clip();gz(g,'BÁCH',lerp(1000-1080*push*1.0,512,half),h1,w1,C.paper);g.restore()}
   g.fillStyle=C.ink;g.fillRect(-4000,Y,9920,9000);gz(g,'KHOA',Y+lerp(1000,474,half),hR,w2,C.red);}
  g.restore();e.post.vg=.08;e.post.gr=.022;return 0}}})();

// ============ 4. BACH = 100 machines
const S4=(()=>{const pal=[[C.ink,C.paper,C.red],[C.paper,C.ink,C.red],[C.red,C.paper,C.ink],[C.ink,C.gold,C.paper],[C.paper,C.red,C.ink]];
 const F=[4,4],F2=[6,4];const cells=[];for(let j=0;j<10;j++)for(let i=0;i<10;i++){const n=j*10+i;cells.push({i,j,k:(n*7+j*3)%20,p:pal[(i*2+j*3+floor(rnd(n)*2))%5],o:rnd(n+5)*4})}
 const f=cells[F[1]*10+F[0]];f.p=pal[0];f.k=18;f.o=0; // O of KHOA opens on ink: the parabola cell
 const f2=cells[F2[1]*10+F2[0]];f2.k=-1;f2.p=pal[1];
 const pat=s=>s.split('/').map(r=>[...r].map(c=>c=='#'));
 const P100=pat('........../........../.#.###.###/##.#.#.#.#/.#.#.#.#.#/.#.#.#.#.#/.#.#.#.#.#/.#.###.###/........../..........'),P177=pat('........../........../.#.###.###/##...#...#/.#...#...#/.#..#...#./.#..#...#./.#..#...#./........../..........');
 return{draw(b,e){const g=e.g;let z=1,cx=F[0]*192+96,cy=F[1]*108+54;const stp=[[25,.5],[26,.25],[27,.1]];let lz=0;for(const[t,v]of stp){const p=stp[stp.indexOf(stp.find(q=>q[0]==t))-1]?.[1]??1;if(b>t-.12)lz+=(Math.log(v)-Math.log(p))*E.io5(ph(b,t-.12,t+.42))}z=exp(lz);
  let fx=lerp(960,cx,clamp((z-.1)/.35)),fy=lerp(540,cy,clamp((z-.1)/.35));if(z>.45){fx=cx;fy=cy}
  const zi=E.io5(ph(b,30.3,32));if(zi>0){const c2=[F2[0]*192+96,F2[1]*108+54];z=exp(lerp(Math.log(.1),0,zi));const w=(1/z-1)/9;fx=lerp(c2[0],960,w);fy=lerp(c2[1],540,w)}
  const S=z*10;fill(g,C.ink);g.save();g.translate(960,540);g.scale(S,S);g.translate(-fx,-fy);const hw=960/S+100,hh=540/S+60;
  for(const c of cells){const x=c.i*192,y=c.j*108;if(abs(x+96-fx)>hw+96||abs(y+54-fy)>hh+54)continue;let[bg,fg,ac]=c.p;const d=(c.i+c.j)*.022;let on=null;if(b>28+d)on=P100;if(b>29.0+d&&b>29)on=P177;let nt=E.io3(ph(b,30.2+d,30.5+d));let lit=0,dim=0;if(on){const t=on==P100?28:29,q=E.o3(ph(b,t+d,t+d+.12))*(1-nt);if(on[c.j][c.i])lit=q;else dim=q}
   g.save();g.beginPath();g.rect(x,y,192.4,108.4);g.clip();g.fillStyle=bg;g.fillRect(x,y,192.6,108.6);g.translate(x,y);g.lineWidth=2.2;g.lineJoin='round';
   if(c.k>=0){const pu=1+.0*sin(b);CELL[c.k](g,b+c.o,fg,ac)}else{g.fillStyle=C.red;g.beginPath();g.arc(96,54,9.2,0,TAU);g.fill()}
   g.globalAlpha=1;if(dim>0){g.globalAlpha=dim*.9;g.fillStyle=C.ink;g.fillRect(0,0,193,109)}if(lit>0){g.globalAlpha=lit*.86;g.fillStyle=on==P100?C.paper:C.red;const s=lit;g.fillRect(96-96.3*s,54-54.3*s,192.6*s,108.6*s)}g.restore()}
  g.restore();
  // captions
  const o1=E.o4(ph(b,28.15,28.5))*(1-ph(b,28.9,29)),o2=E.o4(ph(b,29.15,29.5))*(1-ph(b,30.2,30.4));
  if(o1>0){g.globalAlpha=o1;mono(g,'BÁCH = MỘT TRĂM',192,972,30,C.paper)}if(o2>0){g.globalAlpha=o2;mono(g,'177 CHƯƠNG TRÌNH ĐÀO TẠO',192,972,30,C.paper)}g.globalAlpha=1;
  e.post.vg=.1;return 0}}})();

// ============ 5. SIX SCHOOLS - the ball never moves, the world is recast around it (3+3+3+3+2+2)
const S5=(()=>{const mkS=()=>{const s=new T.Scene();const b=mk(sph,mat(C.red,{gloss:1}));b.scale.setScalar(RB*2);s.add(b);s.ball=b;return s};const R=RB*2;
 const gearGeo=(r,n,h,d,hole)=>{let s;const m=[];for(let i=0;i<n;i++)for(const[k,q]of[[0,1],[.2,1+h],[.48,1+h],[.68,1]]){const t=(i+k-.34)/n*TAU;m.push(new T.Vector2(cos(t)*r*q,sin(t)*r*q))}s=new T.Shape(m);const ho=new T.Path();ho.absarc(0,0,hole,0,TAU,true);s.holes.push(ho);const g=new T.ExtrudeGeometry(s,{depth:d,bevelEnabled:true,bevelThickness:.05,bevelSize:.05,bevelSegments:1,curveSegments:40});g.translate(0,0,-d/2);return g};
 const W1=(()=>{const s=mkS(),dark=mat(C.ink,{gloss:.55}),pa=mat('#CFC6B4',{gloss:.4});const sun=mk(gearGeo(1.75,18,.13,.8,R+.12),dark);s.add(sun);const pl=[0,1,2,3].map(i=>{const g=mk(gearGeo(1.35,14,.165,.8,.55),i%2?dark:pa);s.add(g);return g});
   const ro=new T.Shape();ro.absarc(0,0,5.8,0,TAU,false);const hp=[];const n=48,r=4.68;for(let i=0;i<n;i++)for(const[k,q]of[[0,1],[.2,.955],[.48,.955],[.68,1]]){const t=-(i+k-.34)/n*TAU;hp.push(new T.Vector2(cos(t)*r*q,sin(t)*r*q))}ro.holes.push(new T.Path(hp));const rg=new T.ExtrudeGeometry(ro,{depth:.8,bevelEnabled:false,curveSegments:60});rg.translate(0,0,-.4);const ring=mk(rg,mat(C.red,{gloss:.3}));s.add(ring);const back=mk(plane,mat(C.paper));back.scale.setScalar(120);back.position.z=-1.6;s.add(back);
   return{s,bg:C.paper,fg:C.ink,name:['CƠ','KHÍ'],up(b,t,e){const w=t*.55+.5*spring(t%1,9,6)+.5*floor(t),i=spring(t,9,5);sun.rotation.z=w;sun.scale.setScalar(max(i,.001));pl.forEach((g,k)=>{const a=k*PI/2+w*.27,q=spring(t-.08*k,9,5);g.position.set(cos(a)*3.17*q,sin(a)*3.17*q,0);g.rotation.z=-w*18/14+a*(1+18/14)+PI/14;g.scale.setScalar(max(q,.001))});const q=spring(t-.25,8,5);ring.scale.setScalar(lerp(2.2,1,q));ring.rotation.z=-w*.2;const a=lerp(.75,.15,E.o3(ph(t,0,3)));e.look([sin(a)*17,lerp(-9,-5,ph(t,0,3)),cos(a)*17],[0,0,0],34);const L=e.light;L.dir=[-.35,.55,1.2];L.key=1.02;L.F={x:0,y:0,z:0,r:17,d:40}}}})();
 const W2=(()=>{const s=mkS(),N=620,pan=new Inst(box,mat('#E9E3D6',{side:T.DoubleSide}),N),ray=new Inst(cyl,mat(lin(C.gold).multiplyScalar(2.2),{emi:1}),140),ringM=[...Array(5)].map(()=>{const m=mk(new T.TorusGeometry(1,.012,8,120),mat(C.paper,{emi:1}));s.add(m);return m});s.add(pan.m,ray.m);const fo=3.2; // focus at ball, z=-fo vertex, z = r²/(4f)-f
   const P=[];for(let k=0;k<N;k++){const r=sqrt((k+.5)/N)*6.5,a=k*2.39996;P.push([r,a])}
   return{s,bg:C.ink,fg:C.paper,name:['ĐIỆN –','ĐIỆN TỬ'],sz:122,up(b,t,e){const rot=t*.12;P.forEach(([r,a],k)=>{const q=spring(t-r*.05,10,6),z=r*r/(4*fo)-fo,sl=Math.atan(r/(2*fo));const w=.21+.1*sin(r*2.2-t*TAU*1);dummyQ(pan,k,cos(a+rot)*r,sin(a+rot)*r,z-6*(1-q),a+rot,sl,w*1.35*q)});pan.done();
    let n=0;for(let k=0;k<34;k++){const r=1.3+5.6*sqrt(rnd(k)),a=rnd(k+99)*TAU,z=r*r/(4*fo)-fo,u=((t*.75+rnd(k+7))%1)*1.35,X=cos(a)*r,Y=sin(a)*r;const L1=16-z,L2=hypot(r,z),d=u*(L1+L2),se=(d0,d1)=>{const p=d=>d<L1?V(X,Y,16-d):V(X,Y,z).multiplyScalar(1-min(1,(d-L1)/L2));ray.rod(n++,p(d0),p(d1),.022)};const d1=min(d,L1+L2),d0=max(0,d-3.4);if(d1>d0){if(d0<L1&&d1>L1){se(d0,L1);se(L1,d1)}else se(d0,d1)}}ray.done(n);
    ringM.forEach((m,k)=>{const u=((t+k/5*1)%1);m.scale.setScalar(R+u*6);m.material.uniforms.uCol.value.set(C.red).multiplyScalar((1-u)**2*3)});
    const a=lerp(-.95,-.45,E.o3(ph(t,0,3)));e.look([sin(a)*19,4,cos(a)*19],[0,0,0],34);const L=e.light;L.dir=[-.4,.7,1];L.key=1.0;L.sky=.25;L.amb=.04;e.post.bloom=.7}}})();
 const W3=(()=>{const s=mkS(),NX=46,NZ=46,bars=new Inst(box,mat('#ffffff'),NX*NZ,true);s.add(bars.m);const hf=(x,z)=>.034*(x*x+z*z)+1.25*sin(x*.85+.6)*cos(z*.7)+.3*sin(x*1.9)*sin(z*1.6);const c0=lin('#F6F0E4'),c1=lin('#B4AA98'),tmp=new T.Color(),red=lin(C.red);
   const path=[[-7.5,5.5]];{let[x,z]=path[0],vx=0,vz=0;for(let i=0;i<300;i++){const h=.02,gx=(hf(x+h,z)-hf(x-h,z))/(2*h),gz=(hf(x,z+h)-hf(x,z-h))/(2*h);vx=vx*.86-gx*.02;vz=vz*.86-gz*.02;x+=vx;z+=vz;path.push([x,z])}}
   const at=t=>{const u=clamp(t/2.6)*299,i=min(298,floor(u)),f=u-i;return[lerp(path[i][0],path[i+1][0],f),lerp(path[i][1],path[i+1][1],f)]};
   return{s,bg:C.paper,fg:C.ink,name:['CÔNG NGHỆ','THÔNG TIN &','TRUYỀN THÔNG'],sz:62,up(b,t,e){const te=E.io3(ph(t,.1,2.9))*2.6,[ox,oz]=at(te),y0=hf(ox,oz);let k=0;const cs=.31;const sx=Math.round(ox/cs)*cs,sz=Math.round(oz/cs)*cs;for(let i=0;i<NX;i++)for(let j=0;j<NZ;j++){const x=(i-NX/2)*cs+sx,z=(j-NZ/2)*cs+sz,d=hypot(x-ox,z-oz),q=spring(t-d*.045,9,5),h=hf(x,z);const top=(h-y0-R)-9*(1-q);let bot=-4.2;const vis=d<6.7?cs*.93:0;bars.set(k,x-ox,(top+bot)/2,z-oz,vis,max(.01,top-bot),vis);const lv=abs(((h*1.6)%1+1)%1-.5)<.09;tmp.copy(c1).lerp(c0,clamp((h+1.2)/4.5));let near=1e9;for(let m=0;m<300;m+=6)if(m/299*2.6<te)near=min(near,hypot(x-path[m][0],z-path[m][1]));if(near<.24)tmp.copy(red);bars.col(k,tmp);k++}bars.done();
    const a=lerp(.9,.25,E.ioS(ph(t,0,3)));e.look([sin(a)*17,11,cos(a)*17],[0,-.9,0],34);const L=e.light;L.dir=[-.8,.95,.5];L.key=1.1;L.fa=26;L.fb=34;L.F={x:0,y:0,z:0,r:14,d:40}}}})();
 const W4=(()=>{const s=mkS(),NB=58,at=new Inst(sphL,mat('#ffffff',{gloss:.6}),NB*2,true),rd=new Inst(cyl,mat('#6b6460'),NB*3);s.add(at.m,rd.m);const col=[lin(C.paper),lin(C.gold),lin(C.paper),lin(C.red)];
   return{s,bg:C.ink,fg:C.paper,name:['HOÁ &','KHOA HỌC','SỰ SỐNG'],sz:84,up(b,t,e){let n=0;const sp=t*1.5+.6*(spring(t%1,8,5)+floor(t)),RR=2.7;for(let i=0;i<NB;i++){const y=(i-NB/2+.5)*.62,q=spring(t-abs(y)*.055,9,5),a=y*.55+sp,r=RR*lerp(3.4,1,q);const p=V(cos(a)*r,y,sin(a)*r),z=V(cos(a+2.5)*r,y,sin(a+2.5)*r),s1=.33*max(q,0);at.set(2*i,p.x,p.y,p.z,s1);at.set(2*i+1,z.x,z.y,z.z,s1);at.col(2*i,col[i%2?0:1]);at.col(2*i+1,col[0]);if(abs(y)>1.35||1){const m=p.clone().lerp(z,.5);const hid=abs(y)<1.0;rd.rod(n++,p,hid?p.clone().lerp(z,.12):z,.07*q)}if(i){const y0=y-.62,a0=y0*.55+sp,k=RR*lerp(3.4,1,spring(t-abs(y0)*.055,9,5));rd.rod(n++,V(cos(a0)*k,y0,sin(a0)*k),p,.1*q);rd.rod(n++,V(cos(a0+2.5)*k,y0,sin(a0+2.5)*k),z,.1*q)}}at.done();rd.done(n);
    const ro=lerp(1.05,.62,E.o3(ph(t,0,3)));e.look([0,lerp(5,1,E.o3(ph(t,0,3))),16.5],[0,0,0],36,0,0,ro);const L=e.light;L.dir=[-.7,.6,.8];L.key=1.15;L.sky=.3;L.amb=.05;L.fa=16;L.fb=30}}})();
 const W5=(()=>{const s=mkS(),pts=[],a0=3.1;for(let i=-1;i<=4;i++)for(let j=-3;j<=3;j++)for(let k=-4;k<=0;k++){if(i||j||k)pts.push([i*a0,j*a0,k*a0,0]);if(k<0)pts.push([(i+.5)*a0,(j+.5)*a0,(k+.5)*a0,1])}const at=new Inst(sphL,mat('#ffffff',{gloss:.7}),pts.length,true),bo=[];for(let i=-1;i<=4;i++)for(let j=-3;j<=3;j++)for(let k=-4;k<=0;k++){const p=[i*a0,j*a0,k*a0];if(i<4)bo.push([p,[p[0]+a0,p[1],p[2]]]);if(j<3)bo.push([p,[p[0],p[1]+a0,p[2]]]);if(k<0)bo.push([p,[p[0],p[1],p[2]+a0]])}const rd=new Inst(cyl,mat(C.ink),bo.length);s.add(at.m,rd.m);pts.forEach((p,i)=>at.col(i,lin(p[3]?'#FFB81C':'#2a272c')));
   return{s,bg:C.paper,fg:C.ink,name:['VẬT LIỆU'],sz:118,up(b,t,e){pts.forEach((p,i)=>{const d=hypot(p[0],p[1],p[2]),q=spring(t-d*.035,10,6),k=lerp(2.6,1,q);at.set(i,p[0]*k,p[1]*k,p[2]*k,(p[3]?.36:.52)*max(q,.0001))});at.done();let n=0;bo.forEach(([p,z])=>{const d=hypot(...p),q=E.o4(ph(t,d*.035+.15,d*.035+.7));if(q>0)rd.rod(n++,V(...p),V(...p).lerp(V(...z),q),.055)});rd.done(n);const a=lerp(.2,.62,E.o3(ph(t,0,2)));e.look([sin(a)*15,lerp(2,6.2,E.o3(ph(t,0,2))),cos(a)*15],[0,0,0],38);const L=e.light;L.F={x:0,y:0,z:0,r:14,d:40};L.fa=16;L.fb=31;L.dir=[-.6,.7,1]}}})();
 const W6=(()=>{const s=mkS(),N=26,col=new Inst(box,mat(C.ink,{gloss:.2}),N*9);s.add(col.m);const fl=mk(plane,mat(C.gold));fl.rotation.x=-PI/2;fl.scale.setScalar(300);s.add(fl);
   return{s,bg:C.gold,fg:C.ink,name:['KINH TẾ'],sz:132,up(b,t,e){const gr=E.o3(ph(t,0,1.9)),top=11*gr,base=-R-top;fl.position.y=base;let k=0;for(let r=0;r<9;r++)for(let i=0;i<N;i++){const x=(i-15)*1.55,z=(r-4)*1.55,main=r==4,g0=main?(i<=15?exp((i-15)*.13):exp((15-i)*.5)):(.12+.5*rnd(r*31+i))*(i<=15?exp((i-15)*.09):.7),q=spring(t-abs(i-15)*.03-abs(r-4)*.04,9,6),h=11*g0*(main&&i==15?gr:gr*q)+.02;col.set(k++,x,base+h/2,z,1.18,h,1.18)}col.done();const a=lerp(-.35,-.72,E.o3(ph(t,0,2)));e.look([sin(a)*18,lerp(9,5.5,gr),cos(a)*18],[0,-1,0],36);const L=e.light;L.F={x:0,y:-4,z:0,r:16,d:50};L.fa=30;L.fb=60;L.dir=[-.5,.9,.45]}}})();
 function dummyQ(inst,k,x,y,z,a,sl,w){const d=S5.d;d.position.set(x,y,z);d.rotation.set(0,0,0);d.rotateZ(a);d.rotateY(-sl);d.scale.set(max(w,.001),max(w,.001),.05);d.updateMatrix();inst.m.setMatrixAt(k,d.matrix)}
 const WS=[W1,W2,W3,W4,W5,W6],acc=[32,35,38,41,44,46,48];
 return{d:new T.Object3D(),scene:null,cur(b){let i=0;while(i<5&&b>=acc[i+1])i++;return i},draw(b,e){const i=this.cur(b),w=WS[i],t=b-acc[i],D=acc[i+1]-acc[i];this.scene=w.s;const L=e.light;L.bg=w.bg;L.F={x:0,y:0,z:0,r:10,d:40};w.up(b,t,e);e.sx=[.17,.2,.19,.17,.17,.17][i]*(i?1:E.io5(ph(t,.0,.7)))*(i==5?1-E.io3(ph(t,1.4,2)):1);const c=e.cam,p=c.position,k=lerp(i?1.28:1.02,1,E.oX(ph(t,0,.8)))*(1-.0*t);
   const out=E.iX(ph(t,D-.3,D));p.multiplyScalar(i<5?k*(1-.35*out):k);w.s.ball.scale.setScalar(R*(1+.16*kick(b,acc,7)));e.post.vg=.18;return 1},
 overlay(b,e){const i=this.cur(b),w=WS[i],t=b-acc[i],D=acc[i+1]-acc[i],g=e.g,n=w.name.length,sz=w.sz??150,lh=sz*1.42;const out=E.i3(ph(t,D-.3,D));
   w.name.forEach((s,k)=>{const f=E.oX(ph(t,.06+k*.12,.75+k*.12)),y=560+(k-(n-1)/2)*lh+sz/2;g.save();g.beginPath();g.rect(0,y-sz*1.42,1500,sz*1.75);g.clip();const base=s.length>9?.02:s.length>6?.2:.55;text(g,s,96-160*out,y+sz*1.7*(1-f),sz,{fill:w.fg,wd:j=>lerp(1.0,base,E.o4(ph(t,.1+k*.12+j*.02,.9+k*.12+j*.02)))});g.restore()});
   const a=E.o4(ph(t,.1,.5))*(1-out),y0=560-(n-1)/2*lh-sz*.5-sz*.62;g.globalAlpha=a;mono(g,'TRƯỜNG',98,min(y0,y0),22,w.fg);g.globalAlpha=1}}})();

// ============ 6. 850 -> 46.000
const S6=(()=>{const scene=new T.Scene(),N=46000,geo=new T.BufferGeometry(),pos=new Float32Array(N*3),al=new Float32Array(N);geo.setAttribute('position',new T.BufferAttribute(pos,3));geo.setAttribute('al',new T.BufferAttribute(al,1));
 const pm=new T.ShaderMaterial({uniforms:{ps:{value:1},c:{value:lin(C.paper)},r:{value:lin(C.red)}},vertexShader:'attribute float al;uniform float ps;varying float v;void main(){v=al;vec4 p=viewMatrix*vec4(position,1.);gl_Position=projectionMatrix*p;gl_PointSize=clamp(ps/-p.z,1.,60.);}',fragmentShader:'varying float v;uniform vec3 c,r;void main(){vec2 d=gl_PointCoord-.5;float a=smoothstep(.5,.3,length(d));gl_FragColor=vec4(mix(c,r,step(1.5,v))*a*min(v,1.),1.);}',transparent:true,depthTest:false,depthWrite:false,blending:T.CustomBlending,blendSrc:T.OneFactor,blendDst:T.OneFactor});
 const pts=new T.Points(geo,pm);pts.frustumCulled=false;scene.add(pts);const ball=mk(sph,mat(C.red,{gloss:1}));scene.add(ball);
 // targets
 const c=document.createElement('canvas');c.width=1600;c.height=500;const x=c.getContext('2d');text(x,'46.000',800,400,276,{fill:'#fff',wd:.62,al:.5});const im=x.getImageData(0,0,1600,500).data,ok=[];for(let j=0;j<500;j+=1)for(let i=0;i<1600;i+=1)if(im[(j*1600+i)*4+3]>128)ok.push([i,j]);
 const B=new Float32Array(N*3),Ga=new Float32Array(N*4),D=new Float32Array(N);for(let i=0;i<N;i++){const o=ok[floor((i+rnd(i))*ok.length/N)];B[3*i]=(o[0]+rnd(i+3)-800)/1600*17.5;B[3*i+1]=(262-o[1]-rnd(i+4))/1600*17.5;B[3*i+2]=(rnd(i+9)-.5)*.5;const r=rnd(i+1.5)**.72*9.3+.5;Ga[4*i]=r;{const v=rnd(i+2.5)*2-1;Ga[4*i+1]=(i%3)*TAU/3+Math.sign(v)*abs(v)**1.9*1.05;}Ga[4*i+2]=(rnd(i+8)-.5)*(2.4*exp(-r*.25)+.5);Ga[4*i+3]=rnd(i+12);D[i]=rnd(i+20)}
 const order=[...Array(N).keys()];const cnt=b=>b<50?1:b<52?850:850+(46000-850)*E.io3(ph(b,52,56));
 return{scene,cnt,draw(b,e){const L=e.light;L.bg='#070608';const n=cnt(b);const mor=ph(b,55.3,57.2),imp=ph(b,60.2,63);const cam=lerp(24,17,E.ioS(ph(b,48,63)));
  const rot=(b-52)*.16;for(let i=0;i<N;i++){const h=D[i];let X,Y,Z,a=1;
   const gi=i%34,gj=floor(i/34);let gx=(gi-16.5)*.46,gy=(gj-12)*.36;
   const r=Ga[4*i],an=Ga[4*i+1]+rot*2.2-r*.46,ti=1.02;let sx=cos(an)*r,sy=sin(an)*r*cos(ti)+Ga[4*i+2]*sin(ti),sz=sin(an)*r*sin(ti)-Ga[4*i+2]*cos(ti);
   if(i<850){const q=E.oX(ph(b,50+hypot(gx,gy)*.03,50.7+hypot(gx,gy)*.03)),w=E.io3(ph(b,51.9+h*.5,53.6+h*.5));X=lerp(gx*q,sx,w);Y=lerp(gy*q,sy,w);Z=lerp(.35*sin(gx*1.3+b*3)*0,sz,w);a=q>0?1:0}
   else{const born=52+4*(i/N)**.55*0+4*h*.9,q=E.o4(ph(b,born,born+1.1));if(b<born){al[i]=0;continue}X=sx*lerp(.05,1,q);Y=sy*lerp(.05,1,q);Z=sz*q;a=q}
   if(mor>0){const m=E.io5(ph(b,55.3+h*.7,56.7+h*.7));const wob=.03*sin(b*5+i);X=lerp(X,B[3*i]+wob,m);Y=lerp(Y,B[3*i+1]+wob,m);Z=lerp(Z,B[3*i+2],m)+2.5*sin(m*PI)*(h-.5)}
   if(imp>0){const m=E.i3(ph(b,60.2+h*1.3,61.7+h*1.3)),A0=m*(3.5+h*3),co=cos(A0),si=sin(A0),k=(1-m);const x1=(X*co-Y*si)*k,y1=(X*si+Y*co)*k;X=x1;Y=y1;Z*=k;if(m>=1)a=0}
   pos[3*i]=X;pos[3*i+1]=Y;pos[3*i+2]=Z;al[i]=a*(.55+.45*rnd(i*3.3))*lerp(1,.8,mor)*(i%46==0&&b>52?3:1)}
  geo.attributes.position.needsUpdate=geo.attributes.al.needsUpdate=true;pm.uniforms.ps.value=lerp(lerp(150,62,E.ioS(ph(b,52,53.5))),lerp(62,44,mor),mor)*(e.W/1920);pts.visible=b>=50&&b<63.05;
  const shr=E.o4(ph(b,48,49.2));let rb=lerp(.9,.17,shr)*(1+.25*kick(b,[48,50,52,54,56],3)),v=1;if(b>52)rb*=1-E.io3(ph(b,55.3,56.3));if(b>60.4)rb=lerp(.0,.55,E.i3(ph(b,60.4,63)))+.0;if(b>63)rb=.55*lerp(1,.3,E.o4(ph(b,63,63.35)))*(1+.5*kick(b,[63.5],6));ball.scale.setScalar(max(rb,.0001));ball.visible=rb>.001;
  L.dir=[-.5,.8,.8];L.F={x:0,y:0,z:0,r:3,d:20};const s=ph(b,60.5,63);e.look([sin(b*.13)*1.2*(1-s)+sin(b*97)*.05*s*s*(b<63?1:0),cos(b*61)*.05*s*s*(b<63?1:0),cam],[0,0,0],36,0,0,0);e.post.th=.62;e.post.bloom=b>=63?.35:.42;e.post.vg=.3;return 1},
 overlay(b,e){const g=e.g,P=C.paper;const lab=(t0,t1,big,s,y)=>{const f=E.oX(ph(b,t0,t0+.7)),o=1-ph(b,t1-.25,t1);if(b<t0||o<=0)return;g.globalAlpha=o;g.save();g.beginPath();g.rect(0,y-150,1920,170);g.clip();text(g,big,96,y+150*(1-f),92,{fill:P,wd:lerp(1,.45,f)});g.restore();g.globalAlpha=o*ph(b,t0+.2,t0+.5);mono(g,s,98,y+48,24,P);g.globalAlpha=1};
  lab(50,52.2,'850','SINH VIÊN KHOÁ ĐẦU TIÊN, 1956',930);if(b>=52.2&&b<55.6){g.globalAlpha=1-ph(b,55.3,55.6);text(g,Math.round(cnt(b)).toString().replace(/\B(?=(\d{3})+$)/g,'.'),96,930,92,{fill:P,wd:.45});mono(g,'SINH VIÊN',98,978,24,P);g.globalAlpha=1}
  const a=E.o4(ph(b,57.1,57.6))*(1-ph(b,60.2,60.6));if(a>0){g.globalAlpha=a;const y=lerp(850,840,a);mono(g,'HƠN 46.000 SINH VIÊN CHÍNH QUY. MỖI CHẤM LÀ MỘT NGƯỜI.',960,y,28,P,'center');g.globalAlpha=1}}}})();

// ============ 7. The object that reads HUST from the front, 1956 from the side, 2026 from behind
const S7=(()=>{const scene=new T.Scene(),NS=104,BW=3.1,BH=4.3,SPX=3.95,m=mat('#ffffff'),fl=floorOf(C.red);scene.add(fl);
 const rows=ch=>{const c=document.createElement('canvas');c.width=256;c.height=NS*4;const g=c.getContext('2d'),w=gw(ch,.55),nat=ch=='1'?.62:1;g.beginPath();const sx=256*nat/w;trace(g,ch,128-128*nat,NS*4,sx,NS*4/686,.55);g.fillStyle='#fff';g.fill();const d=g.getImageData(0,0,256,NS*4).data,o=[];for(let r=0;r<NS;r++){const y=min(NS*4-1,max(0,(NS-1-r)*4+2));const iv=[];let s=-1;for(let x=0;x<=256;x++){const on=x<256&&d[(y*256+x)*4+3]>128;if(on&&s<0)s=x;if(!on&&s>=0){iv.push([(s/256-.5)*BW,(x/256-.5)*BW]);s=-1}}o.push(iv.length?iv:[[-.2,.2]])}return o};
 const R={};for(const c of 'HUST19562026')R[c]??=rows(c);const cap=NS*4*6*3;const I=new Inst(box,m,cap,true);I.m.count=0;scene.add(I.m);const pc=lin('#F5EEE1'),dc=lin('#1a171b'),tc=new T.Color();const d=new T.Object3D(),q0=new T.Object3D();
 // cumulative turn count per slice: 0 HUST, 1 1956, 2 2026
 const turn=(b,l,r)=>{const y=r/NS;const st=(t0,du)=>E.io5(ph(b,t0+y*.75+l*.16,t0+y*.75+l*.16+du));return st(66.7,1.35)+st(71.2,1.35)};
 return{scene,draw(b,e){const L=e.light;let n=0;const free=E.io3(ph(b,75.4,76.2)); // reveal section
  for(let l=0;l<4;l++){const F=['HUST'[l],'1956'[l],'2026'[l]];for(let r=0;r<NS;r++){let t=turn(b,l,r);const y=r/NS,hh=BH/NS;
    const wob=free*(.55*sin((b-76)*PI*.5+y*3.2-l*.5)+.5*sin((b-75.4)*PI+y*TAU)*A('lo',b)*.35)*(1-E.io3(ph(b,78.4,79.2)));
    const first=t<1,a=first?F[0]:F[1],z=first?F[1]:F[2];const th=(t+wob)*PI/2;
    // assembly at the drop
    const de=rnd(l*91+r),as=E.oX(ph(b,63.88,64.4+de*.2)),pre=1-as;const br=.10*A('mi',b)*sin(r*.9+b*20)*(1-free)*ph(b,64.8,65.2)*0;
    const cx=(l-1.5)*SPX+br+pre*(rnd(r+l*7)-.5)*34,cy=(r+.5)*hh+pre*(rnd(r*3+l)-.5)*3,cz=pre*(rnd(r*5+l)-.2)*22;const jump=E.i3(ph(b,79.0+y*.12,79.8+y*.12))*(r-NS/2)*.0;
    // front silhouette a along local X; side silhouette z seen after +90deg turn
    const c=cos(th+pre*4),s=sin(th+pre*4);const base=first?0:1; // for second object, its "front" (a) is seen at t=1
    const IA=R[a][r],IZ=R[z][r];const tw=(l+r)%2;
    for(const[x0,x1]of IA)for(const[z0,z1]of IZ){ // local coords: A on X (as read at turn=base), Z read at turn=base+1
      let lx=(x0+x1)/2,lz=-(z0+z1)/2,wx=x1-x0,wz=z1-z0; d.position.set(cx,cy,cz);const an=th-base*PI/2+pre*4;d.rotation.set(pre*(de-.5)*2,-an*-1,0);d.updateMatrix();q0.position.set(lx,0,-lz);q0.scale.set(wx,hh*.99,wz);q0.updateMatrix();q0.matrix.premultiply(d.matrix);I.m.setMatrixAt(n,q0.matrix);tc.copy(pc).multiplyScalar(r%2?.9:1);I.col(n,tc);n++}}}
  I.done(n);
  const kk=kick(b,[64],3)*.5+kick(b,[68,72.5],6)*.12;const push=E.oX(ph(b,64,65))*.0;const D=62;
  const az=free*lerp(-.55,.75,E.ioS(ph(b,75.4,79.4)))*(1-0),el=lerp(.035,.5,free);const wh=E.i4(ph(b,78.9,80));const z=lerp(1,.74,free)*lerp(.78,1,E.oX(ph(b,64,64.9)))*(1-.02*sin(b*PI)*0);
  const ty=BH*.5+.15;e.look([sin(az)*cos(el)*D*z+sin(b*88)*kk,ty+sin(el)*D*z+cos(b*73)*kk,cos(az)*cos(el)*D*z],[sin(b*88)*kk,ty+cos(b*73)*kk-wh*16,0],lerp(9.3,11.2,free));
  L.bg=C.red;L.dir=[-.8,lerp(.75,.95,free),lerp(1.2,.7,free)];L.soft=.07;L.key=1.12;L.sky=.42;L.amb=.12;L.skyC='#ffd9cf';L.F={x:0,y:2,z:0,r:11.5,d:40};L.fa=D*z+2;L.fb=D*z+34;e.post.vg=.22;return 1},
 overlay(b,e){const g=e.g;const cap=(t0,t1,s)=>{const o=E.o4(ph(b,t0,t0+.4))*(1-ph(b,t1-.2,t1));if(o>0){g.globalAlpha=o;mono(g,s,960,930,28,C.paper,'center',.12);g.globalAlpha=1}};cap(64.6,66.9,'HANOI UNIVERSITY OF SCIENCE AND TECHNOLOGY');cap(68.6,71.3,'NĂM THÀNH LẬP');cap(73.1,75.5,'TRÒN 70 NĂM');cap(76.3,78.9,'MỘT VẬT THỂ. BA CÁCH ĐỌC.')}}})();

// ============ 8. 40 tan, 20 met, nguyen khoi
const S8=(()=>{const scene=new T.Scene(),{gr,seg}=makeGate();scene.add(gr);const fl=floorOf('#17151a');scene.add(fl);const rail=new Inst(box,mat('#8d8579',{gloss:.3}),2),tk=new Inst(box,mat(C.paper,{emi:.75}),130),rol=new Inst(cyl,mat('#b9b0a2',{gloss:.5}),60),bs=mk(box,mat('#3a363d'));scene.add(rail.m,tk.m,rol.m,bs);
 const ball=mk(sph,mat(C.red,{gloss:1}));scene.add(ball);const wm=mat(C.red,{emi:.55}),TX=[['40 TẤN',6.2],['20 MÉT',6.2],['NGUYÊN/KHỐI',3.7]].map(([s,c])=>{const o=new T.Group(),q=s.split('/');q.forEach((w,k)=>{const l=solid(w,c,1.2,wm,0,.12);l.position.y=(q.length-1-k)*c*1.66;o.add(l)});o.rotation.y=PI/2;scene.add(o);return o});
 const hits=[80,82,84,86],trav=b=>hits.reduce((s,h)=>s+5*E.o4(ph(b,h,h+1.55)),0);
 return{scene,draw(b,e){const L=e.light,z=20-trav(b);gr.position.set(0,.55,z);bs.position.set(0,.3,z);bs.scale.set(11.5,.5,4.4);
  rail.set(0,-4.3,.03,6,.3,.06,60);rail.set(1,4.3,.03,6,.3,.06,60);rail.done();let n=0;for(let i=0;i<=100;i++){const zz=20-i*.2,mj=i%25==0,md=i%5==0;tk.set(n++,6.6+(mj?1.3:md?.7:.35)/2,.02,zz,mj?1.3:md?.7:.35,.03,mj?.09:.045)}tk.done(n);
  n=0;const rr=trav(b);for(let i=0;i<9;i++)for(const s of[-1,1])rol.set(n++,s*4.3,.12,z-2+((i*.5+rr*.5)%4.5),.09,1.0,.09,0,0,PI/2);rol.done(n);
  const jig=kick(b,hits,4)*.05;gr.position.y+=jig*sin(b*60);seg.forEach((o,i)=>{const d=o.userData,k=kick(b-abs(i-NS/2)*.03,hits,3.2);d.lm.material.uniforms.uCol.value.set('#FFD9A0').multiplyScalar(.5+2.6*k)});
  // words stand behind the gate and slam up out of the ground
  TX.forEach((o,i)=>{const t0=80+2*i,t=b-t0,up=spring(t,9,6),dn=E.i3(ph(b,t0+1.72,t0+2));o.visible=t>0&&t<2;const cp=[8.6,8.6,12.5][i];o.position.set(-15,lerp(-cp-1,0,up)-dn*(cp+1),[29.5,25.5,20.6][i]-t*.5)});
  const fall=ph(b,86.7,88);let by=AH+.55+RB*.4,bz=z;const y0=by-1.3;by=y0-(y0-RB)*fall*fall;const drop=b>86.7;ball.position.set(0,by,bz);ball.scale.set(RB*(1-.12*fall),RB*(1+.3*fall),RB*(1-.12*fall));ball.visible=b>84;
  const f=E.io3(ph(b,86.2,87.4)),wh=1-E.oX(ph(b,80,80.8));const a=lerp(1.02,.74,E.ioS(ph(b,80,86.4)));const cz=z*.72+3;let P=[sin(a)*25,3.4+wh*9,cz+cos(a)*20],K=[-1.5,5.9+wh*22,cz-2.2];P=[lerp(P[0],0,f),lerp(P[1],by*.75+.9,f),lerp(P[2],bz+13,f)];K=[lerp(K[0],0,f),lerp(K[1],by,f),lerp(K[2],bz,f)];const kk=kick(b,hits,4)*.16;
  e.look([P[0]+sin(b*90)*kk,P[1]+cos(b*77)*kk,P[2]],K,lerp(38,32,f),.19*(1-f));ball.material.uniforms.uEmi.value=.5;L.bg=C.ink;L.fa=26;L.fb=80;L.dir=[.55,.8,.55];L.key=1.25;L.sky=.36;L.amb=.05;L.skyC='#cfd8ff';L.F={x:-2,y:5,z:z-1,r:17,d:50};e.post.bloom=.5;e.post.vg=.35;return 1},
 overlay(b,e){const g=e.g,f=1-ph(b,86,86.4);if(f>0){g.globalAlpha=f*ph(b,80.4,80.8);for(let m=0;m<=20;m+=5){const p=e.proj(8.4,0,20-m);if(p[2]>1)mono(g,m+' m',p[0]+8,p[1]+6,clamp(520/p[2],12,30),C.paper)}
  mono(g,'CỔNG PARABOL  /  ĐÊM 06.12.2026',96,110,24,C.paper);mono(g,'DỜI NGUYÊN KHỐI  '+trav(b).toFixed(1).replace('.',',')+' m',96,146,24,C.paper);g.globalAlpha=1}}}})();

// ============ 9. BA DAU NANG - the ball becomes the three dots under DAI HOC ... HA NOI
const S9=(()=>{const T0=[89,89.5,90];const lay=(g,b,dry)=>{const x=340,o=(k,t)=>({fill:C.ink,noDot:true,dy:i=>0,wd:i=>lerp(-.2,k,spring(b-t-i*.035,8,5)),sc:i=>1});
  const rows=[['ĐẠI HỌC',290,171,.8,88.05],['BÁCH KHOA',543,151,.4,88.2],['HÀ NỘI',821,190,.8,88.35]];const dots=[];rows.forEach(([s,y,c,w,t])=>{const f=E.oX(ph(b,t,t+.7));g.save();g.beginPath();g.rect(0,y-c*1.42,1920,c*1.42+(s=='BÁCH KHOA'?12:40));g.clip();const r=text(g,s,x,y+c*2*(1-f),c,{...o(w,t),xs:1240/([...s].reduce((a,q)=>a+(q==' '?230:gw(q,w)),0)*c/686)});g.restore();dots.push(...r.dots)});return dots};
 let fin=null;return{draw(b,e){const g=e.g;fill(g,C.paper);if(!fin){g.save();g.globalAlpha=0;fin=lay(g,100);g.restore()}
  const sh=kick(b,[88],4)*16+kick(b,T0,7)*5;g.save();g.translate(sin(b*95)*sh,cos(b*83)*sh);lay(g,b);
  const P0=[960,986];// ground hit
  const dots=[fin[0],fin[1],fin[2]];const ro=[0,1,2];ro.forEach(k=>{const[tx,ty,tr]=dots[k],t1=T0[k],u=ph(b,88,t1),top=[-330,-420,-170][k];const at=u=>[lerp(P0[0],tx,u),lerp(P0[1],ty,u)+4*top*u*(1-u)*1.25];
   // parabola trail stays, then retracts into the dot
   const r0=E.io3(ph(b,t1+.6+k*.12,t1+1.9+k*.12));g.beginPath();for(let i=0;i<=60;i++){const v=lerp(r0*u,u,i/60),p=at(v);i?g.lineTo(p[0],p[1]):g.moveTo(p[0],p[1])}g.strokeStyle=C.red;g.lineWidth=3;if(r0<1)g.stroke();
   const p=at(u),im=b>t1?exp(-(b-t1)*6)*cos((b-t1)*16):0,rr=lerp(34,tr*1.22,E.io3(u));g.fillStyle=C.red;g.beginPath();g.ellipse(p[0],p[1],rr*(1+.55*im),rr*(1-.4*im),0,0,TAU);g.fill();
   if(b>t1){const q=E.o4(ph(b,t1,t1+.7));g.globalAlpha=1-q;g.lineWidth=5*(1-q);g.beginPath();g.arc(tx,ty,tr*(1.2+4*q),0,TAU);g.stroke();g.globalAlpha=1}});
  const y=986,f=E.o5(ph(b,90.5,91.6));if(f>0){g.fillStyle=C.ink;g.fillRect(346,898,1230*f,2.5);g.globalAlpha=ph(b,91,91.5);mono(g,'1956',346,944,28,C.ink,'left',.08);mono(g,'70 NĂM',346+615,944,28,C.ink,'center',.08);mono(g,'2026',1578,944,28,C.ink,'right',.08);g.globalAlpha=1}
  g.restore();const im=ph(b,88,88.28);if(im<1){g.fillStyle=C.red;g.beginPath();g.arc(960,986,2300*(1-E.o3(im)),0,TAU);if(b<88.28){g.fill()}}
  e.post.vg=.1;return 0}}})();

const SC=[[0,8,S1,10],[8,16,S2,10],[16,24,S3,10],[24,32,S4,7],[32,48,S5,9],[48,64,S6,5],[64,80,S7,10],[80,88,S8,10],[88,97,S9,9]];
const BOOST=[[16,16.5,16],[20,20.5,16],[23.3,24,22],[24.8,27.5,13],[30.8,31.9,13],[6.4,7.5,24],[14.8,15.5,24],[63.9,64.5,20],[78.9,80.6,22],[87,88,18],[88,88.4,20]]; // fast moves get more sub-frames
window.shot=(b,N)=>{const s=SC.find(q=>b>=q[0]&&b<q[1]);let n=s[3];for(const[a,z,m]of BOOST)if(b>=a&&b<z)n=m;eng.frame(s[2],b,1/25*.95,N?(n>s[3]?N*2:N):n)};
window.post=async(f,N)=>{shot(f/25,N);const r=await fetch('/frame?f='+f,{method:'POST',body:eng.read()});await r.text()};
window.ready=true;
