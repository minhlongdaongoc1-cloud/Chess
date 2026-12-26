// Scene C3 (and the wave that opens C4): the 750 x 400 cloth as a sheet of shot silk - blue warp, red weft - with the map in gold thread and the type embroidered into it.
import {T,C,lin,shared,LIGHT_GLSL,mesh,text,serif,outline} from './engine.js';
import {NX,NY,CW,CH,HN,LABELS} from './c_map.js';
import {mapTex,PAL,rim} from './c_weave.js';
export const TY={x:106,numY:884,numCap:206,numWd:.08,kh:642,ng:980,sz:64};
// embroidery masks, 2x resolution. left block x 0..1000: R number, G words around it, B QUOC DAN. right block x 1420..1920: labels
const cv=(w,h,f)=>{const c=document.createElement('canvas');c.width=w;c.height=h;const g=c.getContext('2d');g.fillStyle='#000';g.fillRect(0,0,w,h);g.globalCompositeOperation='lighter';f(g);const t=new T.CanvasTexture(c);t.colorSpace=T.NoColorSpace;t.generateMipmaps=true;t.minFilter=T.LinearMipmapLinearFilter;t.magFilter=T.LinearFilter;t.anisotropy=4;t.flipY=false;return t};
export const typeTex=()=>cv(2000,2160,g=>{g.scale(2,2);text(g,'300.000',TY.x,TY.numY,TY.numCap,{fill:'#f00',wd:TY.numWd,wg:1});
 serif(g,'khoảng',TY.x+4,TY.kh,TY.sz,'#0f0',{w:460});serif(g,'người học đã tốt nghiệp',TY.x+4,TY.ng,TY.sz,'#0f0',{w:460});
 text(g,'QUỐC',100,504,288,{fill:'#00f',wd:.15,wg:1});text(g,'DÂN',100,946,288,{fill:'#00f',wd:.415,wg:1})});
export const labTex=()=>cv(1000,2160,g=>{g.scale(2,2);g.translate(-1420,0);for(const l of LABELS)serif(g,l.t,l.x,l.y,l.sz,'#f00',{w:520})});
export const X0=-320,X1=2240,Y0=-260,Y1=1340; // the sheet reaches beyond the frame
export const CLOTH_DECL=`
uniform float uT,uAmp,uRing,uRingA,uFold,uFoldA,uIn;uniform vec4 uCurl; // uCurl: y of the fold line (px), radius (units), amount, sway
vec3 gw(vec2 p,vec2 d,float k,float a,float w,float q){float th=k*dot(d,p)+w;return vec3(-d*q*a*cos(th),a*sin(th));}
// P in frame pixels (y down) -> world (1 unit = 100 px)
vec3 cloth(vec2 P){vec2 p=vec2(P.x-960.,540.-P.y)*.01;vec2 q=p+.55*sin(p.yx*vec2(.42,.36)+vec2(uT*.55,-uT*.42)+vec2(0.,1.7));
 vec3 o=gw(q,vec2(.88,.47),.74,.46,-uT*1.55+.6,.22)+gw(q,vec2(.99,-.16),1.32,.17,-uT*2.1+2.,.25)+gw(q,vec2(.62,.78),2.05,.060,-uT*2.6+.9,.3)+gw(q+.25*sin(q.yx*1.7),vec2(.93,.36),4.3,.016,-uT*3.4,.4);
 o*=uAmp;vec2 h=(P-vec2(${HN[0].toFixed(1)},${HN[1].toFixed(1)}))*.01;float r=length(h);
 float e=(r-uRing)/1.15;o.z+=uRingA*(exp(-e*e)-.45*exp(-(e+1.5)*(e+1.5)));o.xy+=normalize(h+1e-4)*uRingA*.35*e*exp(-e*e)*vec2(1.,-1.);
 float f=((P.x-uFold)*.01+p.y*.34)/1.25;o.z+=uFoldA*(exp(-f*f)-.35*exp(-(f+1.9)*(f+1.9)*.7));o.x+=uFoldA*.45*f*exp(-f*f);
 o.z-=uIn*(1.2-.02*dot(p,p));
 vec3 w=vec3(p+o.xy,o.z);
 if(uCurl.z>0.){float s=w.y-uCurl.x+uCurl.w*sin(w.x*.33+uT*.7)+uCurl.w*.45*sin(w.x*.81-uT*1.1);if(s<0.){float R=uCurl.y*(1.+.10*sin(w.x*.5+1.)),a=-s/R;float z0=w.z;if(a<PI2){w.y=w.y-s-R*sin(a);w.z=z0*cos(a)+R*(1.-cos(a));}else{w.y=w.y-s+(-s-PI2*R);w.z=-z0+2.*R;}}}
 return w;}
`.replace(/PI2/g,'3.14159265');
export function clothMesh(){
 const nx=256,ny=150,g=new T.PlaneGeometry(1,1,nx,ny);
 const u={...shared,...rim,...PAL,tMap:{value:mapTex},tType:{value:typeTex()},tLab:{value:labTex()},uT:{value:0},uAmp:{value:0},uRing:{value:0},uRingA:{value:0},uFold:{value:-999},uFoldA:{value:0},uIn:{value:0},uCurl:{value:new T.Vector4(-99,2,0,0)},
  uSk:{value:.3},uRedK:{value:1},uSpot:{value:new T.Vector4(960,540,1e5,1)},uLitR:{value:1e5},uDim:{value:.5},uS1:{value:0},uS2:{value:-9999},uGlint:{value:1},uBack:{value:1}};
 const VS=`varying vec2 vP;varying vec3 vW,vN,vTu,vTv;${CLOTH_DECL}
void main(){vP=vec2(mix(${X0}.,${X1}.,uv.x),mix(${Y1}.,${Y0}.,uv.y));vec3 w=cloth(vP),a=cloth(vP+vec2(3.,0.)),b=cloth(vP-vec2(0.,3.));vTu=normalize(a-w);vTv=normalize(b-w);vN=normalize(cross(vTu,vTv));vW=w;gl_Position=projectionMatrix*viewMatrix*vec4(w,1.);}`;
 const FS=`varying vec2 vP;varying vec3 vW,vN,vTu,vTv;${LIGHT_GLSL}
uniform sampler2D tMap,tType,tLab;uniform vec3 uGold,uAmber,uBlue,uRed,uNavy,uSkyB,uRimC,uRimD;uniform vec4 uSpot;uniform float uSk,uRedK,uLitR,uDim,uS1,uS2,uGlint,uT,uBack;
float h2(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
vec3 typ(vec2 P){return (P.x<0.||P.x>1000.||P.y<0.||P.y>1080.)?vec3(0.):texture2D(tType,P/vec2(1000.,1080.)).rgb;}
float lab(vec2 P){return (P.x<1420.||P.x>1920.||P.y<0.||P.y>1080.)?0.:texture2D(tLab,(P-vec2(1420.,0.))/vec2(500.,1080.)).r;}
float msk(vec2 P,float a,float b){vec3 t=typ(P);return max(max(t.r*(1.-b),t.g*a*(1.-b)),t.b*b)+lab(P);}
void main(){vec3 V=cameraPosition-vW;float dist=length(V);V/=dist;vec3 n=normalize(vN);bool bk=dot(n,V)<0.;if(bk)n=-n;vec3 Tu=normalize(vTu),Tv=normalize(vTv);
 vec2 P=vP,c=floor(P/vec2(${CW},${CH}));bool in_=c.x>=0.&&c.y>=0.&&c.x<${NX}.&&c.y<${NY}.;vec4 m=in_?texture2D(tMap,(c+.5)/vec2(${NX}.,${NY}.)):vec4(0.);
 float h=h2(c+.5),h3=h2(c.yx+17.),par=mod(c.x+c.y,2.);float rr=length((P-vec2(${HN[0].toFixed(1)},${HN[1].toFixed(1)}))*.01);
 // the picture changes stitch by stitch while a fold runs over it
 float a=step(h*1.1,(uS1-rr)*.9+0.),b=step(h*1.05,(uS2-(P.x*.01+(540.-P.y)*.01*.34))/1.1);
 float tx=msk(P,a,b),tr=msk(P+vec2(1.6,1.6),a,b),tl=msk(P-vec2(1.6,1.6),a,b);
 float gold=m.r;
 vec3 sea=mix(uBlue*.92,uNavy*1.9,par*.5);sea*=.93+.14*h2(vec2(c.x,3.))*.7+.14*h2(vec2(9.,c.y))*.3;
 vec3 alb=mix(sea,mix(uGold,uAmber,par*.45)*(.90+.2*h),gold);
 vec3 N=n;float jx=(h-.5),jy=(h3-.5);N=normalize(n+(Tu*jx+Tv*jy)*mix(.05,.30,max(gold,0.)));
 float tk=smoothstep(.35,.65,tx);if(tk>0.){float st=.5+.5*sin((P.x*.8+P.y*1.4)*1.15);alb=mix(alb,vec3(.93,.92,.90)*(.93+.07*st),tk);N=normalize(mix(N,normalize(n+(Tu*(tl-tr)*-.55+Tv*(tl-tr)*.55)+(Tu*.5+Tv*.35)*(st-.5)*.16),tk));}
 // shadow line where the thread sits on the cloth
 float ao=1.-.45*(1.-tk)*smoothstep(.0,.7,msk(P-vec2(2.6,2.6),a,b));
 float nl=dot(N,uL),nm=dot(n,uL);float sk=nm>0.?sh(uML,tL,vW+n*uB.x*3.5,.004):0.;float w=max((nl+.12)/1.12,0.);
 vec3 H=normalize(uL+V);float hu=dot(Tu,H),hv=dot(Tv,H);float su=sqrt(max(1.-hu*hu,0.)),sv=sqrt(max(1.-hv*hv,0.)),vis=smoothstep(0.,.35,nm)*sk;
 float fr=1.-max(dot(n,V),0.);
 float sp=mix(uSpot.w,1.,exp(-dot(P-uSpot.xy,P-uSpot.xy)/(uSpot.z*uSpot.z)));
 vec3 lit=(uKeyC*(uKey*w*w*(1.55-.55*w)*mix(.05,1.,sk))+uSkyC*(uSk*(.25+.75*max(n.z*.6+n.y*.4,0.))+uAmb))*sp;
 float lum=clamp(w*sk*1.25,0.,1.);
 vec3 col=pow(alb,vec3(1.+.45*(1.-lum)))*lit;
 // two sheens at right angles: the warp shines blue along the folds, the red weft only shows where the cloth turns away
 float cl=1.-max(gold,tk);
 col+=cl*sp*uKeyC*uKey*vis*(mix(uBlue,uSkyB,.75)*pow(sv,60.)*pow(max(dot(n,H),0.),24.)*.42);
 float edge=smoothstep(.045,.24,fr)*(.35+.65*smoothstep(.55,-.2,nm));col=mix(col,uRed*(.10+.62*max(sk*w,uSk*.55))*sp*uRedK,cl*edge*.62);
 float gl=pow(max(dot(N,H),0.),90.);
 col+=gold*(1.-tk)*sp*uKeyC*uKey*vis*(uGold*(pow(sv,30.)*.10+pow(su,30.)*.16)+vec3(1.,.80,.46)*gl*1.1*uGlint);
 col+=uRimC*max(dot(n,uRimD),0.)*pow(fr,2.)*(.15+alb)*cl;
 col*=ao;
 if(bk){vec3 bc=mix(uNavy*1.1,uRed*.42,.35+.3*par);if(gold>.5)bc=mix(uBlue*.35,uGold*.5,par);col=pow(bc,vec3(1.15))*lit*.8+uRed*pow(su,18.)*uKey*vis*.35+uBlue*pow(sv,18.)*uKey*vis*.3;
  float tr2=max(-nm,0.)*uBack;col+=(mix(uBlue*.9,uGold*.8,gold)+uRed*.12)*uKey*tr2*.55;}
 float dim=mix(uDim,1.,smoothstep(1.6,-.6,rr-uLitR));col*=dim;
 gl_FragColor=vec4(fogit(col,dist),1.);}`;
 const m=new T.ShaderMaterial({vertexShader:VS,fragmentShader:FS,side:T.DoubleSide,uniforms:u});m.userData.dm=new T.ShaderMaterial({vertexShader:VS,fragmentShader:'void main(){gl_FragColor=vec4(1.);}',side:T.DoubleSide,colorWrite:false,uniforms:u});
 const q=mesh(g,m);q.u=u;return q}
