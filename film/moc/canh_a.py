"""Ô nhịp 1-4 (0-8,8 s): hạt rơi, chữ MỌC đội đất lên, hoá cỏ, hoá nắng, mọc lông; chữ O tỉnh dậy thành Poddy."""
import functools

import numpy as np

import hinh as H
from chu import grow
from dong import cl, inn, mix, out, path, pulse, ramp, ring, smooth, spline, spr, ss, sss
from long import Cam, Frame, Mesh, env, grid, lin, light, unit
from nhip import *
from poddy import DEF, Poddy
from poddy_khoi import orient

SEED = np.array([0, 0, 1.95])                                           # hạt nằm trước chữ O nên thành dấu nặng của chữ Ọ
XM, XC = -2.50, 2.42
UP = {"M": HAT, "O": T(2, 1, 3), "C": T(2, 2)}
DAT0, DAT1 = lin("#24130C"), lin("#7A4C33")
CO0, CO1 = lin("#12500F"), lin("#A6E23C")
NANG0, NANG1 = lin("#F58A00"), lin("#FFD24A")


def camera(t):
    eye = spline(t, (0, (0, .62, 5.6)), (T(1, 4), (0, .74, 5.75)), (HAT + .30, (0, 1.75, 10.6)), (NANG, (0, 1.72, 10.25)), (LONG + .2, (0, 1.70, 9.9)), (SINH, (0, 1.85, 6.6)), (T(4, 3), (.05, 1.9, 6.1)), (T(4, 4), (0, 1.6, 8.0)), (NHAY1, (0, .95, 8.6)))
    to = spline(t, (0, (0, .55, 1.95)), (T(1, 4), (0, .42, 1.95)), (HAT + .30, (0, 1.52, 0)), (NANG, (0, 1.54, 0)), (LONG + .2, (0, 1.55, 0)), (SINH, (0, 1.95, 0)), (T(4, 3), (.05, 1.95, 0)), (T(4, 4), (0, 1.55, 0)), (NHAY1, (0, 1.75, 0)))
    s = .030 * ring(t - ROI, 9, .10) + sum(.045 * ring(t - q, 10, .10) for q in UP.values())
    return dict(eye=eye + np.array([0, s, 0]), to=to + np.array([0, s * 1.4, 0]), fov=30, lens=7.0 * (1 - smooth(t, 1.7, 2.3)) + 1.5, focus=float(mix(np.linalg.norm(eye - SEED), np.linalg.norm(eye - np.array([0, 1.4, .8])), smooth(t, 1.7, 2.3))))


REF = lambda t: dict(eye=(0, 1.75, 10.6), to=(0, 1.36, 0), fov=33)
REF2 = lambda t: dict(eye=(0, .68, 5.7), to=(0, .48, 1.95), fov=34)


@functools.lru_cache(None)
def data():
    w, h = 1920, 1080
    a, b = Cam(REF, 0, 0, w, h), Cam(REF2, 0, 0, w, h)
    dat = [H.tham(b, 90000, 1, .055, DAT0, DAT1, rough=.5, var=.5, w=1.5), H.tham(a, 90000, 2, .060, DAT0, DAT1, rough=.5, var=.5, w=1.7)]
    co = H.tham(a, 170000, 3, .20, CO0, CO1, rough=.42, var=.45, w=1.55)
    pod = Poddy(230000)
    hoa = H.puffs(150)
    return dat, co, pod, {c: H.letter(c, 95000, 3 + i) for i, c in enumerate("MC")}, hoa


def bump(P, t):
    """Mặt đất nhô lên: sóng từ cú rơi, hai lần cựa mình, rồi chữ đội đất."""
    d = np.hypot(P[:, 0] - SEED[0], P[:, 2] - SEED[2])
    q = t - ROI - d / 3.4
    y = .11 * np.exp(-d * .55) * np.where(q > 0, np.sin(cl(q * 9, 0, np.pi)), 0)
    y += cuc(P, t)                                                         # có đứa chạy dưới đất: chạy tới, dừng lại ngửi hạt, chui xuống dưới rồi hất
    r = float(ramp(t, T(1, 4, 3), HAT)) ** 2                                # đất rùng mình ở đúng ba chỗ chữ sắp trồi
    if 0 < r and t < HAT + .1:
        for x in (XM, 0, XC):
            y += .10 * r * np.exp(-(((P[:, 0] - x) / .8) ** 2 + (P[:, 2] / .6) ** 2)) * (1 + .45 * np.sin(t * 150 + P[:, 0] * 9))
    return y


def u_dat(t):
    """Cục u chạy dưới đất: (x, z, độ cao)."""
    x, z = path(t, (1.0, (-2.9, .55)), (1.23, (-.72, 1.35)), (1.36, (-.66, 1.40)), (T(1, 4) - .04, (0, 1.92)))
    k = .36 * float(smooth(t, .98, 1.10)) + .05 * float(np.sin((t - 1.22) * 46) * (1.22 < t < 1.38)) - .12 * float(smooth(t, 1.36, 1.55)) + .26 * float(pulse(t - T(1, 4), .035, .10))
    return x, z, k * (1 - float(smooth(t, T(1, 4) + .01, T(1, 4) + .22)))


def cuc(P, t):
    """Độ nhô do cục u gây ra tại các điểm P."""
    if not .95 < t < 1.95:
        return np.zeros(len(P))
    x, z, k = u_dat(t)
    return k * np.exp(-((P[:, 0] - x) / .50) ** 2 - ((P[:, 2] - z) / .42) ** 2)


@functools.lru_cache(None)
def long_u():
    """Lớp lông dày thêm trên đường cục u đi qua."""
    r = np.random.default_rng(19)
    n = 90000
    P = np.stack([r.uniform(-3.4, 1.1, n), np.zeros(n), r.uniform(-.2, 2.75, n)], 1)
    return H.Tam(P, np.tile([[0, 1.0, 0]], (n, 1)), r.normal(size=(n, 3)) * .4 + [.3, 0, .5], .15, DAT0, DAT1, wid=.0058, seed=19, clump=.05, lift=.55, rough=.35, var=.4)


def tung(q):
    """Hạt bị hất lên, lộn một vòng rồi cắm lại chỗ cũ: (độ cao, góc)."""
    u = float(cl((q - T(1, 4)) / (T(1, 4, 3) + .03 - T(1, 4))))
    return .62 * 4 * u * (1 - u), 2 * np.pi * ss(u)


def rise(ch, t):
    """Chữ trồi lên: độ lệch y và ép giãn."""
    k = float(spr(t - UP[ch], 2.6, .36))
    q = .13 * float(ring(t - UP[ch] - .10, 3.0, .20)) + .05 * sum(float(ring(t - b, 4.2, .13)) for b in (CAY, T(2, 4), NANG, T(3, 2), LONG, T(3, 4)))
    return -3.1 * (1 - k), q


def pose(t):
    """Poddy lúc còn là chữ O, rồi tỉnh dậy."""
    y, q = rise("O", t)
    p = dict(y=y - .06, q=q, face=1.0, arm=0., foot=0., bag=0., crown=0., mouth=0., tongue=0., eL=0., eR=0.)
    b = lambda k, s=1: T(4, k, s)
    if t > T(3, 4):                                                       # rùng mình cho lông xù ra
        a = float(pulse(t - T(3, 4), .05, .22))
        p["tw"], p["roll"] = .32 * a * np.sin((t - T(3, 4)) * 42), .05 * a * np.sin((t - T(3, 4)) * 39 + 1)
    if t > SINH - .2:
        eL, eR = float(spr(t - b(1), 4.2, .30)), float(spr(t - b(1, 3), 4.2, .30))
        p.update(eL=eL, eR=eR, mouth=float(spr(t - b(2, 3), 4, .5)), tongue=float(spr(t - b(3), 3.4, .24)) * 1.0)
        g = path(t, (b(1), (0, 0)), (b(1, 3), (0, .05)), (b(1, 3) + .10, (.30, .04)), (b(2) + .02, (.30, .04)), (b(2) + .12, (-.32, .02)), (b(2, 3), (-.32, .02)), (b(2, 3) + .12, (.0, -.10)), (b(3, 3), (.02, -.24)), (b(3, 3) + .12, (.0, -.30)), (b(4), (0, -.2)), (b(4) + .12, (0, .32)), (b(4, 3), (0, .32)), (b(4, 3) + .1, (.02, .04)))
        p["gL"], p["gR"] = (g[0] + .03, g[1]), (g[0] - .03, g[1] + .02)
        p["lid"] = 1 - .93 * float(pulse(t - b(2, 2), .035, .045))
        p["roll"] = p.get("roll", 0) + .07 * float(spr(t - b(1, 3), 3, .4)) * (1 - float(spr(t - b(2), 3, .4))) - .08 * float(spr(t - b(2), 3, .4)) * (1 - float(spr(t - b(2, 3), 3, .4))) - .05 * float(spr(t - b(2, 3), 3, .5))
        p["wag"], p["curl"] = .5 * float(ring(t - b(3), 3.4, .25)), .5 * float(ring(t - b(3) - .05, 2.8, .2))
        k = float(spr(t - b(3, 3), 3.4, .30))
        p["arm"] = 1.0 if t > b(3, 3) else 0.0
        u = float(spr(t - b(4), 3.0, .4))
        wave = .55 * k + .25 * np.sin((t - b(3, 3)) * 14) * float(pulse(t - b(3, 3), .1, .35))
        p["aL"], p["aR"] = (-1.35 + 1.9 * k * .75 + wave * .3, .25, .1), (-1.35 + 1.9 * k * .75 + wave * .3, .25, .1)
        p["bag"] = float(spr(t - b(3, 4), 3.6, .4)) if t > b(3, 4) else 0.0
        p["swing"] = .5 * float(ring(t - b(3, 4), 2.6, .3))
        foot = 1.0 if t > b(4) - .02 else 0.0
        p["foot"] = foot
        p["y"] = p["y"] + .06 + .30 * u * foot - .02
        p["fL"], p["fR"] = ((0, -.30 * u - (1 - u) * .0, .04 * u, 0),) * 2
        p["q"] += .18 * float(ring(t - b(4), 2.8, .16)) + .06 * sum(float(ring(t - x, 5, .10)) for x in (b(1), b(1, 3), b(3), b(3, 3)))
        cy = b(4, 3)                                                       # vương miện rơi xuống đầu
        p["crown"] = 1.0 if t > cy - .42 else 0.0
        z = cy - t
        p["cy"] = 14.0 * max(z, 0) ** 2 * 1.4 - .10 * float(pulse(t - cy, .03, .10)) + .10 * abs(float(ring(t - cy - .05, 3.4, .12)))
        p["ctilt"] = .9 * max(z, 0) * 2 + .22 * float(ring(t - cy, 4, .16))
        p["q"] -= .10 * float(pulse(t - cy, .03, .10))
        c = smooth(t, b(4, 3) + .08, NHAY1 - .07)                           # nhún hết cỡ, đất rung; chữ P hất lên ở cảnh sau
        r = float(ramp(t, NHAY1 - .14, NHAY1))
        p["q"] = p["q"] * (1 - c) - .33 * c + .012 * r * np.sin(t * 190)
        p["bulge"] = .18 * c
        p["fL"] = p["fR"] = (0, -.28, .04, 0)
        p["aL"] = p["aR"] = tuple(mix(np.array(p["aL"]), np.array((-1.0, .2, .1)), c))
        p["hair"] = 1 + .12 * float(ring(t - b(4), 4, .2))
    return p


def lights(t):
    """Đêm chàm -> trước bình minh -> nắng lên."""
    g, s = smooth(t, CAY - .05, CAY + .7), smooth(t, NANG - .04, NANG + .42)
    k = np.array(mix(mix((.20, .30, .62), (.36, .52, .72), g), (1.0, .90, .74), s)) * mix(mix(2.7, 2.2, g), 3.1, s)
    r = np.array(mix((.30, .46, 1.0), (1.0, .72, .40), s)) * mix(5.6, 2.6, s)
    ls = [light(unit(np.array([-.50, .72, .60])), k, vol=0, k=.8), light((.55, .42, -.75), r, vol=1, k=.7, wrap=.15), light((.8, .3, .5), (.5, .7, 1), .25, k=0)]
    sky = mix(mix((.060, .090, .22), (.10, .19, .26), g), (.34, .44, .64), s)
    en = env(sky=sky, gnd=mix((.02, .02, .03), (.20, .26, .10), max(g * .4, s)), fill=mix((.010, .012, .03), (.05, .05, .05), s), fog=mix(mix((.020, .030, .115), (.05, .13, .20), g), (1.45, .86, .50), s), fogk=.034, fog0=10.5, aok=.55)
    return ls, en, g, s


def sky(t, cam, g, s):
    """Nền trời: chàm, rồi hồng cam ở chân trời và xanh ở trên."""
    v = (np.arange(cam.H) + .5) / cam.H
    hz = (cam.cy + cam.f * (cam.M[2, 1] / cam.M[1, 1])) / cam.H               # đường chân trời
    h = cl((hz - v) / .62)[:, None]
    dem = mix(np.array([.022, .032, .125]), np.array([.006, .008, .040]), h)
    xanh = mix(np.array([.05, .14, .21]), np.array([.012, .030, .095]), h)
    ngay = mix(mix(np.array([2.30, 1.12, .40]), np.array([1.02, .56, .92]), cl(h / .45) ** .8), np.array([.06, .30, 1.22]), cl((h - .22) / .78) ** .85)
    sm = np.array([float(smooth(t, NANG - .06, NANG + a)) for a in (.20, .34, .50)])    # đỏ lên trước, xanh lên sau: trời chuyển qua cam chứ không qua xám
    r = mix(mix(dem, xanh, g), ngay, sm)[:, None]
    x, y = np.meshgrid((np.arange(cam.W) + .5 - cam.W / 2) / cam.H, v - .52)
    q = np.exp(-np.hypot(x, y) * 2.6)[..., None]
    return (r + q * s * np.array([1.25, .62, .10]) * (1 + 1.6 * float(pulse(t - NANG, .06, .35)))).astype(np.float32)


def draw(t, sh, W, Ht):
    dat, co, pod, chu, hoa = data()
    cam = Cam(camera, t, sh, W, Ht)
    ls, en, g, s = lights(t)
    f = Frame(cam, ls, en, (0, 1.2, .6), 4.2, 3.6, res=288)
    wave = lambda P: (t - CAY) - .24 * np.log1p(np.hypot(P[:, 0] - SEED[0], P[:, 2] - SEED[2]) / 1.6)
    gl = 2.6 * (.8 + .8 * float(pulse(t - ROI, .02, .30)) + 1.0 * float(pulse(t - T(1, 4), .04, .4))) * (1 - .82 * s)  # hạt tự sáng
    
    def hs(P, N=None):                                                    # nắng ấm hắt ra từ hạt
        d = SEED + [0, .30, 0] - P
        q = (d * d).sum(1)
        k = 1.0 if N is None else cl((N * d).sum(1) / np.sqrt(q + 1e-6) + .15)
        return gl * k * (.055 / (.05 + q) + .16 / (.6 + .35 * q))
    # đất
    near = 1 - smooth(t, HAT + .1, HAT + .5)
    for i, d in enumerate(dat):
        if (i == 0 and t > HAT + .45) or (i == 1 and t < T(1, 4)):
            continue
        P = d.P.copy()
        y = bump(P, t)
        P[:, 1] += y
        V = np.zeros_like(P)
        V[:, 1] = bump(d.P, t + sh / 2) - bump(d.P, t - sh / 2)
        k = 1.0 if i == 0 else float(spr(t - T(1, 4) + .02, 3, .8))
        o = d.fur(P=P, V=V, g=k * (1 - .7 * cl(wave(d.P) * 4)), glow=hs(P), F=H.gio(t, .10)(P), ks=.05)
        if ROI < t < HAT + .1:                                             # lông ngả theo sườn dốc của chỗ đất nhô
            G = -np.stack([(bump(d.P + [.02, 0, 0], t) - y) / .02, 0 * y, (bump(d.P + [0, 0, .02], t) - y) / .02], 1)
            o.N[:], o.D[:] = unit(d.N + G), unit(d.D + G * .8)
        f.add(o)
    if .95 < t < 1.95:                                                     # mặt đất dưới lông của cục u, để chỗ nhô không hở
        x, z = np.meshgrid(np.linspace(-3.6, 3.6, 150), np.linspace(-.9, 3.3, 90), indexing="ij")
        Q = np.stack([x.ravel(), 0 * x.ravel(), z.ravel()], 1)
        Q[:, 1] = bump(Q, t) - .035
        I = grid(150, 90)
        I = I[(cuc(Q, t)[I] > .02).all(1)]
        if len(I):
            f.add(Mesh(Q, orient(Q, I, np.tile([[0, 1.0, 0]], (len(Q), 1))), mix(DAT0, DAT1, .30), sheen=0.0, spec=0.0, wrap=.3, occ=1.5))
        d = long_u()
        c = cuc(d.P, t)
        if c.max() > .02:
            P = d.P + np.stack([0 * c, c, 0 * c], 1)
            V = np.zeros_like(P)
            V[:, 1] = cuc(d.P, t + sh / 2) - cuc(d.P, t - sh / 2)
            G = -np.stack([(cuc(d.P + [.02, 0, 0], t) - c) / .02, 0 * c, (cuc(d.P + [0, 0, .02], t) - c) / .02], 1)
            o = d.fur(P=P, V=V, g=cl(c * 9 - .25), glow=hs(P), ks=.05)
            o.N[:], o.D[:] = unit(d.N + G), unit(d.D + G * .9)
            f.add(o)
    # cỏ lan ra từ hạt
    if t > CAY - .02:
        w = wave(co.P) - co.u * .10
        gr = spr(w, 2.6, .34) * (w > 0) * (1 - .72 * np.exp(-((co.P[:, 0] / .55) ** 2 + ((co.P[:, 2] - 2.1) / .70) ** 2) ** 2))   # cỏ thấp quanh hạt để dấu nặng rõ
        beat = 1 + .10 * sum(float(ring(t - b, 4, .15)) for b in (T(2, 4), NANG, T(3, 2), LONG, T(3, 4)))
        F = H.gio(t, .30)(co.P)
        r = co.P - SEED
        F += unit(r * [1, 0, 1]) * (1.3 * np.exp(-((w - .03) / .07) ** 2))[:, None]
        f.add(co.fur(g=gr * beat, glow=hs(co.P) * .5, F=F, ks=.10, gloss=30.0, tt=1.4))
    # hoa bông nở theo móc đơn
    if t > T(2, 4):
        t0 = T(2, 4) + np.floor(hoa.t0 * 8) / 8 * 2.2
        k = spr(t - t0, 3.2, .34) * (t > t0)
        C = hoa.C + np.stack([.03 * np.sin(t * 2 + hoa.C[:, 2] * 3), hoa.h * k, 0 * k], 1)
        P = hoa.P * k[hoa.id][:, None] + C[hoa.id]
        f.add(hoa.fur(P=P, g=k[hoa.id], kd=1.0), shadow=False)
    # M và C
    lob = np.array([0, 1.4, .1])
    for c, x in (("M", XM), ("C", XC)):
        if t < UP[c]:
            continue
        tam, (mp, mi) = chu[c]

        def xf(q, c=c, x=x):
            y, e = rise(c, q)
            return H.moved((1 + e) ** -.5, 1 + e, x=x, y=y)
        w = (t - CAY) - .10 - tam.P[:, 1] * .13 - tam.u * .06                  # cỏ leo từ chân lên đầu chữ
        k = cl(w * 7)[:, None]
        gr = .26 * (1 - k[:, 0]) + 1.0 * spr(w, 2.6, .34) * (w > 0) * (1 + .12 * sum(float(ring(t - b, 4, .15)) for b in (NANG, LONG)))
        R, o = xf(t)
        Pw = tam.P @ R.T + o
        d = lob - Pw                                                          # chữ O toả nắng sang hai bên
        gg = s * 1.5 * cl((tam.N * unit(d)).sum(1) + .25) / (.35 + (d * d).sum(1)) + hs(Pw, tam.N) * 2.4
        f.add(tam.fur(xf, t, sh, g=gr, color=(DAT0 * (1 - k) + tam.C0 * k, DAT1 * (1 - k) + tam.C1 * k), glow=gg, F=np.array([0, -.35, 0]) + H.gio(t, .16)(Pw), ks=.10, gloss=30.0, tt=1.4))
        f.add(Mesh(mp @ R.T + o, mi, mix(DAT0, CO0 * .5, cl((t - CAY - .2) * 5)), sheen=0.0, spec=0.0, occ=4.0))
    # O -> Poddy
    if t >= UP["O"]:
        P0 = pod.rest(DEF)[0]
        kc = cl(((t - CAY) - .10 - P0[:, 1] * .13) * 7)[:, None]
        kn = cl(((t - NANG) + .02 - np.abs(P0[:, 1] - .3) * .06) * 9)[:, None]
        kl = (t - LONG) - .015 - (1 - P0[:, 1] / 2.8) * .10 - pod.A[:, 6] * .05
        ln = .24 * (1 - kc[:, 0]) + .62 * kc[:, 0] * (1 - kn[:, 0]) + .26 * kn[:, 0]
        ln = np.where(kl > 0, .26 + (1.0 - .26) * spr(kl, 2.2, .26) * 1.0, ln)
        kk = cl(kl * 4)[:, None]
        c0 = mix(mix(mix(DAT0, CO0, kc), NANG0, kn), pod.C0, kk)
        c1 = mix(mix(mix(DAT1, CO1, kc), NANG1, kn), pod.C1, kk)
        p = lambda q: {**pose(q), "skin": mix(mix(mix(DAT0, CO0 * .6, float(kc.mean())), NANG0 * .8, float(kn.mean())), lin("#F08C06") * .55, float(kk.mean()))}
        hot = s * (.85 * (1 - smooth(t, LONG, LONG + .7)) + .10) + .9 * float(pulse(t - NANG, .05, .3))
        fr = pod.fur(p, t, sh, color=(c0, c1), length=ln)
        fr.A[:, 7] = hot + hs(fr.P, fr.N) * 1.2
        f.add(fr, *pod.kh.solids(lambda q: {**DEF, **p(q)}, t, sh))
    # hạt giống và hai lá mầm
    drop = lambda q: .13 + 1.02 * (1 - cl(q / ROI, 0, 1) ** 2.3) - .045 * float(q > ROI)   # khung đầu tiên: hạt treo giữa đêm

    def sx(q):
        e = .30 * float(ring(q - ROI, 5, .09)) + .16 * float(ring(q - HAT, 4, .15))
        st = .30 * cl(q * 3.2) * cl((ROI - q) * 14)
        h, a = tung(q)
        h += .92 * float(cuc(SEED[None], q)[0])
        e += .26 * float(ring(q - T(1, 4, 3) - .03, 5, .09)) - .10 * float(1.18 < q < 1.4) * np.sin((q - 1.18) * 50)
        return H.moved(.30 * (1 - e * .5) * (1 - st * .3), .30 * (1 + e) * (1 + st), y=drop(q) + h, z=SEED[2], rz=a)
    f.add(H.seed(sx, t, sh, glow=gl * .75))
    lk = float(spr(t - HAT, 3.0, .32))
    if t > HAT:
        c = SEED + np.array([0, .30, 0])
        wv = .12 * np.sin(t * 5)
        for sg in (-1, 1):
            f.add(H.leaf(c, (sg * (.8 + wv * sg), .72, .1), (0, 1, 0), .30 * lk, .085 * lk, "#7DDC3A", curl=.6, emis=.10 + .25 * (1 - s)))
    f.build()
    bg = sky(t, cam, g, s)
    q = cam.ground(0.0)
    bg = np.where(q[..., None] > 0, mix(DAT0, CO0 * .4, g)[None, None] * .5 * (1 - cl(1 - q * 12)[..., None]) + bg * cl(1 - q * 12)[..., None], bg)
    im = f.render(bg, q, N=samples(t), seed=int(t * 600))
    return im, dict(ev=1.0, bloom=.09, vig=.22, sat=1.06)


def samples(t):
    return 18 if t < 1.7 else 14


def text(c, t):
    for w, a, b in (("HẠT", HAT, CAY), ("CÂY", CAY, NANG), ("NẮNG", NANG, LONG), ("LÔNG", LONG, SINH + .02)):
        grow(c, t, w, 960, 218, 164, a, b - .10, lag=.03, out=.10)
