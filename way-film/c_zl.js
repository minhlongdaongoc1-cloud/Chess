import land from './c_land.js';
export default async eng=>{const t2=performance.now(),L=land(eng);const t3=performance.now();window.INFO=()=>[(L.F.info||[]),'land '+(t3-t2|0)].join(' | ');return[{...L,b0:25,b1:41}]};
