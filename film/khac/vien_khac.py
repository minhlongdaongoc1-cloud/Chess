"""Khung tranh là thước thời gian: một đường viền đen, mỗi phách (mỗi năm) khắc thêm một vạch theo chiều kim đồng hồ.

Cạnh ngang 39 vạch, cạnh đứng 21 vạch, tổng 120: 1945 rơi đúng góc phải trên, và 2026 khép lại đúng vạch 1906.
"""
import numpy as np

from dong import cl, lx, ra
from may_in import GIAY, THAN
from nhip import BEAT, NAM0
from ve import chu, mt, nhat

X0, Y0, X1, Y1, D = 34.0, 41.5, 1886.0, 1038.5, 19.0
B = (X1 - X0) / 39
_r = np.random.default_rng(1906)
LECH = _r.uniform(-1, 1, (121, 4))


def cho(k):
    """Vạch k: điểm giữa nét viền, hướng dọc viền, hướng vào trong."""
    k = k % 120
    for n, p, t, v in ((39, (X0, Y0), (1, 0), (0, 1)), (21, (X1, Y0), (0, 1), (-1, 0)), (39, (X1, Y1), (-1, 0), (0, -1)), (21, (X0, Y1), (0, -1), (1, 0))):
        if k < n:
            t, v = np.array(t, float), np.array(v, float)
            return np.array(p, float) + t * k * B + v * D / 2, t, v
        k -= n


def _vach(i, k=1.0):
    p, t, v = cho(i)
    w = (6.2 if i % 10 != 4 else 9.5) * (1 + .18 * LECH[i, 0])
    if i % 120 in (0, 39, 60, 99):                                              # góc khung: nhát chéo như mộng ghép
        g = {0: (1, 1), 39: (-1, 1), 60: (-1, -1), 99: (1, -1)}[i % 120]
        c = np.array([X0 if g[0] > 0 else X1, Y0 if g[1] > 0 else Y1])
        a, b = c - np.array(g) * 6, c + np.array(g) * (D + 7) * k
        return nhat([a, b], w, w * 1.1, i, .1, 12)
    u = t * LECH[i, 1] * 1.6
    a, b = p - v * (D / 2 + 5) - u, p - v * (D / 2 + 5) + v * (D + 10) * k + u
    return nhat([a, b], w, w * .9, i, .1, 12)


def vien(T, b, k=THAN, nen=GIAY, nhan=True, day=1.0, tuoi=0, cao=0, le=True, kle=GIAY, tren=True):
    """b: phách hiện tại (số thực). day: tỉ lệ bề dày nét viền. le: chừa lề giấy trắng ngoài viền. tren: vẽ luôn dăm và số năm."""
    d = D * day
    if le:
        for q in ((-200, -200, 2120, Y0 + 4), (-200, Y1 - 4, 2120, 1280), (-200, 0, X0 + 4, 1080), (X1 - 4, 0, 2120, 1080)):
            T.hop(*q, kle)
    T.hop(X0, Y0, X1, Y0 + d, k, cao, tuoi)
    T.hop(X0, Y1 - d, X1, Y1, k, cao, tuoi)
    T.hop(X0, Y0, X0 + d, Y1, k, cao, tuoi)
    T.hop(X1 - d, Y0, X1, Y1, k, cao, tuoi)
    n = int(np.floor(b + 1e-6))
    x = (b - n) * BEAT
    T.da([_vach(i) for i in range(min(n, 121))], nen, cao)
    if 0 <= n <= 120:
        T.da([_vach(n, float(ra(x / .05)))], nen, cao)
    if tren:
        vien_tren(T, b, k, nen, nhan, tuoi, cao)


def vien_tren(T, b, k=THAN, nen=GIAY, nhan=True, tuoi=0, cao=0):
    """Dăm gỗ văng ra ở vạch đang khắc, và số năm đi theo vạch đó."""
    n = int(np.floor(b + 1e-6))
    x = (b - n) * BEAT
    if 0 <= n <= 120:
        p, t, v = cho(n)
        for j in range(3):
            a = LECH[(n * 3 + j) % 121]
            s = x * (1 + .25 * a[3])
            if s > .30:
                continue
            q = p + v * (30 + 260 * a[0] ** 2 * (1 if j else .4)) * s * 3.2 + t * (a[1] * 210 + 90) * s * 1.7 + np.array([0, 900 * s * s])
            r = (7 + 5 * abs(a[2])) * float(cl(1 - (s / .30) ** 3))
            with T.dat(mt(q[0], q[1], r, a[2] * 180 + 1500 * s * a[1])):
                T.da([np.float32([(-1.5, -.35), (1.4, -.6), (1.1, .4), (-1.2, .55)])], k, cao, tuoi)
    if nhan and n >= 0:
        nhan_nam(T, min(n, 120), x, k, nen, cao, tuoi)


def nhan_nam(T, n, x, k, nen, cao=0, tuoi=0, co=40):
    """Số năm đi theo vạch đang khắc."""
    p, t, v = cho(n)
    c = p + v * (D / 2 + 30)
    c = np.array([cl(c[0], X0 + D + 58, X1 - D - 58), cl(c[1], Y0 + D + 32, Y1 - D - 32)])
    if abs(v[0]) > .5:
        c[0] = X0 + D + 60 if v[0] > 0 else X1 - D - 60
    s = 1 + .30 * float(1 - lx(x, 6.0, .6))
    with T.dat(mt(c[0], c[1], s)):
        T.da([np.float32([(-50, -24), (50, -25), (52, 23), (-51, 24)])], nen, cao)
        chu(T, str(NAM0 + n), 0, 15, co, k, cao=cao, tuoi=max(tuoi, int(220 * np.exp(-x / .12))), seed=n)


def vien_dem(T, b, k=2, kn=7, hien=1.0, le=0.0):
    """Khung trên ván đêm: hai đường chỉ khắc mảnh, vạch đã khắc hắt sáng (mã k), chỉ mã kn."""
    d = 2.6
    for a, e in ((0, D), (1, 0)):
        x0, y0, x1, y1 = (X0 + e * a, Y0 + e * a, X1 - e * a, Y1 - e * a) if a == 0 else (X0 + D, Y0 + D, X1 - D, Y1 - D)
        for q in ((x0, y0, x1, y0 + d), (x0, y1 - d, x1, y1), (x0, y0, x0 + d, y1), (x1 - d, y0, x1, y1)):
            T.hop(*q, kn)
    n = int(np.floor(b + 1e-6))
    x = (b - n) * BEAT
    T.da([_vach(i) for i in range(max(0, n - 200), min(n, 121))], kn)
    m = min(n, 120)
    T.da([_vach(i) for i in range(max(0, m - 5), m)] + [_vach(m, float(ra(x / .05)))], k)
    p, t, v = cho(m)
    for j in range(3):
        a = LECH[(n * 3 + j) % 121]
        s = x * (1 + .25 * a[3])
        if s < .30:
            q = p + v * (30 + 260 * a[0] ** 2 * (1 if j else .4)) * s * 3.2 + t * (a[1] * 210 + 90) * s * 1.7 + np.array([0, 900 * s * s])
            r = (7 + 5 * abs(a[2])) * float(cl(1 - (s / .30) ** 3))
            with T.dat(mt(q[0], q[1], r, a[2] * 180 + 1500 * s * a[1])):
                T.da([np.float32([(-1.5, -.35), (1.4, -.6), (1.1, .4), (-1.2, .55)])], k)
    c = p + v * (D / 2 + 30)
    c = np.array([cl(c[0], X0 + D + 58, X1 - D - 58), cl(c[1], Y0 + D + 32, Y1 - D - 32)])
    if abs(v[0]) > .5:
        c[0] = X0 + D + 60 if v[0] > 0 else X1 - D - 60
    with T.dat(mt(c[0], c[1], 1 + .30 * float(1 - lx(x, 6.0, .6)))):
        chu(T, str(NAM0 + m), 0, 15, 40, k, seed=n)
