"""Hình khối phủ lông: chữ phồng từ các thanh tròn, thảm cỏ, bông hoa, hạt giống, lá."""
import functools

import numpy as np
from scipy.spatial import cKDTree

from dong import cl, spr
from long import F32, Fur, Mesh, grid, lin, unit
from poddy import morton, noise3
from poddy_khoi import orient


# ------------------------------------------------------------ chữ phồng
def sdf(P, S, k=.10):
    """Khoảng cách tới hợp mềm của các thanh tròn S: (m, 7) gồm hai đầu và bán kính."""
    d = np.full(len(P), 9.0)
    for q in S:
        a, b, r = q[:3], q[3:6], q[6]
        v = b - a
        t = cl(((P - a) @ v) / (v @ v + 1e-9))
        e = np.sqrt(((P - a - t[:, None] * v) ** 2).sum(1)) - r
        h = cl(.5 + .5 * (d - e) / k)
        d = d + (e - d) * h - k * h * (1 - h)
    return d


def grad(P, S, k=.10, e=2e-3):
    return unit(np.stack([sdf(P + e * v, S, k) - sdf(P - e * v, S, k) for v in np.eye(3)], 1))


def on_sdf(S, n, seed=0, k=.10):
    """n điểm đều trên mặt của khối, cùng pháp tuyến."""
    r = np.random.default_rng(seed)
    ln = np.linalg.norm(S[:, 3:6] - S[:, :3], axis=1)
    ar = 2 * np.pi * S[:, 6] * (ln + 2 * S[:, 6])
    P, N = [], []
    got = 0
    while got < n:
        i = r.choice(len(S), n, p=ar / ar.sum())
        q = S[i]
        a, v = q[:, :3], q[:, 3:6] - q[:, :3]
        d = unit(r.normal(size=(n, 3)))
        u = unit(v)
        s = r.uniform(size=n) * (ln[i] + 2 * q[:, 6]) - q[:, 6]             # dọc trục, kể cả hai chỏm
        mid = cl(s, 0, ln[i])
        ex = (s - mid) / q[:, 6]
        w = unit(d - u * (d * u).sum(1, keepdims=True))
        X = a + u * mid[:, None] + (w * np.sqrt(np.maximum(1 - ex * ex, 0))[:, None] + u * ex[:, None]) * q[:, 6:7]
        X = X[sdf(X, S, k) > -.10]
        for _ in range(3):
            X = X - grad(X, S, k) * sdf(X, S, k)[:, None]
        P.append(X)
        got += len(X)
    P = np.concatenate(P)[:n]
    return P, grad(P, S, k)


def mesh_sdf(S, res=.055, k=.10):
    from skimage.measure import marching_cubes
    lo, hi = np.minimum(S[:, :3], S[:, 3:6]).min(0) - S[:, 6].max() - .12, np.maximum(S[:, :3], S[:, 3:6]).max(0) + S[:, 6].max() + .12
    ax = [np.arange(a, b, res) for a, b in zip(lo, hi)]
    G = np.stack(np.meshgrid(*ax, indexing="ij"), -1)
    P, I, _, _ = marching_cubes(sdf(G.reshape(-1, 3), S, k).reshape(G.shape[:3]), .012, spacing=(res,) * 3)
    P = P + lo
    return P, orient(P, I, grad(P, S, k))


def strokes(*pl, r=.36):
    """Các nét (đường gấp khúc trong mặt phẳng xy) -> mảng thanh tròn."""
    out = []
    for p in pl:
        rr = r
        if isinstance(p, tuple):
            p, rr = p
        p = np.asarray(p, float)
        for a, b in zip(p[:-1], p[1:]):
            out.append([*a, 0, *b, 0, rr])
    return np.array(out)


def arc(cx, cy, rx, ry, a0, a1, n=14):
    a = np.radians(np.linspace(a0, a1, n))
    return np.stack([cx + rx * np.cos(a), cy + ry * np.sin(a)], 1)


CHU_M = strokes([(-.82, .36), (-.76, 2.20)], [(-.76, 2.20), (0, 1.02)], [(0, 1.02), (.76, 2.20)], [(.76, 2.20), (.82, .36)], r=.37)
CHU_C = strokes(arc(.10, 1.29, .86, .93, 46, 314), r=.38)


class Tam:
    """Một bộ sợi tĩnh trong hệ riêng; fur() đặt vào thế giới bằng ma trận theo thời gian."""

    def __init__(s, P, N, T, ln, c0, c1, wid=.0045, seed=0, clump=.05, rough=.30, lift=.6, var=.18, curl=(.05, .30), cs=(.35, .9), area=None, sort=True):
        r = np.random.default_rng(seed)
        if sort:
            o = morton(P)
            P, N, T = P[o], N[o], np.broadcast_to(T, P.shape)[o]
            ln, c0, c1 = (x[o] if np.ndim(x) and len(x) == len(o) else x for x in (ln, c0, c1))
        n = len(P)
        s.n, s.P, s.N = n, np.asarray(P, float), np.asarray(N, float)
        cen = np.sort(r.permutation(n)[:max(8, int(n * .016))])
        s.cl = cen[cKDTree(P[cen]).query(P, workers=-1)[1]]
        d = np.sqrt(((P[s.cl] - P) ** 2).sum(1))
        cr, cu = unit(r.normal(size=(n, 3)))[s.cl], r.uniform(size=n)[s.cl]
        T = unit(T - N * (T * N).sum(1, keepdims=True))
        s.D = unit(N * lift + T * (1 - lift * .6) + unit(r.normal(size=(n, 3))) * rough + cr * .2)
        s.ln = np.broadcast_to(ln, n) * (.8 + .4 * cu) * r.uniform(.72, 1.14, n)
        A = np.zeros((n, 8), np.float32)
        A[:, 1] = wid * r.uniform(.7, 1.3, n)
        A[:, 2], A[:, 3], A[:, 4] = r.uniform(*curl, n), r.uniform(2, 7, n), r.uniform(0, 6.28, n)
        A[:, 5] = np.where(d < clump * 3, r.uniform(*cs, n), 0)
        A[:, 6] = r.uniform(size=n)
        s.A, s.u = A, r.uniform(size=n)
        k = 1 + var * (r.normal(0, .5, (n, 1)) * .5 + (cu[:, None] - .5) * 1.2)
        s.C0, s.C1 = F32(np.broadcast_to(c0, (n, 3)) * k), F32(np.broadcast_to(c1, (n, 3)) * k)
        s.dens = n / area if area else 0.0

    def fur(s, xf=None, t=0.0, sh=1 / 120, g=1.0, F=None, color=None, glow=None, P=None, V=None, wk=1.0, **par):
        """xf(t) -> (ma trận 3x3, vectơ dời); g: hệ số dài của từng sợi (0 = chưa mọc)."""
        P = s.P if P is None else P
        N, D = s.N, s.D
        if xf:
            (R, o), (Ra, oa), (Rb, ob) = xf(t), xf(t - sh / 2), xf(t + sh / 2)
            V = P @ (Rb - Ra).T + (ob - oa)
            P, N, D = P @ R.T + o, unit(N @ np.linalg.inv(R)), unit(D @ R.T)
        A = s.A.copy()
        A[:, 0] = s.ln * g
        A[:, 1] *= wk
        if glow is not None:
            A[:, 7] = glow
        c0, c1 = color if color else (s.C0, s.C1)
        return Fur(P, D, N, c0, c1, A, V=V, F=F, Q=(P[s.cl] - P) * np.minimum(g, 1.0).reshape(-1, 1) if np.ndim(g) else (P[s.cl] - P) * min(g, 1.0), **{**dict(dens=s.dens), **par})


def moved(sx=1.0, sy=1.0, sz=None, x=0.0, y=0.0, z=0.0, rz=0.0, ry=0.0):
    c, s, a, b = np.cos(rz), np.sin(rz), np.cos(ry), np.sin(ry)
    R = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]]) @ np.array([[a, 0, b], [0, 1, 0], [-b, 0, a]]) @ np.diag([sx, sy, sx if sz is None else sz])
    return R, np.array([x, y, z], float)


@functools.lru_cache(None)
def letter(ch, n, seed=3):
    """Chữ cỏ (hai lớp: đất nhung ngắn và cỏ dài)."""
    S = {"M": CHU_M, "C": CHU_C}[ch]
    P, N = on_sdf(S, n, seed)
    I = mesh_sdf(S)
    T = np.tile([[0, -1.0, .15]], (n, 1))
    return Tam(P, N, T, .15, lin("#1F6B1A"), lin("#A8E04A"), wid=.0062, seed=seed, area=13.0, lift=.75), I


def tham(cam, n, seed, ln, c0, c1, y=0.0, far=60.0, w=1.35, box=None, **k):
    """Thảm cỏ/đất trên mặt phẳng y, rải đều trên màn hình của máy quay cam nên gần hay xa đều kín."""
    r = np.random.default_rng(seed)
    P = []
    m = 0
    while m < n:
        x0, x1, y0, y1 = box or (-.25, 1.25, 0, 1.35)
        u, v = (r.uniform(x0, x1, n) * cam.W - cam.cx) / cam.f, (cam.cy - r.uniform(y0, y1, n) * cam.H) / cam.f
        d = np.stack([u, v, np.ones(n)], 1) @ cam.M[:, :3]
        q = (y - cam.eye[1]) / d[:, 1]
        o = (d[:, 1] < -1e-4) & (q > .2) & (q < far)
        P.append(cam.eye + d[o] * q[o, None])
        m += o.sum()
    P = np.concatenate(P)[:n]
    z = np.sqrt(((P - cam.eye) ** 2).sum(1))
    N = np.tile([[0, 1.0, 0]], (n, 1))
    T = np.tile([[.3, 0, .8]], (n, 1)) + noise3(P, .8, seed) * .9
    t = Tam(P, N, T, ln, c0, c1, wid=1.0, seed=seed, clump=1e9, **{**dict(lift=.95, rough=.35, sort=True), **k})
    z = np.sqrt(((t.P - cam.eye) ** 2).sum(1))
    t.A[:, 1] *= w * z / cam.f * cam.H / 1080                               # bề rộng trên màn hình gần như không đổi
    return t


def gio(t, k=.35, v=2.2, f=.55, d=(1, 0, .25)):
    """Gió: các làn sóng chạy qua thảm cỏ."""
    d = unit(np.array(d, float))

    def fn(P, t0=None):
        a = P @ d * f * 2 * np.pi - t * v
        g = .5 + .5 * np.sin(a + 1.3 * np.sin(P[:, 2] * .9 + t * .7)) * (.6 + .4 * np.sin(P[:, 0] * 1.7 - t * 1.9 + P[:, 2] * 2.3))
        return (d[None] * (g * k)[:, None] + np.stack([np.sin(t * 3 + P[:, 2] * 5), 0 * a, np.cos(t * 2.6 + P[:, 0] * 5)], 1) * .07)
    return fn


# ------------------------------------------------------------ hạt giống (chính là dấu phẩy trong logo), lá mầm
@functools.lru_cache(None)
def _seed(nu=40, nv=30):
    a, v = np.meshgrid(np.linspace(0, 2 * np.pi, nu, endpoint=False), np.linspace(0, 1, nv), indexing="ij")
    b = v * np.pi
    r = .5 * np.sin(b) * np.sin(b / 2) ** 1.25 * 1.18                       # nhọn ở trên, tròn ở dưới
    y = np.cos(b) * .5 * 1.45
    P = np.stack([r * np.cos(a), y, r * np.sin(a)], -1).reshape(-1, 3)
    I = grid(nu, nv, True)
    return P, orient(P, I, P * [1, .3, 1])


def seed(xf, t, sh, color="#FFB21C", glow=0.0, **k):
    P, I = _seed()
    (R, o), (Ra, oa), (Rb, ob) = xf(t), xf(t - sh / 2), xf(t + sh / 2)
    return Mesh(P @ R.T + o, I if np.linalg.det(R) > 0 else I[:, ::-1], lin(color), V=P @ (Rb - Ra).T + ob - oa, **{**dict(coat=1.0, spec=.5, gloss=60.0, emis=glow, sheen=0.0, occ=2.0), **k})


def leaf(base, dirv, up, L, w, color, curl=.5, nu=9, nv=16, **k):
    """Một chiếc lá cong mọc từ base theo hướng dirv."""
    u, v = np.meshgrid(np.linspace(-1, 1, nu), np.linspace(0, 1, nv), indexing="ij")
    u, v = u.ravel(), v.ravel()
    d, up = unit(np.asarray(dirv, float)), np.asarray(up, float)
    s = unit(np.cross(d, up))
    n = np.cross(s, d)
    h = w * np.sin(np.pi * v ** .72) * (1 - .15 * v)
    P = np.asarray(base, float) + d * (v * L * np.cos(curl * v))[:, None] - n * (v * L * np.sin(curl * v))[:, None] + s * (u * h)[:, None] + n * (np.abs(u) * h * .35)[:, None]
    I = grid(nu, nv)
    return Mesh(P, orient(P, I, np.broadcast_to(n, P.shape)), lin(color), **{**dict(two=1.0, sheen=.2, spec=.25, gloss=25.0, wrap=.6, occ=.6), **k})


@functools.lru_cache(None)
def puffs(n, m=130, seed=5, x=(-7, 7), z=(-9, 3.2), avoid=1.3):
    """Hoa bông: mỗi bông là một chùm sợi toả tròn. Trả về (tâm, Tam)."""
    r = np.random.default_rng(seed)
    C = np.stack([r.uniform(*x, n * 6), np.zeros(n * 6), r.uniform(*z, n * 6)], 1)
    C = C[(np.abs(C[:, 0]) > avoid) | (C[:, 2] > 1.0)]
    C = C[(np.hypot(C[:, 0], C[:, 2] - 1.9) > .8)][:n]
    n = len(C)
    N = unit(r.normal(size=(n * m, 3)) + [0, .35, 0])
    col = np.array([lin(c) for c in ("#FFFFFF", "#FFE36A", "#FF8FB0", "#FFFFFF", "#FFB14A")])[r.integers(0, 5, n)]
    sz = r.uniform(.05, .10, n)
    P = N * np.repeat(sz, m)[:, None] * .35
    t = Tam(P, N, N + r.normal(size=N.shape) * .1, np.repeat(sz, m), np.repeat(col, m, 0) * .55, np.repeat(col, m, 0), wid=.0055, seed=seed, sort=False, lift=1.6, rough=.1, cs=(0, .01), var=.05)
    t.sz, t.C, t.id, t.h = sz, C, np.repeat(np.arange(n), m), r.uniform(.16, .30, n)
    t.t0 = r.uniform(size=n)
    return t
