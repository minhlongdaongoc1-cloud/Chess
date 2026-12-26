// B2: the atrium of Tòa nhà Thế kỷ as a giant spool of thread. Everything is a solid of revolution given in cylindrical
// coordinates (angle 0..1, radius, height) and "wound on" by sweeping its angle, so floors arrive like turns of thread.
import {T,C,lin,custom,mesh,serif,paintTex,SRGB_GLSL} from './engine.js';
const {sin,cos,PI}=Math;
// parts: 0 white parapet · 1 red rail · 2 floor · 3 underside · 4 back wall · 5 post · 6 blue annulus (wound thread) · 7 label · 8 white rim · 9 ramp, red band · 10 ramp floor · 12 hoop, white · 13 outer shell, deep blue
export const H=2.3,RO=9.5,NF=42,RD=2.74;               // floor height, atrium radius, number of floors, radius of the label
const add=(o,list,sg)=>{for(const s of list){const m=s.p.length;for(let k=0;k<m-1;k++){const base=o.pos.length/3,[a,c]=[s.p[k],s.p[k+1]];let na,nc;if(s.n){na=s.n[k];nc=s.n[k+1]}else{const dr=c[0]-a[0],dy=c[1]-a[1],l=Math.hypot(dr,dy)||1,f=s.flip||1;na=nc=[dy/l*f,-dr/l*f]}
   for(let i=0;i<=sg;i++)for(const[q,n]of[[a,na],[c,nc]]){o.pos.push(i/sg,q[0],q[1]);o.nor.push(0,n[0],n[1]);o.uv.push(s.part,0)}
   for(let i=0;i<sg;i++){const b=base+i*2;o.idx.push(b,b+1,b+2,b+1,b+3,b+2)}}}return o};
const nu=()=>({pos:[],nor:[],uv:[],idx:[]});
const posts=(o,n,r,y0,y1,wd,part)=>{for(let i=0;i<n;i++){const t=(i+.5)/n,d=wd/(4*PI*r),b=o.pos.length/3;for(const s of[-1,1])for(const y of[y0,y1]){o.pos.push(t+s*d,r,y);o.nor.push(0,-1,0);o.uv.push(part,0)}o.idx.push(b,b+1,b+2,b+1,b+3,b+2)}return o};
const tube=(r,y,a,part,k)=>{const p=[],n=[];for(let i=0;i<=k;i++){const t=i/k*2*PI+.6;p.push([r+a*cos(t),y+a*sin(t)]);n.push([cos(t),sin(t)])}return{p,n,part}};
const geo=o=>{const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(o.pos,3));g.setAttribute('normal',new T.Float32BufferAttribute(o.nor,3));g.setAttribute('uv',new T.Float32BufferAttribute(o.uv,2));g.setIndex(o.idx);return g};
export function atrium(){
 const label=paintTex(1024,1024,g=>{g.fillStyle='#FBF9F4';g.fillRect(0,0,1024,1024);g.translate(512,512);
  g.strokeStyle=C.red;g.lineWidth=9;g.beginPath();g.arc(0,0,480,0,7);g.stroke();g.lineWidth=2.5;g.beginPath();g.arc(0,0,460,0,7);g.stroke();
  serif(g,'Tòa nhà Thế kỷ',0,6,130,C.navy,{al:'center',w:560,ls:-.01});serif(g,'207 Giải Phóng, Hà Nội',0,116,80,C.navy,{al:'center',w:480})},{mip:true});
 const n=NF+4,arr=()=>({value:new Float32Array(n)});
 const u={kSw:{value:new Float32Array(n).fill(1)},kA0:arr(),kY:arr(),kHot:arr(),kOff:{value:0},kLab:{value:label},kRot:{value:new T.Vector2(1,0)},kRed:{value:lin(C.red)},kBlue:{value:lin(C.blue)},kNavy:{value:lin(C.navy)},kPap:{value:lin('#FAF8F2')},kGold:{value:lin(C.gold)},kEmi:{value:.55},kDye:{value:1},kDy2:{value:0}},uR={...u,kSw:{value:new Float32Array(n).fill(1)}},uH={...u,kSw:{value:new Float32Array(n).fill(1)},kHot:arr()}; // rails can unwind, hoops are wound, each on their own
 const decl=`uniform float kSw[${n}],kA0[${n}],kY[${n}],kHot[${n}],kEmi,kDye,kDy2;uniform int kOff;uniform sampler2D kLab;uniform vec2 kRot;uniform vec3 kRed,kBlue,kNavy,kPap,kGold;`;
 const surf=(turns,pitch,base)=>`void surf(inout vec3 p,inout vec3 n,vec2 uv0){int id=${base>=0?base:'gl_InstanceID+kOff'};float t=p.x*${turns.toFixed(3)}*kSw[id],a=t*6.2831853+kA0[id],r=p.y,y=p.z+kY[id]-t*${pitch.toFixed(4)};
 vec2 c=vec2(cos(a),sin(a));p=vec3(c.x*r,y,c.y*r);n=vec3(c.x*n.y,n.z,c.y*n.y);vX=vec4(kSw[id],kHot[id],r,0.);}`;
 const albedo=`${SRGB_GLSL}
vec3 albedo(vec3 base,vec2 uv0,vec3 P,vec3 n,inout float gloss,inout float emi){int pt=int(vU.x+.5);float r=length(P.xz);vec3 c=kPap;emi=kEmi;
 float down=smoothstep(0.,1.,(1.-P.y)/24.);                            // light falls from above: deep floors sink into blue
 if(pt==0){float l=abs(fract(vLocal.z*7.6)-.5);c=kPap*(1.-.16*smoothstep(.36,.5,l));}
 else if(pt==1||pt==5||pt==9){c=kRed*1.12;emi=max(emi,.86);}
 else if(pt==2)c=mix(kBlue,kNavy,.45);
 else if(pt==3)c=mix(kPap,kBlue,.86);
 else if(pt==13)c=mix(kNavy,kBlue,.35+.45*smoothstep(0.,60.,P.y));
 else if(pt==4)c=mix(kNavy,kBlue,.30);
 else if(pt==6){float l=abs(fract((r-3.35)*11.4)-.5);c=mix(kBlue,kNavy,.75*smoothstep(.28,.5,l));}
 else if(pt==7){vec2 q=P.xz/${RD.toFixed(3)};q=vec2(dot(q,kRot),dot(q,vec2(-kRot.y,kRot.x)));c=toLin(texture2D(kLab,vec2(q.x*.5+.5,.5-q.y*.5)).rgb);emi=.8;float l=length(q);c=mix(c,kRed*mix(1.,1.37,kDy2),smoothstep(-.035,.0,l-kDye*.955)*step(kDye,.999));}
 else if(pt==10)c=mix(kBlue,kPap,.12);
 if(pt!=7)c=mix(c,c*vec3(.10,.24,.62),down*(1.-kDy2)*(pt==1?.55:1.));
 if(kDy2>0.&&pt!=7){float d=pt==0?smoothstep(-.12,.0,vLocal.z/1.05-1.+1.15*kDy2):kDy2;c=mix(c,kRed*(pt==2||pt==4?.45:mix(1.,1.3,kDy2)),d);}
 if(pt!=7&&vX.x<.9995){float h=exp(-(1.-vLocal.x)*vX.x*6.2832*vX.z*.11);c=mix(c,kGold*1.7,h);emi=max(emi,h);}      // the winding head glows gold
 if(vX.y>.001&&pt!=7&&pt!=2&&pt!=4&&pt!=13){float k=min(1.,vX.y);c=mix(c,kGold*1.55,k);emi=max(emi,k);}      // ... and the finished turn cools down from gold
 return c;}`;
 const M=(turns=1,pitch=0,base=-1,uu=u)=>custom({surf:surf(turns,pitch,base),albedo,decl,uniforms:uu,side:T.DoubleSide});
 const inst=(g,k,sh=true,uu=u)=>{const m=new T.InstancedMesh(geo(g),M(1,0,-1,uu),k);for(let i=0;i<k;i++)m.setMatrixAt(i,new T.Matrix4());m.frustumCulled=false;m.userData.noShadow=!sh;return m};
 const floors=inst(add(nu(),[{p:[[RO,0],[RO,1.05]],part:0,flip:-1},{p:[[RO,1.05],[RO+.22,1.05]],part:8,flip:-1},{p:[[RO+.22,.1],[12.6,.1]],part:2,flip:-1},{p:[[RO,0],[12.6,0]],part:3},{p:[[12.6,0],[12.6,H]],part:4,flip:-1}],96),NF);
 const rails=inst(posts(add(nu(),[tube(RO-.03,1.62,.10,1,4)],96),72,RO-.10,.30,1.62,.085,5),NF,false,uR);
 const hoops=inst(add(nu(),[{p:[[2.96,0],[2.96,.34]],part:0,flip:-1},{p:[[2.96,0],[3.06,0]],part:12},tube(2.92,-.17,.12,1,6)],96),NF,false,uH);
 const ann=mesh(geo(add(nu(),[{p:[[3.35,0],[4.75,0]],part:6,flip:-1},{p:[[3.35,-.4],[3.35,0]],part:8,flip:-1},{p:[[4.75,0],[4.85,0]],part:8,flip:-1},{p:[[4.85,-.5],[4.85,0]],part:8}],96)),M(1,0,NF));
 const lab=mesh(geo(add(nu(),[{p:[[0,.02],[RD,.02]],part:7,flip:-1},{p:[[RD,-.42],[RD,.02]],part:8}],96)),M(1,0,NF+1));
 const ramp=mesh(geo(add(nu(),[{p:[[7,-.3],[7,1.0]],part:9,flip:-1},{p:[[7,1.0],[7.14,1.0]],part:9,flip:-1},{p:[[7.14,-.3],[7.14,1.0]],part:9},{p:[[5.9,0],[7,0]],part:10,flip:-1},{p:[[5.8,-.2],[5.8,.55]],part:0,flip:-1},{p:[[5.8,.55],[5.92,.55]],part:8,flip:-1}],200)),M(2,H*1.35,NF+2));
 const shell=mesh(geo(add(nu(),[{p:[[12.62,-34],[12.62,20],[12.62,70]],part:13,flip:-1}],96)),M(1,0,NF+3));shell.userData.noShadow=true;
 const sky=new T.Mesh(new T.CircleGeometry(9.7,72),new T.MeshBasicMaterial({color:new T.Color(1.25,1.25,1.25),side:T.DoubleSide,toneMapped:false}));sky.rotation.x=PI/2;sky.position.y=64.5;sky.userData.noShadow=true; // not fogged: a crisp white eye
 const g=new T.Group();g.add(sky,shell,floors,rails,hoops,ann,lab,ramp);
 return{g,u,uR,uH,floors,rails,hoops,ann,lab,ramp,sky,shell}}
