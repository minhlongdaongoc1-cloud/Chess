// Scenes C3 + C4 opening: the 750 x 400 cloth as one sheet of blue silk with the map in gold thread and the type embroidered into it.
// In C4 the sheet is pulled up a curved rail that leans over the camera; its lower end frays into the gold threads of the rosette.
import {T,shared,LIGHT_GLSL,mesh,text,serif} from './engine.js';
import {NX,NY,CW,CH,HN,LABELS} from './c_map.js';
import {mapTex,PAL} from './c_weave.js';
export const TY={x:106,numY:884,numCap:206,numWd:.08,kh:642,ng:980,sz:64};
// embroidery masks, 2x resolution. left block x 0..1000: R number, G words around it, B QUOC DAN. right block x 1420..1920: labels
const cv=(w,h,f)=>{const c=document.createElement('canvas');c.width=w;c.height=h;const g=c.getContext('2d');g.fillStyle='#000';g.fillRect(0,0,w,h);g.globalCompositeOperation='lighter';f(g);const t=new T.CanvasTexture(c);t.colorSpace=T.NoColorSpace;t.generateMipmaps=true;t.minFilter=T.LinearMipmapLinearFilter;t.magFilter=T.LinearFilter;t.flipY=false;return t};
export const typeTex=()=>cv(2000,2160,g=>{g.scale(2,2);text(g,'300.000',TY.x,TY.numY,TY.numCap,{fill:'#f00',wd:TY.numWd,wg:1});
 serif(g,'khoảng',TY.x+4,TY.kh,TY.sz,'#0f0',{w:460});serif(g,'người học đã tốt nghiệp',TY.x+4,TY.ng,TY.sz,'#0f0',{w:460});
 text(g,'QUỐC',128,504,288,{fill:'#00f',wd:.15,wg:1});text(g,'DÂN',128,946,288,{fill:'#00f',wd:.415,wg:1})});
export const labTex=()=>cv(1000,2160,g=>{g.scale(2,2);g.translate(-1420,0);for(const l of LABELS)serif(g,l.t,l.x,l.y,l.sz,'#f00',{w:520,al:'center'})});
export const X0=-320,X1=2240,Y0=-1600,Y1=2000; // the sheet reaches far beyond the frame; its last 500 px fray
export const RAIL=`uniform vec4 uBend; // height at which the sheet leaves the wall, radius, angle, slant along x
vec3 rail(vec3 w){float s0=uBend.x+uBend.w*w.x,d=w.y-s0;if(d<=0.||uBend.z<=0.)return w;float R=uBend.y,a=min(d/R,uBend.z),e=max(d-R*uBend.z,0.),ca=cos(a),sa=sin(a);return vec3(w.x,s0+R*sa+e*ca-sa*w.z,R*(1.-ca)+e*sa+ca*w.z);}
`;
export const CLOTH_DECL=`${RAIL}uniform float uCalm,uT,uAmp,uRing,uRingA,uFold,uFoldA,uIn,uPull;
float fp(float th,float s){return exp(s*(sin(th)-1.));} // fold profile: rounded crest, wide calm valley
// P in frame pixels (y down) -> world (1 unit = 100 px)
vec3 cloth(vec2 P){vec2 p=vec2(P.x-960.,540.-P.y)*.01,q=p+vec2(1.25*sin(p.y*.31+uT*.5)+.4*sin(p.y*.77-uT*.9+1.),.8*sin(p.x*.27-uT*.45+1.7));
 float a1=.80*dot(q,vec2(.94,.34))-uT*1.35+.2,f1=fp(a1,1.5),f2=fp(1.46*dot(q,vec2(.985,-.17))-uT*1.9+2.1,1.2);
 float z=uAmp*mix(1.,uCalm,smoothstep(1330.,1640.,P.x))*(1.05*(f1-.35)+.34*(f2-.4)+(.045+.13*max(uAmp-1.15,0.))*sin(3.3*dot(q,vec2(.90,.43))-uT*2.6)*(.3+f1));vec2 o=vec2(0.);
 if(uRingA>.004){vec2 h=(P-vec2(${HN[0].toFixed(1)},${HN[1].toFixed(1)}))*.01;float r=length(h),e=(r-uRing)/1.15;z+=uRingA*(exp(-e*e)-.45*exp(-(e+1.5)*(e+1.5)));o+=normalize(h+1e-4)*uRingA*.35*e*exp(-e*e)*vec2(1.,-1.);}
 if(uFoldA>0.){float f=((P.x-uFold)*.01+p.y*.34)/1.25;z+=uFoldA*(exp(-f*f)-.35*exp(-(f+1.9)*(f+1.9)*.7));o.x+=uFoldA*.45*f*exp(-f*f);}
 z-=uIn*1.2*exp(-dot(p,p)*.010);return rail(vec3(p+o,z)+vec3(0.,uPull,0.));}
`;
export function clothMesh(){
 const g=new T.PlaneGeometry(1,1,150,180),v1=x=>({value:x});
 const u={...shared,...PAL,tMap:{value:mapTex},tType:{value:typeTex()},tLab:{value:labTex()},uCalm:v1(1),uT:v1(0),uAmp:v1(0),uRing:v1(0),uRingA:v1(0),uFold:v1(-999),uFoldA:v1(0),uIn:v1(0),uPull:v1(0),uBend:{value:new T.Vector4(99,5,0,0)},
  uCell:v1(1),uKy:v1(1.35),uSpot:{value:new T.Vector4(960,540,1e5,1)},uLitR:v1(1e5),uDim:v1(.5),uS1:v1(0),uS2:v1(-9999),uGlint:v1(1)};
 const VS=`varying vec2 vP;varying vec3 vW,vN,vTu,vTv;${CLOTH_DECL}
void main(){vP=vec2(mix(${X0}.,${X1}.,uv.x),mix(${Y1}.,${Y0}.,uv.y));vec3 w=cloth(vP),a=cloth(vP+vec2(3.,0.)),b=cloth(vP-vec2(0.,3.));vTu=normalize(a-w);vTv=normalize(b-w);vN=normalize(cross(vTu,vTv));vW=w;gl_Position=projectionMatrix*viewMatrix*vec4(w,1.);}`;
 const FS=`varying vec2 vP;varying vec3 vW,vN,vTu,vTv;${LIGHT_GLSL}
uniform sampler2D tMap,tType,tLab;uniform vec3 uGold,uAmber,uBlue,uNavy,uSkyB;uniform vec4 uSpot;uniform float uCell,uKy,uLitR,uDim,uS1,uS2,uGlint;
float h2(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
float msk(vec2 P,float a,float b){if(P.y<0.||P.y>1080.)return 0.;if(P.x>0.&&P.x<1000.){vec3 t=texture2D(tType,P/vec2(1000.,1080.)).rgb;return max(max(t.r*(1.-b),t.g*a*(1.-b)),t.b*b);}
 return P.x>1420.&&P.x<1920.?texture2D(tLab,(P-vec2(1420.,0.))/vec2(500.,1080.)).r:0.;}
void main(){vec3 V=cameraPosition-vW;float dist=length(V);V/=dist;vec3 n=normalize(vN);bool bk=dot(n,V)<0.;if(bk)n=-n;vec3 Tu=normalize(vTu),Tv=normalize(vTv);
 vec2 P=vP,c=floor(P/vec2(${CW},${CH}));bool in_=c.x>=0.&&c.y>=0.&&c.x<${NX}.&&c.y<${NY}.;float gold=in_?texture2D(tMap,(c+.5)/vec2(${NX}.,${NY}.)).r:0.;
 // the lower end frays: thread after thread turns to gold, the weft stops, the threads part
 float fy=smoothstep(1420.,1900.,P.y),fx=0.;if(fy>0.){float id=floor(P.x/8.),hh=h2(vec2(id,5.));fx=abs(fract(P.x/8.)-.5)*2.;if(fx>mix(1.05,.52,smoothstep(.35,.8,fy))||P.y>1830.+165.*hh)discard;gold=max(gold,smoothstep(hh-.10,hh+.10,fy*1.2-.10));}
 float h=h2(c+.5),h3=h2(c.yx+17.),par=mod(c.x+c.y,2.);float rr=length((P-vec2(${HN[0].toFixed(1)},${HN[1].toFixed(1)}))*.01);
 // the type changes stitch by stitch while a fold runs over it
 float a=step(h*1.1,(uS1-rr)*.9),b=step(h*1.05,(uS2-(P.x*.01+(540.-P.y)*.01*.34))/1.1),tx=0.,tr=0.,tl=0.,sd=0.;
 if(P.y<1090.&&P.x>-10.&&(P.x<1010.||P.x>1410.)){tx=msk(P,a,b);tr=msk(P+1.6,a,b);tl=msk(P-1.6,a,b);sd=msk(P-3.2,a,b);}
 float tk=smoothstep(.35,.65,tx);
 float nl=dot(n,uL),d=max((nl+.15)/1.15,0.);vec3 H=normalize(uL+V);float nh=max(dot(n,H),0.);
 // blue silk: navy valleys, clear blue faces, one bright line of light along every fold
 vec3 blue=uBlue*(.97+(.10*(par-.5)+.10*(h-.5))*uCell);
 vec3 col=mix(uNavy*.42,blue*1.22,smoothstep(.10,.74,d));col+=(uSkyB*.40-uBlue*.10)*pow(nh,11.)+vec3(.50,.74,1.)*.50*pow(nh,70.);
 // light through the cloth where it leans over us
 float thr=max(-nl,0.);col+=(mix(uBlue,uSkyB,.30)*1.25)*thr*mix(.87,.75+.25*par,uCell);
 if(gold>0.){vec3 N=normalize(n+(Tu*(h-.5)+Tv*(h3-.5))*.30);float dg=max((dot(N,uL)+.12)/1.12,0.),lum=clamp(dg*1.25,0.,1.);vec3 ag=mix(uGold,uAmber,par*.45)*(.90+.2*h);
  float hu=dot(Tu,H),hv=dot(Tv,H),vis=smoothstep(0.,.35,nl);vec3 cg=pow(ag,vec3(1.+.32*(1.-lum)))*(uKy*dg*dg*(1.55-.55*dg)+.19);
  cg+=uKy*vis*(uGold*(pow(max(1.-hv*hv,0.),15.)*.10+pow(max(1.-hu*hu,0.),15.)*.16)+vec3(1.,.80,.46)*pow(max(dot(N,H),0.),90.)*1.1*uGlint)+uGold*thr*1.15;
  if(fy>0.)cg*=1.-.55*fx*fx;col=mix(col,cg,gold);}
 vec3 ty=vec3(0.);if(tk>0.){float st=.5+.5*sin((P.x*.8+P.y*1.4)*1.15),e=(tl-tr);vec3 N=normalize(n+(Tu-Tv)*e*-.45+(Tu*.5+Tv*.35)*(st-.5)*.14);float dt=max((dot(N,uL)+.15)/1.15,0.);
  ty=vec3(1.,.99,.97)*(.68+.52*dt)*(.97+.05*st)+uSkyB*thr*.35;}
 col*=1.-.50*(1.-tk)*smoothstep(0.,.7,sd);                                     // the embroidery sits on the cloth
 col*=mix(uSpot.w,1.,exp(-dot(P-uSpot.xy,P-uSpot.xy)/(uSpot.z*uSpot.z)));float dm=mix(uDim,1.,smoothstep(1.6,-.6,rr-uLitR));col=mix(col*dm,ty*mix(.93,1.,dm),tk);
 if(bk)col*=.6;
 gl_FragColor=vec4(fogit(col,dist),1.);}`;
 const q=mesh(g,new T.ShaderMaterial({vertexShader:VS,fragmentShader:FS,side:T.DoubleSide,uniforms:u}));q.userData.noShadow=true;q.u=u;return q}
