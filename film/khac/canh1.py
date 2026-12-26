"""Phách 8–39: 1906, bốn bản màu, lớp học đọc bài, toà 19 Lê Thánh Tông, mặt trống đồng."""
import functools

import numpy as np

import coc
import do_vat as D
import toa_nha as N
import vien_khac as V
from chung import Quay, giua, in_khung, in_xuong, lac, tg, toc, toc_roi
from dong import cl, lx, muot, nay, ra, ramp, rung, sss, vao
from may_in import CHAM, DA, DIEP, GIAY, HOE, LUC, SON, THAN
from nhip import BEAT, FPS, KH
from ve import chu_khoi, dong_chu, mt

LOP0 = (94.0, 8.0, .9)                                     # tranh lớp học đặt vừa trong viền
SB = 11.0                                                  # toà nhà lớn gấp chừng này so với lớp học nằm trong vòm
Y0 = 8 + 1122 * .9 + 50 * SB


# ---------------------------------------------------------------- 8–12: 1906
@functools.lru_cache(None)
def so_1906():
    """Từng chữ số một danh sách đa giác, và tâm lòng số 0."""
    q = chu_khoi("1906", 246, 196, 1674, 664, gian=.012, seed=6)
    n = [len(d) for _, d, _ in dong_chu("1906", "Protest", .012, 6)[0]]
    i = np.cumsum([0] + n)
    so = [q[a:b] for a, b in zip(i[:-1], i[1:])]
    lo = min(so[2], key=lambda d: np.ptp(d[:, 0]) * np.ptp(d[:, 1]))
    return so, (lo.min(0) + lo.max(0)) / 2, np.ptp(lo, 0)


def ve_1906(T, t, b, q):
    so, c, _ = so_1906()
    tuoi = int(255 * (1 - .55 * cl((b - 8) / 3)))
    with T.dat(q.m()):
        for i, d in enumerate(so):
            y = 0.0
            for k in (9, 10):
                x = (b - k - i * .125) * BEAT
                y -= 20 * float(nay(x, .05, .07))
            x = np.concatenate(d)
            cx = (x[:, 0].min() + x[:, 0].max()) / 2
            with T.dat(mt(cx, 664 + y, 1, tx=cx, ty=664)):
                T.da(d, THAN, 0, tuoi)
        T.da(chu_khoi("ĐẠI HỌC ĐÔNG DƯƠNG", 250, 776, 1670, 892, gian=.012, seed=2), THAN, 0, tuoi)
        r = in_xuong(t, tg(9))
        if r:
            with T.dat(mt(1672, 236, r[0], 7)):
                D.trien(T, 138, ("16", "THÁNG 5"), SON, cao=int(r[1]), tuoi=r[2], seed=5)


def canh_1906(M, f):
    b, t = f / KH, f / FPS
    _, c, kt = so_1906()
    Z = 1.25 * max(1920 / kt[0], 1080 / kt[1])

    def q(b):
        p = float(ramp(b, 10.45, 12.0))
        z = np.exp(np.log(Z) * p ** 2.5) * (1 + .012 * (b - 8))
        k = float(sss(cl(p * 1.25)))
        return Quay(960 + (c[0] - 960) * k, 540 + (c[1] - 540) * k, z, -5 * p ** 2)

    def ve(T, t):
        bb = t / BEAT
        ve_1906(T, t, bb, q(bb))
        V.vien(T, bb)
    r = in_xuong(t, tg(9))
    p = float(ramp(b, 10.45, 12))
    return in_khung(M, ve, f, max(toc(q, b), toc_roi(t, tg(9)) * .1), trap=.55 if p <= 0 else .7, giay=lambda t: q(t / BEAT).giay(.35),
                    tang=[r[1]] if r and r[1] > 2 else (), bx=-.35 + (b - 8) * .72, bw=330, uot=.42)


# ---------------------------------------------------------------- 12–16: bốn bản màu
CHU4 = [(12, "SON", SON), (13, "HOÈ", HOE), (14, "CHÀM", LUC), (15, "THAN", THAN)]
BAN4 = [(12, (SON, DA)), (13, (HOE, DIEP)), (14, (LUC,)), (15, (THAN,))]
SAU = ("ngoi", "nhay", "gio")                              # nhường chỗ cho ván chữ, in ở phách 16


def canh_mau(M, f):
    b, t = f / KH, f / FPS
    k = min(15, int(b))
    s = lac(t, *[(tg(i), 7) for i in (12, 13, 14, 15)])

    def ve(T, t):
        bb = t / BEAT
        with T.dat(mt(*s)):
            xong = [i for i, (k, _) in enumerate(BAN4) if t >= tg(k)]
            roi = [i for i, (k, _) in enumerate(BAN4) if t < tg(k) and in_xuong(t, tg(k), .12)]
            if xong:
                inks = sum((BAN4[i][1] for i in xong), ())
                u = int(255 * np.exp(-(t - tg(BAN4[xong[-1]][0])) / .4))
                with T.dat(mt(*LOP0)):
                    coc.lop_hoc(T, t, bo=SAU, nh=.022 if bb >= 15 else 0, tho=1 if bb >= 15 else 0, chi_muc=inks, tuoi=u)
            for i, (kk, w, mau) in enumerate(CHU4):
                r = in_xuong(t, tg(kk), .12, phong=.5)
                if r and (r[1] > 0 or kk == max(x[0] for x in CHU4 if t >= tg(x[0]))):
                    with T.dat(mt(1436, 782, r[0], (-2.2, 1.6, -1.2, 1.8)[i])):
                        D.bien(T, w, 800, 440, mau, seed=20 + i, cao=int(r[1] * .7), tuoi=r[2], le=.10)
            for i in roi:
                r = in_xuong(t, tg(BAN4[i][0]), .12, phong=.32)
                with T.dat(mt(960, 540, r[0], tx=960, ty=540), mt(*LOP0)):
                    coc.lop_hoc(T, t, bo=SAU, nh=0, tho=0, chi_muc=BAN4[i][1], cao=int(r[1]))
            V.vien(T, bb)
    r = [in_xuong(t, tg(k), .12) for k in (12, 13, 14, 15)]
    h = max([x[1] for x in r if x] + [0])
    import skia
    return in_khung(M, ve, f, max(14 if (b % 1) < .2 else 4, toc_roi(t, *[tg(k) for k in (12, 13, 14, 15)], lau=.12)), giay=skia.Matrix.Translate(-s[0], -s[1]), tang=[h] if h > 2 else (), bx=(b % 1) * 1.8 - .4, bw=300)


# ---------------------------------------------------------------- 16–24: đọc bài, lùi máy, dập từng tầng
_L = lambda x, y: (LOP0[0] + LOP0[2] * x, LOP0[1] + LOP0[2] * y)


def _tam(dau, man, z):
    x, y = _L(*dau)
    return x - (man[0] - 960) / z, y - (man[1] - 540) / z, z


ZD = 2.05
MOC = [(0, 15, (960, 540, 1.0)), (15.62, 16.0, _tam((560, 430), (500, 470), ZD)), (16.66, 17.0, _tam((1690, 165), (1470, 430), ZD)), (17.66, 18.0, _tam((1110, 800), (500, 480), ZD)),
       (18.62, 19.0, (960, 540, 1.0))]
Z4 = [(20, .50), (21, .245), (22, .128), (23, .9 / SB)]
CHU3 = [(16, "NHÂN", THAN, (1390, 545), "thay", 1.4), (17, "CHI", SON, (520, 560), "chao", -1.6), (18, "SƠ", LUC, (1400, 545), "ngoi", 1.2)]


def quay2(b):
    if b < 19.0 + 1e-6:
        x, y, z = giua(b, *MOC)
        k = 0.0
        for a, c, _ in MOC[1:]:
            k += float(rung((b - c) * BEAT, 6, .07)) * .012
        return Quay(x, y, z * (1 + k))
    lz = 0.0
    truoc = 1.0
    for k, z in Z4:
        x = (b - k + .10) * BEAT
        if x > 0:
            lz += (np.log(z) - np.log(truoc)) * float(1 - np.exp(-x / .085) * (1 + x / .085))
        truoc = z
    z = float(np.exp(lz))
    s = lz / np.log(.9 / SB)
    ys = 1018 + (958 - 1018) * s                           # ngưỡng cửa trên màn hình
    return Quay(960, (Y0 - 46 * SB) - (ys - 540) / z, z)


NHA = dict(mt=lambda: mt(960, Y0, SB))
PHACH_BAN = [(20, ("cong",)), (21, ("them", "canh")), (22, ("maicanh", "maicong")), (23, ("lau", "chop"))]


def _mo_mieng(b, ks, dai=.55):
    v = 0.0
    for k in ks:
        x = b - k
        if -.06 < x < 1:
            v = max(v, float(muot(x, -.06, .06) * (1 - muot(x, dai, dai + .28))))
    return v


def canh_lop(M, f):
    b, t = f / KH, f / FPS
    s = lac(t, *[(tg(i), a) for i, a in ((16, 7), (17, 7), (18, 7), (19, 9), (20, 13), (21, 12), (22, 12), (23, 15))])

    def ve(T, t):
        bb = t / BEAT
        q = quay2(bb)
        with T.dat(mt(*s), q.m()):
            nen = [(k, ban) for k, ban in PHACH_BAN if in_xuong(t, tg(k), .10)]
            for k, ban in nen:                                                   # tường và mái: in quanh khung cảnh lớp học
                r = in_xuong(t, tg(k), .10, phong=.35)
                with T.dat(mt(960, Y0 - 330 * SB, r[0], tx=960, ty=Y0 - 330 * SB), NHA["mt"]()):
                    N.ve_nha(T, [x for x in N.THU_TU if x in ban], cao=int(r[1]), tuoi=r[2])
                    if "cong" in ban:                                            # lòng vòm là giấy trắng để thấy lớp học
                        T.da([N.cong_vom(0, 46, 86, 218).astype(np.float32) * [1, -1]], GIAY)
            if bb < 23.99:
                mo = {w[4]: _mo_mieng(bb, [w[0]]) for w in CHU3}
                if bb > 19:
                    mo = {}
                gay = 1 if q.z > .3 else 0
                hop = float(nay((bb - 19) * BEAT, .07, .09)) if bb < 20 else 0
                with T.dat(mt(*LOP0)):
                    for i, n in enumerate(coc.THU_TU):
                        r = in_xuong(t, tg(16), .10) if n in SAU else (1, 0, 0)
                        if not r:
                            continue
                        c = coc.CHAN.get(n, (960, 600))
                        nguoi = n in coc.NGUOI
                        y = -hop * (150 if n in ("con1", "con2", "nhay") else 60) * (.7 + .3 * np.sin(i * 2.1)) if nguoi and n not in ("thay",) else 0
                        with T.dat(mt(c[0], c[1] + y, r[0], tx=c[0], ty=c[1])):
                            kw = dict(cao=int(r[1]), tuoi=r[2])
                            if nguoi:
                                coc.ve_coc(T, n, t, mo.get(n, .8 * hop if n != "thay" else 0), coc.nhip_nhun(t, .03, (i % 3) * .05) + .10 * hop, min_=q.z > 1.5 and n in ("thay", "chao", "ngoi", "sach", "muc"), **kw)
                            else:
                                coc.roi(n).ve(T, doi=coc.MAU.get(n), **kw)
        with T.dat(mt(*s)):
            for k, w, mau, (x, y), _, g in CHU3:                                 # ván chữ của từng tiếng
                r = in_xuong(t, tg(k), .10)
                if not r or bb > k + 1:
                    continue
                ra_ = float(vao(ramp(bb, k + .66, k + 1.0), 2.2))
                x = x + (1150 if x > 960 else -1150) * ra_ * (1 if k != 17 else 1)
                with T.dat(mt(x, y, r[0] * (1 - .10 * ra_), g + 6 * ra_)):
                    D.bien(T, w, 860, 560, mau, seed=30 + k, cao=int(r[1] * .7), tuoi=r[2], le=.13)
            V.vien(T, bb)
    h = [x[1] for x in [in_xuong(t, tg(k), .10) for k in (16, 17, 18, 20, 21, 22, 23)] if x and x[1] > 2]
    def giay(t):
        q = quay2(t / BEAT)
        q.dx, q.dy = s
        return q.giay(.30 if q.z < 1 else .6)
    return in_khung(M, ve, f, max(14, toc(quay2, b), toc_roi(t, *[tg(k) for k in (16, 17, 18, 20, 21, 22, 23)]), 200 if any(.66 < b - k < 1 for k in (16, 17, 18)) else 0), trap=.6, giay=giay, tang=h[:1], bx=(b % 1) * 1.8 - .4, bw=300)


# ---------------------------------------------------------------- 24–39: mặt tiền, cóc vào cổng, mặt trống đồng
R_MT = [(32, 78), (33, 118), (34, 170), (35, 240), (36, 335), (37, 470), (38, 660)]
KB = .9                                                    # cỡ toà nhà trên màn hình
SOI = [(28.0, "con1", 1, .50), (28.5, "doc", 1, .42), (29.0, "ngoi", 1, .40), (29.5, "gio", -1, .36), (30.0, "sach", 1, .36), (30.5, "muc", -1, .40), (31.0, "con2", 1, .55), (31.6, "tra", -1, .36),
       (32.2, "nhay", -1, .32), (33.0, "doc", 1, .42), (33.6, "con1", 1, .50), (34.2, "gio", -1, .36), (34.9, "ngoi", 1, .40), (35.6, "sach", 1, .36), (36.3, "muc", -1, .40)]
NHIN_PHAI = ("con1", "con2", "doc", "ngoi", "sach", "thay")


def _soi_nhay(T, t, b):
    """Đoàn cóc nhảy vào cổng: bốn bước, mỗi bước một phách, tiếp đất đúng phách."""
    for k0, ten, huong, s in SOI:
        n = 4
        x = b - k0
        if x < -.7 or x > n + .02:
            continue
        i = int(np.clip(np.floor(x + .62), 0, n))
        p, cao, nh = coc.buoc_nhay(b, k0 + i, 95 - 12 * i)
        d = (900, 640, 400, 180, 0)
        u = (d[max(0, i - 1)] + (d[i] - d[max(0, i - 1)]) * p) if i > 0 else d[0] + 260 * (1 - p)
        yy = (985, 985, 978, 962, 948)
        y = yy[max(0, i - 1)] + (yy[i] - yy[max(0, i - 1)]) * p
        lat = (ten in NHIN_PHAI) != (huong > 0)
        nho = s * 1.45 * (1 - .10 * max(0, i - 2)) * (1 - .62 * (p ** 1.5 if i == n else 0))
        with coc.dat_coc(T, ten, 960 - huong * u, y - cao, nho, lat):
            coc.ve_coc(T, ten, t, .8 * float(cao > 20), nh)


def _nhun(b):
    """Toà nhà nhún theo trống từ phách 28: mỗi phách ngả sang một bên rồi lún nhẹ, càng lên cao càng lắc, càng gần 1945 càng hăng."""
    if b < 28:
        return None
    k = int(np.floor(b))
    x = (b - k) * BEAT
    bien = lambda k: (0 if k < 28 else 8 + 2.2 * (k - 28)) * (-1) ** k
    a = bien(k - 1) + (bien(k) - bien(k - 1)) * float(lx(x, 3.3, .42))
    lun = 1 - (.014 + .0020 * (k - 28)) * float(nay(x, .035, .075))

    def uon(d):
        h = np.maximum(-d[:, 1], 0) / 960
        return np.stack([d[:, 0] + a * h ** 1.5, d[:, 1] * lun], 1).astype(np.float32)
    return uon


def _coc_trong(T, t, b, a, c):
    """Cóc trên mặt trống đồng: mười hai chú đi ngược chiều kim đồng hồ, mỗi phách nhảy một bước."""
    k = int(np.floor(b + .62))
    p, cao, nh = coc.buoc_nhay(b, k, 16)
    s = (c - a) * .80 / 345
    for i in range(12):
        g = 360 * i / 12 - 15 * (k - 1 + p - 36)
        x, y = (a + (c - a) * .10 + cao) * np.cos(np.radians(g)), (a + (c - a) * .10 + cao) * np.sin(np.radians(g))
        with coc.dat_coc(T, "thay", x, y, s, True, g + 90):
            coc.roi("thay", True).ve(T, doi=dict(do=HOE, xanh=HOE, trang=HOE, vang=HOE, den=THAN))


def canh_toa(M, f):
    b, t = f / KH, f / FPS
    s = lac(t, *([(tg(24), 6), (tg(25), 6), (tg(26), 8), (tg(28), 8), (tg(29), 8)] + [(tg(k), 5 + 2.4 * i) for i, (k, _) in enumerate(R_MT)]))
    z0 = lambda b: 1 + .018 * float(sss(ramp(b, 24, 32))) + .10 * float(vao(ramp(b, 32, 39), 1.7))

    def ve(T, t):
        bb = t / BEAT
        with T.dat(mt(*s), mt(960, 760, z0(bb), tx=960, ty=760)):
            rs, tren = [], 0
            for i, (k, r) in enumerate(R_MT):                                    # mặt trống đồng mọc sau tháp: mỗi tiếng trống in thêm một băng
                x = (bb - k) * BEAT
                if x > -.05:
                    rs.append((rs[-1] if rs else 0) + (r - (R_MT[i - 1][1] if i else 0)) * float(lx(x + .05, 5.2, .50)))
                    tren = int(255 * np.exp(-max(0, x) / .3))
            if rs:
                with T.dat(mt(960, 400)):
                    for k, r in R_MT:                                            # tiếng trống vang: một vòng lan ra, mỏng dần
                        for tre, day in ((0, 30), (.055, 13)):
                            x = (bb - k) * BEAT - tre
                            d = day * np.exp(-x / .20)
                            if x > 0 and d > 1.5:
                                R = r + 1350 * (1 - np.exp(-x / .22))
                                T.da([D.vong(0, 0, R + d, n=120).astype(np.float32), D.vong(0, 0, R, n=120).astype(np.float32)], HOE)
                    D.mat_trong(T, rs, 1500 * float(vao(ramp(bb, 38.45, 39.0), 2.4)), tuoi=tren, coc=lambda T, a, c: _coc_trong(T, t, bb, a, c))
            for k, w, x0, y0, x1, y1 in ((24, "TÍNH", 150, 140, 570, 284), (25, "BẢN", 150, 366, 570, 510), (26, "THIỆN", 1296, 216, 1796, 384)):
                r = in_xuong(t, tg(k))
                if r and bb < (29.02 if k == 26 else 28.02):
                    y = -26 * float(nay((bb - 27 - (k - 24) * .16) * BEAT, .05, .08))
                    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
                    with T.dat(mt(cx, cy + y, r[0], tx=cx, ty=cy)):
                        T.da(chu_khoi(w, x0, y0, x1, y1, seed=k), THAN if k != 26 else SON, int(r[1]), r[2])
            for k, w, x, y, a, c, mau, g in ((28, ["19"], 372, 300, 520, 380, LUC, -1.8), (29, ["LÊ THÁNH", "TÔNG"], 1544, 300, 560, 380, CHAM, 1.6)):
                r = in_xuong(t, tg(k))
                if r:                                                            # biển treo ở góc khung: máy tiến vào toà nhà thì biển gần như đứng yên
                    with T.dat(mt(960, 760, z0(bb) ** -.85, tx=960, ty=760), mt(x, y, r[0], g)):
                        D.bien(T, w, a, c, mau, seed=k, cao=int(r[1]), tuoi=r[2], le=.09)
            x = (bb - 24) * BEAT
            with T.dat(mt(960, 1000, KB)):
                u = _nhun(bb)
                N.ve_nha(T, [k for k in N.THU_TU if k != "vom"], uon=u)
                v = N.cong_vom(0, 46, 86, 218).astype(np.float32) * np.float32([1, -1])
                T.da([u(v) if u else v], CHAM)
                N.ve_vom_mo(T, uon=u)
            _soi_nhay(T, t, bb)
        V.vien(T, bb)
    h = [x[1] for x in [in_xuong(t, tg(k)) for k in (24, 25, 26, 28, 29)] if x and x[1] > 2]
    import skia
    def giay(t):
        m = mt(*s).preConcat(mt(960, 760, z0(t / BEAT), tx=960, ty=760))
        r = skia.Matrix()
        m.invert(r)
        return r
    return in_khung(M, ve, f, max(20, toc_roi(t, *[tg(k) for k in (24, 25, 26, 28, 29)]), 120 if b > 38.4 else 105 * float(np.exp(-(b % 1) * BEAT / .22)) if b > 31.95 else 0), giay=giay, tang=h[:1], bx=(b % 1) * 1.8 - .4, bw=300)


def khung(M, f):
    b = f / KH
    return canh_1906(M, f) if b < 12 else canh_mau(M, f) if b < 15.6 else canh_lop(M, f) if b < 24 else canh_toa(M, f)
