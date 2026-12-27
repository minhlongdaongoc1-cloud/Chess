// The land around the wing: at first it moves with the wing as one endless forest, then the wing tears itself out along the lines of its feathers and the land drops away into the mist.
import {T,C,E,lin,mixc,clamp,lerp,mesh} from './engine.js';
import {rng} from './kit.js';
import {cm,ss,N0} from './c_lib.js';
import {Forest,atlas,MIST} from './c_trees.js';
import {le,co,FEA,GRN,wid,glade} from './c_bird.js';
const {sin,cos,PI,abs,max,min,floor,hypot,sqrt,exp,pow,atan2}=Math;
const C0=[8.5,4.2],A0=-.452;                                   // where the camera hangs and where it looks (plan of the right wing)
// inside the outline of the wing (with a margin)?
export const onWing=(x,z,m=0)=>{if(x>-3&&x<34.2&&z>le(max(x,0))-m&&z<co(max(x,0))+m)return true;for(const f of FEA){const c=cos(f.a),n=sin(f.a),dx=x-f.x,dz=z-f.z,u=(dx*c+dz*n)/f.l;if(u<-.02||u>1+m/f.l)continue;const v=-dx*n+dz*c-(f.kind?.9:1.7)*u*u*(f.kind?.5:1)*.6;if(abs(v)<f.w*.5*wid(min(u,.97))*(f.kind?1:.9)+m)return true}return false};
export function around(eng){const F=new Forest(8200,atlas(eng.R),{cut:700,near:1,mist:.9,mh:.9}),R=rng(41),N=N0(),L=[];
 const pick=(t,v)=>{const x=clamp(t*4.6+(R()-.5)*1.4,0,4.99),i=floor(x);return mixc(GRN[i],GRN[i+1],x-i).multiplyScalar(v*(.72+.5*R()))};
 // spacing grows with the distance; rings of jittered points
 let d=3.2,ring=0;while(d<128&&L.length<8100){const far=ss(26,120,d),sp=lerp(.86,3.0,pow(far,.9)),n=Math.ceil(d*2.25/sp),o=ring++*.618%1;for(let i=0;i<n;i++){const a=A0+((i+o)/n-.5)*2.25+(R()-.5)*.5*sp/d,q=d+(R()-.5)*.8*sp,x=C0[0]+cos(a)*q,z=C0[1]+sin(a)*q;if(onWing(x,z,.10))continue;
   const n0=N.at(x*.021,z*.021),n1=N.at(x*.061+.4,z*.061);let em=R()<(.028+.05*n0)*(1+far),s=sp*(.62+.34*R()*R()+.22*n1)*(em?1.75:1);const near=onWing(x,z,1.6),gl=glade(x,z,1);if(near)s*=.72;if(gl){s=min(s,.34);em=false}const k=R();
   L.push([x,z,F.add(s,R()*6.283,em?(k<.6?3:k<.85?4:2):k<.36?1:k<.64?0:k<.74?2:k<.80?4:k<.87?5:k<.95?6:7,R()<.007?mixc('#D9481F','#F7A034',R()):pick(.06+.74*n0+.14*n1,em?.92:1),.9+.35*R()),em?.1:-.12])}d+=sp*.80}
 F.build();const g=new T.Group();g.add(F.g);
 const nr=44,na=54,pos=new Float32Array((nr+1)*(na+1)*3),nor=new Float32Array(pos.length),q=[],ix=[];for(let i=0;i<=nr;i++)for(let j=0;j<=na;j++){const d=2.2*pow(140/2.2,i/nr),a=A0+(j/na-.5)*2.5;q.push([C0[0]+cos(a)*d,C0[1]+sin(a)*d]);if(i<nr&&j<na){const p=i*(na+1)+j;ix.push(p,p+na+1,p+1,p+1,p+na+1,p+na+2)}}
 const ge=new T.BufferGeometry(),pa=new T.BufferAttribute(pos,3),nn=new T.BufferAttribute(nor,3);ge.setAttribute('position',pa);ge.setAttribute('normal',nn);ge.setAttribute('uv',new T.Float32BufferAttribute(q.flat(),2));ge.setIndex(ix);
 const gr=mesh(ge,cm({side:T.DoubleSide,uniforms:{...F.U},decl:'uniform sampler2D tN;uniform float uT,uMist,uMh;uniform vec3 uMistC;',vert:'P=p;N=nn;',frag:`vec4 t2=texture2D(tN,vU*.37+.3);n=vec3(0.,1.,0.);c=lit(vP,n,V,mix(vec3(.010,.032,.015),vec3(.032,.075,.024),t2.r),.35,.2);${MIST('0.')}c=mix(c,uMistC*mg,m);`}));gr.renderOrder=5;gr.userData.noShadow=true;g.add(gr);
 const o6=new Float32Array(6);
 return{g,F,n:L.length,
  // P wing pose; drop = how far the land has fallen away
  // b = beat: on 35 the far land breaks away first, then the land near us
  update(P,b){const fall=(x,z)=>{if(b<34.98)return 0;const d=hypot(x-C0[0],z-C0[1]),t0=34.98+.42*(1-clamp((d-12)/36)),t=clamp((b-t0)/.95);return 34*t*t+.9*min(1,t*14)};for(const[x,z,i,h]of L){P.at(1,x,z,h,o6);F.at3(i,o6[0],o6[1]-fall(x,z),o6[2],o6[3]*.5,o6[4],o6[5]*.5);const k=i*3,a=F.nor;const l=1/hypot(a[k],a[k+1],a[k+2]);a[k]*=l;a[k+1]*=l;a[k+2]*=l}
   for(let i=0;i<q.length;i++){P.at(1,q[i][0],q[i][1],-.55,o6);pos[i*3]=o6[0];pos[i*3+1]=o6[1]-fall(q[i][0],q[i][1]);pos[i*3+2]=o6[2]}pa.needsUpdate=true}}}
