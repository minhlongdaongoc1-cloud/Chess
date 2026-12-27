import chan from './c_dawn.js';
import land from './c_land.js';
import forest from './c_forest.js';
export default async eng=>{const t0=performance.now(),D=chan(eng),t1=performance.now(),L=land(eng),t2=performance.now(),F=forest(eng);const t3=performance.now();window.INFO=()=>[(F.B.F.info||[]),(L.F.info||[]),'dawn '+(t1-t0|0),'land '+(t2-t1|0),'bird '+(t3-t2|0)].join(' | ');F.b1=40.54;F.ov=false;return[D,L,F,{...F,b0:40.54,b1:41,ov:'sub'}]};
