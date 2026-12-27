// A3b (beats 10-12): the network of vessels is a river delta. Red drains to the sea, teal water and green land take its place; the sun's glint runs up every channel; dive into one still pool (H1).
import {T,C,custom,mesh,lin,clamp,lerp,ph,E,rnd,noise1,spring,paintTex,Inst,SRGB_GLSL,css} from './engine.js';
import {NZ,scatter,grow,rng,Drop,baton,pool} from './kit.js';
import {sin,cos,tan,PI,TAU,abs,min,max,pow,exp,sqrt,floor,hypot,ss,key,slam,bounce,v3,BUMP,bake,wordMat,word,half} from './a_lib.js';
const {round}=Math,RG=16; // the map covers x -16..16, z -20..12 (far = -z)
const X0=-16,Z0=-20,SZ=32,TS=2048;
const coast=x=>-9.6+.055*x*x+.9*sin(x*.55+1)+.45*sin(x*1.3); // z of the shore
function net(){const sk=[],par=[],add=(x,z,p)=>{sk.push([x,z,0]);par.push(p);return sk.length-1};let q=-1;for(let i=0;i<=110;i++){const t=i/110;q=add(.55*sin(t*9.5)*(1-.4*t)*ss(0,.12,1-t),lerp(13,-.2,t),q)}
 const pts=scatter(SZ,SZ,.42,(X,Z)=>{const x=X+X0,z=Z+Z0;if(z<coast(x)-.6)return false;const a=Math.atan2(x,-(z-1.6)),r=hypot(x,z-1.6);return abs(a)<1.02+.10*sin(r)&&r>.7&&r<17},9).map(([x,y])=>[x+X0,y+Z0,0]);
 const t=grow({attr:pts,roots:sk,step:.10,kill:.24,infl:3.2,jit:.42,flat:1,max:9000,leafR:.030,pow:2.35,seed:12}),n=t.n,pw=2.35,lr=.030;for(let i=0;i<sk.length;i++)t.par[i]=par[i];t.kids.fill(0);const ac=new Float64Array(n);for(let i=n-1;i>=0;i--){if(!t.kids[i])ac[i]+=pow(lr,pw);const p=t.par[i];if(p>=0){ac[p]+=ac[i];t.kids[p]++}t.r[i]=min(pow(ac[i],1/pw),.46)}
 // soften the zigzag so that the rivers meander
 for(let k=0;k<3;k++){const P=t.P.slice(),kd=Array(n).fill(-1);for(let i=0;i<n;i++){const p=t.par[i];if(p>=0&&(kd[p]<0||t.r[i]>t.r[kd[p]]))kd[p]=i}for(let i=0;i<n;i++){const p=t.par[i],c=kd[i];if(p>=0&&c>=0)for(let a=0;a<2;a++)t.P[i*3+a]=.5*P[i*3+a]+.25*(P[p*3+a]+P[c*3+a])}}
 let mx=0;for(let i=0;i<n;i++){const p=t.par[i];t.d[i]=p<0?0:t.d[p]+hypot(t.P[i*3]-t.P[p*3],t.P[i*3+1]-t.P[p*3+1]);mx=max(mx,t.d[i])}for(let i=0;i<n;i++)t.d[i]/=mx;return t}
export const PO=[-4.6,1.1,1.02]; // the still pool: x,z,radius
export default(eng,tN)=>{const scene=new T.Scene(),t=net(),S=TS/SZ,mp=i=>[(t.P[i*3]-X0)*S,(t.P[i*3+1]-Z0)*S],ord=[...Array(t.n).keys()].filter(i=>t.par[i]>=0).sort((a,b)=>t.r[a]-t.r[b]);
 const ln=(g,i,w)=>{const a=mp(t.par[i]),b=mp(i);g.lineWidth=w;g.beginPath();g.moveTo(...a);g.lineTo(...b);g.stroke()};
 // r: river profile (0 bank .. 1 middle, soft shoulders for the wet banks), g: distance along the river
 const tR=paintTex(TS,TS,g=>{g.fillStyle='#000';g.fillRect(0,0,TS,TS);g.lineCap='round';for(const[f,add,l]of[[1,46,.07],[1,32,.13],[1,20,.20],[1,11,.29],[1,5,.38],[1,1,.50],[.8,0,.65],[.55,0,.82],[.28,0,1]]){const c=round(255*l);g.strokeStyle=`rgb(${c},${c},${c})`;for(const i of ord)ln(g,i,max(1.6,2*t.r[i]*S*f)+add)}},{mip:true});
 const tG=paintTex(TS>>1,TS>>1,g=>{g.scale(.5,.5);g.fillStyle='#000';g.fillRect(0,0,TS,TS);g.lineCap='round';for(const e of[1500,900,520,300,150,80,36,8])for(const i of ord){const c=round(255*t.d[i]);g.strokeStyle=`rgb(${c},0,0)`;{if(e>400&&i%7)continue;ln(g,i,2*t.r[i]*S+e)}}},{mip:true});
 const TR=[];{const R=rng(77);for(let i=0;i<t.n*2&&TR.length<2300;i++){const k=floor(R()*t.n),p=t.par[k];if(p<0)continue;const a=[t.P[k*3],t.P[k*3+1]],b=[t.P[p*3],t.P[p*3+1]],l=hypot(a[0]-b[0],a[1]-b[1])||1,sd=R()<.5?-1:1,of=t.r[k]+.10+.38*R()*R(),x=a[0]-(a[1]-b[1])/l*of*sd,z=a[1]+(a[0]-b[0])/l*of*sd;if(z<coast(x)+.3||z>8||abs(x)>13)continue;let ok=true;for(let q=0;q<t.n;q+=1){if(abs(t.P[q*3]-x)<.6&&hypot(t.P[q*3]-x,t.P[q*3+1]-z)<t.r[q]+.05){ok=false;break}}if(!ok||hypot(x-PO[0],z-PO[1])<PO[2]*1.12)continue;TR.push([x,z,.07+.10*R(),R(),t.d[k]])}
  for(let i=0;i<150;i++){const a=i/150*TAU+R()*.1,r=PO[2]*(1.16+.75*R()*R());TR.push([PO[0]+cos(a)*r,PO[1]+sin(a)*r,.05+.09*R(),R(),.35])}}
 const SD=[.42,.50,-.95],tS=paintTex(TS,TS,g=>{g.fillStyle='#000';g.fillRect(0,0,TS,TS);g.lineCap='round';for(const[w,c]of[[2.3,70],[1.9,150],[1.5,225]]){g.strokeStyle=`rgb(${c},${c},${c})`;for(const q of TR){const s=q[2],k=s*1.9/SD[1],x=(q[0]-X0)*S,y=(q[1]-Z0)*S;g.lineWidth=s*S*w;g.beginPath();g.moveTo(x,y);g.lineTo(x-SD[0]*k*S,y-SD[2]*k*S);g.stroke()}}},{mip:true});
 // land colours + height: fields, palm groves, mud banks, sea with silt plumes. sqrt encoded, alpha = height
 const land=bake(eng,TS,TS,`uniform sampler2D tR;float cst(float x){return -9.6+.055*x*x+.9*sin(x*.55+1.)+.45*sin(x*1.3);}
void main(){vec2 w=vec2(${X0.toFixed(1)}+u.x*${SZ.toFixed(1)},${Z0.toFixed(1)}+(1.-u.y)*${SZ.toFixed(1)});float R=texture2D(tR,u).r;float n=fbm2(w*.55),n2=fbm2(w*2.6+5.),n3=fbm2(w*9.);
 vec2 q=w+.35*vec2(n2-.5,n-.5);vec2 a=vor2(q*vec2(1.05,1.5));vec2 id=floor(q*vec2(1.05,1.5)+.5);float edge=a.y-a.x;vec2 f2=vor2(q*4.2+3.);float hs2=h21(floor(vec2(n*9.,n2*7.)));
 float k=vn2(q*1.7+30.);vec3 rice=mix(vec3(.10,.27,.030),vec3(.30,.42,.045),k);rice=mix(rice,vec3(.62,.46,.075),smoothstep(.58,.80,vn2(q*.9+9.)));rice*=.72+.5*n3;rice*=.75+.25*smoothstep(.0,.10,edge);
 float grove=smoothstep(.50,.62,n+.18*n2)+smoothstep(.22,.05,edge)*.55;float cr=smoothstep(.55,.05,f2.x);vec3 pal=mix(vec3(.010,.050,.018),vec3(.060,.190,.035),cr*(.5+.6*n3));vec3 c=mix(rice,pal,clamp(grove,0.,1.));float h=.30+.10*n+.30*clamp(grove,0.,1.)*cr;
 float bank=smoothstep(.02,.16,R);c=mix(c,mix(vec3(.018,.085,.028),vec3(.05,.17,.04),cr),bank*.85);h=mix(h,.42+.35*cr,bank*.8);
 float mud=smoothstep(.24,.36,R);c=mix(c,vec3(.36,.24,.11)*(.7+.5*n3),mud*.85);h=mix(h,.18,mud);
 float d=cst(w.x)+.5*(n2-.5)-w.y;float sea=smoothstep(-.05,.10,d);vec3 sc=mix(vec3(.10,.27,.24),vec3(.012,.10,.115),smoothstep(0.,4.5,d+1.5*(n-.5)));float pl=smoothstep(.35,.75,fbm2(vec2(w.x*.9,w.y*.45)+n*1.5))*smoothstep(4.,0.,d);sc=mix(sc,vec3(.42,.33,.17),pl*.65);float surf=smoothstep(.16,.0,abs(d-.12-.08*n3));c=mix(c,sc,sea);c=mix(c,vec3(.80,.74,.58),surf*.55);h=mix(h,.05,sea);
 gl_FragColor=vec4(sqrt(c),h);}`,{tR:{value:tR}},{aniso:4});
 const U={tN:{value:tN},tR:{value:tR},tG:{value:tG},tA:{value:land},tS:{value:tS},uF:{value:0},uGs:{value:-1},uTm:{value:0},uLg:{value:0},uPo:{value:new T.Vector3(...PO)},uPk:{value:0},uRp:{value:0},uRs:{value:1},uWm:{value:new T.Vector2()}};
 const gm=custom({uniforms:U,gloss:0,surf:'void surf(inout vec3 p,inout vec3 n,vec2 q){vX=vec4(q.x,1.-q.y,0.,0.);}',albedo:BUMP+NZ+SRGB_GLSL+`uniform sampler2D tN,tR,tG,tA,tS;uniform vec2 uWm;uniform float uF,uGs,uTm,uLg,uPk,uRp,uRs;uniform vec3 uPo;
 vec3 albedo(vec3 base,vec2 q,vec3 P,vec3 n,inout float gloss,inout float emi){vec2 u=vec2((P.x-(${X0.toFixed(1)}))/${SZ.toFixed(1)},1.-(P.z-(${Z0.toFixed(1)}))/${SZ.toFixed(1)});vec4 A=texture2D(tA,u);float R=texture2D(tR,u).r,d=texture2D(tG,u).r;vec4 k=texture2D(tN,P.xz*.42),k2=texture2D(tN,P.xz*1.9+.3);vec3 V=normalize(cameraPosition-P);
 float dl=length(P.xz-vec2(0.,1.6))*.0;float w=smoothstep(.42,.50,R);
 // the front of the change: it follows the rivers from the source to the sea
 float dd=d+(k.a-.5)*.05;float nw=smoothstep(0.,.07,uF-dd),hot=exp(-pow((uF-dd-.02)/.030,2.));
 vec3 c=A.rgb*A.rgb*(.72+.55*k2.a);vec3 nb=bumpN(P,vec3(0.,1.,0.),(A.a*.30+k2.a*.016));float so=1.-texture2D(tS,u).r;vec3 day=c*(uKeyC*(uKey*max(dot(nb,uSun),0.)*mix(.14,1.,so))+uSkyC*(uSky*.8+uAmb)*(.6+.4*nb.y)*mix(.70,1.,so));
 // water: deep teal, sky, sun glitter
 float t=uTm;vec2 g1=texture2D(tN,P.xz*.35+vec2(t*.012,t*.02)).ga-texture2D(tN,P.xz*.35+vec2(.007,.004)+vec2(t*.012,t*.02)).ga,g2=texture2D(tN,P.xz*1.3-vec2(t*.03,.0)).ga-texture2D(tN,P.xz*1.3+vec2(.012,.009)-vec2(t*.03,0.)).ga;float seaM=smoothstep(.10,.03,A.a);vec3 wn=normalize(vec3(g1.x*.8+g2.x*.7,1.,g1.y*.8+g2.y*.7));vec3 rf=reflect(-V,wn);float sp=max(dot(rf,uSun),0.);
 vec3 dp=mix(vec3(.030,.150,.145),vec3(.055,.27,.235),smoothstep(.5,1.,R));vec3 wat=mix(dp,c*.85,seaM*(1.-w));float fz=.03+.5*pow(1.-max(dot(V,wn),0.),4.);wat+=vec3(.95,.70,.42)*fz*.55+vec3(1.,.74,.38)*(pow(sp,26.)*.55+pow(sp,220.)*3.2)*uLg;
 wat+=vec3(1.,.62,.25)*(.05+.30*smoothstep(3.,-9.,P.z))*(.45+.9*k2.a*k.a)*uLg;float ws=max(w,seaM);day=mix(day,wat,ws);
 // glint that runs from the sea to the source
 float gl=exp(-pow((d-uGs)/.045,2.));float tail=smoothstep(0.,.35,d-uGs)*exp(-max(d-uGs,0.)*4.);day+=vec3(1.,.80,.42)*w*(gl*2.6+tail*.35)*(.55+.9*smoothstep(.3,.8,k2.a));
 // inside the body: dark tissue, glowing blood
 float net=1.-smoothstep(.0,.22,k.r);vec3 body=mix(vec3(.060,.0065,.0055),vec3(.14,.016,.010),k.a*k2.a*2.)+vec3(.20,.018,.010)*smoothstep(.05,.40,R)*.8;body+=vec3(.05,.006,.004)*net;vec3 blood=mix(vec3(.75,.045,.018),vec3(1.7,.30,.085),smoothstep(.55,1.,R))*(.75+.5*k2.a);body=mix(body,blood,w);
 vec3 r=mix(body,day,nw);r+=vec3(1.,.72,.30)*hot*(w*2.2+.12);r+=vec3(1.,.55,.22)*uWm.y*(.10+1.5*smoothstep(.02,.6,R));
 // evening shade behind the two words
 {vec2 pw=vec2(gl_FragCoord.x,uRs*1080.-gl_FragCoord.y)/uRs;float a=min(length((pw-vec2(500.,850.))/vec2(560.,250.)),length((pw-vec2(1420.,850.))/vec2(560.,250.)));r*=mix(1.,.30,smoothstep(1.35,.35,a)*uWm.x);}
 // the still pool (matches the hand-off picture)
 float pr=length(P.xz-uPo.xy)/uPo.z*(1.+.030*sin(atan(P.z-uPo.y,P.x-uPo.x)*3.+1.)+.014*sin(atan(P.z-uPo.y,P.x-uPo.x)*5.+2.)+.030*(vn2(P.xz*7.)-.5));if(pr<1.25){float in1=smoothstep(1.,.965,pr);vec2 px=vec2(gl_FragCoord.x,uRs*1080.-gl_FragCoord.y)/uRs;vec3 pc=toLin(mix(vec3(26.,92.,97.),vec3(10.,43.,48.),clamp(length(px-vec2(960.,500.))/1150.,0.,1.))/255.);vec3 pw=mix(pc*.9+vec3(.95,.70,.42)*fz*.4+vec3(1.,.74,.38)*pow(sp,60.)*.8*uLg,pc,uPk);vec3 rim=mix(vec3(.13,.115,.045),vec3(.05,.14,.03),smoothstep(1.0,1.09,pr))*(.5+1.*k2.a);r=mix(r,rim,smoothstep(1.24,1.06,pr)*(1.-in1)*nw);r=mix(r,pw,in1*nw);}
 emi=1.;return r;}`});
 const gr=mesh(new T.PlaneGeometry(1,1,1,1),gm);gr.rotation.x=-PI/2;gr.scale.set(120,120,1);gr.userData.noShadow=true;const hf=half(eng,gm);hf.scene.add(gr);scene.add(hf.quad);
 // trees along the banks: relief and long shadows
 const tg=new T.IcosahedronGeometry(1,1);{const p=tg.attributes.position,q=new T.Vector3();for(let i=0;i<p.count;i++){q.fromBufferAttribute(p,i);const f=.80+.34*rnd(round(q.x*31)+round(q.y*37)*3+round(q.z*41)*7);p.setXYZ(i,q.x*f,max(q.y*f*.8,-.3),q.z*f)}tg.computeVertexNormals()}
 const tU={uF:U.uF},tm=custom({gloss:0,col:'#ffffff',uniforms:tU,vdecl:'attribute vec2 aD;',surf:'void surf(inout vec3 p,inout vec3 n,vec2 q){vX=vec4(aD,p.y,0.);}',albedo:'uniform float uF;vec3 albedo(vec3 b,vec2 q,vec3 P,vec3 n,inout float gloss,inout float emi){float nw=smoothstep(.02,.10,uF-vX.x);vec3 V=normalize(cameraPosition-P);vec3 c=mix(vec3(.05,.004,.004),b*(.45+.7*vX.z),nw);emi=1.;return c*(uKeyC*(uKey*(.92*max(dot(n,uL),0.)+.30*nw*pow(1.-abs(dot(n,V)),2.)))+uSkyC*(uSky*.8+uAmb)*(.5+.5*n.y));}'}),tr=new Inst(tg,tm,TR.length,true);tr.attr('aD',2,i=>[TR[i][4],TR[i][3]]);TR.forEach((q,i)=>{const c=lin('#2f6b24').lerp(lin('#8aa632'),q[3]*q[3]);tr.col(i,c)});tr.m.userData.noShadow=true;scene.add(tr.m);
 const mM=wordMat(C.both,{side:'#5a2c05',front:.80}),mB=wordMat(C.body,{side:'#5a1006',front:.80}),mN=wordMat(C.nat,{side:'#123c10',front:.80}),w1=word(scene,'mạch',mM,{depth:.16}),w2=word(scene,'máu',mB,{depth:.16}),w3=word(scene,'nước',mN,{depth:.16});
 for(const w of[w1,w2,w3])w.g.traverse(o=>{o.userData.noShadow=true});const HM=[w2,w3].map(w=>w.L.map(o=>o.position.clone()));
 const POOL=[PO[0],0,PO[1]];
 const draw=(b,e,s_,N)=>{const t=b-10,dv=E.i3(ph(b,11.36,12)),dq=pow(ph(b,11.36,11.99),2.1);
  U.uTm.value=b*2;U.uF.value=b<10.10?-.1:lerp(-.06,1.18,pow(ph(b,10.10,10.92),.80));U.uGs.value=b<10.95?1.4:lerp(1.10,-.35,E.ioS(ph(b,10.97,11.62)));U.uLg.value=ss(10.2,10.7,b);U.uPk.value=ss(11.72,11.90,b);U.uRs.value=Math.round(e.W/2)/1920;
  // camera: out of the river, up and back; then straight down into the pool
  const k=E.oX(ph(b,10,10.62))*.97+.03*ph(b,10,11.4),h=exp(lerp(Math.log(.22),Math.log(16.2),k)),pt=lerp(.10,1.02,E.o3(ph(b,10,10.42))),bz=lerp(5.0,-3.1,E.o3(ph(b,10,10.45)))-.35*t;
  let tg=[0,0,bz],ps=[.0,h,bz+h/tan(pt)];let up=[0,sin(PI/2-pt)*1+.001,-1*sin(pt)+0];
  // dive: position drops along the vertical over the pool, view turns to straight down
  const H=16.2,yd=lerp(h,.62,1-pow(1-0,1)*0-0);if(b>11.36){const q=ph(b,11.36,12),mv=E.ioS(pow(ph(b,11.34,11.82),.9)),y=exp(lerp(Math.log(h),Math.log(.50),pow(q,1.55)));ps=[lerp(ps[0],POOL[0],mv),y,lerp(ps[2],POOL[2]+.0001,mv)];tg=[lerp(tg[0],POOL[0],mv),0,lerp(tg[2],POOL[2]-.0002,mv)];const pi2=lerp(pt,PI/2-.002,mv);up=[0,cos(pi2),-sin(pi2)]}
  const d=[tg[0]-ps[0],tg[1]-ps[1],tg[2]-ps[2]];const fov=lerp(62,34,E.o3(ph(b,10,10.5)));e.look(ps,tg,fov,{up:[0,-(d[2]<0?-1:1)*0+max(.001,hypot(d[0],d[2])/hypot(...d)),d[1]/hypot(...d)],roll:0});
  // words: they stand in front of us like in the vessel; mạch does not move, máu is washed away letter by letter, nước comes up from below and floats
  const q0=e.cam.quaternion,X=new T.Vector3(1,0,0).applyQuaternion(q0),Y=new T.Vector3(0,1,0).applyQuaternion(q0),Z=new T.Vector3(0,0,1).applyQuaternion(q0),tv=tan(fov*PI/360),go=ph(b,11.36,11.58),D0=lerp(3,.10,E.i3(go)),em=286*tv*3/540,YW=828,
   set=(w,px,py,rz,on)=>{const k=tv*D0/540,x=(px-960)*k,y=(540-py)*k;w.g.position.set(ps[0]+X.x*x+Y.x*y-Z.x*D0,ps[1]+X.y*x+Y.y*y-Z.y*D0,ps[2]+X.z*x+Y.z*y-Z.z*D0);w.g.scale.setScalar(em);w.g.quaternion.copy(q0).multiply(new T.Quaternion().setFromEuler(new T.Euler(-.16,(960-px)*.00012,rz)));w.g.visible=on};
  const a1=slam(b-10.05,.05,.05),out=E.i2(go);U.uWm.value.x=ss(10.02,10.12,b)*(1-ss(11.36,11.5,b));U.uWm.value.y=1.6*exp(-t*17);
  set(w1,516-260*out,YW+(1-a1)*500+170*out,.03*exp(-max(0,b-10.05)*5)*sin((b-10.05)*22)-.2*out,b>=10&&go<1);
  set(w2,1375,YW+(1-a1)*560,-.03*exp(-max(0,b-10.05)*5)*sin((b-10.05)*22),b>=10&&b<10.78);
  set(w3,1402+260*out,YW+170*out,.2*out,b>10.38&&go<1);
  w2.L.forEach((o,i)=>{const u=ph(b,10.27+.05*i,10.56+.055*i),h=HM[0][i],q=E.i2(u);o.position.set(h.x+q*5.2,h.y+.30*sin(PI*u)-.55*u*u,h.z+.4*q);o.rotation.set(1.6*q,0,-2.6*q);o.visible=u<1});
  w3.L.forEach((o,i)=>{const t0=10.40+.035*i,u=b<t0?0:spring(b-t0,10.5,6.5),h=HM[1][i];o.position.set(h.x,h.y-(1-u)*1.9+.012*sin(b*5+i*1.3)*clamp(u),h.z);o.rotation.set((1-u)*-.9,0,(1-u)*(i%2?.35:-.35));o.visible=b>t0});
  {const o=w3.mark(2,'s'),h=o.userData.home,t0=10.69,l=bounce(b-t0,.13);o.position.set(h.x+(1-min(l,1))*.4,h.y+(1-l)*1.0,h.z+(1-min(l,1))*.6);o.rotation.z=(1-l)*2;o.visible=b>t0-.13}
  TR.forEach((q,i)=>{const s=q[2];tr.set(i,q[0],s*.45,q[1],s,s*1.05,s,0,q[3]*6,0)});if(!tr.ok){tr.done();tr.ok=1}
  const g=ss(10.05,10.5,b);Object.assign(e.light,{dir:[.42,.50,-.95],soft:.06,key:lerp(.5,3.9,g),sky:lerp(.05,.50,g),amb:lerp(.05,.10,g),keyC:'#ffd08a',skyC:'#bfd8e0',bg:css('#4a160d','#20393a',ss(10.12,10.5,b)),F:{x:tg[0],y:0,z:tg[2],r:lerp(13,3,ph(b,11.4,11.8)),d:40}});
  const cl=ss(11.80,11.93,b);Object.assign(e.post,{bloom:lerp(.5,0,cl),th:.85,vg:lerp(.26,.18,cl),gr:.022,flash:.96*exp(-t*90)*(1-ph(t,.18,.24)),flashC:'#ffe9c0'});hf.render(e,s_,N);return true};
 // same drop as the hand-off picture, but the aura stays a thin, soft halo when it is near the lens
 const drop2=(g,x,y,r)=>{let q=g.createRadialGradient(x,y,r-10.4,x,y,r+83.2);q.addColorStop(0,'rgba(255,176,40,.55)');q.addColorStop(.35,'rgba(255,160,40,.16)');q.addColorStop(.7,'rgba(255,155,35,.04)');q.addColorStop(1,'rgba(255,150,30,0)');g.fillStyle=q;g.beginPath();g.arc(x,y,r+83.2,0,7);g.fill();q=g.createRadialGradient(x-r*.18,y-r*.22,0,x,y,r);q.addColorStop(0,'#FFF3C2');q.addColorStop(.38,'#FFCF55');q.addColorStop(.8,'#F59A16');q.addColorStop(1,'#C65A06');g.fillStyle=q;g.beginPath();g.arc(x,y,r,0,7);g.fill()};
 // the drop falls beside us into the pool; the last frames are the hand-off picture itself
 const over=(b,e)=>{const g=e.g,q=ph(b,11.42,12),a=ss(11.88,11.95,b);if(a>0){g.globalAlpha=a;pool(g,0);g.globalAlpha=1}if(q>0){const k=1-pow(q,1.0),z=pow(k,1.7);const x=960+z*820+20*sin(q*5)*k,y=540-z*560-k*60,r=26+z*150;r<26.5?baton(g,x,y,r):drop2(g,x,y,r)}};
 return[{b0:10,b1:11.42,N:b=>b<10.25?44:b<10.75?28:18,scene,ov:false,draw},{b0:11.42,b1:12,N:36,scene,ov:'sub',draw,overlay:over}]};
