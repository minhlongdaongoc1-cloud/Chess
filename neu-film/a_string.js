// A1 + A2 (beats 0-8), pure 2D: one string plays its harmonics, falls upright, becomes six warp threads, becomes KINH.
import {C,G,clamp,lerp,ph,E,BEAT,kick,css,layout,outline,serif} from './engine.js';
const {sin,cos,PI,abs,min,max,pow,exp,log}=Math,TAU=2*PI;let LX=2000; // distance between the two ends of the string, px
// ------------------------------------------------------------------ the vibrating string (local coordinates: along x, ends at -1000 / 1000)
const SU={},samp=n=>SU[n]??=(()=>{const a=[],m=[0,96,60,44,36][n];for(let k=0;k<n;k++)for(let j=k?1:0;j<=m;j++){const v=(1-cos(PI*j/m))/2;a.push([(k+v)/n,pow(abs(sin(PI*v)),.55)*(k%2?-1:1)])}return a})();
const curve=(g,n,amp,o)=>{const S=samp(n),t=o.tent,bow=o.bow||0;g.beginPath();g.moveTo(-3200,0);for(const [u,v] of S)g.lineTo((u-.5)*LX,amp*v+(t?t.h*(u<t.u?u/t.u:(1-u)/(1-t.u)):0)+bow*sin(PI*u));g.lineTo(3200,0)};
// words painted by the blur: word k fills lobe k of harmonic n
const WC=new Map(),fitWords=(ws,wg,A,fit)=>{const key=ws.join('|')+wg+A+fit+LX;if(WC.has(key))return WC.get(key);const n=ws.length,Ww=fit*LX/n;
 const ext=(o,i)=>{let a=1e9,b=-1e9;for(const c of o)for(const p of c){a=min(a,p[i]);b=max(b,p[i])}return[a,b]};
 let lo=1e9,hi=-1e9;for(const w of ws){const[a,b]=ext(outline(w,100,{wd:0,wg}),1);lo=min(lo,a);hi=max(hi,b)}
 const cap=2*A/(hi-lo)*100,o=ws.map(w=>{let a=0,b=1;const r=Ww/cap;for(let k=0;k<18;k++){const m=(a+b)/2;layout(w,1,{wd:m,wg}).W<r?a=m:b=m}const q=outline(w,100,{wd:a,wg,step:1.6}),x=ext(q,0);return{q,x0:(x[0]+x[1])/2,sc:Ww/(x[1]-x[0])}});
 const R={o:o.map(w=>{const[a,b]=ext(w.q,1);return{...w,lo:lerp(lo,a,.5),hi:lerp(hi,b,.5)}})};WC.set(key,R);return R};
const env=(u,n)=>pow(abs(sin(n*PI*u)),.55);
// Letters follow the lens point by point. Accents never do (a sheared acute reads as a grave): the whole accent stack of a letter is one rigid group -
// one anchor goes through the warp, the rest keeps its own shape: uniform scale, at most 6 degrees of turn, lifted clear of the sloping top of the letter.
const groups=q=>{if(q.gr)return q.gr;const G={};q.body=[];for(const c of q){let a=1e9,b=-1e9;for(const p of c){a=min(a,p[1]);b=max(b,p[1])}const k=b<-98?'u':a>-2?'d':0;if(!k){q.body.push(c);continue}(G[c.letter+k]??={k,cs:[],x0:1e9,x1:-1e9,y0:1e9,y1:-1e9}).cs.push(c);const g=G[c.letter+k];for(const p of c){g.x0=min(g.x0,p[0]);g.x1=max(g.x1,p[0])}g.y0=min(g.y0,a);g.y1=max(g.y1,b)}return q.gr=Object.values(G)};
const wordPath=(ws,A,A0,fit,wg)=>{const W=fitWords(ws,wg,A0,fit),n=ws.length,P=new Path2D(),add=(c,f)=>{c.forEach((p,i)=>{const[x,y]=f(p);i?P.lineTo(x,y):P.moveTo(x,y)});P.closePath()};
 ws.forEach((w,k)=>{const{q,x0,sc,lo,hi}=W.o[k],cx=((k+.5)/n-.5)*LX,H=hi-lo,px=x=>cx+(x-x0)*sc,ev=X=>env(clamp(X/LX+.5),n),Y=(X,y)=>A*ev(X)*((y-lo)/H*2-1),gr=groups(q);
  for(const c of q.body)add(c,p=>{const X=px(p[0]);return[X,Y(X,p[1])]});
  for(const g of gr){const up=g.k=='u',mx=(g.x0+g.x1)/2,X0=px(mx),s=min(sc,2*A0*ev(X0)/H)*(up?1:1),sq=clamp(A/A0),hw=(g.x1-g.x0)/2*s,ref=up?-100:0,ys=[-1,-.5,0,.5,1].map(t=>Y(X0+t*hw,ref)),
    sl=clamp(Math.atan((ys[4]-ys[0])/(2*hw)),-.105,.105),base=up?min(...ys.map((y,i)=>y-(i-2)/2*hw*sin(sl)))-(-100-g.y1)*s*sq:max(...ys.map((y,i)=>y-(i-2)/2*hw*sin(sl)))+g.y0*s*sq,y0=up?g.y1:g.y0,co=cos(sl),si=sin(sl);
   for(const c of g.cs)add(c,p=>{const u=(p[0]-mx)*s,v=(p[1]-y0)*s*sq;return[X0+u*co-v*si,base+u*si+v*co]})}});return P};
// soft light around a curve: gold only, painted (no post bloom, so type stays razor sharp)
const halo=(g,k,ga)=>{g.strokeStyle='#ff9a1a';for(const[w,a]of[[64,.030],[40,.045],[24,.075],[13,.13],[7,.24]]){g.globalAlpha=ga*min(1,a*k);g.lineWidth=w;g.stroke()}};
// o: n harmonic, A amplitude px, sh ghost shimmer phase, t seconds (instantaneous string), hot 0..1 extra light on the line, lw, P words path
function vib(g,o){const{n,A}=o,ga=g.globalAlpha,M=o.M??26,lw=o.lw??4.5,vis=clamp(A/26);g.lineJoin='round';g.lineCap='butt';
 if(A>2){ // the lens of light: blue inside, ghosts of the string denser at the turning points (like the real thing), gold turning points
  const S=samp(n),gr=g.createLinearGradient(0,-A,0,A),B='11,88,181';gr.addColorStop(0,`rgba(${B},.10)`);gr.addColorStop(.5,`rgba(${B},.42)`);gr.addColorStop(1,`rgba(${B},.10)`);
  g.beginPath();for(const[u,v]of S)g.lineTo((u-.5)*LX,A*v);for(let i=S.length-1;i>=0;i--)g.lineTo((S[i][0]-.5)*LX,-A*S[i][1]);g.closePath();g.fillStyle=gr;g.globalAlpha=ga*(o.haze??1)*vis;g.fill();
  g.strokeStyle=C.gold;g.lineWidth=o.glw??1.6;for(let k=0;k<M;k++){const f=((k+(o.sh||0))%M+M)%M/M,s=sin(PI*(f-.5));g.globalAlpha=ga*vis*(.16+.52*s*s*s*s);curve(g,n,A*s,o);g.stroke()}
  for(const s of[-1,1]){curve(g,n,A*s,o);halo(g,.95,ga*vis)}}
 if(o.P){g.globalAlpha=ga;g.fillStyle=C.white;g.fill(o.P,'nonzero');
  g.save();g.clip(o.P,'nonzero');g.strokeStyle=C.blue;g.lineWidth=1.3;for(let k=0;k<M*2;k++){const f=((k+(o.sh||0)*2)%(M*2)+M*2)%(M*2)/M/2,s=sin(PI*(f-.5));g.globalAlpha=ga*.20;curve(g,n,A*s,o);g.stroke()}g.restore()}
 if(A>2)for(const s of[-1,1]){curve(g,n,A*s,o);g.strokeStyle='#ffdf9b';g.globalAlpha=ga*vis;g.lineWidth=2.8;g.stroke()}
 const h=o.hot||0,inst=A*sin(TAU*17*(o.t||0)+PI/2);curve(g,n,inst,o);if(vis<1||h>.05)halo(g,(1-vis)*1.5+3.2*h,ga);g.globalAlpha=ga*lerp(1,.8,vis);g.strokeStyle=o.col??'#fffaf0';g.lineWidth=lw*(1+.9*h);g.stroke();g.globalAlpha=ga}

// ------------------------------------------------------------------ KINH as six stems
export const K={cap:800,base:868};
const S=()=>K.cap/G.cap,IDX={K:[[0,2]],I:[[0,2]],N:[[0,11],[5,6]],H:[[0,2],[5,6]]},gl=(ch,wg)=>outline(ch,G.cap,{wd:0,wg,step:1e9})[0];
let LT;export const letters=()=>LT??=(()=>{const L=layout('KINH',K.cap,{al:.5});return L.map(l=>{const c=gl(l.c,1),s=S();return{c:l.c,x:960+l.x,st:IDX[l.c].map(([a,b])=>[960+l.x+c[a][0]*s,960+l.x+c[b][0]*s])}})})();
export const stems=()=>letters().flatMap(l=>l.st.map(s=>(s[0]+s[1])/2));
// one letter: wg weight, sw stem width factor of the black stem, ys vertical stretch about cap fraction c, un 0..1 = how far arms / diagonal / bar have unfolded from the stems, dy
export function letter(g,i,o){const l=letters()[i],s=S(),p=gl(l.c,o.wg),kn=[],un=o.un??1,ys=o.ys??1;IDX[l.c].forEach(([a,b],k)=>{const[A,B]=l.st[k],m=(A+B)/2,h=(B-A)/2*(o.sw??1);kn.push([p[a][0],m-h],[p[b][0],m+h])});
 const X=x=>{for(let k=0;k<kn.length-1;k++)if(k==1?x<kn[2][0]:x<=kn[k+1][0]){const[a,b]=[kn[k],kn[k+1]];let t=(x-a[0])/(b[0]-a[0]||1);if(k==1)t*=un;return a[1]+(b[1]-a[1])*t}const e=kn[kn.length-1];return e[1]+(x-e[0])*s*un};
 const c=-(o.c??.45)*G.cap,Y=y=>K.base+s*(c+(y-c)*ys)+(o.dy||0);let bar=null;if(l.c=='H'&&un<1){const m=(p[3][1]+p[9][1])/2;bar=[3,4,9,10];p.forEach((q,j)=>{if(bar.includes(j)||(j==12&&0))p[j]=[q[0],m+(q[1]-m)*un*un]})}
 const xs=o.xs??1,xm=(l.st[0][0]+l.st[l.st.length-1][1])/2;p.forEach((q,j)=>{const x=xm+(X(q[0])-xm)*xs,y=Y(q[1]);j?g.lineTo(x,y):g.moveTo(x,y)});g.closePath()}

// ------------------------------------------------------------------ scene
const WORDS=[['1956'],['HÀ','NỘI'],['MỘT','SỢI','DÂY'],['KINH','TẾ','QUỐC','DÂN']],AMP=[425,400,345,290],FIT=[.81,.84,.83,.83],LEN=[1990,1908,1866,1836],PU=[.5,.27,.17,.13];
export const strings=[4,4+1/3,4+2/3,5,5+1/3,5+2/3];
const tri=1/3,BEND=300;
export default eng=>({b0:0,b1:8,N:b=>b<.1?14:(b>3.35&&b<4.15)?24:b>7.66?26:b>5.7&&b<6.1?18:b>6.7?18:14,draw(b,e){const g=e.g;
 if(b<4)A1(g,b,e);else if(b<6)A2a(g,b,e);else A2b(g,b,e);return 0}});

function A1(g,b,e){const i=min(3,Math.floor(b)),t=b-i;LX=LEN[i];g.fillStyle=C.night;g.fillRect(0,0,1920,1080);e.post.bloom=0;e.post.vg=.24;
 // amplitude: released at full, breathes on the triplets, then collapses into the line
 const c0=i==3?.5:.55,c1=i==3?.93:.84,col=E.io3(ph(t,c0,c1));let A=AMP[i]*(1-.10*(1-exp(-5*t)))*(1+.022*kick(b,[i+tri,i+2*tri],9))*(1-col);
 if(i)A*=lerp(.3,1,E.o3(clamp(t/.05)))*(1+.05*exp(-t*14)*cos(t*40));else A*=1+.012*cos(t*30)*exp(-6*t);
 // anticipation: the next pluck is pinched up, held, let go
 const q=ph(t,.80,.985),h=i<3?-165*E.io3(q)*(1-.0*q):0;
 const hot=exp(-pow((t-c1+.02)/.07,2))*.9+.6*exp(-t*16);
 // camera: punch on the pluck, slow push during the ring
 let z=1+.055*exp(-t*9)*(i?1:.0)+.03*t,rot=0,px=960,py=540;
 if(i==3){const p=ph(b,3.36,4);rot=PI/2*(E.i3(p)*.55+.45*pow(p,2.1))-.045*sin(PI*clamp(p/.42))*(p<.42?1:0);const x0=stems()[0];px=x0;z=1+.05*exp(-t*9)*(1-p)+.03*(t-p*t)}
 g.save();if(i==3){g.translate(px,py);g.rotate(rot);g.scale(z,z);g.translate(960-px,0)}else{g.translate(960,540);g.scale(z,z)}
 vib(g,{n:i+1,A,t:t*BEAT,sh:t*2.6,hot,P:A>2.5?wordPath(WORDS[i],A,AMP[i],FIT[i],1):null,tent:h?{u:PU[min(3,i+1)],h}:null,M:26,lw:4.6*(i==3?1+2.6*pow(ph(b,3.42,3.98),1.3)*(1-ph(b,3.985,4)):1)});g.restore()}

// strings land one per triplet on the stems of KINH; each peels off its neighbour, is pulled aside, let go on the beat: a wide lens of light that lights the stage
const PULL=96,lens=(g,c,a)=>{const S=samp(1);g.beginPath();for(const[u,v]of S)g.lineTo((u-.5)*LX,c*sin(PI*u)+a*v);for(let i=S.length-1;i>=0;i--)g.lineTo((S[i][0]-.5)*LX,c*sin(PI*S[i][0])-a*S[i][1]);g.closePath()};
function A2a(g,b,e){LX=2000;g.fillStyle=C.night;g.fillRect(0,0,1920,1080);e.post.bloom=0;e.post.vg=.24;const X=stems();
 const fall=ph(b,5.70,6),ys=exp(log(16)*(1-pow(fall,1.7))),sw=lerp(.035,1,E.i3(ph(b,5.68,5.95))),un=E.i2(ph(b,5.80,6)),gone=1-ph(b,5.74,5.92);
 const settle=t=>.04*exp(-8*t)*sin(t*22),st=strings.map((T0,k)=>{const t=b-T0,r=t<0?0:E.o3(clamp(t/.05)),A=t<0?0:PULL*exp(-1.75*t),p=ph(t,-.23,0);return{t,k,A:A*(k?r:lerp(.35,1,r)),bow:k?(t<0?-PULL*sin(PI*pow(p,.8)*.5)*p:-A*(1-r)):0,x:k&&t<0?lerp(X[k-1],X[k],pow(p,2.3)):X[k],on:t>=(k?-.23:0)}});
 // the stage: every string that sounds leaves its light in the room
 g.save();g.globalCompositeOperation='lighter';for(const s of st)if(s.t>=0){const q=(.30+.70*exp(-2.4*s.t))*gone,w=620,gr=g.createLinearGradient(s.x-w,0,s.x+w,0);for(let i=0;i<=12;i++){const u=i/6-1,v=pow(cos(u*PI/2),2.6);gr.addColorStop(i/12,`rgba(11,74,170,${(.26*q*v).toFixed(4)})`)}g.fillStyle=gr;g.fillRect(s.x-w,0,2*w,1080)}g.restore();
 if(gone>0)for(const s of st){if(!s.on)continue;const hot=s.t>=0?exp(-5*s.t):0;let sym=0;for(let j=s.k+1;j<6;j++)if(st[j].t>0)sym+=9/(j-s.k)*exp(-4*st[j].t);
  g.save();g.translate(s.x,540);g.rotate(PI/2+(s.k==0&&s.t>=0?settle(s.t):0));const A=(s.A+sym)*gone;
  if(s.t>=0){g.save();g.globalCompositeOperation='lighter';const L=(.20+.80*exp(-2.1*s.t))*gone;for(let i=16;i>0;i--){const f=i/16;lens(g,-s.bow,(A*1.35+34)*f);g.fillStyle=`rgba(255,${(142+68*(1-f))|0},${(12+38*(1-f)*(1-f))|0},${(L*(.030+.050*(1-f))).toFixed(4)})`;g.fill()}g.restore()}
  vib(g,{n:1,A,t:s.t*BEAT,sh:s.t*3,hot:hot*.8,M:15,lw:s.t<0?4.8+9*ph(s.t,-.23,-.08):4.8+4*hot,glw:1.5,bow:-s.bow,haze:s.t<0?0:.95*(1-exp(-4.2*s.t))});g.restore()}
 if(b>5.68){g.beginPath();for(let i=0;i<4;i++)letter(g,i,{wg:lerp(0,1,ph(b,5.7,5.98)),sw,ys,un,c:.45});g.fillStyle=C.white;g.fill()}
}
const HED=[[7,[-1,1,-1,1]],[7+tri,[1,-1,1,-1]],[7+2*tri,[-1,1,1,-1]]];
function caption(g,x,y,col,ys){g.save();g.translate(x,y);g.scale(1,ys);const w=serif(g,'kinh',0,0,80,col,{w:700});serif(g,'(dt.) sợi dọc trên khung cửi',w+24,0,80,col,{w:430});g.restore()}
const SLOT=902;
function A2b(g,b,e){LX=2000;const t=b-6,X=stems();g.fillStyle=C.paper;g.fillRect(0,0,1920,1080);e.post.vg=.16;e.post.bloom=0;
 // the whip at the end: the crossbar of the H shoots right, we fall into it until it is the whole field
 const w=ph(b,7.73,8),bar={y0:0,y1:0};{const s=S(),p=gl('H',1);bar.y0=K.base+s*p[3][1];bar.y1=K.base+s*p[9][1]}
 const by=(bar.y0+bar.y1)/2,Z=exp(log(8.4)*pow(w,2.6)),cx=lerp(960,letters()[3].st[1][1],E.ioS(clamp(w*1.6)))+3400*pow(w,3.2),cy=lerp(540,by,E.io3(clamp(w*1.25)));
 const push=1+.018*E.o2(clamp(t/1.7)),shk=14*exp(-7*t)*cos(t*38);
 g.save();g.translate(960,540+shk);g.scale(Z*push,Z*push);g.translate(-cx,-cy);
 // warp threads run through every stem, still quivering from the hit
 const lim=lerp(K.base-12,SLOT,HED.reduce((m,[T])=>max(m,sin(PI*ph(b,T-.25,T+.10))),0));
 X.forEach((x,k)=>{const A=26*exp(-3.4*t)*(k%2?1:-1)+HED.reduce((s,[T])=>s+(b>T?12*exp(-7*(b-T)):0),0)*(k%2?-1:1);g.save();g.beginPath();g.rect(-400,-900,2720,900+lim);g.clip();g.translate(x,540);g.rotate(PI/2);curve(g,1,A*cos(t*52+k),{});g.strokeStyle=C.blue;g.lineWidth=3.2;g.stroke();g.restore()});
 const sq=t<.6?-.13*exp(-8.5*t)*cos(t*27):0;
 const path=()=>{g.beginPath();for(let i=0;i<4;i++){let dy=0,ys=1+sq,P=1040;for(const[T,d]of HED){const p=ph(b,T-.27,T);if(p>0&&p<1){dy=d[i]*P*pow(p,2.4);ys*=1+.35*sin(PI*p)*p}else if(b>=T&&b<T+.3){const q=b-T;dy+=d[i]*34*exp(-11*q)*sin(q*34);ys*=1-.05*exp(-10*q)}}
  for(const k of dy?[-1,0,1]:[0]){const D=dy+k*P;if(D>-1100&&D<1150)letter(g,i,{wg:1,ys,c:.0,dy:D,xs:1-sq*.35})}}};
 const cap=ph(b,6.0,6.17),cy0=996,ys=cap<=0?0:exp(log(14)*(1-E.o3(cap)));
 if(ys&&b<6.5)caption(g,letters()[0].st[0][0]-2,cy0,C.navy,ys);path();g.fillStyle=C.blue;g.fill();
 // the strip of paper with the caption lies over the loom: letters going down slide behind it
 if(b>=6.5){const sh=HED.reduce((m,[T])=>max(m,sin(PI*ph(b,T-.24,T+.06))),0);if(sh>0){const gr=g.createLinearGradient(0,SLOT-26,0,SLOT);gr.addColorStop(0,'rgba(6,13,31,0)');gr.addColorStop(1,`rgba(6,13,31,${(.30*sh).toFixed(3)})`);g.fillStyle=gr;g.fillRect(-400,SLOT-26,2720,26)}
  g.fillStyle=C.paper;g.globalAlpha=ph(b,6.5,6.7);g.fillRect(-400,SLOT,2720,700);g.globalAlpha=1;if(ys&&w<.8)caption(g,letters()[0].st[0][0]-2,cy0,C.navy,ys)}
 if(w>0){const x0=letters()[3].st[0][1],x1=x0+20000*pow(w,2.2)+60*w;const gr=g.createLinearGradient(x0,0,x0+500,0);gr.addColorStop(0,C.blue);gr.addColorStop(.35,C.red);g.fillStyle=gr;g.fillRect(x0-2,bar.y0,x1-x0,bar.y1-bar.y0);
  // the bar is made of threads: they are the river of the next scene
  g.strokeStyle=C.white;const n=30,H=1080/8.4;for(let i=0;i<n;i++){const y=by-H/2+(i+.5)/n*H;g.globalAlpha=E.i2(ph(w,.55,1))*.9;g.lineWidth=2.4/8.4;g.beginPath();g.moveTo(x0+420,y);g.lineTo(x1,y);g.stroke()}g.globalAlpha=1}
 g.restore()}
