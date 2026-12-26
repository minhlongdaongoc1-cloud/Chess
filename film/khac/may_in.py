"""Máy in: vẽ hình bằng Skia theo mã mực rồi in lên giấy điệp, hoặc khắc vào ván đêm (xem may_in.cpp)."""
import ctypes as C
import functools
import os
import tempfile

import cv2
import numpy as np
import skia

HERE = os.path.dirname(os.path.abspath(__file__))
_l = C.CDLL(os.path.join(HERE, "libmayin.so"))
NK, NT = 12, 2048
GIAY, SON, HOE, LUC, CHAM, DIEP, THAN, DA = range(8)       # mã mực: giấy, son, hoè, lục, chàm, điệp trắng, than, mực thêm


def lin(h):
    """'#RRGGBB' sang màu tuyến tính."""
    c = np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)]) / 255
    return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)


MUC = {GIAY: "#000000", SON: "#B9301F", HOE: "#E5A324", LUC: "#2F6B4F", CHAM: "#234766", DIEP: "#FAF6EC", THAN: "#1A1513", DA: "#87391F"}
GIAY_DIEP, GIAY_DIEU = "#F0E1BF", "#B62A1C"


# ---------------------------------------------------------------- hoạ tiết lặp
def _on(seed, sx, sy, n=NT):
    f = np.fft.rfft2(np.random.default_rng(seed).standard_normal((n, n)).astype(np.float32))
    fy, fx = np.fft.fftfreq(n)[:, None], np.fft.rfftfreq(n)[None]
    r = np.fft.irfft2(f * np.exp(-2 * np.pi ** 2 * ((sx * fx) ** 2 + (sy * fy) ** 2)), (n, n)).astype(np.float32)
    return (r - r.mean()) / r.std()


def _uon(a, dy, bien):
    n = a.shape[0]
    y, x = np.mgrid[0:n, 0:n].astype(np.float32)
    return cv2.remap(a, x, np.mod(y + dy * bien, n), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)


def _soi(seed, k, dai, day):
    """Xơ giấy dó: sợi cong mảnh, rải ngẫu nhiên, lặp được."""
    r, n = np.random.default_rng(seed), NT
    a = np.zeros((n, n), np.uint8)
    for _ in range(k):
        x, y, g, c = r.uniform(0, n), r.uniform(0, n), r.normal(0, .8), r.normal(0, .004)
        p = [(x, y)]
        for _ in range(int(r.uniform(.4, 1.6) * dai / 6)):
            x, y, g, c = x + 6 * np.cos(g), y + 6 * np.sin(g), g + 6 * c, c + r.normal(0, .0018)
            p.append((x, y))
        p = np.round(np.array(p) * 8).astype(np.int32)[:, None]
        for ox in (-n, 0, n):
            for oy in (-n, 0, n):
                cv2.polylines(a, [p + np.array([ox, oy]) * 8], False, int(r.integers(90, 255)), day, cv2.LINE_AA, 3)
    return cv2.GaussianBlur(a.astype(np.float32) / 255, (0, 0), .6)


def _tao():
    r = np.random.default_rng(5)
    chung = _on(1, 90, 90)
    soi = _soi(3, 1500, 90, 1) + .6 * _soi(4, 260, 220, 1)
    g1, g2 = _on(12, 300, 120), _on(16, 90, 40)
    choi = _uon(_on(11, 190, 1.15), g1, 9) * .55 + _uon(_on(13, 80, .7), g1 + .3 * g2, 9) * .45 + _uon(_on(17, 320, 2.6), g1, 9) * .22      # vệt chổi lá thông
    cao = choi + .9 * (soi - soi.mean()) + .20 * _on(14, .8, .7)
    mau = .34 * _uon(_on(15, 260, 2.4), g1, 9) + .42 * _on(18, 150, 110) + .62 * choi - .5 * (soi - soi.mean()) + .12 * _on(19, 1.3, 1.0)
    hat = r.random((NT, NT), dtype=np.float32)
    hat = np.where(hat > 1 - .011, .5 + .5 * r.random((NT, NT), dtype=np.float32), 0).astype(np.float32)
    giay = np.stack([cao, np.clip(mau, -3, 3), hat, soi], -1)
    ghe = _on(21, 300, 60) * .7 + _on(22, 120, 24) * .3
    van = _uon(_on(23, 230, 2.0), ghe, 26) * .62 + _uon(_on(24, 60, .8), ghe, 26) * .4
    muc = np.stack([np.clip(van, -2.4, 2.4), .8 * _on(25, 1.0, 1.0) + .5 * _on(26, 2.6, 2.6), _on(27, 80, 60), np.clip(_on(28, 4.6, 4.6), -2.2, 2.2)], -1)
    ghe = _on(31, 420, 70)
    vong = np.sin(2 * np.pi * (_on(32, 700, 46) * 2.4 + .22 * ghe))                                                    # vòng năm chạy dọc ván
    tim = _uon(_on(33, 20, .62), ghe, 18)
    lo = np.clip(tim - 1.25, 0, 2)                                                                                    # lỗ mạch gỗ: vạch ngắn lõm
    go = np.stack([.55 * _uon(_on(34, 130, 1.0), ghe, 18) - 1.5 * lo + .25 * _on(35, 1.2, .7), .55 * vong + .5 * _uon(_on(36, 260, 3.2), ghe, 18) - .8 * lo, lo, chung], -1)
    return dict(giay=giay, muc=muc, go=go)


@functools.lru_cache(None)
def hoa_tiet():
    f = os.path.join(os.environ.get("KHAC_TAM", tempfile.gettempdir()), "khac_hoatiet_5.npz")
    if not os.path.exists(f):
        t = f"{f}.{os.getpid()}.npz"
        np.savez(t, **{k: v.astype(np.float32) for k, v in _tao().items()})
        os.replace(t, f)
    d = np.load(f)
    return {k: np.ascontiguousarray(d[k]) for k in d.files}


# ---------------------------------------------------------------- bản khắc
@functools.lru_cache(None)
def muc(k, cao=0, tuoi=0):
    p = skia.Paint(Color=skia.Color(k, int(cao), int(tuoi), 255), AntiAlias=False)
    p.setBlendMode(skia.BlendMode.kSrc)
    return p


@functools.lru_cache(None)
def net(k, day, cao=0, tuoi=0, dau="round"):
    p = skia.Paint(muc(k, cao, tuoi))
    p.setStyle(skia.Paint.kStroke_Style)
    p.setStrokeWidth(day)
    p.setStrokeCap(skia.Paint.kRound_Cap if dau == "round" else skia.Paint.kButt_Cap)
    p.setStrokeJoin(skia.Paint.kRound_Join)
    return p


class _Giay(C.Structure):
    _fields_ = [("giay", C.c_float * 3), ("muc", C.c_float * 24), ("lx", C.c_float), ("ly", C.c_float), ("noi", C.c_float), ("van", C.c_float), ("mat", C.c_float),
                ("vien", C.c_float), ("lap", C.c_float), ("pha", C.c_float), ("uot", C.c_float), ("bx", C.c_float), ("bw", C.c_float), ("vig", C.c_float), ("sang", C.c_float),
                ("bao", C.c_float), ("nhieu", C.c_float), ("tg", C.c_float), ("hat", C.c_int)]


class _Den(C.Structure):
    _fields_ = [(k, C.c_float) for k in "x y z r g b tam".split()]


class _Van(C.Structure):
    _fields_ = [("go", C.c_float * 3), ("den", C.c_float * 3), ("nen", C.c_float), ("tu", C.c_float), ("ban", C.c_float * 24), ("go8", C.c_float * 24), ("vig", C.c_float), ("sang", C.c_float),
                ("nhieu", C.c_float), ("bong", C.c_float), ("sau", C.c_float), ("nd", C.c_int), ("hat", C.c_int)]


_p = lambda a: None if a is None else a.ctypes.data_as(C.c_void_p)


class May:
    def __init__(s, W=1920, H=1080):
        s.W, s.H, s.k = W, H, W / 1920
        s.sf, s.acc = {}, np.zeros((H, W, NK), np.uint16)
        s.T = hoa_tiet()

    def ban(s, ss):
        if ss not in s.sf:
            a = np.zeros((s.H * ss, s.W * ss, 4), np.uint8)
            s.sf[ss] = a, skia.Surface.MakeRasterDirect(skia.ImageInfo.Make(s.W * ss, s.H * ss, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType), a)
        return s.sf[ss]

    def _M(s, giay):
        """Điểm ảnh ra -> toạ độ giấy. giay: skia.Matrix đưa toạ độ 1920x1080 về toạ độ giấy (None = giữ nguyên)."""
        m = np.eye(3) if giay is None else np.array([[giay[j * 3 + i] for i in range(3)] for j in range(3)])
        m = m @ np.diag([1 / s.k, 1 / s.k, 1])
        return m.astype(np.float32).ravel().copy()

    def _Ms(s, giay):
        """Một ma trận, hoặc danh sách mốc ma trận trong lúc màn trập mở (thớ giấy, thớ gỗ nhoè theo máy quay)."""
        return np.ascontiguousarray(np.stack([s._M(x) for x in (giay if isinstance(giay, list) else [giay])]))

    def gop(s, ve, ts, ss=3, amp=.62, giay=None, nen=0):
        """ve(c, t) vẽ một lượt trong hệ 1920x1080; ts: các thời điểm trong lúc màn trập mở."""
        a, sf = s.ban(ss)
        s.acc[:] = 0
        c = sf.getCanvas()
        for i, t in enumerate(ts):
            jx, jy = ((i * .7548777 + .5) % 1 - .5, (i * .5698403 + .5) % 1 - .5) if len(ts) > 1 else (0, 0)
            c.clear(skia.Color(nen, 0, 0, 255))
            c.save()
            c.translate(jx, jy)
            c.scale(ss * s.k, ss * s.k)
            ve(c, t)
            c.restore()
            g = giay(t) if callable(giay) else giay
            _l.gop(_p(a), s.W, s.H, ss, _p(s.T["muc"]), NT, _p(s._M(g)), C.c_float(amp * s.k), _p(s.acc))
        s.n = len(ts) * ss * ss

    def mat(s, k):
        o = np.empty((s.H, s.W), np.float32)
        _l.mat(_p(s.acc), s.W, s.H, s.n, k, _p(o))
        return o

    def bong(s, tang, dam=.42, dx=.55, dy=.83):
        """Bóng đổ của các lớp nổi. tang: danh sách độ cao (0..255) dùng trong cảnh, đơn vị điểm ảnh ở cỡ 1920."""
        cao = cv2.resize(s.mat(8), (s.W // 2, s.H // 2), interpolation=cv2.INTER_AREA) * 255
        r = np.zeros_like(cao)
        for h in tang:
            d, m = h * s.k / 2, np.clip((cao - h * .55) / (h * .3), 0, 1)
            b = cv2.warpAffine(m, np.float32([[1, 0, d * dx], [0, 1, d * dy]]), (cao.shape[1], cao.shape[0]), borderMode=cv2.BORDER_REPLICATE)
            b = .6 * cv2.GaussianBlur(b, (0, 0), max(.6, d * .42)) + .4 * cv2.GaussianBlur(b, (0, 0), max(1.0, d * 1.1))
            r = np.maximum(r, b * np.clip((h - cao) / (h * .4), 0, 1))
        return cv2.resize(r, (s.W, s.H), interpolation=cv2.INTER_LINEAR) * dam

    def giay(s, giay=None, mau=GIAY_DIEP, muc=None, bong=None, hat=0, pha=0.0, noi=.055, van=.10, mat=.24, vien=.20, lap=.5, uot=.30, bx=.3, bw=360, vig=.34, sang=1.0,
             bao=1.06, nhieu=1.6, tg=.80):
        g, bang = _Giay(), {**MUC, **(muc or {})}
        g.giay[:] = lin(mau)
        for k, h in bang.items():
            g.muc[k * 3:k * 3 + 3] = lin(h)
        g.lx, g.ly = -.45, -.9
        g.noi, g.van, g.mat, g.vien, g.lap, g.pha, g.uot, g.bx, g.bw = noi, van, mat, vien, lap, pha, uot, bx * s.W, bw * s.k
        g.vig, g.sang, g.bao, g.nhieu, g.tg, g.hat = vig, sang, bao, nhieu, tg, hat
        rim = cv2.GaussianBlur(s.mat(10), (0, 0), 3.0 * s.k)
        out = np.empty((s.H, s.W, 3), np.uint8)
        Ms = s._Ms(giay)
        _l.giay(_p(s.acc), s.W, s.H, s.n, _p(s.T["giay"]), _p(s.T["muc"]), NT, _p(Ms), len(Ms), _p(rim), _p(bong), C.byref(g), _p(out))
        return out

    def van(s, giay=None, den=(), ban=None, mau=None, go="#E0A468", mat="#120E0C", nen=.02, tu=1.0, vig=.5, sang=1.0, nhieu=2.0, bong=1.0, sau=1.6, toa=.9, hat=0):
        g, D = _Van(), (_Den * max(1, len(den)))()
        g.go[:], g.den[:] = lin(go), lin(mat)
        for k in range(1, 8):
            g.go8[k * 3:k * 3 + 3] = lin((mau or {}).get(k, go))
        for k, h in (ban or {}).items():
            m = np.asarray(h[1]) * lin(h[0]) if isinstance(h, tuple) else lin(h)
            g.ban[k * 3:k * 3 + 3] = m
        g.nen, g.tu, g.vig, g.sang, g.nhieu, g.bong, g.sau, g.nd, g.hat = nen, tu, vig, sang, nhieu, bong, sau, len(den), hat
        for i, (x, y, z, m, i_, tam) in enumerate(den):
            r = lin(m) * i_
            D[i] = _Den(x * s.k, y * s.k, z * s.k, *r, tam * s.k)
        cat = 1 - s.mat(0)
        cao = cv2.GaussianBlur(cat, (0, 0), 1.3 * s.k) * .6 + cv2.GaussianBlur(cat, (0, 0), 4 * s.k) * .8
        quang = None
        if ban and toa > 0:                                                          # quầng sáng quanh nét tự sáng
            q = np.zeros((s.H, s.W, 3), np.float32)
            for k in ban:
                q += s.mat(k)[..., None] * np.array(g.ban[k * 3:k * 3 + 3], np.float32)
            q = cv2.resize(q, (s.W // 4, s.H // 4), interpolation=cv2.INTER_AREA)
            q = .30 * cv2.GaussianBlur(q, (0, 0), 3 * s.k) + .26 * cv2.GaussianBlur(q, (0, 0), 9 * s.k) + .22 * cv2.GaussianBlur(q, (0, 0), 26 * s.k)
            quang = np.ascontiguousarray(cv2.resize(q, (s.W, s.H), interpolation=cv2.INTER_LINEAR) * toa * tu)
        out = np.empty((s.H, s.W, 3), np.uint8)
        Ms = s._Ms(giay)
        _l.van(_p(s.acc), s.W, s.H, s.n, _p(s.T["go"]), NT, _p(Ms), len(Ms), _p(cao), _p(quang), C.byref(g), D, _p(out))
        return out
