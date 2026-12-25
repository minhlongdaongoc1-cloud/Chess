"""Cá chép vượt vũ môn: vọt khỏi mặt nước ở cánh bình phong thứ nhất, lao xuống ở cánh thứ hai, ngay trước khi lật ra điểm số.

Thân cá uốn đúng theo đường bay. Toạ độ riêng của cá: d = khoảng cách từ mũi về đuôi, w = lệch về phía lưng, đơn vị là chiều dài cá.
"""
from scipy.interpolate import PchipInterpolator

from chung import *
from tranh import HZ, bong
import trong

VOT, LAO = T(13, 2), T(13, 4)                                        # hai cú trống: rời nước, chạm nước; đỉnh nhảy rơi vào nốt cao nhất
X0, X1, MAT, CAO, DAI = 196, 764, 896, 452, 392                      # chỗ vọt, chỗ lao, mặt nước, độ cao, chiều dài cá
V = np.linspace(-.7, 1.7, 1201)
BAY = np.stack([lerp(X0, X1, V), MAT - 4 * CAO * V * (1 - V)], 1)
S_ = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(BAY, axis=0).T))])
_s = [0, .02, .06, .12, .20, .32, .46, .62, .76, .86]
LUNG = PchipInterpolator(_s, [0, .026, .053, .086, .114, .136, .126, .092, .055, .040])
BUNG = PchipInterpolator(_s, [0, .022, .043, .066, .090, .114, .107, .073, .043, .034])


def _hinh():
    """Các mảng của con cá trong toạ độ (d, w)."""
    s = np.linspace(0, 1, 64) ** 1.4 * .86
    q = lambda *a: bez(*a, n=14)
    o = dict(
        than=np.concatenate([np.stack([s, LUNG(s)], 1), np.stack([s, -BUNG(s)], 1)[::-1]]),
        bung=np.concatenate([np.stack([s[8:], -BUNG(s[8:])], 1), np.stack([s[8:], -.42 * BUNG(s[8:])], 1)[::-1]]),
        duoi=q((.84, .038), ((.93, .05), (1.02, .11), (1.17, .20)), ((1.10, .10), (1.04, .045), (1.015, 0)), ((1.04, -.045), (1.10, -.10), (1.16, -.19)), ((1.02, -.10), (.93, -.045), (.84, -.034))),
        lung=q((.28, .11), ((.30, .20), (.33, .235), (.37, .232)), ((.45, .210), (.56, .150), (.70, .112)), ((.69, .09), (.68, .07), (.66, .06))),
        nguc=q((.255, -.040), ((.30, -.10), (.36, -.18), (.48, -.205)), ((.45, -.13), (.39, -.070), (.30, -.034))),
        chau=q((.47, -.09), ((.50, -.15), (.55, -.185), (.64, -.19)), ((.61, -.13), (.59, -.10), (.56, -.08))),
        hau=q((.68, -.05), ((.70, -.10), (.73, -.13), (.81, -.135)), ((.79, -.09), (.78, -.06), (.76, -.04))),
        mang=q((.225, .098), ((.262, .05), (.262, -.03), (.215, -.076))))
    tia = [np.linspace((.875, .03 * u), (1.0 + .125 * abs(u) ** 1.2, .155 * u), 6) for u in np.linspace(-1, 1, 9)]
    tia += [np.linspace((.315 + .043 * i, .10), (.355 + .043 * i, .222 - .0137 * i), 6) for i in range(8)]
    tia += [np.linspace((.285, -.05), (.44 - .035 * i, -.180 + .030 * i), 6) for i in range(4)]
    vay = []
    for i in range(12):                                              # vảy: hàng cung chồng nhau, nhỏ dần về đuôi
        for j in range(6):
            f = lerp(-.36, .84, (j + .5 * (i % 2)) / 5.5)
            d0, a = .262 + .048 * i, np.linspace(-1.35, 1.35, 7)
            d = d0 + .046 * np.cos(a)
            b = f + .125 * np.sin(a)
            vay.append(np.stack([d, np.where(b > 0, b * LUNG(np.minimum(d, .86)), b * BUNG(np.minimum(d, .86)))], 1))
    rau = [q((.022, -.018), ((.015, -.05), (.03, -.075), (.075, -.10))), q((.045, -.036), ((.05, -.06), (.07, -.075), (.11, -.085)))]
    return o, tia, vay, rau


HINH = _hinh()


def uon(t):
    """(d, w) -> toạ độ tranh ở thời điểm t: mỗi khúc thân nằm đúng chỗ mũi cá vừa bay qua, thêm chút quẫy đuôi."""
    s0 = np.interp((t - VOT) / (LAO - VOT), V, S_)

    def f(p):
        d, w = p[:, 0], p[:, 1]
        v = np.interp(s0 - d * DAI, S_, V)
        g = np.stack([np.full_like(v, X1 - X0), -4 * CAO * (1 - 2 * v)], 1)
        g /= np.hypot(g[:, 0], g[:, 1])[:, None]
        w = w + .070 * d ** 1.6 * np.sin(TAU * (.8 * d - 2.5 * (t - VOT)))
        return np.stack([lerp(X0, X1, v), MAT - 4 * CAO * v * (1 - v)], 1) + np.stack([g[:, 1], -g[:, 0]], 1) * (w * DAI)[:, None]
    return f


def _ca(c, f):
    o, tia, vay, rau = HINH
    p = {k: poly(f(q), k != "mang") for k, q in o.items()}
    vien = join([p[k] for k in ("duoi", "lung", "chau", "hau", "than", "nguc")])
    c.drawPath(vien, line(THEN, 15, 1, "round", skia.Paint.kRound_Join))
    for k in ("duoi", "lung", "chau", "hau"):
        c.drawPath(p[k], ink(GOLD))
    c.drawPath(p["than"], ink(SON)); c.drawPath(p["bung"], ink(EGG))
    c.save(); c.clipPath(p["than"], True)
    c.drawPath(join([poly(f(q)) for q in vay]), line(GOLD, 2.3))
    c.restore()
    c.drawPath(p["than"], line(GOLD, 3.6)); c.drawPath(p["mang"], line(GOLD, 4.2))
    c.drawPath(p["nguc"], line(THEN, 6)); c.drawPath(p["nguc"], ink(GOLD))
    c.drawPath(join([poly(f(q)) for q in tia]), line(THEN, 2.2, .8))
    c.drawPath(join([poly(f(q)) for q in rau]), line(GOLD, 3, 1, "round"))
    (x, y), = f(np.array([[.112, .030]]))
    for r, m in ((9.5, GOLD), (7.4, EGG), (4.2, THEN)):
        c.drawCircle(x, y, r, ink(m))


def _nuoc(c, t, t0, x, v, seed):
    """Một cú toé nước: vành sóng dẹt, vương miện nước, giọt bắn theo đúng trọng lực của con cá."""
    a = t - t0
    if a < 0 or a > 1.6:
        return
    c.save(); c.clipRect(skia.Rect.MakeLTRB(-60, HZ + 4, 1980, 1100))
    for j in range(5):
        b = a - .085 * j
        if b > 0:
            r = 40 + 380 * v * (1 - math.exp(-b / .50))
            c.drawOval(skia.Rect.MakeXYWH(x - r, MAT - .23 * r, 2 * r, .46 * r), line(GOLD, 1.4 + 4.4 * math.exp(-b / .30), math.exp(-b / .55)))
    c.restore()
    k = math.sin(math.pi * min(1, a / .40)) ** .8 if a < .40 else 0
    if k > .02:                                                      # vương miện: cánh nước xoè như cánh sen
        for i in np.argsort(-np.abs(np.arange(9) - 4)):
            z = math.radians((i - 4) * 17 - 90)
            l = (150 - 17 * abs(i - 4)) * v * k
            q = trong.leaf(x + (i - 4) * 9, MAT + 4, x + (i - 4) * 9 + l * math.cos(z), MAT + 4 + l * math.sin(z), 10)
            c.drawPath(q, line(THEN, 6)); c.drawPath(q, ink(EGG if i % 2 else GOLD))
    r = np.random.default_rng(seed)
    n = int(30 * v)
    g, z, s = 8 * CAO / (LAO - VOT) ** 2, r.normal(0, .40, n), r.uniform(.38, 1, n) * 1180 * v ** .5
    X, Y, R = x + r.uniform(-26, 26, n) + s * np.sin(z) * a, MAT - s * np.cos(z) * a + g * a * a / 2, r.uniform(2.8, 7.6, n)
    for i in range(n):
        if Y[i] < MAT + 8 * (z[i] % 1):
            c.drawCircle(X[i], Y[i], R[i], ink(EGG if i % 3 else GOLD))


def ve(c, t):
    if t < VOT - .1 or t > LAO + 1.6:
        return
    f = uon(t)
    v = (t - VOT) / (LAO - VOT)
    if 0 < v < 1.2:
        bong(c, lerp(X0, X1, v) - 60, 150, t, SON, .85 * math.sin(math.pi * min(1, v / 1.2)))
    _nuoc(c, t, VOT, X0, .85, 5)
    c.save(); c.clipRect(skia.Rect.MakeLTRB(-60, MAT, 1980, 1100))   # phần còn dưới nước: chỉ thấy nét
    c.drawPath(join([poly(f(HINH[0][k]), True) for k in ("than", "duoi")]), line(GOLD, 2.4, .34))
    c.restore()
    c.save(); c.clipRect(skia.Rect.MakeLTRB(-60, -60, 1980, MAT))
    _ca(c, f)
    c.restore()
    _nuoc(c, t, LAO, X1, 1.1, 8)
