"""Sân khấu sơn mài: skia vẽ *chất liệu* (vàng, son, vỏ trứng, then), lac.cpp cộng đèn và vân.

Màu trên canvas là trọng số: đỏ = vàng lá, lục = son, lam = vỏ trứng, đen = sơn then, trong suốt = để lộ lớp dưới.
"""
import ctypes
import os
import sys

import cv2
import numpy as np
import skia

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.append(os.path.dirname(HERE))                              # để sau cùng: grid.py, film.py ở đây phải được chọn trước
import engine as E  # noqa: E402
from engine import H, W, cl, ramp  # noqa: E402,F401

GOLD, SON, EGG, THEN = (1, 0, 0), (0, 1, 0), (0, 0, 1), (0, 0, 0)
LIB = os.environ.get("LAC_SO", os.path.join(HERE, "liblac.so"))
CACHE = os.environ.get("LAC_CACHE", os.path.join(HERE, "van.npz"))
NT = 2048


def luu(f, a):
    """Ghi bộ đệm ra tệp tạm rồi mới đổi tên, để tiến trình render khác không đọc phải tệp ghi dở."""
    q = f"{f}.{os.getpid()}"
    with open(q, "wb") as h:
        np.savez(h, **a) if isinstance(a, dict) else np.save(h, a)
    os.replace(q, f)


def ink(m, a=1.0, shader=None):
    p = skia.Paint(AntiAlias=True)
    p.setColor4f(skia.Color4f(*m, a))
    if shader is not None:
        p.setShader(shader)
    return p


def line(m, w, a=1.0, cap="butt", join=skia.Paint.kMiter_Join):
    p = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeCap=E.CAP[cap], StrokeJoin=join)
    p.setColor4f(skia.Color4f(*m, a))
    return p


# --- vân chất liệu (lặp được, tạo một lần rồi lưu) ----------------------------------------
def _fft(n, seed, sx, sy=None):
    sy = sy or sx
    f = np.fft.rfft2(np.random.default_rng(seed).standard_normal((n, n)))
    ky, kx = np.fft.fftfreq(n)[:, None], np.fft.rfftfreq(n)[None]
    a = np.fft.irfft2(f * np.exp(-2 * np.pi ** 2 * ((kx * sx) ** 2 + (ky * sy) ** 2)), (n, n))
    return (a / a.std()).astype(np.float32)


def _st(x, a, b):
    x = np.clip((x - a) / (b - a), 0, 1)
    return x * x * (3 - 2 * x)


def _u8(*ch):
    return np.stack([np.clip(np.round(c), 0, 255) for c in ch], -1).astype(np.uint8)


def _grad(h):
    return (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / 2, (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / 2


def _gold(n):
    """Vàng quỳ: từng lá vuông chồng mép, mỗi lá nghiêng một chút, nhăn và sứt."""
    r = np.random.default_rng(63)
    m, k = 11, n / 11
    ids = np.zeros((n, n), np.int32)
    P = [(i, j) for i in range(m) for j in range(m)]
    r.shuffle(P)
    for q, (i, j) in enumerate(P):
        c, s, a = np.array([(i + .5) * k, (j + .5) * k]) + r.normal(0, 13, 2), k * r.uniform(.56, .63), np.radians(r.normal(0, 4))
        R = np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]])
        sq = np.array([[-s, -s], [s, -s], [s, s], [-s, s]]) @ R.T + c
        for ox in (-n, 0, n):
            for oy in (-n, 0, n):
                cv2.fillConvexPoly(ids, np.round((sq + [ox, oy]) * 16).astype(np.int32), q + 1, shift=4)
    wx, wy = _fft(n, 1, 5) * 1.6 + _fft(n, 2, 26) * 3, _fft(n, 3, 5) * 1.6 + _fft(n, 4, 26) * 3   # mép xơ
    gy, gx = np.mgrid[0:n, 0:n]
    ids = ids[(gy + wy).astype(int) % n, (gx + wx).astype(int) % n]
    tone, tx, ty = r.normal(0, 1, m * m + 1), r.normal(0, .13, m * m + 1), r.normal(0, .13, m * m + 1)
    seam = ((ids != np.roll(ids, 1, 0)) | (ids != np.roll(ids, 1, 1))).astype(np.float32)
    seam = cv2.GaussianBlur(np.pad(seam, 8, mode="wrap"), (0, 0), 1.1)[8:-8, 8:-8]
    fold = lambda a: -np.abs(a) ** .8                                                              # nếp nhăn sắc cạnh
    h = 5.2 * fold(_fft(n, 5, 21, 13)) + 2.6 * fold(_fft(n, 6, 7, 9)) + 1.1 * fold(_fft(n, 7, 3.2)) + .35 * _fft(n, 8, 1.1)
    nx, ny = _grad(h)
    low, mid, fine = _fft(n, 9, 70), _fft(n, 10, 10), _fft(n, 11, 1.5)
    hole = _st(low * .55 + mid * .8 + fine * .35, 1.75, 2.15)                                       # chỗ sứt
    hole = np.maximum(hole, _st(-np.abs(_fft(n, 12, 17)), -.028, -.008) * _st(low + .5 * mid, .1, .8))  # vết nứt mảnh
    t = .83 + .055 * tone[ids] + .045 * low + .03 * mid + .02 * fine - .20 * seam
    return _u8(128 + 127 * np.clip(nx * .42 + tx[ids], -1, 1), 128 + 127 * np.clip(ny * .42 + ty[ids], -1, 1), 255 * np.clip(t, 0, 1), 255 * hole)


def _egg(n):
    """Vỏ trứng: mảnh lớn dán xuống, ấn cho rạn thành ô nhỏ."""
    from scipy.spatial import cKDTree
    r = np.random.default_rng(36)

    def cells(size, jit):
        m = round(n / size)
        g = (np.stack(np.meshgrid(np.arange(m), np.arange(m)), -1).reshape(-1, 2) + .5 + r.uniform(-jit, jit, (m * m, 2))) * n / m
        o = np.concatenate([g + [a, b] for a in (0, -n, n) for b in (0, -n, n)])
        ix = np.tile(np.arange(m * m), 9)
        k = ((o > -60) & (o < n + 60)).all(1)
        o, ix = o[k], ix[k]
        yy, xx = np.mgrid[0:n, 0:n]
        w = np.stack([xx + _fft(n, 21, 4) * .8, yy + _fft(n, 22, 4) * .8], -1).reshape(-1, 2)
        d, i = cKDTree(o).query(w, k=2, workers=-1)
        a, b = o[i[:, 0]], o[i[:, 1]]
        e = (((a + b) / 2 - w) * (b - a)).sum(1) / np.maximum(np.hypot(*(b - a).T), 1e-6)            # khoảng cách tới cạnh chung
        return ix[i[:, 0]].reshape(n, n), e.reshape(n, n), m * m
    i1, e1, m1 = cells(13.5, .46)
    i2, e2, m2 = cells(47, .42)
    gap = np.maximum(_st(-e1, -1.05, -.35) * .85, _st(-e2, -1.9, -.9))
    miss = r.random(m1) < .018
    gap = np.maximum(gap, miss[i1])
    tl = r.normal(0, 1, (2, m1))
    t = .86 + .05 * r.normal(0, 1, m1)[i1] + .035 * r.normal(0, 1, m2)[i2] + .02 * _fft(n, 23, 1.2)
    return _u8(128 + 34 * np.clip(tl[0][i1], -3, 3), 128 + 34 * np.clip(tl[1][i1], -3, 3), 255 * np.clip(t, 0, 1), 255 * np.clip(gap, 0, 1))


def _noise(n):
    r = np.random.default_rng(12)
    a = _fft(n, 31, 60) * .55 + _fft(n, 32, 14) * .4 + _fft(n, 33, 3.5) * .3 + _fft(n, 34, 1, 5) * .10
    f = np.zeros((n, n), np.float32)
    for rad, cnt in ((.6, 5200), (.95, 1500), (1.5, 260)):                                           # bụi vàng rắc thưa
        for x, y, v in zip(r.uniform(0, n, cnt), r.uniform(0, n, cnt), r.uniform(.35, 1, cnt)):
            x0, y0 = int(x) - 3, int(y) - 3
            yy, xx = np.mgrid[y0:y0 + 7, x0:x0 + 7]
            d = np.clip(rad + .5 - np.hypot(xx + .5 - x, yy + .5 - y), 0, 1) * v
            iy, ix = yy % n, xx % n
            f[iy, ix] = np.maximum(f[iy, ix], d)
    return _u8(128 + 52 * a, 128 + 42 * _fft(n, 35, 2.4), 128 + 42 * _fft(n, 36, 2.4), 255 * f)


def _ramp(pts):
    x, c = np.array([p[0] for p in pts], float), np.array([p[1] for p in pts], float)
    from scipy.interpolate import PchipInterpolator
    return PchipInterpolator(x, c)(np.arange(1024) / 512).astype(np.float32)


LUT = np.concatenate([
    _ramp([(0, (.010, .004, .0012)), (.2, (.085, .030, .005)), (.45, (.34, .140, .018)), (.75, (.74, .385, .062)), (1, (1.0, .655, .185)),
           (1.4, (1.32, 1.05, .52)), (2, (1.7, 1.58, 1.2))]),
    _ramp([(0, (.005, .006, .007)), (.2, (.040, .043, .045)), (.45, (.16, .172, .172)), (.75, (.42, .44, .43)), (1, (.72, .745, .72)),
           (1.4, (1.08, 1.09, 1.04)), (2, (1.55, 1.55, 1.5))])])


def textures():
    if os.path.exists(CACHE):
        z = np.load(CACHE)
        return [[z[f"{k}{m}"] for m in range(4)] for k in "gen"]
    o = {}
    for k, a in zip("gen", (_gold(NT), _egg(NT), _noise(NT))):
        for m in range(4):
            o[f"{k}{m}"] = a
            a = np.ascontiguousarray(np.round(a.reshape(a.shape[0] // 2, 2, a.shape[1] // 2, 2, 4).astype(np.float32).mean((1, 3))).astype(np.uint8))
    luu(CACHE, o)
    return textures()


# --- cầu nối C++ -------------------------------------------------------------------------
F = ctypes.c_float


class Rip(ctypes.Structure):
    _fields_ = [(n, F) for n in "uvrwa"]


class Lay(ctypes.Structure):
    _fields_ = [("H", F * 9), ("R", F * 9), ("L", F * 3)] + [(n, F) for n in (
        "amb", "dif", "sp1", "sp2", "relief", "crink", "hole", "coat", "spot", "coatw", "fleck", "expo", "amber", "gap", "texs", "mott", "tu", "tv")] + [
        (n, ctypes.c_int) for n in ("metal", "mip", "nrip")] + [("rip", Rip * 12)]


class Sdf(ctypes.Structure):
    _fields_ = [(n, F) for n in "xys"]


PAR = dict(L=(960, 240, 900), amb=.16, dif=.60, sp1=.42, sp2=.9, relief=.9, crink=1.0, hole=1.0, coat=.013, spot=.055, coatw=620, fleck=1.0,
           expo=1.0, amber=0.0, gap=1.0, texs=1.0, mott=1.0, tu=0, tv=0, metal=0, mip=0)
_l = None


def lib():
    global _l
    if _l is None:
        _l = ctypes.CDLL(LIB)
        f, i, l = np.ctypeslib.ndpointer(np.float32), ctypes.c_int, ctypes.c_long
        P = ctypes.POINTER
        _l.shade.argtypes = [f, f, i, i, F, P(Lay), P(ctypes.c_void_p), P(ctypes.c_void_p), P(ctypes.c_void_p), i, f, i, i]
        _l.rings.argtypes = [f, i, i, F, f, P(Sdf), f, P(Sdf), i, i, F, F, f, i, F, F]
        _l.dust.argtypes = [f, i, i, F, l, f, f, f, f, f, f]
        _l.glow.argtypes = [f, f, l, F]
        _l.mai.argtypes = [f, f, f, l, F, F, F]
        for n in ("shade", "rings", "dust", "glow", "mai"):
            getattr(_l, n).restype = None
    return _l


def wave(t, hits, c=2600, w=95, amp=.85, tau=.34, r0=0.0):
    """Mặt sóng của các cú gõ đã xảy ra: hits = [(t0, u, v[, mạnh])]."""
    o = []
    for q in hits:
        d = t - q[0]
        if 0 <= d < tau * 4.2:
            o.append((q[1], q[2], r0 + c * d, w * (1 + 1.5 * d), amp * (q[3] if len(q) > 3 else 1) * np.exp(-d / tau) * min(1, d / .012 + .25)))
    return o[-12:]


class Stage:
    """Một khung hình = nhiều lớp sơn chồng nhau, rồi hậu kỳ (quầng sáng, hạt, tối góc)."""

    def __init__(self, scale=1.0):
        self.s, self.w, self.h = scale, round(W * scale), round(H * scale)
        info = skia.ImageInfo.Make(self.w, self.h, skia.kRGBA_F16_ColorType, skia.kPremul_AlphaType, skia.ColorSpace.MakeSRGBLinear())
        self.buf = np.zeros((self.h, self.w, 4), np.float16)
        self.c = (surf := skia.Surface.MakeRasterDirect(info, self.buf, self.w * 8)).getCanvas()
        self.surf = surf
        self.acc, self.hdr = (np.zeros((self.h, self.w, 4), np.float32) for _ in range(2))
        self.out = np.zeros((self.h, self.w, 3), np.uint8)
        self.noise, self.paper = E._textures()
        self.tex = textures()
        self.ptr = [(ctypes.c_void_p * 4)(*[a.ctypes.data for a in m]) for m in self.tex]
        self.n = self.w * self.h * 4

    # -- vẽ trọng số
    def _rows(self, rows):
        a, b = rows or (0, H)
        return max(0, int(a * self.s) - 1), min(self.h, int(b * self.s) + 1)

    def _sub(self, draw, K, rows=None):
        a, b = self._rows(rows)
        E.lib().clearf(self.acc, self.n)
        for k in range(K):
            t = self.t0 + self.sh * (k + .5) / K
            self.c.save()
            self.c.clear(0)
            self.c.scale(self.s, self.s)
            draw(self.c, t)
            self.c.restore()
            E.lib().accum(self.buf[a:b].ctypes.data, self.acc[a:b], (b - a) * self.w * 4, 1 / K)

    def layer(self, draw=None, K=None, pre=None, rows=None, **par):
        """Vẽ một lớp: draw(c, t) bằng skia và / hoặc pre(stage) ghi thẳng trọng số; rồi đổ sáng chồng lên khung."""
        self._sub(draw, K or self.K, rows) if draw else E.lib().clearf(self.acc, self.n)
        if pre:
            pre(self)
        self.shade(rows=rows, **par)

    def ground(self, m=THEN, **par):
        """Phủ kín khung bằng một chất liệu."""
        self.acc[:] = (*m, 1)
        self.shade(**{"relief": 0, **par})

    def shade(self, M=None, R=None, rip=(), rows=None, **par):
        q = {**PAR, **self.par, **par}
        M = np.eye(3) if M is None else M
        if "mip" not in par:                                     # mức vân theo độ thu nhỏ ở giữa khung
            a, b = (M @ [960 + d, 540, 1] for d in (0, 1))
            q["mip"] = int(np.clip(np.log2(max(np.hypot(*(b[:2] / b[2] - a[:2] / a[2])) * q["texs"] / self.s, 1e-3)) + .35, 0, 3))
        p = Lay(H=(F * 9)(*M.reshape(-1)), R=(F * 9)(*(np.eye(3) if R is None else R).reshape(-1)), L=(F * 3)(*q.pop("L")), **q)
        p.nrip = len(rip)
        for i, r in enumerate(rip):
            p.rip[i] = Rip(*r)
        lib().shade(self.acc, self.hdr, self.w, self.h, self.s, ctypes.byref(p), *self.ptr, NT, LUT, *self._rows(rows))

    def rings(self, A, ma, B, mb, st, k, prof, d0, step):
        lib().rings(self.acc, self.w, self.h, self.s, A, ctypes.byref(Sdf(*ma)), B, ctypes.byref(Sdf(*mb)), A.shape[1], A.shape[0], st, k,
                    np.ascontiguousarray(prof, np.float32), len(prof), d0, step)

    def mai(self, dem, ngay, f, z0, band, K=None):
        """Trọng số = tranh đêm, chỗ đã mài (f < z0) thì lộ son rồi tới tranh ngày. f là mảng cùng cỡ khung."""
        K = K or self.K
        if z0 - band < f.max():
            self._sub(dem, K)
            if z0 <= f.min():
                return
            n = self.acc.copy()
        else:
            n = None
        self._sub(ngay, K)
        if n is not None:
            lib().mai(self.acc, n, np.ascontiguousarray(f, np.float32), self.w * self.h, z0, band, 2.2 / self.s)

    def dust(self, x, y, r, v, a, metal=0):
        x, y, r, v, a = (np.ascontiguousarray(np.broadcast_to(np.asarray(q, np.float32), np.shape(x)), np.float32) for q in (x, y, r, v, a))
        lib().dust(self.hdr, self.w, self.h, self.s, len(x), x, y, r, v, a, LUT[metal * 1024:])

    def light(self, draw, g=1.0, K=None):
        """Ánh sáng cộng thêm; ở đây màu là màu thật."""
        self._sub(draw, K or self.K)
        lib().glow(self.acc, self.hdr, self.n, g)

    def frame(self, f, film, K=None, shutter=.55):
        t = f / 60
        self.f, self.t0, self.sh, self.K = f, t, shutter / 60, K or film.samples(t)
        self.t, self.par = t + self.sh / 2, {}
        E.lib().clearf(self.hdr, self.n)
        lk = film.paint(self, self.t) or {}
        lk = {**dict(bloom=.10, bloom_sigma=12, halo=.06, halo_sigma=70, vig=.16, grain=1.6, paper=0.0, lift=0.0, px=0, py=0), **lk}
        lk["bloom_sigma"] *= self.s
        lk["halo_sigma"] *= self.s
        E.lib().post(self.hdr, self.out, self.w, self.h, ctypes.byref(E._Look(seed=f * 31 + 7, **lk)), self.noise, self.paper, 1024)
        return self.out
