// A5 (beats 15.667-20): inside the shed. The line opens like an eye, the shuttle flies there and back, the sheets close into 48 threads.
// World: camera at the origin looking along -z; warp threads are ribs across the tunnel, upper sheet ^ and lower sheet v = diamond.
import {T,C,G,clamp,lerp,ph,E,kick,lin,mesh,custom,solid,noise1,rnd} from './engine.js';
import {shuttle} from './a_shuttle.js';
const {sin,cos,PI,abs,min,max,pow,exp,tan,floor}=Math,tri=1/3;
export const CUT=[16,17,18,18+2*tri,19,19+tri,19+2*tri,20];
const XR=9.6,YR=5.3,P=3.4,NR=54,RPB=12,CAPW=4.05,FOV=62,S0=-6.2;        // half width, half height, rib pitch, ribs per sheet, ribs passing per beat, letter height, lens, start before the mouth (ribs)
// word, letter that meets the lens, point of that letter (font units) that meets the lens, y in caps
const WORDS=[['MUA',1,260,.5],['BÁN',2,92,.5],['VAY',1,177,.20],['TRẢ',1,95,.5],['CUNG',2,92,.5],['CẦU',2,95,.5]],BASEY=[-1.72,-2.25,-1.72,-2.5,-1.72,-2.86];
class Ribs{constructor(n){const xs=[-3.2,-2.2,-1.5,-1.2,-1.1,-1.05,-1.02,-1,-.98,-.95,-.9,-.8,-.65,-.5,-.35,-.2,-.12,-.07,-.04,-.02,0].flatMap(x=>x?[x,-x]:[0]).sort((a,b)=>a-b),g=new T.InstancedBufferGeometry(),pos=[],idx=[],seg=xs.length-1;xs.forEach((x,i)=>{for(let j=0;j<2;j++){pos.push((x+3.2)/6.4,j*2-1,0);if(i<seg&&!j){const a=i*2;idx.push(a,a+1,a+2,a+1,a+3,a+2)}}});
  g.setAttribute('position',new T.Float32BufferAttribute(pos,3));g.setIndex(idx);for(const k of['iA','iC','iD']){this[k]=new T.InstancedBufferAttribute(new Float32Array(n*4),4);g.setAttribute(k,this[k])}g.instanceCount=n;
  this.u={uOpen:{value:1},uXY:{value:new T.Vector2(XR,YR)},uS:{value:new T.Vector3()},uNight:{value:lin(C.night)},uGold:{value:lin(C.gold)},uFog:{value:new T.Vector2(30,150)},uGl:{value:1},uFlat:{value:0}};
  const m=new T.ShaderMaterial({side:T.DoubleSide,uniforms:this.u,vertexShader:`attribute vec4 iA,iC,iD;uniform float uOpen;uniform vec2 uXY;varying vec3 vC,vP;varying float a;
vec3 rib(float u){float x=mix(-3.2,3.2,u);float t=1.-sqrt(x*x+.0006);t=.5*(t+sqrt(t*t+.0006));return vec3(x*uXY.x,iA.y*uOpen*uXY.y*t,iA.x);}
vec3 cen(float u){return mix(rib(u),vec3(iD.x,mix(9.,-9.,u),iD.y),iD.z);}
void main(){float u=position.x;vec3 p=cen(u),t=normalize(cen(u+.002)-cen(u-.002)),V=normalize(cameraPosition-p),s=normalize(cross(t,V));s=normalize(mix(s,vec3(s.x<0.?-1.:1.,0.,0.),smoothstep(.55,1.,iD.z)));float r=mix(iA.z,iD.w,iD.z);p+=s*position.y*r;a=position.y;vC=iC.rgb*iC.w;vP=p;gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`,
  fragmentShader:`uniform vec3 uS,uNight,uGold;uniform vec2 uFog;uniform float uGl,uFlat;varying vec3 vC,vP;varying float a;void main(){float h=sqrt(max(1.-a*a,0.));vec3 d=vP-uS;float q=uGl*exp(-dot(d,d)*.15);float dist=length(vP-cameraPosition);
vec3 c=vC*(.18+.92*h*h)+vC*pow(h,14.)*.8;c+=uGold*(q*pow(h,9.)*.5);c=mix(c,uNight,smoothstep(uFog.x,uFog.y,dist));c=mix(c,vC,uFlat);gl_FragColor=vec4(c,1.);}`});
  this.mesh=mesh(g,m);this.mesh.userData.noShadow=true}
 set(i,z,sg,r,c,k,xv,zv,m,rv){this.iA.array.set([z,sg,r,0],i*4);this.iC.array.set([c.r,c.g,c.b,k],i*4);this.iD.array.set([xv,zv,m,rv],i*4)}
 done(n){this.iA.needsUpdate=this.iC.needsUpdate=this.iD.needsUpdate=true;this.mesh.geometry.instanceCount=n}}
const letterMat=(front,side)=>custom({col:front,gloss:.25,uniforms:{uSide:{value:lin(side)}},decl:'uniform vec3 uSide;',albedo:`vec3 albedo(vec3 b,vec2 uv0,vec3 P,vec3 n,inout float gloss,inout float emi){float f=smoothstep(.75,.97,abs(n.z));emi=f*.96;gloss*=1.-f;return mix(uSide,b,f);}`});
// distance travelled by the camera, in ribs: out on even shots, back on odd ones
const travel=b=>{let s=S0;for(let i=0;i<7;i++){const a=CUT[i],z=min(b,CUT[i+1]);if(z<=a)break;const t=z-a;s+=i==0?RPB*t-S0*E.o3(clamp(t/.16)):i==6?-RPB*.12*E.o2(clamp(t/.25)):(i%2?-1:1)*RPB*t}return s};
const V=(x,y,z)=>new T.Vector3(x,y,z),UP=V(0,1,0);function rod(m,a,b,r){const d=b.clone().sub(a),l=d.length();m.position.copy(a).addScaledVector(d,.5);m.quaternion.setFromUnitVectors(UP,d.divideScalar(l));m.scale.set(r,l,r)}

export default eng=>{const scene=new T.Scene(),R=new Ribs(NR*2+6),boat=shuttle();scene.add(R.mesh,boat);
 const wm=letterMat(C.white,C.blue),gm=letterMat(C.gold,C.red),K=CAPW/G.cap;
 const words=WORDS.map(([w,li,fx,fy],i)=>{const tr=.11,g=solid(w,CAPW,1.15,i%2?gm:wm,.5,tr,false,.05),o=new T.Group();o.add(g);scene.add(o);o.visible=false;o.userData.lens=[g.children[li].position.x+fx*K,fy*CAPW];return o});
 const thread=mesh(new T.CylinderGeometry(1,1,1,12,1),custom({col:C.gold,emi:1.25}));thread.userData.noShadow=true;scene.add(thread);
 const cBlue=lin(C.blue),cNavy=lin(C.blue).lerp(lin(C.navy),.5),cSky=lin(C.sky),tf=tan(FOV*PI/360);
 return{b0:15.667-1e-4,b1:20,N:b=>b<15.99?16:b>19.95?10:26,scene,ov:false,draw(b,e){b=min(b,19.9999);
  const i=b<16?-1:CUT.findIndex((c,k)=>b>=c&&b<CUT[k+1]),a=i<0?15.667:CUT[i],L=i<0?1:CUT[i+1]-a,t=b-a,p=t/L,back=i%2==1,tl=ph(b,19+2*tri,19.932),cl=i==6;
  const side=i<2?1:i<4?-1:1,sx=i<0?0:.115*side*(i==0?E.io3(ph(b,16,16.3)):1)*(1-E.io3(clamp(tl*1.7)));       // vanishing point right / left: every pair is one trip there and back
  // the opening eye, then the launch
  const op=b<16?E.o4(ph(b,15.685,15.80))*.955+.02*ph(b,15.78,16):1,launch=E.o4(ph(b,16,16.17)),fov=i<0?35:cl?FOV:lerp(35,FOV,launch)+(back?6*exp(-7*p):8*E.i4(p));
  const s=travel(b),f0=floor(s),f=s-f0,swap=i>0&&back;let n=0;
  for(let k=-1;k<NR-1;k++)for(const sg of[1,-1]){const id=k+f0,zr=-(k+1-f)*P+P;if(id<0&&b<16.4)continue;const up=(sg>0)!=swap,m3=((id%4)+4)%4;let c=up?cBlue:cNavy,kk=up?1.12:1.0,r=.085;if(m3==0){c=up?cSky:cBlue;r=.12;kk=1.05}
   if(b<16)r*=lerp(.42,1,E.o3(ph(b,15.685,15.80)));
   const col=((id*2+(sg>0?0:1))%48+48)%48,xv=((20+40*col)-960)/540*10*tf,q=clamp(tl*1.0),mo=cl?1-pow(1-q,3.4):0;if(cl){c=c.clone().lerp(cBlue,E.io3(clamp(tl*1.3)));kk=lerp(kk,1,E.io3(clamp(tl*1.2)))}
   R.set(n++,zr+(sg>0?.03:0),sg*(cl?1-E.io3(clamp(tl*1.8)):1),r,c,kk,xv,-10,mo,7/540*10*tf)}
  R.done(n);R.u.uOpen.value=op;R.u.uFlat.value=E.i2(ph(tl,.3,.92));R.u.uFog.value.set(16,NR*P*.86);
  // words: even shots approach and hit the lens, odd shots leave the lens and fall away
  words.forEach((w,k)=>{w.visible=k==i;if(k!=i)return;let D,z0;
   if(!back){z0=lerp(8.0,6.7,p);D=z0-(6.7-.24)*pow(clamp((t-L+.125)/.112),2.5);if(k==0)D+=80*pow(1-clamp(t/.17),3)}       // readable at once, through the lens in the last five frames
   else if(k==1){z0=lerp(6.7,8.0,p);D=z0-(6.7-.24)*pow(1-clamp((t-.008)/.17),2.6)}                                          // one beat long: comes out of the lens
   else{z0=lerp(6.7,7.7,p);D=z0-1.1*exp(-13*t)}                                                                              // a third of a beat: readable from the first frame
   const [lx,ly]=w.userData.lens,u=pow(clamp(1-D/z0),1.5),by=BASEY[k];w.position.set(lerp(0,-lx-.06*side,u),lerp(by,-ly,u),-D-1.2);w.rotation.set(0,0,0)});
  // shuttle: on the line like the pupil of the eye -> turns -> flies, always beside the vanishing point; its thread runs back to where it came from
  const tr=b<16?.55*E.i2(ph(b,15.80,15.99)):0,turn=E.o3(ph(b,15.99,16.085)),w=b*4.7;let bx=lerp(0,(back?-3.25:-2.35)*side,launch),by=lerp(0,back?-2.3:-1.92,launch),bz=lerp(-20,-6.0,launch),sc=lerp(2.45,2.05,launch);
  bx+=.05*tr*sin(b*290)+launch*.28*sin(w+i);by+=.04*tr*sin(b*350+1)+launch*.13*sin(w*1.9+i);
  let ry=lerp(0,PI/2,turn)+.05*tr*sin(b*330+2)*(1-turn),rx=.10*launch*(back?-1:1),rz=launch*(.18*side*sin(w)+.12*side);
  if(cl){const v=E.i2(clamp(tl/.62));bx+=24*v*-1*0+26*v;by+=1.0*v;ry=PI/2-1.35*E.o3(clamp(tl/.3))}
  boat.visible=!cl||tl<.66;boat.position.set(bx,by,bz);boat.scale.setScalar(sc);boat.rotation.order='YXZ';boat.rotation.set(rz,ry,rx);boat.userData.glow.value=lerp(.32,.42,launch)+.3*kick(b,CUT.slice(0,7),6);
  const L2=sc*.96;thread.visible=(i>=0&&!cl)||(cl&&tl<.5);const A=cl?V(bx-L2,by+.05,bz):V(bx,by+.12,bz+(back?-L2:L2)),B=cl?V(-40,by-.4,bz):back?V(0,-.1,-170):V(-2.95*side,-1.85,-.15);rod(thread,A,B,.034);
  const roll=(i<0||cl?0:side*(back?-1:1)*.075*lerp(.5,1,p))+(i>=0&&!cl?.012*noise1(b*9,3):0)*launch;
  e.look([0,0,0],[0,0,-10],fov,{roll,sx,sy:0});
  R.u.uS.value.copy(boat.position);R.u.uGl.value=lerp(.2,1,ph(b,15.68,15.80))*(1-clamp(tl*2.2));
  Object.assign(e.light,{bg:C.night,key:1.7,sky:0,amb:.4,soft:.05,dir:[-.4,.9,.8],F:{x:0,y:0,z:-8,r:9,d:30}});e.post.bloom=.14*(1-tl);e.post.th=.8;e.post.vg=lerp(.28,.18,E.ioS(tl));return 1}}};
