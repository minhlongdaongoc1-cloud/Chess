import {C} from './engine.js';import {paintFace,kinhTe} from './b_type.js';
const F=[[C.navy,C.white,C.gold,C.white],[C.red,C.white,C.gold,C.white],[C.blue,C.white,C.gold,C.white],[C.paper,C.navy,C.red,C.blue]];
export default async eng=>[{b0:0,b1:4,N:2,draw(b,e){const g=e.g,i=Math.floor(b);g.fillStyle=F[i][0];g.fillRect(0,0,1920,1080);paintFace(g,i,{name:F[i][1],year:F[i][2]});kinhTe(g,i==3?C.blue:C.white,i==3?C.red:C.white);return 0}}];
