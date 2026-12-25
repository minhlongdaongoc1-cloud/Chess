"""Chuyển động: lò xo, đường cong, khoá theo nhịp."""
import numpy as np

cl = lambda x, a=0.0, b=1.0: np.minimum(np.maximum(x, a), b)
ramp = lambda t, a, b: cl((t - a) / (b - a))
ss = lambda x: x * x * (3 - 2 * x)
sss = lambda x: x * x * x * (x * (6 * x - 15) + 10)
smooth = lambda t, a, b: sss(ramp(t, a, b))
out = lambda x, p=3.0: 1 - (1 - cl(x)) ** p
inn = lambda x, p=3.0: cl(x) ** p


def mix(a, b, k):
    a, b = (np.asarray(x, float) if isinstance(x, (tuple, list)) else x for x in (a, b))
    return a + (b - a) * k


def spr(t, f=3.0, z=.38):
    """Lò xo từ 0 tới 1, bắt đầu tại t = 0, có vọt quá đà."""
    t = np.maximum(np.asarray(t, float), 0)
    w = 2 * np.pi * f
    d = w * np.sqrt(1 - z * z)
    return 1 - np.exp(-z * w * t) * (np.cos(d * t) + z * w / d * np.sin(d * t))


def ring(t, f=4.0, tau=.16):
    """Rung tắt dần sau một cú va (0 trước va)."""
    return np.where(t > 0, np.sin(2 * np.pi * f * np.maximum(t, 0)) * np.exp(-np.maximum(t, 0) / tau), 0.0)


def pulse(t, a=.03, tau=.18):
    t = np.asarray(t, float)
    return np.where(t < 0, 0, np.where(t < a, np.maximum(t, 0) / a, np.exp(-(np.maximum(t, a) - a) / tau)))


def keys(t, *ks, f=3.2, z=.5):
    """Chuỗi trạng thái (thời điểm, giá trị): mỗi lần đổi là một lò xo mới cộng dồn."""
    v = np.asarray(ks[0][1], float)
    for (_, a), (b, c) in zip(ks[:-1], ks[1:]):
        v = v + (np.asarray(c, float) - np.asarray(a, float)) * spr(t - b, f, z)
    return v


def path(t, *ks, e=sss):
    """Nội suy êm qua các mốc (thời điểm, giá trị)."""
    if t <= ks[0][0]:
        return np.asarray(ks[0][1], float)
    for (a, x), (b, y) in zip(ks[:-1], ks[1:]):
        if t < b:
            return mix(np.asarray(x, float), np.asarray(y, float), e((t - a) / (b - a)))
    return np.asarray(ks[-1][1], float)


def spline(t, *ks):
    """Đường cong trơn (Catmull-Rom, có dây cung theo thời gian) qua các mốc; không khựng ở giữa."""
    T, V = [k[0] for k in ks], np.array([np.asarray(k[1], float) for k in ks])
    t = min(max(t, T[0]), T[-1])
    i = min(int(np.searchsorted(T, t, side="right")) - 1, len(T) - 2)
    m = lambda j: 0 * V[0] if j in (0, len(T) - 1) else (V[j + 1] - V[j - 1]) / (T[j + 1] - T[j - 1])
    h = T[i + 1] - T[i]
    x = (t - T[i]) / h
    return (2 * x ** 3 - 3 * x * x + 1) * V[i] + (x ** 3 - 2 * x * x + x) * h * m(i) + (-2 * x ** 3 + 3 * x * x) * V[i + 1] + (x ** 3 - x * x) * h * m(i + 1)


def hop(t, hits, contact=.10):
    """Nhảy giữa các cú chạm đất: (độ cao 0..1, ép giãn, đang chạm đất 0..1). hits: danh sách (lúc chạm, độ cao cú nảy kế tiếp)."""
    if t < hits[0][0]:
        return 0.0, 0.0, 0.0
    i = max(k for k, h in enumerate(hits) if t >= h[0])
    a, h = hits[i]
    if i + 1 >= len(hits):
        return 0.0, -.22 * float(ring(t - a + .02, 3.4, .17)), 1.0
    b = hits[i + 1][0]
    if t < a + contact:
        x = (t - a) / contact
        return 0.0, -.26 * np.sin(np.pi * x) * min(1, .5 + h), 1.0
    x = (t - a - contact) / (b - a - contact)
    v = 1 - 2 * x
    return 4 * h * x * (1 - x), .20 * v * v * min(1, h * 1.2), 0.0
