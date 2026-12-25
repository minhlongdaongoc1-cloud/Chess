"""Chữ phẳng: mỗi chữ cái mọc lên từ chân dòng, theo lò xo."""
import functools
import os

import numpy as np
import skia

from dong import cl, ramp, spr

FD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "fonts")


@functools.lru_cache(None)
def face(name):
    f = skia.Typeface.MakeFromFile(os.path.join(FD, name + ".ttf"))
    if f is None:
        raise FileNotFoundError(name)
    return f


@functools.lru_cache(None)
def line(s, size, fnt="Bricolage-800", track=0.0):
    """[(chữ, đường viền, x)], bề rộng; gốc toạ độ ở đầu dòng, chân chữ y = 0."""
    f = skia.Font(face(fnt), size)
    f.setHinting(skia.FontHinting.kNone)
    f.setSubpixel(True)
    g, x, r = f.textToGlyphs(s), 0.0, []
    if 0 in g:
        raise ValueError(f"thiếu chữ trong {fnt}: {s}")
    for c, i, w in zip(s, g, f.getWidths(g)):
        p = f.getPath(i)
        r.append((c, p, x))
        x += w + track * size
    return r, x - track * size


class Lop:
    """Lớp chữ trong suốt; draw() nhiều lần trong thời gian mở màn trập rồi lấy trung bình."""

    def __init__(s, W, H):
        s.W, s.H, s.k = W, H, H / 1080
        s.a = np.zeros((H, W, 4), np.uint8)
        s.sf = skia.Surface.MakeRasterDirect(skia.ImageInfo.Make(W, H, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType), s.a)

    def shot(s, fn, t, sh, n=5):
        """fn(canvas, t) vẽ trong hệ 1920x1080; trả về RGBA [0,1] nhân sẵn alpha, hoặc None nếu trống."""
        acc = None
        for i in range(n):
            c = s.sf.getCanvas()
            c.clear(0)
            c.save()
            c.scale(s.k, s.k)
            fn(c, t + ((i + .5) / n - .5) * sh)
            c.restore()
            if s.a.any():
                acc = s.a.astype(np.float32) if acc is None else acc + s.a
        return None if acc is None else acc / (255 * n)


def paint(c, a=1.0):
    r, g, b = (int(c[i:i + 2], 16) for i in (1, 3, 5)) if isinstance(c, str) else c
    return skia.Paint(Color=skia.Color(r, g, b, int(255 * cl(a))), AntiAlias=True)


def grow(c, t, s, x, y, size, t0, t1=99.0, color="#FFFFFF", anchor=.5, fnt="Bricolage-800", lag=.035, f=3.6, z=.42, track=0.0, a=1.0, out=.16):
    """Dòng chữ s mọc từ chân dòng tại (x, y); t0: lúc chữ đầu bắt đầu, t1: lúc rút xuống."""
    if t < t0 or t > t1 + out + lag * len(s):
        return 0.0
    L, w = line(s, size, fnt, track)
    x0 = x - w * anchor
    for i, (ch, p, gx) in enumerate(L):
        if ch == " ":
            continue
        k = float(spr(t - t0 - i * lag, f, z))
        e = float(ramp(t, t1 + i * lag * .5, t1 + out + i * lag * .5))
        k *= 1 - e * e
        if k <= .004:
            continue
        c.save()
        c.translate(x0 + gx, y)
        c.scale(1 + .18 * (1 - k) if k < 1 else 1 / (1 + .5 * (k - 1)), k)
        c.drawPath(p, paint(color, a))
        c.restore()
    return w


def over(im, rgba):
    """Đặt lớp chữ (nhân sẵn alpha, màu hiển thị) lên ảnh 8 bit."""
    if rgba is None:
        return im
    return np.clip(im * (1 - rgba[..., 3:]) + rgba[..., :3] * 255 + .5, 0, 255).astype(np.uint8)
