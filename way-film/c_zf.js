import forest from './c_forest.js';
export default async eng=>{const t2=performance.now(),F=forest(eng);const t3=performance.now();window.INFO=()=>[(F.B.F.info||[]),(F.AR.F.info||[]),F.AR.n,'bird '+(t3-t2|0)].join(' | ');return[{...F,b0:25}]};
