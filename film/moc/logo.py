"""Logo và các vân dán: mắt, vương miện, túi. Logo lấy từ ảnh logo/*.png của hãng."""
import functools
import os

import cv2
import numpy as np

from long import lin

HERE = os.path.dirname(os.path.abspath(__file__))
NGUON = os.environ.get("LOGO_DIR") or os.path.join(HERE, "logo")


def _px(rgba):
    """Ảnh RGBA 8 bit (BGRA của cv2) -> RGBA tuyến tính nhân sẵn alpha."""
    g = rgba.astype(np.float32) / 255
    a = g[..., 3:]
    return np.concatenate([lin(g[..., 2::-1]) * a, a], 2).astype(np.float32)


@functools.lru_cache(None)
def emblem(up=6):
    """Hình cây trong mặt trời, phóng to và làm nét lại từ ảnh bìa của hãng: (mặt nạ cả biểu tượng, mặt nạ cây)."""
    g = cv2.imread(os.path.join(NGUON, "bieu_tuong.png")).astype(np.float32) / 255
    g = cv2.GaussianBlur(cv2.resize(g, None, fx=up, fy=up, interpolation=cv2.INTER_CUBIC), (0, 0), up * .38).clip(0, 1)
    b, r = g[..., 0], g[..., 2]                                             # viền trắng có lam ~1; cây có đỏ ~0
    _, lb = cv2.connectedComponents((b < .60).astype(np.uint8))
    h, w = b.shape
    in_ = lb == lb[int(h * .55), w // 2]                                    # phần nằm trong viền trắng, tách khỏi nền vàng
    in_ = cv2.dilate(in_.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
    cut = lambda x, m, k: ((m - x) * k + .5).clip(0, 1)
    full, tree = cut(b, .60, 6.0) * in_, cut(r, .46, 6.0) * in_
    full = np.maximum(full, tree)
    ys, xs = np.where(full > .5)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    return full[y0:y1, x0:x1], tree[y0:y1, x0:x1]


@functools.lru_cache(None)
def wordmark():
    """Mặt nạ chữ Nature's Way (không kèm dấu đăng ký)."""
    g = cv2.imread(os.path.join(NGUON, "chu.png"), cv2.IMREAD_UNCHANGED)
    return g[..., 3].astype(np.float32) / 255


@functools.lru_cache(None)
def khoa(w=2156):
    """(ảnh chữ kèm biểu tượng, chỉ biểu tượng), RGBA tuyến tính nhân sẵn alpha; bề rộng = cả dòng chữ kể cả dấu ®."""
    full, tree = emblem()
    wm = wordmark()
    wm = cv2.resize(wm, (w, int(wm.shape[0] * w / wm.shape[1])), interpolation=cv2.INTER_AREA)
    ew = int(w * 860 / 1250)                                                # tỉ lệ đo trên ảnh bìa của hãng
    H, W = int(full.shape[0] * ew / full.shape[1]), ew
    full, tree = (cv2.resize(m, (W, H), interpolation=cv2.INTER_AREA) for m in (full, tree))
    y = np.linspace(0, 1, H)[:, None, None]
    sun = lin("#FFE800") * (1 - np.clip((y - .78) / .22, 0, 1)) + lin("#F7941D") * np.clip((y - .78) / .22, 0, 1)
    col = np.broadcast_to(sun, (H, W, 3)) * (1 - tree[..., None]) + (lin("#0B6B4B") * (1 - y) + lin("#050A08") * y) * tree[..., None]
    em = np.concatenate([col * full[..., None], full[..., None]], 2).astype(np.float32)
    x0, dy = int(w * (260 - 78) / 1250), int(w * (385 - 372) / 1250)          # mép trái biểu tượng, khe giữa biểu tượng và chữ
    a = np.zeros((H + dy + wm.shape[0], w, 4), np.float32)
    a[:H, x0:x0 + W] = em
    t = np.concatenate([lin("#111111") * wm[..., None], wm[..., None]], 2)
    a[H + dy:] = a[H + dy:] * (1 - t[..., 3:]) + t
    return a, em


@functools.lru_cache(None)
def logo_rgba(w=700):
    a = khoa()[0]
    return cv2.resize(a, (w, int(a.shape[0] * w / a.shape[1])), interpolation=cv2.INTER_AREA)


@functools.lru_cache(None)
def tex_eye(n=512):
    u, v = np.meshgrid((np.arange(n) + .5) / n * 2.4 - 1.2, 1.2 - (np.arange(n) + .5) / n * 2.4)
    s = lambda r, x, y: np.clip((r - np.hypot(u - x, v - y)) * n / 2.4 + .5, 0, 1)[..., None]
    pu, hi = s(.56, 0, 0), s(.165, .07, .05)
    c = lin("#0E0D10") * pu * (1 - hi) + np.array([1.6, 1.6, 1.6]) * hi
    return np.concatenate([c, pu], 2).astype(np.float32)


@functools.lru_cache(None)
def tex_pouch(w=360, h=520):
    t = np.zeros((h, w, 4), np.float32)
    g = logo_rgba(290)
    y = h // 2 - g.shape[0] // 2 + 20
    t[y:y + g.shape[0], 35:325] = g
    return t


@functools.lru_cache(None)
def tex_crown(w=2800, h=400):
    """Vân quấn quanh vương miện: lòng trắng trong mỗi chóp, chóp trước có hình cây."""
    t = np.zeros((h, w, 4), np.float32)
    x = (np.arange(w) + .5) / w * 2 * np.pi
    k = np.abs(((x - np.pi) * 7 / (2 * np.pi) + .5) % 1 - .5) * 2
    fr = np.exp(-(((x - np.pi)) / .40) ** 2)
    top = .11 + (.17 + .10 * fr) * (1 - k)
    y = (1 - (np.arange(h) + .5) / h)[:, None] * .40
    a = np.clip((top[None] - .062 - y) * 160 + .5, 0, 1) * np.clip((.70 - k[None]) * 40, 0, 1) * np.clip((y - .035) * 160, 0, 1)
    t[..., :3], t[..., 3] = lin("#F5F2E6") * a[..., None], a
    g = khoa()[1]
    g = cv2.resize(g, (190, int(g.shape[0] * 190 / g.shape[1] * .95)), interpolation=cv2.INTER_AREA)
    y0, x0 = 245, w // 2 - 95
    s = t[y0:y0 + g.shape[0], x0:x0 + 190]
    s[:] = s * (1 - g[..., 3:]) + g
    return t
