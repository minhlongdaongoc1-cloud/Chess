// Scene C4: the 70-fold guilloche. Every line is one gold thread. A family of n waves in K phases is exactly 70-fold when n*K/70 is an integer.
import {T,C,lin,mesh,Yarn,plane,custom} from './engine.js';
import {RAIL} from './c_cloth.js';
const TAU=2*Math.PI;
// R radius, n waves per turn, K phases, a radial / at tangential amplitude, kz relief, w half width, sh 1 = straight rays instead of waves, d winding direction, g kick group, p extra phase, z lift
export const RINGS=[
 {R:2.10,n:0,K:1,a:0,at:0,kz:0,w:.016,d:1,g:0},
 {R:2.17,n:70,K:1,a:.74,at:0,kz:.10,sh:1,w:.0135,d:1,g:1,z:.05},   // star of 70 rays
 {R:2.17,n:70,K:1,a:.46,at:0,kz:.10,sh:1,w:.0085,d:1,g:1,z:.03},
 {R:2.17,n:70,K:1,a:.22,at:0,kz:.10,sh:1,w:.0075,d:1,g:1,z:.02},
 {R:2.98,n:0,K:1,a:0,at:0,kz:0,w:.013,d:-1,g:0},
 {R:3.085,n:210,K:2,a:.062,at:0,kz:.7,w:.0095,d:-1,g:2},           // close-wound cord
 {R:3.19,n:0,K:1,a:0,at:0,kz:0,w:.013,d:1,g:0},
 {R:3.545,n:10,K:14,a:.285,at:0,kz:.28,w:.0095,d:-1,g:3},          // open lace: 14 strands, 10 waves
 {R:3.545,n:10,K:14,a:.285,at:0,kz:.28,w:.0045,d:-1,g:3,p:.16},
 {R:3.90,n:0,K:1,a:0,at:0,kz:0,w:.013,d:-1,g:0},
 {R:3.995,n:210,K:2,a:.062,at:0,kz:.7,w:.0095,d:1,g:4},
 {R:4.09,n:0,K:1,a:0,at:0,kz:0,w:.013,d:1,g:0},
 {R:4.50,n:70,K:1,a:-.44,at:.185,kz:.16,w:.0175,d:1,g:5,z:.06},     // seventy petals: open loops
 {R:4.47,n:70,K:1,a:-.30,at:.135,kz:.14,w:.0085,d:1,g:5,z:.05},
];
// one yarn per sampling density (always a multiple of 70, so every petal is built from the same vertices)
const DENS=[[280,r=>!r.n],[560,r=>r.n==10],[840,r=>r.sh],[2100,r=>r.n==70&&!r.sh],[2520,r=>r.n==210]];
const DECL=`uniform float uBloom,uWind,uCv,uKap,uYs,uDrum,uDrumT,uTop,uStr,uSpin[8];${RAIL}`;
const PATH=`
float tri(float w){return abs(fract(w*.15915494)*2.-1.);} // 1 at w=0
vec3 lace(float R,vec4 A,vec4 B,float ang,out float z){ // -> radius, angle
 float n=mod(B.y,1000.),sh=floor(B.y/1000.),w=n*ang+A.w,bl=uBloom;
 if(sh>.5){z=A.y*B.x*bl;return vec3(R+A.y*bl*tri(w),ang,0.);}
 z=B.x*A.y*bl*sin(w+.35);return vec3(R+A.y*bl*cos(w),ang+A.z*bl*sin(w)/R,0.);}
vec3 path(float u,vec4 A,vec4 B){ // A = R, a, at, phase ; B = kz, n + 1000 shape, dir, group + lift
 float R=A.x,dir=B.z,z,lift=fract(B.w);float spin=uSpin[int(B.w)];
 if(uKap>.999){float L=6.2831853*R,h=mix(7.,L,uWind),s=h-L*(1.-u),sp=(fract(A.w*1.618+R*7.31)-.5)*1.7*(1.-uCv);
  // the thread still hangs from above; its lower part bends until it lies on the ring
  if(s<0.)return rail(vec3(-dir*(R+sp),min(-s*uStr,max(uTop,-9.)),lift));
  if(uCv<.999){float k=max(uCv,.002),f=k*s/R;return rail(vec3(-dir*(R+sp-(R/k)*(1.-cos(f))),min(-(R/k)*sin(f),max(uTop,-9.)),lift));}
  vec3 q=lace(R,A,B,s/R,z);float a=q.y+spin*step(1.,uWind);vec3 p=vec3(-q.x*cos(a)*dir,-q.x*sin(a),z+lift);float r=length(p.xy);p.z+=uDrum*cos(r*2.1-uDrumT*13.)*exp(-uDrumT*3.2);return p;}
 float s=(u-.5)*6.2831853;vec3 q=lace(R,A,B,s*dir+1.5707963,z);float t=(q.y-1.5707963)*dir;
 float k=max(uKap,.0005),rho=R*mix(1.9,1.,uKap)/k,y0=mix(uYs,-R,uKap),n=q.x-R;
 return vec3(sin(t*k)*(rho+n),y0+rho-(rho+n)*cos(t*k),z+lift*uKap);}`;
export function rosette(uBend){
 const uni={uBloom:{value:1},uWind:{value:1},uCv:{value:1},uKap:{value:1},uYs:{value:-1.6},uDrum:{value:0},uDrumT:{value:0},uTop:{value:99},uStr:{value:1},uBend,uSpin:{value:new Array(8).fill(0)}},threads=new T.Group();
 for(const[seg,f]of DENS){const L=[];RINGS.filter(f).forEach(r=>{for(let k=0;k<r.K;k++)L.push({...r,ph:TAU*k/r.K+(r.p||0)})});
  const y=new Yarn({n:L.length,seg,ply:0,silk:1,gloss:0,uniforms:uni,decl:DECL,path:PATH});L.forEach((r,i)=>y.set(i,[r.R,r.a,r.at,r.ph],[r.kz,r.n+1000*(r.sh||0),r.d,r.g+(r.z||0)],C.gold,r.w));y.done();threads.add(y.mesh)}
 // engraved bed: navy field with a whisper of blue and red underprint lines, also exactly 70-fold
 const bed=mesh(plane,custom({col:C.navy,uniforms:{uBedA:{value:1},uBloom:uni.uBloom,uBlueL:{value:lin(C.blue)},uRedL:{value:lin(C.red)}},decl:'uniform float uBedA,uBloom;uniform vec3 uBlueL,uRedL;',
  albedo:`float fam(vec2 p,float R,float n,float K,float a,float w){float r=length(p),t=atan(p.y,p.x),o=0.;float bl=min(uBloom,1.);if(abs(r-R)>abs(a)*bl+.05)return 0.;for(float k=0.;k<K;k+=1.){float q=n*t+6.2831853*k/K,s=a*bl*n/r*sin(q);float d=abs(r-R-a*bl*cos(q))/sqrt(1.+s*s);o=max(o,smoothstep(w+.008,w-.004,d));}return o;}
  vec3 albedo(vec3 base,vec2 uv0,vec3 P,vec3 n,inout float gloss,inout float emi){vec2 p=P.xy;float r=length(p);vec3 c=base*.80;if(uBedA<=0.)return c;
   float f1=fam(p,6.05,14.,10.,.62,.005),f2=fam(p,7.65,10.,14.,.70,.005),f3=fam(p,9.4,7.,20.,.9,.005);
   c+=uBlueL*(f1*.55+f3*.42)*uBedA+uRedL*f2*.30*uBedA;return c;}`}));
 bed.scale.set(60,40,1);bed.position.z=-.20;
 return{threads,uni,bed}}
