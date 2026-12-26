// node render.mjs still "b1,b2,.." [w] [N]      -> stills/sheet.png
// node render.mjs seg f0 f1 out.mp4 [w] [N]     -> one resumable chunk
import {createRequire} from 'module';import http from 'http';import fs from 'fs';import path from 'path';import {spawn,execFileSync} from 'child_process';
const {chromium}=createRequire('/')('playwright');const root=path.dirname(new URL(import.meta.url).pathname);const [mode,...a]=process.argv.slice(2);
const mt={'.js':'text/javascript','.html':'text/html','.json':'application/json','.woff2':'font/woff2'};let sink;
const srv=http.createServer((q,r)=>{const u=new URL(q.url,'http://x');if(q.method=='POST'){const c=[];q.on('data',d=>c.push(d));q.on('end',async()=>{await sink(+u.searchParams.get('f'),Buffer.concat(c));r.end('k')});return}
 const p=path.join(root,u.pathname=='/'?'index.html':u.pathname);if(!p.startsWith(root)||!fs.existsSync(p)){r.statusCode=404;return r.end()}r.setHeader('content-type',mt[path.extname(p)]||'application/octet-stream');r.end(fs.readFileSync(p))});
await new Promise(r=>srv.listen(0,r));const port=srv.address().port;
const w=+(mode=='still'?a[1]:a[3])||1920,N=+(mode=='still'?a[2]:a[4])||0,h=w*9/16;
const b=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});const p=await b.newPage();let bad=0;p.on('console',m=>{const t=m.text();if(/error|warn/i.test(m.type())&&!/ReadPixels|favicon|404/.test(t)&&bad++<6)console.log(t.slice(0,900))});p.on('pageerror',e=>console.log('PAGEERR',e.stack));
await p.goto(`http://localhost:${port}/?w=${w}`);await p.waitForFunction('window.ready',null,{timeout:15000});
const ff=(args)=>spawn('ffmpeg',['-y','-v','error','-f','rawvideo','-pix_fmt','rgba','-s',`${w}x${h}`,'-r','60','-i','-','-vf','vflip'+(args.vf||''),...args.o],{stdio:['pipe','inherit','inherit']});
if(mode=='still'){fs.mkdirSync(root+'/stills',{recursive:true});const L=a[0].split(',').map(Number),cols=L.length>4?4:Math.min(L.length,2);const f=ff({vf:L.length>1?`,tile=${cols}x${Math.ceil(L.length/cols)}`:'',o:['-frames:v','1',a[3]||root+'/stills/sheet.png']});sink=async(i,d)=>{f.stdin.write(d)};const t=Date.now();for(const x of L)await p.evaluate(([f,N])=>post(f,N),[x*25,N]);f.stdin.end();await new Promise(r=>f.on('close',r));console.log(((Date.now()-t)/L.length|0)+' ms/frame')}
else{const[f0,f1,out]=[+a[0],+a[1],a[2]];const tmp=out+'.part.mp4';const f=ff({o:['-c:v','libx264','-preset','veryfast','-crf','9','-pix_fmt','yuv444p','-r','60',tmp]});sink=async(i,d)=>{if(!f.stdin.write(d))await new Promise(r=>f.stdin.once('drain',r))};for(let i=f0;i<f1;i++)await p.evaluate(([f,N])=>post(f,N),[i,N]);f.stdin.end();await new Promise(r=>f.on('close',r));fs.renameSync(tmp,out);console.log(out)}
await b.close();process.exit()
