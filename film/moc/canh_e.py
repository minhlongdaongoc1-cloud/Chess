"""Ô nhịp 12-13 (24,2-27,5 s): cao trào 2. Poddy giũ như chó ướt, lông bay sạch, ngượng chín người; rồi "MỌC!"."""
import functools

import numpy as np

import canh_a as A
import canh_d as D
import hinh as H
from dong import cl, inn, mix, out, path, pulse, ramp, ring, smooth, spr, ss, sss
from long import F32, Cam, Frame, Fur, Mesh, env, lin, light, unit
from nhip import *
from poddy import DEF, HB, VANG0, VANG1, deform

STOP = T(12, 3)                                                           # nhạc ngắt, Poddy trụi lông
XM, XC = -2.72, 2.66
CHAM = T(13, 1, 3)                                                        # dấu nặng rơi xuống
GAY = 2 * np.pi / .275                                                    # nhịp giũ: hai vòng mỗi phách
MC0, MC1 = lin("#F08A00"), lin("#FFD83A")


def camera(t):
    d0 = unit(np.array([0, .10, 1.0]))
    e0, o0 = np.array([0, 2.02, 0]) + d0 * 8.9, np.array([0, 2.02, 0])
    e1, o1 = np.array([0, 2.25, 6.9]), np.array([0, 1.88, 0])
    e2, o2 = np.array([0, 2.12, 5.25]), np.array([0, 1.80, 0])
    e3, o3 = np.array([0, 1.62, 10.9]), np.array([0, 1.47, 0])
    a, b, c = out(ramp(t, NHAY2, NHAY2 + .5), 3), sss(ramp(t, STOP - .10, STOP + .08)), sss(ramp(t, XU - .20, XU + .14))
    e, o = mix(mix(mix(e0, e1, a), e2, b), e3, c), mix(mix(mix(o0, o1, a), o2, b), o3, c)
    g = giu(t)
    s = .09 * float(ring(t - XU, 8, .13)) + .03 * float(ring(t - CHAM, 9, .10)) + .03 * float(ring(t - STOP, 9, .08))
    return dict(eye=e + np.array([.05 * g * np.sin((t - NHAY2) * GAY), s, 0]), to=o + np.array([0, s * 1.3, 0]), fov=30, lens=1.4, focus=float(np.linalg.norm(e - o)) - .4, roll=.022 * g * float(np.sin((t - NHAY2) * GAY - .5)))


def giu(t):
    """Độ mạnh của cú giũ."""
    return float(ramp(t, NHAY2 - .02, NHAY2 + .03) * (1 - ramp(t, STOP - .09, STOP)))


def pose(t):
    if t < NHAY2:
        return D.pose(t)
    g, w = giu(t), (t - NHAY2) * GAY
    q = t - STOP
    p = dict(D.pose(NHAY2 - 1e-3))
    k = float(1 - ramp(t, NHAY2, NHAY2 + .12))                             # xả hơi đã hít
    p.update(q=p["q"] * k + .05 * g * np.sin(2 * w), bulge=p["bulge"] * k, roll=p["roll"] * k + .07 * g * np.sin(w * .5 + .4))
    p["tw"], p["yaw"] = 1.15 * g * np.sin(w), .34 * g * np.sin(w - .7)
    f = .30 + .55 * np.sin(w + 1.0)
    p["aL"], p["aR"] = ((mix(-.95, f, g), .2, .1), (mix(-.95, .30 - .55 * np.sin(w + 1.0), g), .2, .1))
    p["wag"], p["curl"] = 1.1 * g * np.sin(w - 1.2), .5 * g * (1 + np.sin(2 * w))
    p["swing"], p["ctilt"] = 1.0 * g * np.sin(w - .8), .16 * g * np.sin(w - .4)
    p["gL"], p["gR"] = (.30 * g * np.cos(w * .5) + .02, .30 * g * np.sin(w * .5) + .03), (-.30 * g * np.cos(w * .5 + 1) - .02, .30 * g * np.sin(w * .5 + 1) + .03)
    p["open"] = .75 * g
    if t >= STOP - .1:                                                    # đứng hình
        p["tw"] += .10 * float(ring(q, 4, .12))
        p["q"] += -.06 * float(ring(q + .02, 4.5, .12))
        a, b, c, d = T(12, 3, 3), T(12, 4), T(12, 4, 2), T(12, 4, 3)
        p["lid"] = 1 - .93 * (float(pulse(t - a, .03, .035)) + float(pulse(t - a - S16, .03, .035)) + float(pulse(t - c + .03, .03, .035)))
        gz = path(t, (b - .04, (0, .02)), (b + .05, (0, -.40)), (c, (0, -.40)), (c + .07, (0, .02)))
        p["gL"], p["gR"] = (p["gL"][0] + gz[0], p["gL"][1] + gz[1]), (p["gR"][0] + gz[0], p["gR"][1] + gz[1])
        p["pitch"] = .12 * float(smooth(t, b - .02, b + .08) * (1 - smooth(t, c - .02, c + .06)))
        z = float(smooth(t, c, c + .06))
        p["pup"] = mix(1.0, .62, z)
        p["eL"], p["eR"] = 1 + .10 * z, 1 + .10 * z
        p["ngai"] = float(spr(t - c, 3.5, .5)) if t > c else 0.0
        if p["ngai"] == 0:
            p["ngai"] = .031
        p["tongue"] = float(1 - smooth(t, c - .02, c + .05))
        lan = float(out(ramp(t, d, d + .13), 2.4))                          # thụt xuống mây, chỉ còn hai mắt
        p["y"] = -1.30 * lan
        p["q"] += .10 * float(pulse(t - d, .05, .05)) - .05 * lan
        p["aL"] = p["aR"] = tuple(mix(np.array(p["aL"]), np.array([.9, .5, .3]), lan))
        p["mouth"], p["open"] = 1.0, .20 * z + p["open"]
    if t >= XU:                                                           # MỌC!
        u = t - XU
        s = float(spr(u, 3.0, .30))
        c = float(smooth(t, T(13, 2, 4), T(13, 3) - .03))                   # nhún lấy đà
        p.update(y=-1.30 * (1 - s) if u < .12 else max(0.0, .75 * np.sin(np.pi * cl((u - .04) / .46)) ** .9) if u < .50 else 0.0, pitch=0.0, pup=1.0, ngai=0.0, lid=1.0, gL=(.03, .05), gR=(-.03, .05), swing=.6 * float(ring(u - .5, 2.6, .3)), tw=0.0, yaw=0.0, roll=0.0)
        p["lid"] = 1 - .93 * float(pulse(t - T(13, 2, 2), .035, .045))
        p["eL"] = p["eR"] = 1 + .18 * float(pulse(u, .04, .25))
        p["q"] = .20 * float(ring(u + .02, 2.6, .16)) - .16 * float(ring(t - XU - .50, 3.4, .13)) - .24 * c
        p["bulge"] = .16 * c
        o = float(cl(1.15 * smooth(u, 0, .05) * (1 - smooth(t, T(13, 2) - .06, T(13, 2) + .04))))
        p["open"], p["mouth"] = o, 1.0
        p["tongue"], p["wag"] = float(spr(t - T(13, 2), 3.4, .26)) if t > T(13, 2) else 0.0, .3 * float(ring(t - T(13, 2), 3.4, .25))
        ar = float(spr(u, 3.2, .35)) * (1 - float(smooth(t, XU + .42, XU + .62)))
        p["aL"] = p["aR"] = tuple(mix(mix(np.array([-.30, .15, .1]), np.array([1.05, .10, .1]), ar), np.array([-1.0, .2, .1]), c))
        p["fL"] = p["fR"] = (0, -.10 * float(cl(p["y"] * 3)), .02, -.4 * float(cl(p["y"] * 3)))
        p["ctilt"] = .22 * float(ring(t - XU - .5, 4, .16))
        p["cy"] = .30 * float(np.sin(np.pi * cl((u - .08) / .46)) ** 2) - .05 * float(pulse(t - XU - .5, .03, .1))
    return p


def tron(t):
    """Da trơn khi trụi lông; khi mọc lại thì da chìm dưới lông."""
    return float(ramp(t, NHAY2 + .25, NHAY2 + .7) * (1 - ramp(t, XU, XU + .10)))


# ------------------------------------------------------------ lông bay
@functools.lru_cache(None)
def bay():
    """Lúc rời thân, chỗ rời, vận tốc và trục quay của từng sợi."""
    pod = A.data()[2]
    r = np.random.default_rng(77)
    m = pod.m
    tb = NHAY2 + .05 + .84 * r.uniform(size=m) ** 1.25
    q = np.minimum(((tb - NHAY2) / .9 * 40).astype(int), 39)
    P, N, W = np.zeros((m, 3)), np.zeros((m, 3)), np.zeros((m, 3))
    for i in range(40):
        t, o = NHAY2 + (i + .5) * .9 / 40, q == i
        p, a, b = ({**DEF, **pose(t + d)} for d in (0, -.004, .004))
        P0, N0, _ = pod.rest(p)
        P[o] = deform(P0[o], p)
        N[o] = unit(deform(P0[o] + N0[o] * 1e-3, p) - P[o])
        W[o] = (deform(P0[o], b) - deform(P0[o], a)) / .008
    v = N * r.uniform(1.6, 5.2, (m, 1)) + W * r.uniform(.35, .95, (m, 1)) + np.stack([r.normal(0, .8, m), r.uniform(.4, 3.4, m), r.normal(0, .8, m)], 1)
    f = r.uniform(size=m) < .07                                           # vài sợi vụt qua ống kính
    v[f] = v[f] * 1.4 + np.stack([r.normal(0, 1.6, f.sum()), r.uniform(-.5, 2.6, f.sum()), r.uniform(9, 17, f.sum())], 1)
    a = unit(r.normal(size=(m, 3)))
    b = unit(np.cross(a, r.normal(size=(m, 3))))
    return tb, P, v, a, b, r.uniform(-11, 11, m), r.uniform(0, 6.28, m), r.uniform(.6, 1.2, (m, 1))


def _tau(t):
    """Đồng hồ của lông bay: khi nhạc ngắt thì trôi chậm lại."""
    return t if t < STOP else STOP + (t - STOP) * .42


def vi_tri(t):
    tb, P, v, a, b, w, f, h = bay()
    u = np.maximum(_tau(t) - tb, 0)[:, None]
    vt = np.array([0, -.62, 0]) * h
    X = P + (v - vt) * (1 - np.exp(-3.0 * u)) / 3.0 + vt * u
    k = float(out(ramp(t, STOP - .13, STOP + .30), 2.6))                    # màn lông vạch ra hai bên để lộ thân trụi
    d = X - [0, 1.75, 0]
    e = np.sqrt(d[:, 0] ** 2 + (d[:, 1] * 1.1) ** 2)[:, None]
    s = np.where(X[:, 2:] > -.2, 1, .35) * np.exp(-(e / 4.2) ** 2)
    return X + unit(d * [1, .75, 0] + [1e-3, 0, 0]) * k * 4.4 * s, u[:, 0]


def long_bay(t, sh):
    tb, _, _, a, b, w, f, h = bay()
    pod = A.data()[2]
    o = np.flatnonzero((tb < t) & pod.alive)
    X, u = vi_tri(t)
    V = vi_tri(t + sh / 2)[0] - vi_tri(t - sh / 2)[0]
    g = w * u * np.exp(-.5 * u) + f
    Dd = a * np.cos(g)[:, None] + b * np.sin(g)[:, None]
    L = pod.len * 1.15 * cl(1 - (t - XU + .20) / .24) * np.where(h[:, 0] < 1.02, 1 - smooth(t, STOP - .12, STOP + .16), 1)
    M = pod.A.copy()
    M[:, 0], M[:, 5] = L, 0
    N = unit(X - [0, 1.0, 0]) * .5 + [0, .35, .5]
    return Fur(X[o], Dd[o], unit(N[o]), pod.C0[o], pod.C1[o], M[o], V=V[o], two=1.0, tt=1.4, root=.8, K=6)


# ------------------------------------------------------------ thế giới
def tan(P, t):
    """Mây bị thổi dạt: 0 còn nguyên, 1 đã bay."""
    r = np.hypot(P[:, 0], P[:, 2] - .4)
    return cl((t - XU + .01 - r / 70) / .24)


def may(f, t, sh):
    c = D.may()
    if t < XU + .95:
        P = c.P + np.array([0, .05, 0]) * np.sin(t * 1.3 + c.P[:, :1] * .8)
        w = np.stack([.25 * np.sin(c.P[:, 2] * 2 + t * 1.4), .12 * np.cos(c.P[:, 0] * 2 + t), .2 * np.sin(c.P[:, 0] * 1.5 - t * 1.2)], 1) * .6
        g, V = 1.0, None
        if t > XU - .02:
            z = ss(cl((c.P[:, 2:] - .2) / 1.4))                            # mây phía trước hụp xuống cho chữ lộ ra, phía sau tung lên
            dr = unit((c.P - [0, 0, .4]) * [1, 0, 1]) + z * [0, -.95, 0] + (1 - z) * [0, .85, 0]
            e = lambda q: dr * (3.6 * out(tan(c.P, q), 2.0))[:, None]
            k = tan(c.P, t)
            P, V, g = P + e(t), e(t + sh / 2) - e(t - sh / 2), 1 - k ** 1.6
        f.add(c.fur(P=P, V=V, g=g, F=w, kd=1.0, ks=.02, ks2=.10, tt=.8, root=.7))
        mp, mi, mn = D.nen_may()
        k = tan(mp, t)[:, None]
        if k.min() < 1:
            z, h = ss(cl((mp[:, 2:] - .2) / 1.4)), unit((mp - [0, 0, .4]) * [1, 0, 1])
            Q = mp + np.array([0, .05, 0]) * np.sin(t * 1.3 + mp[:, :1] * .8) + (1 - z) * (h * k * .8 - np.array([0, 2.4, 0]) * ss(cl(k * 1.3))) + z * (h - [0, .95, 0]) * 3.6 * out(k, 2.0)
            f.add(Mesh(Q, mi, lin("#B7A8DC"), N=mn, sheen=.1, spec=0.0, wrap=.5, occ=1.6))


def song(P, t, t0=XU - .03, v=46.0):
    return (t - t0) - np.hypot(P[:, 0], P[:, 2] - .3) / v


def dong_co(f, t, sh, k=1.0, mau=0.0):
    """Cỏ và hoa toả ra từ cú nổ. k: độ cao còn lại; mau: 0 xanh, 1 kem."""
    _, co, _, _, hoa = A.data()
    w = song(co.P, t) - co.u * .06
    g = spr(w, 2.6, .34) * (w > 0) * k * (1 + .12 * float(ring(t - CHAM, 4, .15)))
    g *= 1 - .72 * np.exp(-((co.P[:, 0] / .62) ** 2 + ((co.P[:, 2] - 2.15) / .75) ** 2) ** 2)     # cỏ thấp quanh hạt để dấu nặng rõ
    F = H.gio(t, .30)(co.P) + unit(co.P * [1, 0, 1] + [0, 0, 1e-3]) * (1.5 * np.exp(-((w - .03) / .07) ** 2))[:, None]
    if k > .02:
        c = (co.C0, co.C1) if mau <= 0 else (F32(mix(co.C0, lin("#E8D8B4"), mau)), F32(mix(co.C1, lin("#FFF6E2"), mau)))
        f.add(co.fur(g=g, F=F, glow=2.6 * mau, ks=.10, gloss=30.0, tt=1.4, color=c))
        w = song(hoa.C, t) - .10 - hoa.t0 * .35
        q = spr(w, 3.2, .34) * (w > 0) * k
        P = hoa.P * q[hoa.id][:, None] + (hoa.C + np.stack([.03 * np.sin(t * 2 + hoa.C[:, 2] * 3), hoa.h * q, 0 * q], 1))[hoa.id]
        f.add(hoa.fur(P=P, g=q[hoa.id], kd=1.0), shadow=False)


def doi_nui(f, t, sh, k=1.0, mau=0.0):
    """Đồi ruộng bậc thang. k: độ cao còn lại; mau: 0 lúa chín, 1 kem."""
    lua, cay, nha = D.ruong()
    o = np.array([1, k, 1])
    kem = lin("#FFF6E2")
    for tam, V, I, C in lua:
        c = (tam.C0, tam.C1) if mau <= 0 else (F32(mix(tam.C0, kem, mau)), F32(mix(tam.C1, kem, mau)))
        f.add(tam.fur(P=tam.P * o, g=k, glow=2.6 * mau, t=t, sh=sh, F=np.array([.35, -.1, .1]) * (.5 + .5 * np.sin(tam.P[:, :1] * 3 + tam.P[:, 2:] * 1.3 - t * 4)), ks=.12, tt=1.5, K=5, color=c), Mesh(V * o, I, C if mau <= 0 else mix(C, kem, mau), emis=2.6 * mau, sheen=0.0, spec=0.0, wrap=.5, occ=2.0))
    if mau < .3:
        f.add(cay.fur(P=cay.P * o, g=k, t=t, sh=sh, K=5), *[m for q in nha for m in D._nha(q[0] * o, *q[1:])])


def chu_xf(c):
    """M và C trồi lên cùng cú nổ."""
    def xf(q):
        k = float(spr(q - XU, 2.7, .34))
        e = .15 * float(ring(q - XU - .12, 3.0, .20)) + .07 * float(ring(q - CHAM, 4.2, .13)) + .07 * float(ring(q - T(13, 2, 1), 4.2, .13))
        c0 = -.20 * float(smooth(q, T(13, 2, 4), T(13, 3) - .02)) * (1 - float(spr(q - T(13, 3), 3.4, .4)))
        s = 1.12 * (1 + e + c0)
        return H.moved(1.12 * (1 + e + c0) ** -.5, s, x=XM if c == "M" else XC, y=-3.4 * (1 - k))
    return xf


def chu_mc(f, t, sh):
    for c in "MC":
        tam, (mp, mi) = A.data()[3][c]
        xf = chu_xf(c)
        R, o = xf(t)
        g = 1.25 + .35 * float(pulse(t - XU, .1, .25))
        Pw = tam.P @ R.T + o
        f.add(tam.fur(xf, t, sh, g=g, color=(mau(tam.C0, MC0), mau(tam.C1, MC1)), glow=.10, F=np.array([0, -.35, 0]) + H.gio(t, .16)(Pw), ks=.10, gloss=30.0, tt=1.4))
        f.add(Mesh(mp @ R.T + o, mi, MC0 * .5, sheen=0.0, spec=0.0, occ=4.0))


def mau(c, goc):
    """Nhuộm bộ sợi sang màu mới mà giữ độ lệch sáng tối của từng sợi."""
    k = c.mean(1, keepdims=True) / c.mean()
    return F32(goc * mix(1.0, k, .5))


def hat_xf(q):
    """Dấu nặng: hạt giống rơi trước mặt."""
    y = .15 + 26 * max(CHAM - q, 0) ** 1.6 - .05 * float(q > CHAM)
    e = .34 * float(ring(q - CHAM, 5, .09)) + .12 * float(ring(q - T(13, 2), 5, .09))
    return H.moved(.50 * (1 - e * .5), .50 * (1 + e), y=y + .12, z=1.95)


def lights(t):
    ls, en, _ = D.lights(t)
    k = smooth(t, XU - .02, XU + .35)
    if k > 0:
        ls = [light(unit(np.array([-.52, .66, .55])), mix(np.array([1.0, .76, .52]), np.array([1.0, .92, .78]), k), mix(2.3, 2.9, k), vol=0, k=.9), light(unit(np.array([.34, mix(.30, .46, k), -.89])), mix(np.array([1.0, .56, .20]), np.array([1.0, .78, .48]), k), mix(5.6, 3.0, k), vol=1, k=.6, wrap=.2), light((.85, .25, .45), (.50, .60, 1.0), .40, k=0)]
        en = env(sky=mix(np.array([.46, .44, .70]), np.array([.36, .46, .66]), k), gnd=mix(np.array([.42, .32, .34]), np.array([.22, .28, .12]), k), fill=(.05, .05, .05), fog=mix(np.array([1.50, .70, .60]), np.array([1.20, 1.02, .86]), k), fogk=.030, fog0=9.5 + 2 * k, aok=.6)
    return ls, en


def ngay(h):
    """Trời ngày, h = 0 ở chân trời, 1 ở trên cao."""
    a, b, c = np.array([1.75, 1.45, 1.02]), np.array([.62, 1.05, 1.62]), np.array([.07, .36, 1.22])
    return mix(mix(a, b, cl(h / .42) ** .8), c, cl((h - .30) / .70) ** .9)


def sky(t, cam, hz):
    """Bình minh bừng thành ban ngày."""
    im = D.sky(t, cam, hz)
    k = float(smooth(t, XU - .02, XU + .40))
    if k > 0:
        y = np.arange(cam.H, dtype=np.float32)[:, None]
        h = cl((hz - y) / cam.H / .60)[..., None]
        im = mix(im, np.broadcast_to(ngay(h), im.shape), k) * (1 + .9 * float(pulse(t - XU, .03, .16)))
    return im.astype(np.float32)


def nguoi(f, t, sh, pose_fn=None):
    """Poddy với bộ lông đang rụng, trụi, hay mọc lại."""
    pose_fn = pose_fn or pose
    pod = A.data()[2]
    b = tron(t)
    sk = mix(VANG0 * .55, lin("#FFAE0A"), float(ramp(t, NHAY2 + .15, NHAY2 + .6) * (1 - ramp(t, XU, XU + .15))))
    p = lambda q: {**pose_fn(q), "skin": sk, "bong": b}
    if t < STOP:
        ln = cl((bay()[0] - t) / .02 + 1)
    elif t < XU:
        ln = None
    else:
        y = pod.rest(DEF)[0][:, 1]
        u = t - XU - np.abs(y - 1.6) * .03 - pod.A[:, 6] * .03
        ln = (1.0 + .42 * np.exp(-np.maximum(u, 0) / .55)) * spr(u, 2.5, .22) * (u > 0)
    if ln is not None:
        n = float(pulse(t - XU, .04, .22))
        nor = lambda P, q: unit(P - [0, 1.5 + pose_fn(t)["y"], 0]) * 1.4 * n
        f.add(pod.fur(p, t, sh, length=ln, wind=nor if n > .01 else None))
    f.add(*pod.kh.solids(lambda q: {**DEF, **p(q)}, t, sh))


def draw(t, sh, W, Ht):
    cam = Cam(camera, t, sh, W, Ht)
    ls, en = lights(t)
    k = smooth(t, XU, XU + .3)
    f = Frame(cam, ls, en, mix(np.array([0, 1.5, 0]), np.array([0, 1.3, .2]), k), 4.4, 3.6, res=352, nz=90)
    nguoi(f, t, sh)
    if NHAY2 + .05 < t < XU + .05:
        f.add(long_bay(t, sh), step=12, shadow=t < STOP - .12)
    may(f, t, sh)
    doi_nui(f, t, sh)
    if t > XU - .02:
        dong_co(f, t, sh)
        chu_mc(f, t, sh)
        if t > CHAM - .3:
            f.add(H.seed(hat_xf, t, sh, glow=.12))
    f.build()
    hz = cam.cy + cam.f * np.tan(np.arcsin(np.clip(cam.M[2, 1], -1, 1)))
    im = sky(t, cam, hz)
    kk = float(smooth(t, XU + .05, XU + .16))
    q = cam.ground((D.YM - .25) * (1 - float(smooth(t, XU, XU + .08))))      # mặt mây tụt xuống nhường chỗ cho cỏ
    im = np.where(q[..., None] > .02, mix(np.array([.62, .50, .84]), lin("#3F7F1C") * .8, kk).astype(np.float32), im)
    im = f.render(im, np.where(q > .02, q, 0), N=samples(t), seed=int(t * 600))
    return im, dict(ev=1.0 + .22 * float(pulse(t - XU, .02, .10)), bloom=.10, vig=.22, sat=1.05)


def samples(t):
    return 16 if t < STOP or XU - .1 < t < XU + .4 else 12


def text(c, t):
    pass
