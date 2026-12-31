// Vietnamese type as outlines: every glyph can move, morph, extrude or become a mask.
import * as THREE from 'three';
const F = {};
export async function loadFonts(map) {
  await Promise.all(Object.entries(map).map(async ([k, u]) => { F[k] = opentype.parse(await (await fetch(u)).arrayBuffer()); }));
}
export const font = k => F[k];
const cache = new Map();
// returns { w, cap, glyphs:[{ch,x,w,p:Path2D,cmds,cx}] } at the given size, baseline at y=0
export function run(text, fk, size, track = 0) {
  const key = `${fk}|${size}|${track}|${text}`;
  if (cache.has(key)) return cache.get(key);
  const f = F[fk], s = size / f.unitsPerEm; let x = 0; const g = [];
  const gl = f.stringToGlyphs(text);
  gl.forEach((q, i) => {
    const path = q.getPath(0, 0, size), adv = q.advanceWidth * s;
    let d = ''; for (const c of path.commands) d += c.type === 'M' ? `M${c.x} ${c.y}` : c.type === 'L' ? `L${c.x} ${c.y}` : c.type === 'Q' ? `Q${c.x1} ${c.y1} ${c.x} ${c.y}` : c.type === 'C' ? `C${c.x1} ${c.y1} ${c.x2} ${c.y2} ${c.x} ${c.y}` : 'Z';
    const bb = path.getBoundingBox();
    g.push({ ch: text[i], x, w: adv, p: new Path2D(d), cmds: path.commands, bb, cx: (bb.x1 + bb.x2) / 2, cy: (bb.y1 + bb.y2) / 2 });
    x += adv + track + (i < gl.length - 1 ? f.getKerningValue(q, gl[i + 1]) * s : 0);
  });
  const H = f.charToGlyph('H').getBoundingBox(), r = { w: x - track, cap: H.y2 * s, size, glyphs: g };
  cache.set(key, r); return r;
}
// draw with optional per-glyph callback(ctx, glyph, i, n) -> false to skip
export function text(ctx, str, fk, size, x, y, { align = 'left', track = 0, fill = '#fff', stroke, lw = 0, each } = {}) {
  const r = run(str, fk, size, track), ox = align === 'center' ? -r.w / 2 : align === 'right' ? -r.w : 0;
  r.glyphs.forEach((g, i) => {
    if (g.ch === ' ') return;
    ctx.save(); ctx.translate(x + ox + g.x, y);
    if (each && each(ctx, g, i, r.glyphs.length) === false) { ctx.restore(); return; }
    if (stroke) { ctx.lineJoin = 'round'; ctx.lineWidth = lw; ctx.strokeStyle = stroke; ctx.stroke(g.p); }
    if (fill) { ctx.fillStyle = fill; ctx.fill(g.p); }
    ctx.restore();
  });
  return r;
}
export function shapes(str, fk, size, track = 0) {
  const r = run(str, fk, size, track), out = [];
  for (const g of r.glyphs) {
    if (g.ch === ' ') continue;
    const sp = new THREE.ShapePath();
    for (const c of g.cmds) {
      if (c.type === 'M') sp.moveTo(c.x, -c.y); else if (c.type === 'L') sp.lineTo(c.x, -c.y);
      else if (c.type === 'Q') sp.quadraticCurveTo(c.x1, -c.y1, c.x, -c.y); else if (c.type === 'C') sp.bezierCurveTo(c.x1, -c.y1, c.x2, -c.y2, c.x, -c.y);
    }
    out.push({ ch: g.ch, x: g.x, w: g.w, shapes: sp.toShapes(font(fk).outlinesFormat === 'cff') });
  }
  return { w: r.w, cap: r.cap, letters: out };
}
// polyline contours of a string (for particles / drawing-on)
export function outline(str, fk, size, step = 6, track = 0) {
  const r = run(str, fk, size, track), res = [];
  for (const g of r.glyphs) {
    let cur = [], px = 0, py = 0;
    const push = (x, y) => cur.push([x + g.x, y]);
    for (const c of g.cmds) {
      if (c.type === 'M') { if (cur.length) res.push(cur); cur = []; push(c.x, c.y); }
      else if (c.type === 'Z') { if (cur.length) { cur.push(cur[0].slice()); res.push(cur); } cur = []; continue; }
      else {
        const n = Math.max(1, Math.ceil(Math.hypot(c.x - px, c.y - py) / step));
        for (let i = 1; i <= n; i++) { const u = i / n, v = 1 - u; c.type === 'L' ? push(px + (c.x - px) * u, py + (c.y - py) * u) : c.type === 'Q' ? push(v * v * px + 2 * v * u * c.x1 + u * u * c.x, v * v * py + 2 * v * u * c.y1 + u * u * c.y) : push(v ** 3 * px + 3 * v * v * u * c.x1 + 3 * v * u * u * c.x2 + u ** 3 * c.x, v ** 3 * py + 3 * v * v * u * c.y1 + 3 * v * u * u * c.y2 + u ** 3 * c.y); }
      }
      px = c.x; py = c.y;
    }
    if (cur.length) res.push(cur);
  }
  return res;
}
