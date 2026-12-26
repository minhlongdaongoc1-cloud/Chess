"""Phách 39–59: 1945 trên giấy hồng điều, 1956 trên giấy điệp. Chồng chữ co giãn theo trống, cóc nhảy trên chữ, chui vào mực đen."""
import functools

import cv2
import numpy as np

import coc
import do_vat as D
import vien_khac as V
from chung import Quay, in_khung, in_xuong, lac, tg, toc, toc_roi
from dong import cl, lx, nay, ra, ramp, sss
from may_in import CHAM, DA, DIEP, GIAY, HOE, LUC, SON, THAN
from nhip import BEAT, FPS, KH
from ve import chu_khoi, mt

X0, X1 = 104.0, 1712.0
Y0, Y1 = 92.0, 984.0


@functools.lru_cache(None)
def don(w, seed=0):
    """Dòng chữ trong khối đơn vị: x 0..1, y 0 (đỉnh chữ hoa) .. 1 (chân)."""
    return chu_khoi(w, 0, 0, 1, 1, gian=.006, seed=seed)


# trọng số bốn dòng (ĐẠI HỌC, dòng 2, dòng 3, năm) theo phách
TS = [(39, (0, 0, 0, 1)), (40, (1, 0, 0, 1.15)), (42, (1, 1, 0, .62)), (44, (1, 1, 1, 0)), (45, (1.9, .6, .6, 0)), (46, (.6, 1.9, .6, 0)), (47, (.6, .6, 1.9, 0)), (48, (1.9, .6, .6, 0)),
      (48.5, (.6, 1.9, .6, 0)), (49, (1, 1, 1, 0)), (50, (1, 1.0, 1, 0)), (51, (1, 1, .72, .45)), (52, (1, 1, 1, 0)), (53, (.80, 1.1, 1.1, 0)), (54, (1.1, .80, 1.1, 0)), (55, (1.1, 1.1, .80, 0)),
      (56, (1.1, .84, 1.06, 0)), (57, (.80, 1.1, 1.1, 0)), (58, (1.1, 1.1, .80, 0))]


def trong(b):
    v = np.array(TS[0][1], float)
    for (_, a), (k, c) in zip(TS[:-1], TS[1:]):
        x = (b - k) * BEAT
        if x > 0:
            v = v + (np.array(c, float) - np.array(a, float)) * float(lx(x, 3.6, .40))
    return np.maximum(v, 0)


def dong(b):
    """[(đỉnh, chân)] của bốn dòng."""
    w = trong(b)
    w = w / max(w.sum(), .2)
    tren, duoi = .30, .17                                  # chỗ cho dấu trên và dấu nặng, theo chiều cao chữ
    co = [min(1.0, 4 * sum(w[:i])) for i in range(4)]      # có dòng nào phía trên không
    can = sum(w) + sum(tren * k * c for k, c in zip(w, co)) + sum(duoi * w[:-1]) + .02 * 3
    ty = Y0 + 150 * float(lx((b - 53) * BEAT, 3.0, .5))    # cóc đầu tiên đáp xuống nén cả chồng chữ
    u = (Y1 - ty) / can
    y, r = ty, []
    for i, k in enumerate(w):
        if i:
            y += (tren * k * co[i] + .02 * min(1, 8 * k)) * u
        r.append((y, y + k * u))
        y += (k + duoi * k) * u
    return r


def song(x, y, b, goc, bien=.10):
    """Mặt trống rung: sóng đứng chạy từ chỗ gõ ra hai bên. Trả về hệ số cao của chữ tại x."""
    k = np.floor(b)
    t = (b - k) * BEAT
    d = np.abs(x - goc)
    s = t - d / 5200
    return 1 + bien * np.where(s > 0, np.exp(-s / .085) * np.sin(2 * np.pi * 7.0 * np.maximum(s, 0)), 0)


def ve_dong(T, w, y0, y1, k, b, cao=0, tuoi=0, goc=900, bien=.10, x0=X0, x1=X1, seed=0):
    if y1 - y0 < 5:
        return
    ds = []
    for d in don(w, seed):
        x = x0 + d[:, 0] * (x1 - x0)
        ds.append(np.stack([x, y1 + (d[:, 1] - 1) * (y1 - y0) * song(x, 0, b, goc, bien)], 1).astype(np.float32))
    T.da(ds, k, cao, tuoi)


GOC = {45: 300, 46: 900, 47: 1500, 48: 400, 49: 1300}


def ve_do(T, t, chi_1=False, nen=True):
    """Tờ hồng điều 1945."""
    b = t / BEAT
    L = dong(b)
    g = GOC.get(int(b), 900)
    if nen:
        q = .55 * ra(ramp(b, 39, 50), 1.4)
        nh = float(nay((b % 1) * BEAT, .03, .12))
        D.tia_nang(T, 960, 560, 1500, 15, q, DA, 0, .46 + .10 * nh)
    for i, (w, k0, mau) in enumerate((("ĐẠI HỌC", 40, DIEP), ("QUỐC GIA", 42, HOE), ("VIỆT NAM", 44, DIEP))):
        r = in_xuong(t, tg(k0), .11, phong=.6)
        if not r:
            continue
        if r[1] > 0:                                                        # đang rơi: nhắm vào chỗ sắp chiếm
            y0, y1 = dong(k0 + .9)[i]
            cx, cy = (X0 + X1) / 2, (y0 + y1) / 2
            with T.dat(mt(cx, cy, r[0], tx=cx, ty=cy)):
                ve_dong(T, w, y0, y1, mau, 0, int(r[1]), 0, bien=0, seed=i)
        else:
            ve_dong(T, w, *L[i], mau, b, 0, r[2], g, seed=i)
    r = in_xuong(t, tg(39), .10, phong=.8)
    if r and b < 46:
        cx, cy = (X0 + X1) / 2, 540
        with T.dat(mt(cx, cy, r[0], tx=cx, ty=cy)):
            ve_dong(T, "1945", *L[3], HOE, b, int(r[1]), r[2], g, seed=9)


MON = [(53, "TOÁN", "doc", 0, .15, .64, SON, 1), (54, "LÝ", "gio", 1, .90, .66, CHAM, -1), (55, "HOÁ", "tra", 2, .10, .68, LUC, 1), (56, "SINH", "con1", 0, .60, 1.15, HOE, 1),
       (57, "VĂN", "sach", 1, .40, .70, DA, 1), (58, "SỬ", "ngoi", 2, .63, .72, SON, -1)]
# lệch của ván chữ so với chân cóc
VAN = {"doc": (258, -66), "gio": (-225, -120), "tra": (225, -150), "con1": (240, -76), "sach": (300, -96), "ngoi": (-262, -110)}


def ve_diep(T, t, chi_1=False):
    """Tờ giấy điệp 1956."""
    b = t / BEAT
    L = dong(b)
    ve_dong(T, "ĐẠI HỌC", *L[0], THAN, b, goc=GOC.get(int(b), 900), seed=0)
    if chi_1:
        return
    for i, (w, k0, mau, i_) in enumerate((("TỔNG HỢP", 50, THAN, 1), ("HÀ NỘI", 52, THAN, 2), ("1956", 51, SON, 3))):
        r = in_xuong(t, tg(k0), .11, phong=.6)
        if not r:
            continue
        if r[1] > 0:
            y0, y1 = dong(k0 + .9)[i_]
            cx, cy = (X0 + X1) / 2, (y0 + y1) / 2
            with T.dat(mt(cx, cy, r[0], tx=cx, ty=cy)):
                ve_dong(T, w, y0, y1, mau, 0, int(r[1]), 0, bien=0, seed=i_)
        else:
            ve_dong(T, w, *L[i_], mau, b, 0, r[2], seed=i_)
    for k, w, ten, hang, u, s, mau, phia in MON:
        x = b - k
        if x < -.62:
            continue
        p, cao, nh = coc.buoc_nhay(b, k, 210)
        xx = X0 + u * (X1 - X0)
        y = L[hang][0] + 6 - cao
        if x > 1:                                                          # nhún theo phách sau khi đậu
            nh = coc.nhip_nhun(t, .07)
        xx -= phia * 260 * (1 - p)
        lat = (ten in ("con1", "con2", "doc", "ngoi", "sach", "thay")) != (phia > 0)
        with coc.dat_coc(T, ten, xx, y, s, lat, -12 * phia * (1 - p)):
            coc.roi(ten).ve(T, [coc.nhun(coc.CHAN[ten][1], nh, coc.CHAN[ten][0])] if nh else None, doi={k: GIAY for k in ("trang", "vang", "do", "xanh", "den")}, vien=(GIAY, 8 / s), lop=("den", "do", "trang"))
            coc.ve_coc(T, ten, t, .9 * float(nay((b - k) * BEAT, .04, .20)) if x < 1.5 else 0, nh, tuoi=int(200 * np.exp(-max(0, x) / .8)))
        r = in_xuong(t, tg(k), .09, phong=.8)
        if r:
            dx, dy = VAN[ten]
            with T.dat(mt(xx + dx, L[hang][0] + dy + 34, r[0], (3 if phia > 0 else -3) * (1 if hang != 1 else -1))):
                W = {"TOÁN": 330, "SINH": 310, "VĂN": 270, "HOÁ": 270, "LÝ": 210, "SỬ": 220}[w]
                T.da([D.khoi_go(W + 14, 164, k, 5)], GIAY, int(r[1] * .7))
                D.bien(T, w, W, 150, mau, seed=k, cao=int(r[1] * .7), tuoi=r[2], le=.08)


def cuon(A, B, x, R, k):
    """Cuốn tờ A (bên trái mép cuộn) để lộ tờ B: trụ giấy bán kính R ở x (điểm ảnh ra)."""
    H, W = A.shape[:2]
    X = np.arange(W)[None] + .5
    m = (X < x).astype(np.float32)
    o = B.astype(np.float32)
    bong = np.clip(1 - .55 * np.exp(-np.maximum(X - x - R * .8, 0) / (R * .55)) * (X > x), 0, 1)
    o = o * bong[..., None]
    u = (X - x) / R
    tru = np.abs(u) < 1
    z = np.sqrt(np.clip(1 - u * u, 0, 1))
    sang = np.clip(.30 + .78 * (-.55 * u + .72 * z), .12, 1.25) + .22 * np.exp(-((u + .52) / .13) ** 2)
    r = np.random.default_rng(3)
    vet = cv2.GaussianBlur(r.normal(0, 1, (H, W)).astype(np.float32), (0, 0), sigmaX=1.0, sigmaY=40 * k)
    mau = np.array([204, 104, 82], np.float32) * (1 + .22 * vet / max(vet.std(), 1e-6) * .16)[..., None]
    o = np.where(m[..., None] > 0, A.astype(np.float32) * (1 - .35 * np.exp(-np.maximum(x - X - R * .9, 0) / (R * .8)))[..., None], o)
    o = np.where(tru[..., None], mau * sang[..., None], o)
    return np.clip(o + .5, 0, 255).astype(np.uint8)


def khung(M, f):
    import skia
    b, t = f / KH, f / FPS
    s = lac(t, (tg(39), 24, 90), (tg(40), 11), (tg(42), 11), (tg(44), 13), *[(tg(k), 6) for k in (45, 46, 47, 48, 48.5, 49)], (tg(50), 12), (tg(51), 6), (tg(52), 11), *[(tg(k), 5) for k in range(53, 59)])
    P = float(ramp(b, 58.36, 59.0))
    y0, y1 = dong(58.9)[2]
    # tâm lao: thân chữ N của NỘI
    d = np.concatenate(don("HÀ NỘI", 2)[4:5]) if len(don("HÀ NỘI", 2)) > 4 else np.zeros((1, 2))
    tx, ty = tam_den()
    q = lambda b: (lambda p: Quay(960 + (tx - 960) * float(sss(cl(p * 1.35))), 540 + (ty - 540) * float(sss(cl(p * 1.35))), float(np.exp(np.log(34) * p ** 2.2)), 14 * p ** 2))(float(ramp(b, 58.36, 59.0)))
    roi = [tg(k) for k in (39, 40, 42, 44, 50, 51, 52)]
    nhanh = max(16, toc_roi(t, *roi, lau=.11, phong=.6), toc(q, b) if P > 0 else 0)
    h = [x[1] for x in [in_xuong(t, k, .11) for k in roi] + [in_xuong(t, tg(k), .09) for k in range(53, 59)] if x and x[1] > 2]
    kw = dict(tang=h[:1], bx=(b % 1) * 1.7 - .3, bw=320, giay=skia.Matrix.Translate(-s[0], -s[1]))

    def do(T, t):
        with T.dat(mt(*s)):
            ve_do(T, t)
            V.vien(T, t / BEAT, THAN, GIAY)

    def diep(T, t):
        bb = t / BEAT
        with T.dat(mt(*s)):
            with T.dat(q(bb).m()):
                ve_diep(T, t, bb < 49.8)
            V.vien(T, bb, le=bb < 58.72)
    A = B = None
    if b < 50:
        A = in_khung(M, do, f, nhanh, mau="#B3281B", muc={DA: "#A02015", HOE: "#F2B52E"}, van=.10, **kw)
    if b > 49.12:
        B = in_khung(M, diep, f, nhanh, trap=.65 if P > 0 else .55, **kw)
    if B is None:
        return A
    if A is None:
        return B
    p = float(ramp(b, 49.14, 50.0))
    p = p * p * (3 - 2 * p) * .5 + .5 * p ** 1.6
    k = M.k
    R = 84 * k
    return cuon(A, B, (1920 * k + R * 1.3) * (1 - p) - R * 1.4 * p, R, k)


@functools.lru_cache(None)
def tam_den():
    """Điểm nằm sâu trong mực của dòng HÀ NỘI (thân chữ dày nhất gần bên phải giữa)."""
    y0, y1 = dong(58.95)[2]
    a = np.zeros((1080, 1920), np.uint8)
    cv2.fillPoly(a, [np.round(np.stack([X0 + d[:, 0] * (X1 - X0), y0 + d[:, 1] * (y1 - y0)], 1)).astype(np.int32) for d in don("HÀ NỘI", 2)], 255)
    e = cv2.distanceTransform(a, cv2.DIST_L2, 5)
    e[:, :700] = 0
    e[:, 1250:] = 0
    y, x = np.unravel_index(np.argmax(e), e.shape)
    return float(x), float(y)
