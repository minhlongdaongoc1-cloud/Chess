// Thick laid rope for macro shots: 3 real plies wound round a CPU-driven centre line, each ply built of finer yarns.
// Each ply is a camera-facing ribbon shaded as a true cylinder with per-pixel depth (cheap geometry, exact intersections).
import {T,lin,mesh,LIGHT_GLSL,shared} from './engine.js';
const {sqrt,abs,max,min,hypot}=Math;
export class Rope{
 // n ropes, seg segments; cols: per rope a colour or [c1,c2,c3] for its plies; o: {pitch (in rope radii), nf yarns per ply, silk, emi}
 constructor(n,seg,cols,o={}){this.n=n;this.seg=seg;const w=seg+1;this.w=w;const g=new T.InstancedBufferGeometry(),pos=new Float32Array(w*6),idx=[];
  for(let i=0;i<=seg;i++){pos.set([i,-1,0,i,1,0],i*6);if(i<seg){const a=i*2;idx.push(a,a+1,a+2,a+1,a+3,a+2)}}
  g.setAttribute('position',new T.BufferAttribute(pos,3));g.setIndex(idx);const k=n*3;this.I=new T.InstancedBufferAttribute(new Float32Array(k*4),4);this.C=new T.InstancedBufferAttribute(new Float32Array(k*4),4);g.setAttribute('iI',this.I);g.setAttribute('iC',this.C);g.instanceCount=k;
  this.data=new Float32Array(w*n*2*4);this.tex=new T.DataTexture(this.data,w,n*2,T.RGBAFormat,T.FloatType);this.tex.minFilter=this.tex.magFilter=T.NearestFilter;
  this.u={...shared,tP:{value:this.tex},kPitch:{value:o.pitch??5.6},kNf:{value:o.nf??7},kSilk:{value:o.silk??.7},kEmi:{value:o.emi??.12},kFib:{value:o.fib??1},kGain:{value:o.gain??1},kRim:{value:new T.Color(o.rim??'#000')}};
  for(let r=0;r<n;r++)this.color(r,cols[r]);
  const VS=`attribute vec4 iI,iC;uniform sampler2D tP;uniform float kPitch;varying vec3 vAx,vS,vF,vT,vR;varying vec4 vC;varying vec3 vK;
vec4 tx(float i,float r){return texelFetch(tP,ivec2(int(clamp(i,0.,${seg}.)),int(r+.5)),0);}
void main(){float i=position.x,row=iI.x*2.;vec4 c=tx(i,row),f=tx(i,row+1.),a=tx(i-1.,row),b=tx(i+1.,row);vec3 t=normalize(b.xyz-a.xyz),N=normalize(f.xyz-dot(f.xyz,t)*t),B=cross(t,N);float R=f.w,pr=R*.5,rp=R*.536;
 float w=6.2831853/(kPitch*iC.w),ps=iI.y*2.0943951+c.w*w+iI.z;vec3 rd=cos(ps)*N+sin(ps)*B,q=c.xyz+rd*rp,tp=normalize(t+rp*w*(cos(ps)*B-sin(ps)*N));
 q=(modelMatrix*vec4(q,1.)).xyz;vec3 V=normalize(cameraPosition-q),s=normalize(cross(tp,V));vec3 p=q+s*position.y*pr;
 vAx=q;vS=s;vF=cross(s,tp);vT=tp;vR=rd;vC=vec4(iC.rgb,iI.w);vK=vec3(position.y,pr,c.w/iC.w);gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`;
  const FS=`varying vec3 vAx,vS,vF,vT,vR;varying vec4 vC;varying vec3 vK;uniform float kNf,kSilk,kEmi,kFib,kGain;uniform vec3 kRim;uniform mat4 projectionMatrix;
${LIGHT_GLSL}
void main(){float a=clamp(vK.x,-1.,1.),h=sqrt(1.-a*a);vec3 n=normalize(vS)*a+normalize(vF)*h,Tn=normalize(vT),rd=normalize(vR-dot(vR,Tn)*Tn),e2=cross(Tn,rd);
 vec3 P=vAx+n*vK.y;vec4 q=projectionMatrix*viewMatrix*vec4(P,1.);gl_FragDepth=clamp(q.z/q.w*.5+.5,0.,1.);
 vec3 V=cameraPosition-P;float dist=length(V);V/=dist;
 float th=atan(dot(n,e2),dot(n,rd))*.1591549,ph=kNf*th-vK.z*1.15*kFib,w=fwidth(ph);w=min(w,abs(fwidth(fract(ph+.5))));float fd=1.-smoothstep(.22,.6,w);
 float f=fract(ph)-.5;vec3 cr=cross(Tn,n);vec3 D=normalize(Tn*1.+cr*.42);vec3 qn=normalize(cross(n,D));float id=floor(ph);
 float occ=smoothstep(-.95,.25,dot(n,rd));occ=.10+.90*occ;
 vec3 m=normalize(n+qn*f*1.35*fd);float gr=smoothstep(.30,.5,abs(f))*fd;occ*=1.-.55*gr;
 float fi=hs(vec2(floor(ph*9.),3.));vec3 alb=vC.rgb*(1.+.10*(fi-.5)*fd);
 vec3 c=shade(P,m,V,alb,0.)*occ;vec3 H=normalize(uL+V);float dh=dot(D,H),nl=max(dot(n,uL),0.);
 float sp=pow(max(1.-dh*dh,0.),42.)*smoothstep(-.05,.45,nl);c+=uKeyC*uKey*kSilk*sp*(.06+.62*alb)*occ*.55;
 float rim=pow(1.-max(dot(n,V),0.),3.);c+=alb*uSkyC*uSky*kSilk*.45*rim*occ;
 c=mix(c,alb,kEmi*occ)*kGain+kRim*pow(1.-max(dot(n,V),0.),2.)*(.25+.75*occ);gl_FragColor=vec4(fogit(c,dist),1.);}`;
  const m=new T.ShaderMaterial({vertexShader:VS,fragmentShader:FS,side:T.DoubleSide,uniforms:this.u,extensions:{derivatives:true}});
  m.userData.dm=new T.ShaderMaterial({vertexShader:VS,fragmentShader:'void main(){gl_FragColor=vec4(1.);}',side:T.DoubleSide,colorWrite:false,uniforms:this.u});
  this.mesh=mesh(g,m);this.R=new Float32Array(n).fill(1)}
 color(r,c,sh=0){const cs=Array.isArray(c)?c:[c,c,c];for(let j=0;j<3;j++){const q=typeof cs[j]=='string'?lin(cs[j]):cs[j];this.C.array.set([q.r,q.g,q.b,this.C.array[(r*3+j)*4+3]||1],(r*3+j)*4)}this.C.needsUpdate=true}
 // set centre line r: fn(u)->[x,y,z] (u 0..1), R radius (number or fn(u)), o:{slide: arc shift, spin: rotation of the lay, up:[..] start normal hint}
 set(r,fn,R,o={}){const w=this.w,d=this.data,sg=this.seg,A=r*2*w*4,Bn=A+w*4,rf=typeof R=='function';let px,py,pz,s=o.slide||0,nx,ny,nz;
  for(let i=0;i<w;i++){const p=fn(i/sg);if(i){s+=hypot(p[0]-px,p[1]-py,p[2]-pz)}d[A+i*4]=px=p[0];d[A+i*4+1]=py=p[1];d[A+i*4+2]=pz=p[2];d[A+i*4+3]=s}
  // slide is measured from the middle (o.from:0 = from the start) so that length changes do not run through the lay
  const mid=o.from===0?0:d[A+(sg>>1)*4+3]-(o.slide||0);for(let i=0;i<w;i++)d[A+i*4+3]-=mid;
  let u=o.up||[0,0,1];nx=u[0];ny=u[1];nz=u[2];
  for(let i=0;i<w;i++){const a=A+max(i-1,0)*4,b=A+min(i+1,sg)*4;let tx=d[b]-d[a],ty=d[b+1]-d[a+1],tz=d[b+2]-d[a+2];const l=hypot(tx,ty,tz)||1;tx/=l;ty/=l;tz/=l;const k=nx*tx+ny*ty+nz*tz;nx-=k*tx;ny-=k*ty;nz-=k*tz;const m=hypot(nx,ny,nz)||1;nx/=m;ny/=m;nz/=m;d[Bn+i*4]=nx;d[Bn+i*4+1]=ny;d[Bn+i*4+2]=nz;d[Bn+i*4+3]=rf?R(i/sg):R}
  const R0=rf?R(.5):R;for(let j=0;j<3;j++){this.I.array.set([r,j,o.spin||0,j],(r*3+j)*4);this.C.array[(r*3+j)*4+3]=o.lay??R0}}
 done(){this.tex.needsUpdate=true;this.I.needsUpdate=true;this.C.needsUpdate=true}}
