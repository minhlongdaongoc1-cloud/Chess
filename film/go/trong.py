"""Mặt trống đồng vẽ bằng đường nét: sao 14 tia, vành hoa văn, chim, người múa, hươu, thuyền.

Đơn vị: bán kính mặt trống = 1000. Hình trong vành có hệ toạ độ riêng: +x là hướng đi (ngược chiều kim đồng hồ),
-y là hướng ra rìa trống, chân đứng ở y = 0, cao khoảng 100.
"""
import math
from functools import lru_cache

import numpy as np
import skia

from engine import TAU, bez, join, lerp, moved, poly, strip
from lac import EGG, GOLD, SON, THEN, ink, line

RAYS = 14


def star(r0, r1, n=RAYS, a0=-math.pi / 2):
    a = a0 + np.arange(2 * n) * math.pi / n
    r = np.where(np.arange(2 * n) % 2 == 0, r1, r0)
    return np.stack([r * np.cos(a), r * np.sin(a)], 1)


@lru_cache(None)
def star_path(r0=78, r1=205):
    return poly(star(r0, r1), True)


@lru_cache(None)
def feathers(r0=100, r1=205, m=4):
    """Chữ V lồng nhau giữa các tia sao (hoạ tiết lông công)."""
    b = skia.PathBuilder()
    for i in range(RAYS):
        a = -math.pi / 2 + (i + .5) * TAU / RAYS
        for j in range(m):
            q = r0 + 16 + j * 25
            w = math.pi / RAYS * (.30 + .50 * j / (m - 1))
            p = [(r * math.cos(a + s * w), r * math.sin(a + s * w)) for s, r in ((-1, min(q + 30, r1)), (0, q), (1, min(q + 30, r1)))]
            b.moveTo(*p[0]); b.lineTo(*p[1]); b.lineTo(*p[2])
    return b.detach()


@lru_cache(None)
def dots(r, n, q):
    p = skia.Path()
    for i in range(n):
        a = i * TAU / n
        p.addCircle(r * math.cos(a), r * math.sin(a), q)
    return p


@lru_cache(None)
def tangents(r, n, q):
    """Vòng tròn đồng tâm nối nhau bằng tiếp tuyến."""
    b = skia.PathBuilder()
    for i in range(n):
        a, z = i * TAU / n, (i + 1) * TAU / n
        b.moveTo((r + q) * math.cos(a), (r + q) * math.sin(a))
        b.lineTo((r - q) * math.cos(z), (r - q) * math.sin(z))
    return b.detach()


@lru_cache(None)
def saw(r0, r1, n):
    b = skia.PathBuilder()
    for i in range(n):
        a = i * TAU / n
        w = TAU / n * .46
        b.moveTo(r0 * math.cos(a - w), r0 * math.sin(a - w))
        b.lineTo(r1 * math.cos(a), r1 * math.sin(a))
        b.lineTo(r0 * math.cos(a + w), r0 * math.sin(a + w))
        b.close()
    return b.detach()


@lru_cache(None)
def ess(r, n, q):
    """Vành chữ S nằm gối nhau."""
    ps = []
    for i in range(n):
        a = i * TAU / n
        w = TAU / n * r * .46
        u = np.linspace(-1, 1, 25)
        x, y = u * w, q * np.sin(u * math.pi) * -1
        t = a + x / r
        ps.append(poly(np.stack([(r + y) * np.cos(t), (r + y) * np.sin(t)], 1)))
    return join(ps)


# --- hình người, chim, hươu --------------------------------------------------------------------
Q = 24                                          # số pha giữ sẵn cho mỗi vòng cử động


def _limb(pts, w0, w1):
    p = np.asarray(bez(pts[0], *[(pts[i], pts[i], pts[i + 1]) for i in range(1, len(pts) - 1)], n=14) if len(pts) > 2 else pts, float)
    return strip(p, np.linspace(w0, w1, len(p)))


def leaf(x0, y0, x1, y1, w, bend=0.0, n=16):
    """Lá / lông vũ: nhọn hai đầu, cong theo bend."""
    u = np.linspace(0, 1, n)
    d = np.array([x1 - x0, y1 - y0])
    m = np.array([-d[1], d[0]])
    p = np.array([x0, y0]) + u[:, None] * d + (np.sin(u * math.pi) * bend)[:, None] * m
    return strip(p, w * np.sin(np.clip(u * 1.02 + .06, 0, 1) * math.pi) ** .8 + .25)


@lru_cache(None)
def bird(k):
    """Chim mỏ dài, mào ngả sau. Trả về (thân, cánh gần, cánh xa, nét khắc)."""
    f = k / Q
    up = math.sin(TAU * f)                       # 1 = cánh giơ cao, -1 = cánh cụp xuống
    lag = math.sin(TAU * (f - .09))
    dy = -5 * math.sin(TAU * (f - .27))          # thân nhấp theo nhịp vỗ
    body = join([
        strip(bez((-30, 3), ((-12, 11), (12, 9), (24, -2)), ((32, -9), (38, -11), (47, -9))), np.interp(np.linspace(0, 1, 81), [0, .3, .62, .84, 1], [3, 9.5, 8, 4.2, 5.6])),
        poly([(46, -14.5), (92, -4.5), (91, -2.5), (46, -5)], True),
        leaf(45, -13, 6, -27, 3.4, .16),
        poly([(-26, -1), (-78, -13), (-84, -2), (-80, 12), (-26, 7)], True)])
    cut = skia.PathBuilder()
    for y in (-8.5, -2.5, 3.5, 8.5):
        cut.moveTo(-34, 1.6 + y * .22); cut.lineTo(-90, y * 1.05)
    cut.moveTo(-20, 2.5); cut.quadTo(4, 3.5, 24, -4)
    eye = skia.Path(); eye.addCircle(47, -9.6, 2.1)

    def wing(s, l, x0):
        h, sw = -50 * s - 3, -12 - 11 * (1 - abs(s))
        tip = (x0 + sw - 6 * (s - l), h - 7 * (l - s))
        a, b = (x0 + 15, 0), (x0 - 17, 1)
        w = skia.PathBuilder()
        w.moveTo(*a); w.quadTo(x0 + 12, h * .62, *tip); w.quadTo(x0 - 22 + sw * .4, h * .55, *b); w.close()
        st = skia.PathBuilder()
        for q in (.2, .4, .6, .8):
            e = (lerp(a[0], b[0], q), 0)
            st.moveTo(lerp(e[0], tip[0], .16), lerp(e[1], tip[1], .16)); st.quadTo(lerp(x0 + 9, x0 - 17 + sw * .4, q), h * .58, lerp(e[0], tip[0], .93), lerp(e[1], tip[1], .93))
        return w.detach(), st.detach()
    near, s1 = wing(lerp(-.52, 1, (up + 1) / 2), lerp(-.52, 1, (lag + 1) / 2), 6)
    far, _ = wing(lerp(-.42, .92, (lag + 1) / 2), lerp(-.42, .92, (up + 1) / 2), 13)
    return tuple(moved(p, 0, dy) for p in (body, near, far, cut.detach(), eye, s1))


@lru_cache(None)
def dancer(k):
    """Người đội mũ lông chim, bước theo nhịp, tay giơ rìu."""
    f = k / Q
    s, c = math.sin(TAU * f), math.cos(TAU * f)
    bob = -2.2 * abs(s)
    hip, neck = np.array([0, -41 + bob]), np.array([4, -68 + bob])
    ps = []
    for q in (1, -1):                             # hai chân
        sw = q * s
        foot = np.array([13 * sw + 1, -max(0, q * c) * 7])
        knee = (hip + foot) / 2 + np.array([7.5, -1.5])
        ps += [_limb([hip + [0, 3], knee, foot], 5.2, 2.9), poly([foot + [-3, 0], foot + [8.5, 0], foot + [2, -4.4], foot + [-2, -4]], True)]
    ps += [poly([hip + [-6, 0], hip + [6, 0], neck + [8, 1], neck + [-7, 0]], True)]
    ps += [poly([hip + [-5, -4], hip + [-19 - 3 * s, 21], hip + [-9 - 2 * s, 23], hip + [1, 2]], True), poly([hip + [4, -4], hip + [12 + 2 * s, 19], hip + [5, 20], hip + [-1, 2]], True)]
    head = neck + [2.5, -9]
    h = skia.Path(); h.addOval(skia.Rect.MakeXYWH(head[0] - 5.4, head[1] - 6, 11, 12)); ps += [h, poly([head + [4, -2], head + [9, 1.4], head + [4, 3]], True)]
    for a, l, w in ((-14, 43, 3.7), (-32, 41, 3.7), (-52, 35, 3.4), (4, 38, 3.4)):
        z = math.radians(a - 90 + 4 * math.sin(TAU * (f - .12)))
        ps.append(leaf(*(head + [-1, -4]), head[0] + l * math.cos(z), head[1] - 4 + l * math.sin(z), w, -.10))
    ha = neck + [21, -9 - 7 * c]                   # tay trước cầm rìu
    ps += [_limb([neck + [5, 4], neck + [14, 6], ha], 3.6, 2.4), strip([ha + [1.5, 13], ha + [2.5, -17]], 1.35), poly([ha + [0, -19], ha + [13, -23], ha + [15, -9], ha + [3, -12]], True)]
    hb_ = neck + [-19, 3 + 8 * c]
    ps += [_limb([neck + [-4, 4], neck + [-13, 8], hb_], 3.6, 2.2)]
    cut = skia.PathBuilder()
    cut.moveTo(*(hip + [-7, -1.5])); cut.lineTo(*(hip + [7, -1.5])); cut.moveTo(*(hip + [-4, 1])); cut.lineTo(*(hip + [-13 - 2.5 * s, 21]))
    e = skia.Path(); e.addCircle(head[0] + 1.6, head[1] - 1, 1.35)
    return join(ps), cut.detach(), e


@lru_cache(None)
def deer(k):
    """Hươu chạy, gạc nhiều nhánh."""
    f = k / Q
    s, c = math.sin(TAU * f), math.cos(TAU * f)
    y = -5 * c
    ps = [strip(bez((-34, -44 + y), ((-20, -53 + y), (10, -46 + y), (26, -51 + y))), np.interp(np.linspace(0, 1, 41), [0, .15, .5, .85, 1], [5, 11, 9.5, 12, 8])),
          strip(bez((24, -53 + y), ((33, -62 + y), (38, -72 + y), (42, -80 + y))), np.linspace(8.5, 4.6, 41)),
          poly([(37, -86 + y), (47, -86 + y), (62, -76 + y), (60, -72 + y), (45, -74 + y), (38, -77 + y)], True),
          leaf(38, -82 + y, 27, -88 + y, 2.6), poly([(-34, -50 + y), (-46, -56 + y), (-37, -43 + y)], True)]
    for x0, ph in ((23, 0), (15, .13), (-25, .55), (-32, .68)):
        z = TAU * (f + ph)
        fx, fy = x0 + 21 * math.cos(z), -max(0, math.sin(z)) * 17
        kn = np.array([(x0 + fx) / 2 + (5 if x0 > 0 else -4), (-40 + fy) / 2 + y * .5])
        ps.append(_limb([(x0, -44 + y), kn, (fx, fy)], 5.4, 1.9))
    g = skia.PathBuilder()
    for q in (0, 1):
        b = np.array([41 - 3 * q, -86 + y])
        g.moveTo(*b); g.quadTo(b[0] - 14 - 4 * q, b[1] - 14, b[0] - 6 - 9 * q, b[1] - 35)
        for u, l in ((.35, 12), (.62, 13), (.85, 10)):
            px, py = b[0] - (13 + 4 * q) * math.sin(u * math.pi) * .9 - (6 + 9 * q) * u, b[1] - 34 * u
            g.moveTo(px, py); g.lineTo(px + l * .9, py - l * .75)
    sp = skia.Path()
    for x, yy in ((-22, -51), (-11, -46), (0, -50), (10, -46), (20, -52), (-16, -42)):
        sp.addCircle(x, yy + y, 1.7)
    return join(ps), g.detach(), sp


def place(c, r, phi, s):
    """Đưa bút vào chỗ của hình trên vành: phi (radian) đếm ngược chiều kim đồng hồ từ đỉnh."""
    c.rotate(-math.degrees(phi))
    c.translate(0, -r)
    c.scale(-s, s)


def d_bird(c, k, m=GOLD, cutw=2.0, a=1.0):
    b, near, far, cut, eye, st = bird(int(k) % Q)
    c.drawPath(far, ink(SON, a)); c.drawPath(far, ink(m, .38 * a))
    c.drawPath(b, ink(m, a))
    c.drawPath(near, line(THEN, cutw * 1.7, a, join=skia.Paint.kRound_Join))
    c.drawPath(near, ink(m, a))
    p = line(THEN, cutw, a, "round")
    c.drawPath(cut, p); c.drawPath(st, p)
    c.drawPath(eye, ink(THEN, a))


def d_dancer(c, k, m=GOLD, bg=SON, cutw=1.8, a=1.0):
    b, cut, e = dancer(int(k) % Q)
    c.drawPath(b, ink(m, a)); c.drawPath(cut, line(bg, cutw, a, "round")); c.drawPath(e, ink(bg, a))


def d_deer(c, k, m=GOLD, bg=THEN, a=1.0):
    b, g, sp = deer(int(k) % Q)
    c.drawPath(b, ink(m, a)); c.drawPath(g, line(m, 3.1, a, "round")); c.drawPath(sp, ink(bg, a))


# --- cả mặt trống --------------------------------------------------------------------------------
# (tên, bán kính trong, ngoài)
BANDS = dict(sao=(0, 214), v1=(222, 258), v2=(258, 302), v3=(302, 344), nguoi=(356, 520), v4=(528, 566), huou=(574, 690), v5=(698, 736),
             chim=(744, 884), v6=(890, 922), v7=(922, 966), vien=(972, 1000))
N_NGUOI, N_HUOU, N_CHIM = 16, 14, 18


def ring(c, r0, r1, m, a=1.0):
    c.drawCircle(0, 0, (r0 + r1) / 2, line(m, r1 - r0, a))


def drum(c, on=None, rot=None, ph=0.0, base=True, figures=True, span=1.0):
    """on[tên] = độ hiện 0..1 của từng vành; rot[tên] = góc xoay (radian, ngược chiều kim đồng hồ); ph = pha cử động (vòng)."""
    on, rot = on or {}, rot or {}
    vis = lambda k: on.get(k, 1.0)

    def band(k, fn):
        a = vis(k)
        if a <= .003:
            return
        c.save()
        if k in rot:
            c.rotate(-math.degrees(rot[k]))
        fn(a)
        c.restore()
    if base:
        c.drawCircle(0, 0, 1000, ink(THEN))

    def sao(a):
        c.drawCircle(0, 0, 214, ink(SON, a))
        c.drawPath(feathers(), line(GOLD, 4.2, a * .95))
        c.drawPath(star_path(), line(SON, 9, a))
        c.drawPath(star_path(), ink(GOLD, a))
        ring(c, 212, 219, GOLD, a)

    def nguoi(a):
        r0, r1 = BANDS["nguoi"]
        ring(c, r0, r1, SON, a)
        ring(c, r0 - 6, r0 - 1, GOLD, a); ring(c, r1 + 1, r1 + 6, GOLD, a)
        if figures:
            for i in range(N_NGUOI):
                c.save(); place(c, r0 + 5, i * TAU / N_NGUOI, 1.26); d_dancer(c, (ph + (i % 4) / 4) * Q, a=a); c.restore()

    def huou(a):
        r0, r1 = BANDS["huou"]
        ring(c, r0, r1, EGG, a)
        ring(c, r0 - 6, r0 - 1, GOLD, a); ring(c, r1 + 1, r1 + 6, GOLD, a)
        if figures:
            for i in range(N_HUOU):
                c.save(); place(c, r0 + 4, i * TAU / N_HUOU, .90); d_deer(c, (ph + i / 7) * Q, THEN, EGG, a=a); c.restore()

    def chim(a):
        r0, r1 = BANDS["chim"]
        ring(c, r0 - 6, r0 - 1, GOLD, a); ring(c, r1 + 1, r1 + 6, GOLD, a)
        if figures:
            for i in range(N_CHIM):
                c.save(); place(c, (r0 + r1) / 2 - 8, i * TAU / N_CHIM, 1.46); d_bird(c, (ph + i / 6) * Q, a=a); c.restore()

    def tang(r0, r1, n):
        r = (r0 + r1) / 2
        q = (r1 - r0) * .30

        def f(a):
            c.drawPath(tangents(r, n, q), line(GOLD, 2.6, a))
            c.drawPath(dots(r, n, q), ink(THEN, a)); c.drawPath(dots(r, n, q), line(GOLD, 2.8, a)); c.drawPath(dots(r, n, q * .36), ink(GOLD, a))
        return f
    band("sao", sao)
    band("v1", lambda a: (c.drawPath(dots(240, 56, 6.2), ink(GOLD, a)), ring(c, 254, 258, GOLD, a)))
    band("v2", tang(260, 300, 30))
    band("v3", lambda a: (ring(c, 300, 304, GOLD, a), c.drawPath(ess(323, 34, 11), line(GOLD, 4.2, a, "round")), ring(c, 342, 346, GOLD, a)))
    band("nguoi", nguoi)
    band("v4", tang(528, 566, 64))
    band("huou", huou)
    band("v5", tang(698, 736, 84))
    band("chim", chim)
    band("v6", lambda a: c.drawPath(dots(906, 168, 6.4), ink(GOLD, a)))
    band("v7", lambda a: (ring(c, 922, 966, SON, a), c.drawPath(saw(924, 964, 126), ink(GOLD, a)), ring(c, 920, 924, GOLD, a)))
    band("vien", lambda a: ring(c, 970, 1000, GOLD, a))
