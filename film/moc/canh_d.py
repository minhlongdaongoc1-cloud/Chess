"""Ô nhịp 9-11 (17,6-24,2 s): cánh đồng lúa vàng, gió viết chữ; rồi ngọn đồi mở mắt, hoá ra là đầu Poddy khổng lồ giữa biển mây."""
import functools

import cv2
import numpy as np
import skia

import canh_a as A
import hinh as H
import poddy as pd
from chu import grow, line
from dong import cl, inn, keys, mix, out, path, pulse, ramp, ring, smooth, spline, spr, ss, sss
from long import F32, Cam, Frame, Fur, Mesh, env, grid, lin, light, look_at, unit
from nhip import *
from poddy import DEF, body, front, noise3
from poddy_khoi import orient

_c, _n = front(np.array([0.0]), np.array([2.60]))
C, NN = _c[0], _n[0]
TT = unit(np.array([0, NN[2], -NN[1]]))                                   # hướng lên dốc
X1 = np.array([1.0, 0, 0])
VIET = T(9, 3)                                                            # gió bắt đầu viết
XOA = T(10, 4, 1)                                                         # gió xoá chữ
THO = T(10, 1)                                                            # ngọn đồi thở phập phồng: đang ngủ
MAT = (T(11, 1), T(11, 1, 3))                                             # hai mắt mở
LUI = T(11, 2)                                                            # máy quay lùi xa
W0 = .212                                                                 # nửa bề ngang vùng chữ


EF, OF = C + NN * .262 - TT * .300, C + TT * .030                         # chỗ đứng đọc chữ


def camera(t):
    if t < T(9, 2, 3):
        u = ss(ramp(t, DONG - .12, T(9, 2, 3)))
        e = mix(C + NN * .175, EF, u) + NN * .02 * np.sin(np.pi * u)
        o = mix(C - TT * .002, OF, u)
        return dict(eye=e, to=o, fov=mix(30, 40, u), lens=1.0, focus=float(np.linalg.norm(e - C)))
    a = ramp(t, T(9, 2, 3), XOA + .1)
    e, o = EF + X1 * .035 * np.sin(a * 3) - TT * .022 * a + NN * .010 * a, OF
    if t < XOA:
        return dict(eye=e, to=o, fov=40, lens=1.0, focus=float(np.linalg.norm(e - C)))
    # lùi ra theo cấp số nhân: khoảng cách tăng đều theo cảm nhận
    k = keys_log(t)
    to = mix(o, np.array([0, 2.46, .30]), smooth(t, XOA, MAT[0])) if t < LUI else mix(np.array([0, 2.46, .30]), np.array([0, 2.02, 0]), smooth(t, LUI, T(11, 4, 1)))
    d0 = unit(e - o)
    d1 = unit(np.array([0, .10, 1.0]))
    d = unit(mix(d0, d1, smooth(t, XOA, MAT[0] + .05)))
    e = to + d * k
    s = .010 * k * float(ring(t - MAT[0], 9, .1) + ring(t - MAT[1], 9, .1)) + .012 * k * float(ring(t - T(11, 4), 9, .12))
    return dict(eye=e + np.array([0, s, 0]), to=to + np.array([0, s, 0]), fov=mix(40, 30, smooth(t, XOA, T(11, 4))), lens=mix(1.0, 1.6, smooth(t, XOA, LUI)), focus=float(k) - .3)


def keys_log(t):
    ks = [(XOA, .412), (MAT[0], 1.42), (LUI, 1.62), (T(11, 4), 9.3), (NHAY2, 8.9)]
    return float(np.exp(path(t, *[(a, np.log(b)) for a, b in ks], e=lambda x: x * x * (3 - 2 * x))))


L0 = .0100                                                               # chiều dài thân lúa, so với cả người cao 2,9


@functools.lru_cache(None)
def chu_mask():
    """Mặt nạ chữ trong hệ mặt đồi: ngang x, dọc theo dốc; 4 lần 1000 điểm mỗi nửa bề ngang."""
    W, Hh = 2400, 1400
    a = np.zeros((Hh, W), np.uint8)
    sf = skia.Surface.MakeRasterDirect(skia.ImageInfo.Make(W, Hh, skia.kAlpha_8_ColorType, skia.kPremul_AlphaType), a)
    c = sf.getCanvas()
    for s, y in (("cách của", 560), ("thiên nhiên", 1010)):
        L, w = line(s, 385, "Bricolage-800", .012)
        for ch, p, x in L:
            c.save()
            c.translate(W / 2 - w / 2 + x, y)
            c.drawPath(p, skia.Paint(AntiAlias=True))
            c.restore()
    return a.astype(np.float32) / 255


@functools.lru_cache(None)
def dong():
    """Lúa trên đỉnh đầu: dày nhất ở vùng chữ, thưa dần ra xa; bề rộng sợi theo khoảng cách để trên màn hình luôn mảnh."""
    r = np.random.default_rng(31)
    eye = EF
    P, Nn = [], []
    got, n, tot, acc = 0, 860000, 0, 0
    mat = lambda d: cl((.40 / d) ** 2, 0, 2.3) / 2.3                         # mật độ theo khoảng cách tới máy quay lúc đọc chữ
    khuat = lambda p, nn: mix(.40, 1.0, ss(cl((((eye - p) * nn).sum(1) + .50) / .46)))   # sau sống đồi thưa dần, không gãy khúc
    i0 = int(np.argmax((pd.Y_ > 1.30) & (np.arange(len(pd.Y_)) > 300)))
    rr = pd.R_[i0:]
    cdf = np.r_[0, np.cumsum((rr[1:] + rr[:-1]) / 2)]
    while got < n:
        m = 900000
        s = np.interp(r.uniform(0, cdf[-1], m), cdf, pd.S_[i0:])
        th = r.uniform(0, 2 * np.pi, m)
        p, nn = body(th, s)
        d = np.sqrt(((p - eye) ** 2).sum(1))
        w = mat(d) * khuat(p, nn)
        k = r.uniform(size=m) < w
        P.append(p[k])
        Nn.append(nn[k])
        tot += m
        got += k.sum()
    P, Nn = (np.concatenate(x)[:n] for x in (P, Nn))
    dt = 2 * np.pi * cdf[-1] * np.diff(pd.S_[i0:]).mean() * .92 * got / tot   # diện tích có hiệu
    T_ = noise3(P, 9.0, 3) * .5 + [0, -.3, .4]
    t = H.Tam(P, Nn, T_, L0, pd.VANG0, pd.VANG1, wid=1.0, seed=31, lift=1.25, rough=.34, clump=.0022, var=.34, cs=(.15, .6), curl=(.02, .16))
    t.bo = t.u < cl((t.P[:, 1] - 1.42) / .80) ** .8                       # thưa dần xuống ngực, lẫn vào bộ lông thường
    d = np.sqrt(((t.P - eye) ** 2).sum(1))
    kh = khuat(t.P, t.N)
    t.A[:, 1] *= 1.25 * np.maximum(d, .16) / 1483 / kh ** .6                          # 1483: tiêu cự (điểm ảnh) ở góc 40 độ
    t.rho = n * mat(d) * kh / dt
    x, v = t.P[:, 0], (t.P - C) @ TT
    m = chu_mask()
    k = 1200 / W0
    u, w = (x * k + 1200).astype(int), (700 - (v + .012) * k * .92).astype(int)
    ok = (u >= 0) & (w >= 0) & (u < m.shape[1]) & (w < m.shape[0]) & (t.P[:, 2] > 0)
    lay = lambda a: np.where(ok, a[np.clip(w, 0, m.shape[0] - 1), np.clip(u, 0, m.shape[1] - 1)], 0)
    t.m = lay(m)
    t.vien = cl(lay(cv2.GaussianBlur(cv2.dilate(m, np.ones((31, 31), np.uint8)), (0, 0), 7)) - t.m)   # viền quanh nét: lúa tỉa thấp cho chữ sắc
    t.x, t.v = x, v
    t.nz = noise3(t.P, 14.0, 8)
    t.nz2 = noise3(t.P, 60.0, 9)
    return t


def viet(t, x, v):
    """Gió viết: 0 chưa tới, 1 đã rạp; dòng trên trước, dòng dưới sau."""
    ln = v < -.003
    a = np.where(ln, VIET + BEAT, VIET)
    q = (t - a) / BEAT * (2 * W0 + .1) - (x + W0)
    k = cl(q / .022)
    e = (t - XOA) / .42 * (2 * W0 + .16) - (x + W0)
    return k * (1 - cl(e / .05)), np.exp(-(q / .024) ** 2) * (t < a + BEAT + .3) + np.exp(-(e / .05) ** 2) * (t > XOA)


# ------------------------------------------------------------ biển mây, núi
@functools.lru_cache(None)
def _cum():
    r = np.random.default_rng(14)
    P = []
    while len(P) < 1050:
        x, z = r.uniform(-17, 17), r.uniform(-24, 11.5)
        P.append((x, z, r.uniform(.55, 1.15) * (1 + .03 * max(0, -z))))
    P = np.array(P)
    k = np.hypot(P[:, 0], P[:, 1])
    P[:, 2] *= np.clip(k / 1.9, .35, 1)                                    # quanh Poddy thì thấp
    return P


def gon(x, z):
    """Mặt biển mây: vô số cụm tròn chen nhau. Trả về độ cao và pháp tuyến."""
    from scipy.spatial import cKDTree
    c = _cum()
    q = np.stack([x, z], 1)
    d, i = cKDTree(c[:, :2]).query(q, k=9, workers=-1)
    r = c[i, 2]
    y = np.sqrt(np.maximum(r * r - d * d, 0)) * .72
    j = y.argmax(1)
    n = np.arange(len(x))
    r, y, i = r[n, j], y[n, j], i[n, j]
    N = unit(np.stack([x - c[i, 0], np.maximum(y, .02) / .72 ** 2, z - c[i, 1]], 1))
    return y, N


REF = lambda t: dict(eye=(0, 2.8, 9.6), to=(0, 1.88, 0), fov=33)
YM = .62


@functools.lru_cache(None)
def may():
    c = Cam(REF, 0, 0, 1920, 1080)
    a = dict(y=YM, rough=.8, var=.08, w=1.75, lift=.9, curl=(.5, 1.3))
    t = [H.tham(c, 430000, 5, .100, lin("#A593D2"), lin("#FFF4EC"), far=34.0, **a),
         H.tham(Cam(lambda q: dict(eye=(0, 1.75, 11.2), to=(0, 1.47, 0), fov=32), 0, 0, 1920, 1080), 130000, 6, .100, lin("#A593D2"), lin("#FFF4EC"), far=6.5, **a)]   # phần sát ống kính khi máy lùi ở cảnh sau
    t[0].cl, t[1].cl = t[0].cl, t[1].cl + t[0].n
    for k in ("P", "N", "D", "ln", "A", "u", "C0", "C1", "cl"):
        setattr(t[0], k, np.concatenate([getattr(t[0], k), getattr(t[1], k)]))
    t = t[0]
    t.n = len(t.P)
    y, N = gon(t.P[:, 0], t.P[:, 2])
    t.P[:, 1] += y - .30
    t.N = N
    r = np.random.default_rng(15)
    t.D = unit(N * .9 + unit(r.normal(size=N.shape)) * .75)
    d = np.sqrt(((t.P - c.eye) ** 2).sum(1))
    t.ln = t.ln * cl(d / 9.0, .6, 2.2)
    return t


@functools.lru_cache(None)
def nen_may():
    u, v = np.meshgrid(np.linspace(-1, 1, 260), np.linspace(0, 1, 300), indexing="ij")
    z = 10.4 - 35 * v ** 1.6
    x = u * (6.5 + (10.4 - z) * .72)
    y, N = gon(x.ravel(), z.ravel())
    P = np.stack([x.ravel(), YM + y - .30, z.ravel()], 1) - N * .012
    return P, orient(P, grid(260, 300), N), N


DOI = ((-3.5, -2.0, 1.75, 1.75), (3.9, -2.9, 2.05, 1.95), (-7.0, -5.6, 2.55, 2.5), (7.9, -6.6, 2.75, 2.7), (-2.6, -8.6, 2.25, 2.4), (10.6, -2.4, 1.80, 1.8), (-10.2, -1.9, 1.95, 1.9), (3.0, -12.5, 2.85, 3.2), (14.0, -11.0, 3.1, 3.4), (-13.5, -11.5, 3.2, 3.5), (-5.8, -16.5, 2.9, 3.4))
BAC = .115                                                              # độ cao một bậc ruộng


def doi(i, th, q):
    """Đồi ruộng bậc thang thứ i: q từ 0 (đỉnh) tới 1 (chân). Trả về điểm và số thứ tự bậc (số lẻ: bờ ruộng)."""
    x, z, h, w = DOI[i]
    f = np.random.default_rng(50 + i).uniform(0, 6.28, 4)
    n = round(h / BAC)
    k = (1 - q ** 2.3 * (1 + .10 * np.sin(th + f[3]) * (1 - q))) * n        # vòm tròn: đỉnh thoải, chân dốc, hoà với dáng đầu Poddy
    a = np.floor(k)
    e = k - a
    y = BAC * (a + ss(cl(e / .20)))
    r = q * w * (1 + .13 * np.sin(2 * th + f[0] + q * 1.3) + .09 * np.sin(3 * th + f[1] - q * 2.1) + .05 * np.sin(5 * th + f[2] + q * 3) + .025 * np.sin(9 * th + f[3] - q * 5))
    return np.stack([x + r * np.cos(th), y, z + r * np.sin(th)], -1), a, e < .20


@functools.lru_cache(None)
def ruong():
    """Mọi ngọn đồi: [(bộ lúa, đỉnh lưới, tam giác, màu lưới)] và nhà, cây."""
    lua = np.array([lin(c) for c in ("#F2B02A", "#F8CB4C", "#E39A1C", "#C6C23E", "#F5BE36", "#9DBB3C", "#FBD768")])
    out, cay, nha = [], [], []
    for i, (x, z, h, w) in enumerate(DOI):
        r = np.random.default_rng(70 + i)
        n = round(h / BAC)
        mau = lua[r.integers(0, 7, n + 1)] * r.uniform(.85, 1.1, (n + 1, 1))
        m = 46000
        th, q = r.uniform(0, 2 * np.pi, m), np.sqrt(r.uniform(0.0004, 1, m))
        P, a, bo = doi(i, th, q)
        e = 4e-3
        A, B = doi(i, th + e, q)[0] - P, doi(i, th, q + e * .5)[0] - P
        N = unit(np.cross(A, B))
        N *= np.where(N[:, 1:2] < 0, -1, 1)
        c = mau[a.astype(int).clip(0, n)]
        c0, c1 = c * [.62, .50, .35], c * 1.05
        c0[bo], c1[bo] = lin("#2C5A1C"), lin("#7FA838")
        d = np.hypot(x, z - 9)
        t = H.Tam(P, unit(N + [0, 1.2, 0]), r.normal(size=N.shape), np.where(bo, .034, .088), c0, c1, wid=.0054 * d / 11, seed=70 + i, lift=1.3, rough=.4, var=.22, clump=.02)
        nq = (n * 5) + 1
        g, k = np.meshgrid(np.linspace(0, 2 * np.pi, 120, endpoint=False), np.sort(np.r_[np.linspace(1e-3, 1, n * 3), 1 - (np.arange(n) + .001) / n, 1 - (np.arange(n) + .199) / n]).clip(1e-3, 1), indexing="ij")
        V, av, bv = doi(i, g.ravel(), k.ravel())
        C = mau[av.astype(int).clip(0, n)] * [.70, .58, .38]
        C[bv] = lin("#3A6A22")
        out.append((t, V, orient(V, grid(120, k.shape[1], True), np.tile([[0, 1.0, 0]], (len(V), 1)) + unit(V - [x, 0, z]) * .3), C))
        for _ in range(16):
            cay.append(doi(i, r.uniform(0, 6.28), np.array(r.uniform(.15, .8)))[0])
        if i in (0, 1, 2, 5, 6):
            for _ in range(2 if i < 2 else 1):
                a0 = r.uniform(.7, 2.4)
                nn = 1 - (np.floor((1 - r.uniform(.30, .62)) * n) + .60) / n
                nha.append((doi(i, a0, np.array(nn))[0], r.uniform(-.6, .6), r.uniform(.8, 1.1)))
    r = np.random.default_rng(81)
    C = np.array(cay)
    M = 90
    N = unit(r.normal(size=(len(C) * M, 3)) + [0, .5, 0])
    sz = np.repeat(r.uniform(.035, .075, len(C)), M)
    P = np.repeat(C, M, 0) + N * sz[:, None] * .5 + np.array([0, 1, 0]) * sz[:, None] * .9
    t = H.Tam(P, N, N, sz * .8, lin("#0C3A1C"), lin("#4F9B3A"), wid=.007, seed=81, sort=False, lift=1.6, rough=.2, cs=(0, .01))
    return out, t, nha


def _nha(o, a, k):
    """Nhà sàn tí hon: thân gỗ, mái dốc."""
    k = .062 * k
    c, s = np.cos(a), np.sin(a)
    R = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]]) * k
    B = np.array([[x, y, z] for y in (.15, .95) for x, z in ((-1, -.7), (1, -.7), (1, .7), (-1, .7))], float)
    Bi = np.array([[0, 5, 1], [0, 4, 5], [1, 6, 2], [1, 5, 6], [2, 7, 3], [2, 6, 7], [3, 4, 0], [3, 7, 4]])
    M = np.array([[-1.3, .85, -1.05], [1.3, .85, -1.05], [1.3, .85, 1.05], [-1.3, .85, 1.05], [-.85, 1.9, 0], [.85, 1.9, 0]], float)
    Mi = np.array([[0, 4, 5], [0, 5, 1], [2, 5, 4], [2, 4, 3], [0, 3, 4], [1, 5, 2]])
    f = lambda V, I, col: Mesh((V @ R.T + o)[I].reshape(-1, 3), np.arange(len(I) * 3).reshape(-1, 3), lin(col), two=1.0, occ=2.0, sheen=0.0, wrap=.5)
    return [f(B, Bi, "#6B4326"), f(M, Mi, "#9A4A2C")]


def lights(t):
    """Mặt trời ở sau lưng đồi; phía trước là ánh trời dịu."""
    w = smooth(t, XOA, T(11, 4))
    ls = [light(unit(np.array([-.62, .52, .58])), (1.0, .76, .52), mix(1.25, 2.3, w), vol=0, k=.9), light(unit(np.array([.34, .30, -.89])), (1.0, .56, .20), mix(7.0, 5.6, w), vol=1, k=.55, wrap=.2), light((.85, .25, .45), (.50, .55, 1.0), .45, k=0)]
    en = env(sky=mix((.36, .34, .58), (.46, .44, .70), w), gnd=mix((.30, .12, .04), (.42, .32, .34), w), fill=(.045, .03, .04), fog=(1.50, .70, .60), fogk=mix(.42, .030, smooth(t, XOA - .1, MAT[0])), fog0=mix(.46, 9.5, smooth(t, XOA - .1, MAT[0])), aok=.6)
    return ls, en, w


def sky(t, cam, hz=None):
    """Bình minh: chân trời cam, mặt trời lấp ló bên phải; hz: đường chân trời biểu kiến (điểm ảnh)."""
    y, x = np.mgrid[0:cam.H, 0:cam.W].astype(np.float32)
    v = (hz - y) / cam.H
    h = cl(v / .44)
    a, b, c = np.array([2.4, 1.10, .38]), np.array([1.35, .36, .44]), np.array([.08, .13, .82])
    k = cl(h * 1.75)[..., None]
    q = cl((h - .30) / .62)[..., None]
    im = mix(mix(a, b, k ** .75), c, q ** .85)
    sx, sy = cam.W * .5 + cam.H * .44, hz - cam.H * .035
    r = np.hypot(x - sx, y - sy) / cam.H
    im = im + (np.exp(-r * 4.6) * 2.2 + np.exp(-(r / .055) ** 4) * 9.0)[..., None] * np.array([1.0, .70, .42])
    return im.astype(np.float32)


# ------------------------------------------------------------ cò bay
def co_bay(t, cam):
    out = []
    P = np.array([[0, 0, .5], [.03, .02, .1], [-.03, .02, .1], [0, .03, -.3], [.06, 0, .15], [.06, 0, -.10], [.55, 0, -.02], [1.0, 0, -.22], [-.06, 0, .15], [-.06, 0, -.10], [-.55, 0, -.02], [-1.0, 0, -.22], [.02, .0, .1], [-.02, 0, .1], [.02, 0, -.75], [-.02, 0, -.75]], float)
    I = np.array([[0, 1, 2], [1, 3, 2], [4, 6, 5], [5, 6, 7], [8, 9, 10], [9, 11, 10], [12, 14, 13], [13, 14, 15]])
    r = np.random.default_rng(3)
    u = (t - T(9, 1, 4)) / 4.0
    if not 0 < u < 1:
        return []
    M = look_at(EF, OF)[:, :3]                                              # đặt theo màn hình lúc đọc chữ
    f = 540 / np.tan(np.radians(20))
    for i in range(7):
        k = (i + 1) // 2 * (-1 if i % 2 else 1)
        sc = .0250 * (1 - .06 * abs(k))
        ph = t * 2 * np.pi / BEAT + abs(k) * .8
        Q = P.copy()
        Q[[6, 10], 1] += .42 * np.sin(ph)
        Q[[7, 11], 1] += .95 * np.sin(ph - .6)
        Q[[7, 11], 0] *= 1 - .18 * np.abs(np.sin(ph - .6))
        z = .50 * 4.2 ** u
        px, py = 960 + (1435 - 960) * u ** .55 - (1 - u) ** 1.3 * 1150 - abs(k) * 46 / z, 268 + 24 * np.sin(u * 3) + k * 17 / z + 5 * np.sin(ph + 2)
        o = EF + np.array([(px - 960) / f, (540 - py) / f, 1.0]) * z @ M
        d = unit(np.array([.55, .12, .82]) @ M)
        s = unit(np.cross(np.array([.0, 1, -.25]) @ M, d))
        Q = o + sc * (Q[:, :1] * s + Q[:, 1:2] * np.cross(d, s) + Q[:, 2:] * d)
        out.append(Mesh(Q, I, lin("#FFFFFF"), two=1.0, emis=.55, occ=0.0, sheen=0.0))
    return out


# ------------------------------------------------------------ Poddy khổng lồ
def pose(t):
    eL, eR = (float(spr(t - q, 3.6, .28)) if t > q else 0.0 for q in MAT)
    g = path(t, (MAT[1] + .12, (0, .02)), (MAT[1] + .22, (.34, .05)), (LUI - .06, (.34, .05)), (LUI + .04, (-.30, .02)), (T(11, 3), (-.30, .02)), (T(11, 3) + .12, (0, -.06)), (T(11, 4), (0, -.06)), (T(11, 4) + .1, (0, .30)), (T(11, 4, 3), (0, .30)), (T(11, 4, 3) + .1, (0, .02)))
    p = dict(eL=eL, eR=eR, gL=(g[0] + .02, g[1]), gR=(g[0] - .02, g[1]), mouth=float(spr(t - T(11, 2, 3), 4, .5)) if t > T(11, 2, 3) else 0.0, tongue=float(spr(t - T(11, 3, 3), 3.4, .26)) if t > T(11, 3, 3) else 0.0)
    cy = T(11, 4)
    p["crown"] = float(spr(t - cy + .04, 3.4, .30)) if t > cy - .04 else 0.0
    p["ctilt"] = .20 * float(ring(t - cy, 4, .16))
    p["lid"] = 1 - .92 * (float(pulse(t - T(11, 1, 4) - .07, .035, .05)) + float(pulse(t - T(11, 3) - .06, .035, .05)))
    br = float(smooth(t, T(11, 3, 3), NHAY2 - .05))                        # hít vào thật sâu
    p["q"] = .045 * br + .05 * float(ring(t - MAT[0], 3, .2)) - .05 * float(pulse(t - cy, .03, .1))
    if THO < t < MAT[0]:
        p["q"] += .0075 * (.5 - .5 * np.cos(2 * np.pi * (t - THO) / (2 * BEAT)))
    p["bulge"] = .07 * br
    a = -.95 + .55 * br
    p["aL"] = p["aR"] = (a, .25, .1)
    p["wag"] = .3 * float(ring(t - T(11, 3, 3), 3.4, .25))
    p["roll"] = .03 * np.sin(t * 2.2) * smooth(t, LUI, T(11, 4))
    return p


def draw(t, sh, W, Ht):
    pod = A.data()[2]
    cam = Cam(camera, t, sh, W, Ht)
    ls, en, wd = lights(t)
    k = 1.0 if t < XOA else keys_log(t) / .40
    near = t < MAT[0] - .02
    if near:
        f = Frame(cam, ls, en, C + TT * .06, float(min(.42 * max(k, 1.0) ** .8, 1.2)), float(min(.42 * k ** .8, 1.2)), res=448, nz=90)
    else:
        q = smooth(t, MAT[0], T(11, 4))
        f = Frame(cam, ls, en, mix(np.array([0, 2.4, 0]), np.array([0, 1.3, -.4]), q), float(mix(1.2, 5.2, q)), float(mix(1.2, 4.0, q)), res=400, nz=90)
    d = dong()
    full = lambda q: {**DEF, **pose(q)}
    # chiều dài sợi: trên màn hình gần như không đổi trong lúc lùi, tới khi thành lông thật
    L = min(.165, L0 * max(k, 1.0) ** 1.0)
    gl = L / L0
    hd = 1 - smooth(t, T(11, 3), T(11, 4))                                # nhường dần cho bộ lông thường
    if hd > .01:
        m, fr = viet(t, d.x, d.v)
        m, vi = m * d.m, m * d.vien
        P0 = d.P
        p = full(t)
        a, b = full(t - sh / 2), full(t + sh / 2)
        if t > THO:
            P, V = pd.deform(P0, p), pd.deform(P0, b) - pd.deform(P0, a)
        else:
            P, V = P0, None
        wv = .5 + .5 * np.sin(d.x * 21 - t * 5.2 + d.nz[:, 0] * 2.2 + d.v * 9)
        wv = wv * (.5 + .5 * np.sin(d.v * 17 + t * 2.1 + d.nz[:, 1] * 2))
        am = mix(1.0, .25, smooth(t, XOA, MAT[0]))
        F = X1 * ((.25 + 1.15 * wv) * am * (1 - m) * (1 - .8 * vi) + 2.4 * fr)[:, None] - d.N * (.35 * fr)[:, None] + d.nz2 * .22
        F += (X1 * 1.5 - TT * 2.2 - NN * 1.5) * m[:, None]                 # lúa rạp xuống theo nét chữ
        F[:, 1] -= .5 * smooth(t, XOA, LUI)
        c0, c1 = d.C0, d.C1
        x = m[:, None]
        c0, c1 = c0 * (1 - x) + lin("#FFE9BC") * x, c1 * (1 - x) + lin("#FFFBF0") * x
        c0, c1 = c0 * (1 - .30 * vi[:, None]), c1 * (1 - .22 * vi[:, None])
        g = np.full(d.n, gl) * hd * (1 - .38 * m - .50 * vi)
        ez = np.zeros(d.n)
        for i, (ex, ey, er) in enumerate(pd.EYES):                          # rẽ ra chỗ hai con mắt
            c = front(np.array([ex]), np.array([ey]))[0][0]
            q = np.sqrt(((P0 - c) ** 2).sum(1)) / er
            e = pose(t)["eL" if i == 0 else "eR"]
            g *= 1 - (q < .96) * min(1, 1.6 * e)
            ez += np.exp(-((q - 1) / .3).clip(0) ** 2) * min(e, 1)
        px = cam.f / np.maximum(((P - cam.eye) ** 2).sum(1) ** .5, .05)      # tỉa bớt khi ra xa, sợi còn lại to lên để vẫn kín
        kq = cl(px * px * .42 * (1080 / Ht) ** 2 / d.rho, .004, 1)
        A8 = d.A[:, 6] < kq
        o = d.fur(P=P, V=V, g=g * A8 * (d.bo if t > XOA else 1), F=F, color=(c0, c1), glow=.16 * m + .25 * fr, ks=.16, ks2=.34, gloss=34.0, tt=1.7, root=.42, K=6)
        o.A[:, 1] *= mix(1.8, 1.0, smooth(t, DONG, DONG + .35)) / np.maximum(kq, .02) ** .92 * (1 + 1.0 * m)
        f.add(o, step=5)
    if t > XOA - .02:
        lf = float(min(1.0, L / .165)) * (1.0 if t > MAT[0] else .5)
        g = np.full(pod.m, lf)
        if hd > .01:                                                       # đỉnh đầu đã có lúa: lông thường mọc thay dần
            y = pod.rest(DEF)[0][:, 1]
            g *= 1 - hd * (pod.A[:, 6] < cl((y - 1.42) / .80) ** .8)
        f.add(pod.fur(pose, t, sh, length=g, wind=lambda P, q: np.array([.25, 0, 0]) * np.sin(P[:, 1:2] * 3 - q * 4)), *pod.kh.solids(full, t, sh))
    else:
        P, I = _da()
        f.add(Mesh(pd.deform(P, full(t)) if t > THO else P, I, pd.VANG0 * .75, sheen=0.0, spec=0.0, occ=5.0))
    if t < T(11, 1):
        f.add(*co_bay(t, cam), shadow=False)
    far = t > MAT[0] - .3
    if far:
        world(f, t, sh, cam)
    f.build()
    hz = lerp_hz(t, cam)
    q = None
    bg = sky(t, cam, hz)
    if far:
        q = cam.ground(YM - .25)
        bg = np.where(q[..., None] > .02, np.array([.62, .50, .84], np.float32), bg)
        q = np.where(q > .02, q, 0)
    im = f.render(bg, q, N=samples(t), seed=int(t * 600))
    return im, dict(ev=1.0, bloom=.10, vig=.24, sat=1.05)


def lerp_hz(t, cam):
    """Chân trời biểu kiến: lúc đầu là sống đồi, sau là chân trời thật của biển mây."""
    s = np.linspace(pd.S_[420], pd.S_[-1], 160)
    P = np.concatenate([body(np.full(160, a), s)[0] for a in (np.pi / 2, -np.pi / 2)])
    q = cam.px(P)
    a = q[q[:, 2] > .02][:, 1].min()
    g = cam.cy + cam.f * np.tan(np.arcsin(np.clip(cam.M[2, 1], -1, 1)))
    return float(mix(a, g, smooth(t, XOA, LUI)))


def world(f, t, sh, cam, tan=0.0):
    """Biển mây và núi; tan > 0: mây bị thổi dạt ra."""
    c = may()
    w = np.stack([.25 * np.sin(c.P[:, 2] * 2 + t * 1.4), .12 * np.cos(c.P[:, 0] * 2 + t), .2 * np.sin(c.P[:, 0] * 1.5 - t * 1.2)], 1)
    P = c.P + np.array([0, .05, 0]) * np.sin(t * 1.3 + c.P[:, :1] * .8)
    f.add(c.fur(P=P, F=w * .6, kd=1.0, ks=.02, ks2=.10, tt=.8, root=.7))
    mp, mi, mn = nen_may()
    f.add(Mesh(mp + np.array([0, .05, 0]) * np.sin(t * 1.3 + mp[:, :1] * .8), mi, lin("#B7A8DC"), N=mn, sheen=.1, spec=0.0, wrap=.5, occ=1.6))
    lua, cay, nha = ruong()
    for tam, V, I, C in lua:
        f.add(tam.fur(t=t, sh=sh, F=np.array([.35, -.1, .1]) * (.5 + .5 * np.sin(tam.P[:, :1] * 3 + tam.P[:, 2:] * 1.3 - t * 4)), ks=.12, tt=1.5, K=5), Mesh(V, I, C, sheen=0.0, spec=0.0, wrap=.5, occ=2.0))
    f.add(cay.fur(t=t, sh=sh, K=5), *[m for q in nha for m in _nha(*q)])


@functools.lru_cache(None)
def _da():
    th, s = np.meshgrid(np.linspace(0, 2 * np.pi, 160, endpoint=False), np.linspace(pd.S_[300], pd.S_[-1] - 1e-4, 120), indexing="ij")
    P, N = body(th.ravel(), s.ravel())
    I = grid(160, 120, True)
    return P - N * .0008, orient(P, I, N)


def samples(t):
    return 12


def text(c, t):
    grow(c, t, "Nature’s Way nghĩa là", 960, 168, 78, T(9, 2, 1), T(10, 3, 3), lag=.016, out=.12)
