// B1 + B2: 48 threads -> 48 lacquered prisms that carry the names -> the 48 fins of the atrium of Tòa nhà Thế kỷ.
// World: 1 unit = 100 px of the wall. The axis of the shaft is the Y axis; the wall's front plane is z = -R.
import {T,C,lin,mixc,css,clamp,ph,lerp,E,spring,kick,rnd,noise1,custom,mesh,text,serif,layout,paintTex,SRGB_GLSL,Yarn,Inst,box,mat,shared} from './engine.js';
import {paintFace,kinhTe,KT} from './b_type.js';
export const P=.4,R=48*P/(2*Math.PI);
const {sin,cos,PI,abs,min,max,exp}=Math;
const f3=x=>x.toFixed(5),v4=a=>`vec4(${a.map(f3).join(',')})`;
// ---- cross-sections (x,z,nx,nz) of one slat about its own axis: C = round thread, T = triangular prism, F = fin
const w=.389,ch=.012,rin=w/(2*Math.sqrt(3)),FW=.105,FD=.62; // face width, chamfer, inradius, fin half width / depth
const cT=[],cF=[],cC=[],face=[];
for(let e=0;e<6;e++){const a=e*PI/3;
 if(e%2==0){const n=[sin(a),cos(a)],t=[cos(a),-sin(a)];for(const s of[-1,1])cT.push([n[0]*rin+t[0]*s*(w/2-ch),n[1]*rin+t[1]*s*(w/2-ch),...n])}else cT.push(null,null)}
for(let e=1;e<6;e+=2){const a=e*PI/3;cT[e*2]=[...cT[e*2-1].slice(0,2),sin(a),cos(a)];cT[e*2+1]=[...cT[(e*2+2)%12].slice(0,2),sin(a),cos(a)]}
{const h=FW,c=.02,z=rin,D=FD,q=[[-h+c,z],[h-c,z],[h-c,z],[h,z-c],[h,z-c],[h,z-D],[h,z-D],[-h,z-D],[-h,z-D],[-h,z-c],[-h,z-c],[-h+c,z]],n=[[0,1],[.707,.707],[1,0],[0,-1],[-1,0],[-.707,.707]];q.forEach((p,i)=>cF.push([...p,...n[i>>1]]))}
for(let e=0;e<6;e++)for(const s of[-1,1]){const a=(e+s*.5)*PI/3;cC.push([.07*sin(a),rin+.07*cos(a),sin(a),cos(a)])}
for(let e=0;e<6;e++){const f=e%2?3:e/2;face.push(f,f)}
const across=[];for(let e=0;e<6;e++){const s=w/2-ch;across.push(...(e%2?[s,-s]:[-s,s]))}
const arr=(n,t,a)=>`const ${t} ${n}[${a.length}]=${t}[${a.length}](${a.map(x=>Array.isArray(x)?v4(x):f3(x)).join(',')});`;
// rows: dense where the twist is visible, sparse beyond
const ys=[-40,-14,-8];for(let i=0;i<=44;i++)ys.push(-6+12*i/44);ys.push(8,14,40,90);
function slatGeo(ys){const pos=[],uv=[],nor=[],idx=[];ys.forEach((y,j)=>{for(let v=0;v<12;v++){pos.push(v,y,0);nor.push(0,0,1);uv.push(v,j);if(j<ys.length-1&&v%2==0){const a=j*12+v;idx.push(a,a+1,a+12,a+1,a+13,a+12)}}});
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(pos,3));g.setAttribute('normal',new T.Float32BufferAttribute(nor,3));g.setAttribute('uv',new T.Float32BufferAttribute(uv,2));g.setIndex(idx);return g}
export function slats(){
 const masks=[0,1,2,3].map(i=>paintTex(2880,1620,g=>{g.fillStyle='#000';g.fillRect(0,0,2880,1620);g.scale(1.5,1.5);g.globalCompositeOperation='lighter';paintFace(g,i,{name:'#f00',year:'#0f0'});kinhTe(g,'#00f','#00f')}));
 const u={kA:{value:masks[0]},kB:{value:masks[1]},kDir:{value:1},kMode:{value:0},kT0:{value:0},kT1:{value:1},kDur:{value:.3},kNow:{value:0},kSwell:{value:0},kFin:{value:0},kWrap:{value:0},kAnch:{value:1},kLift:{value:0},
  kBgA:{value:new T.Color()},kBgB:{value:new T.Color()},kNaA:{value:new T.Color()},kNaB:{value:new T.Color()},kYeA:{value:new T.Color()},kYeB:{value:new T.Color()},kK1A:{value:new T.Color()},kK1B:{value:new T.Color()},kK2A:{value:new T.Color()},kK2B:{value:new T.Color()},kThr:{value:lin(C.blue)},kTop:{value:1e3},kSh:{value:lin('#1F62C4')}};
 const decl=Object.entries(u).map(([k,v])=>`uniform ${v.value.isTexture?'sampler2D':v.value.isColor?'vec3':'float'} ${k};`).join('');
 const surf=`${arr('cT','vec4',cT)}${arr('cF','vec4',cF)}${arr('cC','vec4',cC)}${arr('cId','float',face)}${arr('cA','float',across)}
float ez(float t){t=clamp(t,0.,1.);return t<.5?4.*t*t*t:1.-pow(2.-2.*t,3.)*.5;}
void surf(inout vec3 p,inout vec3 n,vec2 uv0){int v=int(p.x+.5);float y=min(p.y,kTop),X=(float(gl_InstanceID)-23.5)*${f3(P)};
 vec4 A=cT[v];float h=clamp(y/10.8+.5,0.,1.),x01=X/19.2+.5;
 float q=kMode<.5?mix(x01,1.-h,.3):kMode<1.5?mix(1.-x01,h,.3):mix(abs(X)/9.6,h,.22);   // place of this point in the travelling wave
 float t0=kT0+q*(kT1-kDur-kT0),t=(kNow-t0)/kDur,S=ez(t),af=kNow-t0-kDur;if(af>0.)S+=.055*sin(af*26.)*exp(-af*13.);
 float th=kDir*2.0943951*S,c=cos(th),s=sin(th);vec2 o=vec2(A.x*c+A.y*s,-A.x*s+A.y*c),m=vec2(A.z*c+A.w*s,-A.z*s+A.w*c);
 float sw=1.;if(kSwell<.999){float d=abs(X)/9.6,k=clamp((kSwell*1.35-d*.35),0.,1.);sw=k;float j=1.-pow(1.-k,3.);o=mix(cC[v].xy,o,j);m=mix(cC[v].zw,m,j);}
 o=mix(o,cF[v].xy,kFin);m=mix(m,cF[v].zw,kFin);
 float bul=kLift*sin(3.14159*clamp(t,0.,1.));
 float k=kWrap/${f3(R)},al=X*k;vec2 ct=k>1e-5?vec2(sin(al)/k,(1.-cos(al))/k):vec2(X,0.),tn=vec2(cos(al),sin(al)),nr=vec2(-sin(al),cos(al));
 vec2 W=ct+tn*o.x+nr*(o.y-${f3(rin)}+bul);p=vec3(W.x,y,W.y-${f3(R)});n=vec3(tn.x*m.x+nr.x*m.y,0.,tn.y*m.x+nr.y*m.y);
 vX=vec4(X+cA[v],y,cId[v],sw);}`;
 const albedo=`${SRGB_GLSL}
vec3 albedo(vec3 base,vec2 uv0,vec3 P,vec3 n,inout float gloss,inout float emi){
 float nf=kDir>0.?2.:1.;bool nw=abs(vX.z-nf)<.5;bool edge=vX.z>2.5;
 vec2 q=vX.xy,a=q;if(kAnch>.5){vec3 c=cameraPosition;float t=(-${f3(R)}-c.z)/(P.z-c.z);a=c.xy+(P.xy-c.xy)*t;}
 vec2 uq=clamp(q/vec2(19.2,10.8)+.5,.001,.999),ua=clamp(a/vec2(19.2,10.8)+.5,.001,.999);
 vec3 m=nw?texture2D(kB,uq).rgb:texture2D(kA,uq).rgb;float kt=texture2D(kA,ua).b;
 vec3 bg=nw?kBgB:kBgA,c=bg;c=mix(c,nw?kNaB:kNaA,m.r);c=mix(c,nw?kYeB:kYeA,m.g);vec3 k1=nw?kK1B:kK1A,k2=nw?kK2B:kK2A;c=mix(c,a.x*100.+960.>${f3(0)}+kSplit?k2:k1,kt);
 vec3 V=normalize(cameraPosition-P),r=reflect(-V,n);float az=atan(r.x,r.z);
 float st=smoothstep(.17,.06,abs(az+.86))+.7*smoothstep(.10,.03,abs(az-1.05))+.10*smoothstep(.16,.0,abs(az-.02));
 float fr=.10+.9*pow(1.-max(dot(n,V),0.),4.);
 if(edge)c=mix(bg,vec3(1.),.10);
 c=mix(kThr,c,smoothstep(.02,.55,vX.w));
 c+=vec3(1.,.97,.92)*st*fr*1.5*(1.-kFin)*smoothstep(.5,1.,vX.w);
 gloss*=1.-kFin;emi=.30*(1.-kFin);
 if(kFin>0.){float g=smoothstep(-19.,-.5,P.y),sd=vX.z<.5?0.:1.;vec3 f=mix(c*mix(vec3(.76,.82,.98),vec3(1.24),g),kSh*mix(.10,.80,g),sd);c=mix(c,f,kFin);emi=mix(emi,.62,kFin);}
 return c;}`;
 u.kSplit={value:KTsplit};
 const m=custom({surf,albedo,decl:decl+'uniform float kSplit;',uniforms:u,gloss:.35,side:T.DoubleSide});
 const mk=r=>{const im=new T.InstancedMesh(slatGeo(r),m,48);im.frustumCulled=false;for(let i=0;i<48;i++)im.setMatrixAt(i,new T.Matrix4());return im};
 return{mesh:mk(ys),fins:mk([-14,-5.4,0,5.4,14,90]),u,masks}} // fins = the same slats without the rows that only the twist needs
const L=layout('KINH TẾ',KT.cap,{al:1,wd:KT.wd}),KTsplit=KT.x+L[4].x+L[4].w/2;
const FC=[[C.navy,C.white,C.gold,C.white,C.white],[C.red,C.white,C.gold,C.white,C.white],[C.blue,C.white,C.gold,C.white,C.white],[C.paper,C.navy,C.red,C.blue,C.red]];
// set the state of the wall for beat b (20..24)
export function wallState(s,b){const u=s.u,k=b<21?1:b<22?2:b<23.5?3:4,pair=(n,c)=>{u['k'+n].value.set(c)};
 const land=20+k,a=k-1; // the wave that lands on `land` turns composition a into a+1
 const z=min(3,a+1);u.kA.value=s.masks[a];u.kB.value=s.masks[z];['Bg','Na','Ye','K1','K2'].forEach((n,i)=>{pair(n+'A',FC[a][i]);pair(n+'B',FC[z][i])});
 u.kNow.value=k==4?0:b;u.kT1.value=land;u.kT0.value=land-.46;u.kDur.value=.25;u.kDir.value=[1,-1,1,1][a];u.kMode.value=min(a,2);u.kLift.value=.55;
 u.kSwell.value=E.o3(clamp((b-20)/.36));u.kAnch.value=b<23.4?1:0}
