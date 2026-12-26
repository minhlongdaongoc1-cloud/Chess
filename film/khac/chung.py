"""Phần dùng chung của các cảnh: cú in, máy quay, rung giấy, in một khung hình."""
import numpy as np

from dong import cl, rung
from nhip import BEAT, FPS, KH
from ve import Tam, mt


def in_xuong(t, tk, lau=.10, cao=225.0, phong=.45, uot=.50, nay=.022):
    """Một bản in rơi từ phía người xem, chạm giấy đúng tk. Trả về None nếu chưa hiện, hoặc (phóng, độ cao, độ tươi)."""
    x = t - tk
    if x < -lau:
        return None
    if x < 0:
        h = 1 - (1 + x / lau) ** 2.3
        return 1 + phong * h, cao * h, 0
    return 1 - nay * float(rung(x, 7.5, .06)), 0, int(255 * np.exp(-x / uot))


def lac(t, *dap):
    """Giấy giật khi có cú đập: dap = (thời điểm, độ mạnh điểm ảnh[, hướng độ])."""
    d = np.zeros(2)
    for i, c in enumerate(dap):
        x = t - c[0]
        if 0 <= x < .6:
            g = np.radians(c[2] if len(c) > 2 else 70 + 97 * i)
            d += c[1] * np.exp(-x / .075) * np.cos(2 * np.pi * 9.5 * x) * np.array([np.cos(g), np.sin(g)])
    return d


class Quay:
    """Máy quay 2D: tâm nhìn (x, y) trong thế giới, độ phóng z, nghiêng g (độ)."""

    def __init__(s, x=960.0, y=540.0, z=1.0, g=0.0, dx=0.0, dy=0.0):
        s.x, s.y, s.z, s.g, s.dx, s.dy = x, y, z, g, dx, dy

    def m(s):
        return mt(960 + s.dx, 540 + s.dy, s.z, s.g, tx=s.x, ty=s.y)

    def giay(s, mu=.5, x0=960.0, y0=540.0):
        """Toạ độ giấy: trượt theo máy, phóng dịu (mũ mu) để thớ giấy không vỡ hoặc rối khi phóng nhiều."""
        k = s.z ** mu
        m = mt(960 + s.dx, 540 + s.dy, k, s.g, tx=960 + (s.x - x0) * s.z / k, ty=540 + (s.y - y0) * s.z / k)
        import skia
        r = skia.Matrix()
        m.invert(r)
        return r


def mau(nhanh, trap):
    """Số lượt vẽ và độ phóng theo tốc độ nhanh nhất trong khung (điểm ảnh mỗi khung ở cỡ 1920)."""
    n = int(np.clip(np.ceil(nhanh * trap / 7.0), 2, 28))
    return n, 2 if n >= 6 else 3


def giay_nhoe(giay, f, trap, buoc=3.0):
    """Máy quay lao nhanh thì thớ giấy và đốm mực cũng phải nhoè: các mốc ma trận giấy trong lúc màn trập mở, cách nhau chừng `buoc` điểm ảnh
    (chỉ một nếu giấy gần như đứng yên). Không có bước này thì đốm mực nhảy lung tung mỗi khung, thớ gỗ rung như bánh xe quay ngược."""
    A, B = (np.array([[m[j * 3 + i] for i in range(3)] for j in range(2)]) for m in (giay((f - .5 * trap) / FPS), giay((f + .5 * trap) / FPS)))
    goc = np.array([(0, 0, 1), (1920, 0, 1), (0, 1080, 1), (1920, 1080, 1)], float).T
    n = int(np.clip(np.ceil(np.hypot(*((A - B) @ goc)).max() / buoc), 1, 12))
    return [giay((f + trap * (i / n - .5)) / FPS) for i in range(n + 1)] if n > 1 else [giay(f / FPS)]


def in_khung(M, ve, f, nhanh=12, trap=.55, amp=.62, nen=0, giay=None, tang=(), dam=.42, hat=None, n=None, ss=3, **kw):
    """In khung hình f: ve(T, t) vẽ một lượt; nhiều lượt trong lúc màn trập mở (nhoè chuyển động) tuỳ tốc độ."""
    if n is None:
        n, ss = mau(nhanh, trap)
    ts = [(f + trap * ((i + .5) / n - .5)) / FPS for i in range(n)]
    a = M.ban(ss)[0]
    M.gop(lambda c, t: ve(Tam(c, a), t), ts, ss, amp, giay, nen)
    g = giay_nhoe(giay, f, trap) if callable(giay) else giay
    return M.giay(g, bong=M.bong(tang, dam) if len(tang) else None, hat=f if hat is None else hat, **kw)


def khac_dem(M, ve, f, nhanh=12, trap=.55, amp=.40, giay=None, hat=None, n=None, ss=3, **kw):
    """Như in_khung nhưng cho ván đêm."""
    if n is None:
        n, ss = mau(nhanh, trap)
    ts = [(f + trap * ((i + .5) / n - .5)) / FPS for i in range(n)]
    a = M.ban(ss)[0]
    M.gop(lambda c, t: ve(Tam(c, a), t), ts, ss, amp, giay, 0)
    return M.van(giay_nhoe(giay, f, trap, 1.5) if callable(giay) else giay, hat=f if hat is None else hat, **kw)


def toc(q, b):
    """Tốc độ máy quay q(phách) tại b: dịch chuyển lớn nhất của bốn góc màn hình trong một khung."""
    A, B = q(b - .5 / KH), q(b + .5 / KH)
    d = 0.0
    for x, y in ((60, 60), (1860, 60), (60, 1020), (1860, 1020)):
        w = ((x - 960) / A.z + A.x, (y - 540) / A.z + A.y)
        d = max(d, np.hypot((w[0] - B.x) * B.z + 960 - x, (w[1] - B.y) * B.z + 540 - y))
    return float(d)


def toc_roi(t, *ks, lau=.10, phong=.45):
    """Tốc độ mép hình lớn nhất của các bản đang rơi (ks: thời điểm chạm)."""
    d = 0.0
    for k in ks:
        x = 1 + (t - k) / lau
        if -.1 < x <= 1.1:
            d = max(d, 850 * phong * 2.3 * max(x, .15) ** 1.3 / (lau * FPS))
    return d


ph = lambda t: t / BEAT                      # giây -> phách
tg = lambda b: b * BEAT                      # phách -> giây


def giua(b, *ks, e=lambda x: x * x * x * (x * (6 * x - 15) + 10)):
    """Nội suy từng chặng theo phách: (phách bắt đầu, phách tới nơi, giá trị)."""
    v = np.asarray(ks[0][2], float)
    for a, c, x in ks[1:]:
        if b >= c:
            v = np.asarray(x, float)
        elif b > a:
            return v + (np.asarray(x, float) - v) * e(cl((b - a) / (c - a)))
        else:
            break
    return v
