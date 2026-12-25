"""Ô nhịp 7-8 (13,2-17,6 s): Poddy cuộn tròn, xoay tít thành trái đất phủ lông; sợi vàng từ Úc toả đi khắp nơi, một sợi dẫn về Việt Nam."""
import functools
import os

import cv2
import numpy as np

import canh_b as B
import hinh as H
import poddy as pd
from chu import grow
from dong import cl, inn, keys, mix, out, path, pulse, ramp, ring, smooth, spline, spr, ss, sss
from long import F32, Cam, Frame, Fur, Mesh, env, grid, lin, light, unit
from nhip import *
from poddy import DEF, morton
from poddy_khoi import crown, orient, tube

R = 1.36
UC, VN = (134.0, -25.0), (107.6, 15.6)
LAO = (108.40, 13.05)                                                   # chỗ lao xuống: Tây Nguyên
BIEN0, BIEN1 = lin("#06307E"), lin("#2C95FF")
DAT0, DAT1 = lin("#175E16"), lin("#B4EC48")
BANG0, BANG1 = lin("#A9C8E8"), lin("#FFFFFF")
TV = T(8, 3)                                                            # sợi vàng chạm Việt Nam


def ll(lon, lat, r=1.0):
    a, b = np.radians(lon), np.radians(lat)
    return np.stack([np.cos(b) * np.sin(a), np.sin(b), np.cos(b) * np.cos(a)], -1) * np.asarray(r)[..., None]


@functools.lru_cache(None)
def bando():
    return cv2.imread(os.path.join(os.path.dirname(os.path.abspath(__file__)), "dat.png"), 0)


def vung(N):
    """Giá trị bản đồ (0 biển, 85 đất, 170 Úc, 255 Việt Nam) và vĩ độ của các hướng N."""
    lat, lon = np.degrees(np.arcsin(np.clip(N[:, 1], -1, 1))), np.degrees(np.arctan2(N[:, 0], N[:, 2]))
    m = bando()
    h, w = m.shape
    v = m[np.clip(((90 - lat) / 180 * h).astype(int), 0, h - 1), np.clip(((lon + 180) / 360 * w).astype(int), 0, w - 1)]
    return np.where(lat < -84, 85, v), lat


@functools.lru_cache(None)
def dich():
    """Hơn 40 điểm đến rải trên đất liền, không quá sát nhau; điểm đầu là Việt Nam."""
    r = np.random.default_rng(23)
    P = [ll(*VN)]
    while len(P) < 43:
        q = unit(r.normal(size=3))
        v, lat = vung(q[None])
        if v[0] == 85 and -48 < lat[0] < 62 and all(q @ p < np.cos(np.radians(11.5)) for p in P):
            P.append(q)
    P = np.array(P)
    a = ll(*UC)
    o = np.r_[0, 1 + np.argsort(-(P[1:] @ a))]                              # gần đến trước, xa đến sau
    return P[o]


@functools.lru_cache(None)
def qua():
    """Hai lớp sợi: cả quả cầu, và lớp dày quanh Biển Đông cho lúc lao xuống."""
    r = np.random.default_rng(8)
    n = 250000
    A = unit(r.normal(size=(n, 3)))
    m = 330000
    c = ll(108.5, 14.5)
    z = 1 - r.uniform(size=m) ** 1.9 * (1 - np.cos(np.radians(24)))          # dày nhất ở tâm
    a = r.uniform(0, 2 * np.pi, m)
    u = unit(np.cross([0, 1, 0], c))
    v = np.cross(c, u)
    s = np.sqrt(1 - z * z)
    C = c * z[:, None] + u * (s * np.cos(a))[:, None] + v * (s * np.sin(a))[:, None]
    out = []
    for k, (N, wid) in enumerate(((A, .0062), (C, .0017))):
        q, lat = vung(N)
        dat = q > 0
        bang = ((lat < -61) | (lat > 73)) & dat
        c0, c1 = (np.where(bang[:, None], e, np.where(dat[:, None], d, b)) for e, d, b in ((BANG0, DAT0, BIEN0), (BANG1, DAT1, BIEN1)))
        kho = np.exp(-(((np.abs(lat) - 24) / 9) ** 2))[:, None] * dat[:, None] * (~bang)[:, None]   # vành đai khô: xanh ngả vàng
        c0, c1 = c0 * (1 - .4 * kho) + lin("#8A6A1E") * .4 * kho, c1 * (1 - .4 * kho) + lin("#F1D96A") * .4 * kho
        ln = np.where(dat, .085, .045) if k == 0 else np.where(dat, .020, .012)
        t = H.Tam(N * R, N, np.cross([0, 1, 0], N) + r.normal(size=N.shape) * .5, ln, c0, c1, wid=wid, seed=9 + k, lift=1.5, rough=.34, clump=.03 if k == 0 else .008, var=.22, cs=(.1, .5))
        t.q, _ = vung(t.N)
        if k == 0:
            t.dens = n / (4 * np.pi * R * R)
        else:
            w = 1 - (t.N @ c)
            p = np.maximum(w / (1 - np.cos(np.radians(24))), 1e-4)
            t.dl = m / (2 * np.pi * R * R * (1 - np.cos(np.radians(24)))) * (1 / 1.9) * p ** (1 / 1.9 - 1)
        D = dich()
        d = t.N @ D.T
        t.j = d.argmax(1)
        t.d = np.degrees(np.arccos(np.clip(d[np.arange(len(d)), t.j], -1, 1)))
        t.auc = np.degrees(np.arccos(np.clip(t.N @ ll(*UC), -1, 1)))
        out.append(t)
    return out


def di(j):
    """(lúc rời Úc, lúc tới nơi) của sợi thứ j."""
    if j == 0:
        return T(8, 2), TV
    a = T(8, 1) + S16 * ((j - 1) // 4)
    return a, a + .42


def goc(t):
    """Trái đất quay: (kinh độ, vĩ độ) đang hướng về máy quay."""
    z = max(T(7, 2, 3) - t, 0)
    lon = UC[0] - 6 + 8 * (t - T(7, 2)) * (t < T(8, 1, 3)) - 2100 * z ** 2.2
    k = smooth(t, T(8, 1, 2), T(8, 3, 2))
    lon = mix(min(lon, UC[0] + 3), VN[0], k) if t > T(7, 2, 3) else lon
    lat = mix(mix(4, -17, smooth(t, TRAI, T(7, 3))), VN[1], k)
    e = smooth(t, T(8, 3, 3), T(8, 4, 3))
    lon, lat = mix(lon, LAO[0], e), mix(lat, LAO[1], e)
    return lon, lat


def xoay(t):
    """Ma trận đưa hướng đang nhìn về trục +z; nghiêng trục 23,4 độ khi còn ở xa."""
    lon, lat = np.radians(goc(t))
    a = np.array([[np.cos(lon), 0, -np.sin(lon)], [0, 1, 0], [np.sin(lon), 0, np.cos(lon)]])
    b = np.array([[1, 0, 0], [0, np.cos(lat), -np.sin(lat)], [0, np.sin(lat), np.cos(lat)]])
    g = np.radians(-14) * smooth(t, TRAI + .1, T(7, 2, 3)) * (1 - smooth(t, T(8, 2), T(8, 4)))
    return np.array([[np.cos(g), -np.sin(g), 0], [np.sin(g), np.cos(g), 0], [0, 0, 1]]) @ b @ a


def camera(t):
    d = spline(t, (TRAI - .1, 9.0), (TRAI, 9.0), (T(7, 2), 7.9), (T(7, 4), 7.5), (T(8, 1), 7.35), (T(8, 2), 7.0), (T(8, 3), 4.9), (T(8, 4), 2.75))
    if t > T(8, 4):
        u = ramp(t, T(8, 4), DONG)
        d = float(R + .035 + (2.75 - R - .035) * (1 - u) ** 1.5)
    k = smooth(t, TRAI + .05, T(7, 2, 3)) * (1 - smooth(t, T(8, 3, 3), DONG - .12))
    s = .045 * float(ring(t - TRAI, 8, .13)) + .02 * float(ring(t - TV, 9, .1))
    return dict(eye=(0, s, float(d)), to=(0, s, 0), fov=30, sx=.30 * k, sy=.0, roll=.05 * float(ring(t - TRAI, 3, .2)), lens=0.8, focus=float(d) - R)


def draw(t, sh, W, Ht):
    pod = B.A.data()[2]
    cam = Cam(camera, t, sh, W, Ht)
    n = smooth(t, TRAI - .02, TRAI + .30)
    m = float(spr(t - TRAI + .02, 3.0, .42)) if t > TRAI - .02 else 0.0      # quả trứng -> quả cầu
    M0, M, M1 = (xoay(q) for q in (t - sh / 2, t, t + sh / 2))
    key = unit(np.array([-.55, .62, .60]))
    ls = [light(key, mix((1.0, .95, .86), (1.0, .96, .90), n), 3.1, vol=0, k=.55), light((.75, .25, -.62), mix((1.0, .86, .62), (.40, .62, 1.0), n), mix(2.1, 3.4, n), vol=1, k=.6, wrap=.1), light((.8, .1, .6), (.5, .7, 1), .22, k=0)]
    en = env(sky=mix((.34, .50, .80), (.22, .30, .50), n), gnd=mix((.22, .30, .10), (.05, .07, .16), n), fill=(.04, .05, .07), aok=.5)
    zoom = np.linalg.norm(cam.eye)
    near = smooth(t, T(8, 3), DONG)
    fc = M @ ll(*VN) * R * float(near)
    f = Frame(cam, ls, en, fc, float(mix(1.75, .42, near)), float(mix(1.9, .5, near)), res=320, nz=80)
    a, b = qua()
    boom = t - TRAI
    pose = lambda q: {**DEF, **B.pose(min(q, TRAI - 1e-4)), "x": 0, "y": -1.5, "z": 0}
    lon0 = goc(TRAI)[0]
    for i, s in enumerate((a, b)):
        if i == 1 and zoom > 4.6:
            continue
        g = np.ones(s.n)
        c0, c1 = s.C0, s.C1
        # Úc và các nơi sợi vàng chạm tới: lông vàng của Poddy
        ku = (s.q == 170) * cl((t - T(7, 2, 3)) * 5 - s.auc * .05)
        toi = smooth(t, TV - .10, TV + .30)                                 # cả thế giới tối lại, chỉ còn Việt Nam sáng
        g += (s.q == 170) * (1.25 * spr(t - T(7, 2, 3) - s.auc * .012, 2.4, .30) * (t > T(7, 2, 3)))
        kd = np.zeros(s.n)
        if t > T(8, 1):
            t1 = np.array([di(j)[1] for j in range(len(dich()))])[s.j]
            w = t - t1 - s.d * .012
            o = (w > 0) & (s.q > 0) & (s.j > 0) & (s.d < 4.2 + 1.2 * s.u)
            kd = np.where(o, cl(w * 9), 0) * (1 - toi)
            g += np.where(o, .9 * spr(w, 3.0, .30), 0) * (1 - toi)
            ku = ku * (1 - .75 * toi)
            v = (s.q == 255)
            dv = np.degrees(np.arccos(np.clip(s.N @ ll(*VN), -1, 1)))
            w = t - TV - dv * .016
            kv = v * cl(w * 8)
            kd = np.maximum(kd, kv)
            g += v * (w > 0) * spr(w, 2.6, .30) * (.75 if i == 0 else .95)
        k = np.maximum(ku, kd)[:, None]
        c0, c1 = c0 * (1 - k) + pd.VANG0 * k, c1 * (1 - k) + pd.VANG1 * 1.05 * k
        glow = .22 * k[:, 0]
        if t > TV - .1:
            v_ = (s.q == 255)[:, None]
            c0, c1 = c0 * np.where(v_, 1, 1 - .86 * toi), c1 * np.where(v_, 1, mix(np.ones(3), np.array([.10, .15, .26]), toi))
            glow = (glow + v_[:, 0] * (.55 * toi + 1.1 * float(pulse(t - TV, .05, .25)))) * (1 - .5 * float(smooth(t, T(8, 4) - .05, T(8, 4, 4))))   # sà xuống gần thì hết chói, về đúng màu lúa
        if boom < .5:                                                     # từ lông Poddy đổi màu theo một vòng sóng
            e = (s.N @ M.T)[:, 2]
            w = cl((boom - (1 - e) * .09) * 14)[:, None]
            c0, c1 = pd.VANG0 * (1 - w) + c0 * w, pd.VANG1 * (1 - w) + c1 * w
            g = g * (1 + 2.0 * (1 - w[:, 0])) * (1 + .5 * np.exp(-((boom - (1 - e) * .09 - .04) / .05) ** 2))
        g *= mix(1.0, .42 if i == 0 else 1.0, smooth(t, T(8, 2), T(8, 4)))
        if i == 1:
            g = g * cl((4.6 - zoom) / 1.2)
        wind = np.array([.18, 0, 0])
        P = s.P @ M.T
        V = s.P @ (M1 - M0).T
        F = np.cross([0, 1.0, 0], P) * (-.55 * cl((T(7, 2, 3) - t) * 2.2)) + np.sin(P * 3.1 + t * 2.6)[:, [1, 2, 0]] * .16
        if m < .999 or boom < .8:                                         # còn hình quả trứng
            th = np.arctan2(P[:, 2], P[:, 0])
            r_, y_ = np.interp(np.arccos(np.clip(-P[:, 1] / R, -1, 1)) / np.pi * pd.S_[-1], pd.S_, pd.R_), np.interp(np.arccos(np.clip(-P[:, 1] / R, -1, 1)) / np.pi * pd.S_[-1], pd.S_, pd.Y_)
            E = np.stack([r_ * np.cos(th), y_ - 1.5, r_ * np.sin(th) * pd.DZ], 1)
            P = E * (1 - m) + P * m
        Tm = s
        o = Tm.fur(P=P, V=V, g=g, F=F, color=(c0, c1), glow=glow, ks=.12, gloss=30.0, tt=.9, K=6)
        o.N[:], o.D[:] = s.N @ M.T, s.D @ M.T
        if i == 1:
            px = cam.f / max(zoom - R, .05)
            keep = s.A[:, 6] < px * px * .55 / s.dl
            o.A[:, 0] *= keep
        else:                                                             # sợi to của lớp ngoài mảnh lại khi máy quay sà xuống
            o.A[:, 1] *= mix(1.0, .22, smooth(t, T(8, 3), T(8, 4))) if zoom < 5.2 else 1.0
        f.add(o, step=0 if i == 0 else 6)
    # lõi
    P, I = _loi()
    PP = P * [1.0, 1.0, 1.0]
    if m < .999:
        th = np.arctan2(P[:, 2], P[:, 0])
        s_ = np.arccos(np.clip(-P[:, 1] / np.linalg.norm(P, axis=1), -1, 1)) / np.pi * pd.S_[-1]
        r_, y_ = np.interp(s_, pd.S_, pd.R_) * .985, np.interp(s_, pd.S_, pd.Y_)
        PP = np.stack([r_ * np.cos(th), (y_ - 1.5) * .985, r_ * np.sin(th) * pd.DZ], 1) * (1 - m) + P * m
    f.add(Mesh(PP, I, mix(pd.VANG0 * .5, BIEN0 * .55, cl(boom * 8)), sheen=0.0, spec=0.0, occ=8.0))
    # vương miện của Poddy ở lại trên Bắc Cực
    far = 1 - smooth(t, T(8, 1, 3), T(8, 3))
    if far > .02:
        for inner in (False, True):
            def xf(q, inner=inner):
                Mq = xoay(q)
                p = {**DEF, "crown": .86, "cy": -2.745 + R - .02 + .5 * float(pulse(q - TRAI, .10, .12)), "ctilt": .0}
                X, I_, uv = crown(p, inner)
                e = mix(1.0, 1.0, 0)
                A = Mq if q > TRAI else Mq
                return X @ A.T, I_, uv
            X, I_, uv = xf(t)
            from logo import tex_crown
            f.add(Mesh(X, I_, lin("#FFE02E"), V=xf(t + sh / 2)[0] - xf(t - sh / 2)[0], UV=uv, tex=None if inner else tex_crown(), sheen=.4, spec=.06, occ=1.0))
    # mắt, túi, dây còn sót lại trong khoảnh khắc đầu
    if boom < .12:
        q = lambda x: {**pose(x), "yaw": pose(x)["yaw"] + 9.0 * max(0, x - TRAI), "arm": 0., "foot": 0., "crown": 0., "face": max(0.0, 1 - boom * 9), "bag": max(0.0, 1 - boom * 9)}
        f.add(*pod.kh.solids(q, t, sh)[1:])
    # những sợi vàng
    if t > T(8, 1):
        a0 = ll(*UC)
        for j, d in enumerate(dich()):
            s0, s1 = di(j)
            u = ramp(t, s0, s1)
            if u <= 0:
                continue
            u = ss(u) * .35 + u * .65
            an = np.arccos(np.clip(a0 @ d, -1, 1))
            v = np.linspace(0, u, 34)
            C = (a0 * np.sin((1 - v) * an)[:, None] + d * np.sin(v * an)[:, None]) / np.sin(an)
            h = (.10 + .30 * an / np.pi * 2) * (4 * v * (1 - v))
            C = C * (R * (1 + h) + .05)[:, None]
            fa = 1 - smooth(t, T(8, 4), T(8, 4) + .22) if j == 0 else 1 - smooth(t, TV - .05, TV + .30)
            if fa <= .02:
                continue
            Q = C @ M.T
            zc = np.maximum(cam.eye[2] - Q[:, 2], .02)                     # mảnh như sợi tóc: bề rộng trên màn hình gần như không đổi
            P, I, N = tube(Q, (4.4 if j == 0 else 2.7) * zc / cam.f * cam.H / 1080 * fa * np.minimum(1, (np.arange(34)[::-1] + .4) / 5), 6, (.3, .9, .2))
            f.add(Mesh(P, orient(P, I, N), lin("#FFC62E"), emis=1.7, spec=.3, sheen=0.0, occ=0.0), shadow=False)
            if u < .999:
                e = C[-1] @ M.T
                P, I = _hat()
                f.add(Mesh(P * (9.5 if j == 0 else 6.5) * max(cam.eye[2] - e[2], .02) / cam.f * cam.H / 1080 + e, I, lin("#FFE28A"), emis=3.0, sheen=0.0, occ=0.0), shadow=False)
    f.build()
    im = f.render(nen(t, cam, n), None, N=samples(t), seed=int(t * 600))
    return im, dict(ev=1 + .58 * float(ramp(t, DONG - 2 / FPS, DONG - 1 / FPS)), bloom=.08, vig=mix(.20, .30, n), sat=1.06)   # khung cuối nằm sâu trong lông: bù sáng


@functools.lru_cache(None)
def _loi():
    a, b = np.meshgrid(np.linspace(0, 2 * np.pi, 72, endpoint=False), np.linspace(.01, np.pi - .01, 44), indexing="ij")
    P = np.stack([np.sin(b) * np.cos(a), -np.cos(b), np.sin(b) * np.sin(a)], -1).reshape(-1, 3)
    I = grid(72, 44, True)
    return P * R * .992, orient(P, I, P)


@functools.lru_cache(None)
def _hat():
    a, b = np.meshgrid(np.linspace(0, 2 * np.pi, 12, endpoint=False), np.linspace(.05, np.pi - .05, 8), indexing="ij")
    P = np.stack([np.sin(b) * np.cos(a), np.cos(b), np.sin(b) * np.sin(a)], -1).reshape(-1, 3)
    return P, orient(P, grid(12, 8, True), P)


@functools.lru_cache(None)
def sao():
    r = np.random.default_rng(77)
    return r.uniform(size=(420, 2)), r.uniform(size=420) ** 5, r.uniform(0, 6.28, 420)


def nen(t, cam, n):
    """Trời xanh thẫm dần thành khoảng không, sao lấp lánh, quầng khí quyển quanh trái đất."""
    a = B.sky(TRAI, B_cam(cam), 1.0)
    x, y = np.meshgrid((np.arange(cam.W) + .5 - cam.cx) / cam.H, (np.arange(cam.H) + .5 - cam.cy) / cam.H)
    r = np.hypot(x, y)
    b = mix(np.array([.010, .028, .115])[None, None], np.array([.0016, .0035, .018])[None, None], cl(r / 1.2)[..., None])
    z = np.linalg.norm(cam.eye)
    rr = cam.f / cam.H * R / np.sqrt(max(z * z - R * R, .01))
    h = np.exp(-np.maximum(r - rr, 0) / (.050 * rr / .3)) * cl(.75 - .6 * (x + y) / (r + 1e-6) * .7, .15, 1.2)
    b = b + h[..., None] * np.array([.05, .30, 1.05]) * .62 * n * (1 - .7 * smooth(t, TV - .1, TV + .3))
    P, k, ph = sao()
    s = np.zeros((cam.H, cam.W), np.float32)
    dr = (t - TRAI) * .006
    for (u, v), q, p in zip(P, k, ph):
        i, j = int(((u + dr) % 1) * cam.W), int(v * cam.H)
        s[j, i] += (.35 + 3.0 * q) * (.75 + .25 * np.sin(t * 5 + p))
    k = cam.H / 1080
    s = cv2.GaussianBlur(s, (0, 0), 1.0 * k) * 6.3 * k * k + cv2.GaussianBlur(s, (0, 0), 3.2 * k) * 9 * k * k
    b = b + s[..., None] * np.array([.8, .9, 1.1])
    w = cl(n * 1.9 - r * .8)[..., None]                                     # vòng tối mở ra từ sau quả cầu
    return (a * (1 - w) + b * w).astype(np.float32)


def B_cam(cam):
    class C:
        W, H, f, cy = cam.W, cam.H, cam.f, cam.H / 2
        M = np.eye(4)[:3]
    return C


def samples(t):
    return 14


def text(c, t):
    e = T(8, 1) - .16
    grow(c, t, "Mọc ở Úc", 130, 505, 150, T(7, 2, 3), e, anchor=0, lag=.030, out=.10)
    grow(c, t, "từ 1972", 130, 675, 150, T(7, 3, 3), e + .02, anchor=0, lag=.030, out=.10, color="#FFD25C")
    e = T(8, 3) - .16
    grow(c, t, "Hơn 40", 130, 505, 150, T(8, 1), e, anchor=0, lag=.026, out=.10, color="#FFD25C")
    grow(c, t, "quốc gia", 130, 675, 150, T(8, 1, 3), e + .02, anchor=0, lag=.026, out=.10)
    grow(c, t, "Việt Nam", 130, 600, 190, TV, T(8, 4) + .03, anchor=0, lag=.022, out=.12, color="#FFD25C")
