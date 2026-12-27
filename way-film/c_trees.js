// Trees: 8 species modelled leaf by leaf, baked once into an atlas (normal + light) from 6 heights, then drawn as real lit impostors:
// 2 triangles per tree, thousands of trees, true leafy outlines. The nearest trees use the leaf model itself.
import {T,C,lin,clamp,lerp,mesh,shared} from './engine.js';
import {rng} from './kit.js';
import {cm,N0} from './c_lib.js';
const {sin,cos,PI,abs,max,min,floor,hypot,sqrt,acos}=Math;
export const KINDS=8,ROWS=6,CELL=256,HS=1.3,NV=14;          // species, view heights, cell px, half size of a cell in crown units
const ELEV=[2,20,38,56,74,90].map(a=>a*PI/180);
export const YC=[.52,.52,.62,.95,.80,.62,.72,.95];  // middle of the crown above its foot
// leaves: [px,py,pz, nx,ny,nz (soft normal), light, height, young, size, dir xyz]
function species(k){const R=rng(91+k*17),L=[],leaf=(p,n,li,yo,sz,d)=>L.push({p,n,li,yo,sz,d});
 const nrm=v=>{const l=hypot(...v)||1;return v.map(q=>q/l)};
 const clump=(c,r,cnt,o={})=>{for(let i=0;i<cnt;i++){const y=1-2*R(),a=R()*6.283,q=sqrt(1-y*y),d=[cos(a)*q,y,sin(a)*q];if(d[1]<-.45)continue;const rr=r*(.72+.34*sqrt(R())),fl=o.fl??1,p=[c[0]+d[0]*rr,c[1]+d[1]*rr*fl,c[2]+d[2]*rr],out=nrm([p[0],(p[1]-YC[k])*1.3,p[2]]),face=d[0]*out[0]+d[1]*out[1]+d[2]*out[2];
   const n=nrm([d[0]*.8+out[0]*.45+(R()-.5)*.95,d[1]*.8+out[1]*.45+.25+(R()-.5)*.8,d[2]*.8+out[2]*.45+(R()-.5)*.95]);leaf(p,n,clamp((.42+.42*max(face,0)+.30*d[1])*(.62+.62*(rr/r-.72)/.34)*(.8+.4*R()),.05,1.15),R(),o.sz??(.062+.04*R()),nrm([d[0]+(R()-.5)*1.6,d[1]*.4+(R()-.5)*1.2-.2,d[2]+(R()-.5)*1.6]))}};
 const dome=(K,rad,h,y0,cr,cnt,o)=>{for(let i=0;i<K;i++){const u=(i+.5)/K,a=i*2.39996+R()*.8,q=sqrt(u)*rad*(.92+.16*R());clump([cos(a)*q,y0+h*sqrt(max(0,1-(q/rad)**2*.92))*(.9+.2*R()),sin(a)*q],cr*(.75+.5*R())*(1-.15*u),cnt,o)}};
 if(k==0)dome(15,.72,.42,.28,.33,430);else if(k==1)dome(22,.76,.36,.26,.25,300);
 else if(k==2){dome(12,.52,.55,.42,.32,360);dome(8,.58,.1,.36,.28,220)}
 else if(k==3){for(let t=0;t<4;t++)dome([7,6,5,2][t],[.56,.50,.38,.14][t],.12,[.36,.72,1.08,1.42][t],[.25,.25,.23,.2][t],270)}
 else if(k==4){for(let i=0;i<13;i++){const a=i*2.39996,q=sqrt((i+.4)/13)*.86;clump([cos(a)*q,.98-.24*q*q+.10*R(),sin(a)*q],.27*(.8+.4*R()),340,{fl:.55})}dome(5,.4,.1,.6,.2,110,{fl:.6})}
 else if(k==5){for(let f=0;f<19;f++){const a=f*2.39996,up=.95-1.15*(f/19),l=.95+.15*R();for(let i=0;i<46;i++){const t=(i+.5)/46,y=.62+up*t*.75-1.05*t*t*(.55+.3*(1-up)),r=l*t*(1-.10*t);const px=cos(a)*r,pz=sin(a)*r,w=.30*sin(PI*min(1,t*1.02+.06))**.7;for(const s of[-1,1]){const e=[-sin(a)*s,-.35,cos(a)*s],n=nrm([cos(a)*.35-sin(a)*s*.35,1,sin(a)*.35+cos(a)*s*.35]);leaf([px+e[0]*w*.5,y+e[1]*w*.35,pz+e[2]*w*.5],n,clamp(.42+.5*t+.15*up),.35+.4*R(),.045+w*.52,nrm([e[0]+cos(a)*.7,e[1]-.15,e[2]+sin(a)*.7]))}}}}
 else if(k==6){for(let f=0;f<26;f++){const a=f*2.39996+R(),l=.55+.5*R(),h=1.05+.35*R();for(let i=0;i<85;i++){const t=.18+.82*(i+.5)/85,r=l*t*t*t*.95+.12*t,y=h*(t-.42*t*t*t*t*t*1.1),sp=.16*(1-abs(t-.6))*1.2,q=[cos(a)*r+(R()-.5)*sp*1.5,y+(R()-.5)*sp,sin(a)*r+(R()-.5)*sp*1.5],o=nrm([q[0],.5,q[2]]);leaf(q,nrm([o[0]+(R()-.5)*.7,o[1]+.35+(R()-.5)*.5,o[2]+(R()-.5)*.7]),clamp(.22+.75*t*(.7+.5*R())),.5+.5*R(),.095,nrm([cos(a)+(R()-.5),-.9*t,sin(a)+(R()-.5)]))}}}
 else{for(let t=0;t<9;t++){const y=.30+t*.165,r=.60*(1-t/9.6);const m=max(3,9-t);for(let i=0;i<m;i++){const a=i/m*6.283+t*.7+R()*.3;clump([cos(a)*r*.75,y-.03*R(),sin(a)*r*.75],.13+.17*(1-t/9),110,{fl:.7,sz:.05+.025*R()})}}}
 // two triangles per leaf, folded along the midrib
 const m=L.length,pos=new Float32Array(m*12),nor=new Float32Array(m*12),aL=new Float32Array(m*12),ix=new Uint32Array(m*6);L.forEach((q,i)=>{const d=q.d,n=q.n;let s=[d[1]*n[2]-d[2]*n[1],d[2]*n[0]-d[0]*n[2],d[0]*n[1]-d[1]*n[0]];s=nrm(s);const l=q.sz,w=l*.40,P=q.p;
  [[-l*.5*d[0],-l*.5*d[1],-l*.5*d[2]],[s[0]*w-n[0]*w*.2,s[1]*w-n[1]*w*.2,s[2]*w-n[2]*w*.2],[l*.6*d[0],l*.6*d[1],l*.6*d[2]],[-s[0]*w-n[0]*w*.2,-s[1]*w-n[1]*w*.2,-s[2]*w-n[2]*w*.2]].forEach((v,j)=>{pos.set([P[0]+v[0],P[1]+v[1],P[2]+v[2]],i*12+j*3);const t=j==1?.35:j==3?-.35:0;nor.set(nrm([n[0]+s[0]*t,n[1]+s[1]*t,n[2]+s[2]*t]),i*12+j*3);aL.set([q.li,P[1],q.yo],i*12+j*3)});ix.set([0,1,2,0,2,3].map(v=>v+i*4),i*6)});
 const g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(pos,3));g.setAttribute('normal',new T.BufferAttribute(nor,3));g.setAttribute('aL',new T.BufferAttribute(aL,3));g.setIndex(new T.BufferAttribute(ix,1));return g}
let AT;export function atlas(R){if(AT)return AT;const W=KINDS*CELL,H=ROWS*CELL,rt=()=>new T.WebGLRenderTarget(W,H,{type:T.UnsignedByteType,minFilter:T.LinearMipmapNearestFilter,magFilter:T.LinearFilter,generateMipmaps:true,depthBuffer:true});
 const G=Array.from({length:KINDS},(_,k)=>species(k)),tN=rt(),tC=rt(),VS='attribute vec3 aL;varying vec3 vN,vA;void main(){vN=(viewMatrix*vec4(normal,0.)).xyz;vA=aL;gl_Position=projectionMatrix*viewMatrix*vec4(position,1.);}';
 const M=[new T.ShaderMaterial({side:T.DoubleSide,vertexShader:VS,fragmentShader:'varying vec3 vN,vA;void main(){gl_FragColor=vec4(normalize(vN)*.5+.5,1.);}'}),new T.ShaderMaterial({side:T.DoubleSide,vertexShader:VS,fragmentShader:'varying vec3 vN,vA;void main(){gl_FragColor=vec4(vA.x*.85,clamp(vA.y*.6,0.,1.),vA.z,1.);}'})];
 const sc=new T.Scene(),me=mesh(G[0],M[0]),cam=new T.OrthographicCamera(-HS,HS,HS,-HS,.1,20);sc.add(me);const ac=R.autoClear;R.autoClear=false;
 [[tN,'#8080f0'],[tC,'#101a80']].forEach(([t,c],j)=>{me.material=M[j];R.setRenderTarget(t);R.setClearColor(new T.Color().setStyle(c,T.LinearSRGBColorSpace),0);t.scissorTest=false;t.viewport.set(0,0,W,H);R.setRenderTarget(t);R.clear();for(let k=0;k<KINDS;k++)for(let r=0;r<ROWS;r++){me.geometry=G[k];const a=ELEV[r];cam.position.set(0,YC[k]+sin(a)*8,cos(a)*8);cam.up.set(0,cos(a),-sin(a));cam.lookAt(0,YC[k],0);cam.updateMatrixWorld();t.viewport.set(k*CELL,r*CELL,CELL,CELL);t.scissor.set(k*CELL,r*CELL,CELL,CELL);t.scissorTest=true;R.setRenderTarget(t);R.render(sc,cam)}t.scissorTest=false;t.viewport.set(0,0,W,H)});
 // outline of every picture as a polygon of NV corners, so that far trees can be drawn opaque
 const px=new Uint8Array(W*H*4),out=new Float32Array(NV*KINDS*ROWS*4);R.readRenderTargetPixels(tN,0,0,W,H,px);for(let k=0;k<KINDS;k++)for(let r=0;r<ROWS;r++){const a=(x,y)=>px[((r*CELL+Math.round((y*.5+.5)*(CELL-1)))*W+k*CELL+Math.round((x*.5+.5)*(CELL-1)))*4+3]>110;
  for(let i=0;i<NV;i++){let best=0;for(const w of[-.10,0,.10]){const t=(i+w)/NV*6.28319;let l=0;for(let d=.95;d>0;d-=.012)if(a(cos(t)*d,sin(t)*d)&&a(cos(t)*(d-.03),sin(t)*(d-.03))){l=d;break}best=max(best,l)}out[(i+(r*KINDS+k)*NV)*4]=best*.965}}
 const O=new T.DataTexture(out,NV*KINDS,ROWS,T.RGBAFormat,T.FloatType);O.minFilter=O.magFilter=T.NearestFilter;O.needsUpdate=true;
 R.setRenderTarget(null);R.autoClear=ac;return AT={N:tN.texture,C:tC.texture,O,G}}
// ---------------------------------------------------------------- lighting shared by impostor and leaf model. in: n, lt (light,height,young), vC colour, vI (surface height, -, shade seed, -)
const DECL='uniform sampler2D aN,aC,tN;uniform float uT,uMist,uMh,uGlowC,uRow,uAb;uniform vec3 uMistC;varying vec4 vI,vF;';
const FOGV=`{vec3 d=P-cameraPosition;float ds=length(d);d/=ds;float f=smoothstep(uFogA,uFogB,ds);if(uHf.x>0.){float t=d.y*ds/uHf.z,q=abs(t)<1e-3?1.:(1.-exp(-clamp(t,-30.,30.)))/t;f=1.-(1.-f)*exp(-min(uHf.x*exp(-(cameraPosition.y-uHf.y)/uHf.z)*ds*q,40.));}vec3 k=normalize(vec3(d.x,max(d.y,0.)+1e-4,d.z));float s=max(dot(k,uSun),0.);vF=vec4(mix(uBg,uZen,pow(clamp(k.y,0.,1.),.55))+uSunC*uGlow*(.22*pow(s,5.)+.5*pow(s,70.)),f);}`;
export const MIST=h=>`float mz=texture2D(tN,vP.xz*.023+vec2(0.,uT*.050)).r*.72+texture2D(tN,vP.xz*.071+vec2(.3,uT*.11)).b*.28,mS=.30*(1.-min(uMist,1.)),mD=smoothstep(.43-.25*max(uMist-1.,0.)+mS,.60+mS,mz),mH=uMh*(.25+1.25*mD);float m=step(.003,uMist)*mD*(1.-smoothstep(.45*mH,mH,${h}));float mg=.86+.30*smoothstep(.45,.85,mz);`;
const SHADE=`float hh=lt.y*1.67;vec3 alb=vC*(.16+1.18*lt.x)*mix(vec3(.66,.84,.90),vec3(1.16,1.05,.74),lt.z*.55+.45*smoothstep(.2,1.1,hh));
float ao=(.12+.88*smoothstep(.10,.95,hh))*(.30+.70*lt.x);float nl=dot(n,uL),a=sh(uML,tL,vP+n*uB.x*1.2,.003);
c=alb*(uKeyC*(uKey*a*max((nl+.30)/1.30,0.))+uSkyC*(uAmb*ao*(.60+.40*n.y)));
float bk=max(dot(-V,uL),0.),rim=1.-max(dot(n,V),0.);c+=vC*vec3(1.55,1.22,.40)*uKeyC*(uKey*a*uGlowC*lt.x*(.06+.10*lt.z+rim*rim*(.10+1.25*bk*bk)));
${MIST('mix(vI.x,vP.y,uAb)')}c=mix(c,uMistC*mg,m);
gl_FragColor=vec4(mix(c,vF.rgb,vF.a),1.);`;
const UNI='uniform float uFogA,uFogB,uSky,uKey,uAmb,uGlow,uEnv;uniform vec3 uBg,uKeyC,uSkyC,uL,uD,uZen,uSun,uSunC;uniform vec4 uHf;uniform mat4 uML,uMD;uniform sampler2D tL,tD;uniform vec2 uB;';
const SHF='float hs(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}float sh(mat4 M,sampler2D t,vec3 p,float r){vec4 q=M*vec4(p,1.);vec3 c=q.xyz*.5+.5;c.xy+=(vec2(hs(gl_FragCoord.xy+uB.y),hs(gl_FragCoord.yx+uB.y*1.7+9.))-.5)*r;if(c.x<0.||c.x>1.||c.y<0.||c.y>1.||c.z>1.)return 1.;return texture2D(t,c.xy).r<c.z?0.:1.;}';
const o1=(a,b)=>a??b;
const V0='varying vec3 vP,vC,vR,vUp,vN,vA;varying vec2 vU;';
// Forest: add() trees once, then every sub-frame write pos (foot) and nor (up axis) and call draw().
export class Forest{
 constructor(n,A,o={}){this.n=n;this.at=A;this.S=new Float32Array(n*4);this.kind=new Uint8Array(n);this.Col=new Float32Array(n*3);this.pos=new Float32Array(n*3);this.nor=new Float32Array(n*3).fill(0);this.k=0;this.g=new T.Group();this.D=new Uint16Array(n);this.ord=new Uint32Array(n);this.big=new Uint8Array(n);
  this.U={aN:{value:A.N},aC:{value:A.C},tN:{value:N0().tex},uT:{value:0},uMist:{value:o.mist??.9},uMh:{value:o.mh??.7},uGlowC:{value:1},uRow:{value:0},uMistC:{value:lin('#F3DDB8')},uAb:{value:o.abs??0}};this.o=o}
 // one tree: radius, yaw, kind, colour (T.Color), vertical stretch
 add(s,yaw,kind,col,ys=1){const k=this.k++;this.S.set([s,yaw,ys,0],k*4);this.kind[k]=kind;this.Col.set([col.r,col.g,col.b],k*3);return k}
 at3(i,x,y,z,a=0,b=1,c=0){this.pos.set([x,y,z],i*3);this.nor.set([a,b,c],i*3)}
 build(){const n=this.k,u={...shared,...this.U},at=(g,k,d,cap)=>{const a=new T.InstancedBufferAttribute(new Float32Array(cap*d),d);a.setUsage(T.DynamicDrawUsage);g.setAttribute(k,a);return a};
  const quad=(pos,ix)=>{const g=new T.InstancedBufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(pos,3));g.setIndex(ix);return g};
  // impostor quads
  const fan=[0,0,-1],fi=[];for(let i=0;i<NV;i++){fan.push(cos(i/NV*6.28319),sin(i/NV*6.28319),i);fi.push(0,i+1,(i+1)%NV+1)}
  const g=this.gI=quad(fan,fi),nc=min(n,o1(this.o.cut,1600)),h=this.gH=quad([-1,-1,0,1,-1,0,1,1,0,-1,1,0],[0,1,2,0,2,3]);this.nc=nc;this.iP=at(g,'iP',4,n);this.iN=at(g,'iN',4,n);this.iC=at(g,'iC',4,n);this.hP=at(h,'iP',4,nc);this.hN=at(h,'iN',4,nc);this.hC=at(h,'iC',4,nc);
  const yc=`float yc=${'k<.5?A:k<1.5?B:k<2.5?C:k<3.5?D:k<4.5?E:k<5.5?F:k<6.5?G:H'.replace(/[A-H]/g,q=>YC['ABCDEFGH'.indexOf(q)].toFixed(3))};`;
  const VI=cut=>`${V0}${UNI}${DECL}attribute vec4 iP,iN,iC;uniform sampler2D aO;
void main(){float k=floor(iN.w),sd=fract(iN.w);${yc}float s=iP.w,ys=iC.w;vec3 Y=iN.xyz,ce=iP.xyz+Y*(yc*s*ys),W=normalize(cameraPosition-ce),R=cross(Y,W);float l=length(R);R=l>1e-3?R/l:vec3(1.,0.,0.);vec3 Q=cross(W,R);float el=clamp(asin(clamp(dot(W,Y),-1.,1.)),0.,1.5708);
float mir=sd<.5?1.:-1.;vec2 q=position.xy;float sy=mix(ys,1.,sin(el));float row=clamp((el-.035)/.3142,0.,4.999);row=floor(row+fract(sd*7.+uRow));${cut?'':`q*=position.z<0.?0.:texelFetch(aO,ivec2(int(k)*${NV}+int(position.z+.5),int(row)),0).r;`}vec3 P=ce+(R*(q.x*mir)+Q*(q.y*sy))*(s*${HS.toFixed(2)});
vU=vec2((k+q.x*.5+.5)/${KINDS}.,(row+q.y*.5+.5)/${ROWS}.);vP=P;vR=R*mir;vUp=Q;vN=W;vC=iC.rgb;vA=ce;vI=vec4(yc*s*ys+dot(P-ce,Y)+40.*(1.-smoothstep(.45,.8,Y.y)),s,sd,sy);${FOGV}
gl_Position=projectionMatrix*viewMatrix*vec4(P+W*(s*.35),1.);}`;
  const FI=cut=>`${V0}${UNI}${DECL}${SHF}
void main(){vec4 q=texture2D(aN,vU);${cut?'if(q.a<.45)discard;':''}vec3 lt=texture2D(aC,vU).rgb,m0=q.xyz*2.-1.,n=normalize(vR*m0.x+vUp*m0.y+vN*max(m0.z,.02)),c;lt.x/=.85;vec3 V=normalize(vN);vec3 vP=mix(vP,vA+n*vI.y*.85,.6);
${SHADE}}`;
  u.aO={value:this.at.O};const mm=cut=>new T.ShaderMaterial({vertexShader:VI(cut),fragmentShader:FI(cut),uniforms:u,side:T.DoubleSide});this.mI=mesh(g,mm(false));this.mH=mesh(h,mm(true));this.mH.renderOrder=-1;for(const q of[this.mI,this.mH]){q.userData.noShadow=true;this.g.add(q)}
  // shadow casters: a hexagon facing the sun through the middle of each crown
  const hx=[0,0,0],hi=[];for(let i=0;i<7;i++){hx.push(cos(i*PI/3.5),sin(i*PI/3.5),0);hi.push(0,i+1,(i+1)%7+1)}const gs=this.gS=quad(hx,hi);this.sP=at(gs,'iP',4,n);this.sN=at(gs,'iN',4,n);
  const mS=new T.ShaderMaterial({vertexShader:'void main(){gl_Position=vec4(2.,2.,2.,1.);}',fragmentShader:'void main(){gl_FragColor=vec4(0.);}'});mS.userData.dm=new T.ShaderMaterial({colorWrite:false,side:T.DoubleSide,uniforms:u,fragmentShader:'void main(){gl_FragColor=vec4(1.);}',vertexShader:`attribute vec4 iP,iN;uniform vec3 uL;void main(){vec3 R=normalize(cross(vec3(.01,1.,.02),uL)),Q=cross(uL,R);float r=iP.w*(.84+.10*sin(position.x*9.+iP.x*5.));vec3 P=iP.xyz+iN.xyz*(iN.w*iP.w)+(R*position.x+Q*position.y)*r;gl_Position=projectionMatrix*viewMatrix*vec4(P,1.);}`});this.mS=mesh(gs,mS);this.g.add(this.mS);
  // leaf models for the nearest trees
  this.LB=this.at.G.map(q=>{const g=new T.InstancedBufferGeometry();g.index=q.index;for(const a in q.attributes)g.setAttribute(a,q.attributes[a]);const cap=this.o.near??14;const A={iP:at(g,'iP',4,cap),iN:at(g,'iN',4,cap),iC:at(g,'iC',4,cap)};
   const m=new T.ShaderMaterial({side:T.DoubleSide,uniforms:u,vertexShader:`${V0}${UNI}${DECL}attribute vec4 iP,iN,iC;attribute vec3 aL;void main(){vec3 Y=iN.xyz,Q=abs(Y.x)>.9?vec3(0.,0.,1.):vec3(1.,0.,0.),X=normalize(cross(Y,Q)),Z=cross(X,Y);float ca=cos(iN.w),sa=sin(iN.w);vec3 A=X*ca+Z*sa,B=Z*ca-X*sa,P=iP.xyz+(A*position.x+Y*position.y*iC.w+B*position.z)*iP.w;vP=P;vN=A*normal.x+Y*normal.y+B*normal.z;vA=aL;vC=iC.rgb;vI=vec4(position.y*iP.w*iC.w,0.,0.,0.);${FOGV}gl_Position=projectionMatrix*viewMatrix*vec4(P,1.);}`,
    fragmentShader:`${V0}${UNI}${DECL}${SHF}void main(){vec3 n=normalize(vN),V=normalize(cameraPosition-vP),lt=vec3(vA.x,vA.y*.6,vA.z),c;if(dot(n,V)<0.)n=normalize(n-V*dot(n,V)*1.2);${SHADE}}`});
   const me=mesh(g,m);me.userData.noShadow=true;this.g.add(me);return{g,me,A,cap,k:0}});return this}
 // cam after look(); px = height/(2 tan(fov/2)) for 1080 lines; o: F shadow sphere, lo.near px size above which the leaf model is used
 draw(cam,px,s,N,o={}){const{pos,nor,S,Col,D,ord,kind,big}=this,n=this.k,e=cam.matrixWorldInverse.elements,P=cam.projectionMatrix.elements,cx=cam.position.x,cy=cam.position.y,cz=cam.position.z,F=o.F,iP=this.iP.array,iN=this.iN.array,iC=this.iC.array,sP=this.sP.array,sN=this.sN.array;
  this.U.uRow.value=((s||0)+.5)/(N||1);let m=0,q=0;const NB=1024,cnt=this._c??=new Uint32Array(NB+1);cnt.fill(0);const far=o.far??200,nr=o.near??150,mn=o.min??0,F2=F?F.r*F.r*1.6:0;for(const b of this.LB)b.k=0;
  for(let i=0;i<n;i++){const s=S[i*4];if(s<=0)continue;const x=pos[i*3],y=pos[i*3+1],z=pos[i*3+2];
   if(!F||(x-F.x)**2+(y-F.y)**2+(z-F.z)**2<F2){const k=q++*4;sP[k]=x;sP[k+1]=y;sP[k+2]=z;sP[k+3]=s;sN[k]=nor[i*3];sN[k+1]=nor[i*3+1];sN[k+2]=nor[i*3+2];sN[k+3]=YC[kind[i]]*S[i*4+2]*.86}
   const vz=-(e[2]*x+e[6]*y+e[10]*z+e[14]),r=s*1.6;if(vz<.06)continue;const vx=e[0]*x+e[4]*y+e[8]*z+e[12],vy=e[1]*x+e[5]*y+e[9]*z+e[13];
   if(abs(vx*P[0]-P[8]*vz)>vz+r*P[0]*1.3||abs(vy*P[5]-P[9]*vz)>vz+r*P[5]*1.3)continue;const d=hypot(x-cx,y-cy,z-cz),pz=s*2*px/max(d,.1);if(pz<mn)continue;
   if(pz>nr){const b=this.LB[kind[i]];if(b.k<b.cap){const k=b.k++*4;b.A.iP.array.set([x,y,z,s],k);b.A.iN.array.set([nor[i*3],nor[i*3+1],nor[i*3+2],S[i*4+1]],k);b.A.iC.array.set([Col[i*3],Col[i*3+1],Col[i*3+2],S[i*4+2]],k);continue}}
   const b=min(NB-1,floor(sqrt(d/far)*NB));D[i]=b;cnt[b+1]++;ord[m++]=i}
  for(let i=1;i<=NB;i++)cnt[i]+=cnt[i-1];const so=this._s??=new Uint32Array(n);for(let q=0;q<m;q++){const i=ord[q];so[cnt[D[i]]++]=i}
  const hP=this.hP.array,hN=this.hN.array,hC=this.hC.array,cutPx=o.cut??46;let nf=0,nh=0;for(let q=0;q<m;q++){const i=so[q],j=i*3,hi=nh<this.nc&&S[i*4]*2*px>cutPx*hypot(pos[j]-cx,pos[j+1]-cy,pos[j+2]-cz);if(hi){const k=nh++*4;hP[k]=pos[j];hP[k+1]=pos[j+1];hP[k+2]=pos[j+2];hP[k+3]=S[i*4];hN[k]=nor[j];hN[k+1]=nor[j+1];hN[k+2]=nor[j+2];hN[k+3]=kind[i]+S[i*4+1]*.159*.999;hC[k]=Col[j];hC[k+1]=Col[j+1];hC[k+2]=Col[j+2];hC[k+3]=S[i*4+2];continue}const k=nf++*4;iP[k]=pos[j];iP[k+1]=pos[j+1];iP[k+2]=pos[j+2];iP[k+3]=S[i*4];iN[k]=nor[j];iN[k+1]=nor[j+1];iN[k+2]=nor[j+2];iN[k+3]=kind[i]+S[i*4+1]*.159*.999;iC[k]=Col[j];iC[k+1]=Col[j+1];iC[k+2]=Col[j+2];iC[k+3]=S[i*4+2]}
  const up=(a,c)=>{a.clearUpdateRanges();a.addUpdateRange(0,c*4);a.needsUpdate=true};for(const a of[this.iP,this.iN,this.iC])up(a,nf);for(const a of[this.hP,this.hN,this.hC])up(a,nh);for(const a of[this.sP,this.sN])up(a,q);this.gI.instanceCount=nf;this.gH.instanceCount=nh;this.gS.instanceCount=q;this.mI.visible=nf>0;this.mH.visible=nh>0;this.mS.visible=q>0;
  let L=0;for(const b of this.LB){b.g.instanceCount=b.k;b.me.visible=b.k>0;L+=b.k;if(b.k)for(const a in b.A)up(b.A[a],b.k)}this.info=[nf,nh,q,L];return m}}
