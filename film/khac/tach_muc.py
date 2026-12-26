"""Tách bản quét tranh Đông Hồ (phạm vi công cộng) thành các bản màu dạng véc-tơ: son, lam, điệp trắng, hoè, than.
Mỗi bản là danh sách đường bao mịn, tô kiểu chẵn-lẻ, để in lại ở mọi cỡ và bẻ khớp được.
  python tach_muc.py <ảnh quét> <tệp .npz ra> [--vang]"""
import sys

import cv2
import numpy as np
from skimage.measure import find_contours

Z = 3  # phóng khi dò đường bao


def sg(x):
    return 1 / (1 + np.exp(-np.clip(x, -40, 40)))


def lop(im, vang=False):
    """Trả về độ phủ 0..1 của từng bản màu ở cỡ phóng Z."""
    h, w = im.shape[:2]
    b = cv2.resize(im, (w * Z, h * Z), interpolation=cv2.INTER_CUBIC)
    b = cv2.bilateralFilter(b, 9, 34, 4.0)
    lab = cv2.cvtColor(b.astype(np.float32) / 255, cv2.COLOR_BGR2Lab)
    L, A, B = cv2.split(lab)
    ng = 38 - 11 * sg((-3.5 - A) / 1.0)  # chỗ ngả xanh thì đen phải tối hơn mới tính là nét
    K = sg((ng - L) / 3.0) * sg((26 - A) / 4.0)
    R = sg((A - 21) / 3.0) * (1 - K)
    G = sg((-4.6 - A) / 1.0) * sg((L - 25) / 3.0) * sg((70 - L) / 3.0) * (1 - K)
    W = sg((6.5 - B) / 1.3) * sg((L - 74) / 3.0)
    Y = sg((B - 38) / 3.0) * sg((L - 45) / 3.0) * sg((22 - A) / 3.0) if vang else np.zeros_like(K)
    return dict(den=K, do=R, xanh=G, trang=W, vang=Y)


def lan_duoi_den(l, xa=5.0):
    """Màu lan xuống dưới nét đen (nét in sau cùng nên đè lên): mỗi điểm đen nhận màu gần nhất."""
    K = l["den"] > .5
    ten = [k for k in ("do", "xanh", "trang", "vang")]
    S = np.stack([l[k] for k in ten] + [np.full(K.shape, .5, np.float32)], 0)
    lab = S.argmax(0).astype(np.uint8)
    lab[K] = 255
    src = (lab == 255).astype(np.uint8)
    d, idx = cv2.distanceTransformWithLabels(src, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
    ys, xs = np.nonzero(src == 0)
    bang = np.zeros(idx.max() + 1, np.uint8)
    bang[idx[ys, xs]] = lab[ys, xs]
    gan = bang[idx]
    r = {}
    for i, k in enumerate(ten):
        m = l[k].copy()
        m[K & (gan == i) & (d < xa * Z)] = 1
        r[k] = m
    r["den"] = l["den"]
    return r


def bao(m, min_dt, mo=1.5, eps=.10):
    """Đường bao mịn (toạ độ ảnh gốc) của mặt nạ mềm; bỏ đốm nhỏ hơn min_dt điểm ảnh."""
    m = cv2.GaussianBlur(m.astype(np.float32), (0, 0), mo)
    m = cv2.copyMakeBorder(m, 2, 2, 2, 2, cv2.BORDER_CONSTANT, value=0)
    r = []
    for c in find_contours(m, .5):
        p = (c[:, ::-1] - 2 + .5) / Z
        if len(p) < 8:
            continue
        a = .5 * np.sum(p[:-1, 0] * p[1:, 1] - p[1:, 0] * p[:-1, 1])
        if abs(a) < min_dt:
            continue
        q = cv2.approxPolyDP(p[:-1].astype(np.float32)[:, None], eps, True)[:, 0]
        if len(q) >= 3:
            r.append(q)
    return r


MIN = dict(den=5, do=14, xanh=10, trang=8, vang=10)


def tach(im, vang=False):
    l = lan_duoi_den(lop(im, vang))
    return l


if __name__ == "__main__":
    a = sys.argv
    im = cv2.imread(a[1])
    l = tach(im, "--vang" in a)
    np.savez_compressed(a[2], **{k: (np.clip(v, 0, 1) * 255).astype(np.uint8) for k, v in l.items()})
    print({k: v.shape for k, v in l.items()})
