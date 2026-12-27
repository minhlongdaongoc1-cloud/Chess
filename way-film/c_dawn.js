// 25-28 "chân trời": the exact hand-off picture H2, taken apart into its layers and given depth. A giant of light walks out of the sun towards us.
import {T,C,E,lin,mixc,clamp,lerp,ph,rnd,noise1,mesh,text,layout,shared,paintTex,SRGB_GLSL,spring} from './engine.js';
import {rng,scatter,dawn} from './kit.js';
import {cm,ss,kf,N0} from './c_lib.js';
import {Forest,atlas} from './c_trees.js';
import {flock} from './c_sky.js';
const {sin,cos,PI,abs,max,min,floor,hypot,sqrt,exp,pow,tan}=Math;
const FL=1483,HY=600,CX=960,HC=2;                       // focal length px, horizon px, camera height
const DK=[100,45,25,15,6];                              // distance of the five ridges
const LAND=[['#C08A62','#F0BE8C',10,.0021,30,0,2],['#7C7A5C','#E3AE7E',40,.0033,50,3,4],['#3C5A45','#B99A72',98,.0024,70,7,8],['#143626','#5E7558',176,.0017,92,11,15],['#081C12','#06150D',300,.0011,120,17,26]]; // same numbers as dawn() in kit.js
const ridge=k=>paintTex(1920,1080,g=>{const h=HY,[c,m,d,f,a,s,tr]=LAND[k],top=i=>h+d-a*(.5+.5*Math.sin(i*f*3.1+s)*Math.cos(i*f*1.3+s*2.1)+.12*Math.sin(i*f*9+s))-tr*(tr?.9*Math.abs(noise1(i/(tr*1.7),s))+.55*Math.abs(noise1(i/(tr*.62)+9,s+5))+.3*Math.abs(noise1(i/(tr*.21)+3,s+9)):0),q=g.createLinearGradient(0,h+d-a,0,h+d+a*1.1);q.addColorStop(0,c);q.addColorStop(.45,c);q.addColorStop(1,m);g.fillStyle=q;g.beginPath();g.moveTo(0,1080);for(let i=0;i<=1920;i+=3)g.lineTo(i,top(i));g.lineTo(1920,1080);g.fill()});
// a hillside of real trees in warm light from above, used where the feet light up the land
function hillside(eng,A){const R=eng.R,rt=new T.WebGLRenderTarget(1920,1080,{type:T.HalfFloatType,wrapS:T.MirroredRepeatWrapping,wrapT:T.MirroredRepeatWrapping}),F=new Forest(9000,A,{cut:9000,mist:0}),r=rng(77),G=['#245A22','#3E8A2B','#86B53A','#C9D85A'];
 for(const[x,y]of scatter(104,96,1.0,()=>true,31)){const v=clamp(N0().at(x*.02,y*.02)*.7+.35*r()),i=floor(v*2.99);F.at3(F.add(.62+.38*r()*r()+(r()<.05?.4:0),r()*6.28,floor(r()*7.99),mixc(G[i],G[i+1],v*2.99-i),1),x-52,0,-(y-48))}F.build();
 const cam=new T.PerspectiveCamera(20,16/9,1,500);cam.position.set(0,75,110);cam.lookAt(0,0,0);cam.updateMatrixWorld();cam.updateProjectionMatrix();const S=shared,k=S.uML.value.clone();S.uML.value.set(0,0,0,0,0,0,0,0,0,0,0,5,0,0,0,1);S.uL.value.set(-.45,.75,-.25).normalize();S.uSun.value.copy(S.uL.value);S.uKeyC.value.set('#ffe2a8');S.uSkyC.value.set('#bfe0d0');S.uKey.value=2.3;S.uAmb.value=.55;S.uGlow.value=0;S.uFogA.value=1e5;S.uFogB.value=2e5;S.uHf.value.set(0,0,1,0);
 F.draw(cam,1080/2/tan(10*PI/180),0,1,{near:1e9,cut:0});const s=new T.Scene();s.add(F.g);const ac=R.autoClear;R.setRenderTarget(rt);R.setClearColor(new T.Color(.02,.06,.02),1);R.clear();R.render(s,cam);R.setRenderTarget(null);R.autoClear=ac;S.uML.value.copy(k);return rt.texture}
const QUAD=new T.PlaneGeometry(2,2);
export default function chan(eng){const sc=new T.Scene(),A=atlas(eng.R),tSky=paintTex(1920,1080,g=>dawn(g,{land:0})),tR=[0,1,2,3,4].map(ridge),v4=()=>new T.Vector4();
 const U={tSky:{value:tSky},tN:{value:N0().tex},tF:{value:hillside(eng,A)},uL0:{value:[0,1,2,3,4].map(v4)},uJ:{value:new T.Vector2()},uT:{value:0},uSkyT:{value:v4()},uLeg:{value:Array.from({length:6},v4)},uLr:{value:Array.from({length:2},v4)},uFo:{value:[0,1,2,3].map(v4)},uFl:{value:[0,1,2,3].map(v4)},uHaze:{value:0}};
 [0,1,2,3,4].forEach(k=>U['tR'+k]={value:tR[k]});
 const LAY=k=>`{vec4 L=uL0[${k}];vec2 q=(p-vec2(960.,600.)-vec2(0.,L.y))/L.x+vec2(960.,600.);float gl=0.,rg=0.;vec2 bend=vec2(0.);vec3 lc=vec3(0.);for(int j=0;j<4;j++){vec4 F=uFo[j],I=uFl[j];if(I.x<=0.&&I.y<=0.)continue;vec2 d=(p-F.xy)/vec2(F.z,F.z*.42);float dz=exp(-pow((L.z-F.w)/(F.w*.55+2.5),2.)),r=length(d);gl+=dz*(I.x*exp(-r*r*.55)+I.y*exp(-r*r*.10));float w=(r-I.z)/.55;float bl=exp(-w*w)*I.w*dz;bend+=normalize(d+1e-4)*bl;}
q+=bend*vec2(26.,7.)/L.x*(.6+.6*texture2D(tN,q*.004).a);vec4 r=texture2D(tR${k},vec2(q.x/1920.,1.-q.y/1080.));if(q.y>1078.)r=texture2D(tR${k},vec2(q.x/1920.,.0015));if(r.a>.003){vec3 k0=toLin(r.rgb/r.a);if(gl>.003){vec3 fo=texture2D(tF,(q-vec2(960.,600.))*L.w/vec2(1920.,1080.)+.5+${(k*.31).toFixed(2)}).rgb;float mz=texture2D(tN,vec2(q.x*.0011+uT*.02,q.y*.004)+${(k*.17).toFixed(2)}).r;vec3 g=fo*1.25*vec3(1.,.97,.86);g=mix(g,vec3(1.,.80,.50),${['.62','.42','.24','.12','.05'][k]}+.25*smoothstep(.5,.8,mz)*${k<4?'1.':'.4'});k0=mix(k0,g,1.-exp(-gl*1.5));}c=mix(c,k0,r.a);}}`;
 const LEG=j=>`{vec4 a=uLeg[${j*3}],b=uLeg[${j*3+1}],d=uLeg[${j*3+2}],z=uLr[${j}];if(z.x>0.){float I=0.;vec2 e=b.xy-a.xy,q=p-a.xy;float t=clamp(dot(q,e)/dot(e,e),0.,1.),r=mix(a.z,b.z,t*t*.35+t*.65),w=length(q-e*t)/r;I=leg(w);e=d.xy-b.xy;q=p-b.xy;t=clamp(dot(q,e)/dot(e,e),0.,1.);r=mix(b.z,d.z,t)*(1.+.42*sin(3.1416*pow(t,.75))*(1.-t*.55));w=length(q-e*t)/r;I=max(I,leg(w));vec2 ft=(p-d.xy-vec2(z.z*.35,z.y*.25))/vec2(z.z,z.y);I=max(I,leg(length(ft)));
float st=texture2D(tN,vec2((p.x-mix(d.x,a.x,clamp((d.y-p.y)/900.,0.,1.)))*.0021/max(.3,z.w),p.y*.00022+uT*.02)).r,mz=texture2D(tN,p*vec2(.0009,.0017)+vec2(uT*.03,uT*.05)).r;I*=(.55+.75*st)*(.70+.55*mz)*mix(.20,1.,smoothstep(40.,620.,p.y));c+=vec3(1.,.76,.38)*I*z.x;}}`;
 const RING=(k,j)=>`{vec4 F=uFo[${j}],I=uFl[${j}];if(I.w>.002){vec2 d=(p-F.xy)/vec2(F.z,F.z*.36);float r=length(d),an=atan(d.y,d.x);float nz=texture2D(tN,vec2(an*.32+${j}.3,r*.13-uT*.05)).r*.65+texture2D(tN,vec2(an*.95,r*.35-uT*.1)).b*.45;float th=.42+.20*I.z,w=(r-I.z*(.86+.30*nz))/th;float m=exp(-w*w*1.6)*smoothstep(.22,.62,nz+.12)*I.w;float cl=exp(-r*r*1.4)*exp(-I.z*1.1)*1.2*I.w;m=clamp(m*1.15+cl,0.,1.);c=mix(c,vec3(1.,.83,.58)*(.85+.45*nz),m);}}`;
 const m=cm({noShadow:true,nofog:true,uniforms:U,mat:{depthTest:false,depthWrite:false},vert:'P=vec3(0.);N=vec3(0.,0.,1.);',decl:'uniform sampler2D tSky,tN,tF,tR0,tR1,tR2,tR3,tR4;uniform vec4 uL0[5],uLeg[6],uLr[2],uFo[4],uFl[4],uSkyT;uniform vec2 uJ;uniform float uT,uHaze;'+SRGB_GLSL+'float leg(float w){return smoothstep(1.22,.50,w)*.62+.42*exp(-w*w*.9);}',
  frag:`vec2 p=vec2(vU.x*1920.,(1.-vU.y)*1080.)-uJ;vec2 q=(p-vec2(960.,600.))/uSkyT.x+vec2(960.,600.+uSkyT.y);c=toLin(texture2D(tSky,vec2(q.x/1920.,1.-q.y/1080.)).rgb);
${LAY(0)}${LAY(1)}${LEG(0)}${RING(1,0)}${LAY(2)}${RING(2,1)}${LAY(3)}${LEG(1)}${RING(3,2)}${LAY(4)}c=mix(c,vec3(1.,.80,.48)*1.15,uHaze);`});
 m.vertexShader=m.vertexShader.replace(/gl_Position=.*?;/,'gl_Position=vec4(position.xy,.999,1.);');const quad=mesh(QUAD,m);quad.renderOrder=-20;sc.add(quad);
 const FB=flock(120);sc.add(FB.me);
 // ---- the walk. foot falls: time, x, distance
 const ST=[[25.03,-2.3,30],[26,2.3,20],[27,-2.1,10],[28,1.2,-1]];
 const sc3=(x,y,d,m)=>{const z=max(d-m,.6);return[CX+FL*x/z,HY+FL*(HC-y)/z,FL/z]};
 return{b0:25,b1:28,N:16,scene:sc,ov:'sub',draw(b,e,s,N){
  const m=kf(b,[[25,0],[27.45,1.7,E.ioS],[28,8.5,E.i3]]),dy=kf(b,[[25,0],[27.4,-.12,E.ioS],[28,-.9,E.i3]]);
  U.uJ.value.set(((s+.5)/N)-.5,((s*.61803)%1)-.5).multiplyScalar(b<25.02?0:1);U.uT.value=b-25;
  DK.forEach((D,k)=>{const z=max(D-m,.35),S=D/z;U.uL0.value[k].set(S,FL*dy/z,D-m,[.16,.24,.42,.75,1.35][k])});U.uSkyT.value.set(1+m*.004,0,0,0);
  // feet: where is each foot now
  const foot=f=>{ // f = 0 left, 1 right
   const L=ST.map((q,i)=>i).filter(i=>i%2==f);let i=-1;for(const k of L)if(b>=ST[k][0])i=k;const nx=L.find(k=>ST[k][0]>b);const lift=nx!==undefined?ST[nx][0]-.72:1e9;let x,d,h=0,on=1;
   if(i<0){const t=f==1?ph(b,25.28,26):0;if(f==0)return{on:0};x=lerp(2.6,ST[1][1],t);d=lerp(41,ST[1][2],E.io3(t));h=4.2*sin(PI*pow(t,.8))*(1-t*.2);on=ss(25.0,25.35,b)}
   else if(b<lift){x=ST[i][1];d=ST[i][2]}else{const t=ph(b,lift,ST[nx][0]);x=lerp(ST[i][1],ST[nx][1],t);d=lerp(ST[i][2],ST[nx][2],E.ioS(pow(t,.9)));h=4.6*sin(PI*pow(t,.72))}
   return{x,d,h,on}};
  const hipD=kf(b,[[25,33],[26,24.5],[27,15],[28,4]]);
  [0,1].forEach(f=>{const q=foot(f),V=U.uLeg.value;if(!q.on){U.uLr.value[f].set(0,0,0,0);return}
   const strike=f==0&&b<25.2?E.o3(ph(b,25.0,25.05)):1,hx=(f?1:-1)*1.9,hp=[hx,20,hipD],an=[q.x,q.h+.5,q.d],kn=[lerp(an[0],hx,.5)+(f?.35:-.35),lerp(an[1],hp[1],.46),lerp(an[2],hp[2],.5)-1.2-.55*q.h];
   const a=sc3(...hp,m),k=sc3(...kn,m),c=sc3(...an,m);if(strike<1){k[1]=lerp(-300,k[1],strike);c[1]=lerp(-260,c[1],strike)}
   V[f*3].set(a[0],a[1],a[2]*2.3,0);V[f*3+1].set(k[0],k[1],k[2]*1.12,0);V[f*3+2].set(c[0],c[1],c[2]*.62,0);const near=ss(3.5,9,q.d-m);U.uLr.value[f].set(.62*q.on*(.9+.35*exp(-max(0,b-(ST.filter((t,i)=>i%2==f&&t[0]<=b).pop()||[0])[0])*3)),c[2]*.42,c[2]*1.05,clamp(c[2]/70,.3,3))});
  ST.forEach(([t,x,d],j)=>{if(j>3)return;const q=sc3(x,0,d,m),a=b-t,F=U.uFo.value[j],I=U.uFl.value[j];F.set(q[0],q[1],q[2]*3.6,max(d-m,.4));if(a<0||j==3){I.set(0,0,0,0);return}I.set(1.7*exp(-a*1.6)+.75,.55*(1-exp(-a*2.2)),.25+3.4*(1-exp(-a*2.3))+.25*a,exp(-a*1.05)*(1-ss(1.4,2.4,a)))});
  U.uHaze.value=E.i3(ph(b,27.66,28))*.92;
  // egrets
  let n=0;const f0=2*Math.atan(540/FL)*180/PI;e.look([0,HC,-m],[0,HC,-m-10],f0,{sy:60/1080});
  for(let j=0;j<3;j++){const[t,x,d]=ST[j],a=b-t-.04;if(a<0)continue;for(let i=0;i<40;i++){const r=k=>rnd(i*7.3+j*131+k),an=r(1)*6.283,sp=(.5+.9*r(2)),k=1-exp(-a*(1.4+r(3)));const X=x+cos(an)*(1.0+k*4.6*sp)+a*.5,Z=-d+sin(an)*(.8+k*2.6*sp)+a*(1.2+r(6)),Y=.25+k*(1.2+3.4*r(4))+a*.55+.14*sin(b*9+i);FB.set(n++,X,Y,Z,-an-PI/2+.5*sin(b*1.3+i),.25*(1-k),.13+.07*r(5),r(7)*6.28,30+8*r(8))}}FB.u.uT.value=b;FB.done(n);FB.me.visible=n>0;
  Object.assign(e.light,{dir:[0,.2,-1],key:0,sky:0,amb:.9,keyC:'#ffdf9e',skyC:'#fff0d4',bg:C.night});const k=ph(b,25.02,25.3);Object.assign(e.post,{bloom:.45*k,th:.9});return true},
 overlay(b,e){const g=e.g,m=kf(b,[[27.35,0],[28,1,E.i3]]),y0=330-m*620;
  const L=layout('chân',300,{al:1}),fall=b<25.005?-1:E.i2(ph(b,25.0,25.055)),hit=b-25.055,sq=hit>0?exp(-hit*7)*cos(hit*22):0;
  text(g,'trời',985,y0,300,{fill:C.nat,sel:(i,t)=>hit>0&&t?{dy:-26*exp(-hit*5)*abs(sin(hit*13))}:true});
  const mt=1-E.i2(ph(b,25.01,25.06));if(mt>.02)text(g,'mặt',925,330+(1-mt)*60,300,{al:1,fill:C.body,ys:mt});
  if(fall>=0){const y=y0-(1-fall)*430,hat=ph(b,25.10,25.24);g.save();g.translate(925-L.W/2,y);g.scale(1+.10*sq,1-.14*sq);text(g,'chân',0,0,300,{al:.5,fill:C.body,sel:(i,t)=>t=='m'?(hat<=0?false:{dy:-(1-E.i2(hat))*330+(hat>=1?-34*exp(-(b-25.24)*6)*abs(sin((b-25.24)*15)):0),r:(1-hat)*-.7}):true});g.restore()}}}}
