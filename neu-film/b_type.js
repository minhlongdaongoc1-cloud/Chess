// B1: the four face compositions. Masks: R = second name (and ĐẠI HỌC), G = serif year, B = KINH TẾ (identical on every face).
import {text,serif,gw,layout,paintTex,CAP} from './engine.js';
export const CW=1728,X0=96; // measure
const fit=(s,cap,w)=>{let a=-.05,b=1.2;for(let i=0;i<30;i++){const m=(a+b)/2;let q=0;for(const c of s)q+=gw(c,m,1);q*cap/CAP()<w?a=m:b=m}return a}; // width axis that makes s exactly w px wide
export const K1=222,K2=338,Y1=368,Y2=958;      // caps and baselines of the two rows (Ọ dot and Ố accent clear each other by 23 px, Ạ dot 39 px above the edge)
export const KT={cap:K1,x:X0+CW,y:Y1,wd:.2};      // KINH TẾ, right aligned
const NAMES=['TÀI CHÍNH','KẾ HOẠCH','QUỐC DÂN','QUỐC DÂN'],YEAR=['1956','1965','1985','2024'];
export function paintFace(g,i,cols){const ktw=layout('KINH TẾ',K1,{wd:KT.wd}).W;
 g.fillStyle=cols.name;text(g,NAMES[i],X0-6,Y2,K2,{wd:fit(NAMES[i],K2,CW+12),fill:cols.name});
 if(i==3){text(g,'ĐẠI HỌC',X0-3,Y1,K1,{wd:fit('ĐẠI HỌC',K1,CW-ktw-62),fill:cols.name});serif(g,YEAR[i],X0,108,96,cols.year,{w:500})}
 else serif(g,YEAR[i],X0-8,Y1,322,cols.year,{w:420,ls:-.015});
 if(cols.kt)text(g,'KINH TẾ',KT.x,KT.y,KT.cap,{al:1,wd:KT.wd,fill:cols.kt})}
export function kinhTe(g,a,b){const L=layout('KINH TẾ',K1,{al:1,wd:KT.wd});text(g,'KINH TẾ',KT.x,KT.y,KT.cap,{al:1,wd:KT.wd,fills:i=>i<4?a:b});return (L[4].x+L[4].w/2+KT.x)}
