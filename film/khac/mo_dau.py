"""Phách 0–8, cảnh 3D: đục ba vết cuối trên khung ván, úp giấy dó, xoa hai lượt, lột tờ tranh 1906 ra trước mặt."""
import ctypes as C
import functools
import os
import tempfile

import cv2
import numpy as np

import may_in
import vien_khac as V
from canh1 import so_1906
from chung import tg
from dong import cl, ramp, rung, ss, sss, vao
from may_in import GIAY, THAN, lin
from nhip import BEAT, FPS, KH
from ve import Tam, chu_khoi, mt

_l = C.CDLL(os.path.join(os.path.dirname(os.path.abspath(__file__)), "libgo3d.so"))
_p = lambda a: None if a is None else a.ctypes.data_as(C.c_void_p)
MAN = 960 / np.tan(np.radians(18.0))                       # quãng nhìn mà 1920 đơn vị vừa khít màn hình
VET = [V.cho(k)[0][0] for k in (5, 6, 7)]                  # tâm x của ba vết khắc ở phách 0, 1, 2
HAN = (170.0, 14.0, 370.0, 200.0)            # vùng cận cảnh: x0, y0, rộng, cao
DEN = np.array([-.46, .72, .37])
DEN /= np.linalg.norm(DEN)


class Tham(C.Structure):
    _fields_ = [(k, C.c_float * 3) for k in "C F R U".split()] + [(k, C.c_float) for k in "tg zf kt".split()] + [("L", C.c_float * 3), ("Lm", C.c_float * 3)] + [(k, C.c_float) for k in "Lr px py ps".split()] + \
               [(k, C.c_float * 3) for k in "Wd Wu Wv".split()] + [("Wa", C.c_float), ("Wb", C.c_float), ("Wm", C.c_float * 3), ("am", C.c_float * 3), ("ph", C.c_float * 3), ("nx", C.c_float * 3), ("ny", C.c_float * 3),
                ("nw", C.c_float), ("ep", C.c_float * 8), ("ma", C.c_float), ("can", C.c_float), ("loe", C.c_float * 2), ("luoi", C.c_int), ("giay", C.c_int)]


# ---------------------------------------------------------------- ván
def _mat_na(W, H, x0, y0, rong, vach):
    """Độ phủ nét đen của bản 1906 trong vùng (x0, y0, rộng), khung đã khắc `vach` vạch."""
    M = may_in.May(W, H)
    s = 1920 / rong
    a = M.ban(2)[0]

    def ve(c, t):
        T = Tam(c, a)
        with T.dat(mt(0, 0, s, tx=x0, ty=y0)):
            T.da([d for q in so_1906()[0] for d in q], THAN)
            T.da(chu_khoi("ĐẠI HỌC ĐÔNG DƯƠNG", 250, 776, 1670, 892, gian=.012, seed=2), THAN)
            V.vien(T, vach - .01, nhan=False)
            V.nhan_nam(T, 7, 9.0, THAN, GIAY)
    M.gop(ve, [0.0], 2, .22)
    return M.mat(THAN)


def _lay(k, X, Y, sx, sy):
    """Lấy hoạ tiết vân gỗ lặp vô hạn, kênh k, mỗi ô ứng với sx, sy đơn vị."""
    g = may_in.hoa_tiet()["go"][..., k]
    return cv2.remap(g, np.mod(X / sx, 2047).astype(np.float32), np.mod(Y / sy, 2047).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)


def _cao(m, X, Y, k, moi=None):
    """Mặt nạ nét -> độ cao, màu gỗ (tuyến tính), mực."""
    trong = (m > .5).astype(np.uint8)
    f = lambda a: cv2.GaussianBlur(cv2.distanceTransform(a, cv2.DIST_L2, 5) / k, (0, 0), max(.6, .16 * k))
    do, di = f(1 - trong), f(trong)
    v0, v1, lo = _lay(0, X, Y, 1.0, 1.0), _lay(1, X, Y, 1.0, 1.0), _lay(2, X, Y, 1.0, 1.0)
    m0, m2 = _lay(0, X + 311, Y, .34, .13), _lay(2, X, Y + 57, .5, .16)
    # đáy: vết đục lòng máng theo hàng, hướng đổi dần
    w = _lay(3, X, Y, .9, .9)
    yv = (Y + 7 * w + .05 * X) / 8.2
    j = np.floor(yv)
    xs = X / 34 + np.mod(j * .618, 1) + .5 * w
    long_ = (2 * (yv - j) - 1) ** 2
    dau = xs - np.floor(xs)
    day = -13.5 - 4.5 * ss(cl((do - 18) / 60)) + 1.7 * long_ + 1.1 * dau ** 3 + .25 * m0
    vach = sss(cl(do / 4.4))
    ranh = 1.5 * np.exp(-((do - 5.6) / 1.5) ** 2)
    mat = -.62 * np.exp(-di / .5) + .10 * m0 + .10 * v0 - .5 * cl(m2 - .4)
    h = np.where(trong > 0, mat, mat * (1 - vach) + (day - ranh) * vach)
    muc = cl((h + 3.0 + .8 * w) / 1.6)
    muc = np.maximum(muc, .55 * ss(cl((w + .25 * m0 - .75) / .8)) * (do < 60))
    c = lin("#6E4A31") * (1 + .16 * v1 + .10 * m0)[..., None]
    c = c * (.45 + .55 * ss(cl(do / 14)))[..., None]
    c = c * (1 - .35 * cl(_lay(2, X, Y + 57, .5, .16)))[..., None]
    if moi is not None:                                    # vết vừa khắc: gỗ tươi, có xước theo hướng đục
        z = cv2.GaussianBlur(moi.astype(np.float32), (0, 0), .25 * k)
        xuoc = _lay(0, Y * 3 + 90, X, 1.0, .10)
        h = np.where(moi, np.maximum(h, -8.5 + .30 * xuoc), h)
        c = c * (1 - z[..., None]) + lin("#CF9A5E") * (1 + .10 * xuoc + .06 * v1)[..., None] * z[..., None]
        muc = muc * (1 - z * cl((-h - .3) / .8))
    muc = np.maximum(muc, cl((h + 1.4) / .8))
    c = c * (1 - .97 * muc)[..., None] + np.array([.010, .008, .007]) * muc[..., None]
    return h.astype(np.float32), c, muc


def _nuong(h, k):
    b, a = np.empty_like(h), np.empty_like(h)
    L = DEN.astype(np.float32).copy()
    _l.nuong(_p(h), h.shape[1], h.shape[0], C.c_float(k), _p(L), C.c_float(.055), _p(b), _p(a))
    return b, a


def _goi(h, c, muc, k):
    b, a = _nuong(h, k)
    o = np.concatenate([np.sqrt(cl(c)), muc[..., None], b[..., None], a[..., None]], -1)
    return np.clip(o * 255 + .5, 0, 255).astype(np.uint8)


def _van_go():
    k, x0, y0, W, H = 2.0, -520, -620, 5920, 4600                                            # cả ván và mặt bàn
    X, Y = np.meshgrid(np.arange(W, dtype=np.float32) / k + x0, np.arange(H, dtype=np.float32) / k + y0)
    m = np.zeros((H, W), np.float32)
    m[int(-y0 * k):int(-y0 * k) + 2160, int(-x0 * k):int(-x0 * k) + 3840] = _mat_na(3840, 2160, 0, 0, 1920, 8)
    h, c, muc = _cao(m, X, Y, k)
    q = np.maximum(np.maximum(12 - X, X - 1908), np.maximum(19.5 - Y, Y - 1060.5)) + .9 * _lay(3, X, Y, .35, .35)      # ngoài mép ván: mặt bàn
    ban = q > 0
    h = np.where(ban, -92 + .5 * _lay(0, Y, X, 1.6, 1.6), h - 2.5 * np.exp(np.minimum(q, 0) / 3.0))
    c = np.where(ban[..., None], lin("#37241A") * (1 + .26 * _lay(1, Y, X, 1.6, 1.6))[..., None], c)
    muc = np.where(ban, 0, muc)
    h = h.astype(np.float32)
    r = dict(hv=h, tv=_goi(h, c, muc, k), v=np.float32([x0, y0, k]))
    # vùng cận cảnh
    k = 12.0
    x0, y0, rw, rh = HAN
    W, H = int(rw * k), int(rh * k)
    X, Y = np.meshgrid(np.arange(W, dtype=np.float32) / k + x0, np.arange(H, dtype=np.float32) / k + y0)
    ma, mb = (_mat_na(W, H, x0, y0, rw, n) for n in (5, 8))
    q = 19.5 - Y + .9 * _lay(3, X, Y, .35, .35)
    for ten, m, moi in (("a", ma, None), ("b", mb, (cv2.dilate(((ma > .5) & (mb < .5)).astype(np.uint8), np.ones((9, 9))) > 0) & (mb < .5))):
        h, c, muc = _cao(m, X, Y, k, moi)
        h = np.where(q > 0, -92, h - 2.5 * np.exp(np.minimum(q, 0) / 3.0)).astype(np.float32)
        r["h" + ten], r["t" + ten] = h, _goi(h, c, muc, k)
    r["c"] = np.float32([x0, y0, k])
    # mặt giấy: dốc dập nổi và bóng mực, 1920x1080 nhân 1
    m = cv2.resize(r["hv"][int(620 * 2):int(620 * 2) + 2160, int(520 * 2):int(520 * 2) + 3840], (1920, 1080), interpolation=cv2.INTER_AREA)
    n = cl(1 + m / 9.0)
    n = .55 * cv2.GaussianBlur(n, (0, 0), 1.6) + .45 * cv2.GaussianBlur(n, (0, 0), 4.0)
    gx, gy = cv2.Sobel(n, cv2.CV_32F, 1, 0, ksize=3) / 8, cv2.Sobel(n, cv2.CV_32F, 0, 1, ksize=3) / 8
    q = np.random.default_rng(7).normal(0, 1, (1080, 1920)).astype(np.float32)
    mem = lambda a, sx, sy: (lambda z: z / z.std())(cv2.GaussianBlur(a, (0, 0), sx, sigmaY=sy))
    nh = 3.2 * cv2.GaussianBlur(cl(1 + m / 9.0), (0, 0), 15) + 2.3 * mem(q, 95, 60) + .55 * mem(q[::-1], 26, 40) + .16 * mem(q[:, ::-1], 7, 11)
    hx, hy = cv2.Sobel(nh, cv2.CV_32F, 1, 0, ksize=3) / 8, cv2.Sobel(nh, cv2.CV_32F, 0, 1, ksize=3) / 8
    r["doc"] = np.stack([gx * 7, gy * 7, cv2.GaussianBlur(cl(1 + m / 3.0), (0, 0), 1.3), hx, hy], -1).astype(np.float32)
    return r


@functools.lru_cache(None)
def van_go():
    d = os.path.join(os.environ.get("KHAC_TAM", tempfile.gettempdir()), "khac_vango_9")
    if not os.path.exists(d):
        t = f"{d}.{os.getpid()}"
        os.makedirs(t, exist_ok=True)
        for k, v in _van_go().items():
            np.save(os.path.join(t, k + ".npy"), v)
        os.replace(t, d)
    r = {k: np.load(os.path.join(d, k + ".npy"), mmap_mode="r") for k in "hv tv v ha ta hb tb c doc".split()}
    f = C.c_float
    for i, a, b, q in ((0, "a", "b", "c"), (1, "v", "v", "v")):
        h = r["h" + a]
        _l.dat_ban(i, h.shape[1], h.shape[0], f(r[q][0]), f(r[q][1]), f(r[q][2]), _p(h), _p(r["t" + a]), _p(r["h" + b]), _p(r["t" + b]))
    return r


# ---------------------------------------------------------------- lưới
def _phap(v, t):
    n = np.zeros_like(v)
    q = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]])
    for i in range(3):
        np.add.at(n, t[:, i], q)
    return n / np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]


@functools.lru_cache(None)
def _o_luoi(a, b, kin=False):
    """Tam giác của lưới a hàng x b cột; kin: cột cuối nối về cột đầu."""
    i, j = np.meshgrid(np.arange(a - 1), np.arange(b if kin else b - 1), indexing="ij")
    p, q = i * b + j, i * b + (j + 1) % b
    return np.concatenate([np.stack([p, q, p + b], -1).reshape(-1, 3), np.stack([q, q + b, p + b], -1).reshape(-1, 3)]).astype(np.int32)


def _them(mat, v, t, n=None, c=None):
    v = np.ascontiguousarray(v, np.float32)
    n = np.ascontiguousarray(_phap(v, t) if n is None else n, np.float32)
    c = np.ascontiguousarray(np.broadcast_to(np.asarray(c, np.float32), v.shape), np.float32)
    _l.luoi(mat, len(v), _p(v), _p(n), _p(c), len(t), _p(np.ascontiguousarray(t, np.int32)))


def _duc(x, y, z, w, nghieng=33.0, lac=0.0):
    """Cây đục: lưỡi rộng w ở (x, y, z), thân ngả về phía thợ."""
    def tiet(s, hw, ht, tron, m=28):                       # tiết diện ở quãng s: nửa rộng, nửa dày, độ tròn
        g = np.linspace(0, 2 * np.pi, m, endpoint=False) + np.pi / m
        c, si = np.cos(g), np.sin(g)
        e = .22 + .78 * tron
        return np.stack([hw * np.sign(c) * np.abs(c) ** e, ht * np.sign(si) * np.abs(si) ** e, np.full(m, s)], -1)
    g = np.radians(nghieng)
    R = np.array([[1, 0, 0], [0, np.cos(g), np.sin(g)], [0, -np.sin(g), np.cos(g)]])            # trục z của đục ngả về -y
    gl = np.radians(lac)
    R = R @ np.array([[np.cos(gl), 0, np.sin(gl)], [0, 1, 0], [-np.sin(gl), 0, np.cos(gl)]])
    dat = lambda q: q @ R.T + np.array([x, y, z])
    # lưỡi thép: vát một mặt
    ks = [(0, .5, .03, 0), (.5, .5, .10, 0), (8.5, .5, 1.45, 0), (9.0, .498, 1.5, 0), (40, .47, 1.7, 0), (54, .40, 1.9, .2), (66, .30, 2.6, .8), (80, .30, 2.9, 1), (81, .30, 2.9, 1)]
    q = np.concatenate([tiet(s, max(a * w, 2.4 if tr >= .8 else 0), h, tr) + [0, h if s < 45 else 1.7 * max(0, 1 - (s - 45) / 25), 0] for s, a, h, tr in ks])
    v = dat(q)
    t = _o_luoi(len(ks), 28, True)
    # pháp tuyến phẳng từng mặt cho lưỡi: tách đỉnh
    vt = v[t].reshape(-1, 3)
    tt = np.arange(len(vt)).reshape(-1, 3)
    nt = np.repeat(np.cross(vt[1::3] - vt[::3], vt[2::3] - vt[::3]), 3, 0)
    nt /= np.maximum(np.linalg.norm(nt, axis=1), 1e-9)[:, None]
    s = q[t].reshape(-1, 3)[:, 2]
    _them(0, vt, tt, nt, np.stack([np.where(s < 8.6, 1.0, .72), np.where(s < 8.6, 0.0, .8), s / 100], -1))
    ks = [(76, 5.4), (77, 6.0), (88, 6.3), (89, 5.9)]
    _them(0, dat(np.concatenate([tiet(s, r, r, 1) for s, r in ks])), _o_luoi(len(ks), 28, True), None, (.55, .5, .8))
    s = np.linspace(89, 205, 26)
    r = np.interp(s, [89, 96, 118, 140, 165, 190, 201, 205], [6.2, 8.0, 9.4, 7.8, 9.8, 10.2, 8.6, .1])
    van = .5 + .5 * np.sin(s * 2.1)[:, None] * np.ones(28)
    _them(1, dat(np.concatenate([tiet(a, b, b, 1) for a, b in zip(s, r)])), _o_luoi(26, 28, True), None, (lin("#8A4B22") * (.8 + .3 * van.reshape(-1, 1))))


def _phoi(L, w, goc, R=np.eye(3), seed=0):
    """Phoi gỗ: dải dài L cuộn tròn dần; mặt ngoài đen mực, mặt trong gỗ tươi."""
    m = 46
    s = np.linspace(0, L, m)
    k = 1 / (3.0 + .16 * (L - s)) * (.95 + .1 * np.sin(seed))
    g = np.radians(66) + np.concatenate([[0], np.cumsum((k[1:] + k[:-1]) / 2 * np.diff(s))])
    p = np.concatenate([[[0, 0]], np.cumsum(np.stack([np.cos(g), np.sin(g)], -1)[:-1] * np.diff(s)[:, None], 0)])
    n = np.stack([-np.sin(g), np.cos(g)], -1)
    x = np.linspace(-.5, .5, 7) * w
    r = np.random.default_rng(seed)
    mep = 1 + .10 * np.sin(s * 1.3 + seed)[:, None] * np.abs(np.linspace(-1, 1, 7))
    for d, c in ((.45, lin("#1B1410")), (-.45, lin("#EBC48C"))):
        q = p + n * d
        v = np.stack([x[None] * mep + .5 * np.sin(s * .4)[:, None], q[:, :1] + np.zeros(7), q[:, 1:] + np.zeros(7)], -1).reshape(-1, 3)
        cc = np.broadcast_to(c, v.shape) * (.86 + .28 * r.random((m, 7)).reshape(-1, 1) * (1 if d < 0 else .4))
        _them(2, v @ R.T + goc, _o_luoi(m, 7), None, cc)


def _dam(t0, x0, seed):
    """Dăm gỗ bắn ra sau nhát đục (t0 giây): mảnh dài, cong, vót nhọn hai đầu."""
    if not 0 < t0 < .55:
        return
    r = np.random.default_rng(seed)
    n, m = 34, 6
    v0 = np.stack([r.normal(0, 120, n), r.uniform(40, 330, n), r.uniform(100, 430, n)], -1)
    p = np.array([x0, 50, 1]) + v0 * t0 + np.array([0, 0, -.5 * 1500]) * t0 ** 2
    k = r.uniform(.8, 4.2, n) ** 1.0
    vs, cs = [], []
    for i in range(n):
        a, b = r.normal(0, 1, 3), r.normal(0, 1, 3)
        g, ro, co = t0 * r.uniform(8, 34), r.uniform(.10, .22), r.uniform(-1.3, 1.3)
        c = lin(("#E3B67C", "#B87E45", "#1B1410", "#D5A062")[i % 4])
        if p[i, 2] < -7:
            continue
        a /= np.linalg.norm(a)
        b = np.cross(a, b)
        b /= np.linalg.norm(b)
        d = np.cross(a, b)
        a, d = a * np.cos(g) + d * np.sin(g), d * np.cos(g) - a * np.sin(g)
        q = np.linspace(-1, 1, m)
        w = ro * (1 - np.abs(q) ** 2.4) * (1 + .3 * np.sin(q * 7 + i)) + .02
        for e in (-1, 1):
            vs.append(p[i] + k[i] * (q[:, None] * a + (co * .4 * q * q)[:, None] * d + (e * w)[:, None] * b))
        cs.append(np.broadcast_to(c, (2 * m, 3)))
    if vs:
        o = np.concatenate([np.stack([np.arange(m - 1), np.arange(1, m), np.arange(m - 1) + m], -1), np.stack([np.arange(1, m), np.arange(1, m) + m, np.arange(m - 1) + m], -1)])
        nn = len(vs) // 2
        _them(2, np.concatenate(vs), (np.arange(nn)[:, None, None] * 2 * m + o[None]).reshape(-1, 3), None, np.concatenate(cs))


@functools.lru_cache(None)
def _xo_muop():
    """Miếng xơ mướp bổ dọc, ép dẹt: lõi sẫm, ngoài là ba lớp lưới sợi (cạnh Voronoi) và ít sợi xổ ra ở mép. Đơn vị: đúng đơn vị bản in."""
    from scipy.spatial import Voronoi
    r = np.random.default_rng(12)
    A, B_, H_ = 178.0, 300.0, 62.0                         # nửa rộng, nửa dài, cao
    mu = lambda v, e: np.sign(v) * np.abs(v) ** e

    def mat(g, y, k):                                       # g: góc quanh thân (0..2pi), y: -1..1
        bo = np.maximum(1e-3, 1 - np.abs(y) ** 7) ** .3 * (1 + .04 * np.sin(y * 5 + 1) + .02 * np.sin(y * 13))
        x, z = mu(np.cos(g), .62), mu(np.sin(g), .62)
        song = 1 + .10 * np.cos(x * 7.5) * (z > 0)          # ba múi dọc
        return np.stack([x * bo * k * A, y * B_ * (.94 + .06 * k), 30 + np.where(z < 0, z * 30, z * H_ * song * bo) * k], -1)
    vs, ts, cs, ns, dem = [], [], [], [], 0
    g, y = np.meshgrid(np.linspace(0, 2 * np.pi, 61), np.linspace(-1, 1, 50))
    v = mat(g, y, .80).reshape(-1, 3)
    vs.append(v), ts.append(_o_luoi(50, 61)), cs.append(np.broadcast_to(lin("#6B5230"), v.shape)), ns.append((v - [0, 0, 20]) / [A, 1e9, H_])
    dem = len(v)
    m = 5
    for k, n, w, sg in ((.84, 700, 3.6, .55), (.92, 620, 3.9, .80), (1.0, 520, 4.4, 1.05)):
        P = np.stack([r.uniform(-.9, np.pi + .9, n), r.uniform(-1.05, 1.05, n) * 1.35], -1)       # kéo dãn theo chiều dọc
        V_ = Voronoi(P)
        e = np.array([q for q in V_.ridge_vertices if q[0] >= 0 and q[1] >= 0])
        a, c = V_.vertices[e[:, 0]], V_.vertices[e[:, 1]]
        ok = (np.hypot(*(a - c).T) < .6) & (np.abs(a[:, 1]) < 1.42) & (np.abs(c[:, 1]) < 1.42) & (a[:, 0] > -.9) & (c[:, 0] > -.9) & (a[:, 0] < np.pi + .9) & (c[:, 0] < np.pi + .9)
        a, c = a[ok], c[ok]
        n = len(a)
        s = np.linspace(0, 1, m)[None, :, None]
        q = a[:, None] * (1 - s) + c[:, None] * s
        q = q + (r.normal(0, .02, (n, 1, 2)) * np.sin(np.pi * s))
        xo = np.maximum(0, np.abs(q[..., 1] / 1.35) - 1)
        p = mat(q[..., 0], np.clip(q[..., 1] / 1.35, -1, 1), k) + np.stack([0 * xo, np.sign(q[..., 1]) * xo * 260, -xo * 60], -1)
        d = np.gradient(p, axis=1)
        N = (p - [0, 0, 18]) / [A * A / 90, 1e9, H_]
        N = N / np.maximum(np.linalg.norm(N, axis=-1, keepdims=True), 1e-9)
        u = np.cross(d, N)
        u = u / np.maximum(np.linalg.norm(u, axis=-1, keepdims=True), 1e-9)
        ww = (w * r.uniform(.6, 1.35, n)[:, None] * (1 + .35 * (2 * s[..., 0] - 1) ** 2))[..., None]
        v = np.stack([p - u * ww * .5, p + N * ww * .35, p + u * ww * .5], 2)                      # tiết diện tam giác cho có khối
        nn = np.stack([N - u, N, N + u], 2)
        i, j = np.meshgrid(np.arange(n), np.arange(m - 1), indexing="ij")
        b = ((i * m + j) * 3 + dem).reshape(-1)
        for o in (0, 1):
            ts.append(np.stack([b + o, b + o + 1, b + o + 3], -1)), ts.append(np.stack([b + o + 1, b + o + 4, b + o + 3], -1))
        vs.append(v.reshape(-1, 3)), ns.append(nn.reshape(-1, 3))
        cs.append(np.repeat(lin("#E6D2A2")[None] * (sg * r.uniform(.7, 1.15, n))[:, None], m * 3, 0))
        dem += n * m * 3
    n = np.concatenate(ns)
    return np.concatenate(vs).astype(np.float32), np.concatenate(ts).astype(np.int32), n / np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None], np.concatenate(cs).astype(np.float32)


# ---------------------------------------------------------------- diễn biến
def _luoi_duc(b):
    """(x, y, z, đã đẩy bao nhiêu 0..1, số nhát, giây từ nhát gần nhất)."""
    i = int(min(2, np.floor(b + .055)))
    x = (b - i) * BEAT + .02
    s = 1 - np.exp(-max(0, x) / .032)
    y0, y1 = 36.0, 67.0
    w = VET[i]
    xx, yy, z = w, y0 + (y1 - y0) * s, -8.6 * min(1, x / .012) + 0.0
    e = float(sss(ramp(x, .16, .335)))
    if i < 2:
        xx += (VET[i + 1] - w) * e
        yy += (y0 - yy) * e
        z = z * (1 - ss(ramp(x, .13, .19))) + 17 * float(np.sin(np.pi * cl(e * 1.0))) + .6 * e
    else:
        z = z * (1 - ss(ramp(x, .13, .19))) + 900 * float(vao(ramp(x, .15, .52), 2.2))
        yy -= 420 * float(vao(ramp(x, .15, .52), 2.0))
    return xx, yy, z, s, i, x


def may_quay(b):
    """Một cú máy liền: sát mặt ván -> lùi lên cao -> đứng trước tờ tranh."""
    i = min(1, max(0, int(np.floor(b))))
    e = b - i
    d = VET[1] - VET[0]
    di = VET[0] + d * (min(2.0, max(0, b)) if b >= 2 else i + .30 * e + .70 * float(sss(ramp(e, .34, 1.0))))
    p = float(sss(ramp(b, 2.10, 3.20)))
    T = np.array([di, 53, -3.0]) * (1 - p ** 1.6) + np.array([960, 590, -10.0]) * p ** 1.6
    az = (47 - 4.0 * b) * (1 - p) + (5 - 2.2 * (b - 3)) * p * (1 - float(sss(ramp(b, 6.4, 7.7))))
    el = (24.0 + 1.2 * b) * (1 - p) + (46 + 1.0 * (b - 3)) * p
    kc = np.exp(np.log(182 - 7 * b) * (1 - p) + np.log(3830 - 60 * (b - 3)) * p)
    az, el = np.radians(az), np.radians(el)
    F = np.array([np.sin(az) * np.cos(el), np.cos(az) * np.cos(el), -np.sin(el)])
    k = float(sss(ramp(b, 6.8, 7.7)))                                                 # ngẩng theo tờ giấy
    T = T + np.array([0, 210, 330]) * k
    C_ = T - F * kc
    for k, m in ((0, 1.5), (1, 1.5), (2, 1.9)):                                       # rung theo nhát đục
        C_ = C_ + np.array([.3, .5, 1.0]) * m * float(rung((b - k) * BEAT + .012, 11, .05))
    C_ = C_ + np.array([0, .2, 1.0]) * 26 * float(rung((b - 4) * BEAT, 7, .07)) * (b > 3.5)
    R = np.cross(F, [0, 0, 1])
    R /= np.linalg.norm(R)
    return C_, F, R, np.cross(R, F), kc


NX, NY = 121, 181
B_LOT = (6.66, 7.62, 7.16)                                 # lột: lúc mép giấy bắt đầu nhấc, lúc rời hẳn khỏi ván, lúc bắt đầu kéo về phía máy


def giay_do(b, may):
    """Tờ giấy: vị trí đỉnh, (x, y in, chạm ván). None nếu chưa có."""
    if b < 3.42:
        return None
    u, v = np.meshgrid(np.linspace(0, 1920, NX), np.linspace(0, 1080, NY))
    t = b * BEAT
    if b < B_LOT[0]:                                       # úp xuống: mép xa chạm trước, vệt chạm chạy về phía máy đúng phách 4
        p = float(ramp(b, 3.42, 4.0))
        c = 1080 * (1 - float(vao(p, 1.9)))                # phần y < c còn cong lên
        R, gm = 900.0, np.radians(64) * (1 - p) ** .7 + .02
        a = np.maximum(0, c - v + 40 * np.sin(u / 610 + 1) * (1 - p))
        g = np.minimum(a / R, gm)
        d = np.maximum(0, a - R * gm)
        y = np.where(a > 0, v + a - R * np.sin(g) - d * np.cos(gm), v)
        z = R * (1 - np.cos(g)) + d * np.sin(gm)
        x = t - tg(4)
        if x > 0:                                          # đệm khí còn lại lan ra mép
            r = np.hypot(u - 960, v - 540) / 1100
            z = z + 16 * np.exp(-x / .10) * np.maximum(0, np.sin(9 * r - x * 40)) * (.3 + r)
        z = z + 520 * (1 - p) ** 2
        cham = cl(1 - z / 6.0)
        P = np.stack([u, y, z + 1.2], -1)
    else:
        p = float(ramp(b, B_LOT[0], B_LOT[1]))
        C_, F, _, U, _ = may
        el = np.arcsin(-F[2])
        gm = np.pi / 2 + el
        R = 230.0 - 60 * p
        c = 1180 * (.10 * p + .90 * p ** 1.7)              # vệt chạm lùi dần về mép xa
        a = np.maximum(0, c - v)
        g = np.minimum(a / R, gm)
        d = np.maximum(0, a - R * gm)
        y = np.where(a > 0, c - R * np.sin(g) - d * np.cos(gm), v)
        z = R * (1 - np.cos(g)) + d * np.sin(gm)
        P = np.stack([u, y, z + 1.2], -1)
        lan = np.sin(u / 300 + t * 21) * np.sin(a / 190 - t * 26) * np.minimum(1, a / 300) * 13 * (1 - float(ramp(b, 7.45, 7.9)))
        P = P + lan[..., None] * np.array([0, F[1], F[2]])
        cham = cl(1 - a / 6.0)
        if b > B_LOT[2]:                                   # rời ván: kéo thẳng về trước ống kính, khớp từng điểm ảnh ở phách 8
            w = float(ramp(b, B_LOT[2], 7.97))
            e = w * w * w * (w * (6 * w - 15) + 10)
            dich = (C_ + F * MAN)[None, None] + (u - 960)[..., None] * _phai(F) - (v - 540)[..., None] * U
            P = P * (1 - e) + dich * e
            cham = cham * (1 - min(1, 6 * e))
    return P.reshape(-1, 3), np.stack([u, v, cham], -1).reshape(-1, 3)


def _phai(F):
    R = np.cross(F, [0, 0, 1])
    return R / np.linalg.norm(R)


XOA = ((4.52, 5.42, -260, 2180, 790, 1), (5.52, 6.42, 2180, -260, 285, -1))      # hai lượt xoa: phách đầu, phách cuối, x đầu, x cuối, y giữa, chiều


def mieng_xoa(b):
    """Vị trí miếng xơ mướp và mép vùng đã xoa."""
    ep = []
    vt = None
    for a, c, x0, x1, y, ch in XOA:
        p = float(sss(ramp(b, a, c)))
        x = x0 + (x1 - x0) * p
        ep += [x, ch, -200 if y < 500 else 505, 575 if y < 500 else 1300]
        if a - .12 < b < c + .02:
            vt = (x, y + 26 * np.sin((b - a) * 8.0), 7 * np.sin((b - a) * 6.0 + 1) - 6 * ch)
    return ep, vt


def _khung_phu(M, f, tt, spp, s0, acc):
    """Một thời điểm trong lúc màn trập mở."""
    b = tt / BEAT
    T = Tham()
    may = may_quay(b)
    C_, F, R, U, kc = may
    T.C[:], T.F[:], T.R[:], T.U[:] = C_, F, R, U
    T.tg = np.tan(np.radians(18.0))
    x, y, z, s, i, xg = _luoi_duc(b)
    T.zf = float(kc if b > 2.6 else np.dot(np.array([x, 53, 0]) * .0 + np.array([VET[i], 54, 0]) - C_, F) if b > 2 else np.dot(np.array([may_x(b), 54, 0]) - C_, F))
    T.kt = 2.6 * (1 - float(ramp(b, 7.2, 7.6)))
    T.L[:], T.Lr = DEN, .05
    m = float(sss(ramp(b, 2.2, 3.1)))
    g = float(sss(ramp(b, 3.45, 3.95)))                    # có giấy trắng thì bớt đèn
    T.Lm[:] = np.array([1.0, .76, .52]) * (7.4 * (1 - m) + 5.4 * m) * (1 - .46 * g)
    p = float(sss(ramp(b, 2.1, 3.0)))
    T.px, T.py, T.ps = (x if b < 2 else VET[2]) * (1 - p) + 960 * p, 60 * (1 - p) + 600 * p, 170 * (1 - p) + (1150 - 330 * g) * p
    qx = (b - 3.10) * 2.9                                  # phách 3: vệt loá chéo quét ngang mặt mực
    Wd = np.array([-.10, .86, .42]) * (1 - p) + np.array([.05 + qx * .62, .62, .70]) * p
    Wd /= np.linalg.norm(Wd)
    Wu = np.cross(Wd, [0, 0, 1])
    Wu /= np.linalg.norm(Wu)
    Wv = np.cross(Wu, Wd)
    ng = np.radians(24) * p
    Wu, Wv = Wu * np.cos(ng) + Wv * np.sin(ng), Wv * np.cos(ng) - Wu * np.sin(ng)
    T.Wd[:], T.Wu[:], T.Wv[:], T.Wa, T.Wb = Wd, Wu, Wv, .50 * (1 - p) + .06 * p, .30 * (1 - p) + 1.3 * p
    sang = 1 + 5.5 * p * (1 - float(sss(ramp(b, 3.35, 3.7))))
    T.Wm[:] = np.array([.95, 1.0, 1.08]) * (2.3 * (1 - p) + 1.15 * p) * sang
    T.am[:] = np.array([.105, .108, .120]) * (1 + .5 * p)
    q = float(sss(ramp(b, 6.6, 7.5)))
    T.ph[:] = np.array([.62, .80, 1.05]) * .62 * (1 - p) + np.array([1.0, .93, .82]) * (.10 + .55 * q) * p
    T.nx[:] = VET
    T.ny[:] = [(-999 if b < k - .055 else 999 if b > k + .8 else 36 + 31 * (1 - np.exp(-max(0, (b - k) * BEAT + .02) / .032))) for k in range(3)]
    T.nw = 7.5
    T.loe[:] = .03 + 4.2 * max(0, xg), 1.5 * float(np.exp(-max(0, xg) / .10))    # tia loé chạy dọc lưỡi thép sau mỗi nhát
    ep, vt = mieng_xoa(f / KH + (b - f / KH) * .45)        # mướp nhoè ít thôi cho thấy thớ
    T.ep[:], T.ma = ep, .80
    T.can = 1 - float(sss(ramp(b, 2.30, 2.62)))            # mảng cận cảnh tan dần vào cả tấm ván khi máy lùi
    _l.moi()
    n = 0
    if b < 2.9:
        w = V._vach(5 + i)
        rong_ = float(np.ptp(w[:, 0])) * .97
        _duc(x, y, z, rong_, 33 + 5 * float(rung(xg, 9, .04)), 2.0 * np.sin(i * 2.4))
        for k in range(i + 1):                             # phoi
            xp = (b - k) * BEAT + .02
            if not 0 < xp < .62:
                continue
            sp = 1 - np.exp(-xp / .032)
            L = max(1.5, 30 * sp)
            xc = xp - .13
            goc = np.array([VET[k], 36 + 31 * sp + .8, -6.5])
            Rq = np.eye(3)
            if xc > 0:                                     # rời ra, bay lên và xoay
                r = np.random.default_rng(k + 4)
                goc = goc + np.array([r.uniform(-60, 20), 170, 215]) * xc + np.array([0, 0, -430]) * xc ** 2
                g = 7.5 * xc
                Rq = np.array([[1, 0, 0], [0, np.cos(g), -np.sin(g)], [0, np.sin(g), np.cos(g)]]) @ np.array([[np.cos(g * .7), 0, np.sin(g * .7)], [0, 1, 0], [-np.sin(g * .7), 0, np.cos(g * .7)]])
            _phoi(L, 7.4, goc, Rq, k)
            _dam(xp, VET[k], k + 30)
        n = 1
    g = giay_do(b, may)
    if g is not None:
        P, c = g
        t = _o_luoi(NY, NX)
        _them(3, P, t, None, c)                            # chiều quấn tam giác cho pháp tuyến mặt lưng
        n = 1
    if vt:
        v, t, nn, c = _xo_muop()
        g = np.radians(vt[2])                              # khúc mướp hơi chếch, lăn nhẹ theo tay
        R = np.array([[np.cos(g), -np.sin(g), 0], [np.sin(g), np.cos(g), 0], [0, 0, 1]])
        _them(4, v @ R.T + np.array([vt[0], vt[1], 1.5]), t, nn @ R.T, c)
        n = 1
    T.luoi, T.giay = n, int(g is not None)
    _l.xong()
    _l.ve3d(C.byref(T), M.W, M.H, spp, s0, f, _p(acc))


def may_x(b):
    i = min(1, max(0, int(np.floor(b))))
    e = b - i
    return VET[0] + (VET[1] - VET[0]) * (i + .30 * e + .70 * float(sss(ramp(e, .34, 1.0))))


def _anh_giay(M, da_in):
    """Ảnh hai mặt giấy: mặt in là chính bản in 2D ở phách 8, mặt lưng là giấy trắng."""
    if not hasattr(M, "g3"):
        import canh1
        k = 2 if M.k > .6 else 1
        m = may_in.May(int(M.W * k), int(M.H * k))
        a = canh1.khung(m, 175)
        m.gop(lambda c, t: None, [0.0], 1, 0)
        b = m.giay(None)
        M.g3 = np.ascontiguousarray(a), np.ascontiguousarray(b[:, ::-1])
    d = van_go()["doc"]
    M.g3d = np.ascontiguousarray(d)
    a, b = M.g3 if da_in else (M.g3[1], M.g3[1])
    _l.dat_anh(_p(a), _p(b), a.shape[1], a.shape[0], _p(M.g3d), d.shape[1], d.shape[0])


def _hien(x):
    """Đường cong phim: tối sâu, sáng dịu."""
    x = np.maximum(x, 0)
    return cl(x * (2.51 * x + .03) / (x * (2.43 * x + .59) + .14))


def khung(M, f, spp=None, luot=None):
    b = f / KH
    van_go()
    _anh_giay(M, b > B_LOT[0] - .05)
    luot = luot or 10
    spp = spp or (3 if b < 2.4 else 2)
    acc = np.zeros((M.H, M.W, 7), np.float32)
    for i in range(luot):
        _khung_phu(M, f, (f + .55 * ((i + .5) / luot - .5)) / FPS, spp, i * spp, acc)
    acc /= luot * spp
    x = acc[..., :3]
    e = float(sss(ramp(b, 7.25, 7.93)))                    # sáng dần về đúng màu bản in
    lo = cv2.resize(np.minimum(x, 4), (M.W // 4, M.H // 4), interpolation=cv2.INTER_AREA)
    toa = .55 * cv2.GaussianBlur(lo, (0, 0), 3.5 * M.k) + .45 * cv2.GaussianBlur(lo, (0, 0), 14 * M.k)
    x = x + (cv2.resize(toa, (M.W, M.H)) - x) * (.10 * (1 - e))
    yy, xx = np.mgrid[0:M.H, 0:M.W].astype(np.float32)
    r2 = ((xx / M.W - .5) ** 2 + ((yy / M.H - .5) * .62) ** 2) * 4
    x = x * (1 - .50 * (1 - e) * ss(cl((r2 - .25) / 1.1)))[..., None]
    y = _hien(x * .92)
    a = acc[..., 6:7]
    y = y * (1 - e * a) + acc[..., 3:6] * e
    y = np.where(y <= .0031308, 12.92 * y, 1.055 * np.power(np.maximum(y, 1e-6), 1 / 2.4) - .055) * 255
    hat = np.random.default_rng(f).normal(0, 1.7, (M.H, M.W, 1)) * (1 - e)
    return np.clip(y + hat + .5, 0, 255).astype(np.uint8)
