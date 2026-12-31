// node tools/render.mjs [from=0] [to=45] [only=0-9,23-24] [step=1] [w=1920] [workers=4] [dir=out/seg]
// Frames are split into half-second chunks; every chunk is its own near-lossless file, so any part can be redone alone.
import { open, ROOT } from './lib.mjs'; import { spawn } from 'child_process'; import fs from 'fs'; import path from 'path';
const o = Object.fromEntries(process.argv.slice(2).map(a => a.split('='))), FPS = 60, step = +(o.step || 1), w = +(o.w || 1920), N = +(o.workers || 4), dir = path.resolve(ROOT, o.dir || 'out/seg'), CH = +(o.chunk || 30);
const spans = (o.only || `${o.from || 0}-${o.to || 45}`).split(',').map(r => r.split('-').map(v => Math.round(v * FPS))); fs.mkdirSync(dir, { recursive: true });
const jobs = []; for (const [a, b] of spans) for (let f = Math.floor(a / CH) * CH; f < b; f += CH) if (!jobs.some(j => j[0] === f)) jobs.push([f, Math.min(f + CH, 2700)]); const total = jobs.length; let done = 0, bad = 0; const t0 = Date.now();
// long chunks first would balance better, but scenes load lazily: neighbours stay on the same worker
const per = Math.ceil(total / N), lanes = Array.from({ length: N }, (_, i) => jobs.slice(i * per, (i + 1) * per)); const next = i => { if (lanes[i].length) return lanes[i].shift(); const k = lanes.reduce((m, l, j) => l.length > lanes[m].length ? j : m, 0); return lanes[k].length > 0 ? lanes[k].pop() : null; };
async function worker(i) {
  let ff, f; const start = async () => { f = await open({ threads: 1, query: o.q ? '?' + o.q : '', onFrame: (u, buf) => new Promise(r => ff.stdin.write(buf, () => r())) }); }; await start();
  for (let j = next(i); j; j = next(i)) for (let tryN = 0; tryN < 3; tryN++) {
    const out = path.join(dir, `s${String(j[0]).padStart(4, '0')}.mkv`), tmp = out + '.part.mkv';
    ff = spawn('ffmpeg', ['-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', '1920x1080', '-r', String(FPS / step), '-i', '-', '-vf', `scale=${w}:${w * 9 / 16}:flags=${w === 1920 ? 'bicubic' : 'area'}:out_color_matrix=bt709:out_range=tv`, '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', '-c:v', 'libx264', '-preset', 'ultrafast', '-crf', step > 1 ? '16' : '5', '-pix_fmt', step > 1 ? 'yuv420p' : 'yuv444p', '-threads', '1', tmp], { stdio: ['pipe', 'inherit', 'inherit'] }); const end = new Promise(r => ff.on('close', r));
    try { for (let k = j[0]; k < j[1]; k += step) await f.page.evaluate(([t, k]) => window.shoot(t, k), [k / FPS, k]); ff.stdin.end(); if (await end) throw new Error('ffmpeg failed'); fs.renameSync(tmp, out); done++; const s = (Date.now() - t0) / 1000; console.log(`${done}/${total}  frame ${j[0]}  ${s.toFixed(0)}s, about ${(s / done * (total - done)).toFixed(0)}s left`); break; }
    catch (e) { console.error(`chunk ${j[0]} try ${tryN + 1}: ${String(e).slice(0, 400)}`); ff.kill(); await f.close().catch(() => { }); await start(); if (tryN === 2) bad++; }
  }
  await f.close();
}
await Promise.all(lanes.map((_, i) => worker(i))); console.log(`finished in ${((Date.now() - t0) / 1000).toFixed(0)}s, ${bad} failed`); process.exit(bad ? 1 : 0);
