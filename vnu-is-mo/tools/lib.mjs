// Local file server + headless Chromium on Mesa llvmpipe; frames come back as raw RGBA.
import http from 'http'; import fs from 'fs'; import path from 'path'; import { createRequire } from 'module'; import { fileURLToPath } from 'url'; import { execSync } from 'child_process';
export const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const require = createRequire(import.meta.url);
let pw; try { pw = require('playwright'); } catch { pw = require(path.join(execSync('npm root -g').toString().trim(), 'playwright')); }
const MIME = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.json': 'application/json', '.png': 'image/png', '.jpg': 'image/jpeg', '.webp': 'image/webp', '.ttf': 'font/ttf', '.bin': 'application/octet-stream' };
export async function open({ threads = 0, onFrame, query = '', log = true } = {}) {
  const srv = http.createServer((q, s) => {
    const u = new URL(q.url, 'http://x');
    if (q.method === 'POST') { const b = []; q.on('data', d => b.push(d)); q.on('end', async () => { await onFrame?.(u, Buffer.concat(b)); s.end('ok'); }); return; }
    const f = path.join(ROOT, decodeURIComponent(u.pathname)); if (!f.startsWith(ROOT) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { s.writeHead(404); return s.end(); }
    s.writeHead(200, { 'content-type': MIME[path.extname(f)] || 'application/octet-stream', 'cache-control': 'no-store' }); fs.createReadStream(f).pipe(s);
  });
  await new Promise(r => srv.listen(0, '127.0.0.1', r)); const port = srv.address().port;
  const env = { ...process.env }; if (threads) env.LP_NUM_THREADS = String(threads);
  const browser = await pw.chromium.launch({ env, args: ['--use-gl=angle', '--use-angle=gl-egl', '--ignore-gpu-blocklist', '--disable-accelerated-2d-canvas', '--disable-gpu-watchdog', '--disable-background-timer-throttling', '--js-flags=--max-old-space-size=4096', '--no-proxy-server'] });
  const page = await browser.newPage({ viewport: { width: 1920, height: 1080 } }); page.setDefaultTimeout(0);
  const errs = []; page.on('pageerror', e => { errs.push(String(e.stack || e)); console.error('PAGE ERROR', String(e.stack || e).slice(0, 1200)); }); page.on('console', m => { if (log && (m.type() === 'error' || m.type() === 'warning' || m.text().startsWith('#'))) console.error('[page]', m.text().slice(0, 1500)); });
  await page.goto(`http://127.0.0.1:${port}/film/index.html${query}`);
  await page.waitForFunction('window.READY||window.FAILED', null, { timeout: 120000 });
  if (await page.evaluate('window.FAILED')) throw new Error('film failed to load: ' + await page.evaluate('window.FAILED'));
  return { page, browser, port, errs, close: async () => { await browser.close(); srv.close(); } };
}
