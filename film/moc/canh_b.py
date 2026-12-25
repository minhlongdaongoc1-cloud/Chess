"""Ô nhịp 5-6 (8,8-13,2 s): cao trào 1. Chữ P-O-D-D-Y lần lượt đội đất hất Poddy lên; rồi Poddy con mọc như nấm."""
import functools

import numpy as np

import canh_a as A
import hinh as H
from chu import grow
from dong import cl, inn, keys, mix, out, path, pulse, ramp, ring, smooth, spline, spr, ss, sss
from long import F32, Cam, Frame, Fur, Mesh, env, lin, light, unit
from nhip import *
from poddy import DEF, Poddy, deform

K = 1.30                                                                # cỡ chữ
GAP = 3.02
XS = [i * GAP for i in range(5)]
XG = XS[2]                                                              # giữa chữ, nơi Poddy đứng múa
TOP = 2.56 * K
TL = [T(5, 1), T(5, 2), T(5, 3), T(5, 4), T(6, 1)]                      # lúc chân chạm từng chữ
TG = [T(6, 2), T(6, 3), T(6, 4)]                                        # ba cú giậm: 5, rồi 9, rồi cả cánh đồng
BAY = T(6, 4, 3)                                                        # tất cả nhảy lên trời
CAO = 26.0

CHU = {
    "P": H.strokes([(-.62, .38), (-.62, 2.16)], [(-.62, 2.16), (.06, 2.16)], H.arc(.06, 1.57, .62, .59, 90, -90, 9), [(.06, .98), (-.62, .98)], r=.37),
    "O": H.strokes(H.arc(0, 1.28, .74, .90, 0, 360, 22), r=.38),
    "D": H.strokes([(-.66, .38), (-.66, 2.16)], [(-.66, 2.16), (-.14, 2.16)], H.arc(-.14, 1.27, .84, .89, 90, -90, 12), [(-.14, .38), (-.66, .38)], r=.37),
    "Y": H.strokes([(-.76, 2.16), (0, 1.16)], [(.76, 2.16), (0, 1.16)], [(0, 1.16), (0, .38)], r=.39),
}
MAU = [("#B5122E", "#FF6A5E"), ("#C9B8D8", "#FFFFFF"), ("#00707E", "#3FE6D8"), ("#4A23B8", "#A98BFF"), ("#B80F6C", "#FF86BE")]


@functools.lru_cache(None)
def chu():
    r = []
    for i, c in enumerate("PODDY"):
        S = CHU[c]
        P, N = H.on_sdf(S, 78000, 20 + i)
        Tt = np.tile([[0, -1.0, .15]], (len(P), 1))
        c0, c1 = (lin(x) for x in MAU[i])
        r.append((H.Tam(P, N, Tt, .17, c0, c1, wid=.0072, seed=20 + i, area=13.0, lift=.72), H.mesh_sdf(S), c0))
    return r


# ------------------------------------------------------------ máy quay
def camera(t):
    c = XS[2]
    eye = spline(t, (NHAY1 - .10, (0, .994, 8.582)), (NHAY1, (0, .95, 8.6)), (NHAY1 + .26, (.7, 2.6, 14.8)), (T(5, 2) + .1, (2.2, 3.2, 15.4)), (T(5, 4), (5.4, 3.5, 17.4)), (T(6, 1), (6.9, 3.1, 18.2)), (T(6, 2), (c + .3, 2.5, 17.0)), (T(6, 4), (c, 2.0, 15.0)), (BAY, (c, 1.75, 14.2)))
    to = spline(t, (NHAY1 - .10, (0, 1.73, 0)), (NHAY1, (0, 1.75, 0)), (NHAY1 + .26, (.8, 3.95, 0)), (T(5, 2) + .1, (2.5, 3.85, 0)), (T(5, 4), (5.3, 3.75, 0)), (T(6, 1), (6.4, 3.65, 0)), (T(6, 2), (c, 3.05, 0)), (T(6, 4), (c, 2.85, 0)), (BAY, (c, 3.0, 0)))
    if t > BAY:                                                           # vọt theo Poddy lên trời, hụt hơi một nhịp rồi bắt kịp
        u = (t - BAY) / (TRAI - BAY)
        k = inn(u, 2.1)
        eye, to = mix(eye, np.array([c, CAO + 1.5, 9.0]), k), mix(to, np.array([c, CAO + 1.5, 0]), k)
    s = sum(.075 * ring(t - q, 9, .11) for q in TL) + sum(.085 * ring(t - q, 9, .11) for q in TG)
    return dict(eye=eye + np.array([0, s, 0]), to=to + np.array([0, s * 1.3, 0]), fov=30, lens=1.6, focus=float(np.linalg.norm(eye - np.array([eye[0], 1.4, .6]))), roll=.012 * float(ring(t - NHAY1, 5, .2)))


REFS = [lambda t: dict(eye=(1.0, 2.0, 12.0), to=(1.2, 2.2, 0), fov=36), lambda t: dict(eye=(5.6, 3.3, 17.4), to=(5.5, 3.4, 0), fov=36), lambda t: dict(eye=(XG, 1.9, 14.6), to=(XG, 2.2, 0), fov=36)]


@functools.lru_cache(None)
def co():
    return [H.tham(Cam(r, 0, 0, 1920, 1080), 105000, 60 + i, .20, A.CO0, A.CO1, rough=.42, var=.45, w=1.75) for i, r in enumerate(REFS)]


@functools.lru_cache(None)
def hoa():
    return H.puffs(240, seed=9, x=(-6, 19), z=(-9, 6.5), avoid=0.0)


@functools.lru_cache(None)
def may():
    """Mây bông: vài cụm cầu mềm phủ lông trắng."""
    r = np.random.default_rng(4)
    o = []
    for i, (x, y, z, k) in enumerate(((-4.6, 6.2, -14, 1.5), (14.6, 6.9, -16, 1.8), (4.6, 7.0, -19, 1.25), (21.5, 9.8, -14, 1.35), (-10.5, 9.6, -17, 1.6))):
        S = np.array([[a, b, 0, a + .01, b, 0, q] for a, b, q in ((-1.1, 0, .62), (-.35, .35, .82), (.55, .22, .74), (1.25, -.05, .5), (0, -.12, .7))])
        S[:, [0, 3]] *= (1, -1)[i % 2]
        P, N = H.on_sdf(S, 26000, 40 + i)
        o.append((H.Tam(P, N, N + r.normal(size=N.shape) * .5, .30, lin("#C9DCF4"), lin("#FFFFFF"), wid=.016, seed=40 + i, area=17.0, lift=.9), H.mesh_sdf(S, .12), np.array([x, y, z], float), k))
    return o


# ------------------------------------------------------------ Poddy
def foot_y(i, t):
    """Đỉnh chữ thứ i trong thế giới: đất hất lên rồi lún dưới chân."""
    if i == 0:
        k = float(spr(t - TL[0] + .015, 2.5, .40))
        e = 0.0
    else:
        k = float(spr(t - TL[i] + .13, 3.0, .46))
        e = 0.0
    e += -.16 * float(pulse(t - TL[i], .045, .10)) + .10 * float(ring(t - TL[i] - .05, 3.6, .17))
    if t > T(6, 1):
        e += sum(.05 * float(ring(t - q, 4.2, .13)) for q in TG)
    return k, e


def quy_dao(t):
    """(x, y, z, đoạn, tiến độ trong đoạn)."""
    st = 3.10
    if t < NHAY1:
        return 0.0, 0.0, 0.0, -1, 0.0
    for i in range(4):
        if t < TL[i + 1]:
            u = (t - TL[i]) / BEAT
            y = st + 4 * 1.75 * u * (1 - u) if i else st * sss(min(u / .30, 1)) + 4 * 1.55 * u * (1 - u)
            return XS[i] + GAP * sss(u) * .35 + GAP * u * .65, y, 0.0, i, u
    st = 2.90                                                              # đứng dạng chân trên hai nhánh chữ Y
    if t < TG[0]:
        a = TL[4] + .22
        if t < a:
            return XS[4], st, .0, 4, (t - TL[4]) / .22
        u = (t - a) / (TG[0] - a)
        return mix(XS[4], XG, u), mix(st, 0.0, u) + 4 * 1.5 * u * (1 - u), mix(0.0, 2.6, u), 5, u
    for i in range(2):
        if t < TG[i + 1]:
            c = .17                                                         # nhún trên đất
            u = (t - TG[i] - c) / (BEAT - c)
            return XG, 4 * .80 * u * (1 - u) if u > 0 else 0.0, 2.6, 6 + i, u
    u = (t - BAY) / (TRAI - BAY)
    return XG, CAO * inn(u, 1.45) if u > 0 else 0.0, 2.6 * (1 - cl(u)), 8, u


def pose(t):
    if t < NHAY1:
        return A.pose(t)
    x, y, z, i, u = quy_dao(t)
    p = dict(x=x, y=y, z=z, q=0.0, eL=1., eR=1.)
    hit = lambda a: float(pulse(t - a, .045, .075))
    rg = lambda a: float(ring(t - a - .05, 3.4, .15))
    air = lambda u: float(ss(cl(u / .22)) * ss(cl((1 - u) / .20)))
    base = np.array((-.35, .2, .1))
    aL = aR = base
    fl = [0, 0, 0, 0]
    fr = [0, 0, 0, 0]
    k = air(u) if 0 < u < 1 else 0.0
    p["q"] = -.24 * sum(hit(a) for a in TL[1:] + TG) + .10 * sum(rg(a) for a in TL + TG) + .16 * k * abs(1 - 2 * cl(u)) + .22 * float(pulse(t - NHAY1, .05, .16))
    p["bulge"] = .10 * sum(hit(a) for a in TL[1:] + TG)
    g = (0.0, 0.0)
    if i == 0:
        aL = aR = mix(base, np.array((1.0, .15, .2)), k)
        fl[1:] = fr[1:] = [.02 * k, .08 * k, -.7 * k]
        p["roll"] = -.16 * k
        g = (.30, -.25 * k)
    elif i == 1:                                                           # xoay một vòng
        p["yaw"] = 2 * np.pi * sss(cl(u))
        aL = aR = mix(base, np.array((.25, .0, .1)), k)
        fl[1:] = fr[1:] = [.03 * k, 0, -.5 * k]
    elif i == 2:                                                           # hình sao
        aL = aR = mix(base, np.array((.75, .0, .0)), k)
        fl[0], fr[0] = -.24 * k, .24 * k
        fl[1] = fr[1] = .10 * k
        p["roll"] = .20 * k * np.sin(u * np.pi * 2)
        g = (.25, .2)
    elif i == 3:                                                           # lộn nhào
        p["roll"] = -2 * np.pi * sss(cl(u * 1.02))
        p["piv"] = 1.4
        aL = aR = mix(base, np.array((-.9, .5, .3)), k)
        fl[1:] = fr[1:] = [.22 * k, .12 * k, -.3 * k]
        p["q"] -= .12 * k
    elif i == 4:                                                           # dạng chân trên chữ Y, hai tay lên trời
        w = float(spr(t - TL[4] + .06, 4, .5))
        aL = aR = np.array((1.05, .1, .1)) * w + base * (1 - w)
        fl[0], fr[0] = -.50 * w, .50 * w
        g = (0, .1)
    elif i == 5:
        aL = aR = mix(np.array((1.05, .1, .1)), np.array((.85, .4, .1)), cl(u))
        w = 1 - ss(cl((u - .35) / .5))
        fl[0], fr[0] = -.50 * w, .50 * w
        fl[1] = fr[1] = .16 * k
        fl[3] = fr[3] = -.5 * k
        g = (-.2, -.30)
    elif i in (6, 7):
        s = 1 if i == 6 else -1
        w = cl(u)
        aL, aR = np.array((.95 * s * np.sin(np.pi * (.5 + w)) * 1.0 + .1, .2, .1)), np.array((-.95 * s * np.sin(np.pi * (.5 + w)) + .1, .2, .1))
        if u <= 0:
            aL, aR = np.array((.95 * s + .1, .2, .1)), np.array((-.95 * s + .1, .2, .1))
        p["roll"] = .15 * s * np.cos(np.pi * w)
        p["yaw"] = .30 * s * np.sin(np.pi * w)
        fl[1], fr[1] = (.20 * k, .05 * k) if s > 0 else (.05 * k, .20 * k)
        g = (.12 * s * np.cos(np.pi * w), .05)
    if t >= TG[0] and i in (6, 7):
        p["wag"] = .5 * np.sin(2 * np.pi * (t - TG[0]) / BEAT)
    if i == 8:
        c = smooth(t, TG[2] + .10, BAY - .03)
        j = inn(ramp(t, BAY - .02, BAY + .16), 1.3)
        p["q"] += -.30 * c * (1 - j) + .30 * j * (1 - smooth(t, BAY + .12, TRAI))
        p["bulge"] += .16 * c * (1 - j)
        a = np.array((-1.05 * (1 - j) + 1.0 * j, .3, .1))
        b = mix(np.array((-.85, .2, .1)), a, c)
        aL = aR = b
        tk = smooth(t, BAY + .10, TRAI - .02)                              # co tay chân thành quả cầu và xoay tít
        aL = aR = mix(aL, np.array((-1.35, .5, -.6)), tk)
        fl[1:] = fr[1:] = [.34 * tk, -.05 * tk, -.6 * j * (1 - tk)]
        p["yaw"] = 2 * np.pi * 2.0 * inn(ramp(t, BAY + .04, TRAI), 1.8)
        p["arm"] = 1 - ramp(t, TRAI - .10, TRAI - .02)
        p["foot"] = 1 - ramp(t, TRAI - .10, TRAI - .02)
        g = (0, .30 * c)
    p.update(aL=tuple(aL), aR=tuple(aR), fL=tuple(fl), fR=tuple(fr), gL=(g[0] + .02, g[1] + .04), gR=(g[0] - .02, g[1] + .04))
    p["tongue"] = 1.0
    p["wag"] = p.get("wag", 0) + .4 * sum(rg(a) for a in TL + TG)
    p["curl"] = .5 * k + .3 * sum(rg(a) for a in TL + TG)
    p["cy"] = .16 * k * (1 - abs(1 - 2 * cl(u))) if 0 < u < 1 and i != 3 else 0.0
    p["ctilt"] = .12 * sum(rg(a) for a in TL + TG)
    p["swing"] = .55 * k * np.sin(u * 5) + .4 * sum(rg(a) for a in TL + TG)
    s = float(smooth(t, NHAY1 + .01, NHAY1 + .20))
    if s < 1:                                                              # nối êm từ tư thế nhún cuối cảnh trước
        for k_, v in {**DEF, **A.pose(NHAY1 - 1e-4)}.items():
            if v is not None:
                w = p.get(k_, DEF.get(k_))
                m = np.asarray(v, float) * (1 - s) + np.asarray(w, float) * (1 if k_ == "y" else s)
                p[k_] = tuple(m) if m.ndim else float(m)
    return p


# ------------------------------------------------------------ Poddy con
@functools.lru_cache(None)
def con():
    return [Poddy(n, seed=30 + n % 7, wid=w, clumps=c, dai=1.08) for n, w, c in ((56000, .0092, 1300), (12000, .020, 420))]


def _cho():
    """Chỗ mọc: (x, y, z, cỡ, lúc mọc, hướng, nhóm)."""
    r = np.random.default_rng(12)
    L = []
    for a in (-2, -1, 0, 1, 2):                                            # vòng 1: hàng trước, hai bên Poddy
        if a:
            L.append((XG + a * 1.75 + np.sign(a) * .45, 0, 2.9 - abs(a) * .35, .52, TG[0] + .04 + .035 * abs(a), -a * .10, 0))
    for i in range(5):                                                     # vòng 2: trên đầu chữ
        L.append((XS[i], [2.52, 2.52, 2.50, 2.50, 1.75][i] * K, 0, .46, TG[1] + .02 + .03 * abs(i - 2), 0, 0))
    for a in (-1, 1):
        L.append((XG + a * 6.0, 0, 2.2, .58, TG[1] + .12, -a * .22, 0))
        L.append((XG + a * 3.0, 0, 4.7, .50, TG[1] + .10, -a * .10, 0))
    P = []                                                                 # vòng 3: cả cánh đồng
    while len(P) < 34:
        x, z = r.uniform(-13, 13), r.uniform(-15, -2.2)
        if abs(x) < 6.4 + .30 * -z and all(np.hypot(x - a, z - b) > 1.5 for a, b in P) and (z < -3.4 or abs(x) > 7.6):
            P.append((x, z))
    for x, z in P:
        L.append((XG + x, 0, z, r.uniform(.55, .85), TG[2] + .02 + np.hypot(x, z) * .012, -x * .02, 1))
    return L


CON = _cho()


def pose_con(t, d=0.0):
    """Điệu nhảy chung, ăn theo ba cú giậm và cú bay."""
    t = t - d
    s = 1 if int(np.floor((t - TG[0]) / BEAT)) % 2 == 0 else -1
    w = ((t - TG[0]) / BEAT) % 1
    u = max(0, (w - .28) / .72)
    h = 4 * .55 * u * (1 - u) if t < TG[2] else 0.0
    c = np.cos(np.pi * u)
    p = dict(y=h, q=-.22 * float(pulse(w * BEAT, .045, .07)) + .10 * float(ring(w * BEAT - .05, 3.6, .12)), roll=.16 * s * c, aL=(.9 * s * c, .2, .1), aR=(-.9 * s * c, .2, .1), wag=.4 * s * c, ctilt=.08 * s * c, gL=(0, .1), gR=(0, .1))
    if t > TG[2]:
        k = smooth(t, TG[2] + .10, BAY - .03)
        j = inn(ramp(t, BAY - .02, BAY + .20), 1.4)
        a = -.9 * (1 - k) - 1.0 * k * (1 - j) + 1.0 * j
        p.update(roll=p["roll"] * (1 - k), aL=(a, .3, .1), aR=(a, .3, .1), q=p["q"] * (1 - k) - .30 * k * (1 - j) + .28 * j, bulge=.15 * k * (1 - j), y=13.0 * max(0, t - BAY) ** 1.25 * 1.6, gL=(0, .3 * k), gR=(0, .3 * k))
    return p


def dat_con(goc, x, y, z, k, t0, yaw, t, sh):
    """Chép bộ sợi/khối của Poddy con ra chỗ (x, y, z), phồng lên theo lò xo từ lúc t0."""
    g, g0, g1 = (float(spr(q - t0, 3.0, .36)) if q > t0 else 0.0 for q in (t, t - sh / 2, t + sh / 2))
    if g < .02:
        return []
    c, s = np.cos(yaw), np.sin(yaw)
    R = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
    o = np.array([x, y, z])
    S = lambda g: np.diag([k * min(1.0, .4 + .6 * g) if g < 1 else k / (1 + .35 * (g - 1)), k * g, k * min(1.0, .4 + .6 * g) if g < 1 else k / (1 + .35 * (g - 1))])
    M, dM = R @ S(g), R @ (S(g1) - S(g0))
    out = []
    for q in goc:
        P = q.P @ M.T + o
        V = (q.V @ M.T if q.V is not None else 0) + q.P @ dM.T
        if isinstance(q, Fur):
            a = q.A.copy()
            a[:, 0] *= k
            a[:, 1] *= k
            Q = q.Q @ M.T
            out.append(Fur(P, unit(q.D @ R.T), unit(q.N @ R.T), q.C0, q.C1, a, V=V, F=q.F @ R.T, Q=Q, dens=q.c.dens / k ** 2))
        else:
            c_ = q.c
            out.append(Mesh(P, q.I, q.C, V=V, UV=q.UV, tex=q.tex, spec=c_.spec, gloss=c_.gloss, coat=c_.coat, sheen=c_.sheen, emis=c_.emis, wrap=c_.wrap, occ=c_.occ, two=c_.two))
    return out


# ------------------------------------------------------------ ánh sáng, trời
def lights(t):
    n = smooth(t, NHAY1, NHAY1 + .8)                                      # bình minh -> giữa ngày
    ls = [light(unit(np.array([-.50, .80, .60])), mix((1.0, .90, .74), (1.0, .95, .86), n), mix(3.1, 3.0, n), vol=0, k=.8), light((.55, .42, -.75), mix((1.0, .72, .40), (1.0, .86, .62), n), mix(2.6, 2.1, n), vol=1, k=.7, wrap=.15), light((.8, .3, .5), (.5, .7, 1), .30, k=0)]
    en = env(sky=mix((.34, .44, .64), (.34, .50, .80), n), gnd=mix((.20, .26, .10), (.22, .30, .10), n), fill=(.05, .05, .05), fog=mix((1.45, .86, .50), (.62, .86, 1.15), n), fogk=mix(.034, .020, n), fog0=mix(10.5, 20.0, n), aok=.55)
    return ls, en, n


def sky(t, cam, n):
    a = A.sky(max(t, NHAY1 - 1e-3), cam, 1.0, 1.0) if n < 1 else 0
    v = (np.arange(cam.H) + .5) / cam.H
    e = np.arctan2(cam.M[2, 1] * cam.f + (cam.cy - v * cam.H) * cam.M[1, 1], cam.f)       # góc ngẩng
    h = cl(e / .55)[:, None]
    ngay = mix(np.array([.34, .82, 1.45]), np.array([.004, .115, .92]), h ** .62)
    d = cl((t - BAY) / (TRAI - BAY)) ** 2
    ngay = mix(ngay, np.array([.006, .05, .42]), d)                       # càng lên cao trời càng thẫm
    c = np.broadcast_to(ngay[:, None], (cam.H, cam.W, 3))
    return (a * (1 - n) + c * n).astype(np.float32)


def draw(t, sh, W, Ht):
    _, co_a, pod, _, hoa_a = A.data()
    cam = Cam(camera, t, sh, W, Ht)
    ls, en, n = lights(t)
    cx = float(np.interp(t, [NHAY1, T(6, 1), T(6, 3)], [1.2, 6.0, XG]))
    up = quy_dao(t)[1] if t > BAY else 0.0
    f = Frame(cam, ls, en, (cx, 2.6 + up, .6), 8.4 if t > T(5, 1, 3) else 6.0, 6.0, res=352, nz=80)
    bg = sky(t, cam, n)
    gio = H.gio(t, .30)
    if t < NHAY1 + .09:                                                    # hạt và hai lá mầm chìm xuống, nhường chỗ cho chữ P
        k = float(1 - ss(cl((t - NHAY1) / .08)))
        f.add(H.seed(lambda q: H.moved(.30 * k + .01, .30 * k + .01, y=.085 - .3 * (1 - k), z=A.SEED[2]), t, sh, glow=.28))
        for sg in (-1, 1):
            f.add(H.leaf(A.SEED + [0, .30 * k - .1 * (1 - k), 0], (sg * .8, .72, .1), (0, 1, 0), .30 * k + .01, .085 * k + .004, "#7DDC3A", curl=.6, emis=.10))

    def hits(P):                                                          # sóng lan trên cỏ từ mỗi cú giậm
        F = np.zeros_like(P)
        for a, x, z, k in [(TL[0], 0, 0, 1.4)] + [(q, XS[i + 1], 0, .8) for i, q in enumerate(TL[1:])] + [(q, XG, 2.6, 1.7) for q in TG]:
            if not a < t < a + 1.2:
                continue
            r = P - np.array([x, 0, z])
            d = np.hypot(r[:, 0], r[:, 2])
            w = (t - a) * 9.0 - d
            F += r * (k * np.exp(-(w / .55) ** 2) * np.exp(-(t - a) * 1.6) / (d + .1))[:, None]
        return F * [1, 0, 1]
    if t < BAY + .20:
        f.add(co_a.fur(F=gio(co_a.P) + hits(co_a.P), ks=.10, gloss=30.0, tt=1.4))
        gx = float(spr(t - NHAY1 - .02, 3, .5))
        for c in co():
            f.add(c.fur(g=gx, F=gio(c.P) + hits(c.P), ks=.10, gloss=30.0, tt=1.4))
        for h, k in ((hoa_a, 1.0), (hoa(), gx)):
            C = h.C + np.stack([.03 * np.sin(t * 2 + h.C[:, 2] * 3), h.h * k, 0 * h.h], 1) + hits(h.C) * .12
            f.add(h.fur(P=h.P * k + C[h.id], g=np.full(h.n, k), kd=1.0), shadow=False)
        # M và C của chữ MỌC thụt xuống đất
        if t < NHAY1 + .30:
            lob = np.array([0, 1.4, .1])
            for c, x in (("M", A.XM), ("C", A.XC)):
                tam, (mp, mi) = A.data()[3][c]

                def xf(q, c=c, x=x):
                    y, e = A.rise(c, min(q, NHAY1))
                    z = cl((q - NHAY1 + .02) / .20)
                    return H.moved((1 + e) ** -.5, 1 + e, x=x, y=y - 3.4 * z * z + .22 * float(pulse(q - NHAY1 + .06, .04, .05)))
                R, o = xf(t)
                Pw = tam.P @ R.T + o
                f.add(tam.fur(xf, t, sh, F=np.array([0, -.35, 0]) + H.gio(t, .16)(Pw), ks=.10, gloss=30.0, tt=1.4))
                f.add(Mesh(mp @ R.T + o, mi, A.CO0 * .5, sheen=0.0, spec=0.0, occ=4.0))
        # P O D D Y
        for i, (tam, (mp, mi), c0) in enumerate(chu()):
            if t < TL[i] - .14:
                continue

            def xf(q, i=i):
                k, e = foot_y(i, q)
                b = 0.0
                if q > T(6, 1):
                    w = (q - TG[0]) / BEAT
                    b = .05 * np.sin(np.pi * w) * (1 if i % 2 else -1) * smooth(q, TG[0], TG[0] + .2)
                return H.moved(K * (1 + e) ** -.5, K * (1 + e), x=XS[i], y=-3.6 * (1 - k), rz=b)
            R, o = xf(t)
            Pw = tam.P @ R.T + o
            q = t - TL[i]
            w = np.exp(-(((TOP - Pw[:, 1]) / 9.0 - q) / .05) ** 2) * np.exp(-max(q, 0) * 2) if q > 0 else 0.0            # vệt sáng chạy xuống từ chỗ bị giẫm
            f.add(tam.fur(xf, t, sh, F=np.array([0, -.42 - 2.4 * float(ring(t - TL[i] - .02, 3.6, .16)), 0]) + H.gio(t, .14)(Pw), glow=.5 * w, ks=.14, gloss=36.0, wk=K, dens=tam.dens / K ** 2))
            f.add(Mesh(mp @ R.T + o, mi, c0 * .5, sheen=0.0, spec=0.0, occ=4.0))
        for i, (tam, (mp, mi), o, k) in enumerate(may()):
            xf = lambda q, i=i, o=o, k=k: H.moved(k, k, x=o[0] + .12 * (q - NHAY1), y=o[1] + .10 * float(pulse((q - NHAY1) % BEAT, .05, .2)) + 6.0 * (1 - float(spr(q - NHAY1 - .10 - i * .05, 1.4, .6))), z=o[2])
            R, c = xf(t)
            f.add(tam.fur(xf, t, sh, kd=1.05, ks=.02, wk=k, dens=tam.dens / k ** 2), shadow=False)
            f.add(Mesh(mp @ R.T + c, mi, lin("#C9DCF4") * .9, sheen=0.0, spec=0.0, occ=0.0), shadow=False)
        # Poddy con
        if t > TG[0]:
            g = [None, None]
            for x, y, z, k, t0, yaw, nh in CON:
                if t < t0:
                    continue
                if g[nh] is None:
                    ps = lambda q: pose_con(q, .0 if nh == 0 else .012)
                    g[nh] = con()[nh](ps, t, sh, K=6)
                f.add(*dat_con(g[nh], x, y, z, k, t0, yaw, t, sh), shadow=y > 0 or z > -4)
    full = lambda q: {**DEF, **pose(q)}
    f.add(pod.fur(pose, t, sh), *pod.kh.solids(full, t, sh))
    f.build()
    q = cam.ground(0.0)
    bg = np.where(q[..., None] > 0, (A.CO0 * .4 * .5)[None, None] * (1 - cl(1 - q * 16)[..., None]) + bg * cl(1 - q * 16)[..., None], bg)
    im = f.render(bg, q, N=samples(t), seed=int(t * 600))
    return im, dict(ev=1.0, bloom=.07, vig=.20, sat=1.06)


def samples(t):
    return 14


def text(c, t):
    a, b = T(6, 1), BAY - .20
    s = "Linh thú của Nature’s Way"
    grow(c, t, s, 960, 150, 96, a, b, lag=.018, out=.10)
