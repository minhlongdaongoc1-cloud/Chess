// node render.mjs still "b1,b2,.." [w=960] [N=6] [out.png]          contact sheet at given beats
// node render.mjs strip b0 b1 count [w=640] [N=5] [out.png]          evenly spaced frames from b0 to b1
// node render.mjs seg f0 f1 out.mp4 [w=1920] [N=0]                   one resumable chunk (N=0: each scene's own sample count)
// env M=a|b|c  load only that scene module; Q=1920 final-size check of one frame: still "b" 1920 0
import {createRequire} from 'module';import http from 'http';import fs from 'fs';import path from 'path';import {spawn} from 'child_process';
const {chromium}=createRequire('/')('playwright');const root=path.dirname(new URL(import.meta.url).pathname);const [mode,...a]=process.argv.slice(2);
const mt={'.js':'text/javascript','.html':'text/html','.json':'application/json','.woff2':'font/woff2'};let sink;
const srv=http.createServer((q,r)=>{const u=new URL(q.url,'http://x');if(q.method=='POST'){const c=[];q.on('data',d=>c.push(d));q.on('end',async()=>{await sink(+u.searchParams.get('f'),Buffer.concat(c));r.end('k')});return}
 const p=path.join(root,u.pathname=='/'?'index.html':u.pathname);if(!p.startsWith(root)||!fs.existsSync(p)){r.statusCode=404;return r.end()}r.setHeader('content-type',mt[path.extname(p)]||'application/octet-stream');r.end(fs.readFileSync(p))});
await new Promise(r=>srv.listen(0,r));const port=srv.address().port;
let L,w,N,out;if(mode=='still'){L=a[0].split(',').map(Number);w=+a[1]||960;N=+a[2]||6;out=a[3]}else if(mode=='strip'){const[b0,b1,k]=a.map(Number);L=Array.from({length:k},(_,i)=>b0+(b1-b0)*(k>1?i/(k-1):0));w=+a[3]||640;N=+a[4]||5;out=a[5]}else{w=+a[3]||1920;N=+a[4]||0}
const h=Math.round(w*9/16);
// Mesa llvmpipe is ~5x faster than SwiftShader here; GL=swift falls back
const sw=process.env.GL=='swift';if(!sw){process.env.LIBGL_ALWAYS_SOFTWARE='1';process.env.GALLIUM_DRIVER='llvmpipe'}
const b=await chromium.launch({args:sw?['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']:['--use-gl=angle','--use-angle=gl-egl','--ignore-gpu-blocklist'],env:process.env});const p=await b.newPage();let bad=0;p.on('console',m=>{const t=m.text();if(/error|warn/i.test(m.type())&&!/ReadPixels|favicon|404/.test(t)&&bad++<8)console.log(t.slice(0,1400))});p.on('pageerror',e=>console.log('PAGEERR',e.stack));
await p.goto(`http://localhost:${port}/?w=${w}${process.env.M?'&m='+process.env.M:''}`);await p.waitForFunction('window.ready',null,{timeout:180000});
const ff=(args)=>spawn('ffmpeg',['-y','-v','error','-f','rawvideo','-pix_fmt','rgba','-s',`${w}x${h}`,'-r','60','-i','-','-vf','vflip'+(args.vf||''),...args.o],{stdio:['pipe','inherit','inherit']});
if(mode!='seg'){fs.mkdirSync(root+'/stills',{recursive:true});out=out||root+'/stills/sheet.png';const cols=L.length>9?5:L.length>4?3:L.length>1?2:1;const f=ff({vf:L.length>1?`,tile=${cols}x${Math.ceil(L.length/cols)}:padding=4`:'',o:['-frames:v','1',out]});sink=async(i,d)=>{f.stdin.write(d)};const t=Date.now();for(const x of L)await p.evaluate(([f,N])=>post(f,N),[x*50,N]);f.stdin.end();await new Promise(r=>f.on('close',r));console.log(`${out}  ${(Date.now()-t)/L.length|0} ms/frame (${w}px, N=${N})`)}
else{const[f0,f1,o]=[+a[0],+a[1],a[2]];const tmp=o+'.part.mp4';const f=ff({o:['-c:v','libx264','-preset','veryfast','-crf','9','-pix_fmt','yuv444p','-r','60',tmp]});sink=async(i,d)=>{if(!f.stdin.write(d))await new Promise(r=>f.stdin.once('drain',r))};for(let i=f0;i<f1;i++)await p.evaluate(([f,N])=>post(f,N),[i,N]);f.stdin.end();await new Promise(r=>f.on('close',r));if(!bad)fs.renameSync(tmp,o);console.log(o,bad?'HAD ERRORS, kept as .part':'')}
await b.close();process.exit()
