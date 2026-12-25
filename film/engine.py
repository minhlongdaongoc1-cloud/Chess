"""Máy vẽ của phim: chữ thành đường nét, easing vật lý, chấm, dây, camera 3D,
nhoè chuyển động bằng cộng dồn khung con trong không gian màu tuyến tính, hậu kỳ.

Mọi toạ độ viết theo khung 1920x1080; `Renderer(scale)` tự phóng lên 1440p / 4K.
"""
import ctypes
import math
import os
from functools import lru_cache

import numpy as np
import skia
import uharfbuzz as hb

W, H = 1920, 1080
HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.environ.get("FILM_PX", os.path.join(HERE, "px.so"))
TAU = math.tau

# --- màu -----------------------------------------------------------------------
IVORY, PAPER, INK = "#F0EEE6", "#FAF9F5", "#141413"
CLAY, BLUE, GREEN = "#D97757", "#6A9BCC", "#788C5D"
MID, LIGHT = "#B0AEA5", "#E8E6DC"


@lru_cache(None)
def rgb(h):
    return tuple(int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))


def _lin(v):
    return v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4


def _enc(v):
    return v * 12.92 if v <= .0031308 else 1.055 * v ** (1 / 2.4) - .055


def mix(a, b, k):
    """Trộn hai màu trong ánh sáng tuyến tính; trả về bộ ba sRGB."""
    a = rgb(a) if isinstance(a, str) else a
    b = rgb(b) if isinstance(b, str) else b
    return tuple(_enc(_lin(x) + (_lin(y) - _lin(x)) * k) for x, y in zip(a, b))


def col(c, a=1.0):
    r, g, b = rgb(c) if isinstance(c, str) else c
    return skia.Color4f(r, g, b, a)


def lin3(c):
    return tuple(_lin(v) for v in (rgb(c) if isinstance(c, str) else c))


def fill(c, a=1.0, shader=None):
    p = skia.Paint(AntiAlias=True)
    p.setColor4f(col(c, a))
    if shader is not None:
        p.setShader(shader)
    return p


CAP = dict(round=skia.Paint.kRound_Cap, butt=skia.Paint.kButt_Cap, square=skia.Paint.kSquare_Cap)


def pen(c, w, a=1.0, cap="round", join=skia.Paint.kRound_Join):
    p = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeCap=CAP[cap], StrokeJoin=join)
    p.setColor4f(col(c, a))
    return p


# --- easing ----------------------------------------------------------------------
def cl(x, a=0.0, b=1.0):
    return a if x < a else b if x > b else x


def ramp(t, a, b):
    return cl((t - a) / (b - a))


def lerp(a, b, k):
    return a + (b - a) * k


def ss(x):
    return x * x * (3 - 2 * x)


def sss(x):
    return x * x * x * (x * (6 * x - 15) + 10)


def out(x, p=3.0):
    return 1 - (1 - x) ** p


def inn(x, p=3.0):
    return x ** p


def io(x, p=3.0):
    return .5 * (2 * x) ** p if x < .5 else 1 - .5 * (2 - 2 * x) ** p


def expo(x, k=9.0):
    """Ra nhanh, đáp êm: hàm mũ chuẩn hoá để chạm đúng 1."""
    return (1 - math.exp(-k * x)) / (1 - math.exp(-k))


def expi(x, k=9.0):
    return 1 - expo(1 - x, k)


def spring(t, f=4.0, z=.5):
    """Đáp ứng bậc của lò xo (0 -> 1), có vọt lố khi z < 1."""
    if t <= 0:
        return 0.0
    w = TAU * f
    if z >= 1:
        return 1 - math.exp(-w * t) * (1 + w * t)
    wd = w * math.sqrt(1 - z * z)
    return 1 - math.exp(-z * w * t) * (math.cos(wd * t) + z * w / wd * math.sin(wd * t))


def kick(t, f=6.0, tau=.12):
    """Cú gõ: 0 trước t=0, rồi dao động tắt dần, biên độ 1."""
    return 0.0 if t <= 0 else math.exp(-t / tau) * math.sin(TAU * f * t)


def pulse(t, att, tau):
    """Bật nhanh trong `att` giây rồi tắt theo hàm mũ."""
    if t <= 0:
        return 0.0
    return ss(t / att) if t < att else math.exp(-(t - att) / tau)


def shake(t, hits, amp=1.0, tau=.09):
    """Rung máy nhỏ: hits = [(t0, biên độ px)]. Trả về (dx, dy, độ xoay)."""
    x = y = r = 0.0
    for i, (t0, a) in enumerate(hits):
        d = t - t0
        if 0 <= d < tau * 7:
            e = a * amp * math.exp(-d / tau)
            x += e * math.sin(d * 71 + i * 2.1) * .7
            y += e * math.cos(d * 89 + i * 1.3)
            r += e * .012 * math.sin(d * 59 + i)
    return x, y, r


# --- chữ -------------------------------------------------------------------------
def moved(path, dx=0.0, dy=0.0, sx=1.0, sy=None):
    m = skia.Matrix()
    m.setScaleTranslate(sx, sx if sy is None else sy, dx, dy)
    q = skia.Path()
    path.transform(m, q)
    return q


def xform(path, m):
    q = skia.Path()
    path.transform(m, q)
    return q


def contours(path):
    """Tách đường nét thành từng vòng riêng (để tách dấu khỏi chữ)."""
    res, b = [], None
    for verb, pts in path:
        if verb == skia.Path.kMove_Verb:
            if b is not None:
                res.append(b)
            b = skia.Path()
            b.moveTo(pts[0])
        elif verb == skia.Path.kLine_Verb:
            b.lineTo(pts[1])
        elif verb == skia.Path.kQuad_Verb:
            b.quadTo(pts[1], pts[2])
        elif verb == skia.Path.kCubic_Verb:
            b.cubicTo(pts[1], pts[2], pts[3])
        elif verb == skia.Path.kClose_Verb:
            b.close()
    if b is not None:
        res.append(b)
    return [p for p in res if not p.isEmpty()]


def join(paths):
    q = skia.Path()
    for p in paths:
        q.addPath(p)
    return q


def merged(p, upem):
    """Gộp các nét chồng nhau trong phông (nếu không, khử răng cưa để lại khe sáng cắt ngang thân chữ).
    skia đôi khi gộp sai, làm bít ruột chữ: so ảnh trước và sau, lệch thì giữ bản gốc."""
    def ras(q):
        s = skia.Surface(200, 220)
        c = s.getCanvas()
        c.clear(0xFF000000)
        c.translate(40, 150)
        c.scale(130 / upem, 130 / upem)
        c.drawPath(q, skia.Paint(AntiAlias=True, Color=0xFFFFFFFF))
        return s.toarray()[..., 0].astype(int)
    try:
        q = skia.AsWinding(skia.Simplify(p))
    except RuntimeError:
        return p
    return q if (np.abs(ras(p) - ras(q)) > 70).sum() <= 3 else p


class Font:
    def __init__(self, name):
        face = hb.Face(hb.Blob.from_file_path(os.path.join(HERE, "fonts", name + ".ttf")))
        self.hb, self.upem, self.cache = hb.Font(face), face.upem, {}
        self.merge = not name.startswith("Archivo")     # Archivo được nội suy giữa hai độ đậm nên phải giữ nguyên điểm
        self.df = hb.DrawFuncs()
        self.df.set_move_to_func(lambda x, y, p: p.moveTo(x, -y))
        self.df.set_line_to_func(lambda x, y, p: p.lineTo(x, -y))
        self.df.set_quadratic_to_func(lambda a, b, x, y, p: p.quadTo(a, -b, x, -y))
        self.df.set_cubic_to_func(lambda a, b, c, d, x, y, p: p.cubicTo(a, -b, c, -d, x, -y))
        self.df.set_close_path_func(lambda p: p.close())

    def glyph(self, gid):
        if gid not in self.cache:
            p = skia.Path()
            self.hb.draw_glyph(gid, self.df, p)
            if self.merge and not p.isEmpty():
                p = merged(p, self.upem)
            self.cache[gid] = p
        return self.cache[gid]

    def shape(self, text, feats=None):
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        hb.shape(self.hb, buf, feats or {"kern": True, "liga": True})
        return [(i.codepoint, i.cluster, p.x_advance, p.x_offset, p.y_offset)
                for i, p in zip(buf.glyph_infos, buf.glyph_positions)]


@lru_cache(None)
def font(name):
    return Font(name)


class Glyph:
    __slots__ = ("path", "x", "adv", "ch", "box")

    def __init__(self, path, x, adv, ch):
        self.path, self.x, self.adv, self.ch = path, x, adv, ch
        self.box = path.getBounds()

    @property
    def cx(self):
        return self.x + (self.box.left() + self.box.right()) / 2 if not self.path.isEmpty() else self.x + self.adv / 2


class Text:
    """Chữ đã sắp: mỗi glyph có đường nét riêng (gốc tại đường chân chữ) và vị trí x."""

    def __init__(self, fnt, text, size, track=0.0, feats=None):
        f = font(fnt)
        s = size / f.upem
        self.size, self.text, self.glyphs, x = size, text, [], 0.0
        for gid, cl_, adv, ox, oy in f.shape(text, feats):
            self.glyphs.append(Glyph(moved(f.glyph(gid), ox * s, -oy * s, s), x, adv * s, text[cl_]))
            x += adv * s + track
        self.w = x - (track if self.glyphs else 0)
        self._p = None

    @property
    def path(self):
        if self._p is None:
            self._p = join([moved(g.path, g.x) for g in self.glyphs if not g.path.isEmpty()] or [skia.Path()])
        return self._p

    @property
    def box(self):
        return self.path.getBounds()

    def draw(self, c, x, y, paint, anchor=0.0, scale=1.0):
        c.save()
        c.translate(x, y)
        if scale != 1:
            c.scale(scale, scale)
        c.translate(-anchor * self.w, 0)
        c.drawPath(self.path, paint)
        c.restore()


@lru_cache(4096)
def text(fnt, s, size, track=0.0):
    return Text(fnt, s, size, track)


# --- hình cơ bản -------------------------------------------------------------------
def poly(pts, close=False):
    b = skia.PathBuilder()
    it = iter(np.asarray(pts, float).tolist())
    b.moveTo(*next(it))
    for x, y in it:
        b.lineTo(x, y)
    if close:
        b.close()
    return b.detach()


def strip(pts, half):
    """Dải có bề dày thay đổi quanh một đường gấp khúc (nét bút, dây trong phối cảnh)."""
    p = np.asarray(pts, float)
    h = np.broadcast_to(np.asarray(half, float), (len(p),))[:, None]
    d = np.gradient(p, axis=0)
    d /= np.maximum(np.hypot(d[:, 0], d[:, 1]), 1e-9)[:, None]
    n = np.stack([-d[:, 1], d[:, 0]], 1) * h
    return poly(np.concatenate([p + n, (p - n)[::-1]]), True)


def resample(pts, n):
    """Lấy lại n điểm cách đều theo độ dài cung."""
    p = np.asarray(pts, float)
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p, axis=0).T))])
    q = np.linspace(0, s[-1], n)
    return np.stack([np.interp(q, s, p[:, 0]), np.interp(q, s, p[:, 1])], 1), s[-1]


def bez(*segs, n=40):
    """Nối các đoạn Bézier bậc 3: điểm đầu, rồi từng bộ (c1, c2, đích)."""
    o = [np.array(segs[0], float)[None]]
    a = np.array(segs[0], float)
    t = np.linspace(0, 1, n + 1)[1:, None]
    for c1, c2, b in segs[1:]:
        c1, c2, b = (np.array(v, float) for v in (c1, c2, b))
        o.append((1 - t) ** 3 * a + 3 * (1 - t) ** 2 * t * c1 + 3 * (1 - t) * t * t * c2 + t ** 3 * b)
        a = b
    return np.concatenate(o)


def spline(P, n=24, k=.5):
    """Catmull-Rom qua mọi điểm."""
    P = np.asarray(P, float)
    P = np.concatenate([[2 * P[0] - P[1]], P, [2 * P[-1] - P[-2]]])
    t = np.linspace(0, 1, n, endpoint=False)[:, None]
    o = []
    for i in range(1, len(P) - 2):
        m1, m2 = k * (P[i + 1] - P[i - 1]), k * (P[i + 2] - P[i])
        o.append((2 * t ** 3 - 3 * t ** 2 + 1) * P[i] + (t ** 3 - 2 * t ** 2 + t) * m1
                 + (-2 * t ** 3 + 3 * t ** 2) * P[i + 1] + (t ** 3 - t ** 2) * m2)
    return np.concatenate(o + [P[-2][None]])


_ball = skia.GradientShader.MakeRadial(center=(-.34, -.42), radius=1.62, colors=[0xFFF0A284, 0xFFDE7F60, 0xFFD97757, 0xFFB4573A],
                                       positions=[0, .30, .52, 1])


def ball(c, x, y, r, vx=0.0, vy=0.0, squash=0.0, flat=0.0, alpha=1.0, k=1 / 11000):
    """Chấm đất nung: kéo dài theo vận tốc, bẹp khi chạm, thể tích giữ nguyên."""
    v = math.hypot(vx, vy)
    st = 1 + min(.55, v * k)
    c.save()
    c.translate(x, y)
    if squash:
        c.scale(1 + squash * .55, 1 - squash)
    if v > 1:
        a = math.degrees(math.atan2(vy, vx))
        c.rotate(a)
        c.scale(st, 1 / math.sqrt(st))
        c.rotate(-a)
    c.scale(r, r)
    if flat < 1:
        c.drawCircle(0, 0, 1, fill(CLAY, alpha, _ball))
    if flat > 0:
        c.drawCircle(0, 0, 1, fill(CLAY, alpha * flat))
    c.restore()


def soft(c, x, y, rx, ry, a, color=INK):
    """Bóng đổ mềm hình bầu dục (gradient, không cần blur)."""
    if a <= 0:
        return
    r, g, b = rgb(color)
    k = [0, .35, .7, 1]
    sh = skia.GradientShader.MakeRadial(center=(0, 0), radius=1, positions=k, colors=[
        skia.Color4f(r, g, b, a * v).toColor() for v in (1, .72, .2, 0)])
    c.save()
    c.translate(x, y)
    c.scale(rx, ry)
    c.drawCircle(0, 0, 1, skia.Paint(AntiAlias=True, Shader=sh))
    c.restore()


def bounce(t, hits, contact=.05):
    """Đường nảy: hits = [(t, x[, độ cao đỉnh của cú bay ngay sau đó])].

    Trả về (x, cao, vx, vcao, pha chạm 0..1 hoặc None). Giữa hai lần chạm là parabol,
    trong lúc chạm là đường Hermite nối trơn vận tốc xuống và vận tốc lên.
    """
    n = len(hits)

    def vel(i):  # vận tốc bật lên sau lần chạm i
        if i < 0 or i >= n - 1:
            return 0.0
        d = hits[i + 1][0] - hits[i][0] - contact
        r = hits[i][2] if len(hits[i]) > 2 else 330 * (d / .35) ** 1.25
        return 4 * r / d

    i = -1
    while i + 1 < n and t >= hits[i + 1][0]:
        i += 1
    if i < 0:
        return hits[0][1], None, 0.0, 0.0, None
    t0, x0 = hits[i][:2]
    if i == n - 1 and t - t0 >= contact:
        return x0, 0.0, 0.0, 0.0, None
    if t - t0 < contact:
        u = (t - t0) / contact
        va, vb = -(vel(i - 1) or vel(i)), vel(i)
        h = contact * ((u ** 3 - 2 * u ** 2 + u) * va + (u ** 3 - u ** 2) * vb)
        return x0, h, 0.0, lerp(va, vb, u), u
    t1, x1 = hits[i + 1][:2]
    d = t1 - t0 - contact
    u = t - t0 - contact
    v = vel(i)
    return lerp(x0, x1, u / d), v * u - v / d * u * u, (x1 - x0) / d, v - 2 * v / d * u, None


# --- camera ------------------------------------------------------------------------
def cam2(c, x, y, z=1.0, rot=0.0, cx=W / 2, cy=H / 2):
    c.translate(cx, cy)
    if rot:
        c.rotate(rot)
    c.scale(z, z)
    c.translate(-x, -y)


class Cam3:
    """Camera phối cảnh nhìn vào một mặt phẳng (u, v); h là độ cao khỏi mặt phẳng."""

    def __init__(self, u=0, v=0, pitch=0.0, yaw=0.0, roll=0.0, zoom=1.0, D=1900.0, cx=W / 2, cy=H / 2):
        p, y, r = (math.radians(a) for a in (pitch, yaw, roll))
        cp, sp, cy_, sy, cr, sr = math.cos(p), math.sin(p), math.cos(y), math.sin(y), math.cos(r), math.sin(r)
        # (u, v, h) -> trục camera; h hướng về phía người xem
        Rx = np.array([[1, 0, 0], [0, cp, -sp], [0, -sp, -cp]])
        Ry = np.array([[cy_, 0, sy], [0, 1, 0], [-sy, 0, cy_]])
        Rz = np.array([[cr, -sr, 0], [sr, cr, 0], [0, 0, 1]])
        self.R = Rz @ Ry @ Rx
        self.o, self.D, self.F, self.cx, self.cy = np.array([u, v, 0.0]), D, D * zoom, cx, cy
        K = np.array([[self.F, 0, cx], [0, self.F, cy], [0, 0, 1.0]])
        t = -self.R @ self.o + np.array([0, 0, D])
        self.M = K @ np.column_stack([self.R, t])

    def pts(self, P):
        P = np.asarray(P, float)
        if P.shape[1] == 2:
            P = np.column_stack([P, np.zeros(len(P))])
        q = P @ self.M[:, :3].T + self.M[:, 3]
        z = np.maximum(q[:, 2], 1e-3)
        return q[:, :2] / z[:, None], self.F / z

    def pt(self, u, v, h=0.0):
        q, s = self.pts([[u, v, h]])
        return q[0, 0], q[0, 1], s[0]

    def on(self, c):
        """Áp phối cảnh của mặt phẳng h=0 lên canvas; sau đó vẽ bằng toạ độ (u, v)."""
        m = np.column_stack([self.M[:, 0], self.M[:, 1], self.M[:, :3] @ self.o + self.M[:, 3]])
        k = skia.Matrix()
        k.setAll(*(m / m[2, 2]).reshape(-1).tolist())
        c.concat(k)
        c.translate(-self.o[0], -self.o[1])


# --- khung hình ----------------------------------------------------------------------
class _Look(ctypes.Structure):
    _fields_ = [(n, ctypes.c_float) for n in ("bloom", "bloom_sigma", "halo", "halo_sigma", "vig", "grain", "paper", "lift")] + [
        ("px", ctypes.c_int), ("py", ctypes.c_int), ("seed", ctypes.c_uint)]


class Field(ctypes.Structure):
    """Tham số cho đám 10^n chấm (xem px.cpp)."""
    _fields_ = [(n, ctypes.c_float) for n in ("cx", "cy", "R", "u", "r0", "r1", "spin", "swirl", "A", "eps", "rip", "ripk", "ripw")] + [
        ("m", ctypes.c_float * 12)] + [(n, ctypes.c_float) for n in ("focus", "coc", "fog0", "fog1", "alpha", "deep", "grow", "lit")] + [
        ("bg", ctypes.c_float * 3), ("mode", ctypes.c_int), ("nl", ctypes.c_int), ("dtl", ctypes.c_float)]


CUR = None                                                  # máy vẽ đang chạy (để rắc chấm thẳng vào đệm)
LOOK = dict(bloom=.05, bloom_sigma=9, halo=0.0, halo_sigma=48, vig=.05, grain=1.5, paper=.012, lift=0.0, px=0, py=0)
_lib = None


def lib():
    global _lib
    if _lib is None:
        _lib = ctypes.CDLL(LIB)
        f, u8 = np.ctypeslib.ndpointer(np.float32), np.ctypeslib.ndpointer(np.uint8)
        _lib.accum.argtypes = [ctypes.c_void_p, f, ctypes.c_long, ctypes.c_float]
        _lib.clearf.argtypes = [f, ctypes.c_long]
        _lib.post.argtypes = [f, u8, ctypes.c_int, ctypes.c_int, ctypes.POINTER(_Look), f, f, ctypes.c_int]
        _lib.field.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_int, ctypes.POINTER(Field), ctypes.c_long, f, f, f, f, f, f]
    return _lib


def _textures(n=1024):
    from scipy.ndimage import gaussian_filter as gf
    r = np.random.default_rng(56)
    noise = gf(r.standard_normal((n, n)), .55, mode="wrap")
    noise = np.clip(noise / noise.std(), -3, 3).astype(np.float32)
    a = r.standard_normal((n, n))
    p = gf(a, (.6, 2.6), mode="wrap") * 2.2 + gf(a.T, (2.6, .6), mode="wrap") * 2.2 + gf(r.standard_normal((n, n)), 1.1, mode="wrap") * 2 \
        + gf(r.standard_normal((n, n)), 26, mode="wrap") * 16
    return noise, np.clip(p / p.std(), -3, 3).astype(np.float32)


class Renderer:
    def __init__(self, scale=1.0):
        self.s, self.w, self.h = scale, round(W * scale), round(H * scale)
        info = skia.ImageInfo.Make(self.w, self.h, skia.kRGBA_F16_ColorType, skia.kPremul_AlphaType,
                                   skia.ColorSpace.MakeSRGBLinear())
        self.buf = np.zeros((self.h, self.w, 4), np.float16)
        self.surf = skia.Surface.MakeRasterDirect(info, self.buf, self.w * 8)
        self.c = self.surf.getCanvas()
        self.acc = np.zeros((self.h, self.w, 4), np.float32)
        self.out = np.zeros((self.h, self.w, 3), np.uint8)
        self.noise, self.paper = _textures()

    def frame(self, f, draw, look=None, K=12, shutter=.55):
        """Một khung: K khung con trong khoảng màn trập mở, cộng dồn tuyến tính rồi hậu kỳ."""
        global CUR
        CUR = self
        L, n = lib(), self.w * self.h * 4
        L.clearf(self.acc, n)
        for k in range(K):
            t = (f + shutter * (k + .5) / K) / 60
            self.c.save()
            self.c.scale(self.s, self.s)
            draw(self.c, t)
            self.c.restore()
            L.accum(self.buf.ctypes.data, self.acc, n, 1 / K)
        lk = {**LOOK, **(look or {})}
        lk["bloom_sigma"] *= self.s
        lk["halo_sigma"] *= self.s
        lk["px"], lk["py"] = int(lk["px"] * self.s), int(lk["py"] * self.s)
        L.post(self.acc, self.out, self.w, self.h, ctypes.byref(_Look(seed=f * 31 + 7, **lk)), self.noise, self.paper, 1024)
        return self.out
