// 17-20 hoa tay: the ridges of the whorl peel up arc by arc, swing open like an iris diaphragm and become 54 petals (golden angle), outside to inside, one layer per cue; stamens grow in the core; dive into it.
import {T,C,E,ph,clamp,lerp,lin,mesh,custom,Inst,Yarn,rnd} from './engine.js';
import {BLOOM} from './cues.js';
import {irisM,irisU,ACC} from './b_eye.js';
import {NZ} from './kit.js';
import {sin,cos,PI,TAU,exp,abs,min,max,floor,hypot,pow,sqrt,log,kf,sm,hit,pop,cam,D0} from './b_kit.js';
const GA=2.399963;
// per layer: petals, ring radius, length, half width, base radius, elevation, curl
export const LAY=[[9,3.40,2.62,.78,.74,.10,.34],[9,3.05,2.50,.76,.70,.22,.40],[8,2.65,2.30,.71,.64,.38,.46],[8,2.25,2.06,.64,.58,.56,.48],[7,1.85,1.68,.54,.53,.76,.48],[5,1.5,1.32,.44,.49,.96,.46],[4,1.15,1.02,.35,.46,1.12,.42],[4,.85,.78,.28,.44,1.24,.38]];
export const FX=.34,WE=2.80,WX=3.70;                                           // flower axis on screen (camera pan), size of the words beside it, distance of their inner edges from the axis
export function flower(e,R,tI){
 const P=[];LAY.forEach(([n,r0,L,W,rb,e0,e1],j)=>{for(let i=0;i<n;i++){const k=P.length;P.push({j,k,th:k*GA+.9,r0:r0*(1+.05*(rnd(k)-.5)),L:L*(1+.13*(rnd(k+99)-.5)),W:W*(1+.12*(rnd(k+7)-.5)),rb,e0:e0+.12*(rnd(k+31)-.5),e1:e1+.2*(rnd(k+57)-.5),s:rnd(k+13)})}});
 P.reverse();                                                                  // inner layers first: early depth test hides most of what lies below
 const N=P.length,nx=14,ny=30,pos=[],uv=[],nr=[],ix=[];for(let j=0;j<=ny;j++)for(let i=0;i<=nx;i++){const s=1-pow(1-j/ny,1.7),u=i/nx*2-1;uv.push(u*.5+.5,s);pos.push(u,s,0);nr.push(0,0,1);if(i<nx&&j<ny){const a=j*(nx+1)+i;ix.push(a,a+1,a+nx+1,a+1,a+nx+2,a+nx+1)}}
 const geo=new T.BufferGeometry();geo.setAttribute('position',new T.Float32BufferAttribute(pos,3));geo.setAttribute('uv',new T.Float32BufferAttribute(uv,2));geo.setAttribute('normal',new T.Float32BufferAttribute(nr,3));geo.setIndex(ix);
 const PET=`float snc(float x){return abs(x)<1e-3?1.:sin(x)/x;}
// petal surface: iA = angle, ring radius, length, half width; iB = base radius, elevation, curl, opening; seeds sd
void petal(float u,float s,vec4 iA,vec4 iB,float ly,float sd,float sw,out vec3 p,out vec3 Tn,out vec3 Nn2,out vec3 Wv){float k=iB.w,kk=clamp(k,0.,1.),L=iA.z*mix(mix(.16,.90,sw),1.,smoothstep(0.,1.,kk));
 float th=iA.x+kRt,h0=th+(1.-k)*sw*(-2.3+1.5708),h1=mix(L/iA.y*sw,.16*(sd-.5),k),pe=sin(3.14159*kk),e0=mix(1.35*(1.-sw),iB.y,k)+pe*.62*sw,e1=mix(-1.1*(1.-sw),iB.z,k)+pe*.85*sw;
 float ap=e0+h0,aq=e1+h1,bp=e0-h0,bq=e1-h1,cx=.5*s*(cos(ap+aq*s*.5)*snc(aq*s*.5)+cos(bp+bq*s*.5)*snc(bq*s*.5)),cy=.5*s*(sin(ap+aq*s*.5)*snc(aq*s*.5)-sin(bp+bq*s*.5)*snc(bq*s*.5)),cz=s*sin(e0+e1*s*.5)*snc(e1*s*.5);
 float ra=mix(mix(iB.x,iA.y,sw),iB.x,k),an=th-2.3*sw*(1.-k);vec3 c=vec3(cos(an)*ra,sin(an)*ra,mix(mix(.10+.30*ly,.05,sw),.10+.30*ly,kk))+L*vec3(cx,cy,cz);
 float H=h0+h1*s,El=e0+e1*s;vec3 W=vec3(-sin(H),cos(H),0.),Nn=vec3(-sin(El)*cos(H),-sin(El)*sin(H),cos(El));
 float w=mix(mix(.10,.30,sw)*smoothstep(0.,.12,s)*smoothstep(1.,.88,s),iA.w*1.66*pow(s+.004,.60)*pow(max(1.-s,0.),.42+.10*sd)*(1.+.12*s),smoothstep(mix(.10,.42,sw),1.,kk));
 float be=mix(.02,1.02-.35*s,kk)+.7*pe,a=u*be,ru=((.045*sin(s*15.+sd*40.+u*2.)*s+.05*s*s*sin(u*5.+sd*9.))*u*u-(.05+.10*sd)*smoothstep(.62,1.,abs(u))*smoothstep(.25,.9,s)-(.10+.16*fract(sd*7.))*s*s*s*s+(sd-.5)*.16*u*s*s)*iA.z*.62*kk;
 p=c+W*(w*sin(a)/be)+Nn*(w*(1.-cos(a))/be+ru);Nn2=Nn*cos(a)-W*sin(a);Wv=W*cos(a)+Nn*sin(a);Tn=vec3(cos(El)*cos(H),cos(El)*sin(H),sin(El));Wv*=1./max(w,.03);}`;
 const U={kRt:{value:0}},SW=j=>j<1?1:0;
 const mat=custom({side:T.DoubleSide,gloss:0,uniforms:U,vdecl:'attribute vec4 iA,iB,iD;uniform float kRt;'+PET,decl:NZ+'varying vec3 vW;varying vec2 vQ;',
  surf:'void surf(inout vec3 p,inout vec3 n,vec2 q){vec3 a,t,m,w;vec2 z=p.xy;petal(z.x,z.y,iA,iB,iD.x,iD.z,iD.w,a,t,m,w);p=iB.w<=0.?vec3(0.,0.,-50.):a;n=m;vW=w;vQ=z;vX=vec4(iD.x,mix(1.,clamp(iB.w,0.,1.),iD.w),iD.z,iD.y);}',
  albedo:`vec3 albedo(vec3 base,vec2 q,vec3 P,inout vec3 n,inout float gloss,inout float emi){float u=vQ.x,s=vQ.y,k=vX.y,ly=vX.x,sd=vX.z,m=smoothstep(.04,.62,k);emi=1.;gloss=0.;
 // veins: parallel lines that were ridges. They fade out before they can shimmer
 float v=u*(5.5-1.5*ly)+.30*sin(s*5.+sd*9.)*u,fw=fwidth(v)+1e-4,vf=1.-smoothstep(.12,.42,fw),x=fract(v)-.5,ax=abs(x)*2.;float ve=exp(-pow((1.-ax)/.16,2.))*vf*smoothstep(1.,.75,abs(u));
 float x3=fract(v*3.)-.5,ve3=exp(-pow((1.-abs(x3)*2.)/.30,2.))*(1.-smoothstep(.10,.32,fw*3.));
 float sl=(sign(x)*exp(-pow((1.-ax)/.30,2.))*vf*.060+sign(x3)*ve3*.018)*m;
 float rx=fract(u*1.4+.5)*2.-1.,rg=1.-abs(rx)*rx*rx*sign(rx);sl+=(1.-m)*(-rx*abs(rx)*1.6)*.12*1.4;                        // at first the three ridges it was made of
 float hv=fract(sd*13.7);vec3 rose=mix(vec3(.62,.045,.085),vec3(.78,.075,.075),hv),cor=mix(vec3(.93,.205,.120),vec3(1.,.330,.150),hv),lip=mix(vec3(1.,.50,.34),vec3(1.,.66,.42),ly);
 float al=s+.10*(vn2(vec2(u*3.+sd*50.,s*2.))-.5);vec3 c=mix(rose,cor,smoothstep(.05,.62,al-.10*u*u));c=mix(c,lip,smoothstep(.72,1.04,al+.16*u*u*u*u)*.85);c=mix(c,vec3(1.,.62,.22),smoothstep(.16,.0,s)*(.35+.5*ly));
 float st=vn2(vec2(u*46.+sd*90.,s*5.)),sf=1.-smoothstep(.25,.9,fwidth(u*46.));c*=1.+(st-.5)*.34*sf+(vn2(vec2(u*9.+sd*31.,s*9.))-.5)*.16;sl+=(st-.5)*.10*sf*m;c*=.86+.28*sd;c=mix(c,c*c*1.05+vec3(.02,0.,.01),.45*ve*vf+.16*ve3);
 n=normalize(n+vW*sl*(gl_FrontFacing?1.:-1.)*-1.);
 c=mix(mix(vec3(.225,.046,.034),vec3(.56,.270,.190),smoothstep(.1,.9,rg)),c,m);
 vec3 V=normalize(cameraPosition-P);float occ=mix(1.,mix(.26,1.,smoothstep(.0,.62,s))*mix(.80,1.,smoothstep(1.,.5,abs(u))),m);
 float nl=dot(n,uL),nd=dot(n,uD);vec3 bn=n*uB.x*(nl>0.?3.:-3.),t1=normalize(cross(n,vec3(.3,.9,.2)))*.085,t2=cross(n,t1);float ja=6.2832*hs(gl_FragCoord.yx+uB.y),ca=cos(ja),si=sin(ja);
 float sa=(sh(uML,tL,P+bn+t1*ca+t2*si,.004)+sh(uML,tL,P+bn-t1*(.5*ca+.866*si)-t2*(.5*si-.866*ca),.004)+sh(uML,tL,P+bn-t1*(.5*ca-.866*si)-t2*(.5*si+.866*ca),.004))/3.,sd2=sh(uMD,tD,P+n*uB.x*(nd>0.?8.:-8.),.014);vec3 sk=mix(uSkyC,vec3(1.,.60,.52),.65*m);
 vec3 thr=mix(c,sqrt(c)*vec3(.95,.34,.20),.45)*mix(.25,1.45,m);                                                                               // light through the petal
 vec3 o=(nl>0.?c:thr*(1.-.35*ve))*uKeyC*uKey*abs(nl)*sa+(nd>0.?c:thr)*sk*uSky*abs(nd)*sd2*occ+c*sk*uAmb*occ+c*c*vec3(.95,.20,.14)*uKey*.10*m*(.35+.65*s);
 vec3 H=normalize(uL+V);float sp=max(dot(n,H),0.);o+=uKeyC*uKey*sa*step(0.,nl)*(.050*pow(sp,7.)+.018*pow(sp,34.))*(1.-.5*ve)*(.7+.6*st);
 o+=c*sk*uSky*.35*pow(1.-abs(dot(n,V)),3.);return o*mix(1.,.80,m);}`});
 const I=new Inst(geo,mat,N);for(let i=0;i<N;i++)I.set(i,0,0,0,1);I.attr('iA',4,i=>[P[i].th,P[i].r0,P[i].L,P[i].W]);const aB=I.attr('iB',4,i=>[P[i].rb,P[i].e0,P[i].e1,0]);I.attr('iD',4,i=>[P[i].j/7,P[i].k/N,P[i].s,SW(P[i].j)]);I.done();I.m.renderOrder=-1;R.sc.add(I.m);
 // the same surface on the CPU, for the dew
 let RBO=0;                                                                    // the petals make way for the iris
 const snc=x=>abs(x)<1e-3?1:sin(x)/x,surf=(p,k,u,s)=>{const kk=clamp(k),sw=SW(p.j),th=p.th+U.kRt.value,rb=p.rb+RBO,L=p.L*lerp(lerp(.16,.9,sw),1,sm(0,1,kk)),h0=th+(1-k)*sw*(-2.3+PI/2),h1=lerp(L/p.r0*sw,.16*(p.s-.5),k),pe=sin(PI*kk),e0=lerp(1.35*(1-sw),p.e0,k)+pe*.62*sw,e1=lerp(-1.1*(1-sw),p.e1,k)+pe*.85*sw,ap=e0+h0,aq=e1+h1,bp=e0-h0,bq=e1-h1,cx=.5*s*(cos(ap+aq*s/2)*snc(aq*s/2)+cos(bp+bq*s/2)*snc(bq*s/2)),cy=.5*s*(sin(ap+aq*s/2)*snc(aq*s/2)-sin(bp+bq*s/2)*snc(bq*s/2)),cz=s*sin(e0+e1*s/2)*snc(e1*s/2),ra=lerp(lerp(rb,p.r0,sw),rb,k),an=th-2.3*sw*(1-k),ly=p.j/7,H=h0+h1*s,El=e0+e1*s,w=lerp(lerp(.1,.3,sw)*sm(0,.12,s)*sm(1,.88,s),p.W*1.66*pow(s+.004,.6)*pow(max(1-s,0),.42+.1*p.s)*(1+.12*s),sm(lerp(.1,.42,sw),1,kk)),be=lerp(.02,1.02-.35*s,kk)+.7*pe,a=u*be,A=w*sin(a)/be,B=w*(1-cos(a))/be;
  const W=[-sin(H),cos(H),0],Nn=[-sin(El)*cos(H),-sin(El)*sin(H),cos(El)],c=[cos(an)*ra+L*cx,sin(an)*ra+L*cy,lerp(lerp(.1+.3*ly,.05,sw),.1+.3*ly,kk)+L*cz];return{p:[0,1,2].map(i=>c[i]+W[i]*A+Nn[i]*B),n:[0,1,2].map(i=>Nn[i]*cos(a)-W[i]*sin(a))}};
 const DW=[];for(let i=0;i<46;i++){const p=P.filter(p=>p.j<5)[floor(rnd(i+400)*41)];DW.push({p,u:(rnd(i+500)-.5)*1.3,s:.42+.5*rnd(i+600),r:.028+.055*pow(rnd(i+700),2.2)})}
 const dew=new Inst(new T.SphereGeometry(1,24,16),custom({uniforms:{},albedo:`vec3 albedo(vec3 b,vec2 q,vec3 P,inout vec3 n,inout float gloss,inout float emi){emi=1.;gloss=0.;vec3 V=normalize(cameraPosition-P);float f=1.-max(dot(n,V),0.),nl=dot(n,uL);float s=sh(uML,tL,P+n*uB.x*6.,.004);
 vec3 c=vC*(.30+.95*pow(max(-nl*.8+.35,0.),1.4)*s*uKey*.55+.25*f);vec3 r=reflect(-V,n);c+=vec3(1.,.95,.86)*(3.2*pow(max(dot(r,uL),0.),160.)*s+.55*smoothstep(.55,.9,dot(r,normalize(vec3(-.4,.75,.6))))*.35)+uSkyC*pow(f,4.)*.55;return c;}`}),DW.length,true);DW.forEach((d,i)=>dew.col(i,new T.Color(.96,.24+.1*d.p.j/7,.15)));R.sc.add(dew.m);
 // ---------------- stamens and the golden core
 const ns=300,st=new Yarn({n:ns,seg:12,silk:.5,gloss:0,uniforms:{kG:{value:0},kF:{value:0},kRt:U.kRt},decl:'uniform float kG,kF,kRt;',path:`vec3 path(float u,vec4 A,vec4 B){float g=kG*A.z,e=mix(A.w,.10,kF),r=A.y+(1.-B.y*u*u*.3)*u*g*cos(e+B.x*u),z=.40+u*g*sin(e+B.x*u*.5);float a=A.x+kRt+B.z*u*u*(1.-kF);return vec3(cos(a)*r,sin(a)*r,z);}`,
  thick:'float thick(float u,vec4 A,vec4 B){return mix(.75,1.,u)+1.9*smoothstep(.78,.84,u)*smoothstep(1.02,.96,u)*(1.-.75*kF);}',tint:'vec3 tint(float u,float a,vec4 A,vec4 B,vec3 c,inout float emi){emi=.18+.2*kF;return mix(vec3(1.,.40,.05)*mix(.30,1.,u),vec3(1.,.60,.12)*(.75+.5*B.w),smoothstep(.76,.83,u));}'});
 for(let i=0;i<ns;i++){const t=(i%3)/3;st.set(i,[i*GA+rnd(i)*.02,.42+.10*t,.50+.30*rnd(i+5)+.12*t,1.30-.70*t+.25*(rnd(i+9)-.5)],[-.35+.5*(rnd(i+2)-.5),rnd(i+3),.25*(rnd(i+4)-.5),rnd(i+6)],C.sun,.0155)}st.done();R.sc.add(st.mesh);
 const core=mesh(new T.SphereGeometry(1,64,40),custom({col:'#F0A018',gloss:.35,albedo:`vec3 albedo(vec3 b,vec2 q,vec3 P,inout vec3 n,inout float gloss,inout float emi){float best=9.;vec2 p=vLocal.xy*1.02;float a=0.;for(int i=0;i<34;i++){float r=sqrt((float(i)+.6)/34.)*.93;vec2 c=vec2(cos(a),sin(a))*r;a+=2.399963;best=min(best,dot(p-c,p-c));}float d=sqrt(best);vec3 c=mix(vec3(1.,.52,.07),vec3(.30,.17,.02),smoothstep(.055,.085,d)*(1.-smoothstep(.085,.13,d)));c=mix(c,vec3(1.,.70,.20),smoothstep(.055,.02,d));n=normalize(n+vec3(0.,0.,.4));emi=.32;return c;}`}));core.position.z=.40;R.sc.add(core);
 const IU=irisU(tI),iris=irisM(IU);iris.position.z=.72;IU.kLU.value.set(99,1);IU.kLL.value.set(-99,1);IU.kLw.value=0;IU.kCut.value=1;R.sc.add(iris);     // the iris of the next picture opens in the heart of the flower
 const arr=[I.m,st.mesh,core,iris,dew.m];
 function show(v){for(const m of arr)m.visible=v}
 const op=(p,b)=>{const t=b-BLOOM[p.j]-.030*p.s;return t<=0?0:1-exp(-t*(p.j<4?6.4:9))*(1+t*1.6)+.05*exp(-t*3)*sin(t*9)};
 const {vân,tay,hoa}=R.words,LET=R.LET,KW=WE/3.3;
 function words(b){                                                             // 17: the opening petals kick the left word out and shove the right one aside
  const k=hit(b-17,.015,11,7);tay.scale.setScalar(lerp(1,KW,k));tay.position.set(lerp(1.7,WX,k),lerp(R.BASE,-.241*WE,k),lerp(LET,.0,k));
  const t=ph(b,16.91,17.09),u=E.i2(t);vân.visible=t<1;if(t>0){vân.position.set(-1.7-10*u,R.BASE+8*u,LET+8*u);vân.rotation.set(-1.2*u,-.9*u,.8*u)}
  const f=ph(b,16.86,17);hoa.visible=f>0;hoa.scale.setScalar(KW);hoa.position.set(-WX,-.241*WE,f<1?9*(1-f*f):.45*exp(-(b-17)*9)*abs(sin((b-17)*17)));hoa.children.forEach((l,i)=>{l.position.z=f<1?(2-i)*.6*(1-f):.22*exp(-(b-17-.03*i)*8)*abs(sin(max(0,b-17-.03*i)*20))});
  const o=E.i3(ph(b,19.05,19.7));hoa.position.x-=8.5*o;tay.position.x+=8.5*o}
 function draw(b,e){const L=e.light;show(true);R.state(b);words(b);const FU=R.FU;
  U.kRt.value=.5*E.i3(ph(b,19,20));RBO=.78*E.i2(ph(b,19.4,20));for(let i=0;i<N;i++){aB.array[i*4]=P[i].rb+RBO;aB.array[i*4+3]=op(P[i],b)}aB.needsUpdate=true;
  DW.forEach((d,i)=>{const t=b-BLOOM[d.p.j]-.35-.5*rnd(i+800),g=t<=0?0:hit(t,.25,14,6);if(g<=0||b>19.9){dew.set(i,0,0,-60,.001);return}const q=surf(d.p,op(d.p,b),d.u,d.s),r=d.r*g;dew.set(i,q.p[0]+q.n[0]*r*.55,q.p[1]+q.n[1]*r*.55,q.p[2]+q.n[2]*r*.55,r)});dew.done();
  // the finger lets go: its ridges are gone layer by layer, it sinks back into the dark within about a beat
  let pl=5.2;BLOOM.forEach((t,i)=>{pl-=(i<4?.95:.4)*hit(b-t,0,9,5)});FU.kPl.value=pl;const bk=E.ioS(ph(b,17.05,18.1));FU.kDk.value=bk*.96;FU.kZ.value=-6*E.i2(ph(b,17.05,18.2));FU.kY.value=-13*E.i2(ph(b,17.12,18.0));FU.kShd.value=1-ph(b,17,17.3);FU.kGl.value*=1-ph(b,17,17.6);R.fg.m.visible=b<18.02;R.fg.bg.u.kB.value=1;R.fg.bg.u.kD.value=bk;
  st.u.kG.value=.30*E.ioS(ph(b,18.02,18.5))+.70*hit(b-18.5,.08,9,4);st.mesh.visible=b>18.02;st.u.kF.value=E.i2(ph(b,19.3,20));const cg=hit(b-18.1,.1,9,4);core.scale.set(.46*cg+.001,.46*cg+.001,.30*cg+.001);core.visible=b<19.9;
  const pk=ph(b,19.5,20),D5=D0/5.27;iris.visible=pk>0;IU.kSc.value=5.27/.8403*D5/(D5-.32);IU.kC.value.set(0,0,3.45*E.i2(pk)+1e-3,6.7*E.i2(pk)*lerp(.8,1,pk)+.02);IU.kRf.value=E.i2(pk);IU.kRo.value=(U.kRt.value-.5);core.position.z=.40-.9*E.i2(ph(b,19.5,19.9));
  const dq=E.ioS(ph(b,19.6,19.99)),dk=.84/527/3.824*(3.824-.55);R.drop.set((ACC.x-960)*dk*dq,(540-ACC.y)*dk*dq,lerp(lerp(.10,.78,cg),.95,dq),lerp(.20*(1+.35*pop(b-17,12,5)),.029,E.o2(ph(b,19.5,19.96))),.55*dq,[-.52,-.85,0]);
  const S=exp(kf(b,[[17,log(1.045)],[17.12,log(1.0),E.o3],[19,log(1.0)],[20,log(5.27),E.i3]]))*(1+.035*pop(b-17,11,5)+.012*BLOOM.slice(1,4).reduce((s,t)=>s+pop(b-t,14,6),0));
  cam(e,{S,x:lerp(kf(b,[[17,-.35],[17.2,-FX,E.o3]]),0,E.ioS(ph(b,19,19.8))),y:kf(b,[[17,-.12],[17.3,0,E.ioS]]),z:lerp(0,.4,ph(b,18,20)),az:kf(b,[[17,.07],[18.4,-.05,E.ioS],[20,0,E.ioS]]),el:kf(b,[[17,-.02],[18.4,-.13,E.ioS],[20,0,E.ioS]]),roll:kf(b,[[17,0],[19,-.05,E.ioS],[20,-.14,E.i2]]),ap:.12*ph(b,17.4,18.2)/S,fd:undefined});
  const q=E.ioS(ph(b,16.95,17.9));Object.assign(L,{key:lerp(2.5,2.7,q),sky:lerp(.42,.62,q),amb:lerp(.10,.13,q),keyC:'#ffe6c4',skyC:'#cfe6e2',bg:'#0A2B30',soft:lerp(.07,.11,q),F:{x:0,y:0,z:0,r:lerp(10.5,lerp(10,3.9/max(1,S*.45),ph(b,19.4,19.8)),E.ioS(ph(b,17.1,17.4))),d:40}});L.dir=[lerp(-.80,-.62,q),lerp(.46,.70,q),lerp(.47,.46,q)];Object.assign(e.post,{bloom:.20,th:.95});return 1}
 return{draw,show,words}}
