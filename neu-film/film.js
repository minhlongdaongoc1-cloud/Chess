// Assembles the scenes written in a.js / b.js / c.js into one 60-beat film.
import {Engine,loadGlyphs,FPB} from './engine.js';
const Q=new URLSearchParams(location.search),W=+(Q.get('w')||1920),H=W*9/16,only=Q.get('m');
await loadGlyphs();await document.fonts.load('italic 450 40px News','sợi dọc Aa');await document.fonts.load('450 40px News','sợi dọc Aa');await document.fonts.ready;
const env=await fetch('env.json').then(r=>r.ok?r.json():null).catch(()=>null);
window.AUDIO=(k,b)=>env?env[k][Math.min(2699,Math.max(0,Math.floor(b*FPB)))]:0; // audio envelopes: 'lo','mi','hi' 0..1
const eng=new Engine(W,H);window.eng=eng;
let SC=[];for(const m of only?only.split(','):['a','b','c']){try{const x=await import(`./${m}.js`);SC.push(...await x.default(eng))}catch(e){console.error('module '+m+' failed: '+(e.stack||e))}}
SC.sort((p,q)=>p.b0-q.b0);window.SC=SC;
const DB=1/FPB*.95; // shutter: 95% of the frame interval
window.shot=(b,N)=>{const s=SC.find(q=>b>=q.b0-1e-6&&b<q.b1-1e-6)||SC.reduce((a,q)=>Math.abs(q.b0-b)<Math.abs(a.b0-b)?q:a);const n=N||(typeof s.N=='function'?s.N(b):s.N||10);eng.frame(s,b,DB,n);return n};
window.post=async(f,N)=>{shot(f/FPB,N);const r=await fetch('/frame?f='+f,{method:'POST',body:eng.read()});await r.text()};
window.ready=true;
