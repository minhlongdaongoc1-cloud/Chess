// A3a (beats 7-10): inside the vessel. The rubies flatten into blood cells; surge on every heartbeat; two forks; light ahead.
import {T,C,custom,mesh,lin,clamp,lerp,ph,E,rnd,noise1,Inst} from './engine.js';
import {NZ,rng,Drop} from './kit.js';
import {sin,cos,tan,PI,TAU,abs,min,max,pow,exp,sqrt,floor,hypot,ss,key,slam,bounce,v3,BUMP,wordMat,word,half} from './a_lib.js';
import {cellGeo,cellMat} from './a_fruit.js';
// distance travelled: a steady drift + a lub-dub surge on 7, 8, 9 (and soft off-beat pushes)
const SG=[[7,5.2],[7.35,1.3],[8,5.6],[8.35,1.5],[9,5.6],[9.35,1.6]];
export const S=b=>3.0*(b-7)+SG.reduce((s,[h,a])=>s+(b>h?a*(1-exp(-(b-h)*4.2)):0),0)+(b>9.4?26*pow(b-9.4,2.4):0);
const S1=S(8.16),S2=S(9.16),SE=S(10)+1.5;
const FN=`const float S1=${S1.toFixed(3)},S2=${S2.toFixed(3)},SE=${SE.toFixed(3)};
float ff(float u){u=max(u,0.);return u*u/(u+2.6)*.66;}
float ss1(float a,float b,float x){return smoothstep(a,b,x);}
vec2 c0(float s){return vec2(1.1*sin(s*.10+.3),.75*sin(s*.083+1.));}
vec2 cm(float s){return c0(s)+vec2(1.,.22)*ff(s-S1)+vec2(-1.75,.10)*ff(s-S2);}
vec2 ca(float s){return c0(s)+vec2(-1.,-.18)*ff(s-S1);}
vec2 cb(float s){return c0(s)+vec2(1.,.22)*ff(s-S1)+vec2(.55,-.32)*ff(s-S2);}
float rm(float s){return (3.1-.35*smoothstep(S1-1.,S1+6.,s)-.35*smoothstep(S2-1.,S2+4.,s))*(1.-.62*smoothstep(SE-13.,SE,s));}
float rs(float s,float a){return 3.1-.55*smoothstep(a-1.,a+6.,s);}
`;
const MD=`float md(float a,float s){return 1.+.030*sin(a*3.+s*.9)+.022*sin(a*5.-s*1.7)+uPu*.05*sin(s*.55-uT*5.);}float an(vec2 v){return atan(v.y,v.x);}
`;
const ffj=u=>{u=max(u,0);return u*u/(u+2.6)*.66},c0=s=>[1.1*sin(s*.10+.3),.75*sin(s*.083+1)];
export const cm=s=>{const c=c0(s),a=ffj(s-S1),b=ffj(s-S2);return[c[0]+a-1.75*b,c[1]+.22*a+.10*b]},rm=s=>(3.1-.35*ss(S1-1,S1+6,s)-.35*ss(S2-1,S2+4,s))*(1-.62*ss(SE-13,SE,s));
export default(eng,tN)=>{const scene=new T.Scene(),L=34;
 const W={tN:{value:tN},uS:{value:0},uT:{value:0},uPu:{value:0},uEnd:{value:0},uLp:{value:new T.Vector3()},uLi:{value:0}};
 let hf;const wall=id=>{const m=custom({side:T.DoubleSide,gloss:.75,uniforms:{...W,uId:{value:id}},decl:FN+'uniform float uS,uT,uPu,uEnd,uId;'+MD,surf:`void surf(inout vec3 p,inout vec3 n,vec2 q){float s=uId<.5?uS-1.5+q.y*${L.toFixed(1)}:(uId<1.5?S1:S2)-.6+q.y*30.;float a=q.x*6.2831853;vec2 c=uId<.5?cm(s):uId<1.5?ca(s):cb(s);float r=uId<.5?rm(s):rs(s,uId<1.5?S1:S2);r*=md(a,s);p=vec3(c+r*vec2(cos(a),sin(a)),-s);n=vec3(-cos(a),-sin(a),0.);vX=vec4(q.x,s,r,0.);}`,
  albedo:BUMP+`uniform sampler2D tN;uniform vec3 uLp;uniform float uLi;vec3 albedo(vec3 base,vec2 q,vec3 P,vec3 n,inout float gloss,inout float emi){float s=-P.z;vec2 xy=P.xy;
  ${id?'vec2 vm=xy-cm(s);if(length(vm)<rm(s)*md(an(vm),s)-.05)discard;':'vec2 va=xy-ca(s),vb=xy-cb(s);if(s>S1&&length(va)<rs(s,S1)*md(an(va),s)-.05)discard;if(s>S2&&length(vb)<rs(s,S2)*md(an(vb),s)-.05)discard;'}
  vec4 k=texture2D(tN,vec2(vX.x*3.,s*.075)),k2=texture2D(tN,vec2(vX.x*7.+.3,s*.16+.4));float w=k.a*2.4+.5*sin(vX.x*18.85);float rib=.5+.5*sin(s*2.5+w);float cell=smoothstep(0.,.28,k2.r),fib=texture2D(tN,vec2(vX.x*16.,s*.05)).a;
  float h=.20*rib*rib+.012*cell+.04*k.a+.010*fib;vec3 nb=bumpN(P,n,h);vec3 V=normalize(cameraPosition-P),L=uLp-P;float d2=dot(L,L);L/=sqrt(d2);
  float cap=1.-smoothstep(.02,.13,k.r);vec3 al=mix(vec3(.46,.022,.014),vec3(.20,.004,.012),cap);al*=.55+.6*fib;
  float I=min(uLi/(3.+d2*.42),1.9);vec3 c=al*vec3(1.,.72,.45)*I*(.75*max(dot(nb,L),0.)+.10);
  // backlit crests: thin bright rings that recede into the light; valleys stay deep crimson
  float cr=pow(rib,5.);c+=vec3(1.,.15,.028)*cr*(.45+.55*cell)*(1.-.5*cap)*(.05+.26*I)*(.8+.5*uPu);c+=vec3(.034,.0012,.0032)*(.6+.8*fib);
  vec3 H=normalize(L+V);c+=vec3(1.,.40,.12)*I*pow(max(dot(nb,H),0.),26.)*.22;
  // the wall sinks into deep crimson where it passes us
  c*=mix(vec3(.16,.05,.09),vec3(1.),smoothstep(1.6,8.5,length(cameraPosition-P)));emi=1.;return c;}`});
  const g=mesh(new T.PlaneGeometry(1,1,72,id?110:130),m);g.userData.noShadow=true;hf?hf.scene.add(g):(hf=half(eng,m),hf.scene.add(g),scene.add(hf.quad));return g};
 const WL=[wall(0),wall(1),wall(2)];
 const cU={uFl:{value:1},uLp:{value:new T.Vector3()},uLi:{value:0},uAc:{value:new T.Color(1,.24,.08)},uAw:{value:.3}},NC=600,cm0=cellMat(cU,true),ce=new Inst(cellGeo(22,14),cm0,NC,true),cf=new Inst(cellGeo(12,8),cm0,NC,true);for(const q of[ce,cf]){q.m.userData.noShadow=true;scene.add(q.m)}
 const CE=[];{const R=rng(31);for(let i=0;i<NC;i++){CE.push({s:R(),r:sqrt(R())*.90,a:R()*TAU,z:.27+.17*R(),v:.55+.9*R(),e:[R()*6,R()*6,R()*6],w:[R()-.5,R()-.5,R()-.5]});CE[i].c=new T.Color().setScalar(.7+.55*R())}}
 const D=new Drop();D.m.userData.noShadow=true;scene.add(D.m);
 const mM=wordMat(C.both,{side:'#7a3a06',front:.86}),mB=wordMat(C.body,{side:'#6a1408',front:.86}),w1=word(scene,'mạch',mM,{depth:.24,bevel:.02}),w2=word(scene,'máu',mB,{depth:.24,bevel:.02});for(const w of[w1,w2])w.g.traverse(o=>{o.userData.noShadow=true});
 return{b0:7,b1:10,N:b=>b>9.2||b<7.12?48:b<7.25||(b>8.8&&b<9.2)?34:22,scene,ov:false,draw(b,e,s_,N){
  const s=S(b),c=cm(s),v=(S(b+.01)-S(b-.01))/.02,pu=min(1.4,(v-3)/20);W.uS.value=s;W.uT.value=b;W.uPu.value=clamp(pu,0,1.2);
  WL[1].visible=s>S1-L&&s<S1+16;WL[2].visible=s>S2-L&&s<S2+16;
  const la=lerp(5.5,3.5,ph(b,9.3,10)),t=cm(s+la),r0=ss(6.9,7.25,b);
  // bank into each arm
  const bk=(h,d)=>b<h-.12?0:d*(E.ioS(ph(b,h-.12,h+.16))*exp(-max(0,b-h-.16)*2.4));const roll=.5*(1-r0)+.05*sin(b*2.3)-bk(8,.50)+bk(9,.62);
  const p=[c[0]+.25*sin(b*3.1)*(b>8.7?1:.35),c[1]+.30+.12*sin(b*2.3+1),-s],SY=.155*ss(9.35,8.95,b),fov=lerp(52,50,r0)+4*clamp(pu,0,1)+22*E.i3(ph(b,9.45,10));
  e.look(p,[t[0],t[1]+.12,-(s+la)],fov,{roll,ap:.050,fd:lerp(DW(b)>1?DW(b):6,6,ss(8.85,9,b)),sy:SY});
  // the words ride in front of us, level on screen while the vessel rolls round them
  const q0=e.cam.quaternion,X=new T.Vector3(1,0,0).applyQuaternion(q0),Y=new T.Vector3(0,1,0).applyQuaternion(q0),Z=new T.Vector3(0,0,1).applyQuaternion(q0),tv=tan(fov*PI/360),D0=DW(b),
   at=(px,py,d)=>{const k=tv*max(d,.02)/540,x=(px-960)*k,y=(540-py-SY*1080)*k;return[p[0]+X.x*x+Y.x*y-Z.x*d,p[1]+X.y*x+Y.y*y-Z.y*d,p[2]+X.z*x+Y.z*y-Z.z*d]};
  // cells
  cU.uFl.value=E.ioS(ph(b,6.98,7.20));const flow=1.10*s+2.2*(b-7);let n=0,n2=0;const LC=27,pk=ss(6.95,7.12,b)*ss(9.02,8.84,b);
  for(let i=0;i<NC;i++){const q=CE[i];let z=(q.s*LC+flow*(1.22-.50*q.r*q.r)*(.9+.2*q.v)-s)%LC;if(z<0)z+=LC;z-=1.0;const ss0=s+z,cc=cm(ss0),R=rm(ss0),an=q.a+.10*z*(q.v-1);
   let x=cc[0]+q.r*cos(an)*(R-.35),y=cc[1]+q.r*sin(an)*(R-.35),zz=-ss0;
   // camera space: the stream splits before the words, half goes over them, half under, and closes again behind the lens
   let dx=x-p[0],dy=y-p[1],dz=zz-p[2],u=dx*X.x+dy*X.y+dz*X.z,v=dx*Y.x+dy*Y.y+dz*Y.z,w=-(dx*Z.x+dy*Z.y+dz*Z.z),big=q.e[0]<.075;
   if(pk>0&&w>-.5){const g=pk*ss(10.5,4.0,w),lo=-(1.78+.10*q.v)*(big?.62:1),up=.34;let v2=v<0?lerp(v,lerp(lo,-3.05,clamp(-v/2.6)),1):lerp(up,3.0,clamp(v/2.7));v=lerp(v,v2,g)}
   {const rr=hypot(u,v)||.01,m=1.30*exp(-max(w-.3,0)*.62);if(rr<m*1.9){const r2=m+rr*(1.9-1)/1.9;u*=r2/rr;v*=r2/rr}}
   x=p[0]+X.x*u+Y.x*v-Z.x*w;y=p[1]+X.y*u+Y.y*v-Z.y*w;zz=p[2]+X.z*u+Y.z*v-Z.z*w;
   const sz=q.z*min(1,(LC-1-z)*.5)*lerp(.72,1,ph(b,7,7.25));const near=w<5.5,I=near?ce:cf,k=near?n++:n2++;I.col(k,q.c);I.set(k,x,y,zz,sz,sz,sz,q.e[0]+q.w[0]*flow*.55,q.e[1]+q.w[1]*flow*.5,q.e[2]+q.w[2]*flow*.55)}ce.done(n);cf.done(n2);
  // golden light leads the way
  const sl=s+lerp(10.5,8.0,ph(b,7,9)),lc=cm(sl);const lx=lc[0]+.8*sin(b*2.2),ly=lc[1]+.75+.35*cos(b*1.8);cU.uLp.value.set(lx,ly,-sl);W.uLp.value.set(lx*.5+lc[0]*.5,ly*.5+lc[1]*.5,-sl);W.uLi.value=lerp(16,34,ph(b,9.2,9.9))*(1+.35*clamp(pu,0,1));cU.uLi.value=lerp(12,22,ph(b,9.2,9.9))*(1+.4*clamp(pu,0,1));cU.uAw.value=.15+.12*clamp(pu,0,1);cU.uSp.value=ss(8.75,9.2,b);D.set(lx,ly,-sl,.20*(1+.2*clamp(pu,0,1)),.35,[0,0,-1]);D.m.visible=b>7.1;
  {const go=ph(b,8.80,9.03),em0=292*tv*DR/540,split=E.i2(go),wob=k=>.020*sin(b*2.4+k)+.10*k*exp(-max(0,b-7.08)*4)*sin((b-7.05)*17),lagr=clamp((bk(8,1)*.10+bk(9,1)*-.05),-.2,.2);
   const set=(w,px,py,rz,on)=>{const P0=at(px,py,D0);w.g.position.set(...P0);w.g.scale.setScalar(max(em0,1e-4));w.g.quaternion.copy(q0).multiply(new T.Quaternion().setFromEuler(new T.Euler(-split*.5*(py<640?-1:1),(960-px)*.00022,rz)));w.g.visible=on};
   const on=b>6.99&&D0>.12;set(w1,607-140*split,YW-330*split+10*sin(b*2),wob(.8)+lagr+.25*split,on);set(w2,1392+170*split,YW+16+300*split+10*sin(b*2+1.4),-wob(1.1)+lagr-.2*split,on);
   const ld=(w,i,g,t0,T1,dx,rr,up=1)=>{const o=w.mark(i,g);if(!o)return;const h=o.userData.home,l=bounce(b-t0,T1);o.position.set(h.x+(1-min(l,1))*dx,h.y+(1-l)*up,h.z+(1-min(l,1))*1.2);o.rotation.z=(1-l)*rr;o.visible=b>t0-T1};ld(w1,1,'n',7.13,.12,-.2,0,-.9);ld(w2,1,'s',7.19,.13,.5,2)}
  const li=ss(9.3,9.98,b),bg=lin('#ff6a1e').multiplyScalar(1.05+.35*clamp(pu,0,1)).lerp(lin('#ffd9a0').multiplyScalar(3.4),li*li);Object.assign(e.light,{dir:[.25,.55,.5],soft:.05,key:.30,sky:0,amb:.06,keyC:'#ffd2a8',skyC:'#ff9a70',bg,fa:lerp(8,1.0,li),fb:lerp(25,13,li),F:{x:0,y:0,z:-s,r:4,d:14}});
  Object.assign(e.post,{bloom:lerp(.38,1.1,li),th:lerp(.92,.6,li),vg:lerp(.42,.05,li),gr:.024,flash:.96*E.i4(ph(b,9.92,10)),flashC:'#ffe9c0'});hf.render(e,s_,N);return true}}};
// distance of the words ahead of the lens
const YW=655,DR=2.95,DW=b=>key(b,[[6.98,30],[7.05,DR,E.i2],[7.13,DR*.94,E.o2],[7.27,DR,E.ioS],[8.80,DR*.97],[9.03,.05,E.i3]]);
