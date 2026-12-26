import {C,text,serif,css,layout} from './engine.js';import {LAND,NX,NY,CW,CH,HN,LAB,geo} from './c_map.js';
export default async eng=>[{b0:0,b1:4,N:2,draw(b,e){const g=e.g;g.fillStyle=css(C.blue,C.navy,.35);g.fillRect(0,0,1920,1080);g.fillStyle=C.gold;for(let j=0;j<NY;j++)for(let i=0;i<NX;i++)if(LAND[j*NX+i])g.fillRect(i*CW,j*CH,CW+.2,CH+.2);
 g.fillStyle=C.red;g.fillRect(HN[0]-3,HN[1]-3,6,6);
 const h=geo(112.95,16.35),t=geo(113.4,12.25);serif(g,'Hoàng Sa',h[0],h[1],50,C.white,{w:500});serif(g,'Trường Sa',t[0],t[1],50,C.white,{w:500,al:'center'});
 if(b<1){serif(g,'khoảng',112,636,64,C.white);const L=text(g,'300.000',104,884,206,{fill:C.white,wd:.08,wg:1});serif(g,'người học đã tốt nghiệp',112,978,64,C.white);console.warn('error W300 '+L.W)}
 else{const L=text(g,'QUỐC',100,508,300,{fill:C.white,wd:.12,wg:1});const M=text(g,'DÂN',100,966,300,{fill:C.white,wd:.12,wg:1});console.warn('error W '+L.W+' '+M.W)}return 0}}];
