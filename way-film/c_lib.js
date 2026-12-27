// Module C, shared tools: free-form lit material, tileable noise, tree crowns with three levels of detail, small white birds, camera curves.
import {T,C,E,lin,clamp,lerp,rnd,shared,LIGHT_GLSL,mesh,paintTex} from './engine.js';
import {rng} from './kit.js';
export const ss=(a,b,x)=>{const t=clamp((x-a)/(b-a));return t*t*(3-2*t)};
// keyframes [[beat,value,ease into this key],...]; value = number or array
export const kf=(b,k)=>{if(b<=k[0][0])return k[0][1];for(let i=1;i<k.length;i++)if(b<k[i][0]){const[a,v]=k[i-1],[z,w,e]=k[i],t=(e||(t=>t))((b-a)/(z-a));return Array.isArray(v)?v.map((q,j)=>lerp(q,w[j],t)):lerp(v,w,t)}return k[k.length-1][1]};
// smooth curve through keys [[beat,[x,y,z]],...] (non-uniform Catmull-Rom: continuous velocity)
export const crv=(b,k)=>{const n=k.length;let i=0;while(i<n-2&&b>=k[i+1][0])i++;const[t1,p1]=k[i],[t2,p2]=k[i+1],a=k[Math.max(i-1,0)],z=k[Math.min(i+2,n-1)],h=t2-t1,t=clamp((b-t1)/h);
 return p1.map((_,c)=>{const m1=i>0?(p2[c]-a[1][c])/(t2-a[0]):(p2[c]-p1[c])/h,m2=i<n-2?(z[1][c]-p1[c])/(z[0]-t1):(p2[c]-p1[c])/h,u=t*t,w=u*t;return(2*w-3*u+1)*p1[c]+(w-2*u+t)*h*m1+(3*u-2*w)*p2[c]+(w-u)*h*m2})};
// material with free vertex + fragment bodies. VERT must set world position P and world normal N; FRAG must set colour c (gets n,V,dist,vP,vU,vL,vC,vX).
export function cm(o){const u={...shared,...(o.uniforms||{})},V='varying vec3 vP,vN,vC,vL;varying vec2 vU;varying vec4 vX;';
 const VS=`${V}${o.decl||''}${o.vdecl||''}
void main(){vec3 p=position,nn=normal,P,N;vU=uv;vL=position;vC=vec3(1.);vX=vec4(0.);
${o.vert||'P=(modelMatrix*vec4(p,1.)).xyz;N=mat3(modelMatrix)*nn;'}
vP=P;vN=N;gl_Position=projectionMatrix*viewMatrix*vec4(P,1.);}`;
 const FS=`${V}${LIGHT_GLSL}
vec3 lit(vec3 P,vec3 n,vec3 V,vec3 alb,float ao,float wr){float nl=(dot(n,uL)+wr)/(1.+wr),a=nl>0.?sh(uML,tL,P+n*uB.x*2.5,.003)*nl:0.;return alb*(uKeyC*(uKey*a)+uSkyC*(uAmb*ao*(.62+.38*n.y)));}
${o.decl||''}${o.fdecl||''}
void main(){vec3 V=cameraPosition-vP;float dist=length(V);V/=dist;gDir=-V;vec3 n=normalize(vN),c=vec3(0.);if(!gl_FrontFacing)n=-n;
${o.frag}
gl_FragColor=vec4(${o.nofog?'c':'fogit(c,dist)'},${o.alpha||'1.'});}`;
 const m=new T.ShaderMaterial({vertexShader:VS,fragmentShader:FS,side:o.side??T.FrontSide,uniforms:u,...(o.mat||{})});
 if(!o.noShadow)m.userData.dm=new T.ShaderMaterial({vertexShader:VS,fragmentShader:'void main(){gl_FragColor=vec4(1.);}',side:T.DoubleSide,colorWrite:false,uniforms:u});return m}
// tileable noise texture, RGBA: R soft fbm, G billows (cauliflower), B second fbm, A fine fbm. at(x,y,ch) reads it in JS (x,y in 0..1, wraps)
export function noiseTex(n=256,seed=3){const R=rng(seed),oct=[4,8,16,32,64,128],mk=()=>oct.map(o=>Float32Array.from({length:o*o},R)),L=[mk(),mk(),mk(),mk()],D=new Float32Array(n*n*4);
 const sm=(l,o,x,y)=>{x*=o;y*=o;const i=Math.floor(x),j=Math.floor(y);let f=x-i,g=y-j;f=f*f*(3-2*f);g=g*g*(3-2*g);const a=(p,q)=>l[((q%o+o)%o)*o+(p%o+o)%o];return lerp(lerp(a(i,j),a(i+1,j),f),lerp(a(i,j+1),a(i+1,j+1),f),g)};
 for(let y=0;y<n;y++)for(let x=0;x<n;x++){const k=(y*n+x)*4,u=x/n,v=y/n;let r=0,g=0,b=0,a=0;for(let i=0;i<6;i++){const w=.5**(i+1);r+=w*sm(L[0][i],oct[i],u,v);if(i<5)g+=w*Math.abs(2*sm(L[1][i],oct[i],u,v)-1);b+=w*sm(L[2][i],oct[i],u,v);if(i>1)a+=w*4*sm(L[3][i],oct[i],u,v)}D[k]=clamp(r*1.7-.35);D[k+1]=clamp(1-g*1.75);D[k+2]=clamp(b*1.7-.35);D[k+3]=clamp(a*1.6-.3)}
 const U=new Uint8Array(D.length);for(let i=0;i<D.length;i++)U[i]=D[i]*255;const t=new T.DataTexture(U,n,n,T.RGBAFormat,T.UnsignedByteType);t.wrapS=t.wrapT=T.RepeatWrapping;t.minFilter=T.LinearMipmapLinearFilter;t.magFilter=T.LinearFilter;t.generateMipmaps=true;t.needsUpdate=true;
 return{tex:t,at(x,y,c=0){x=(x-Math.floor(x))*n;y=(y-Math.floor(y))*n;const i=x|0,j=y|0,f=x-i,g=y-j,q=(p,r)=>D[((r%n)*n+p%n)*4+c];return lerp(lerp(q(i,j),q(i+1,j),f),lerp(q(i,j+1),q(i+1,j+1),f),g)}}}
let NT;export const N0=()=>NT??=noiseTex();
// foliage: thousands of overlapping leaves, tileable. R = brightness of the leaf, G = cut-out noise for ragged silhouettes
let LT;export const leafTex=()=>LT??=paintTex(512,512,g=>{g.fillStyle='#2c4000';g.fillRect(0,0,512,512);const R=rng(5);for(let i=0;i<5200;i++){const f=i/5200,x=R()*512,y=R()*512,l=9+R()*12,a=R()*6.283,v=Math.round(40+190*f*(.6+.4*R())),k=Math.round(60+195*R());g.fillStyle=`rgb(${v},${k},0)`;for(const dx of[-512,0,512])for(const dy of[-512,0,512]){if(x+dx<-30||x+dx>542||y+dy<-30||y+dy>542)continue;g.beginPath();g.ellipse(x+dx,y+dy,l,l*.42,a,0,7);g.fill()}}},{mip:true,wrap:true});
// ---------------------------------------------------------------- crowns
const ico=d=>{const p=new T.IcosahedronGeometry(1,d).attributes.position,map=new Map(),V=[],ix=[];for(let i=0;i<p.count;i++){const v=[p.getX(i),p.getY(i),p.getZ(i)],k=v.map(q=>Math.round(q*2e3)).join();let j=map.get(k);if(j===undefined){j=V.length;map.set(k,j);V.push(v)}ix.push(j)}return{V,ix}};
// unit crown: about 1 wide in radius, foot at y=0. kind 0 broad dome, 1 lumpy ball, 2 tall emergent, 3 layered umbrella. uv = (cavity light, height 0..1)
export function crownGeo(kind,d,seed=1){const R=rng(seed*31+kind),K=[17,21,19,13][kind],cl=[],sx=[1.08,.92,.72,1.15][kind],sy=[.62,.82,1.12,.40][kind],y0=[.46,.66,.98,.72][kind];
 for(let i=0;i<K;i++){const y=1-(i+.35)/K*1.5,a=i*2.39996+R()*.7,r=Math.sqrt(Math.max(0,1-y*y));cl.push([Math.cos(a)*r,y,Math.sin(a)*r,.50+.22*R(),.70+.55*R()])}
 const{V,ix}=ico(d),pos=[],uv=[];for(const v of V){let m=0;for(const c of cl){const q=Math.acos(clamp(v[0]*c[0]+v[1]*c[1]+v[2]*c[2],-1,1))/c[3];if(q<1)m=Math.max(m,c[4]*Math.sqrt(1-q*q))}const r=.60+.44*m;let y=v[1]*r*sy;if(y<-.2)y=-.2+(y+.2)*.35;y+=y0;pos.push(v[0]*r*sx,y,v[2]*r*sx);uv.push(clamp(.25+.75*m),clamp(y/(y0+sy)))}
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(pos,3));g.setAttribute('uv',new T.Float32BufferAttribute(uv,2));g.setIndex(ix);g.computeVertexNormals();return g}
