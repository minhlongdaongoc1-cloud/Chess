// Module B: 12-25 (one metamorphosis of concentric lines: water, tree rings, fingertip, flower, iris, sun) and 46-54 (the name).
import {rings} from './b_rings.js';
import {flower} from './b_flower.js';
import {eye,fibres} from './b_eye.js';
import {name} from './b_name.js';
export default async e=>{const tI=fibres(e),r=rings(e),f=flower(e,r,tI);
 const dr=(b,e)=>{f.show(false);const k=r.draw(b,e);if(b>16.86)f.words(b);return k};
 const w=b=>b<=12.02?12:b<12.1?12+(b-12.02)/.08*.1:b;                          // the first frame is exactly the hand-off picture, the next four catch up
 return[{b0:12,b1:12.1,N:16,scene:r.sc,draw:(b,e)=>dr(w(b),e),overlay:(b,e)=>r.over(w(b),e),ov:'sub'},{b0:12.1,b1:17,N:14,scene:r.sc,draw:dr,ov:false},{b0:17,b1:19.6,N:16,scene:r.sc,draw:f.draw,ov:false},{b0:19.6,b1:20,N:14,scene:r.sc,draw:f.draw,ov:false},...eye(e,tI),...name(e,tI,r.fg.U.tP.value)]};
