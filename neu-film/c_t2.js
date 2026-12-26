import {T,C,ph,lerp,E,clamp} from './engine.js';import {weaveQuad,rim} from './c_weave.js';import {HN} from './c_map.js';
export default async eng=>{const sc=new T.Scene(),q=weaveQuad();sc.add(q);const u=q.u;
 return [{b0:40,b1:44,N:8,scene:sc,draw(b,e,s,N){const t=b-40;u.uRes.value=e.W/1920;u.uJ.value.set((s+.5)/N-.5,((s*.61803)%1)-.5);
  const d=450*Math.exp(-t/3.667*Math.log(450/2.415)),p=lerp(2.78,1.06,E.ioS(ph(t,.1,2.3)));u.uD_.value=d;u.uP.value=p;const k=E.ioS(ph(t,.2,3.667));u.uHs.value.set(lerp(960,HN[0],k),lerp(540,HN[1],k));
  u.uFront.value=t<.3?0:.62*540/(d*p)*(1+3*ph(t,2.7,3.6)**2);u.uTri.value=u.uGW.value=ph(d,8,30);
  Object.assign(e.light,{bg:C.night,key:1.05,sky:.34,amb:.04,keyC:'#fff0dc',skyC:'#bcd2ff'});e.light.dir=[-.55,.62,.62];rim.uRimC.value.set(.35,.5,1.1);e.post.bloom=.35;e.post.th=.8;return 1}}]};
