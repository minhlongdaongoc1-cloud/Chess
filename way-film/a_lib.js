// Helpers shared by the a_*.js scenes: keyframes, bump, GPU baking, words, bent tubes.
import {T,C,custom,mesh,lin,clamp,lerp,ph,E,solid,text,layout} from './engine.js';
import {NZ} from './kit.js';
export const {sin,cos,tan,PI,abs,min,max,pow,exp,sqrt,floor,hypot,atan2,acos}=Math,TAU=2*PI;
export const ss=(a,b,x)=>{const t=clamp((x-a)/(b-a));return t*t*(3-2*t)};
// keyframes [[t,v,ease of the segment ENDING here],...]; v number or array
export const key=(b,K)=>{if(b<=K[0][0])return K[0][1];for(let i=1;i<K.length;i++)if(b<=K[i][0]){const e=(K[i][2]||E.ioS)((b-K[i-1][0])/(K[i][0]-K[i-1][0])),a=K[i-1][1],c=K[i][1];return Array.isArray(a)?a.map((v,j)=>lerp(v,c[j],e)):lerp(a,c,e)}return K[K.length-1][1]};
// arrives at 1 exactly at t=0 (accelerating over T beats), then rings out softly
export const slam=(t,T0=.16,amp=.07,w=21,d=6.5)=>t<=-T0?0:t<0?pow((t+T0)/T0,2.6):1+amp*exp(-d*t)*sin(w*t);
export const bounce=(t,T0=.12)=>t<=-T0?0:t<0?pow((t+T0)/T0,2):1-.16*exp(-6*t)*abs(sin(13*t)); // falling mark: lands at t=0, one small bounce
export const v3=(a,b,t)=>[lerp(a[0],b[0],t),lerp(a[1],b[1],t),lerp(a[2],b[2],t)];
export const BUMP=`vec3 bumpN(vec3 P,vec3 n,float h){vec3 dx=dFdx(P),dy=dFdy(P);float hx=dFdx(h),hy=dFdy(h);vec3 r1=cross(dy,n),r2=cross(n,dx);float det=dot(dx,r1);vec3 g=sign(det)*(hx*r1+hy*r2);return normalize(abs(det)*n-g);}
`;
// bake a heavy fragment shader once. fs: 'void main(){... gl_FragColor=...}' with varying vec2 u (y up). 8 bit targets: store sqrt(linear)
export function bake(eng,w,h,fs,uniforms={},o={}){const mip=o.mip!==false,rt=new T.WebGLRenderTarget(w,h,{type:o.half?T.HalfFloatType:T.UnsignedByteType,depthBuffer:false,generateMipmaps:mip,minFilter:mip?T.LinearMipmapLinearFilter:T.LinearFilter,magFilter:T.LinearFilter});
 rt.texture.wrapS=o.wrapS?T.RepeatWrapping:T.ClampToEdgeWrapping;rt.texture.wrapT=o.wrapT?T.RepeatWrapping:T.ClampToEdgeWrapping;rt.texture.anisotropy=o.aniso||1;
 const m=new T.ShaderMaterial({vertexShader:'varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}',fragmentShader:'varying vec2 u;'+NZ+fs,uniforms,depthTest:false,depthWrite:false}),s=new T.Scene(),q=mesh(new T.PlaneGeometry(2,2),m);s.add(q);eng.R.setRenderTarget(rt);eng.R.render(s,eng.oc);eng.R.setRenderTarget(null);return rt.texture}
// letters: bright flat-ish faces (readable) with lit, bevelled sides. o:{side,front 0..1 self light,gloss,tex:GLSL returning vec3 from (vec3 c, vec2 q) in letter-local em units}
export const wordMat=(col,o={})=>custom({col,gloss:o.gloss??.55,uniforms:{uFr:{value:o.front??.82},uSd:{value:lin(o.side||'#0d1a08')},uFk:{value:1},uEd:{value:lin(o.edge||'#ffe9c4').multiplyScalar(o.edgeK??.55)}},decl:'uniform float uFr,uFk;uniform vec3 uSd,uEd;'+(o.decl||''),surf:'void surf(inout vec3 p,inout vec3 n,vec2 q){vX=vec4(n,p.y);}',
 albedo:`vec3 albedo(vec3 b,vec2 q,vec3 P,vec3 n,inout float gloss,inout float emi){float az=abs(vX.z),f=smoothstep(.55,.95,az);emi=f*uFr;gloss*=1.-.7*f;vec3 c=b*uFk*(.84+.24*smoothstep(-.25,.62,vX.w));float bv=smoothstep(.12,.55,az)*(1.-smoothstep(.72,.96,az));${o.tex||''}c=mix(uSd,c,.25+.75*f);emi=max(emi,bv*.8);return c+uEd*bv*(.35+.65*max(vX.y,0.));}`});
// word as 3D group whose origin sits at its optical centre. w.g (Group), w.L (letters by index), w.mark(i,tag)
export function word(scene,str,m,o={}){const g=new T.Group(),s=solid(str,1,o.depth??.18,m,{al:o.al??.5,bevel:o.bevel??.012,seg:2,tr:o.tr??0,markMat:o.markMat});g.add(s);scene.add(g);return{g,s,L:s.children.filter(q=>q.ch),W:s.W,mark(i,t){const l=s.children.find(q=>q.i==i);return l&&l.marks[t]},
 put(x,y,z,em,rz=0,ry=0,rx=0){g.position.set(x,y,z);g.scale.setScalar(max(em,1e-4));g.rotation.set(rx,ry,rz);g.visible=em>1e-3}}}
// world position on plane z for a screen pixel when an unrolled camera sits at (cx,cy,cz) looking along -z with vertical fov (deg)
export const atPx=(px,py,z,cz,fov=30,cx=0,cy=0)=>{const k=tan(fov*PI/360)*(cz-z)/540;return[cx+(px-960)*k,cy-(py-540)*k,z,k]};
// tube bent along a cubic bezier given by uniforms uP0..uP3; radius from GLSL float rad(float s,float a)
export function bez(o={}){const u={uP0:{value:new T.Vector3()},uP1:{value:new T.Vector3()},uP2:{value:new T.Vector3()},uP3:{value:new T.Vector3()},...(o.uniforms||{})};
 const m=custom({col:o.col||C.leaf,gloss:o.gloss??.3,side:o.side,uniforms:u,decl:o.decl||'',albedo:o.albedo&&BUMP+o.albedo,surf:`uniform vec3 uP0,uP1,uP2,uP3;${o.rad||'float rad(float s,float a){return .1;}'}
vec3 bz(float t){float k=1.-t;return uP0*(k*k*k)+uP1*(3.*k*k*t)+uP2*(3.*k*t*t)+uP3*(t*t*t);}
void surf(inout vec3 p,inout vec3 n,vec2 q){float s=q.y,a=q.x*6.2831853;vec3 c=bz(s),t=normalize(bz(min(s+.01,1.))-bz(max(s-.01,0.))+vec3(0.,1e-6,0.));vec3 r=abs(t.z)>.9?vec3(0.,1.,0.):vec3(0.,0.,1.);vec3 X=normalize(cross(t,r)),Y=cross(X,t);float R=rad(s,a);vec3 d=X*sin(a)+Y*cos(a);float L=length(bz(min(s+.01,1.))-bz(max(s-.01,0.)))+1e-5;float dr=(rad(min(s+.01,1.),a)-rad(max(s-.01,0.),a))/L;p=c+d*R;n=normalize(d-t*dr);vX=vec4(s,a,R,0.);}`});
 const g=new T.PlaneGeometry(1,1,o.around??28,o.along??64),x=mesh(g,m);x.set=(a,b,c,d)=>{u.uP0.value.set(...a);u.uP1.value.set(...b);u.uP2.value.set(...c);u.uP3.value.set(...d)};x.u=u;return x}
// expensive soft backgrounds (walls, land) are rendered at half size into their own target inside draw(); the jittered sub-frames bring the resolution back.
// const h=half(eng,uniformsHolder); h.scene.add(...); h.quad goes into the main scene; h.render(e,s,N,light) after e.look() and after e.light is set.
export function half(eng,mat,div=2){const rt=new T.WebGLRenderTarget(Math.round(eng.W/div),Math.round(eng.H/div),{type:T.HalfFloatType,depthBuffer:true,minFilter:T.LinearFilter,magFilter:T.LinearFilter,generateMipmaps:false}),scene=new T.Scene();
 const quad=mesh(new T.PlaneGeometry(2,2),new T.ShaderMaterial({uniforms:{t:{value:rt.texture}},vertexShader:'varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,.999999,1.);}',fragmentShader:'varying vec2 u;uniform sampler2D t;void main(){gl_FragColor=vec4(texture2D(t,u).rgb,1.);}',depthWrite:false}));quad.renderOrder=60;quad.userData.noShadow=true;
 return{scene,quad,render(e,s,N){const c=e.cam,p0=c.position.clone(),L=e.light,U=mat.uniforms,cc=x=>typeof x=='string'?lin(x):x,kd=new T.Vector3(...L.dir).normalize();
  U.uBg.value.copy(cc(L.bg));U.uFogA.value=L.fa;U.uFogB.value=L.fb;U.uKeyC.value.set(L.keyC);U.uSkyC.value.set(L.skyC);U.uKey.value=L.key;U.uSky.value=L.sky;U.uAmb.value=L.amb;U.uSun.value.copy(kd);U.uL.value.copy(kd);U.uZen.value.copy(L.zen?cc(L.zen):U.uBg.value);U.uSunC.value.copy(cc(L.sunC||L.keyC));U.uGlow.value=L.glow;U.uHf.value.set(...(L.hf||[0,0,1]),0);
  e.applyProj(((s+.5)/N)-.5,((s*.61803)%1)-.5,s,Math.max(N,2));const R=e.R;R.setRenderTarget(rt);R.setClearColor(U.uBg.value,1);R.clear();R.render(scene,c);R.setClearColor(0,1);c.position.copy(p0);c.updateMatrixWorld()}}}
// put a word at a screen position (1920x1080 px) at distance d in front of the lens, facing it; em in px. returns [x,y,z,scale]
export function stick(e,w,px,py,d,em,rz=0,rx=0,ry=0){const c=e.cam,q=c.quaternion,k=tan(c.fov*PI/360)*d/540,v=new T.Vector3((px-960-e.sx*1920)*k,(540-py-e.sy*1080)*k,-d).applyQuaternion(q).add(c.position);w.g.position.copy(v);w.g.scale.setScalar(max(em*k,1e-4));w.g.quaternion.copy(q).multiply(new T.Quaternion().setFromEuler(new T.Euler(rx,ry,rz)));w.g.visible=em>1;return[v.x,v.y,v.z,em*k]}
