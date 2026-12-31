import { FPS, W, H, T, loadAudioCurves, clamp } from './core.js';
import { G, initGL, initPost, post, clear, accumulate, resolveAccum, blit, THREE } from './gl.js';
import { loadFonts } from './type.js';
import * as film from './film.js';

const F = '/film/assets/fonts/';
async function boot() {
  initGL(document.getElementById('c')); initPost();
  await Promise.all([loadFonts({ dela: F + 'Dela.ttf', black: F + 'BVP-Black.ttf', bold: F + 'BVP-Bold.ttf', semi: F + 'BVP-Semi.ttf', med: F + 'BVP-Medium.ttf', speed: F + 'BarlowBI.ttf', anton: F + 'Anton.ttf', potta: F + 'Potta.ttf' }), loadAudioCurves('/film/assets/env.json')]);
  await film.init(new URLSearchParams(location.search));
  window.READY = true;
}
const buf = new Uint8Array(W * H * 4);
function render(t, seed) {
  const n = film.blur(t); let p;
  if (n <= 1) { clear(G.scene, 0x071427); p = film.draw(t, G.scene); post(G.scene.texture, p, seed); return; }
  clear(G.acc, 0, 0);
  for (let i = 0; i < n; i++) { clear(G.scene, 0x071427); const q = film.draw(t + ((i + .5) / n - .5) * .5 / FPS, G.scene); if (i === (n >> 1)) p = q; accumulate(G.scene.texture, 1 / n); }
  resolveAccum(G.scene); post(G.scene.texture, p, seed);
}
window.shoot = async (t, i) => {
  await film.prepare(t); render(t, Math.round(t * FPS)); const gl = G.r.getContext(); G.r.setRenderTarget(null);
  gl.readPixels(0, 0, W, H, gl.RGBA, gl.UNSIGNED_BYTE, buf);
  await fetch('/frame?i=' + i, { method: 'POST', body: buf });
};
window.renderAt = async t => { await film.prepare(t); render(t, Math.round(t * FPS)); };
boot().catch(e => { console.error(e.stack || e); window.FAILED = String(e.stack || e); });
