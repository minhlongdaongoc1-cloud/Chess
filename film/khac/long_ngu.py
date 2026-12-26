"""Cá chép và rồng trên cùng một xương sống: vảy kiểu cá chép Đông Hồ, đầu rồng nhìn nghiêng, đúng 120 vây lưng (mỗi vây một năm).

Xương sống là dãy điểm từ đầu (0) tới đuôi. m(u) = 0 là cá, 1 là rồng; có thể chuyển dần dọc thân.
Trục riêng ở mỗi điểm: a dọc thân (về phía đuôi), v ngang thân (dương = phía lưng).
"""
import numpy as np

from may_in import DIEP, GIAY, HOE, LUC, SON, THAN


def tron_kin(p, k=5):
    """Đường cong kín trơn qua các điểm (Catmull-Rom)."""
    p = np.asarray(p, float)
    a, b, c, d = np.roll(p, 1, 0), p, np.roll(p, -1, 0), np.roll(p, -2, 0)
    t = (np.arange(k) / k)[None, :, None]
    q = .5 * (2 * b[:, None] + (c - a)[:, None] * t + (2 * a - 5 * b + 4 * c - d)[:, None] * t ** 2 + (3 * b - a - 3 * c + d)[:, None] * t ** 3)
    return q.reshape(-1, 2)


def tron_ho(p, k=8):
    p = np.asarray(p, float)
    e = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    a, b, c, d = e[:-3], e[1:-2], e[2:-1], e[3:]
    t = (np.arange(k) / k)[None, :, None]
    q = .5 * (2 * b[:, None] + (c - a)[:, None] * t + (2 * a - 5 * b + 4 * c - d)[:, None] * t ** 2 + (3 * b - a - 3 * c + d)[:, None] * t ** 3)
    return np.vstack([q.reshape(-1, 2), p[-1:]])


def _phap(q, kin):
    t = np.roll(q, -1, 0) - np.roll(q, 1, 0) if kin else np.gradient(q, axis=0)
    t = t / np.maximum(np.hypot(t[:, 0], t[:, 1]), 1e-9)[:, None]
    return np.stack([-t[:, 1], t[:, 0]], 1)


def vien(q, day, seed=0, lac=.28, kin=True):
    """Nét viền quanh đa giác: hai mép có độ dày xê dịch cố định theo đỉnh (không nhấp nháy khi hình đổi dáng)."""
    r = np.random.default_rng(seed)
    n = _phap(q, kin)
    a, b = (day * .5 * (1 + lac * r.uniform(-1, 1, len(q))) for _ in range(2))
    if kin:
        return [(q + n * a[:, None]).astype(np.float32), (q - n * b[:, None]).astype(np.float32)]
    return [np.vstack([q + n * a[:, None], (q - n * b[:, None])[::-1]]).astype(np.float32)]


def dai(q, w0, w1=0.0, giua=None):
    """Dải thuôn dọc đường q: nửa bề rộng w0 -> w1 (giua: nửa bề rộng ở giữa)."""
    n = _phap(q, False)
    s = np.linspace(0, 1, len(q))
    w = np.interp(s, [0, .5, 1], [w0, (w0 + w1) / 2 if giua is None else giua, w1])[:, None]
    return np.vstack([q + n * w, (q - n * w)[::-1]])


class Than:
    """Khung toạ độ dọc thân."""

    def __init__(s, P, w, lung=1):
        s.P = np.asarray(P, float)
        d = np.r_[0, np.cumsum(np.hypot(*np.diff(s.P, axis=0).T))]
        s.d, s.L, s.lung = d, d[-1], lung
        t = np.gradient(s.P, axis=0)
        t /= np.maximum(np.hypot(*t.T), 1e-9)[:, None]
        s.t = t
        s.n = np.stack([-t[:, 1], t[:, 0]], 1) * lung
        s.w = np.asarray(w, float)

    def rong(s, a):
        return np.interp(a, s.d, s.w)

    def __call__(s, a, v):
        """(a, v) -> toạ độ. Ra ngoài hai đầu thì kéo thẳng theo tiếp tuyến."""
        a, v = np.asarray(a, float), np.asarray(v, float)
        c = np.clip(a, 0, s.L)
        f = lambda X: np.stack([np.interp(c, s.d, X[:, i]) for i in (0, 1)], -1)
        return f(s.P) + f(s.t) * (a - c)[..., None] + f(s.n) * v[..., None]

    def goc(s, a):
        """Ma trận 2x2 (cột: hướng về đầu, hướng lưng) và gốc tại a."""
        t, n, p = (np.array([np.interp(a, s.d, X[:, i]) for i in (0, 1)]) for X in (s.t, s.n, s.P))
        t, n = -t / np.hypot(*t), n / np.hypot(*n)
        return np.stack([t, n], 1), p


def song(goc, huong, L, n=160, bien=0.0, so=1.0, pha=0.0, dau=.25):
    """Xương sống thẳng có sóng: đầu ở goc, hướng đầu huong (độ); biên độ tăng dần về đuôi."""
    g = np.radians(huong)
    t, v = np.array([-np.cos(g), -np.sin(g)]), np.array([np.sin(g), -np.cos(g)])
    s = np.linspace(0, 1, n)
    a = bien * (dau + (1 - dau) * s ** 1.2) * np.sin(2 * np.pi * (so * s) - pha)
    a -= a[0]
    return np.asarray(goc, float) + s[:, None] * L * t + a[:, None] * v


def theo_duong(C, q, L, n=400, bien=0.0, buoc=520.0, pha=0.0):
    """Thân trườn theo đường C (điểm dày): đầu ở quãng q (điểm ảnh), thân kéo dài L về phía sau, uốn sóng bước buoc."""
    C = np.asarray(C, float)
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(C, axis=0).T))]
    a = q - np.linspace(0, L, n)
    f = lambda x: np.stack([np.interp(x, d, C[:, i]) for i in (0, 1)], 1)
    p = f(np.clip(a, 0, d[-1]))
    t0 = (C[1] - C[0]) / np.hypot(*(C[1] - C[0]))
    p += np.minimum(a, 0)[:, None] * t0
    t = np.gradient(p, axis=0)
    t /= np.maximum(np.hypot(*t.T), 1e-9)[:, None]
    k = bien * np.sin(2 * np.pi * a / buoc - pha) * np.clip((q - a) / (buoc * .7), 0, 1)
    return p + np.stack([-t[:, 1], t[:, 0]], 1) * k[:, None]


def be_ngang_ca(n=160, W=1.0):
    s = np.linspace(0, 1, n)
    return W * np.interp(s, [0, .06, .16, .32, .5, .7, .86, 1], [.70, .84, .97, 1, .90, .60, .30, .22])


def be_ngang_rong(n=400, W=1.0, duoi=.5):
    s = np.linspace(0, 1, n)
    return W * np.minimum(np.interp(s, [0, .04, .12, .4, 1], [.80, .84, 1, .95, .62]), np.interp(s, [0, 1 - duoi * .5, 1], [1, 1, .10]))


def _vay(B, a0, a1, y0, y1, lan, mau, mau2, T, day=2.2, tu=0):
    """Vảy hình cầu vồng xếp mái ngói trong dải y0..y1 (tỉ lệ nửa bề rộng), lan: số làn."""
    a, k, ngoai, trong = a0, tu, [], []
    g = np.linspace(-np.pi / 2, np.pi / 2, 9)
    while a < a1:
        w = B.rong(a)
        b = w * (y1 - y0) / lan
        r = b * .60
        for j in range(lan + 1):
            y = w * y0 + b * (j + (.5 if k % 2 else 0))
            if y < w * y0 + b * .12 and y0 > -.99 or y > w * y1 + b * .05:
                continue
            f = 1.0
            C, S = np.cos(g), np.sin(g)
            q = np.concatenate([np.stack([a + r * C * 1.12, y + r * S * .92], 1), np.stack([a + r * .60 * C[::-1] * 1.12, y + r * .60 * S[::-1] * .92], 1)])
            ngoai.append(q)
            trong.append(np.stack([a + r * .36 * C * 1.12, y + r * .36 * S * .92], 1))
        a += b * .80
        k += 1
    if not ngoai:
        return
    for ds, m in ((ngoai, mau), (trong, mau2)):
        X = np.array(ds)
        Y = np.clip(X[..., 1], -np.interp(X[..., 0], B.d, B.w) * .985, np.interp(X[..., 0], B.d, B.w) * .985)
        Q = B(X[..., 0], Y).astype(np.float32)
        T.da(list(Q), m, T.cao_, T.tuoi_)


def _hinh(T, q, k, day=4.0, seed=0, vk=THAN):
    T.da([q.astype(np.float32)], k, T.cao_, T.tuoi_)
    if day > 0:
        T.da(vien(q, day, seed), vk, T.cao_, T.tuoi_)


def _loc(goc, huong, dai_, w, cong=.6, song_=.25, pha=0.0, n=14, k=1.6):
    """Một lọn lửa/bờm: từ goc theo hướng huong (rad), cong dần, đuôi nhọn."""
    s = np.linspace(0, 1, n)
    g = huong + cong * s + song_ * np.sin(s * np.pi * k - pha) * s
    st = dai_ / (n - 1)
    p = np.asarray(goc, float) + np.vstack([[0, 0], np.cumsum(np.stack([np.cos(g), np.sin(g)], 1)[:-1] * st, 0)])
    return dai(p, w, 0, w * .82)


# ---------------------------------------------------------------- cá
def ca(T, P, W, pha=0.0, lung=1, mau=(DIEP, DIEP), quay=0.0, day=None, vay_lung=1.0, cao=0, tuoi=0, mat=0.0):
    """Cá chép kiểu Đông Hồ: đầu nhìn từ trên (hai mắt), vây lưng hoè, đuôi son. W: nửa bề rộng thân."""
    T.cao_, T.tuoi_ = cao, tuoi
    B = Than(P, be_ngang_ca(len(P), W), lung)
    L = B.L
    dd = W * .075 if day is None else day
    # đuôi: hai thuỳ son kẻ hoè
    E, e = B.goc(L)
    f = lambda q: np.asarray(q, float) @ (E * W).T + e
    v = .22 * np.sin(pha)
    for s in (1, -1):
        q = tron_kin([(.25, .10 * s), (-.35, .34 * s), (-1.0, .95 * s + v), (-1.75, 1.42 * s + 1.6 * v), (-2.05, 1.30 * s + 1.8 * v), (-1.70, .72 * s + 1.3 * v), (-1.25, .16 * s + v), (-.5, 0 * s + .3 * v)], 5)
        _hinh(T, f(q), SON, dd, 11 + s)
        for i, k in enumerate((.28, .50, .72)):
            g = tron_ho([(-.35, .22 * s * (.5 + k)), (-.95, (.25 + .72 * k) * s + v), (-1.62, (.34 + 1.12 * k) * s + 1.55 * v)], 6)
            T.da([dai(f(g), W * .020, W * .030).astype(np.float32)], HOE if i % 2 == 0 else THAN, cao, tuoi)
    # vây bụng và vây ngực
    for a, s, k in ((.27, 1, 1.0), (.27, -1, 1.0), (.62, -1, .62), (.62, 1, .55)):
        E2, e2 = B.goc(a * L)
        w0 = B.rong(a * L) / W
        vy = .28 * np.sin(pha * 1.0 + a * 5 + (0 if s > 0 else 1.2))
        f2 = lambda q: np.asarray(q, float) @ (E2 * W).T + e2
        q = tron_kin([(.16 * k, w0 * .86 * s), (-.10 * k, (w0 + .42 * k) * s), (-.62 * k, (w0 + (.80 + vy) * k) * s), (-1.12 * k, (w0 + (.92 + vy) * k) * s), (-1.02 * k, (w0 + (.52 + vy * .7) * k) * s), (-.50 * k, w0 * .90 * s)], 5)
        _hinh(T, f2(q), SON, dd * .9, 31 + int(a * 10) + s)
        for h in (.3, .55, .8):
            g = np.array([(-.02 * k, (w0 + .05) * s), (-(.35 + .3 * h) * k, (w0 + (.30 + .36 * h + vy * .5) * k) * s), (-(.92 + .06 * h) * k, (w0 + (.42 + .52 * h + vy * .9) * k) * s)])
            T.da([dai(f2(tron_ho(g, 5)), W * .016, W * .024).astype(np.float32)], HOE, cao, tuoi)
    # vây lưng: nêm hoè dài, răng đen
    if vay_lung > 0:
        n = 26
        s = np.linspace(0, 1, n)
        a = L * (.20 + .50 * s)
        h = W * vay_lung * (.92 * (1 - s) ** .75 + .05) * np.minimum(1, s / .05 + .35) * (1 + .05 * np.sin(s * 34 + pha))
        nen = B.rong(a) * .55
        q = np.vstack([B(a, nen), B(a - h * .10 + h * .55, nen + h)[::-1]])
        _hinh(T, q, HOE, dd, 51)
        T.da([dai(B(np.array([x, x + y * .28, x + y * .50]), np.array([z, z + y * .5, z + y * .92])), W * .035, W * .010).astype(np.float32) for x, y, z in zip(a[1:-2:2], h[1:-2:2], nen[1:-2:2])], THAN, cao, tuoi)
    # thân và vảy
    a = np.linspace(0, L, 60)
    q = np.vstack([B(a, B.rong(a)), B(a, -B.rong(a))[::-1]])
    _hinh(T, q, THAN, dd, 3)
    _vay(B, W * .10, L * .99, -1, 1, 6, mau[0], mau[1], T)
    if vay_lung > 0:                                                                        # chân vây lưng nằm trên thân
        s = np.linspace(0, 1, 26)
        a = L * (.20 + .50 * s)
        nen, h = B.rong(a) * .55, W * vay_lung * (.92 * (1 - s) ** .75 + .05) * np.minimum(1, s / .05 + .35) * (1 + .05 * np.sin(s * 34 + pha))
        q = np.vstack([B(a, nen), B(a - h * .10 + h * .55, nen + h)[::-1]])
        _hinh(T, q, HOE, dd, 51)
        T.da([dai(B(np.array([x, x + y * .28, x + y * .50]), np.array([z, z + y * .5, z + y * .92])), W * .035, W * .010).astype(np.float32) for x, y, z in zip(a[1:-2:2], h[1:-2:2], nen[1:-2:2])], THAN, cao, tuoi)
    dau_ca(T, B, W, dd, pha, mau[0], mat)
    return B


def dau_ca(T, B, W, dd, pha=0.0, mau=DIEP, mat=0.0):
    cao, tuoi = T.cao_, T.tuoi_
    E, e = B.goc(0)
    f = lambda q: np.asarray(q, float) @ (E * W).T + e
    for s in (1, -1):                                                                       # nắp mang son
        _hinh(T, f(tron_kin([(.28, .60 * s), (-.10, .98 * s), (-.48, .90 * s), (-.62, .50 * s), (-.42, .30 * s), (-.05, .52 * s)], 4)), SON, dd, 61 + s)
    q = tron_kin([(-.28, .02), (-.16, .62), (.20, .86), (.68, .80), (1.12, .56), (1.38, .26), (1.44, 0), (1.38, -.26), (1.12, -.56), (.68, -.80), (.20, -.86), (-.16, -.62)], 6)
    _hinh(T, f(q), mau, dd * 1.15, 63)
    T.da([dai(f(tron_ho([(-.20, .06), (.3, .10), (.72, .05)], 6)), W * .03, W * .012).astype(np.float32)], THAN, cao, tuoi)
    for s in (1, -1):
        for r, k in ((.255, THAN), (.205, HOE), (.12, THAN)):                               # mắt
            g = np.linspace(0, 2 * np.pi, 18)[:-1]
            T.da([f(np.stack([.52 + r * np.cos(g), .40 * s + r * np.sin(g) * (1 if r > .13 else 1)], 1)).astype(np.float32)], k, cao, tuoi)
        g = np.linspace(0, 2 * np.pi, 9)[:-1]
        T.da([f(np.stack([.56 + .04 * np.cos(g), .44 * s + .04 * np.sin(g)], 1)).astype(np.float32)], DIEP, cao, tuoi)
        T.da([f(np.stack([1.12 + .06 * np.cos(g), .15 * s + .05 * np.sin(g)], 1)).astype(np.float32)], THAN, cao, tuoi)
        q = tron_ho([(1.16, .44 * s), (1.40, .62 * s + .06 * np.sin(pha)), (1.34, .92 * s + .12 * np.sin(pha + 1)), (1.55, 1.18 * s + .2 * np.sin(pha + 2))], 6)
        T.da([dai(f(q), W * .050, W * .008).astype(np.float32)], SON, cao, tuoi)                      # râu
    _hinh(T, f(tron_kin([(1.30, .34), (1.52, .22), (1.62, 0), (1.52, -.22), (1.30, -.34), (1.40, -.12), (1.43, 0), (1.40, .12)], 5)), SON, dd * .8, 67)    # môi


# ---------------------------------------------------------------- rồng
class Duong:
    """Đường bay có bề ngang riêng ở mỗi chỗ (gần thì to, xa thì nhỏ). Đo quãng bằng đơn vị thân: ds / w."""

    def __init__(s, C, w, k=30):
        s.C = tron_ho(C, k)
        n = len(C)
        s.w = np.interp(np.linspace(0, n - 1, len(s.C)), np.arange(n), np.asarray(w, float)) if len(w) == n else np.asarray(w, float)
        d = np.hypot(*np.diff(s.C, axis=0).T)
        s.b = np.r_[0, np.cumsum(d / ((s.w[1:] + s.w[:-1]) / 2))]
        s.B = s.b[-1]

    def khuc(s, dau, dai_, n=420, bien=0.0, buoc=9.0, pha=0.0):
        """Khúc thân từ đơn vị `dau` (đầu rồng) lùi về sau `dai_` đơn vị. Trả về điểm, bề ngang, vị trí theo đơn vị thân."""
        u = np.linspace(0, dai_, n)
        a = np.clip(dau - u, 0, s.B)
        P = np.stack([np.interp(a, s.b, s.C[:, i]) for i in (0, 1)], 1)
        w = np.interp(a, s.b, s.w)
        t0 = s.C[-1] - s.C[-3]
        qua = np.maximum(dau - u - s.B, 0)                                     # bay quá cuối đường: kéo thẳng
        P = P + qua[:, None] * w[:, None] * t0 / max(np.hypot(*t0), 1e-6)
        giu = dau - u >= 0
        if bien:
            t = np.gradient(P, axis=0)
            t /= np.maximum(np.hypot(*t.T), 1e-6)[:, None]
            k = bien * w * np.sin(2 * np.pi * (dau - u) / buoc - pha) * np.clip(u / (buoc * .6), 0, 1) * np.clip((dau - u) / 3, 0, 1)
            P = P + np.stack([-t[:, 1], t[:, 0]], 1) * k[:, None]
        return P[giu], w[giu], u[giu]


def be_day(u, W, U, duoi=.35):
    """Nửa bề rộng thật của thân rồng ở vị trí u (thon ở cổ và đuôi)."""
    s = u / U
    return W * np.minimum(np.interp(s, [0, .03, .10, .4, 1], [.80, .84, 1, .96, .62]), np.interp(s, [0, 1 - duoi, 1], [1, 1, .10]))


def tam_vay(P, W, u, U, i, lung=1, vay=120, vay_cao=1.0, duoi=.35):
    """Giữa vây lưng thứ i (tính từ đuôi: vây i là năm 1906 + i) và bán kính tô kín quanh đó."""
    w = be_day(u, W, U, duoi)
    B = Than(P, w, lung)
    v = U - (i + .5) * U / vay
    x, ww, wn = float(np.interp(v, u, B.d)), float(np.interp(v, u, W)), float(np.interp(v, u, w))
    b, h = U / vay * ww, min(U / vay * 1.9, 1.0) * ww * vay_cao * (.45 + .55 * wn / ww)
    return B(np.array([x + b * .05]), np.array([wn * .97 + h * .30]))[0], b * .25


def rong(T, P, W, u=None, U=None, pha=0.0, lung=1, vay=120, vay_mau=None, chan=(.20, .27, .62, .69), cao=0, tuoi=0, ha=.5, dau=True, duoi=.35, loc=None, vay_cao=1.0, dau_ty=1.0, lan=4, day=.085, mau=(HOE, SON),
         bong=GIAY, halo=0.0):
    """Rồng. P: xương sống từ đầu tới đuôi; W: nửa bề ngang (số hoặc theo điểm); u: vị trí theo đơn vị thân, U: cả thân dài bao nhiêu đơn vị.
    Đúng `vay` vây lưng chia đều trên cả thân. loc: [(u0, u1)] chỉ vẽ các đoạn này (luồn trước/sau). halo: viền giấy quanh thân (điểm ảnh)."""
    T.cao_, T.tuoi_ = cao, tuoi
    n = len(P)
    if n < 8:
        return None
    W = np.full(n, float(W)) if np.isscalar(W) else np.asarray(W, float)
    if u is None:
        d = np.hypot(*np.diff(P, axis=0).T)
        u = np.r_[0, np.cumsum(d / ((W[1:] + W[:-1]) / 2))]
    U = u[-1] if U is None else U
    w = be_day(u, W, U, duoi)
    B = Than(P, w, lung)
    A = lambda v: np.interp(v, u, B.d)                                        # đơn vị thân -> điểm ảnh dọc thân
    WW = lambda v: np.interp(v, u, W)
    doan = [(0, u[-1])] if loc is None else [(max(0, a), min(u[-1], b)) for a, b in loc if a < u[-1]]
    het = u[-1] >= U - 1e-3
    if halo:
        for a0, a1 in doan:
            a = np.linspace(A(a0), A(a1), max(8, int((a1 - a0) * 3)))
            T.da([np.vstack([B(a, B.rong(a) + halo), B(a, -B.rong(a) - halo)[::-1]]).astype(np.float32)], bong, cao, 0)
    if het and (loc is None or any(b >= U - .5 for _, b in doan)):               # đuôi lửa
        E, e = B.goc(B.L)
        wd = WW(U)
        f = lambda q: np.asarray(q, float) @ (E * wd).T + e
        for i, (g, l, wl) in enumerate([(np.pi, 2.5, .34), (np.pi - .5, 1.9, .27), (np.pi + .5, 1.9, .27), (np.pi - .95, 1.2, .20), (np.pi + .95, 1.2, .20)]):
            _hinh(T, f(_loc((.1, 0), g, l, wl, .35 * (1 if i % 2 else -1), .5, pha + i, k=1.8)), SON if i % 2 == 0 else HOE, wd * day * .8, 71 + i)
    bu = U / vay
    for u0, u1 in doan:
        a0, a1 = A(u0), A(u1)
        a = np.interp(np.linspace(u0, u1, max(8, int((u1 - u0) * 4))), u, B.d)
        ds = {}
        for i in range(vay):                                                     # vây thứ i từ đuôi = năm 1906 + i
            v = U - (i + .5) * bu
            if v < u0 - bu * .2 or v > u1 + bu * .2 or v > u[-1]:
                continue
            x, ww, wn = A(v), WW(v), float(np.interp(v, u, w))
            b, h = bu * ww, min(bu * 1.9, 1.0) * ww * vay_cao * (.45 + .55 * wn / ww)
            z = .10 * np.sin(pha + i * .55)
            q = np.array([(x - b * .50, wn * .80), (x - b * .34, wn * .93 + h * .55), (x + b * (.42 + z), wn * .95 + h), (x + b * .22, wn * .95 + h * .42), (x + b * .54, wn * .80)])
            ds.setdefault((vay_mau(i) if vay_mau else SON), []).append((tron_kin(B(q[:, 0], q[:, 1]), 3), ww))
        for c, z in ds.items():
            T.da([q.astype(np.float32) for q, _ in z], c, cao, tuoi)
            for j, (q, ww) in enumerate(z):
                T.da(vien(q, ww * day * .8, 80 + j % 7), THAN, cao, tuoi)
        w_ = B.rong(a)
        q = np.vstack([B(a, w_), B(a, -w_)[::-1]])
        T.da([q.astype(np.float32)], THAN, cao, tuoi)
        dv = np.interp(a, B.d, W) * day * .5
        T.da([np.vstack([B(a, w_ + dv), B(a, -w_ - dv)[::-1]]).astype(np.float32)], THAN, cao, tuoi)
        y0 = -.42
        T.da([np.vstack([B(a, w_ * y0), B(a, -w_ * .97)[::-1]]).astype(np.float32)], DIEP, cao, tuoi)
        ks, v = [], np.ceil(u0 / .34) * .34
        while v < u1:
            x, r, ww = A(v), float(np.interp(v, u, w)), WW(v)
            ks.append(dai(B(np.array([x, x + r * .12, x + r * .02]), np.array([r * y0, r * -.70, r * -.98])), ww * .026, ww * .034).astype(np.float32))
            v += .34 * max(.45, r / ww)
        if ks:
            T.da(ks, SON, cao, tuoi)
        T.da([np.vstack([B(a, w_ * y0 + dv * .7), B(a, w_ * y0 - dv * .7)[::-1]]).astype(np.float32)], THAN, cao, tuoi)
        _vay(B, a0, a1, y0 + .05, 1, lan, mau[0], mau[1], T)
    for i, c in enumerate(chan or ()):
        v = c * U
        if v < u[-1] - .5 and any(p <= v <= q for p, q in doan):
            chan_rong(T, B, A(v), float(np.interp(v, u, w)) * .92, WW(v) * day, pha + i * 1.9, i)
    if dau and (loc is None or doan[0][0] <= .01):
        dau_rong(T, B, W[0] * dau_ty, W[0] * dau_ty * day, pha, ha)
    return B


def chan_rong(T, B, x, w, dd, pha, seed):
    """Chân rồng: đùi vảy, khuỷu lửa, bốn vuốt xoè."""
    cao, tuoi = T.cao_, T.tuoi_
    E, e = B.goc(x)
    f = lambda q: np.asarray(q, float) @ (E * w).T + e
    g = .32 * np.sin(pha)
    R = lambda q, c, t: (np.asarray(q, float) - c) @ np.array([[np.cos(t), np.sin(t)], [-np.sin(t), np.cos(t)]]) + c
    hong = np.array([0., -.55])
    q1 = R(tron_kin([(.42, -.35), (.50, -.85), (.18, -1.55), (-.30, -1.95), (-.62, -1.80), (-.62, -1.25), (-.46, -.55)], 5), hong, g)
    khuyu = R(np.array([[-.42, -1.80]]), hong, g)[0]
    g2 = -.5 * np.sin(pha + .8) + .1
    q2 = R(R(tron_kin([(-.66, -1.62), (-.52, -2.02), (.10, -2.36), (.62, -2.62), (.80, -2.42), (.40, -2.02), (-.10, -1.66)], 5), hong, g), khuyu, g2 * .6)
    co = R(R(np.array([[.68, -2.52]]), hong, g), khuyu, g2 * .6)[0]
    for i, (a, l) in enumerate([(np.pi * .86, .95), (np.pi * 1.02, .8)]):                    # lửa khuỷu
        _hinh(T, f(_loc(khuyu + [-.05, .05], a + g, l, .17, .5, .3, pha + i, 10)), HOE if i else SON, dd * .7, 91 + i)
    for i, a in enumerate((.55, .05, -.42, -.92)):                                            # vuốt
        d = np.array([np.cos(a + g + g2 * .6 - .25), np.sin(a + g + g2 * .6 - .25)])
        p = np.array([-d[1], d[0]])
        q = np.stack([co, co + d * .42 + p * .08, co + d * .80 + p * .02, co + d * 1.05 - p * .26])
        _hinh(T, f(dai(tron_ho(q, 4), .115, .012, .10)), DIEP, dd * .62, 95 + i)
    _hinh(T, f(q2), THAN, dd, 93)
    _hinh(T, f((q2 - q2.mean(0)) * [.72, .62] + q2.mean(0)), HOE, 0)
    _hinh(T, f(q1), THAN, dd, 92)
    c = q1.mean(0)
    for i in range(3):
        for j in range(3):
            o = c + np.array([(-.30 + .30 * i) + (.12 if j % 2 else 0), .62 - .44 * j])
            t = np.linspace(-np.pi / 2, np.pi / 2, 7) + np.pi
            q = np.concatenate([np.stack([o[0] + .19 * np.cos(t), o[1] + .20 * np.sin(t)], 1), np.stack([o[0] + .11 * np.cos(t[::-1]), o[1] + .12 * np.sin(t[::-1])], 1)])
            T.da([f(q).astype(np.float32)], HOE, cao, tuoi)
    _hinh(T, f((lambda t: np.stack([co[0] + .24 * np.cos(t), co[1] + .22 * np.sin(t)], 1))(np.linspace(0, 2 * np.pi, 15)[:-1])), HOE, dd * .8, 94)


def dau_rong(T, B, W, dd, pha, ha):
    """Đầu rồng nhìn nghiêng. Trục: x về phía mõm, y về phía lưng, đơn vị W."""
    cao, tuoi = T.cao_, T.tuoi_
    E, e = B.goc(0)
    f = lambda q: np.asarray(q, float) @ (E * W).T + e
    P = pha
    h = lambda q, k, d=1.0, s=0: _hinh(T, f(q), k, dd * d, s)
    # bờm sau gáy: các lọn lửa hai màu, bay ngược
    for i, (x, y, g, l, w, k) in enumerate([(-.55, -.55, np.pi + .30, 2.4, .26, LUC), (-.45, -.10, np.pi + .12, 3.0, .30, SON), (-.35, .35, np.pi - .02, 3.5, .32, LUC), (-.15, .75, np.pi - .18, 3.7, .34, SON),
                                            (.10, 1.10, np.pi - .36, 3.5, .33, LUC), (.40, 1.35, np.pi - .58, 2.9, .28, SON)]):
        h(_loc((x + .3, y), g, l, w, -.35 + .12 * i, .55, P + i * .7, 16, 2.2), k, .9, 100 + i)
    # râu quai hàm
    for i, (x, y, g, l, k) in enumerate([(.55, -.85, -np.pi * .80, 1.5, HOE), (.95, -.90, -np.pi * .74, 1.7, LUC), (1.40, -.82, -np.pi * .68, 1.5, HOE), (1.85, -.70, -np.pi * .62, 1.1, LUC)]):
        h(_loc((x, y + .1), g, l, .19, -.5, .5, P + 1 + i, 12, 1.8), k, .8, 110 + i)
    # sừng gạc
    for s, dx in ((0, .28), (1, 0)):
        q = tron_ho([(.72 + dx, 1.30), (.42 + dx, 1.95), (-.12 + dx, 2.45), (-.85 + dx, 2.72), (-1.55 + dx, 2.62)], 7)
        h(dai(q, .19, .03, .14), HOE if s else DIEP, .9, 120 + s)
        q = tron_ho([(.16 + dx, 2.18), (.30 + dx, 2.62), (.20 + dx, 3.02)], 5)
        h(dai(q, .12, .02), HOE if s else DIEP, .8, 122 + s)
        q = tron_ho([(-.62 + dx, 2.62), (-.72 + dx, 3.0), (-1.0 + dx, 3.26)], 5)
        h(dai(q, .10, .02), HOE if s else DIEP, .8, 124 + s)
    # hàm dưới quay quanh khoé miệng
    c0, a = np.array([1.02, -.02]), -.10 - .55 * ha
    R = lambda q: (np.asarray(q, float) - c0) @ np.array([[np.cos(a), np.sin(a)], [-np.sin(a), np.cos(a)]]) + c0
    trong = np.vstack([[(.75, .10), (1.4, .38), (2.4, .48), (3.05, .55)], R([(2.80, .12), (2.2, -.05), (1.5, -.12), (.85, -.10)])])
    h(tron_kin(trong, 4), THAN, .6, 130)
    luoi = R([(1.25, .02), (1.8, .16), (2.35, .14), (2.85, .34), (3.25, .22 + .10 * np.sin(P * 1.3)), (2.9, .16), (2.4, -.02), (1.8, -.04)])
    h(tron_kin(luoi, 4), SON, .6, 131)
    ham = R(tron_kin([(.30, -.55), (.95, -.18), (1.55, -.16), (2.15, -.10), (2.62, .06), (2.92, .24), (3.06, .06), (2.96, -.30), (2.48, -.62), (1.75, -.88), (.95, -1.02), (.30, -.98)], 5))
    h(ham, HOE, 1.0, 132)
    for x, l in ((1.75, .20), (2.08, .24), (2.40, .28), (2.72, .46)):                          # răng dưới
        h(R(np.array([(x - .09, -.10 + (x - 1.7) * .16), (x + .11, -.08 + (x - 1.7) * .17), (x + .06, l + (x - 1.7) * .16)])), DIEP, .5, 133)
    h(R(tron_kin([(1.0, -.42), (1.7, -.40), (2.4, -.30), (2.78, -.12), (2.5, -.46), (1.7, -.66), (1.0, -.70)], 4)), SON, .6, 134)
    # sọ và hàm trên
    so = tron_kin([(-.42, .10), (-.36, .80), (.18, 1.28), (.78, 1.48), (1.32, 1.62), (1.70, 1.46), (2.02, 1.16), (2.42, 1.10), (2.78, 1.34), (3.18, 1.42), (3.46, 1.20), (3.52, .88), (3.30, .62), (2.92, .56),
                   (2.40, .46), (1.85, .34), (1.35, .20), (.98, -.04), (.62, -.30), (.10, -.62), (-.32, -.52)], 5)
    h(so, HOE, 1.15, 135)
    h(tron_kin([(1.10, .06), (1.55, .30), (2.10, .44), (2.72, .58), (3.26, .66), (3.34, .84), (2.82, .84), (2.20, .70), (1.55, .52), (1.02, .26)], 4), SON, .7, 136)      # môi trên
    for x, l in ((1.80, .20), (2.12, .22), (2.46, .24)):
        h(np.array([(x - .10, .36 + (x - 1.8) * .18), (x + .10, .40 + (x - 1.8) * .18), (x + .03, .36 + (x - 1.8) * .18 - l)]), DIEP, .5, 137)
    h(dai(tron_ho([(2.92, .60), (3.02, .28), (2.92, -.10)], 5), .12, .012, .10), DIEP, .6, 138)                                                                                  # răng nanh
    # mũi, lửa mũi
    h(tron_kin([(2.86, 1.02), (3.08, 1.22), (3.32, 1.12), (3.28, .92), (3.04, .88)], 4), SON, .7, 139)
    T.da([f(tron_kin([(3.02, 1.02), (3.12, 1.10), (3.20, 1.02), (3.10, .96)], 3)).astype(np.float32)], THAN, cao, tuoi)
    h(_loc((2.92, 1.36), np.pi * .62, 1.15, .17, .9, .4, P * 1.2, 12, 1.4), SON, .8, 140)
    h(_loc((2.60, 1.24), np.pi * .72, .85, .14, .8, .4, P * 1.2 + 1, 10, 1.4), LUC, .7, 141)
    # má xoáy
    q = [(.50 + .40 * np.exp(-.24 * t) * np.cos(t + .6), .22 + .40 * np.exp(-.24 * t) * np.sin(t + .6)) for t in np.linspace(0, 8.5, 24)]
    T.da([dai(f(q), W * .050, W * .018).astype(np.float32)], THAN, cao, tuoi)
    # tai
    h(tron_kin([(-.05, .92), (-.50, 1.18), (-1.05, 1.16), (-.80, .88), (-.30, .66)], 5), LUC, .8, 142)
    # mắt và lông mày lửa
    g = np.linspace(0, 2 * np.pi, 20)[:-1]
    for r, k in ((.40, THAN), (.33, DIEP), (.205, THAN)):
        T.da([f(np.stack([1.40 + (.05 if r < .3 else 0) + r * np.cos(g), .98 + r * np.sin(g) * .92], 1)).astype(np.float32)], k, cao, tuoi)
    T.da([f(np.stack([1.52 + .065 * np.cos(g), 1.06 + .065 * np.sin(g)], 1)).astype(np.float32)], DIEP, cao, tuoi)
    for i, (x, y, a, l) in enumerate([(1.02, 1.30, np.pi * .80, .95), (1.36, 1.42, np.pi * .70, 1.05), (1.70, 1.34, np.pi * .58, .90)]):
        h(_loc((x, y), a, l, .15, .55, .35, P + i, 10, 1.4), LUC if i % 2 == 0 else SON, .75, 143 + i)
    # ria dài hai bên mép
    for i, (y, a, l) in enumerate([(.72, .55, 3.9), (.60, -.25, 3.3)]):
        s = np.linspace(0, 1, 26)
        t = a + (2.7 if i == 0 else -2.4) * s ** .8 + .45 * np.sin(s * 7 - P * 1.1 + i)
        q = np.array([3.22, y]) + np.vstack([[0, 0], np.cumsum(np.stack([np.cos(t), np.sin(t)], 1)[:-1] * l / 25, 0)])
        h(dai(q, .085, .012, .070), SON, .55, 150 + i)
