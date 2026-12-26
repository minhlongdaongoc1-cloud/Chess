// Shared motifs. The film's signature: a plucked string whose blur paints words - lobe k of the n-th harmonic holds word k.
import {C,clamp,lerp,ph,E,outline,warp,layout,G} from './engine.js';
const {sin,cos,PI,abs,min,max,pow,exp}=Math,TAU=2*PI;
const cache=new Map();
const words=(ws,wd,wg)=>{const k=ws.join('|')+wd+'/'+wg;if(!cache.has(k)){const o=ws.map(w=>outline(w,100,{wd,wg,step:2.2,al:.5}));let lo=1e9,hi=-1e9;for(const q of o)for(const c of q)for(const p of c){lo=min(lo,p[1]);hi=max(hi,p[1])}cache.set(k,{o,lo,hi})}return cache.get(k)};
// envelope of the n-th harmonic at x (0..1 along the string): fuller than a pure sine so type stays readable to the edges of a lobe
export const env=(u,n)=>pow(abs(sin(n*PI*u)),.55);
export const disp=(u,n,phase)=>env(u,n)*(Math.floor(u*n)%2?-1:1)*sin(phase);
// draw one vibrating-string frame.
// o: y string height px, x0,x1 string ends, amp half-height of the lobes px, t seconds since the pluck (drives the oscillation), hz,
//    fill word colour, line string colour, lw string width px, a word opacity, fit = share of each lobe filled by its word, wd, wg, n (defaults to words.length)
export function pluck(g,ws,o){const x0=o.x0??-40,x1=o.x1??1960,Lx=x1-x0,n=o.n??ws.length,y=o.y??540,A=o.amp,a=o.a??.94;
 if(A>1.5&&ws.length){const W=words(ws,o.wd??0,o.wg??1);g.beginPath();ws.forEach((w,k)=>{const q=W.o[k],cx=x0+(k+.5)/n*Lx,sc=Lx/n*(o.fit??.8)/q.W;warp(g,q,(px,py)=>{const X=cx+px*sc,u=(X-x0)/Lx,v=(py-W.lo)/(W.hi-W.lo)*2-1;return[X,y+A*env(u,n)*v]})});const ga=g.globalAlpha;g.globalAlpha=ga*a;g.fillStyle=o.fill??C.white;g.fill('nonzero');g.globalAlpha=ga}
 string(g,{...o,x0,x1,y,n})}
// just the string: harmonic n at amplitude amp, instantaneous position given by t (seconds) - motion blur comes from the sub-frames
export function string(g,o){const x0=o.x0??-40,x1=o.x1??1960,n=o.n??1,A=o.amp??0,ph0=TAU*(o.hz??17)*(o.t??0)+(o.ph0??PI/2),y=o.y??540,lw=o.lw??4;const path=()=>{g.beginPath();for(let i=0;i<=240;i++){const u=i/240,X=lerp(x0,x1,u);let d=A*disp(u,n,ph0);if(o.pinch){const p=o.pinch;d+=p.h*(u<p.u?u/p.u:(1-u)/(1-p.u))}i?g.lineTo(X,y+d):g.moveTo(X,y+d)}};
 path();g.lineCap='butt';g.lineJoin='round';const ga=g.globalAlpha;if(o.glow){g.strokeStyle=o.glow;g.globalAlpha=ga*.22;g.lineWidth=lw*5;g.stroke();g.globalAlpha=ga*.35;g.lineWidth=lw*2.4;g.stroke()}g.globalAlpha=ga;g.strokeStyle=o.line??C.white;g.lineWidth=lw;g.stroke()}
