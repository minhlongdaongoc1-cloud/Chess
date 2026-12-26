"""Chuyển động: lò xo và đường cong êm, tính bằng giây."""
import numpy as np

cl = lambda x, a=0.0, b=1.0: np.minimum(np.maximum(x, a), b)
ramp = lambda t, a, b: cl((t - a) / (b - a))
ss = lambda x: x * x * (3 - 2 * x)
sss = lambda x: x * x * x * (x * (6 * x - 15) + 10)
muot = lambda t, a, b: sss(ramp(t, a, b))
ra = lambda x, p=3.0: 1 - (1 - cl(x)) ** p
vao = lambda x, p=3.0: cl(x) ** p
tron = lambda a, b, k: np.asarray(a, float) + (np.asarray(b, float) - np.asarray(a, float)) * k


def lx(t, f=3.0, z=.42):
    """Lò xo từ 0 tới 1 bắt đầu lúc t = 0, có vọt quá đà."""
    t = np.maximum(np.asarray(t, float), 0)
    w = 2 * np.pi * f
    d = w * np.sqrt(1 - z * z)
    return 1 - np.exp(-z * w * t) * (np.cos(d * t) + z * w / d * np.sin(d * t))


def rung(t, f=5.0, tau=.12):
    """Rung tắt dần sau một cú đập (0 trước cú đập)."""
    return np.where(t > 0, np.sin(2 * np.pi * f * np.maximum(t, 0)) * np.exp(-np.maximum(t, 0) / tau), 0.0)


def nay(t, a=.02, tau=.16):
    """Xung: vọt lên trong a giây rồi tắt."""
    t = np.asarray(t, float)
    return np.where(t < 0, 0, np.where(t < a, np.maximum(t, 0) / a, np.exp(-(np.maximum(t, a) - a) / tau)))


def noi(t, *ks, e=sss):
    """Nội suy êm qua các mốc (thời điểm, giá trị)."""
    if t <= ks[0][0]:
        return np.asarray(ks[0][1], float)
    for (a, x), (b, y) in zip(ks[:-1], ks[1:]):
        if t < b:
            return tron(x, y, e((t - a) / (b - a)))
    return np.asarray(ks[-1][1], float)


def cong(t, *ks):
    """Đường cong trơn (Catmull-Rom theo thời gian) qua các mốc, không khựng ở giữa."""
    T, V = [k[0] for k in ks], np.array([np.asarray(k[1], float) for k in ks])
    t = min(max(t, T[0]), T[-1])
    i = min(int(np.searchsorted(T, t, side="right")) - 1, len(T) - 2)
    m = lambda j: 0 * V[0] if j in (0, len(T) - 1) else (V[j + 1] - V[j - 1]) / (T[j + 1] - T[j - 1])
    h = T[i + 1] - T[i]
    x = (t - T[i]) / h
    return (2 * x ** 3 - 3 * x * x + 1) * V[i] + (x ** 3 - 2 * x * x + x) * h * m(i) + (-2 * x ** 3 + 3 * x * x) * V[i + 1] + (x ** 3 - x * x) * h * m(i + 1)
