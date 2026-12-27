import {T,C,E,mesh,skyDome} from './engine.js';
import {bird} from './c_bird.js';
import {sunSky} from './c_sky.js';
export default async eng=>{const sc=new T.Scene(),B=bird(eng),sky=sunSky();sc.add(B.G,sky);window.INFO=()=>[B.F.k,...B.F.info].join();
 const V=[[[-6,24,64],[0,4,-8],46,.95],[[11,8,-34],[0,5,-19],20,.55],[[-26,12,-34],[0,3,-6],40,-.5],[[34,-12,14],[4,2,-2],55,.2],[[-9,7,-33],[0,5,-18],22,.3],[[16,6,-14],[0,3,-13],38,.9]];
 return[{b0:25,b1:41,N:16,scene:sc,ov:false,draw(b,e,s,N){const i=Math.floor((b-25)/2),v=V[Math.min(5,i)],bb=36.92;e.look(v[0],v[1],v[2]);const px=540/Math.tan(v[2]*Math.PI/360);sky.sun(-.16,.085,-1);
  Object.assign(e.light,{dir:[-.42,.36,-.84],soft:.05,key:2.7,sky:0,amb:.55,keyC:'#ffd59a',skyC:'#a4cdd6',bg:'#F6D3A0',zen:'#4F9098',glow:1.3,sunC:'#ffbf6a',hf:[.012,-15,3],F:{x:0,y:2,z:0,r:48,d:80}});
  B.P.yaw=v[3];B.P.set(bb+(b-Math.floor(b)),1);B.update();B.mist.uMist.value=0;B.F.draw(e.cam,px,s,N,{F:e.light.F,near:1e9,cut:50});e.post.bloom=.35;e.post.th=.9;return true}}]};
