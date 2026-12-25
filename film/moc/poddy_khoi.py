"""Các khối đặc của Poddy: da, mắt, miệng, lưỡi, vương miện, dây và túi đeo chéo."""
import functools

import numpy as np

import poddy as pd
from logo import tex_crown, tex_eye, tex_pouch
from long import Mesh, grid, lin, unit


def orient(P, I, out):
    """Lật tam giác để mặt trước quay ra ngoài (out: hướng ra tại từng đỉnh)."""
    a, b, c = P[I[:, 0]], P[I[:, 1]], P[I[:, 2]]
    bad = (np.cross(b - a, c - a) * (out[I[:, 0]] + out[I[:, 1]] + out[I[:, 2]])).sum(1) < 0
    J = I.copy()
    J[bad] = J[bad][:, [0, 2, 1]]
    return J


@functools.lru_cache(None)
def _core():
    th, s = np.meshgrid(np.linspace(0, 2 * np.pi, 112, endpoint=False), np.linspace(pd.S_[0] + 1e-3, pd.S_[-1] - 1e-3, 84), indexing="ij")
    P, N = pd.body(th.ravel(), s.ravel())
    I = grid(112, 84, True)
    return P - N * .012, orient(P, I, N)


@functools.lru_cache(None)
def _limb(kind):
    if kind == "arm":
        u, ph = np.meshgrid(np.r_[-.34, np.linspace(0, pd.ARM_L + pd.ARM_R * np.pi / 2 - 1e-3, 21)], np.linspace(0, 2 * np.pi, 20, endpoint=False), indexing="xy")
        return u.ravel(), ph.ravel(), grid(20, 22, True)
    a, b = np.meshgrid(np.linspace(0, 2 * np.pi, 20, endpoint=False), np.linspace(.02, np.pi - .02, 14), indexing="ij")
    return np.stack([np.sin(b) * np.cos(a), np.cos(b), np.sin(b) * np.sin(a)], -1).reshape(-1, 3), grid(20, 14, True)


@functools.lru_cache(None)
def _dome(nr=12, na=36):
    r, a = np.meshgrid(np.sin(np.linspace(0, np.pi / 2, nr)), np.linspace(0, 2 * np.pi, na, endpoint=False), indexing="xy")
    return r.ravel(), a.ravel(), grid(na, nr, True)


def frame(n, up=(0, 1, 0)):
    u = unit(np.cross(np.asarray(up, float), n))
    return u, np.cross(n, u)


@functools.lru_cache(None)
def eye_at(i):
    x, y, r = pd.EYES[i]
    P, N = pd.front(np.array([x]), np.array([y]))
    n = unit(N[0] * .55 + np.array([.12 * np.sign(x), .02, .75]))
    return P[0] + n * .055, n, r


def tube(C, r, m=8, up=(0, 0, 1.0)):
    """Ống dọc theo đường C (n,3), bán kính r (n)."""
    t = unit(np.gradient(C, axis=0))
    u = unit(np.cross(np.asarray(up), t))
    v = np.cross(t, u)
    a = np.linspace(0, 2 * np.pi, m, endpoint=False)
    N = u[:, None] * np.cos(a)[None, :, None] + v[:, None] * np.sin(a)[None, :, None]
    P = C[:, None] + N * np.broadcast_to(r, len(C))[:, None, None]
    n = len(C)
    i, j = np.meshgrid(np.arange(n - 1), np.arange(m), indexing="ij")
    q = lambda a, b: (a * m + b % m).ravel()
    I = np.concatenate([np.stack([q(i, j), q(i + 1, j), q(i + 1, j + 1)], 1), np.stack([q(i, j), q(i + 1, j + 1), q(i, j + 1)], 1)])
    return P.reshape(-1, 3), I, N.reshape(-1, 3)


@functools.lru_cache(None)
def _strap():
    th = np.linspace(0, 2 * np.pi, 121)
    y = np.full(121, 1.5)
    yy, rr = pd.Y_[pd.Y_.argsort()], pd.R_[pd.Y_.argsort()]
    for _ in range(12):
        y = .5 * y + .5 * pd.strap_y(np.interp(y, yy, rr) * np.cos(th))
    P, N = pd.body(th, np.interp(y, yy, pd.S_[pd.Y_.argsort()]))
    t = unit(np.gradient(P, axis=0))
    t[0] = t[-1] = unit(t[0] + t[-1])
    w = np.cross(N, t)
    o = [(-.058, .02), (-.046, .062), (0, .070), (.046, .062), (.058, .02)]
    Q = np.stack([P + w * a + N * b for a, b in o], 1)
    I = grid(121, 5)
    return Q.reshape(-1, 3), orient(Q.reshape(-1, 3), I, np.repeat(N, 5, 0)), P, N, th


def pouch(p):
    _, _, P, N, th = _strap()
    i = int(np.argmin(np.abs(th - .82)))
    c, n = P[i], unit(N[i] + np.array([0, .0, .35]))
    u, v = frame(n)
    a = .60 + p["swing"]
    top = c + v * .16                                                    # treo ở mép trên nên đung đưa quanh đó
    du, dv = u * np.cos(a) + v * np.sin(a), -u * np.sin(a) + v * np.cos(a)
    q, I = _limb("foot")
    f = np.sign(q) * np.abs(q) ** .8
    bean = 1 + .10 * np.cos(2.2 * f[:, 1] + .6)
    x, y, z = f[:, 0] * .185 * bean, f[:, 1] * .305, f[:, 2] * .10 + .13
    X = top + (x * p["bag"])[:, None] * du + ((y - .16) * p["bag"])[:, None] * dv + (z * p["bag"])[:, None] * n
    uv = np.stack([.5 + x / .37, .5 - y / .54], 1)
    uv[f[:, 2] < .1] = -1
    return X, I, uv


@functools.lru_cache(None)
def _crown():
    n, m = 168, 9
    ph = np.linspace(0, 2 * np.pi, n, endpoint=False)
    k = np.abs(((ph - np.pi / 2) * 7 / (2 * np.pi) + .5) % 1 - .5) * 2      # 0 ở đỉnh, 1 ở khe
    fr = np.exp(-(((ph - np.pi / 2 + np.pi) % (2 * np.pi) - np.pi) / .40) ** 2)
    top = .11 + (.17 + .10 * fr) * (1 - k)
    h = np.linspace(0, 1, m)[None] * top[:, None]
    r = .285 + .30 * h
    P = np.stack([r * np.cos(ph)[:, None], h, r * np.sin(ph)[:, None] * .92], -1).reshape(-1, 3)
    uv = np.stack([np.repeat((ph / (2 * np.pi) + .25) % 1, m), 1 - h.ravel() / .40], 1)
    # đường nối của vân ở sau lưng
    I = grid(n, m, True)
    I = I[(np.ptp(uv[I][:, :, 0], axis=1) < .5)]
    return P, orient(P, I, P * [1, 0, 1]), uv


def crown(p, inner=False):
    P, I, uv = _crown()
    if inner:
        P, I = P * [.965, 1, .965], I[:, [0, 2, 1]]
    a, b = p["ctilt"], p["crown"]
    P = P * b
    x, y = P[:, 0] * np.cos(a) - P[:, 1] * np.sin(a), P[:, 0] * np.sin(a) + P[:, 1] * np.cos(a)
    return np.stack([x, y + 2.745 + p["cy"], P[:, 2] - .02], 1), I, uv


@functools.lru_cache(None)
def _tongue(nu=13, nv=22):
    u, v = np.meshgrid(np.linspace(-1, 1, nu), np.linspace(0, 1, nv), indexing="ij")
    return u.ravel(), v.ravel(), grid(nu, nv)


def tongue(p, back=False):
    """Lưỡi: một dải mềm, gốc ở miệng, đầu tròn; wag lắc ngang, curl vểnh lên."""
    u, v, I = _tongue()
    L, w = .235 * p["tongue"], .108
    c, n = pd.front(np.array([pd.MOUTH[0] + .005]), np.array([pd.MOUTH[1] + .004]))
    c, n = c[0] + n[0] * .085, unit(n[0] * .4 + [0, 0, 1])
    e = np.clip((v * L - (L - w)) / w, 0, 1) if L > w else v
    half = w * np.sqrt(np.maximum(1 - e * e, 0)) * (.94 + .06 * np.cos(v * 3))
    d = v * L
    a = p["wag"] * v
    k = p["curl"]
    x = u * half * np.cos(a) + d * np.sin(a)
    y = -d * np.cos(a) * (1 - .3 * np.abs(k) * v)
    z = .030 * (1 - u * u) * np.sqrt(np.maximum(1 - e * e, 0)) - .012 * np.exp(-(u / .12) ** 2) * (1 - v) + k * d * v * 1.4 + .05 * np.sin(v * 2.4) * p["tongue"]
    if back:
        z = z - .034 * np.sqrt(np.maximum(1 - e * e, 0)) - .002
        I = I[:, [0, 2, 1]]
    s, t = frame(n)
    return c + x[:, None] * s + y[:, None] * t + z[:, None] * n, I


def mouth(p):
    """Nét miệng; open > 0 thì mở thành miệng tròn."""
    x = np.linspace(-.165, .215, 26)
    k = np.linspace(-1, 1, 26)
    y = pd.MOUTH[1] + .010 + .020 * k + .030 * (k * k - .4)
    P, N = pd.front(x, y)
    C = P + N * .10
    return C, .0135 * p["mouth"] * np.sqrt(np.maximum(1 - k ** 8, .02))


def parts(p):
    """Mọi khối đặc: (tên, đỉnh trong thế giới, tam giác, màu, uv, vân, thông số)."""
    out = []
    D = lambda P: pd.deform(P, p)
    sk = pd.VANG0 * .55 if p["skin"] is None else p["skin"]
    P, I = _core()
    da = dict(coat=.8 * p["bong"], spec=.22, gloss=55.0, sheen=.25, wrap=.5, occ=2.5) if p["bong"] > .05 else None      # trụi lông: da trơn bóng
    out.append(("da", D(P), I, sk, None, None, da or dict(occ=6.0, sheen=0.0, spec=0.0)))
    if p["ngai"] > .03:                                                    # đỏ mặt, và cái rốn
        r, a, I = _dome()
        for i, (x, y, w, h, c) in enumerate(((-.43, 2.04, .095, .062, "#FF8656"), (.47, 2.11, .095, .062, "#FF8656"), (.0, 1.02, .034, .030, "#B4690A"))):
            c0, n = pd.front(np.array([x]), np.array([y]))
            s, t = frame(n[0])
            k = p["ngai"] if i < 2 else 1.0
            Q = c0[0] - n[0] * .010 + (r * np.cos(a) * w * k)[:, None] * s + (r * np.sin(a) * h * k)[:, None] * t
            q2 = np.sqrt((Q[:, 0] / np.interp(Q[:, 1], pd.Y_[pd.Y_.argsort()], pd.R_[pd.Y_.argsort()])) ** 2).clip(0, .999)
            Q[:, 2] = np.interp(Q[:, 1], pd.Y_[pd.Y_.argsort()], pd.R_[pd.Y_.argsort()]) * np.sqrt(1 - q2 ** 2) * pd.DZ - .006
            out.append((f"ma{i}", D(Q), orient(Q, I, np.broadcast_to(n[0], Q.shape)), lin(c), None, None, dict(sheen=0.0, spec=.05, wrap=.5, occ=1.0)))
    for k in (0, 1):
        if p["arm"] > .05:
            u, ph, I = _limb("arm")
            P, N, _ = pd.arm(u, ph, k, p["aL" if k == 0 else "aR"])
            out.append((f"tay{k}", D(P - N * .012), orient(P, I, N), sk, None, None, da or dict(occ=4.0, sheen=0.0, spec=0.0)))
        if p["foot"] > .05:
            q, I = _limb("foot")
            P, N = pd.foot(q, k, p["fL" if k == 0 else "fR"])
            out.append((f"chan{k}", D(P - N * .012), orient(P, I, N), sk, None, None, da or dict(occ=4.0, sheen=0.0, spec=0.0)))
    r, a, I = _dome()
    for k in (0, 1):
        e = p["eL" if k == 0 else "eR"] * p["face"]
        if e < .02:
            continue
        c, n, R = eye_at(k)
        s, t = frame(n)
        tilt = -.06
        s, t = s * np.cos(tilt) + t * np.sin(tilt), t * np.cos(tilt) - s * np.sin(tilt)
        X, Y, Z = r * np.cos(a) * R * e, r * np.sin(a) * R * e * p["lid"], np.sqrt(np.maximum(1 - r * r, 0)) * R * .52 * e
        P = c + X[:, None] * s + Y[:, None] * t + Z[:, None] * n
        g = p["gL" if k == 0 else "gR"]
        uv = np.stack([(r * np.cos(a) - g[0]) / p["pup"], (r * np.sin(a) - g[1]) / p["pup"]], 1) / 2.4
        out.append((f"mat{k}", D(P), orient(P, I, np.broadcast_to(n, P.shape)), lin("#F4F6FA"), np.stack([.5 + uv[:, 0], .5 - uv[:, 1]], 1), tex_eye(),
                    dict(coat=1.0, spec=.25, gloss=90.0, sheen=0.0, wrap=.45, occ=2.0)))
        if p["lid"] < .97:                                               # mí mắt: vòm vàng nằm dưới, lộ ra khi chớp
            Q = c + (r * np.cos(a) * R * .985 * e)[:, None] * s + (r * np.sin(a) * R * .985 * e)[:, None] * t + (Z * .90 - .004)[:, None] * n
            out.append((f"mi{k}", D(Q), orient(Q, I, np.broadcast_to(n, Q.shape)), lin("#EFA51A"), None, None, dict(sheen=.6, wrap=.5, occ=0.0)))
        b = np.linspace(0, 2 * np.pi, 49)
        ring = c + (np.cos(b) * R * 1.04 * e)[:, None] * s + (np.sin(b) * R * 1.04 * e * p["lid"])[:, None] * t + n * .008
        P, I2, N = tube(ring, np.full(49, .021 * min(e, 1)), 8, n)
        out.append((f"vien{k}", D(P), orient(P, I2, N), lin("#FFCB2E"), None, None, dict(sheen=.5, occ=0.0)))
    if p["mouth"] * p["face"] > .02:
        C, rr = mouth(p)
        P, I2, N = tube(C, rr, 8, (0, 1, .01))
        if p["open"] < .98:
            out.append(("mieng", D(P), orient(P, I2, N), lin("#17130F"), None, None, dict(sheen=0.0, spec=.12, occ=0.0)))
        if p["open"] > .02:
            c, n = pd.front(np.array([pd.MOUTH[0] - .03]), np.array([pd.MOUTH[1] - .01]))
            c, n = c[0] + n[0] * .075, unit(n[0] * .4 + [0, 0, 1])
            s, t = frame(n)
            X, Y, Z = r * np.cos(a) * .15, r * np.sin(a) * .125 * p["open"], np.sqrt(np.maximum(1 - r * r, 0)) * .03
            P = c + X[:, None] * s + (Y - .06 * p["open"])[:, None] * t + Z[:, None] * n
            out.append(("mieng_mo", D(P), orient(P, I, np.broadcast_to(n, P.shape)), lin("#3A0E12"), None, None, dict(sheen=0.0, spec=.1, occ=0.0)))
    if p["tongue"] * p["face"] > .04:
        for bk in (False, True):
            P, I2 = tongue(p, bk)
            out.append((f"luoi{int(bk)}", D(P), I2, lin("#F79AAE"), None, None, dict(sheen=.35, spec=.10, gloss=30.0, wrap=.5, occ=1.0)))
    if p["crown"] > .03:
        for k in (False, True):
            P, I2, uv = crown(p, k)
            out.append((f"mien{int(k)}", D(P), I2, lin("#FFE02E"), uv, tex_crown() if not k else None, dict(sheen=.4, spec=.06, occ=1.0)))
    if p["bag"] > .03:
        P, I2, *_ = _strap()
        out.append(("day", D(P), I2, lin("#EEF2F8"), None, None, dict(sheen=.5, spec=.04, occ=2.0)))
        P, I2, uv = pouch(p)
        c = P.mean(0)
        out.append(("tui", D(P), orient(P, I2, P - c), lin("#F6F8FB"), uv, tex_pouch(), dict(sheen=.6, spec=.05, occ=2.0)))
    return out


def solids(full, t, sh):
    a, m, b = (parts(full(q)) for q in (t - sh / 2, t, t + sh / 2))
    A, B = {x[0]: x[1] for x in a}, {x[0]: x[1] for x in b}
    out = []
    for name, P, I, C, uv, tex, par in m:
        V = B[name] - A[name] if name in A and name in B and A[name].shape == B[name].shape else None
        out.append(Mesh(P, I, C, V=V, UV=uv, tex=tex, **par))
    return out
