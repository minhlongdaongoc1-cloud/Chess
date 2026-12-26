import {T,C,mesh,plane,mat,solid,lerp,serif} from './engine.js';import {Rope} from './b_rope.js';import {cords,D} from './b_cords.js';
export default async eng=>{const c=cords();const r=new Rope(2,300,[C.red,C.red]);c.sc.add(r.mesh);
 const draw=(b,e)=>{const A=b<1;c.fields.forEach((f,i)=>f.visible=i==(A?0:1));c.te.visible=c.q.visible=c.cong.visible=!A;c.doanh.visible=A;r.mesh.visible=true;const col=A?C.red:C.blue;r.color(0,col);r.color(1,col);
  if(A){r.set(0,u=>[lerp(-13,13,u),lerp(.75,1.75,u),0],.5);r.set(1,u=>[lerp(13,-13,u),lerp(-2.0,-3.4,u),0],.5);c.kinh.children.forEach((m,i)=>m.position.z=i%2?.42:-1.0);c.doanh.children.forEach((m,i)=>m.position.z=i%2?.42:-1.0)}
  else{const q=[[-7.6,7],[-3.2,-7],[1.6,7],[5.4,-7]];r.set(0,u=>{const k=u*3,i=Math.min(2,Math.floor(k)),f=k-i;return[lerp(q[i][0],q[i+1][0],f),lerp(q[i][1],q[i+1][1],f),0]},.42);r.set(1,u=>[30,u,0],.4)}
  r.done();e.look([0,0,D],[0,0,0],30);Object.assign(e.light,{bg:C.night,key:1.5,sky:.6,amb:.12,F:{x:0,y:0,z:0,r:12,d:50}});e.light.dir=[-.6,.8,.75];return 1};
 return[{b0:0,b1:2,N:8,scene:c.sc,draw,overlay(b,e){serif(e.g,'Trường',92,178,132,C.white,{w:420,ls:-.01})}}]};
