// node tools/still.mjs out.jpg t1 t2 ...   -> contact sheet (or a full frame when only one time is given)
import { open } from './lib.mjs'; import { spawnSync } from 'child_process'; import fs from 'fs'; import os from 'os'; import path from 'path';
const [out, ...a] = process.argv.slice(2); const q = a.find(x => x.startsWith('?')) || ''; const cols = +(a.find(x => x.startsWith('c='))?.slice(2) || 0); const wArg = +(a.find(x => x.startsWith('w='))?.slice(2) || 0);
let ts = []; for (const x of a) { if (/^[?cw]=?/.test(x) && !/^\d/.test(x)) continue; if (x.includes(':')) { const [s, e, n] = x.split(':').map(Number); for (let i = 0; i < n; i++) ts.push(s + (e - s) * i / Math.max(1, n - 1)); } else ts.push(+x); }
const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'still-')); const t0 = Date.now(); let cost = [];
const f = await open({ query: q, onFrame: (u, b) => fs.writeFileSync(path.join(dir, `f${String(u.searchParams.get('i')).padStart(4, '0')}.raw`), b) });
const t1 = Date.now();
for (let i = 0; i < ts.length; i++) { const s = Date.now(); await f.page.evaluate(([t, i]) => window.shoot(t, i), [ts[i], i]); cost.push(Date.now() - s); }
await f.close();
const files = fs.readdirSync(dir).sort(); const n = files.length, C = cols || (n <= 1 ? 1 : n <= 4 ? 2 : n <= 9 ? 3 : 4), w = wArg || (n === 1 ? 1920 : C === 2 ? 960 : C === 3 ? 640 : 480), R = Math.ceil(n / C);
const r = spawnSync('ffmpeg', ['-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', '1920x1080', '-r', '1', '-i', '-', '-vf', `scale=${w}:-2:flags=area,tile=${C}x${R}:padding=4:color=0x333333`, '-frames:v', '1', '-q:v', '2', out], { input: Buffer.concat(files.map(x => fs.readFileSync(path.join(dir, x)))), maxBuffer: 1e9 });
if (r.status) console.error(r.stderr.toString()); fs.rmSync(dir, { recursive: true });
console.log(`load ${t1 - t0} ms, frames ${cost.map(x => x | 0).join(' ')} ms -> ${out}`);
