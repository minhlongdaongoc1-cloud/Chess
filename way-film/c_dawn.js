// 25-28 "chân trời": the exact hand-off picture H2, taken apart into its layers and given depth. A giant of light walks out of the sun towards us.
import {T,C,E,lin,mixc,clamp,lerp,ph,rnd,noise1,mesh,text,layout,shared,paintTex,SRGB_GLSL,spring} from './engine.js';
import {rng,scatter,dawn} from './kit.js';
import {cm,ss,kf,N0} from './c_lib.js';
import {Forest,atlas} from './c_trees.js';
import {flock,midF,viewOf,steady} from './c_sky.js';
const {sin,cos,PI,abs,max,min,floor,hypot,sqrt,exp,pow,tan}=Math;
const FL=1483,HY=600,CX=960,HC=2;                       // focal length px, horizon px, camera height
const DK=[100,45,25,15,6];                              // distance of the five ridges
const LAND=[['#C08A62','#F0BE8C',10,.0021,30,0,2],['#7C7A5C','#E3AE7E',40,.0033,50,3,4],['#3C5A45','#B99A72',98,.0024,70,7,8],['#143626','#5E7558',176,.0017,92,11,15],['#081C12','#06150D',300,.0011,120,17,26]]; // same numbers as dawn() in kit.js
const topOf=k=>{const h=HY,[c,m,d,f,a,s,tr]=LAND[k];return i=>h+d-a*(.5+.5*Math.sin(i*f*3.1+s)*Math.cos(i*f*1.3+s*2.1)+.12*Math.sin(i*f*9+s))-tr*(tr?.9*Math.abs(noise1(i/(tr*1.7),s))+.55*Math.abs(noise1(i/(tr*.62)+9,s+5))+.3*Math.abs(noise1(i/(tr*.21)+3,s+9)):0)};
const TOP=[0,1,2,3,4].map(k=>{const t=topOf(k);let a=1e9,b=0;for(let i=0;i<=1920;i+=3){const y=t(i);a=min(a,y);b=max(b,y)}return[a,b]}); // highest and lowest row of each silhouette
const ridge=k=>paintTex(1920,1080,g=>{const h=HY,[c,m,d,f,a]=LAND[k],top=topOf(k),q=g.createLinearGradient(0,h+d-a,0,h+d+a*1.1);q.addColorStop(0,c);q.addColorStop(.45,c);q.addColorStop(1,m);g.fillStyle=q;g.beginPath();g.moveTo(0,1080);for(let i=0;i<=1920;i+=3)g.lineTo(i,top(i));g.lineTo(1920,1080);g.fill()});
// a hillside of real trees in warm light from above, used where the feet light up the land
function hillside(eng,A){const R=eng.R,rt=new T.WebGLRenderTarget(1920,1080,{type:T.HalfFloatType,wrapS:T.MirroredRepeatWrapping,wrapT:T.MirroredRepeatWrapping}),F=new Forest(9000,A,{cut:9000,mist:0}),r=rng(77),G=['#245A22','#3E8A2B','#86B53A','#C9D85A'];
 for(const[x,y]of scatter(104,96,1.0,()=>true,31)){const v=clamp(N0().at(x*.02,y*.02)*.7+.35*r()),i=floor(v*2.99);F.at3(F.add(.62+.38*r()*r()+(r()<.05?.4:0),r()*6.28,floor(r()*7.99),mixc(G[i],G[i+1],v*2.99-i),1),x-52,0,-(y-48))}F.build();
 const cam=new T.PerspectiveCamera(20,16/9,1,500);cam.position.set(0,75,110);cam.lookAt(0,0,0);cam.updateMatrixWorld();cam.updateProjectionMatrix();const S=shared,k=S.uML.value.clone();S.uML.value.set(0,0,0,0,0,0,0,0,0,0,0,5,0,0,0,1);S.uL.value.set(-.45,.75,-.25).normalize();S.uSun.value.copy(S.uL.value);S.uKeyC.value.set('#ffe2a8');S.uSkyC.value.set('#bfe0d0');S.uKey.value=2.3;S.uAmb.value=.55;S.uGlow.value=0;S.uFogA.value=1e5;S.uFogB.value=2e5;S.uHf.value.set(0,0,1,0);
 F.draw(cam,1080/2/tan(10*PI/180),0,1,{near:1e9,cut:0});const s=new T.Scene();s.add(F.g);const ac=R.autoClear;R.setRenderTarget(rt);R.setClearColor(new T.Color(.02,.06,.02),1);R.clear();R.render(s,cam);R.setRenderTarget(null);R.autoClear=ac;S.uML.value.copy(k);return rt.texture}
const QUAD=new T.PlaneGeometry(2,2);
export default function chan(eng){const sc=new T.Scene(),A=atlas(eng.R),tSky=paintTex(1920,1080,g=>dawn(g,{land:0})),tR=[0,1,2,3,4].map(ridge),v4=()=>new T.Vector4();
 const U={tSky:{value:tSky},tN:{value:N0().tex},tF:{value:hillside(eng,A)},uL0:{value:[0,1,2,3,4].map(v4)},uJ:{value:new T.Vector2()},uT:{value:0},uSkyT:{value:v4()},uLeg:{value:Array.from({length:6},v4)},uLr:{value:Array.from({length:2},v4)},uToe:{value:Array.from({length:2},v4)},uFo:{value:[0,1,2,3].map(v4)},uFl:{value:[0,1,2,3].map(v4)},uHaze:{value:0}};
 [0,1,2,3,4].forEach(k=>U['tR'+k]={value:tR[k]});
 const LAY=k=>`{vec4 L=uL0[${k}];vec2 q=(p-vec2(960.,600.)-vec2(0.,L.y))/L.x+vec2(960.,600.);float gl=0.,rg=0.;vec2 bend=vec2(0.);vec3 lc=vec3(0.);for(int j=0;j<3;j++){vec4 F=uFo[j],I=uFl[j];vec2 d=(p-F.xy)/vec2(F.z,F.z*.42);float dz=exp(-pow((L.z-F.w)/(F.w*.55+2.5),2.)),r=length(d);gl+=dz*(I.x*exp(-r*r*.55)+I.y*exp(-r*r*.10));float w=(r-I.z)/.55;float bl=exp(-w*w)*I.w*dz;bend+=normalize(d+1e-4)*bl;}
q+=bend*vec2(26.,7.)/L.x*(.6+.6*texture2D(tN,q*.004).a);vec4 r=texture2D(tR${k},vec2(q.x/1920.,1.-q.y/1080.));if(q.y>1078.)r=texture2D(tR${k},vec2(q.x/1920.,.0015));if(r.a>.003){vec3 k0=toLin(r.rgb/r.a);if(gl>.003){vec3 fo=texture2D(tF,(q-vec2(960.,600.))*L.w/vec2(1920.,1080.)+.5+${(k*.31).toFixed(2)}).rgb;float mz=texture2D(tN,vec2(q.x*.0011+uT*.02,q.y*.004)+${(k*.17).toFixed(2)}).r;vec3 g=fo*1.25*vec3(1.,.97,.86);g=mix(g,vec3(1.,.80,.50),${['.62','.42','.24','.12','.05'][k]}+.25*smoothstep(.5,.8,mz)*${k<4?'1.':'.4'});k0=mix(k0,g,1.-exp(-gl*1.5));}c=k0;aa=r.a;}}`;
 const LEG=j=>`{vec4 a=uLeg[${j*3}],b=uLeg[${j*3+1}],d=uLeg[${j*3+2}],z=uLr[${j}],f=uToe[${j}];if(z.x>0.){vec2 e=b.xy-a.xy,q=p-a.xy;float t=clamp(dot(q,e)/dot(e,e),0.,1.),r=mix(a.z,b.z,pow(t,.85)),I=leg(length(q-e*t)/r);
e=d.xy-b.xy;q=p-b.xy;t=clamp(dot(q,e)/dot(e,e),0.,1.);r=mix(b.z,d.z,smoothstep(.15,1.,t))*(1.+.30*sin(3.1416*pow(t,.62))*(1.-t));I=max(I,leg(length(q-e*t)/r));
e=f.xy-d.xy;q=p-d.xy;t=clamp(dot(q,e)/dot(e,e),0.,1.);r=mix(d.z,f.z,t);I=max(I,leg(length((q-e*t)*vec2(mix(1.,.62,t),1.25))/r));
float st=texture2D(tN,vec2((p.x-mix(d.x,a.x,clamp((d.y-p.y)/900.,0.,1.)))*.0026/max(.3,z.w),p.y*.00030+uT*.02)).r,mz=texture2D(tN,p*vec2(.0009,.0017)+vec2(uT*.03,uT*.05)).r;float kn=exp(-pow(length((p-b.xy)/(b.z*1.5)),2.));I=I*(.62+.55*st)*(.78+.45*mz)*mix(.34,1.,smoothstep(120.,520.,p.y))*(1.+.35*kn);c=vec3(1.,.76,.38)*I*z.x;aa=1.;}}`;
 const RING=(k,j)=>`{vec4 F=uFo[${j}],I=uFl[${j}];if(I.w>.002){vec2 d=(p-F.xy)/vec2(F.z,F.z*.36);float r=length(d),an=atan(d.y,d.x);float nz=texture2D(tN,vec2(an*.32+${j}.3,r*.13-uT*.05)).r*.65+texture2D(tN,vec2(an*.95,r*.35-uT*.1)).b*.45;float th=.42+.20*I.z,w=(r-I.z*(.86+.30*nz))/th;float m=exp(-w*w*1.6)*smoothstep(.22,.62,nz+.12)*I.w;float cl=exp(-r*r*1.4)*exp(-I.z*1.1)*1.2*I.w;m=clamp(m*1.15+cl,0.,1.);c=vec3(1.,.83,.58)*(.85+.45*nz);aa=m;}}`;
 const DEC='uniform sampler2D tSky,tN,tF,tR0,tR1,tR2,tR3,tR4;uniform vec4 uL0[5],uLeg[6],uLr[2],uToe[2],uFo[4],uFl[4],uSkyT;uniform vec2 uJ;uniform float uT,uHaze;'+SRGB_GLSL+'float leg(float w){return smoothstep(1.22,.50,w)*.62+.42*exp(-w*w*.9);}';
 // every layer is its own strip of the picture, only the rows that can be seen are computed
 const part=(o,frag,mode)=>{const m=cm({noShadow:true,nofog:true,uniforms:U,mat:{depthTest:false,depthWrite:false,transparent:o>-20,...(mode||{})},vert:'P=vec3(0.);N=vec3(0.,0.,1.);',decl:DEC,frag:'float aa=0.;vec2 p=vec2(vU.x*1920.,(1.-vU.y)*1080.)-uJ;'+frag,alpha:o>-20?'aa':'1.'});m.vertexShader=m.vertexShader.replace(/gl_Position=.*?;/,'gl_Position=vec4(position.xy,.999,1.);');
  const g=new T.PlaneGeometry(2,2),q=mesh(g,m);q.renderOrder=o;q.frustumCulled=false;sc.add(q);q.rect=(x0,y0,x1,y1)=>{x0=max(x0,0);y0=max(y0,0);x1=min(x1,1920);y1=min(y1,1080);q.visible=x1>x0+1&&y1>y0+1;if(!q.visible)return;const P=g.attributes.position,Q=g.attributes.uv;[[x0,y0],[x1,y0],[x0,y1],[x1,y1]].forEach(([x,y],i)=>{P.setXY(i,x/960-1,1-y/540);Q.setXY(i,x/1920,1-y/1080)});P.needsUpdate=Q.needsUpdate=true};return q};
 const ADD={blending:T.AdditiveBlending},PRE={blending:T.CustomBlending,blendSrc:T.OneFactor,blendDst:T.OneMinusSrcAlphaFactor},sky=part(-20,'vec2 q=(p-vec2(960.,600.))/uSkyT.x+vec2(960.,600.+uSkyT.y);c=toLin(texture2D(tSky,vec2(q.x/1920.,1.-q.y/1080.)).rgb);');
 const ly=[0,1,2,3,4].map(k=>part([-19,-18,-15,-13,-11][k],LAY(k))),lg=[part(-17,LEG(0),ADD),part(-12,LEG(1),ADD)],rg=[part(-16,RING(1,0)),part(-14,RING(2,1)),part(-9,RING(3,2))],hz=part(-8,'float fr=length((vU-vec2(.5,.62))*vec2(1.2,1.)),h=uHaze*uHaze*.85;c=vec3(1.,.70,.32)*uHaze*1.5*exp(-fr*fr*3.)*(1.-h)+vec3(1.,.80,.48)*1.1*h;aa=h;',PRE);
 const FB=flock(120);FB.me.material.transparent=true;FB.me.renderOrder=1;sc.add(FB.me);
 // ---- the walk. foot falls: time, x, distance
 const ST=[[25.03,-3.3,27],[26,2.5,18],[27,-1.75,9.6],[28,.5,-.6]];
 const sc3=(x,y,d,m)=>{const z=max(d-m,.6);return[CX+FL*x/z,HY+FL*(HC-y)/z,FL/z]};
 return{b0:25,b1:28,N:b=>b>27.5?20:14,scene:sc,ov:'sub',draw(b,e,s,N){
  const mk=b=>kf(b,[[25,0],[27.45,1.7,E.ioS],[28,8.5,E.i3]]),m=mk(b),dy=kf(b,[[25,0],[27.4,-.12,E.ioS],[28,-.9,E.i3]])+ST.reduce((s,[t],i)=>i<3&&b>t?s+[.05,.09,.16][i]*exp(-(b-t)*5)*sin((b-t)*17):s,0);
  U.uJ.value.set(((s+.5)/N)-.5,((s*.61803)%1)-.5).multiplyScalar(b<25.02?0:1);U.uT.value=b-25;
  DK.forEach((D,k)=>{const z=max(D-m,.35),S=D/z;U.uL0.value[k].set(S,FL*dy/z,D-m,[.16,.24,.42,.75,1.35][k])});U.uSkyT.value.set(1+m*.004,0,0,0);
  // feet: where is each foot now. A step: heel lifts, knee comes forward and up, foot swings through and falls on the beat
  const foot=f=>{const L=ST.map((q,i)=>i).filter(i=>i%2==f);let i=-1;for(const k of L)if(b>=ST[k][0])i=k;const nx=L.find(k=>ST[k][0]>b),lift=nx!==undefined?ST[nx][0]-.80:1e9;let x,d,h=0,t=0,on=1;
   if(i<0){if(f==0)return{on:0};t=ph(b,25.12,26);x=lerp(-5.4,ST[1][1],E.ioS(t));d=lerp(33,ST[1][2],E.ioS(t));on=ss(25.0,25.3,b)}
   else if(b<lift){x=ST[i][1];d=ST[i][2]}else{t=ph(b,lift,ST[nx][0]);const k=E.ioS(pow(t,.92));x=lerp(ST[i][1],ST[nx][1],k);d=lerp(ST[i][2],ST[nx][2],k)}
   h=1.75*sin(PI*pow(t,.85))*(1-.35*t);return{x,d,h,on,t,sw:sin(PI*t)}};
  const hipX=kf(b,[[25,-2.6],[26,.6,E.ioS],[27,.1,E.ioS],[28,-.4,E.ioS]]),hipD=kf(b,[[25,29.5],[26,21],[27,12.6],[28,3]]),bob=.35*sin((b-25)*2*PI-PI/2);
  [0,1].forEach(f=>{const q=foot(f),V=U.uLeg.value;if(!q.on){U.uLr.value[f].set(0,0,0,0);return}
   const strike=f==0&&b<25.2?E.o3(ph(b,25.0,25.05)):1,sd=f?1:-1,dr=q.t>0?(f==1&&b<26?1:-sd*.55):0,hp=[hipX+sd*.85,7.6+bob,hipD],an=[q.x,q.h+.42,q.d],kn=[lerp(an[0],hp[0],.48)+sd*.22+dr*1.55*q.sw,lerp(an[1],hp[1],.44)+.75*q.sw,lerp(an[2],hp[2],.5)-1.0-2.2*q.sw],to=[q.x+sd*.16+dr*.25*q.sw,max(.10,q.h-.55*q.sw+.02),q.d-.95+.4*q.sw];
   const a=sc3(...hp,m),k=sc3(...kn,m),c=sc3(...an,m),o=sc3(...to,m);if(strike<1){a[1]-=400*(1-strike);k[1]=lerp(-300,k[1],strike);c[1]=lerp(-260,c[1],strike);o[1]=lerp(-220,o[1],strike)}
   V[f*3].set(a[0],a[1],a[2]*1.30,0);V[f*3+1].set(k[0],k[1],k[2]*.60,0);V[f*3+2].set(c[0],c[1],c[2]*.30,0);U.uToe.value[f].set(o[0],o[1],o[2]*.42,0);const near=ss(2.2,6,q.d-m),last=(ST.filter((t,i)=>i%2==f&&t[0]<=b).pop()||[0])[0];U.uLr.value[f].set(.70*q.on*near*(.9+.45*exp(-max(0,b-last)*3)),f==0&&b>26.58?1:0,0,clamp(c[2]/70,.3,3))});
  ST.forEach(([t,x,d],j)=>{if(j>3)return;const q=sc3(x,0,d,m),a=b-t,F=U.uFo.value[j],I=U.uFl.value[j];F.set(q[0],q[1],q[2]*3.2,max(d-m,.4));if(a<0||j==3){I.set(0,0,0,0);return}I.set(1.7*exp(-a*1.6)+.75,.55*(1-exp(-a*2.2)),.25+3.4*(1-exp(-a*2.3))+.25*a,exp(-a*1.05)*(1-ss(1.4,2.4,a)))});
  U.uHaze.value=E.i3(ph(b,27.60,27.95));
  // which rows can be seen: below cov[k] a nearer ridge hides everything
  const Y=(k,y)=>{const L=U.uL0.value[k];return(y-600)*L.x+600+L.y},cov=[];let cv=1080;for(let k=4;k>=0;k--){cov[k]=cv;cv=min(cv,Y(k,TOP[k][1])+26)}sky.rect(0,0,1920,cv);ly.forEach((q,k)=>q.rect(0,Y(k,TOP[k][0])-26,1920,cov[k]));
  lg.forEach((q,f)=>{const z=U.uLr.value[f];if(z.x<=0){q.visible=false;return}const front=f==0&&z.y>.5;q.renderOrder=front?-10:f?-12:-17;let x0=1e9,x1=-1e9,y0=1e9,y1=-1e9;[...[0,1,2].map(i=>[U.uLeg.value[f*3+i],2.8]),[U.uToe.value[f],4.4]].forEach(([v,k])=>{x0=min(x0,v.x-v.z*k);x1=max(x1,v.x+v.z*k);y0=min(y0,v.y-v.z*k);y1=max(y1,v.y+v.z*k)});q.rect(x0,y0,x1,min(y1,front?1080:cov[f?3:1]))});
  rg.forEach((q,j)=>{const F=U.uFo.value[j],I=U.uFl.value[j];if(I.w<=.002){q.visible=false;return}const r=F.z*max(2.4,I.z*1.16+2.3*(.42+.2*I.z));q.rect(F.x-r,F.y-r*.36,F.x+r,min(F.y+r*.36,j==2?1080:cov[j+1]))});hz.rect(0,0,U.uHaze.value>.002?1920:0,1080);
  // egrets
  let n=0;const f0=2*Math.atan(540/FL)*180/PI,bS=b,lk=m=>e.look([0,HC,-m],[0,HC,-m-10],f0,{sy:60/1080});b=midF(b,s,N);lk(mk(b));const Vm=viewOf(e);lk(m);steady(Vm,e,.25,FB.u);
  for(let j=0;j<3;j++){const[t,x,d]=ST[j],a=b-t-.04;if(a<0)continue;for(let i=0;i<40;i++){const r=k=>rnd(i*7.3+j*131+k),an=r(1)*6.283,sp=(.5+.9*r(2)),k=1-exp(-a*(1.4+r(3)));const X=x+cos(an)*(1.0+k*4.6*sp)+a*.5,Z=-d+sin(an)*(.8+k*2.6*sp)+a*(1.2+r(6)),Y=.25+k*(1.2+3.4*r(4))+a*.55+.14*sin(b*9+i);FB.set(n++,X,Y,Z,-an-PI/2+.5*sin(b*1.3+i),.25*(1-k),.13+.07*r(5),r(7)*6.28,30+8*r(8))}}b=bS;FB.u.uT.value=b;FB.done(n);FB.me.visible=n>0;
  Object.assign(e.light,{dir:[0,.2,-1],key:0,sky:0,amb:.9,keyC:'#ffdf9e',skyC:'#fff0d4',bg:C.night});const k=ph(b,25.02,25.3);Object.assign(e.post,{bloom:.45*k,th:.9});return true},
 overlay(b,e){const g=e.g,m=kf(b,[[27.35,0],[28,1,E.i3]]),y0=330-m*620;
  const L=layout('chân',300,{al:1}),fall=b<25.005?-1:E.i2(ph(b,25.0,25.055)),hit=b-25.055,sq=hit>0?exp(-hit*7)*cos(hit*22):0;
  text(g,'trời',985,y0,300,{fill:C.nat,sel:(i,t)=>hit>0&&t?{dy:-26*exp(-hit*5)*abs(sin(hit*13))}:true});
  const mt=1-E.i2(ph(b,25.01,25.06));if(mt>.02)text(g,'mặt',925,330+(1-mt)*60,300,{al:1,fill:C.body,ys:mt});
  if(fall>=0){const y=y0-(1-fall)*430,hat=ph(b,25.10,25.24);g.save();g.translate(925-L.W/2,y);g.scale(1+.10*sq,1-.14*sq);text(g,'chân',0,0,300,{al:.5,fill:C.body,sel:(i,t)=>t=='m'?(hat<=0?false:{dy:-(1-E.i2(hat))*330+(hat>=1?-34*exp(-(b-25.24)*6)*abs(sin((b-25.24)*15)):0),r:(1-hat)*-.7}):true});g.restore()}}}}
