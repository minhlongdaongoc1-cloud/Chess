import {T,C,mat,mesh,plane} from './engine.js';import {weaveQuad} from './c_weave.js';
export default async eng=>{const e0=new T.Scene();const rs=new T.Scene(),bed=mesh(plane,mat(C.navy));bed.scale.set(60,40,1);rs.add(bed);
 const fl=new T.Scene(),fq=mesh(new T.PlaneGeometry(2,2),new T.ShaderMaterial({depthTest:false,depthWrite:false,vertexShader:'void main(){gl_Position=vec4(position.xy,0.,1.);}',fragmentShader:'void main(){gl_FragColor=vec4(.1,.2,.3,1.);}'}));fl.add(fq);
 const mk=(b,sc,ov,ret=1,k=0)=>({b0:b,b1:b+1,N:8,scene:sc,ov,draw(b,e){e.look([0,0,20.15],[0,0,0],30);Object.assign(e.light,{bg:C.navy,key:k,sky:0,F:{x:0,y:0,z:0,r:6.2,d:20}});return ret}});
 return [mk(0,e0,false),mk(1,fl,false),mk(2,rs,false),mk(3,rs,'sub'),mk(4,e0,'sub',0),mk(5,rs,false,1,1.5)]};
