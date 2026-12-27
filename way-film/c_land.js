// 28-33 the land is a sleeping, breathing body: tea hills = a back, rice terraces = the ribs of a flank, a river of light = its blood.
import {T,C,E,lin,mixc,clamp,lerp,ph,rnd,noise1,mesh,solid,spring,paintTex,SRGB_GLSL} from './engine.js';
import {rng,scatter,warmMist} from './kit.js';
import {cm,ss,kf,crv,N0,leafTex} from './c_lib.js';
import {Forest,atlas,MIST} from './c_trees.js';
import {flock,veil} from './c_sky.js';
import {word,drop,glide,leap} from './c_word.js';
const {sin,cos,PI,abs,max,min,floor,hypot,sqrt,exp,pow,tan,sign}=Math;
const cu=(x,k)=>crv(x,k.map(([a,v])=>[a,[v]]))[0],g2=(x,z,a,b)=>exp(-(x*x)/(a*a)-(z*z)/(b*b));
// ---------------------------------------------------------------- A: a back, face down. v = distance from the waist towards the head (v=-z)
const WI=[[-34,27],[-12,21],[4,18],[18,25],[32,36],[42,38],[50,27],[56,11],[60,9]],HI=[[-34,8],[-12,6.5],[4,6.2],[18,7.6],[32,9.6],[42,9.6],[50,7.6],[57,5.6],[62,5]];
const HA=(x,z)=>{const v=-z,W=cu(v,WI),hz=cu(v,HI),q=abs(x)/W;let h=q<1?hz*pow(1-pow(q,2.6),.55):0;const k=clamp(h/3);
 for(const s of[-1,1]){const dx=(x*s-12.5)*cos(.30)-(v-28)*sin(.30),dz=(x*s-12.5)*sin(.30)+(v-28)*cos(.30);const e=hypot(dx/7.8,dz/11.5);h+=k*3.5*(1-ss(.35,1.12,e))+k*.9*g2(dx+5.0,dz-1,1.6,9)}
 const sh=(1-ss(27,37,abs(x)))*ss(33,40,v)*(1-ss(45,53,v));h=lerp(h,max(h,11.6),sh);                                       // the line of the shoulders: the words stand on it
 h-=k*(2.5*exp(-(x*x)/6.2))*(1-ss(50,57,v))-k*.66*exp(-(x*x)/1.3)*(.5+.5*cos(v*2*PI/3.6))*ss(54,44,v);h+=k*1.1*g2(abs(x)-5.2,v-4,2.6,20);
 const hd=hypot(x/10.5,(v-72)/11.5);if(hd<1)h=max(h,11.5*pow(1-hd*hd,.55));return max(h,0)};
// ---------------------------------------------------------------- B: a flank lying across our way, from the hip (left) to the shoulder (right). Six ribs run down from the crest; terraces follow them
const ZB=-104,LB=64,CR=26;const HB=(x,z)=>{const t=(ZB-z)/LB,cr=CR+9*ss(46,86,-x)+8*ss(48,84,x);if(t<=0)return 0;if(t>1)return cr*(1-ss(.10,.62,t-1));
 const X=x-15*pow(1-t,1.5)+3,rb=pow(.5+.5*cos(X*2*PI/14.2),.85);return cr*(1-pow(1-t,1.55))+5.4*rb*ss(.05,.26,t)*(1-ss(.70,.99,t))};
// ---------------------------------------------------------------- C: the waist. Hips to the left and right, the river between them
const RX=z=>4*sin((z+300)*.030)*ss(-300,-340,z);
const RW=z=>cu(z,[[-200,16],[-235,31],[-275,33],[-300,25],[-330,8],[-362,7.5],[-400,17],[-440,26]]);
const HC=(x,z)=>{const d=x-RX(z),a=abs(d)-RW(z),hp=g2(z+342,0,46,1);return-1.4+1.6*ss(-1.5,1.2,a)+(6+17*hp)*ss(1,30,a)*(1-.30*ss(38,80,a))+1.6*(N0().at(x*.014+.4,z*.014)-.3)*ss(2,16,a)};
export const H=(x,z)=>z>-92?HA(x,z):z>-200?HB(x,z)*1:HC(x,z);
// ---------------------------------------------------------------- breathing: the same rule for vertices, trees, words, camera
export const breath=b=>{const one=(t,a=1)=>t<0?0:t<.75?a*E.ioS(t/.75):t<1.45?a*(1-E.ioS((t-.75)/.7)):0;return one(b-28.02)+one(b-29.52)+(b>31?one(b-31.02,.7)*(1-ss(31.8,32.1,b)):0)+1.7*E.ioS(ph(b,31.75,32.48))};
const BR='uniform float uBr;vec3 br(vec3 p){float k=smoothstep(.5,8.,p.y),w=smoothstep(-95.,-108.,p.z)*smoothstep(-200.,-190.,p.z);return vec3(p.x*(1.+(.030+.050*w)*uBr*k),p.y*(1.+(.24-.12*w)*uBr*k),p.z);}'.replace('smoothstep(-95.,-108.,p.z)','(1.-smoothstep(-108.,-95.,p.z))');
const br=(p,B)=>{const k=ss(.5,8,p[1]),w=(1-ss(-108,-95,p[2]))*ss(-200,-190,p[2]);return[p[0]*(1+(.030+.050*w)*B*k),p[1]*(1+(.24-.12*w)*B*k),p[2]]};
function grid(x0,x1,z0,z1,nx,nz,h,f){const pos=[],nor=[],a=[],ix=[];for(let j=0;j<=nz;j++)for(let i=0;i<=nx;i++){const x=lerp(x0,x1,i/nx),z=lerp(z0,z1,j/nz),e=.12,y=h(x,z),gx=(h(x+e,z)-h(x-e,z))/(2*e),gz=(h(x,z+e)-h(x,z-e))/(2*e),l=hypot(gx,1,gz);pos.push(x,y,z);nor.push(-gx/l,1/l,-gz/l);a.push(...f(x,y,z,gx,gz));if(i<nx&&j<nz){const q=j*(nx+1)+i;z1<z0?ix.push(q,q+1,q+nx+1,q+1,q+nx+2,q+nx+1):ix.push(q,q+nx+1,q+1,q+1,q+nx+1,q+nx+2)}}
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(pos,3));g.setAttribute('normal',new T.Float32BufferAttribute(nor,3));g.setAttribute('uv',new T.Float32BufferAttribute(new Float32Array(pos.length/3*2),2));g.setAttribute('aA',new T.Float32BufferAttribute(a,4));g.setIndex(ix);return g}
// real steps: every triangle of the smooth slope is cut along the contour lines; treads are flat, risers vertical. aA = (type 0 tread 1 riser, place on the tread 0 outer edge..1 inner, step number, smooth height)
function steps(x0,x1,z0,z1,nx,nz,h,dh){const pos=[],nor=[],a=[],V=[];for(let j=0;j<=nz;j++)for(let i=0;i<=nx;i++){const x=lerp(x0,x1,i/nx),z=lerp(z0,z1,j/nz);V.push([x,z,h(x,z)+.0007])}
 const tri=(p,q,r,n,t)=>{for(const v of[p,q,r]){pos.push(v[0],v[1],v[2]);nor.push(...n);a.push(t,v[3],v[4],v[5])}};
 const cut=(P,l,up)=>{const o=[];for(let i=0;i<P.length;i++){const p=P[i],q=P[(i+1)%P.length],a=up?p[2]>=l:p[2]<=l,b=up?q[2]>=l:q[2]<=l;if(a)o.push(p);if(a!=b){const s=p[2]<q[2]?[p,q]:[q,p],t=(l-s[0][2])/(s[1][2]-s[0][2]),e=[lerp(s[0][0],s[1][0],t),lerp(s[0][1],s[1][1],t),l];e.e=1;o.push(e)}}return o};
 const T3=(A,B,Q)=>{const lo=min(A[2],B[2],Q[2]),hi=max(A[2],B[2],Q[2]);for(let k=floor(lo/dh);k<=floor(hi/dh);k++){let P=[A,B,Q];if(lo<k*dh)P=cut(P,k*dh,true);if(hi>(k+1)*dh)P=cut(P,(k+1)*dh,false);if(P.length<3)continue;const y=k*dh,v=P.map(p=>[p[0],y,p[1],(p[2]-y)/dh,k,p[2]]);for(let i=1;i<v.length-1;i++)tri(v[0],v[i],v[i+1],[0,1,0],0);
   if(lo<k*dh){const e=P.filter(p=>abs(p[2]-k*dh)<1e-6&&p.e);if(e.length>=2){const[p,q]=e,ex=.13,gx=(h(p[0]+ex,p[1])-h(p[0]-ex,p[1])),gz=(h(p[0],p[1]+ex)-h(p[0],p[1]-ex)),l=hypot(gx,gz)||1,n=[-gx/l*.96,.28,-gz/l*.96],y1=y-dh-.03;const a1=[p[0],y+.004,p[1],0,k,y],b1=[q[0],y+.004,q[1],0,k,y],a0=[p[0],y1,p[1],1,k,y1],b0=[q[0],y1,q[1],1,k,y1];tri(a1,b1,a0,n,1);tri(b1,b0,a0,n,1)}}}};
 for(let j=0;j<nz;j++)for(let i=0;i<nx;i++){const q=j*(nx+1)+i,A=V[q],B=V[q+1],D=V[q+nx+1],F=V[q+nx+2];T3(A,D,B);T3(B,D,F)}
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(pos,3));g.setAttribute('normal',new T.Float32BufferAttribute(nor,3));g.setAttribute('uv',new T.Float32BufferAttribute(new Float32Array(pos.length/3*2),2));g.setAttribute('aA',new T.Float32BufferAttribute(a,4));return g}
// ---------------------------------------------------------------- the dawn of H2 seen from low above the land: same sky, mountains now rise over the horizon, a gap in the middle for the sun
const BW=2880,BH=1200,BY=760,BF=1483;const BGC='#E9B988';
const backdrop=()=>paintTex(BW,BH,g=>{const cx=BW/2;let q=g.createLinearGradient(0,BY-600,0,BY);[[0,'#0E2E36'],[.42,'#23565F'],[.66,'#4F807F'],[.80,'#C9A079'],[.90,'#F2AE70'],[1,'#FFD08A']].forEach(c=>q.addColorStop(...c));g.fillStyle='#0E2E36';g.fillRect(0,0,BW,BH);g.fillStyle=q;g.fillRect(0,BY-600,BW,1200);
 const sy=BY-34,r=66;let w=g.createRadialGradient(cx,sy,r*.8,cx,sy,r*8);w.addColorStop(0,'rgba(255,214,120,.80)');w.addColorStop(.2,'rgba(255,186,96,.34)');w.addColorStop(1,'rgba(255,150,80,0)');g.fillStyle=w;g.fillRect(0,0,BW,BH);w=g.createRadialGradient(cx,sy,0,cx,sy,r);w.addColorStop(0,'#FFFDF0');w.addColorStop(.7,'#FFEFB0');w.addColorStop(1,'#FFD056');g.fillStyle=w;g.beginPath();g.arc(cx,sy,r,0,7);g.fill();
 [['#6F9A92',150,.0019,3.1,.16,26],['#3F7670',112,.0031,7.7,.13,30],['#245650',66,.0052,12.4,.10,34]].forEach(([c,a,f,s,gap,j],k)=>{const top=i=>{const u=(i-cx)/BW,o=ss(gap*.35,gap*2.0+.05,abs(u));return BY+6+k*7-a*o*(.45+.62*noise1(i*f,s)+.22*noise1(i*f*3.1+4,s))-j*.35*abs(noise1(i*.021+k,s+3))*o-(k==2?5:3)*abs(noise1(i*.11,s+8))*o};const m=g.createLinearGradient(0,BY-a*1.05,0,BY+26);m.addColorStop(0,c);m.addColorStop(.42,c);m.addColorStop(1,BGC);g.fillStyle=m;g.beginPath();g.moveTo(0,BH);for(let i=0;i<=BW;i+=3)g.lineTo(i,top(i));g.lineTo(BW,BH);g.fill();
  w=g.createRadialGradient(cx,BY,0,cx,BY,520);w.addColorStop(0,'rgba(255,200,120,.40)');w.addColorStop(1,'rgba(255,190,110,0)');g.save();g.beginPath();g.moveTo(0,BH);for(let i=0;i<=BW;i+=3)g.lineTo(i,top(i));g.lineTo(BW,BH);g.clip();g.fillStyle=w;g.fillRect(0,0,BW,BH);g.restore()});
 g.fillStyle=BGC;g.fillRect(0,BY+26,BW,BH)});
export default function land(eng){const sc=new T.Scene(),A=atlas(eng.R),R=rng(23),N=N0(),U={uBr:{value:0},uT:{value:0},uMist:{value:1},uMh:{value:2.0},uMistC:{value:lin('#F3D9B0')},tN:{value:N.tex},tLeaf:{value:leafTex()},uPu:{value:0},uLv:{value:0}};
 const DEC='uniform sampler2D tN,tLeaf;uniform float uT,uMist,uMh,uPu,uLv;uniform vec3 uMistC;varying vec4 vA;'+BR,VERT='P=br(p);N=nn;vA=aA;vL=p;',VD='attribute vec4 aA;',MS=h=>`${MIST(h)}c=mix(c,uMistC*mg,m);`;
 // tea: rows follow the body; where they would drift apart every row forks into two. aA = (row field, its gradient x,z, amount of tea)
 const RF=(x,z)=>HA(x,z)*1.05-.42*abs(x)-.02*z,tm=(x,z)=>ss(1.4,3.0,HA(x,z))*(1-ss(-60,-64,z));
 const tea=mesh(grid(-56,56,34,-92,170,180,HA,(x,y,z)=>{const e=.15;return[RF(x,z),(RF(x+e,z)-RF(x-e,z))/(2*e),(RF(x,z+e)-RF(x,z-e))/(2*e),tm(x,z)]}),cm({uniforms:U,decl:DEC,vdecl:VD,vert:VERT,side:T.DoubleSide,frag:`float g=max(length(vA.yz),.03),k=exp2(floor(log2(.95/g))),w=fwidth(vA.x)*k,fd=1.-smoothstep(.22,.62,w),r=fract(vA.x*k),s=sin(3.14159*r),hb=pow(s,.5);vec2 gr=vA.yz/g;float sl=(r-.5)*2.;
vec3 lf=texture2D(tLeaf,vL.xz*.62).rgb,l2=texture2D(tLeaf,vL.xz*.21+.4).rgb;vec4 nz=texture2D(tN,vL.xz*.033);float tea=vA.w;
vec3 n1=normalize(n+vec3(gr.x,0.,gr.y)*sl*abs(sl)*1.25*fd*tea+(vec3(lf.r,.5,lf.g)-.5)*.42);float gap=mix(.72,smoothstep(.02,.42,s),fd);
vec3 top=mix(vec3(.075,.20,.028),vec3(.30,.47,.065),smoothstep(.22,.88,lf.r*.45+l2.r*.25+nz.r*.45)),alb=mix(vec3(.020,.050,.016),top*(.62+.62*lf.r),gap);float pth=min(abs(vL.x+11.+6.*sin(vL.z*.105)+2.*sin(vL.z*.31)),abs(vL.x-9.-5.*sin(vL.z*.085+2.)));alb=mix(alb,vec3(.46,.31,.16)*(.8+.4*nz.a),smoothstep(.34,.20,pth)*tea);
alb=mix(mix(vec3(.018,.055,.020),vec3(.055,.12,.035),nz.r),alb,tea);c=lit(vP,n1,V,alb,mix(.45,1.,gap),.22);float bk=max(dot(-V,uL),0.);c+=top*vec3(1.3,1.15,.35)*uKeyC*uKey*tea*gap*pow(1.-max(dot(n1,V),0.),2.)*(.10+.7*bk*bk)*sh(uML,tL,vP+n*uB.x*2.5,.003)*lf.r;${MS('vL.y+.3')}`}));
 // terraces: water steps mirror the bright sky, some are young rice, every step has a green rim
 const ter=mesh(steps(-78,78,ZB+2,ZB-LB-2,156,78,HB,1.12),cm({uniforms:U,decl:DEC,vdecl:VD,vert:VERT,side:T.DoubleSide,frag:`vec4 nz=texture2D(tN,vL.xz*.045),n3=texture2D(tN,vL.xz*.31);float id=fract(sin(vA.z*12.9898)*43758.5453),pat=fract(id+floor(texture2D(tN,vL.xz*.012+id*.37).r*5.)*.37);vec3 lf=texture2D(tLeaf,vec2(vL.x+vL.z*.4,vL.y*1.3)*.42).rgb;
if(vA.x>.5){vec3 alb=mix(vec3(.17,.105,.045),vec3(.14,.27,.045),smoothstep(.20,.62,nz.r+.45*lf.r-.12))*(.55+.75*lf.r);c=lit(vP,n,V,alb,.75+.25*(1.-vA.y),.35);}
else{float bund=smoothstep(.17,.10,vA.y),rice=step(.70,pat);vec3 g1=mix(vec3(.16,.33,.04),vec3(.46,.55,.08),nz.g)*(.6+.7*n3.a);c=lit(vP,n,V,g1,1.,.35)+g1*uKeyC*uKey*.35*pow(max(dot(-V,uL),0.),2.);
if(rice<.5){vec3 nn=normalize(vec3((n3.r-.5)*.035,1.,(n3.b-.5)*.035)),r=reflect(-V,nn);float f=.52+.48*pow(1.-max(dot(nn,V),0.),2.);vec3 sky=mix(vec3(1.02,.74,.44),vec3(.24,.50,.55),smoothstep(.06,.60,r.y+.10*(nz.r-.5)))*1.12+uSunC*1.3*pow(max(dot(r,uSun),0.),24.);float sp=smoothstep(.50,.9,n3.a)*smoothstep(.70,.45,pat);c=mix(vec3(.050,.045,.028),sky,f);c=mix(c,lit(vP,n,V,g1,1.,.3),sp*.30);}
c=mix(c,lit(vP,n,V,vec3(.16,.26,.05)*(.6+.6*lf.r),1.,.3),bund);}
${MS('vL.y-.2')}`}));
 // valley of the river
 const wood=`vec4 nz=texture2D(tN,vL.xz*.04),n3=texture2D(tN,vL.xz*.23);vec3 lf=texture2D(tLeaf,vL.xz*.10).rgb;vec3 alb=mix(vec3(.016,.055,.020),vec3(.060,.135,.032),nz.r*.6+n3.r*.35)*(.55+.8*lf.r);`;
 const val=mesh(grid(-110,110,-196,-450,130,150,HC,(x,y,z)=>[abs(x-RX(z))-RW(z),0,0,0]),cm({uniforms:U,decl:DEC,vdecl:VD,vert:VERT,side:T.DoubleSide,frag:wood+`alb=mix(vec3(.50,.36,.21)*(.7+.5*n3.a),alb,smoothstep(.6,2.2,vA.x+1.6*(nz.g-.5)));c=lit(vP,n,V,alb,.9,.25);${MS('vL.y+.2')}`}));
 const base=mesh(grid(-230,230,60,-470,60,90,(x,z)=>z<-196&&abs(x)<104?-6:-.6+2.4*(N.at(x*.009,z*.009)-.35)*ss(40,110,abs(x))+26*ss(80,190,abs(x))*(.3+.7*N.at(x*.006+.3,z*.006)),()=>[0,0,0,0]),cm({uniforms:U,noShadow:true,decl:DEC,vdecl:VD,vert:VERT,side:T.DoubleSide,frag:wood+`c=lit(vP,n,V,alb,.9,.25);${MS('vL.y+.2')}`}));
 const rv=grid(-46,46,-196,-450,24,170,()=>0,(x,y,z)=>[x,0,0,0]);
 const riv=mesh(rv,cm({uniforms:U,noShadow:true,mat:{transparent:true},decl:DEC,vdecl:VD,vert:'P=vec3(p.x,uLv,p.z);N=nn;vA=aA;vL=p;',frag:`float fl=uT*.5;vec4 a=texture2D(tN,vec2(vL.x*.030,vL.z*.020-fl*.30)),b=texture2D(tN,vec2(vL.x*.11+.3,vL.z*.06-fl*.8)),d=texture2D(tN,vec2(vL.x*.33,vL.z*.15+fl*.9));float nr=smoothstep(60.,8.,dist);vec3 nn=normalize(vec3((a.r+b.r-1.)*.13+(d.r-.5)*.10*nr,1.,(a.b+b.b-1.)*.13+(d.b-.5)*.10*nr)),r=reflect(-V,nn);float fr=pow(1.-max(dot(nn,V),0.),3.);
vec3 sky=mix(vec3(1.0,.70,.38),vec3(.030,.155,.175),smoothstep(.02,.30,r.y));float sp=pow(max(dot(normalize(vec3(r.x,max(r.y,.01),r.z)),uSun),0.),70.);c=mix(vec3(.010,.060,.064),sky,.25+.75*fr);c+=vec3(1.,.72,.34)*sp*1.5;
float mid=exp(-pow(vL.x/(3.+.10*max(-vL.z-250.,0.)*0.+9.),2.));float ph0=-vL.z*.013-uPu,q=fract(ph0);float pl=smoothstep(0.,.05,q)*exp(-q*9.)+.60*smoothstep(.20,.25,q)*exp(-max(q-.24,0.)*11.);float net=smoothstep(.50,.80,b.g*.7+a.r*.45);c+=vec3(1.,.42,.14)*pl*(.30+.9*net)*(.35+.65*mid)*1.25;${MS('.35')}`,alpha:'mix(.72,.97,fr)'}));
 // sky picture, mapped by direction
 const tB=backdrop(),bk=mesh(new T.SphereGeometry(1,40,24),cm({side:T.BackSide,noShadow:true,nofog:true,uniforms:{tB:{value:tB},uLift:{value:0}},mat:{depthWrite:false},decl:'uniform sampler2D tB;uniform float uLift;'+SRGB_GLSL,vert:'P=p*200.+cameraPosition;N=vec3(0.,1.,0.);',frag:`vec3 d=-V;float k=${BF}./max(-d.z,.05);vec2 q=vec2(${BW/2}.+d.x*k,${BY}.-(d.y-uLift)*k);c=toLin(texture2D(tB,vec2(q.x/${BW}.,1.-clamp(q.y,2.,${BH-3}.)/${BH}.)).rgb);`}));bk.renderOrder=9;
 // ---- trees, always kept out of the sight line to the words
 const F=new Forest(11000,A,{cut:900,near:1,mist:1,mh:2,abs:1});F.U.uMistC=U.uMistC;F.U.uMist=U.uMist;F.U.uT=U.uT;F.U.uMh=U.uMh;const TP=[],G=['#17421D','#286126','#468431','#86A83C'],put=(x,z,s,k,v)=>{const i=floor(clamp(v)*2.99);TP.push([x,H(x,z)-.12*s,z]);F.add(s,R()*6.28,k,mixc(G[i],G[i+1],clamp(v)*2.99-i).multiplyScalar(.75+.45*R()),.9+.35*R())};
 for(const[x,v]of scatter(150,130,1.25,()=>true,5)){const X=x-75,Z=36-v;if(Z<-92)continue;const h=HA(X,Z),hair=hypot(X/10.6,(-Z-72)/11.6)<1.0;if(hair)put(X,Z,.95+.5*R(),R()<.5?0:R()<.6?1:3,.02+.25*R());else if(h<1.2)put(X,Z,.8+.6*R()*R()+.2*N.at(X*.03,Z*.03),R()<.35?1:R()<.55?0:floor(R()*7.9),.1+.8*N.at(X*.02,Z*.02)*R());else if(h>3&&Z>-22&&abs(X)>7&&R()<.012)put(X,Z,.55+.35*R(),R()<.6?1:2,.55+.3*R())}
 for(const[x,v]of scatter(210,100,1.7,()=>true,6)){const X=x-105,Z=-94-v;if(Z<-192)continue;const t=(ZB-Z)/LB;if(abs(X)>74||t<.03||t>1.12)put(X,Z,1.0+.8*R(),R()<.5?0:R()<.5?1:floor(R()*7.9),.1+.6*R()*N.at(X*.02,Z*.02));else if(t<.72&&R()<.010)put(X,Z,.8+.4*R(),R()<.5?1:5,.5)}
 for(const[x,v]of scatter(190,220,1.75,()=>true,7)){const X=x-95,Z=-200-v,a=abs(X-RX(Z))-RW(Z);if(a<1.6)continue;put(X,Z,.95+.75*R()*R()+.35*N.at(X*.03,Z*.03),a<6&&R()<.4?6:floor(R()*5.4),.08+.75*R()*N.at(X*.02,Z*.02))}F.build();
 // ---- pickers with their white hats on the rows, birds
 const hg=(()=>{const c=new T.ConeGeometry(.42,.26,10,1,true),b=new T.CylinderGeometry(.10,.20,.62,7);c.translate(0,.80,0);b.translate(0,.36,0);return[c,b]})(),PK=[];for(let i=0;i<22;i++){const x=(i%2?1:-1)*(5+15*rnd(i*3.1)),z=4-28*rnd(i*7.7);PK.push([x,HA(x,z),z])}
 const hats=hg.map((g,k)=>{const m=new T.InstancedMesh(g,cm({side:T.DoubleSide,vert:'P=(modelMatrix*instanceMatrix*vec4(p,1.)).xyz;N=mat3(instanceMatrix)*nn;',frag:`vec3 a=${k?'vec3(.16,.09,.16)':'vec3(.92,.80,.56)'};c=lit(vP,n,V,a,1.,.35)+a*.12;`}),PK.length);m.frustumCulled=false;return m});
 const FB=flock(46);sc.add(...hats,FB.me);
 // ---- the words
 const wd=(a,b,em,g=.32)=>{const w=s=>solid(s,em,.1,new T.MeshBasicMaterial(),{al:.5,tr:.012}).W,p=w(a),q=w(b),t=p+q+g*em;return[-t/2+p/2,t/2-q/2,-t/2+p+g*em/2]};
 const eA=10.2,eB=14.4,eC=11.4,xA=wd('lưng','đồi',eA),xB=wd('sườn','núi',eB),xC=wd('lòng','sông',eC,.40),lv=()=>U.uLv.value;
 const W=[word('lưng',eA,C.body,xA[0],11.55,-40.5),word('đồi',eA,C.nat,xA[1],11.55,-40.5),word('sườn',eB,C.body,xB[0],CR-.35,ZB-LB-1.2),word('núi',eB,C.nat,xB[1],CR-.35,ZB-LB-1.2),word('lòng',eC,C.body,xC[0],-.25,-282,0,{mirror:true,lv}),word('sông',eC,C.nat,xC[1],-.25,-282,0,{mirror:true,lv})];W.forEach(w=>sc.add(w.G));
 sc.add(tea,ter,val,base,riv,F.g,bk);tea.renderOrder=2;ter.renderOrder=2;val.renderOrder=3;base.renderOrder=4;riv.renderOrder=12;W[4].m.renderOrder=W[5].m.renderOrder=11;
 const VE=veil(paintTex(1920,1080,g=>warmMist(g,0)));sc.add(VE);
 // ---- the flight: z through time, everything else follows from the place
 const Z0=b=>{const seg=(t,L,z,ar,dr,t1,go)=>z-ar*(1-exp(-t*6.5))-dr*t/t1-go*pow(ph(t,t1,L),2.6);return b<29.5?seg(b-28,1.5,22,16,11,1.08,65):b<31?seg(b-29.5,1.5,-70,36,15,1.10,95):-216-20*(1-exp(-(b-31)*6.5))-13*E.ioS(ph(b,31,32.5))-1.2*ph(b,32.5,33)};
 const YK=[[30,17],[6,15.4],[-6,15.2],[-30,15.8],[-60,20],[-85,27],[-106,31.6],[-124,32],[-150,33.5],[-168,33.5],[-186,24],[-206,9],[-222,4.2],[-236,3.5],[-262,3.5]],PK2=[[30,-9],[6,-7.2],[-6,-7.2],[-40,-6],[-70,-8],[-104,-8.6],[-122,-8.6],[-150,-10],[-170,-17],[-190,-13],[-214,-6.2],[-236,-5.8],[-262,-5.2]],XK=[[30,0],[-6,0],[-40,xA[2]],[-75,2],[-106,0],[-126,0],[-168,xB[2]],[-200,2],[-232,0],[-262,0]];
 return{b0:28,b1:33,N:b=>(b>29.05&&b<29.62||b>30.55&&b<31.12)?28:16,scene:sc,ov:false,F,W,draw(b,e,s,N){const z=Z0(b),B=breath(b),z1=cu(z,YK),pi=cu(z,PK2)*PI/180;U.uBr.value=B;U.uT.value=(b-28);U.uPu.value=(b-31)*1.0+.86;U.uLv.value=.9*E.ioS(ph(b,31.75,32.48));
  const x=cu(z,XK),y=z1+(z>-200?.9*B:.75*B)+0,far=20;e.look([x,y,z],[x,y+far*tan(pi),z-far],50,{roll:kf(b,[[28,0],[28.9,.012],[29.35,.09,E.ioS],[29.7,0,E.o3],[30.5,-.012],[30.9,-.10,E.ioS],[31.2,0,E.o3]])});
  const k1=ss(-70,-100,-z*-1),wB=(1-ss(-104,-70,z))*ss(-205,-175,z);Object.assign(e.light,{dir:[lerp(-.58,-.84,wB),lerp(.36,.38,wB),lerp(-.72,-.40,wB)],soft:.05,key:2.6,sky:0,amb:.62,keyC:'#ffcf90',skyC:'#8fbcc4',bg:BGC,zen:'#2C6067',glow:.55,sunC:'#ffb85e',hf:[.0125,0,4.2],F:{x:0,y:z<-200?4:10,z:z<-200?z-46:z-34,r:46,d:90}});e.light.env=0;
  U.uMh.value=z<-200?1.7:2.4;TP.forEach((q,i)=>{const p=br(q,B);F.at3(i,p[0],p[1],p[2])});F.draw(e.cam,1158,s,N,{F:e.light.F,near:1e9,cut:64});
  const M=new T.Matrix4();hats.forEach(h=>{h.visible=z>-40;if(h.visible){PK.forEach((q,i)=>{const p=br(q,B);M.makeRotationY(i);M.setPosition(p[0],p[1]+.04*abs(sin(b*9+i)),p[2]);h.setMatrixAt(i,M)});h.instanceMatrix.needsUpdate=true}});
  // words: they grow out of the land on the beat, the marks follow one by one
  const up=(t,d=.026)=>i=>b<t?0:spring(b-t-d*i,11,7.5),MK=[()=>null,t=>t=='m'?drop(b,28.34,{y:1.1,r:.8}):glide(b,28.46,{x:1.5}),t=>glide(b,29.86,{x:-1.9,y:.5,r:1.6}),t=>drop(b,29.96,{y:1.3,r:-2.4,w:.35}),t=>leap(b,31.36),t=>glide(b,31.48,{x:1.6,y:1.0,r:.7,d:.30})];
  W.forEach((w,i)=>{const t=[28,28.05,29.5,29.55,31,31.05][i],on=b>=t-.001&&w.z<z+3;w.G.visible=on;if(!on)return;const p=i<4?br([w.x,w.y,w.z],B):[w.x,w.y,w.z];w.U.uWt.value=b-31;w.pose(i<4?p[1]-w.y:U.uLv.value,up(t),MK[i])});
  // egrets
  let f=0;for(let i=0;i<46;i++){const r=k=>rnd(i*4.1+k*2.7),g=i%3,t=b-28;const q=g==0?[-30+26*t+(r(1)-.5)*9,17.5+2.4*r(2)+.3*sin(b*7+i),-24-5*t+(r(3)-.5)*8]:g==1?[34-17*(b-29.5)+(r(1)-.5)*12,29+4*r(2)+.3*sin(b*7+i),-150+(r(3)-.5)*10]:[-34+16*(b-31)+(r(1)-.5)*12,7.5+4*r(2)+.3*sin(b*7+i),-300+(r(3)-.5)*12];const yw=g==1?PI/2:-PI/2;FB.set(f++,q[0],q[1],q[2],yw+.15*sin(b+i),0,.42+.15*r(4),r(5)*6.28,22+5*r(6))}FB.u.uT.value=b>32.5?32.5:b;FB.done(f);
  tea.visible=z>-90;ter.visible=z<-20&&z>-172;val.visible=riv.visible=z<-150;
  if(b>32.02)VE.set(1.5*E.ioS(ph(b,32.05,32.86))*.98+.05,.2+(b-32)*.10,-(b-32)*.32,1.1,.55);else VE.visible=false;
  Object.assign(e.post,{bloom:lerp(.35,0,ss(32.4,32.9,b)),th:.9,vg:.17});return true}}}
