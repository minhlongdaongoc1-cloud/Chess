// The nation as a 750 x 400 stitch grid. Every cell = one crossing of warp i and weft j. Frame px space 1920x1080 (y down).
import {T,G,C,text,serif,layout,outline,paintTex,clamp} from './engine.js';
export const NX=750,NY=400,CW=1920/NX,CH=1080/NY;
const K=Math.cos(16*Math.PI/180),S=62.5,LON0=102.12,LAT1=23.392,X0=974,Y0=54;
export const geo=(lon,lat)=>[X0+(lon-LON0)*K*S,Y0+(LAT1-lat)*S];
const vn=await(await fetch('vn.json')).json();
// the crossing the whole pull-back starts from: 207 Giai Phong, Ha Noi
const h=geo(105.8425,21.0003);export const HI=Math.floor(h[0]/CW),HJ=Math.floor(h[1]/CH);
export const HN=[(HI+.5)*CW,(HJ+.5)*CH];
// land mask (Uint8 NX*NY): 1 mainland + coastal islands, 2 Hoang Sa / Truong Sa stitches
export const LAND=(()=>{const c=document.createElement('canvas');c.width=NX;c.height=NY;const g=c.getContext('2d',{willReadFrequently:true});g.fillStyle='#fff';g.beginPath();
 for(const p of vn.poly){p.forEach((q,k)=>{const[a,b]=geo(q[0],q[1]);k?g.lineTo(a/CW,b/CH):g.moveTo(a/CW,b/CH)});g.closePath()}g.fill();
 const d=g.getImageData(0,0,NX,NY).data,m=new Uint8Array(NX*NY);for(let i=0;i<NX*NY;i++)m[i]=d[i*4+3]>118?1:0;
 // close hairline seams between the polygons of the Mekong delta
 {const q=m.slice();for(let j=300;j<NY-2;j++)for(let i=2;i<NX-2;i++)if(!q[j*NX+i]){const k=j*NX+i;if((q[k-1]||q[k-2])&&(q[k+1]||q[k+2])||(q[k-NX]||q[k-2*NX])&&(q[k+NX]||q[k+2*NX]))m[k]=1}}
 const put=(i,j,v)=>{if(i>=0&&j>=0&&i<NX&&j<NY)m[j*NX+i]=v};
 for(const [n,lon,lat] of [...vn.hoangsa,...vn.truongsa]){const[a,b]=geo(lon,lat),i=Math.floor(a/CW),j=Math.floor(b/CH);for(let x=-2;x<=2;x++)for(let y=-2;y<=2;y++)if(Math.abs(x)+Math.abs(y)<3)put(i+x,j+y,2)}
 return m})();
// labels stand centred above their archipelago, x = centre
export const LABELS=[{t:'Hoàng Sa',x:1566,y:408,sz:50,w:210},{t:'Trường Sa',x:1672,y:757,sz:50,w:230}];
