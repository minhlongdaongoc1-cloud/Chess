// Module C, scenes C1 + C2: one full-screen shader that evaluates a plain weave of real three-ply silk yarn at any scale,
// from one crossing (450 px per thread) to 750 x 400 crossings (2.4 px per thread). Lens blur = per sub-frame parallax shift.
import {T,C,lin,mixc,shared,mesh} from './engine.js';
import {NX,NY,CW,CH,HI,HJ,LAND} from './c_map.js';
export const YARN=`
float h1(float p){p=fract(p*.1031);p*=p+33.33;p*=p+p;return fract(p);}
float h2(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
float vn2(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y);}
uniform vec3 uRimC,uRimD;uniform float uSpec;
// silk: n surface normal, D filament direction, V to camera, sk key shadow 0..1, oc occlusion 0..1, tone filament variation
vec3 silk(vec3 n,vec3 D,vec3 V,vec3 alb,float sk,float oc,float tone){
 float nl=dot(n,uL),w=max((nl+.22)/1.22,0.);w*=w*(1.6-.6*w);vec3 H=normalize(uL+V);float dh=dot(D,H),s=sqrt(max(1.-dh*dh,0.));
 float s1=pow(s,120.),s2=pow(s,16.),vis=smoothstep(-.05,.45,nl)*sk;
 float l=uKey*w*mix(.10,1.,sk)*oc;float lum=clamp(l/uKey*1.25,0.,1.);
 vec3 a=pow(alb*(1.+tone*.5),vec3(1.+.42*(1.-lum)));           // light trapped between filaments: shadows get richer, not greyer
 vec3 c=a*(uKeyC*l+uSkyC*(uSky*(.3+.7*max(n.z*.55+n.y*.45,0.))*oc+uAmb));
 c+=uKeyC*uKey*vis*uSpec*oc*(s1*(.05+.40*alb)*(1.+tone*2.)+s2*alb*.20);
 float r=pow(1.-max(dot(n,V),0.),2.4);c+=uRimC*max(dot(n,uRimD),0.)*r*(.2+alb)*oc;
 return c;}
`;
const mapCv=(()=>{const c=document.createElement('canvas');c.width=NX;c.height=NY;const g=c.getContext('2d'),im=g.createImageData(NX,NY);
 for(let i=0;i<NX*NY;i++){im.data[i*4]=LAND[i]?255:0;im.data[i*4+1]=LAND[i]==2?255:0;im.data[i*4+3]=255}g.putImageData(im,0,0);return c})();
export const mapTex=new T.CanvasTexture(mapCv);mapTex.colorSpace=T.NoColorSpace;mapTex.generateMipmaps=false;mapTex.minFilter=mapTex.magFilter=T.NearestFilter;mapTex.flipY=false;
export const rim={uRimC:{value:new T.Color(0,0,0)},uRimD:{value:new T.Vector3(.86,-.12,-.35).normalize()},uSpec:{value:1}};
export const PAL={uGold:{value:lin(C.gold)},uAmber:{value:mixc(C.gold,C.red,.30)},uBlue:{value:lin(C.blue)},uRed:{value:lin(C.red)},uNavy:{value:lin(C.navy)},uSkyB:{value:lin(C.sky)}};
export const FLAT={value:.62}; // mean reflectance of the woven surface: used when a crossing gets smaller than a few pixels
export function weaveQuad(){
 const v2=(x=0,y=0)=>({value:new T.Vector2(x,y)}),v4=(...a)=>({value:new T.Vector4(...a)});
 const u={...shared,...rim,...PAL,uFlat:FLAT,tMap:{value:mapTex},uRes:{value:1},uJ:v2(),
  uD_:{value:450},        // px per thread diameter
  uP:{value:2.78},        // thread spacing in diameters
  uHs:v2(960,540),        // where the home crossing sits on screen (px, y down)
  uFront:{value:0},       // radius of the gold front, in cells
  uLit:v4(1,1e5,0,0),     // exposure, light radius px, ring radius px, ring gain
  uSolo:{value:0},        // 1 = only the two home threads exist
  uTri:{value:1},uGW:{value:1},     // tri-colour home warp, golden home weft (fade out when small)
  uFuzz:{value:0},uTw:{value:3.1},uCr:{value:.5},
  uLens:v4(0,0,0,0),      // lens sample (px per diameter of defocus) x,y ; focus height ; tilt (defocus per diameter along y)
  uTip:v4(1e4,0,0,1),     // golden thread: tip x (diameters), extra height, material shift, magnification
  uRate:v4(0,0,0,0),    // change per sub-frame: ln(scale), screen shift x, y ; lens on/off
  uVib:v2(),              // home warp: sideways offset (diameters), press at the crossing
  uGlow:v4(0,0,0,0)};     // contact light: strength, radius (diameters), pulse position along the threads, pulse strength
 const m=new T.ShaderMaterial({uniforms:u,depthTest:false,depthWrite:false,vertexShader:'void main(){gl_Position=vec4(position.xy,0.,1.);}',fragmentShader:`
uniform float uSky,uKey,uAmb;uniform vec3 uBg,uKeyC,uSkyC,uL,uD;
uniform sampler2D tMap;uniform vec2 uJ,uHs,uVib;uniform float uRes,uD_,uP,uFront,uSolo,uTri,uGW,uTw,uCr,uFlat,uFuzz;uniform vec4 uLit,uLens,uTip,uGlow,uRate;uniform vec3 uGold,uAmber,uBlue,uRed,uNavy;
${YARN}
const float AS=${(CH/CW).toFixed(6)},PC=.46,PR=.54,PI=3.14159265;const vec2 HOME=vec2(${HI}.,${HJ}.);
// distance rank of crossing c from home: ragged, and running ahead along single threads like dye wicking through a cloth
float rank(vec2 c){float r=length(c*vec2(1.,AS));vec2 k=c+HOME;return r*(1.+.30*(h1(k.x+7.)+h1(k.y+91.)-1.)+.30*(h2(k)-.5));}
// same metric for a point lying between two crossings: c.x or c.y is fractional
float creep(vec2 c,float th,float tone){float r=length(c*vec2(1.,AS));return r*(1.+.34*(h1(th+7.)-.5)+.26*(vn2(vec2(th*3.1,(abs(c.x-floor(c.x+.5))>abs(c.y-floor(c.y+.5))?c.x:c.y)*.9))-.5))+tone*.10;}
vec4 cell(vec2 c){vec2 k=c+HOME;if(k.x<0.||k.y<0.||k.x>=${NX}.||k.y>=${NY}.)return vec4(0.);return texture2D(tMap,(k+.5)/vec2(${NX}.,${NY}.));}
// 3-ply section, radius 1: x across, ph twist, tp = per-ply taper (1 = full) -> (height, local normal, ply id, ply angle)
// result.w = packed: we also return sin,cos of the ply angle through globals
float gS,gC;
// free end of the golden thread: the plies stay twisted together and taper to one rounded end
vec3 TIP(float q){return pow(clamp(vec3(q-.02,q-.14,q-.08)/1.5,0.,1.),vec3(.56));}
float TSP(float q){return mix(.42,1.,smoothstep(0.,1.5,q));}
vec3 tre(float x,float ph,vec3 tp,float sp){vec3 o=vec3(-9.,0.,0.);float s=sin(ph),c=cos(ph);for(int k=0;k<3;k++){float r=PR*(k==0?tp.x:k==1?tp.y:tp.z);float d=(x-PC*sp*s)/max(r,.001);if(r>.01&&abs(d)<1.){float h=PC*sp*c+r*sqrt(1.-d*d);if(h>o.x){o=vec3(h,d,float(k));gS=s;gC=c;}}float s2=-.5*s+.8660254*c;c=-.5*c-.8660254*s;s=s2;}return o;}
// outline of the same section on one side (sg = +-1)
float sil(float ph,vec3 tp,float sp,float sg){float s=sin(ph)*sg,c=cos(ph)*sg,o=-9.;for(int k=0;k<3;k++){float r=PR*(k==0?tp.x:k==1?tp.y:tp.z);if(r>.01)o=max(o,PC*sp*s+r);float s2=-.5*s+.8660254*c;c=-.5*c-.8660254*s;s=s2;}return o;}
float cs(float x){x=abs(fract(x*.5)*2.-1.)*2.-1.;return x*(1.5-.5*x*x);} // cos(PI x)
float weftZ(float x,float j){return uCr*cs(x/uP+j);}
float warpZ(float y,float i){return -uCr*cs(y/(uP*AS)+i);}
bool lone(float i,float j){return uSolo>.5&&(abs(i)>.5||abs(j)>.5);}
float hs2(vec2 X){float i=floor(X.x/uP+.5),j=floor(X.y/(uP*AS)+.5);float dx=X.x-i*uP,dy=X.y-j*uP*AS;float a=-9.,b=-9.;
 if(abs(dx)<.5&&!(uSolo>.5&&abs(i)>.5))a=warpZ(X.y,i)+sqrt(.25-dx*dx);if(abs(j)<.5){float tq=uTip.x-X.x,r=.48*pow(clamp((tq-.05)/1.5,0.,1.),.56);if(abs(dy)<r)b=weftZ(X.x,j)+uTip.y+sqrt(r*r-dy*dy);}else if(abs(dy)<.5&&uSolo<.5)b=weftZ(X.x,j)+sqrt(.25-dy*dy);return max(a,b);}
// stray silk filaments lifting off a thread: d = distance outside its real outline (radii), a along in diameters. returns coverage
float hairs(float d,float a,float seed,float px){float o=0.;if(d<-.10||d>.36)return 0.;float L=.15,c0=floor(a/L);for(int k=-2;k<=2;k++){float id=c0+float(k)+seed;float a0=(c0+float(k)+h1(id*1.7+3.))*L,l=.11+.27*h1(id*2.3+11.),hh=.05+.30*pow(h1(id*3.1+5.),4.);float t=(a-a0)/l;if(abs(t)>1.)continue;t+=.45*(1.-t*t)*(h1(id+.7)-.5)*2.;float e=-.05+hh*(1.-t*t);float sl=hh*abs(t)/l;float w=abs(d-e)*px*.5/sqrt(1.+sl*sl);o=max(o,smoothstep(1.15,.25,w)*(.25+.75*h1(id*5.3)));}return o;}
// one look at the weave at X (diameters, y down). out: height, warp?, section, across
struct Hit{float h;bool W;vec3 S;vec2 A;float d;float i;float j;};
Hit look(vec2 X,vec2 Xg){float px=uD_;float fd=smoothstep(5.,16.,px);Hit H;H.h=-9.;H.A=vec2(0.,1.);
 float ps=uP,pt=uP*AS;
 float i=floor(X.x/ps+.5),j=floor(X.y/pt+.5);bool G=abs(floor(Xg.y/pt+.5))<.5;if(G)j=0.;vec2 Y=G?Xg:X;
 float cx=i*ps+(abs(i)<.5?uVib.x:0.);
 float pr=uVib.y*exp(-dot(X,X)*1.6);float wd=1.+pr*.5;
 float dx=(X.x-cx)*2./wd,dy=(Y.y-j*pt)*2.;if(j==0.)dy/=wd;
 if(uSolo>.5){if(abs(i)>.5)dx=9.;if(abs(j)>.5)dy=9.;}
 float zw=warpZ(X.y,i),zf=weftZ(Y.x,j)+(G?uTip.y:0.);float tw=2.*PI/uTw;
 float cw=abs(dx)<1.?zw+.5*sqrt(1.-dx*dx):-9.,cf=abs(dy)<1.?zf+.5*sqrt(1.-dy*dy):-9.;
 vec3 tp=vec3(1.);float sp=1.;bool open=false;if(G){float q=uTip.x-Y.x;if(q<0.)cf=-9.;tp=TIP(q);sp=TSP(q);if(q>=0.&&q<2.&&abs(dy)<1.6)cf=max(cf,zf+.1);open=q<2.;}
 H.i=i;H.j=j;
 if(fd<=0.){if(open)cf=min(cf,-9.);H.W=cw>cf;H.h=max(cw,cf);H.d=H.W?dx:dy;H.S=vec3(-9.,0.,0.);return H;}
 vec3 A=vec3(-9.),B=A;vec2 aa,ab;float hw=-9.,hf=-9.;
 if(cw>-5.&&(open||cw>cf-.55||abs(dy)>.78)){A=tre(dx,tw*X.y+h1(i+50.)*6.28*step(.5,abs(i))+.35,vec3(1.),1.);aa=vec2(gS,gC);hw=A.x>-5.?zw+.5*mix(sqrt(1.-dx*dx),A.x,fd):(fd<.5?cw:-9.);}
 if(cf>-5.&&(cf>cw-.55||abs(dx)>.78)){B=tre(dy,tw*(Y.x-uTip.z*(G?1.:0.))+h1(j+150.)*6.28*step(.5,abs(j)),tp,sp);ab=vec2(gS,gC);hf=B.x>-5.?zf+.5*mix(sqrt(max(1.-dy*dy,0.)),B.x,fd):(fd<.5&&!G?cf:-9.);}
 H.W=hw>hf;H.h=max(hw,hf);H.S=H.W?A:B;H.A=H.W?aa:ab;H.d=H.W?dx:dy;return H;}
void main(){vec2 s=vec2(gl_FragCoord.x,uRes*1080.-gl_FragCoord.y)/uRes+uJ;
 float ign=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))));float xi=fract(ign+uJ.y*7.31+.5)-.5; // every pixel samples its own instant and lens point
 vec2 r0=s-uHs-uRate.yz*xi,X=r0/(uD_*exp(uRate.x*xi));float la=6.2831853*ign;vec2 LX=mat2(cos(la),sin(la),-sin(la),cos(la))*uLens.xy; // world position in thread diameters
 float px=uD_,fd=smoothstep(5.,16.,px);
 if(uSolo>.5&&abs(X.x-uVib.x)>.86&&abs(X.y)*(1./uTip.w)>.80+abs(LX.y)*uTip.y){gl_FragColor=vec4(uBg+vec3(1.,.34,.10)*uGlow.x*.012*exp(-dot(X,X)/(uGlow.y*uGlow.y*4.+.001)),1.);return;}
 // golden thread hangs in front of the focal plane: magnified and shifted by the lens sample
 float zg=uTip.y;vec2 Xg=(X-LX*(zg+.42*max(abs(X.x)-.9,0.)))/uTip.w;
 vec2 X1=X;Hit H;
 if(uLens.x!=0.||uLens.y!=0.){X1=X-LX*uLens.w*X.y;H=look(X1,Xg);float hh=H.h>-5.?H.h-uLens.z:-1.4;if(!(H.j==0.&&!H.W))X1=X1-LX*hh;H=look(X1,Xg);}else H=look(X,X);
 vec3 col=uBg;
 if(H.h>-5.){bool W=H.W;float i=H.i,j=H.j;vec2 Y=(!W&&j==0.)?Xg:X1;vec3 S=H.S;float d=clamp(H.d,-1.,1.),al=W?Y.y:Y.x-uTip.z*(j==0.?1.:0.),tw=2.*PI/uTw;
  float ps=uP,pt=uP*AS;
  float sl=W?uCr*PI/pt*cs(Y.y/pt+i-.5):-uCr*PI/ps*cs(Y.x/ps+j-.5);
  vec3 ax=W?normalize(vec3(0.,-1.,-sl)):normalize(vec3(1.,0.,sl)),ac=W?vec3(1.,0.,0.):vec3(0.,-1.,0.),up=cross(ac,ax);if(up.z<0.)up=-up;
  vec3 n0=vec3(d,0.,sqrt(max(1.-d*d,0.))),n=n0,D=vec3(0.,1.,0.);float oc=1.,tone=0.;
  if(S.x>-5.&&fd>0.){float ll=S.y;vec3 T1=normalize(vec3(PC*H.A.y*tw*.5,1.,-PC*H.A.x*tw*.5));if(W)T1.x=-T1.x;vec3 m=vec3(ll,0.,sqrt(max(1.-ll*ll,0.)));
   float be=asin(clamp(ll,-1.,1.));float f1=smoothstep(22.,70.,px),f2=smoothstep(80.,260.,px);float ta=0.;
   if(f1>0.){vec2 q=vec2(be+S.z*9.+(W?i:j)*13.,al);float n1=vn2(vec2(q.x*8.+q.y*2.2,q.y*1.3))-.5;ta=n1*f1;tone=n1*f1*.7;
    if(f2>0.){float n2=vn2(vec2(q.x*29.+q.y*6.+5.,q.y*2.9))-.5,n3=vn2(vec2(q.x*71.+q.y*11.,q.y*5.3+3.))-.5;ta+=(n2*.8+n3*.75)*f2;tone+=(n2*.75+n3*.95)*f2;}}
   m=normalize(m-T1*dot(m,T1));m=normalize(m+vec3(ta*.62,0.,0.));n=normalize(mix(n0,m,fd));
   oc=mix(1.,.06+.94*smoothstep(.50,.94,length(vec2(d,S.x))),fd);D=normalize(mix(vec3(0.,1.,0.),T1,.55)+vec3(ta*.18,0.,0.));}
  vec3 nW=normalize(ac*n.x+ax*n.y+up*n.z),DW=normalize(ac*D.x+ax*D.y+up*D.z);
  vec4 t=cell(vec2(i,j));float far=smoothstep(60.,24.,px),rk=mix(W?creep(vec2(i,Y.y/pt),i,tone):creep(vec2(Y.x/ps,j),j+400.,tone),rank(vec2(i,j)),far),g=t.r*max(smoothstep(-.035,.035,uFront-rk),t.g*step(24.,uFront)),v=.84+.32*h1((W?i:j+300.)+11.);
  vec3 alb;float home=0.;
  if(W){alb=uBlue*v;if(abs(i)<.5){vec3 t3=S.z<.5?uBlue*1.25:S.z<1.5?uRed:uGold;alb=mix(alb,mix((uBlue+uRed+uGold)/3.,t3,fd),uTri);home=uTri;}alb=mix(alb,uAmber*v,g*(1.-home));}
  else{alb=mix(uNavy*1.6+uBlue*.12,uRed*.80,smoothstep(9.,60.,px))*v;if(abs(j)<.5){alb=mix(alb,uGold,uGW);}alb=mix(alb,uGold*(.92+.16*(v-.84)/.32),g);}
  float sk=1.;vec2 dir=vec2(uL.x,-uL.y)/max(uL.z,.05);if(px>3.){float st=.14;st*=.8+.4*ign;for(int k=0;k<4;k++){if(hs2(Y+dir*st)>H.h+.02+st){sk=0.;break;}st*=1.85;}}
  float dp=clamp((H.h+uCr+.1)/(2.*uCr+.4),0.,1.);oc*=mix(.25,1.,smoothstep(0.,.8,dp));
  // the golden thread shades the one it covers
  col=silk(nW,DW,vec3(0.,0.,1.),alb,sk,oc,tone);
  float fl=smoothstep(1.2,8.,px);col=mix(alb*(uKeyC*uKey*.62+uSkyC*uSky*.5)*uFlat*(W?1.04:.96),col,fl);
  // fresh gold still glows
  col+=alb*g*.10*oc;float fr=g*exp(-max(uFront-rk,0.)/(.16*uFront+.10))*smoothstep(.1,.5,uFront);col=col*(1.+fr*1.5)+alb*fr*.22;
  // contact light: it leaks out from under the golden thread and shines through it; the pulse runs away along both threads
  if(uGlow.x>0.||uGlow.w>0.){bool hm=W?abs(i)<.5:abs(j)<.5;if(hm){vec3 warm=vec3(1.,.55,.16);float q=W?abs(Y.y):abs(Y.x);
    float k=W?exp(-max(q-.40,0.)/(uGlow.y*.55))*(.55+.45*smoothstep(.62,.0,abs(d))):exp(-q*q/(uGlow.y*uGlow.y*1.7));
    col+=(W?warm*(alb*.95+.022):vec3(1.,.44,.06))*uGlow.x*k*(1.+tone*1.4)*mix(.25,1.,oc);
    float pu=uGlow.w*exp(-pow((q-uGlow.z)/.60,2.));col=col*(1.+pu*.8)+alb*pu*.42*(1.+tone*1.5)*mix(.3,1.,oc);}}
 }else if(uGlow.x>0.){float rr=length(X);col+=vec3(1.,.34,.10)*uGlow.x*.012*exp(-rr*rr/(uGlow.y*uGlow.y*4.));}
 if(uFuzz>0.){float ptw=2.*PI/uTw;vec2 X2=X-LX*(uLens.w*X.y-.45);float dw=(X2.x-uVib.x)*2.,sg=dw<0.?-1.:1.;
   if(abs(dw)<1.4&&abs(dw)>.7&&!(H.h>-5.&&!H.W&&H.j==0.)){float ph=ptw*X2.y+.35,ha=hairs(abs(dw)-sil(ph,vec3(1.),1.,sg),X2.y,dw<0.?0.:57.,px);
    if(ha>0.){float a3=mod((sg*1.5708-ph)/2.0943951+.5,3.);vec3 hc=a3<1.?uBlue*1.4:a3<2.?uRed:uGold;col=mix(col,(hc*.85+.05)*(dw<0.?1.05:.34)*uKey+uRimC*(dw<0.?0.:.22),ha*.6*uFuzz);}}
   float dg=Xg.y*2.,q=uTip.x-Xg.x;sg=dg<0.?-1.:1.;if(q>0.&&abs(dg)<1.6&&abs(dg)>.3){vec3 tp=TIP(q);float sp=TSP(q);
    float hb=hairs(abs(dg)-sil(ptw*(Xg.x-uTip.z),tp,sp,sg),Xg.x-uTip.z,dg<0.?300.:371.,px*uTip.w);if(hb>0.)col=mix(col,(uGold*.9+.07)*(dg<0.?1.20:.42)*uKey,hb*.62*uFuzz/(1.+zg*zg*3.));}}
 float R=length(r0),e=uLit.x*exp(-R*R/(uLit.y*uLit.y));e*=1.+uLit.w*exp(-pow((R-uLit.z)/(50.+uLit.z*.16),2.));
 gl_FragColor=vec4((H.h>-5.||uFuzz>0.)?mix(col,col*e,H.h>-5.?1.:0.):col,1.);}`});
 const q=mesh(new T.PlaneGeometry(2,2),m);q.userData.noShadow=true;q.u=u;return q}
