"""Nửa sau ô nhịp 13 tới hết (27,5-33 s): chữ MỌC cuộn thành mặt trời, cái cây mọc lên, logo thành hình; Poddy đọc khuyến cáo; hạt rơi vào chỗ dấu phẩy."""
import functools
import os

import numpy as np

import bieu_tuong as B
import canh_a as A
import canh_d as D
import canh_e as E
import hinh as H
from chu import grow, line, paint
from dong import cl, inn, mix, out, path, pulse, ramp, ring, smooth, spr, ss, sss
from long import F32, Cam, Frame, Fur, Mesh, env, lin, light, unit
from nhip import *
from poddy import DEF, VANG0

DI = T(13, 3)                                                             # Poddy nhảy đi, chữ tan ra
DAP = T(14, 1, 3)                                                         # Poddy rơi xuống cạnh logo
XC, YC, XP = 1.35, 1.50, 4.98                                             # tâm khung hình; chỗ Poddy đứng
S0, Y0 = 1.60, .10                                                        # biểu tượng lúc mới mọc: to hơn, chạm đất
YB = 2.026                                                                # chân biểu tượng khi đã nằm trên dòng chữ
KEM = np.array([5.2, 4.55, 3.35], np.float32)
HAT = (T(15, 3), T(15, 3, 2) + .06)                                       # hạt căng tròn trên cây, rồi rụng
CAU = "Thực phẩm này không phải là thuốc và không có tác dụng thay thế thuốc chữa bệnh".split()


@functools.lru_cache(None)
def giong():
    """Giọng đọc: lúc bắt đầu từng chữ và độ mở miệng theo từng khung; chưa có file thì chia đều."""
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "giong.npz")
    if os.path.exists(p):
        z = np.load(p)
        return z["chu"], z["mo"], float(z["dau"])
    t0 = T(14, 2)
    w = t0 + np.arange(18) * .178
    t = np.arange(240) / 60
    return w, np.where(t < 17 * .178, np.abs(np.sin(np.pi * t / .178)), 0), t0


def camera(t):
    u = float(sss(ramp(t, DI, LOGO - .04)))
    d = 10.9 ** (1 - u) * 26 ** u
    hh = mix(10.9 * np.tan(np.radians(15)), 3.1, u) * (1 - .012 * float(ramp(t, LOGO, 33)))
    x, y = XC * float(sss(ramp(t, LOGO - .45, LOGO + .30))), mix(1.47, YC, u)
    s = .05 * float(ring(t - LOGO, 8, .12)) + .055 * float(ring(t - DAP, 9, .11)) + .018 * float(ring(t - KET, 9, .09))
    return dict(eye=(x, y + .15 * (1 - u) + s, d), to=(x, y + s * 1.05, 0), fov=2 * np.degrees(np.arctan(hh / d)), lens=1.4 * (1 - u) + .15, focus=d - .4)


def kem(t):
    """0: đồng cỏ ban ngày; 1: nền kem."""
    return float(smooth(t, DI + .14, LOGO - .10))


# ------------------------------------------------------------ biểu tượng
def dat(P, t):
    """Biểu tượng to sát đất lúc vừa mọc xong, rồi được dòng chữ đội lên, thu về đúng cỡ."""
    k = float(spr(t - LOGO + .13, 2.7, .44)) if t > LOGO - .13 else 0.0
    s = mix(S0, 1.0, k)
    n = .05 * float(ring(t - LOGO + .02, 3.2, .16)) + .035 * float(ring(t - DAP, 4.2, .13)) + .03 * float(ring(t - KET - .02, 4.6, .12))
    return (P - [0, YB, 0]) * [s * (1 - n * .5), s * (1 + n), s] + [0, mix(Y0, YB, k), 0], s


@functools.lru_cache(None)
def dan():
    """Ghép từng sợi của M và C với một chỗ trên mặt trời."""
    r = np.random.default_rng(8)
    M = A.data()[3]
    tam = [M[c][0] for c in "MC"]
    n = tam[0].n
    src = np.concatenate([tam[0].P[:, 0] + E.XM, tam[1].P[:, 0] + E.XC])
    dst = B.nang()[0]
    i, j = np.argsort(src + r.normal(0, .5, 2 * n)), np.argsort(dst.P[:, 0] + r.normal(0, .5, dst.n))
    to = np.empty(2 * n, int)
    to[i] = j
    y = np.concatenate([tam[0].P[:, 1], tam[1].P[:, 1]])
    t0 = DI + .02 + .30 * (1 - cl(y / 2.6)) + r.uniform(0, .12, 2 * n)
    return to, t0, r.uniform(0, 1, (2 * n, 3)), n


def nguon(t):
    """Vị trí và hướng của các sợi khi còn nằm trên M và C."""
    P, Dd = [], []
    for c in "MC":
        tam = A.data()[3][c][0]
        R, o = E.chu_xf(c)(t)
        P.append(tam.P @ R.T + o)
        Dd.append(unit(tam.D @ R.T))
    return np.concatenate(P), np.concatenate(Dd)


def bay_ve(t):
    """Sợi rời chữ, cuộn đúng một vòng quanh tâm rồi đậu vào mặt trời."""
    to, t0, w, _ = dan()
    g = B.nang()[0]
    Ps, Ds = nguon(t)
    u = sss(ramp(t, t0, t0 + .62))
    Pt, s = dat(g.P[to], t)
    c = np.array([0, 1.5, 0])
    k = np.sin(np.pi * u)
    X = (Ps - c) * (1 - u)[:, None] + (Pt - c) * u[:, None]
    X = X * (1 + .22 * k)[:, None] + (w - .5) * k[:, None] * [.9, .9, .6] - np.stack([0 * k, 0 * k, .75 * k], 1)
    a = 2 * np.pi * u
    ca, sa = np.cos(a), np.sin(a)
    rot = lambda v: np.stack([v[:, 0] * ca - v[:, 1] * sa, v[:, 0] * sa + v[:, 1] * ca, v[:, 2]], 1)
    X = rot(X) + c
    X[:, 1] = np.where(X[:, 1] < .06, .06 + (.06 - X[:, 1]) * .55, X[:, 1])    # không chui xuống đất
    return X, unit(rot(Ds * (1 - u)[:, None] + g.D[to] * u[:, None])), u, s


def mat_troi(f, t, sh):
    g, (Q, I, C), _ = B.nang()
    dap = .30 * float(pulse(t - LOGO, .03, .22)) + sum(.10 * float(pulse(t - b, .04, .20)) for b in (T(14, 3), T(15), T(15, 3))) + .22 * float(pulse(t - KET, .03, .16))
    if t < LOGO:
        to, _, _, n = dan()
        P, Dd, u, s = bay_ve(t)
        V = bay_ve(t + sh / 2)[0] - bay_ve(t - sh / 2)[0]
        M = [A.data()[3][c][0] for c in "MC"]
        A0 = np.concatenate([m.A for m in M])
        L0 = np.concatenate([m.ln for m in M]) * 1.25
        k = u[:, None]
        AA = A0 * (1 - k) + g.A[to] * k * [1, s, 1, 1, 1, 1, 1, 1]
        AA[:, 0], AA[:, 5] = L0 * (1 - u) + g.ln[to] * s * u * (1 + dap), AA[:, 5] * np.abs(2 * u - 1)
        AA[:, 6] = A0[:, 6]
        c0 = np.concatenate([E.mau(m.C0, E.MC0) for m in M]) * (1 - k) + g.C0[to] * k
        c1 = np.concatenate([E.mau(m.C1, E.MC1) for m in M]) * (1 - k) + g.C1[to] * k
        N0 = np.concatenate([m.N for m in M]) * (1 - k) + g.N[to] * k + np.array([0, .2, .3]) * np.sin(np.pi * k)
        f.add(Fur(P, Dd, unit(N0), c0, c1, AA, V=V, F=np.array([0, -.35, 0]) * (1 - k), ks=.10, gloss=30.0, tt=1.2, two=1.0))
        h = 2.6 * (1 - (t - DI) / .30) - .12                                 # lõi của M và C hạ xuống theo mép lông đang bay
        if h > .05:
            for c in "MC":
                mp, mi = A.data()[3][c][1]
                R, o = E.chu_xf(c)(t)
                q = mp @ R.T + o
                q[:, 1] = np.minimum(q[:, 1], h)
                f.add(Mesh(q, mi, E.MC0 * .5, sheen=0.0, spec=0.0, occ=4.0))
        z = float(smooth(t, DI + .50, LOGO - .02))
        if z > .02:
            Pm, _ = dat(Q, t)
            f.add(Mesh((Pm - [0, Y0, 0]) * [z, z, 1] + [0, Y0, -.03], I, C, sheen=.2, spec=0.0, wrap=.6, occ=1.0))
        return
    P, s = dat(g.P, t)
    V = dat(g.P, t + sh / 2)[0] - dat(g.P, t - sh / 2)[0]
    w = np.array([1.0, .2, 0]) * (.10 * np.sin(P[:, :1] * 2.2 - t * 3.0 + P[:, 1:2]))
    f.add(g.fur(P=P, V=V, g=s * (1 + dap), wk=s, F=w, ks=.06, tt=.8, root=.55))
    f.add(Mesh(dat(Q, t)[0], I, C, sheen=.2, spec=0.0, wrap=.6, occ=1.0))


def cai_cay(f, t, sh):
    g, (Q, I, qe, gm, C) = B.cay()
    fr = 1.20 * float(ramp(t, DI + .20, LOGO + .02)) ** 1.15
    if fr <= .02:
        return
    lon = lambda e: ss(cl((fr - e) / .17)) * (1 + .20 * np.exp(-((fr - e - .20) / .07) ** 2))   # cành to dần, lá bung hơi quá rồi về
    w = lon(g.e)
    o = w > .02
    if t < LOGO + .25:
        P0 = g.giua + (g.P - g.giua) * w[:, None]
        q = lon(qe)
        Q0, J = gm + (Q - gm) * q[:, None], I[(q[I] > .05).all(1)]
    else:
        P0, w, Q0, J = g.P, np.ones(g.n), Q, I
    n = .9 * float(pulse(t - LOGO, .03, .25)) + .5 * float(pulse(t - DAP, .03, .2)) + .5 * float(pulse(t - KET, .03, .2))
    ph = P0[:, 0] * 3.1 + P0[:, 1] * 2.3
    lac = lambda P, q: P + np.stack([(.010 + .012 * n) * np.sin(q * 5.0 + ph), (.006 + .010 * n) * np.cos(q * 6.1 + ph * 1.3), 0 * ph], 1) * (cl((g.e - .35) / .5) ** 1.5)[:, None]
    P, s = dat(lac(P0, t), t)
    V = dat(lac(P0, t + sh / 2), t + sh / 2)[0] - dat(lac(P0, t - sh / 2), t - sh / 2)[0]
    if o.any():
        f.add(g.fur(P=P, V=V, g=w * s, wk=s, ks=.10, ks2=.25, gloss=30.0, tt=.5, root=.6))
        if len(J):
            f.add(Mesh(dat(Q0, t)[0], J, C, sheen=.15, spec=.04, wrap=.5, occ=1.0))


def dong_chu(f, t, sh):
    ds, (c, _, _) = B.chu()
    for i, (g, (Q, I), b) in enumerate(ds):
        t0 = LOGO + .02 + i * S16 / 2
        if t < t0:
            continue

        def xf(q, P, i=i, b=b, t0=t0):
            k = float(spr(q - t0, 3.3, .36))
            k += .10 * float(ring(q - DAP - .012 * (9 - i), 4.4, .12)) + .13 * float(ring(q - KET - .010 * abs(i - 5.5), 4.8, .11))
            return b + (P - b) * [1 + .16 * (1 - k), k, 1]
        k = float(spr(t - t0, 3.3, .36))
        if k < .03:
            continue
        dai, mau, sang = min(k, 1.0), None, None
        if t > KET:                                                       # hạt vừa chạm chỗ, một vòng lông vàng lan ra hai đầu dòng chữ
            w = t - KET - .078 * np.abs(g.P[:, 0] - c[0])
            v = np.where(w > 0, np.exp(-((w - .050) / .038) ** 2), 0)
            dai, sang, v = 1 + 2.1 * v, .35 * v, v[:, None] ** .7
            mau = g.C0 * (1 - v) + lin("#E88A00") * v, g.C1 * (1 - v) + lin("#FFD21E") * v
        f.add(g.fur(P=xf(t, g.P), V=xf(t + sh / 2, g.P) - xf(t - sh / 2, g.P), g=dai, color=mau, glow=sang, ks=.07, ks2=.12, gloss=26.0, tt=.15, root=.7))
        f.add(Mesh(xf(t, Q), I, lin("#0C0C0D"), sheen=.10, spec=.03, wrap=.4, occ=1.0))


def hat(q):
    """Hạt căng ra trên cây, rụng, rơi vào chỗ dấu phẩy."""
    _, (c, cao, rong) = B.chu()
    a, b = HAT
    k = float(spr(q - a, 3.6, .34)) if q > a else 0.0
    p0 = np.array([.62, 3.30, .22])
    u = cl((q - b) / (KET - b))
    y = mix(p0[1], c[1], u * u)
    e = -.34 * float(ring(q - KET, 5.0, .10)) + .22 * float(cl(u * 1.4) * (u < 1)) + .06 * float(ring(q - a, 5, .12))
    s = cao / 1.45 * k * mix(1.0, 1.22, float(ss(u)))
    R, o = H.moved(s * .78 * (1 - e * .5), s * (1 + e), x=mix(p0[0], c[0], u), y=y - (s * .72 * (1 - (1 + e)) * .0), z=mix(.25, .10, u), rz=.5 * (1 - u) * np.sin(q * 9) * .4)
    return R, o


# ------------------------------------------------------------ Poddy
def pose(t):
    if t < DI:
        return E.pose(t)
    if t < DAP - .5:                                                       # bật lên khỏi khung hình
        p = dict(E.pose(DI - 1e-3))
        j = float(inn(ramp(t, DI - .02, DI + .36), 1.5))
        k = float(spr(t - DI + .02, 4, .5))
        p.update(y=7.5 * j, q=mix(p["q"], .22, k), bulge=p["bulge"] * (1 - k), wag=.5, open=.8 * k, tongue=0.0)
        p["aL"] = p["aR"] = tuple(mix(np.array(p["aL"]), np.array([-1.15, .1, .1]), k))
        p["fL"] = p["fR"] = (0, -.12 * k, 0, -.6 * k)
        return p
    q = t - DAP
    y = 60 * max(-q, 0) ** 2 * .5
    p = dict(x=XP, z=.9, size=.90, y=y, q=.10 * float(cl(y)) - .30 * float(pulse(q, .025, .07)) + .11 * float(ring(q - .06, 3.2, .20)), bulge=.14 * float(pulse(q, .025, .08)))
    w, mo, d = giong()
    i = (t - d) * 60
    m = float(np.interp(i, np.arange(len(mo)), mo)) if 0 <= i < len(mo) - 1 else 0.0
    noi = float(smooth(t, d - .12, d + .02) * (1 - smooth(t, w[-1], w[-1] + .10)))
    x = float(cl((t - w[0]) / (w[-1] - w[0])))
    p["open"], p["tongue"] = .85 * m, 1.0 - noi if t > DAP - .2 else 1.0
    g = path(t, (DAP, (-.20, .02)), (DAP + .10, (0, .04)), (d - .12, (0, .04)), (d, (-.30, -.24)), (min(w[-1] - .02, HAT[0] - .06), (-.02, -.33)), (HAT[0] - .02, (-.02, -.33)), (HAT[0] + .08, (-.27, .22)), (HAT[1] + .06, (-.27, .22)), (KET, (-.34, -.02)), (KET + .14, (-.34, -.02)), (KET + .22, (.0, .04)))
    if t < KET + .30:
        p["gL"], p["gR"] = (g[0] + .03, g[1]), (g[0] - .03, g[1])
    j = float(pulse(t - KET, .03, .10))
    p["eL"] = p["eR"] = 1 + .10 * float(smooth(t, HAT[0], HAT[0] + .08) * (1 - smooth(t, KET + .16, KET + .24)))
    p["lid"] = 1 - .93 * sum(float(pulse(t - b, .035, .045)) for b in (T(14, 1, 4) + .06, w[min(7, len(w) - 1)], KET + .16))
    p["yaw"] = -.16 * float(smooth(t, DAP, DAP + .15)) * (1 - .5 * noi) + .05 * noi * np.sin(t * 5.2) - .10 * float(smooth(t, HAT[0], HAT[0] + .1) * (1 - smooth(t, KET + .16, KET + .28)))
    p["roll"] = .035 * noi * np.sin(t * 2 * np.pi / BEAT / 2)
    p["q"] += .022 * noi * np.sin(t * 2 * np.pi / BEAT * 2) + .05 * j - .04 * float(ring(t - KET - .16, 3.4, .14))
    tay = float(spr(t - d + .12, 3, .4)) * float(1 - smooth(t, w[-1], w[-1] + .2))   # tay chỉ sang logo
    vui = float(spr(t - KET, 3.4, .35)) if t > KET else 0.0
    p["aL"] = (-.30 + .80 * tay + .10 * tay * np.sin(t * 2 * np.pi / BEAT) + 1.25 * vui + .35 * float(cl(y)), .15, .1)
    p["aR"] = (-.30 + 1.25 * vui + .35 * float(cl(y)) - .08 * noi * np.sin(t * 2 * np.pi / BEAT), .15, .1)
    p["swing"] = .7 * float(ring(q, 2.6, .28))
    p["wag"] = .35 * float(ring(t - KET - .22, 3.4, .25))
    if t > KET + .18:
        p["tongue"] = float(spr(t - KET - .18, 3.4, .28))
    elif t > w[-1]:
        p["tongue"] = 0.0
    p["cy"] = .34 * float(np.sin(np.pi * cl((q - .02) / .30)) ** 1.0) * float(q > 0) - .05 * float(pulse(q - .32, .03, .08))
    p["ctilt"] = .25 * float(ring(q - .30, 4, .16)) + .12 * float(ring(t - KET, 4, .16))
    p["fL"] = p["fR"] = (0, 0, 0, -.5 * float(cl(y)))
    return p


def lights(t):
    k = kem(t)
    if k <= 0:
        return E.lights(t)
    d = lambda a, b: mix(np.array(a, float), np.array(b, float), k)
    ls = [light(unit(d((-.52, .66, .55), (-.46, .62, .64))), d((1.0, .92, .78), (1.0, .96, .90)), mix(2.9, 2.7, k), vol=0, k=.85), light(unit(d((.34, .46, -.89), (.50, .55, -.67))), d((1.0, .78, .48), (1.0, .84, .60)), mix(3.0, 2.0, k), vol=1, k=.6, wrap=.2), light((.85, .25, .45), (.60, .70, 1.0), .40, k=0)]
    en = env(sky=d((.36, .46, .66), (.40, .40, .42)), gnd=d((.22, .28, .12), (.40, .34, .24)), fill=(.05, .05, .05), fog=d((1.20, 1.02, .86), KEM), fogk=.030 * (1 - k), fog0=11.5 + 15 * float(sss(ramp(t, DI, LOGO - .04))), aok=.55)
    return ls, en


def draw(t, sh, W, Ht):
    cam = Cam(camera, t, sh, W, Ht)
    ls, en = lights(t)
    k = kem(t)
    f = Frame(cam, ls, en, mix(np.array([0, 1.3, .2]), np.array([1.25, 1.9, .3]), k), mix(4.4, 5.2, k), 3.0, res=384, nz=80)
    p = pose(t)
    if p.get("y", 0) < 6.8:
        E.nguoi(f, t, sh, pose)
    mat_troi(f, t, sh)
    cai_cay(f, t, sh)
    if t > LOGO:
        dong_chu(f, t, sh)
    if t < LOGO:
        z = float(smooth(t, DI + .06, LOGO - .16))
        if z < 1:
            E.doi_nui(f, t, sh, k=1 - z, mau=float(smooth(t, DI + .10, DI + .6)))
        z = float(smooth(t, DI + .20, LOGO - .22))
        if z < 1:
            E.dong_co(f, t, sh, k=1 - z, mau=float(smooth(t, DI + .10, DI + .50)))
        z = 1 - float(smooth(t, DI + .16, DI + .34))                        # hạt chìm xuống, cây trồi lên đúng chỗ ấy
        if z > .02:
            def xh(q):
                R, o = E.hat_xf(q)
                return R * z, o * [1, z, 1]
            f.add(H.seed(xh, t, sh, glow=.12))
    if t > HAT[0]:
        f.add(H.seed(hat, t, sh, glow=.30, color="#FF9A00"))
    f.build()
    hz = cam.cy + cam.f * np.tan(np.arcsin(np.clip(cam.M[2, 1], -1, 1)))
    if k < 1:
        im = E.sky(t, cam, hz)
        g = cam.ground(0.0)
        im = np.where(g[..., None] > .02, mix(lin("#3F7F1C") * .8, KEM, float(smooth(t, DI + .10, DI + .46))), mix(im, KEM, k)).astype(np.float32)
    else:
        im = np.broadcast_to(KEM, (Ht, W, 3)).copy()
        g = np.zeros((Ht, W), np.float32)
    if t > DAP - .4:                                                       # bóng mềm dưới chân Poddy
        (cx, cy), u = cam.px(np.array([XP + .06, 0, .9]))[:2], cam.f / 25.1
        y, x = np.mgrid[0:Ht, 0:W].astype(np.float32)
        r = 1 + .5 * p.get("y", 0)
        x, y = np.abs(x - cx) / u / r, (y - cy) / u / r
        b = .62 * np.exp(-(x / .80) ** 4 - (y / .055) ** 2) + .30 * np.exp(-(x / 1.35) ** 3 - (y / .12) ** 2)
        im *= (1 - (b / r ** 2)[..., None] * np.array([.62, .80, .98])).clip(0, 1).astype(np.float32)
    im = f.render(im, np.where(g > .02, g, 0) * (1 if k < .5 else 0), N=samples(t), seed=int(t * 600))
    return im, dict(ev=1.0 + .10 * float(pulse(t - LOGO, .02, .10)), bloom=mix(.10, .004, k), vig=mix(.22, .05, k), sat=mix(1.05, 1.02, k), grain=mix(3.0, 1.6, k))


def samples(t):
    return 16 if t < LOGO + .1 else 12


def text(c, t):
    if t < LOGO:
        return
    grow(c, t, "Thực phẩm bảo vệ sức khỏe", 158, 772, 50, LOGO + .55, color="#0B5B3E", anchor=0.0, fnt="Bricolage-600", lag=.010)
    grow(c, t, "Việt Nam", 158 + 6.6 * 174.2, 772, 50, LOGO + .75, color="#0B5B3E", anchor=1.0, fnt="Bricolage-600", lag=.014)
    w, _, d = giong()
    L, _ = line(" ".join(CAU), 40, "Bricolage-600", 0.0)
    i, n = 0, 0
    for ch, p, x in L:
        if ch == " ":
            n += 1
            continue
        k = float(spr(t - (LOGO + .42) - i * .004, 3.4, .5))
        i += 1
        if k <= .004:
            continue
        a = float(smooth(t, w[n] - .03, w[n] + .06))
        nay = float(pulse(t - w[n], .04, .10))
        c.save()
        c.translate(158 + x, 942 - 5 * nay)
        c.scale(1, k)
        c.drawPath(p, paint(tuple(int(mix(u, v, a)) for u, v in zip((150, 132, 102), (38, 28, 18)))))
        c.restore()
