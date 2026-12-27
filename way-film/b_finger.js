// 15-17 vân tay: a real fingertip pressed against glass. The print is grown, not drawn: an orientation field with a whorl and two deltas, lightly bent round the words,
// then repeated oriented filtering lets the ridges organise themselves (forks and endings appear by themselves, as in real skin).
import {T,C,lin,mesh,custom,clamp,lerp} from './engine.js';
import {NZ,scatter} from './kit.js';
import {sin,cos,PI,TAU,exp,abs,min,max,floor,hypot,pow,sqrt,pass,glow} from './b_kit.js';
const X0=-8.4,Y0=-6.6,WX=16.8,WY=14.8,PX=76,TT=.262;                  // print domain in units, resolution, ridge period
export function print(e,V,Tq,off){                                         // V,Tq = {tex,b} distance fields of the two words, off = how far they stand apart from their field position
 const W=Math.round(WX*PX),H=Math.round(WY*PX),hf={type:T.HalfFloatType},com=`const vec4 D=vec4(${X0.toFixed(2)},${Y0.toFixed(2)},${WX.toFixed(2)},${WY.toFixed(2)});const float TT=${TT};`;
 const O=pass(e,W>>1,H>>1,NZ+com+`uniform sampler2D tV,tT;uniform vec4 bV,bT;uniform vec2 of;
float wd(sampler2D t,vec4 b,vec2 p){vec2 q=vec2((p.x-b.x)/b.z,(b.y-p.y)/b.w),c=clamp(q,vec2(.004),vec2(.996));return (.5-texture2D(t,c).r)*5.2+length((q-c)*b.zw);}
float ds(vec2 p){return min(wd(tV,bV,p+vec2(of.x,0.)),wd(tT,bT,p-vec2(of.y,0.)));}
float ar(vec2 a){return atan(a.y,a.x);}
void main(){vec2 p=D.xy+u*D.zw,q=p+.16*(vec2(fbm2(p*.5+3.),fbm2(p*.5+11.))-.47)*2.;float t=.5*(ar(q-vec2(.05,.42))+ar(q-vec2(-.05,-.42))-ar(q-vec2(-4.0,-3.0))-ar(q-vec2(4.15,-3.2)));
 float rr=length(p);t+=.16*exp(-rr*.35);vec2 v=vec2(cos(2.*t),sin(2.*t));float ph=ar(p)+1.5708;v=mix(v,vec2(cos(2.*ph),sin(2.*ph)),smoothstep(1.5,5.5,p.y)*.55);
 float d=ds(p);vec2 g=vec2(ds(p+vec2(.05,0.))-ds(p-vec2(.05,0.)),ds(p+vec2(0.,.05))-ds(p-vec2(0.,.05)));float ps=ar(g)+1.5708;float w=.50*exp(-max(d,0.)/.42)*smoothstep(.9,1.7,rr);v=mix(v,vec2(cos(2.*ps),sin(2.*ps)),w);
 gl_FragColor=vec4(normalize(v+1e-5),d,1.);}`,{tV:{value:V.tex},bV:{value:V.b},tT:{value:Tq.tex},bT:{value:Tq.b},of:{value:new T.Vector2(off[0],off[1])}},hf).run();
 const uI={value:null},uA={value:null},uO={value:O.tex},dir='vec2 o=normalize(texture2D(tO,u).xy);vec2 t=vec2(sqrt(max(.5+.5*o.x,0.)),sign(o.y)*sqrt(max(.5-.5*o.x,0.)));';
 const I0=pass(e,W,H,NZ+com+`void main(){vec2 p=D.xy+u*D.zw;float r=length(p*vec2(1.,.90)),c=cos(6.2832*r/TT+atan(p.y,p.x));gl_FragColor=vec4(mix(c,(vn2(u*vec2(${(W/7).toFixed(1)},${(H/7).toFixed(1)}))-.5)*1.6,smoothstep(.7,2.4,r)));}`,{},hf).run();
 const A=pass(e,W,H,com+`uniform sampler2D tI,tO;void main(){${dir}float s=0.,w=0.;for(int k=-4;k<=4;k++){float g=exp(-float(k*k)/9.);s+=g*texture2D(tI,u+t*float(k)*TT*.13/D.zw).r;w+=g;}gl_FragColor=vec4(s/w);}`,{tI:uI,tO:uO},hf);
 const B=[0,1].map(()=>pass(e,W,H,com+`uniform sampler2D tA,tO;void main(){${dir}vec2 n=vec2(-t.y,t.x);float s=0.,w=0.,m=0.;for(int k=-7;k<=7;k++){float x=float(k)/7.;float g=exp(-x*x*2.6),c=cos(6.2832*x*1.0),a=texture2D(tA,u+n*x*TT/D.zw).r;s+=g*c*a;m+=g*a;w+=g;}float v=(s-m*.075)/w;gl_FragColor=vec4(v*5.2/(1.+abs(v*5.2)*.86));}`,{tA:uA,tO:uO},hf));
 let cur=I0;for(let i=0;i<22;i++){uI.value=cur.tex;A.run();uA.value=A.tex;cur=B[i&1].run()}
 // read it back once to put the sweat pores exactly on the crests
 const R8=pass(e,W,H,'uniform sampler2D a;void main(){float v=texture2D(a,u).r;gl_FragColor=vec4(clamp(v*.5+.5,0.,1.));}',{a:{value:cur.tex}}).run(),buf=new Uint8Array(W*H*4);e.R.readRenderTargetPixels(R8.rt,0,0,W,H,buf);
 const h=(x,y)=>{x=clamp(x,1,W-3);y=clamp(y,1,H-3);const i=x|0,j=y|0,f=x-i,g=y-j,o=(j*W+i)*4;return lerp(lerp(buf[o],buf[o+4],f),lerp(buf[o+W*4],buf[o+W*4+4],f),g)};
 const cv=document.createElement('canvas');cv.width=W;cv.height=H;const g=cv.getContext('2d');g.fillStyle='#fff';const cell=.215*PX,cs=cell/1.4143,GW=Math.ceil(W/cs)+1,grid=new Map();
 for(const[a,b]of scatter(W,H,.15*PX,()=>true,3)){let x=a,y=b;for(let k=0;k<9;k++){const dx=h(x+2,y)-h(x-2,y),dy=h(x,y+2)-h(x,y-2);x+=clamp(dx*.045,-1.6,1.6);y+=clamp(dy*.045,-1.6,1.6)}if(h(x,y)<200)continue;const i=x/cs|0,j=y/cs|0;let ok=true;for(let q=-2;q<=2&&ok;q++)for(let r=-2;r<=2;r++){const p=grid.get((j+q)*GW+i+r);if(p&&(p[0]-x)**2+(p[1]-y)**2<cell*cell){ok=false;break}}if(!ok)continue;grid.set(j*GW+i,[x,y]);g.beginPath();g.ellipse(x,H-y,.030*PX*(1+.35*sin(a*7)),.024*PX,a,0,7);g.fill()}
 const pt=new T.CanvasTexture(cv);pt.generateMipmaps=false;pt.minFilter=T.LinearFilter;pt.colorSpace=T.NoColorSpace;
 return pass(e,W,H,NZ+com+`uniform sampler2D a,b;void main(){vec2 p=D.xy+u*D.zw,d=vec2(.6)/vec2(${W}.,${H}.);float v=texture2D(a,u).r,po=.25*(texture2D(b,u+d).r+texture2D(b,u-d).r+texture2D(b,u+vec2(d.x,-d.y)).r+texture2D(b,u-vec2(d.x,-d.y)).r);gl_FragColor=vec4(clamp(v*.52+.5,0.,1.),po,fbm2(p*1.3+4.),fbm2(p*9.+1.));}`,{a:{value:cur.tex},b:{value:pt}},{mip:true}).run().tex}
export function finger(e,sc,tP){
 const U={tP:{value:tP},kO:{value:new T.Vector4(5.2,4.85,16,0)},kEc:{value:.1},kZ:{value:0},kY:{value:0},kSk:{value:9},kPz:{value:0},kPl:{value:9},kDk:{value:0},kMoi:{value:new T.Vector3()},kGl:{value:1},kShd:{value:1},kAm:{value:1}};
 const M=custom({uniforms:U,decl:'uniform sampler2D tP;uniform vec4 kO;uniform vec3 kMoi;uniform float kShd,kY,kEc,kZ,kSk,kPz,kPl,kDk,kGl,kAm;varying vec2 vEr;',
  surf:`void surf(inout vec3 p,inout vec3 n,vec2 q){vec2 d=p.xy,b=vec2(kO.x,d.y>0.?kO.y:kO.z);float m=p.z,E,z=0.,f=0.,H=(1.-kEc)*kO.x;if(m<=1.)E=kEc*m;else if(m<=2.){f=(m-1.)*1.5708;E=kEc+(1.-kEc)*sin(f);z=-H*(1.-cos(f));}else{f=1.5708;E=1.;z=-H-(m-2.)*9.;}
 vec2 w=d*b*E;p=vec3(w.x+kO.w,w.y+kY,z+kZ);vEr=normalize(d/b);n=vec3(vEr*sin(f),cos(f));vX=vec4(d*b*(m<=1.?E:kEc+(1.-kEc)*f),f,E);}`,
  albedo:`vec3 albedo(vec3 base,vec2 q0,vec3 P,inout vec3 n,inout float gloss,inout float emi){emi=1.;gloss=0.;vec2 t=vX.xy,er=normalize(vEr),et=vec2(-er.y,er.x);float f=vX.z,E=vX.w,cf=cos(f),sf=sin(f);vec3 V=normalize(cameraPosition-P),N=vec3(er*sf,cf);
 vec2 q=(t-vec2(${X0.toFixed(2)},${Y0.toFixed(2)}))/vec2(${WX.toFixed(2)},${WY.toFixed(2)});const vec2 du=vec2(.020/${WX.toFixed(2)},0.),dv=vec2(0.,.020/${WY.toFixed(2)});vec4 a=texture2D(tP,q);float h=a.r;vec2 g=vec2(texture2D(tP,q+du).r-h,texture2D(tP,q+dv).r-h)/.020;
 float r=length(t),pl=smoothstep(kPl+.35,kPl-.35,r)*kAm,con=kPz*smoothstep(.12,-.02,f);
 float hc=min(h,mix(1.,.62,con)),fl=step(h,mix(1.,.62,con));g*=mix(.05,1.,fl)*pl*.072;                                          // pressed ridges have flat tops
 vec3 tr=vec3(er*cf,-sf),tt=vec3(et,0.);float gr=dot(g,er),gt=dot(g,et);vec2 fn=(a.ba-.5)*.16;n=normalize(N-tr*(gr+fn.x)-tt*(gt+fn.y));
 // light: raking key, soft round the form, self shadow of the ridges
 float nl=dot(n,uL),Nl=dot(N,uL);vec3 lt=uL-N*Nl;vec2 l2=vec2(dot(lt,tr),dot(lt,tt));l2=er*l2.x+et*l2.y;float ll=max(length(l2),1e-3),oc=0.;float hs1=texture2D(tP,q+l2/ll*(.075+.05*hs(gl_FragCoord.xy+uB.y))/vec2(${WX.toFixed(2)},${WY.toFixed(2)})).r;oc=smoothstep(.02,.40,(hs1-hc)-.85*max(Nl,0.)/ll)*pl;
 float s=Nl>-.1?sh(uML,tL,P+N*uB.x*3.,.004):0.,d=sh(uMD,tD,P+N*uB.x*8.,.014);
 vec3 wr=vec3(.42,.16,.09),lit=pow(clamp((vec3(nl)+wr)/(1.+wr),0.,1.),vec3(1.25))*(1.-oc*vec3(.55,.80,.88))*mix(vec3(.30,.10,.08),vec3(1.),s);             // red travels furthest through flesh
 float cr=smoothstep(.12,.80,h);vec3 c=mix(vec3(.225,.046,.034),vec3(.500,.232,.165),mix(.62,cr,pl));c*=.78+.44*a.b;c=mix(c,c*vec3(1.08,.80,.74),smoothstep(.45,.75,a.b)*.6);
 c=mix(c,mix(vec3(.23,.048,.034),vec3(.735,.440,.330),smoothstep(.45,.66,h))*(.86+.28*a.b),con*.80*pl);c*=1.-.60*a.g*pl;
 c=mix(vec3(.52,.235,.070)*(.6+.5*cr),c,smoothstep(kSk+.3,kSk-.3,r));
 float cav=mix(1.,mix(.55,1.,smoothstep(.05,.7,h)),pl);
 vec3 o=c*(uKeyC*uKey*lit+uSkyC*(uSky*d*max(dot(n,uD),0.)*cav+uAmb*cav));
 vec3 H=normalize(uL+V);float sp=max(dot(n,H),0.),fr=pow(1.-max(dot(n,V),0.),4.);o+=uKeyC*uKey*s*(1.-oc)*(.055*pow(sp,14.)+(.10+.12*con)*pow(sp,60.)*(1.-a.g))*pl+uKeyC*uKey*s*.04*pow(sp,10.);
 o+=vec3(.95,.115,.050)*.42*uKey*pow(clamp(1.-abs(Nl)*2.2,0.,1.),2.)*c;                                                          // the terminator bleeds red
 o+=(vec3(.16,.34,.32)*fr*1.1+vec3(1.,.62,.36)*pow(1.-max(dot(N,V),0.),2.5)*max(dot(er,normalize(vec2(.8,-.35))),0.)*.10);     // cool rim, warm bounce
 o*=mix(1.,.30,smoothstep(0.,3.2,-(P.z-kZ)));
 {vec2 w1=abs(P.xy-vec2(4.4,-.25))-vec2(2.4,.75);float dw=length(max(w1,0.));o*=mix(1.,mix(.15,1.,smoothstep(-.15,2.0,dw)),kShd);w1=abs(P.xy-vec2(-4.7,.0))-vec2(2.7,.85);dw=length(max(w1,0.));o*=mix(1.,mix(.50,1.,smoothstep(0.,1.5,dw)),kShd);}
 o+=kGl*vec3(1.,.36,.07)*exp(-r*1.25)*(.22+.55*cr);
 if(kMoi.x>0.){float m=exp(-pow((f*.9-kMoi.y)/kMoi.z,2.))*kMoi.x;o=mix(o,o*.5+vec3(.24,.31,.30)*(.55+.7*a.b),m);o+=vec3(.55,.68,.66)*m*smoothstep(.60,.72,a.a)*.5;}
 o=mix(o,o*vec3(.055,.13,.12)+vec3(.0020,.0075,.0070),kDk);return o;}`});
 const Ms=[0,.12,.25,.4,.55,.7,.85,1,1.05,1.1,1.16,1.22,1.29,1.36,1.43,1.5,1.57,1.64,1.71,1.78,1.85,1.91,1.96,2,3],SG=240,pos=[],ix=[];Ms.forEach((m,i)=>{for(let j=0;j<=SG;j++){const a=j/SG*TAU;pos.push(cos(a),sin(a),m);if(i&&j<SG){const q=i*(SG+1)+j,o=q-SG-1;ix.push(o,q,q+1,o,q+1,o+1)}}});
 const geo=new T.BufferGeometry();geo.setAttribute('position',new T.Float32BufferAttribute(pos,3));geo.setAttribute('normal',new T.Float32BufferAttribute(new Float32Array(pos.length),3));geo.setAttribute('uv',new T.Float32BufferAttribute(new Float32Array(pos.length/3*2),2));geo.setIndex(ix);
 const m=mesh(geo,M);m.userData.noShadow=true;sc.add(m);
 // what lies behind the glass: the pool, far out of focus
 const bg=glow(`uniform vec2 kPx;uniform float kB,kD;vec3 L3(vec3 c){return c*(c*(c*.305306011+.682171111)+.012522878);}
void main(){vec2 p=vec2(gl_FragCoord.x*kPx.x,1080.-gl_FragCoord.y*kPx.y);vec3 c=L3(mix(vec3(.1020,.3608,.3804),vec3(.0392,.1686,.1882),clamp(length(p-vec2(960.,500.))/1150.,0.,1.)));float s=0.;
 vec2 z=p/1080.;s=.5+.5*sin(z.x*3.1+1.4*sin(z.y*2.7+1.))*sin(z.y*3.7+z.x*1.3);s*=s;
 gl_FragColor=vec4(mix(c,c*.55+vec3(.030,.085,.050)*s,kB)*(1.-.72*kD),1.);}`,{kPx:{value:new T.Vector2(1920/e.W,1080/e.H)},kB:{value:0},kD:{value:0}},{pre:true,ro:-9,dt:false,geo:new T.PlaneGeometry(90,60)});bg.position.z=-14;bg.material.transparent=false;sc.add(bg);
 return{m,bg,U}}
