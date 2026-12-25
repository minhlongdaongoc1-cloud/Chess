"""Poddy, linh thú của Nature's Way: thân hình quả trứng phủ lông, dựng theo số đo trong ảnh."""
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.spatial import cKDTree

from long import F32, Fur, Mesh, grid, lin, unit

HB = 2.9                                                               # chiều cao cả người
VANG0, VANG1 = lin("#F08C06"), lin("#FFD25C")                          # vàng xoài: gốc sợi sẫm, ngọn sáng
_r = np.array([0, .30, .52, .71, .855, .87, .82, .755, .665, .60, .515, .375, .235, 0])
_y = np.array([.30, .325, .40, .60, .93, 1.25, 1.55, 1.86, 2.16, 2.34, 2.52, 2.665, 2.745, 2.79])
DZ = .84                                                               # thân hơi dẹt theo chiều sâu


def _profile():
    r, y = np.r_[-_r[2:0:-1], _r, -_r[-2:-4:-1]], np.r_[_y[2:0:-1], _y, _y[-2:-4:-1]]
    u = np.r_[0, np.cumsum(np.hypot(np.diff(r), np.diff(y)))]
    a, b = u[2], u[-3]
    s = np.linspace(a, b, 801)
    return s - a, CubicSpline(u, r)(s).clip(0), CubicSpline(u, y)(s)


S_, R_, Y_ = _profile()


def body(th, s):
    """Điểm và pháp tuyến trên da: th góc quanh trục (0 = bên phải màn hình, pi/2 = phía trước), s độ dài dọc sườn."""
    r, y = np.interp(s, S_, R_), np.interp(s, S_, Y_)
    e = 4e-3
    dr, dy = (np.interp(s + e, S_, q) - np.interp(s - e, S_, q) for q in (R_, Y_))
    P = np.stack([r * np.cos(th), y, r * np.sin(th) * DZ], -1)
    N = unit(np.stack([dy * np.cos(th) * DZ, -dr * DZ, dy * np.sin(th)], -1))
    return P, N


def front(x, y):
    """Điểm trên mặt trước ứng với toạ độ (x, y) nhìn thẳng."""
    r = np.interp(y, Y_[np.argsort(Y_)], R_[np.argsort(Y_)])
    th = np.arccos(np.clip(x / np.maximum(r, 1e-6), -1, 1))
    s = np.interp(y, Y_[Y_.argsort()], S_[Y_.argsort()])
    return body(th, s)


EYES = [(-.258, 2.28, .197), (.268, 2.36, .197)]                      # mắt trái thấp hơn mắt phải, như trong ảnh
MOUTH = (.10, 2.02)
STRAP = (1.50, .47)                                                    # độ cao và độ nghiêng của dây túi


def strap_y(x):
    return STRAP[0] - STRAP[1] * x / .85


DEF = dict(x=0., y=0., z=0., yaw=0., pitch=0., roll=0., q=0., bulge=0., bx=0., bz=0., tw=0., size=1., piv=0.,
           aL=(-.12, .15, .1), aR=(-.12, .15, .1), arm=1., fL=(0., 0., 0., 0.), fR=(0., 0., 0., 0.), foot=1.,
           eL=1., eR=1., gL=(.02, .05), gR=(-.02, .05), pup=1., lid=1., mouth=1., open=0., tongue=1., wag=0., curl=0.,
           crown=1., cy=0., ctilt=0., bag=1., swing=0., hair=1., face=1., skin=None, bong=0., ngai=0.)


def deform(P, p):
    """Không gian thân -> thế giới: ép giãn, phình, uốn, vặn, xoay, dời."""
    x, y, z = P[..., 0], P[..., 1], P[..., 2]
    sy = 1 + p["q"]
    sx = sy ** -.5 * (1 + p["bulge"] * np.exp(-((y - .62) / .7) ** 2))
    x, y, z = x * sx, y * sy, z * sx
    for i, a in ((0, p["bx"]), (1, p["bz"])):                          # uốn thành cung tròn
        if abs(a) > 1e-4:
            k = a / HB
            f, c = k * y, (x if i == 0 else z)
            c, y = (1 - np.cos(f)) / k + c * np.cos(f), np.sin(f) / k - c * np.sin(f)
            x, z = (c, z) if i == 0 else (x, c)
    a = p["yaw"] + p["tw"] * y / HB
    x, z = x * np.cos(a) + z * np.sin(a), -x * np.sin(a) + z * np.cos(a)
    c, s = np.cos(p["pitch"]), np.sin(p["pitch"])
    y0 = p["piv"]
    y, z = y0 + (y - y0) * c - z * s, (y - y0) * s + z * c
    c, s = np.cos(p["roll"]), np.sin(p["roll"])
    x, y = x * c - (y - y0) * s, y0 + x * s + (y - y0) * c
    k = p["size"]
    return np.stack([x * k + p["x"], y * k + p["y"], z * k + p["z"]], -1)


ARM_R, ARM_L = .165, .60


def arm(u, ph, side, a):
    """u: độ dài dọc tay (quá ARM_L là chỏm bàn tay); a = (nâng, đưa ra trước, cong)."""
    lift, fwd, bend = a
    sg = -1 if side == 0 else 1
    p0 = np.array([sg * .66, 1.66, .02])
    d = np.array([sg * np.cos(lift) * np.cos(fwd), np.sin(lift), np.cos(lift) * np.sin(fwd)])
    up = np.array([0, 1., 0]) - d * d[1]
    up /= np.linalg.norm(up) + 1e-9
    sd = np.cross(d, up)
    v = np.clip(u, 0, ARM_L) / ARM_L
    ax = p0 + d * (.10 + v[:, None] * ARM_L + np.minimum(u, 0)[:, None]) + up * (bend * v[:, None] ** 2 * .5)
    t = unit(d + up * (bend * v[:, None] / ARM_L))
    w = unit(up - t * (t @ up)[:, None])
    cap = np.clip((u - ARM_L) / (ARM_R * np.pi / 2), 0, 1) * np.pi / 2
    rad = ARM_R * (1.12 - .1 * v)
    n = unit((w * np.cos(ph)[:, None] + sd * np.sin(ph)[:, None]) * np.cos(cap)[:, None] + t * np.sin(cap)[:, None])
    return ax + n * rad[:, None], n, t


FOOT = np.array([.27, .165, .37])


def foot(n, side, f):
    sg = -1 if side == 0 else 1
    c, s = np.cos(f[3]), np.sin(f[3])
    p = n * FOOT
    y, z = p[:, 1] * c - p[:, 2] * s, p[:, 1] * s + p[:, 2] * c
    m = unit(n / FOOT)
    return np.stack([p[:, 0] + sg * .40 + f[0], y + .165 + f[1], z + .16 + f[2]], 1), np.stack([m[:, 0], m[:, 1] * c - m[:, 2] * s, m[:, 1] * s + m[:, 2] * c], 1)


def morton(P, bits=9):
    """Thứ tự gần nhau trong không gian thì gần nhau trong bộ nhớ: vẽ nhanh hơn nhiều lần."""
    q = ((P - P.min(0)) / (np.ptp(P, axis=0).max() + 1e-9) * (2 ** bits - 1)).astype(np.int64)
    k = np.zeros(len(P), np.int64)
    for b in range(bits):
        for j in range(P.shape[1]):
            k |= ((q[:, j] >> b) & 1) << (P.shape[1] * b + j)
    return np.argsort(k, kind="stable")


def noise3(P, f, seed, o=2):
    """Nhiễu trơn từ tổng các sóng ngẫu nhiên."""
    r = np.random.default_rng(seed)
    v = np.zeros((len(P), 3))
    for i in range(o):
        for _ in range(5):
            k = r.normal(0, f * 2 ** i, 3)
            v += np.sin(P @ k + r.uniform(0, 6.28))[:, None] * r.normal(0, 1, 3) / 2 ** i
    return v / 2.6


class Poddy:
    def __init__(s, n=260000, seed=1, c0=VANG0, c1=VANG1, dai=1.0, wid=.0042, clumps=4200):
        r = np.random.default_rng(seed)
        s.n, s.meshes = n, {}
        nb, na, nf = int(n * .76), int(n * .075), int(n * .045)
        cdf = np.r_[0, np.cumsum((R_[1:] + R_[:-1]) / 2 * np.diff(S_))]
        th, sl = r.uniform(0, 2 * np.pi, nb), np.interp(r.uniform(0, cdf[-1], nb), cdf, S_)
        o = morton(body(th, sl)[0])
        th, sl = th[o], sl[o]
        s.th, s.sl = th, sl
        P, N = body(th, sl)
        x, y, z = P.T
        # hướng chải: đỉnh đầu toả ra, thân xuôi xuống, quanh mắt rẽ ra
        T = np.array([0, -1., 0]) - N * -N[:, 1:2]
        head = np.clip((y - 2.25) / .5, 0, 1)[:, None]
        T = unit(T) * (1 - head) + unit(np.stack([x, np.full(nb, .55), z], 1)) * head
        ln = .165 + .055 * np.clip((1.9 - y) / 1.2, 0, 1)
        ez = np.zeros(nb, int)                                         # lông mọc chỗ hốc mắt, rụt lại khi mắt hiện ra
        for ex, ey, er in EYES:
            c, _ = front(np.array([ex]), np.array([ey]))
            d = P - c[0]
            q = np.sqrt((d * d).sum(1)) / er
            ez[q < .93] = 1 + (ex > 0)
            w = np.exp(-((q - 1) / .55).clip(0) ** 2)[:, None]
            T += unit(d - N * (d * N).sum(1, keepdims=True)) * w * 1.6
            ln *= 1 - .45 * w[:, 0]
        c, _ = front(np.array([MOUTH[0]]), np.array([MOUTH[1] - .10]))
        d = (P - c[0]) / np.array([.22, .16, .2])
        w = np.exp(-(d * d).sum(1))
        ln *= 1 - .62 * w
        ds = np.abs(y - strap_y(x))                                    # dây túi ép lông xuống
        press = np.exp(-(ds / .075) ** 2)
        lift = .60 - .30 * press + .22 * head[:, 0]
        part = [np.zeros(nb, int)]
        s.ez, s.press = ez, press
        # tay và chân
        ua, ph = r.uniform(0, ARM_L + ARM_R * np.pi / 2, na * 2), r.uniform(0, 2 * np.pi, na * 2)
        ph = np.where(r.uniform(size=na * 2) < np.cos(np.clip((ua - ARM_L) / ARM_R, 0, np.pi / 2)), ph, np.nan)
        s.ua, s.ph, s.na = ua, np.nan_to_num(ph), na
        fn = unit(r.normal(size=(nf * 2, 3)))
        for k in (0, 1):
            q = slice(k * na, (k + 1) * na)
            o = morton(np.stack([ua[q], np.nan_to_num(ph[q]) * .15], 1))
            ua[q], ph[q] = ua[q][o], ph[q][o]
            q = slice(k * nf, (k + 1) * nf)
            fn[q] = fn[q][morton(fn[q])]
        s.fn, s.nf, s.nb = fn, nf, nb
        s.deadarm, s.deadfoot = np.isnan(ph), fn[:, 1] < -.80
        s.T, s.lift = T, lift
        m = nb + 2 * na + 2 * nf
        s.m = m
        s.len = np.r_[ln, np.full(2 * na, .165), np.full(2 * nf, .115)] * dai
        s.alive = np.r_[np.ones(nb, bool), ~s.deadarm, ~s.deadfoot]
        s.rnd = unit(r.normal(size=(m, 3)))
        s.part = np.r_[np.zeros(nb, int), np.ones(na, int), np.full(na, 2), np.full(nf, 3), np.full(nf, 4)]
        P0, N0, D0 = s.rest(DEF)
        # chùm lông: sợi gần nhau chụm ngọn vào một tâm, mỗi chùm có hướng và độ dài riêng
        cen = np.sort(r.permutation(np.flatnonzero(s.alive))[:clumps])
        s.cl = cen[cKDTree(P0[cen]).query(P0, workers=-1)[1]]
        cr = unit(np.random.default_rng(seed + 5).normal(size=(m, 3)))
        s.crd = cr[s.cl]
        u = r.uniform(size=m)
        cu = np.random.default_rng(seed + 7).uniform(size=m)[s.cl]
        s.len *= (.78 + .44 * cu) * (.72 + .42 * u ** .6)
        fly = r.uniform(size=m) < .035
        s.len[fly] *= 1.22
        A = np.zeros((m, 8), np.float32)
        A[:, 1] = wid * r.uniform(.7, 1.3, m)
        A[:, 2] = r.uniform(.05, .30, m) + .25 * fly
        A[:, 3], A[:, 4] = r.uniform(2, 7, m), r.uniform(0, 6.28, m)
        A[:, 5] = np.where(fly, 0, r.uniform(.35, .9, m))
        A[:, 6] = r.uniform(size=m)
        s.A = A
        s.nz = noise3(P0, 2.2, seed + 3)
        t = r.normal(0, .5, m)[:, None] * .5 + (cu - .5)[:, None] * .7
        s.C0 = F32(c0 * (1 + .22 * t))
        s.C1 = F32(np.clip(c1 * (1 + .16 * t + .05 * r.normal(size=(m, 1))), 0, 1.2))
        s.dens = m / 11.5
        # điểm điều khiển để tính độ trễ của lông
        s.ctl = np.sort(r.permutation(np.flatnonzero(s.alive))[:260])
        d, i = cKDTree(P0[s.ctl]).query(P0, k=4, workers=-1)
        w = 1 / (d + .03) ** 2
        s.ci, s.cw = i, F32(w / w.sum(1, keepdims=True))
        s.seed = seed
        import poddy_khoi
        s.kh = poddy_khoi

    def rest(s, p, idx=None):
        """Gốc, pháp tuyến, hướng chải trong không gian thân (tay chân đã theo tư thế)."""
        if not hasattr(s, "bP"):
            s.bP, s.bN = body(s.th, s.sl)
        a0, a1 = (arm(s.ua[k * s.na:(k + 1) * s.na], s.ph[k * s.na:(k + 1) * s.na], k, p["aL" if k == 0 else "aR"]) for k in (0, 1))
        f0, f1 = (foot(s.fn[k * s.nf:(k + 1) * s.nf], k, p["fL" if k == 0 else "fR"]) for k in (0, 1))
        P = np.concatenate([s.bP, a0[0], a1[0], f0[0], f1[0]])
        N = np.concatenate([s.bN, a0[1], a1[1], f0[1], f1[1]])
        T = np.concatenate([s.T, a0[2] + [0, -.45, 0], a1[2] + [0, -.45, 0], np.tile([[0, -.2, .8]], (2 * s.nf, 1))])
        lf = np.r_[s.lift, np.full(2 * s.na, .62), np.full(2 * s.nf, .8)][:, None]
        cap = np.clip((s.ua - ARM_L) / (ARM_R * np.pi / 2), 0, 1)[:, None]
        q = slice(s.nb, s.nb + 2 * s.na)
        T[q] = unit(T[q]) * (1 - cap) + (s.rnd[q] * .9 + [0, -.5, 0]) * cap
        return P, N, unit(N * lf + unit(T) * (1 - lf * .6))

    def lag(s, pose, t, f0=2.7, ze=.26, gain=3.4):
        """Lông đi trễ hơn thân: đáp ứng của lò xo tắt dần với vận tốc trong nửa giây vừa qua. Không cần nhớ khung trước."""
        n, dt = 44, 1 / 88
        w, wd = 2 * np.pi * f0, 2 * np.pi * f0 * np.sqrt(1 - ze * ze)
        X = []
        for k in range(n + 1):
            p = pose(t - k * dt)
            if not hasattr(s, "_c"):
                s._c = True
            X.append(deform(s._ctl(p), p))
        X = np.stack(X)
        v = (X[:-1] - X[1:]) / dt
        ta = (np.arange(n) + .5) * dt
        g = np.exp(-ze * w * ta) * (np.cos(wd * ta) - ze * w / wd * np.sin(wd * ta))
        x = -np.tensordot(g, v, (0, 0)) * dt * gain
        m = np.sqrt((x * x).sum(1, keepdims=True))
        return x / (1 + m / 1.9)

    def _ctl(s, p):
        c = s.ctl
        out = np.empty((len(c), 3))
        b = c < s.nb
        if not hasattr(s, "_cb"):
            s._cb = body(s.th[c[b]], s.sl[c[b]])[0]
        out[b] = s._cb
        k = c - s.nb
        for q in (0, 1):
            m = (k >= q * s.na) & (k < (q + 1) * s.na)
            if m.any():
                out[m] = arm(s.ua[k[m]], s.ph[k[m]], q, p["aL" if q == 0 else "aR"])[0]
            j = k - 2 * s.na
            m = (j >= q * s.nf) & (j < (q + 1) * s.nf)
            if m.any():
                out[m] = foot(s.fn[j[m]], q, p["fL" if q == 0 else "fR"])[0]
        return out

    def fur(s, pose, t, sh=1 / 120, wind=None, grav=.62, rough=.30, lagk=1.0, color=None, length=None, **par):
        p = {**DEF, **pose(t)}
        full = lambda q: {**DEF, **pose(q)}
        P0, N0, D0 = s.rest(p)
        D0 = unit(D0 + s.rnd * rough + s.crd * .20 + s.nz * .16)
        P = deform(P0, p)
        e = 1e-3
        N, D = unit(deform(P0 + N0 * e, p) - P), unit(deform(P0 + D0 * e, p) - P)
        a, b = full(t - sh / 2), full(t + sh / 2)
        V = deform(s.rest(b)[0], b) - deform(s.rest(a)[0], a)
        F = np.zeros((s.m, 3))
        F[:, 1] = -grav * (s.len / .2)
        if lagk:
            x = s.lag(full, t) * lagk
            F += np.einsum("ij,ijk->ik", s.cw, x[s.ci]) * (s.len / .2)[:, None]
        if wind is not None:
            F += wind(P, t)
        A = s.A.copy()
        k = np.where(s.alive, 1.0, 0.0) * p["hair"]
        for i, e in ((1, "eL"), (2, "eR")):
            k[:s.nb][s.ez == i] *= max(0, 1 - 1.6 * p[e] * p["face"])
        k[:s.nb] *= 1 - .45 * s.press * min(p["bag"], 1)
        k[s.nb:s.nb + 2 * s.na] *= p["arm"] > .05
        k[s.nb + 2 * s.na:] *= p["foot"] > .05
        A[:, 0] = s.len * p["size"] * k * (1 if length is None else length)
        A[:, 1] *= p["size"]
        c0, c1 = color if color else (s.C0, s.C1)
        q = np.minimum(A[:, 0] / (s.len * p["size"] + 1e-9), 1)[:, None]
        return Fur(P, D, N, c0, c1, A, V=V, F=F, Q=(P[s.cl] - P) * q, **{**dict(dens=s.dens / p["size"] ** 2), **par})

    def __call__(s, pose, t, sh=1 / 120, **k):
        """Bó lông và mọi khối đặc của Poddy tại thời điểm t."""
        full = lambda q: {**DEF, **pose(q)}
        return [s.fur(pose, t, sh, **k)] + s.kh.solids(full, t, sh)
