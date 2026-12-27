// Helpers of module B. World of 12-25: 1 unit = 100 px at scale S = 1, the origin is the pith / the core of the whorl / the heart of the flower / the pupil.
import {T,C,E,ph,clamp,lerp,lin,mesh,shared,custom,V3} from './engine.js';
export const {sin,cos,PI,tan,exp,abs,min,max,floor,hypot,pow,sqrt,log,atan2,sign}=Math,TAU=2*PI;
export const D0=5.4/tan(15*PI/180);                         // camera distance at which 1 unit = 100 px (fov 30)
// keyframes [[beat,value,ease INTO this key],...]
export const kf=(b,k)=>{if(b<=k[0][0])return k[0][1];for(let i=1;i<k.length;i++)if(b<k[i][0]){const[a,v]=k[i-1],[z,w,e]=k[i];return lerp(v,w,(e||(t=>t))((b-a)/(z-a)))}return k[k.length-1][1]};
export const sm=(a,b,x)=>{const t=clamp((x-a)/(b-a));return t*t*(3-2*t)};
// hit(t): 0 before, violent start, small overshoot, long soft settle at 1 (t in beats after the hit; lands within ~3 frames)
export const hit=(t,o=.10,w=13,d=5.5)=>t<=0?0:1-exp(-t*34)+o*exp(-d*t)*sin(w*t)*(1-exp(-t*34));
export const pop=(t,w=22,d=6)=>t<=0?0:exp(-d*t)*sin(w*t);  // ring-down that starts and ends at 0
export function cam(e,o){const S=o.S??1,x=o.x||0,y=o.y||0,z=o.z||0,az=o.az||0,el=o.el||0,D=D0/S,ce=cos(el);const p=[x+D*sin(az)*ce,y+D*sin(el),z+D*cos(az)*ce];e.look(p,[x,y,z],30,{roll:o.roll||0,ap:o.ap||0,fd:o.fd});return D}
// a fragment shader rendered into a texture (varying vec2 u = 0..1). .run() renders it again
export function pass(e,w,h,fs,uni={},o={}){const rt=new T.WebGLRenderTarget(w,h,{type:o.type??T.UnsignedByteType,depthBuffer:false,generateMipmaps:!!o.mip,minFilter:o.mip?T.LinearMipmapNearestFilter:T.LinearFilter,magFilter:T.LinearFilter,wrapS:o.wrap??T.ClampToEdgeWrapping,wrapT:o.wrapT??o.wrap??T.ClampToEdgeWrapping});
 const m=new T.ShaderMaterial({vertexShader:'varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}',fragmentShader:'varying vec2 u;'+fs,uniforms:uni,depthTest:false,depthWrite:false}),s=new T.Scene(),q=new T.Mesh(new T.PlaneGeometry(2,2),m);q.frustumCulled=false;s.add(q);
 return{rt,tex:rt.texture,u:uni,run(){e.R.setRenderTarget(rt);e.R.render(s,e.oc);return this}}}
// additive / blended glow objects for the 3D pass (never cast shadows)
export function glow(fs,uni={},o={}){const m=new T.ShaderMaterial({vertexShader:'varying vec2 u;varying vec3 vP;void main(){u=uv;vec4 w=modelMatrix*vec4(position,1.);vP=w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}',fragmentShader:'varying vec2 u;varying vec3 vP;'+fs,uniforms:uni,transparent:true,depthWrite:false,depthTest:o.dt??true,side:T.DoubleSide,blending:T.CustomBlending,blendSrc:o.pre?T.OneFactor:T.OneFactor,blendDst:o.pre?T.OneMinusSrcAlphaFactor:T.OneFactor});const q=mesh(o.geo||new T.PlaneGeometry(1,1),m);q.userData.noShadow=true;q.renderOrder=o.ro??5;q.u=uni;return q}
