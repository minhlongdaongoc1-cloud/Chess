// The golden loom shuttle: a slim spindle that is also a small river boat. Long axis = +x, deck normal = +y, half-length 1.
import {T,C,custom,mesh} from './engine.js';
const {sin,cos,PI,abs,pow,max}=Math;
export function shuttle(o={}){const nx=96,W=o.w??.185,cav=.60,sec=[],geo=new T.BufferGeometry(),pos=[],uv=[],idx=[];
 const cross=x=>{const q=max(0,1-x*x),w=W*pow(q,1.12),yg=.035+.115*pow(abs(x),3.2),yk=yg-(.185*pow(q,.75)),d=x*x<cav*cav?.135*pow(1-(x/cav)**2,.42):0,p=[];
  for(let k=0;k<=9;k++){const f=k/9*PI/2;p.push([w*pow(sin(f),.85),yk+(yg-yk)*(1-cos(f)),0])}
  const ri=d>0?.80:.80,cw=w*.70*pow(Math.max(0,1-(x/cav)**2),.5);
  p.push([w*.985,yg+.012,0]);p.push([Math.max(cw+.012,w*ri),yg+.016,0]);p.push([cw+.001,yg+.012,.0]);p.push([cw,yg+.002,1]);p.push([cw*.93,yg-d*.8,1]);p.push([cw*.6,yg-d,1]);p.push([0,yg-d*1.02+(d>0?0:.02),1]);
  const n=p.length;for(let k=n-2;k>0;k--)p.push([-p[k][0],p[k][1],p[k][2]]);return p};
 let m=0;for(let i=0;i<=nx;i++){const x=-cos(PI*i/nx),c=cross(x*.9999);m=c.length;c.forEach((p,j)=>{pos.push(x,p[1],p[0]);uv.push(p[2],j/m)})}
 for(let i=0;i<nx;i++)for(let j=0;j<m;j++){const a=i*m+j,b=i*m+(j+1)%m;idx.push(a,a+m,b,b,a+m,b+m)}
 geo.setAttribute('position',new T.Float32BufferAttribute(pos,3));geo.setAttribute('uv',new T.Float32BufferAttribute(uv,2));geo.setIndex(idx);geo.computeVertexNormals();
 const hull=custom({col:C.gold,gloss:.62,side:T.DoubleSide,uniforms:{uGlow:{value:0}},decl:'uniform float uGlow;',albedo:`vec3 albedo(vec3 b,vec2 uv0,vec3 P,vec3 n,inout float gloss,inout float emi){float in_=smoothstep(.35,.9,uv0.x);float tip=smoothstep(.90,.93,abs(vLocal.x));vec3 c=mix(b,b*vec3(.42,.22,.16),in_);c=mix(c,vec3(1.,.93,.74),tip*.85);gloss=mix(gloss,.05,in_);emi=uGlow*(1.-.55*in_);return c;}`});
 const g=new T.Group(),h=mesh(geo,hull);g.add(h);
 const pg=new T.SphereGeometry(1,40,24);const pirn=custom({col:'#ffd98a',gloss:.15,uniforms:{uGlow:hull.uniforms.uGlow},decl:'uniform float uGlow;',albedo:`vec3 albedo(vec3 b,vec2 uv0,vec3 P,vec3 n,inout float gloss,inout float emi){float s=vLocal.x*34.+uv0.x*2.;float f=abs(fract(s)-.5)*2.;emi=uGlow;return b*mix(.42,1.05,smoothstep(.0,.55,f));}`});
 const p=mesh(pg,pirn);p.scale.set(.44,.062,.068);p.position.set(-.02,.0,0);g.add(p);
 g.userData.glow=hull.uniforms.uGlow;return g}
