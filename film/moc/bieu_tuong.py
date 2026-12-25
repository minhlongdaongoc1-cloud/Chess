"""Logo bằng lông: mặt trời, cái cây và từng chữ cái, lấy đúng hình và tỉ lệ từ logo của hãng."""
import functools

import cv2
import numpy as np
from scipy.spatial import cKDTree

import hinh as H
from dong import cl, mix, ss
from logo import khoa
from long import F32, Fur, Mesh, grid, lin, unit
from poddy_khoi import orient

LW, WPX = 6.6, 2156                                                      # bề rộng dòng chữ (kể cả dấu ®) trong thế giới và trên ảnh
U = LW / WPX
CHAN = 1.0                                                              # độ cao của chân chữ


@functools.lru_cache(None)
def mat_na():
    """Mặt nạ từng phần trên cùng một lưới ảnh: cây, chữ (theo nhãn), mặt trời; và gốc toạ độ."""
    a, em = khoa(WPX)
    hE, wE = em.shape[:2]
    x0 = int(WPX * (260 - 78) / 1250)
    al = a[..., 3]
    chu = al.copy()
    chu[:hE] = 0
    n, lb, st, ct = cv2.connectedComponentsWithStats((chu > .5).astype(np.uint8), connectivity=8)
    ds = [(st[i][0], i) for i in range(1, n) if st[i][4] > 60]
    ds.sort()
    base = int(np.median([st[i][1] + st[i][3] for _, i in ds[:6]]))        # chân chữ N, a, t, u, r, e
    # trong biểu tượng: cây tối, mặt trời vàng
    g = a[:hE, :, 0] / np.maximum(al[:hE], 1e-3)
    cay = np.zeros(al.shape, np.uint8)
    cay[:hE] = ((al[:hE] > .5) & (g < .45))
    # mặt trời là giao của hai hình tròn; đo trên ảnh rộng 1400
    k = WPX / 1400
    y, x = np.mgrid[0:al.shape[0], 0:WPX].astype(np.float32) / k
    troi = ((np.hypot(x - 690, y - 445) < 442.5) & (np.hypot(x - 690, y - (342 - 1959)) < 1958)).astype(np.uint8)
    cot = np.where(cay[hE - 12:hE - 4].any(0))[0]
    goc = (cot.min() + cot.max()) / 2                                      # giữa gốc cây
    return dict(cay=cay, chu=lb, ds=ds, st=st, troi=troi, base=base, goc=goc, hE=hE)


def xy(px, py):
    """Điểm ảnh trên logo -> toạ độ thế giới; gốc cây ở x = 0."""
    m = mat_na()
    return (np.asarray(px, float) - m["goc"]) * U, CHAN + (m["base"] - np.asarray(py, float)) * U


def _phong(mask, D, Hh):
    """Bề mặt phồng từ mặt nạ: độ cao và độ dốc theo x, y (thế giới)."""
    d = cv2.distanceTransform(mask, cv2.DIST_L2, 5) * U
    k = cl(d / D)
    h = Hh * np.sqrt(np.maximum(1 - (1 - k) ** 2, 0))
    h = cv2.GaussianBlur(h.astype(np.float32), (0, 0), max(1.0, .10 * D / U))
    gx, gy = cv2.Sobel(h, cv2.CV_32F, 1, 0, scale=1 / (8 * U)), -cv2.Sobel(h, cv2.CV_32F, 0, 1, scale=1 / (8 * U))
    return h, gx, gy


def rai(mask, n, D, Hh, seed):
    """n điểm rải trong mặt nạ, trên mặt phồng; pháp tuyến."""
    r = np.random.default_rng(seed)
    h, gx, gy = _phong(mask, D, Hh)
    ys, xs = np.where(mask > 0)
    i = r.integers(0, len(ys), n)
    px, py = xs[i] + r.uniform(0, 1, n), ys[i] + r.uniform(0, 1, n)
    x, y = xy(px, py)
    N = unit(np.stack([-gx[ys[i], xs[i]], -gy[ys[i], xs[i]], np.full(n, .8)], 1))
    return np.stack([x, y, h[ys[i], xs[i]]], 1), N, xs[i], ys[i], len(ys) * U * U


def luoi(mask, D, Hh, b=4, bot=.012):
    """Lưới lót phía dưới lông."""
    h, _, _ = _phong(mask, D, Hh)
    ys, xs = np.arange(0, mask.shape[0], b), np.arange(0, mask.shape[1], b)
    gx, gy = np.meshgrid(xs, ys, indexing="ij")
    m = mask[gy, gx] > 0
    I = grid(len(xs), len(ys))
    I = I[m.ravel()[I].all(1)]
    u, k = np.unique(I, return_inverse=True)
    x, y = xy(gx.ravel()[u], gy.ravel()[u])
    P = np.stack([x, y, h[gy, gx].ravel()[u] - bot], 1)
    I = k.reshape(-1, 3)
    return P, orient(P, I, np.tile([[0, 0, 1.0]], (len(P), 1))), gx.ravel()[u], gy.ravel()[u]


# ------------------------------------------------------------ cái cây
@functools.lru_cache(None)
def cay(n=150000):
    """Bộ sợi của cây kèm: khoảng cách đi dọc cành tính từ gốc (0..1), điểm giữa cành để cành to dần lên."""
    from skimage.graph import MCP_Geometric
    from skimage.morphology import skeletonize
    m = mat_na()
    k = m["cay"][:m["hE"]]
    s = cv2.resize(k, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA)
    c = np.where(cv2.dilate(s, np.ones((3, 3), np.uint8)) > 0, 1.0, 9.0)
    g = MCP_Geometric(c)
    y0 = s.shape[0] - 3
    d, _ = g.find_costs([(y0, int(m["goc"] / 2))])
    d = d.astype(np.float32)
    mx = float(np.quantile(d[s > 0], .999))
    d = cv2.GaussianBlur(np.minimum(d / mx, 1.4), (0, 0), 1.5)
    sk = np.argwhere(skeletonize(s > 0))
    P, N, px, py, ar = rai(k, n, .10, .070, 41)
    e = d[np.minimum(py // 2, d.shape[0] - 1), np.minimum(px // 2, d.shape[1] - 1)]
    gx, gy = cv2.Sobel(d, cv2.CV_32F, 1, 0), -cv2.Sobel(d, cv2.CV_32F, 0, 1)
    T = np.stack([gx[py // 2, px // 2], gy[py // 2, px // 2], np.zeros(n)], 1)
    j = cKDTree(sk).query(np.stack([py / 2, px / 2], 1), workers=-1)[1]
    x, y = xy(sk[j][:, 1] * 2, sk[j][:, 0] * 2)
    Yt = cl((P[:, 1] - P[:, 1].min()) / np.ptp(P[:, 1]))[:, None]
    c0, c1 = mix(lin("#04100C"), lin("#06573C"), Yt), mix(lin("#0E3A2C"), lin("#1FA06A"), Yt)
    t = H.Tam(P, N, unit(T + 1e-9) + N * .05, .019, c0, c1, wid=.0046, seed=41, area=ar, lift=.95, rough=.20, var=.22, clump=.006, sort=False)
    t.e, t.giua = e, np.stack([x, y, np.zeros(n)], 1)
    Q, I, qx, qy = luoi(k, .10, .075, 3)
    qe = d[np.minimum(qy // 2, d.shape[0] - 1), np.minimum(qx // 2, d.shape[1] - 1)]
    j = cKDTree(sk).query(np.stack([qy / 2, qx / 2], 1), workers=-1)[1]
    gm = np.stack([*xy(sk[j][:, 1] * 2, sk[j][:, 0] * 2), np.zeros(len(Q))], 1)
    Yq = cl((Q[:, 1] - P[:, 1].min()) / np.ptp(P[:, 1]))[:, None]
    return t, (Q, I, qe, gm, mix(lin("#050C0A"), lin("#0B5C40"), Yq))


# ------------------------------------------------------------ mặt trời
@functools.lru_cache(None)
def nang(n=190000):
    m = mat_na()
    P, N, px, py, ar = rai(m["troi"], n, .62, .22, 42)
    P[:, 2] -= .30
    y0, y1 = P[:, 1].min(), P[:, 1].max()
    c = np.array([0, y0 + .15, P[:, 2].mean()])
    T = unit((P - c) * [1, 1.2, 0] + [0, .10, 0])
    v = cl((P[:, 1] - y0) / (y1 - y0))[:, None]
    k = 1 - ss(cl((v - .02) / .26))
    c0, c1 = mix(lin("#F0B400"), lin("#D96A08"), k), mix(lin("#FFE414"), lin("#FFA234"), k)
    t = H.Tam(P, N, T, .135, c0, c1, wid=.0062, seed=42, area=ar, lift=.55, rough=.26, var=.16, clump=.03, sort=False)
    Q, I, _, _ = luoi(m["troi"], .62, .22, 12)
    Q[:, 2] -= .30
    vq = cl((Q[:, 1] - y0) / (y1 - y0))[:, None]
    kq = 1 - ss(cl((vq - .02) / .26))
    return t, (Q, I, mix(lin("#F2BE00"), lin("#E07A10"), kq)), (y0, y1)


# ------------------------------------------------------------ chữ
@functools.lru_cache(None)
def chu():
    """[(bộ sợi, lưới lót, điểm chân)] cho N a t u r e s W a y (dấu ® đi cùng chữ y) và (tâm, cao) của dấu phẩy."""
    m = mat_na()
    st, ds, lb = m["st"], m["ds"], m["chu"]
    cao = st[ds[0][1]][3]
    phay = [i for _, i in ds if st[i][3] < cao * .45 and st[i][1] < m["base"] - cao * .55][0]
    yy = max((i for _, i in ds), key=lambda i: st[i][1] + st[i][3])         # chữ y có đuôi xuống thấp nhất
    nhom = {}
    for x, i in ds:
        if i != phay:
            nhom.setdefault(yy if x > st[yy][0] else i, []).append(i)
    r = []
    for q, (i, g) in enumerate(sorted(nhom.items(), key=lambda a: st[a[0]][0])):
        k = np.isin(lb, g).astype(np.uint8)
        n = int(k.sum() * U * U * 62000)
        P, N, *_, ar = rai(k, n, .070, .062, 50 + q)
        T = N * [1, 1, 0] + np.array([0, -.25, 0])
        t = H.Tam(P, N, T, .019, lin("#060607"), lin("#1C1B1F"), wid=.0046, seed=50 + q, area=ar, lift=.95, rough=.22, var=.2, clump=.006)
        x = xy(st[i][0] + st[i][2] / 2, m["base"])
        r.append((t, luoi(k, .070, .062, 3)[:2], np.array([float(x[0]), CHAN, 0.0])))
    a = st[phay]
    cx, cy = xy(a[0] + a[2] / 2, a[1] + a[3] / 2)
    return r, (np.array([float(cx), float(cy), .05]), a[3] * U, a[2] * U)
