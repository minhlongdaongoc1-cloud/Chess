// Type that rolls through a slot, one glyph after another.
import { E, clamp } from './core.js'; import { polyPath, clip } from './draw.js'; import * as Ty from './type.js';
// states: [[string, in, out], ...]
export function roll(ctx, t, states, fk, size, x, y, { fill = '#fff', stroke, lw = 0, track = 0, step = .028, din = .42, dout = .24, h = size * 1.32, up = 1.06, align = 'left', each } = {}) {
  for (const [s, a, b = 1e9] of states) {
    if (t < a || t > b + dout + .5) continue; const r = Ty.run(s, fk, size, track), x0 = align === 'center' ? x - r.w / 2 : align === 'right' ? x - r.w : x;
    clip(ctx, polyPath([[x0 - 60, y - size * up], [x0 + r.w + 60, y - size * up], [x0 + r.w + 60, y - size * up + h], [x0 - 60, y - size * up + h]]), () => r.glyphs.forEach((g, i) => {
      if (g.ch === ' ') return; const q = E.outExpo(clamp((t - a - i * step) / din)), e = E.inCubic(clamp((t - b - i * step * .6) / dout)), o = (1 - q) * h - e * h; if (Math.abs(o) >= h) return; ctx.save(); ctx.translate(x0 + g.x, y + o); if (stroke) { ctx.lineJoin = 'round'; ctx.lineWidth = lw; ctx.strokeStyle = stroke; ctx.stroke(g.p); } ctx.fillStyle = typeof fill === 'function' ? fill(i, g) : fill; if (!each || each(ctx, g, i) !== false) ctx.fill(g.p); ctx.restore(); }));
  }
}
