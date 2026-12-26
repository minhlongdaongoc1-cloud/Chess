"""Phách 87–122,7: cổng ban ngày, cá hoá rồng, tên trường ghép lại, đám rước, lớp học thời nay, Hoà Lạc, tờ tranh cuối."""

import cv2
import numpy as np
import skia

import canh2
import canh3
import coc
import do_vat as D
import long_ngu as G
import toa_nha as N
import vien_khac as V
from chung import Quay, giua, in_khung, in_xuong, lac, tg, toc, toc_roi
from dong import cl, cong, lx, muot, nay, ra, ramp, rung, sss, vao
from may_in import CHAM, DA, DIEP, GIAY, HOE, LUC, SON, THAN
from nhip import BEAT, CO, FPS, KH
from ve import be_rong, chu_khoi, mt, nhat

F1 = np.float32([1, -1])

# cờ của từng trường: phách, các dòng chữ, màu cờ, màu chữ
DONG = {"NGOẠI NGỮ": ["NGOẠI", "NGỮ"], "KHOA HỌC TỰ NHIÊN": ["KHOA HỌC", "TỰ NHIÊN"], "KHOA HỌC XÃ HỘI VÀ NHÂN VĂN": ["KHOA HỌC", "XÃ HỘI VÀ", "NHÂN VĂN"], "CÔNG NGHỆ": ["CÔNG", "NGHỆ"], "KINH TẾ": ["KINH", "TẾ"],
        "GIÁO DỤC": ["GIÁO", "DỤC"], "VIỆT NHẬT": ["VIỆT", "NHẬT"], "Y DƯỢC": ["Y", "DƯỢC"], "QUỐC TẾ": ["QUỐC", "TẾ"], "QUẢN TRỊ VÀ KINH DOANH": ["QUẢN TRỊ", "VÀ KINH", "DOANH"], "LUẬT": ["LUẬT"],
        "KHOA HỌC LIÊN NGÀNH VÀ NGHỆ THUẬT": ["KHOA HỌC", "LIÊN NGÀNH", "VÀ NGHỆ", "THUẬT"]}
MAU_CO = [(SON, HOE), (LUC, DIEP), (CHAM, HOE), (DA, HOE), (HOE, SON), (LUC, HOE), (SON, DIEP), (CHAM, DIEP), (SON, HOE), (LUC, DIEP), (DA, HOE), (CHAM, HOE)]
CO12 = [(n - 1906, n, DONG[w], *MAU_CO[i]) for i, (n, w) in enumerate(CO)]


def la_co(T, i, x, y, w, pha=0.0, cao=0, tuoi=0, h=None, can=0.0, gio=1.0, nam=True):
    """Lá phướn thứ i, gốc giữa xà ngang ở (x, y), rộng w điểm ảnh."""
    k, n, ds, mau, mc = CO12[i]
    W, H = 240.0, (h or 1.78) * 240
    T.lua = 8
    with T.dat(mt(x, y, w / W)):
        D.phuon(T, ds, W, H, mau, mc, pha, n if nam else None, day=4.6, cao=cao, tuoi=tuoi, gio=gio, can=can * W / w, seed=i)
    T.lua = 0


# ---------------------------------------------------------------- nhìn qua vòm (84,7–87): cá chép đã ở phía ban ngày
def ngay(M, f):
    b, t = f / KH, f / FPS
    if not hasattr(M, "phu"):
        import may_in
        M.phu = may_in.May(M.W, M.H)

    def ve(T, t):
        with T.dat(mt(0, 0)):
            yc, z = canh3.cua_man(t / BEAT)
            D.tia_nang(T, 960, yc - 190 * z, 1800, 20, .05 * (t / BEAT - 84), HOE, 0, .40)
            canh3.ve_ca(T, t)
    return in_khung(M.phu, ve, f, 60 if b < 85.5 or b > 86.55 else 16, trap=.6)


# ---------------------------------------------------------------- 87–92: hoá rồng
KB = .9
U0 = 46.0                                                  # thân rồng dài bao nhiêu nửa-bề-ngang
VAY93 = 90                                                 # vây để lao vào
BAY = G.Duong([(972, 812), (1004, 836), (975, 872), (905, 868), (830, 905), (700, 975), (440, 930), (228, 770), (232, 580), (440, 474), (740, 468), (960, 480), (1190, 470), (1470, 474), (1700, 590), (1722, 790), (1520, 912), (1180, 900), (820, 830), (430, 640)],
              [5, 11, 20, 29, 37, 46, 54, 62, 68, 71, 72, 72, 73, 78, 88, 104, 126, 156, 200, 260])
KEP = (9.55, 12.4)                                         # điểm (theo chỉ số) thân đi sau lưng tháp


def dau_bay(b):
    return float(cong(b, (87, 13.2), (88, 26.5), (89, 40.0), (90, 51.0), (91, 58.5), (92, 62.5)))


def than_bay(b):
    q = dau_bay(b)
    return BAY.khuc(q, U0, 460, bien=.22, buoc=8.5, pha=b * 2.6), q


def _sau_thap(q):
    """Các đoạn thân (đơn vị thân, tính từ đầu) nằm sau và trước tháp."""
    k = 30
    a, c = (BAY.b[int(i * k)] for i in KEP)
    return (q - c, q - a)


def quay_rong(b):
    """Máy lùi khỏi cổng, rồi lao vào một chiếc vây."""
    z = float(np.exp(np.log(canh3.SC * 1.135 / KB) * (1 - float(ra(ramp(b, 87, 88.35), 3.0)))))
    q = Quay(960, 1000 - 40 / z * 0, z)
    q.x, q.y = 960, 1000 - (1041 * (1 - ra(ramp(b, 87, 88.35), 3.0)) + 1000 * ra(ramp(b, 87, 88.35), 3.0) - 540) / z
    p = float(ramp(b, 90.95, 92.0))
    if p > 0:
        (P, W, u), _ = than_bay(b)
        c, r = G.tam_vay(P, W, u, U0, VAY93)
        k = float(sss(cl(p * 1.5)))
        q.x, q.y = q.x + (c[0] - q.x) * k, q.y + (c[1] - q.y) * k
        q.z = z * float(np.exp(np.log(2900 / r) * p ** 2.1))
        q.g = -16 * p ** 2
    return q


def canh_rong(M, f):
    b, t = f / KH, f / FPS
    s = lac(t, (tg(87), 26, 90), (tg(88), 9), (tg(88.5), 9), (tg(89), 11), (tg(90), 6), (tg(91), 6))

    def ve(T, t):
        bb = t / BEAT
        q = quay_rong(bb)
        (P, W, u), qd = than_bay(bb)
        het = u[-1] if len(u) else 0
        sau = _sau_thap(qd)
        with T.dat(mt(*s), q.m()):
            for k, w, x0, y0, x1, y1, m in ((88, "HOÁ", 112, 146, 700, 380, SON), (88.5, "RỒNG", 1200, 146, 1808, 380, SON)):
                r = in_xuong(t, tg(k), .10, phong=.6)
                if r:
                    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
                    with T.dat(mt(cx, cy, r[0], tx=cx, ty=cy)):
                        T.da(chu_khoi(w, x0, y0, x1, y1, seed=int(k * 2)), m, int(r[1]), r[2])
            rg = dict(pha=t * 9, ha=.55 + .45 * np.sin(t * 7 + 1), halo=7 / max(1, q.z ** .5))
            if sau[1] > .1 and sau[0] < U0:                                                                       # khúc đi sau tháp
                G.rong(T, P, W, u, U0, loc=[sau], chan=(), dau=sau[0] <= 0, **rg)
            tuoi = int(255 * np.exp(-(t - tg(87)) / .5))
            with T.dat(mt(960, 1000, KB)):
                N.ve_nha(T, [k for k in N.THU_TU if k != "vom"], tuoi=tuoi)
                T.da([N.cong_vom(0, 46, 86, 218, 40).astype(np.float32) * F1], CHAM, 0, tuoi)
            def co(truoc):
                for i, x, y, w, x2, y2, w2 in ((0, 1122, 806, 88, 1284, 712, 124), (1, 372, 500, 300, 400, 700, 136), (2, 1548, 500, 300, 1520, 700, 136)):
                    k = CO12[i][0]
                    r = in_xuong(t, tg(k), .10, phong=.5) if k != 87 else (1, 0, tuoi)
                    if r:
                        e = float(sss(ramp(bb, k + (.40 if k != 87 else .10), k + (1.15 if k != 87 else 1.2))))
                        if (e < .5) != truoc:
                            continue
                        xx, yy, ww = x + (x2 - x) * e, y + (y2 - y) * e, w + (w2 - w) * e
                        with T.dat(mt(xx, yy, r[0], tx=xx, ty=yy)):
                            la_co(T, i, xx, yy, ww, t * 6 + i, int(r[1]), r[2])
            co(False)
            truoc = [(0, max(0, sau[0])), (max(0, sau[1]), U0)]
            G.rong(T, P, W, u, U0, loc=[x for x in truoc if x[1] > x[0] + .05], dau=not (sau[0] <= 0 < sau[1]), **rg)
            co(True)
        V.vien(T, bb, le=q.z < 6 or bb < 91)
    q = quay_rong(b)
    v = max(26, toc(quay_rong, b), toc_roi(t, tg(88), tg(88.5), tg(89)), 70 if b < 88 else 0)
    h = [x[1] for x in [in_xuong(t, tg(k)) for k in (88, 88.5, 89)] if x and x[1] > 2]

    def giay(t):
        q = quay_rong(t / BEAT)
        q.dx, q.dy = s
        return q.giay(.35)
    return in_khung(M, ve, f, v, trap=.6, giay=giay, tang=h[:1], bx=(b % 1) * 1.8 - .4, bw=320)


# ---------------------------------------------------------------- 92–96: ba dòng tên ghép lại trên nền son; 95,5 cả tấm son sụp xuống thành sân rước
TS = [(92, (1, 0, 0)), (93, (1, 1, 0)), (94, (1, 1, 1)), (95, (1.75, .72, .72)), (95.25, (.72, 1.75, .72)), (95.5, (1, 1, 1))]
HANG = (("ĐẠI HỌC", 92, DIEP), ("QUỐC GIA", 93, HOE), ("HÀ NỘI", 94, THAN))
SAN = 868.0                                                # mép trên của sân
DAI = [(250, 919, 742, 996), (800, 919, 1288, 996), (1352, 919, 1806, 996)]


def _xep(w, y0, y1, tren=.33, duoi=.17):
    """Chia chiều cao cho các dòng theo trọng số, chừa chỗ cho dấu."""
    w = np.maximum(np.asarray(w, float), 0)
    co = [min(1.0, 4 * sum(w[:i])) for i in range(len(w))]
    can = sum(w) + sum(tren * k * c for k, c in zip(w, co)) + sum(duoi * w)
    u = (y1 - y0) / max(can, .2)
    y, r = y0, []
    for i, k in enumerate(w):
        y += tren * k * co[i] * u
        r.append((y, y + k * u))
        y += (k + duoi * k) * u
    return r


def hop_ten(b):
    """Khung (x0, y0, x1, y1) của ba dòng ở phách b."""
    v = np.array(TS[0][1], float)
    for (_, a), (k, c) in zip(TS[:-1], TS[1:]):
        x = (b - k) * BEAT
        if x > 0:
            v = v + (np.array(c, float) - np.array(a, float)) * float(lx(x, 3.8, .42))
    e = float(vao(ramp(b, 95.52, 96.0), 2.1))
    r = []
    for i, (y0, y1) in enumerate(_xep(v, 96, 958)):
        r.append(tuple(np.array((104, y0, 1816, y1)) * (1 - e) + np.array(DAI[i]) * e))
    x = (b - 96) * BEAT
    if x > 0:                                              # chạm đáy: chữ bẹp rồi nảy
        k = 1 - .30 * float(rung(x + .02, 4.6, .11))
        r = [(a, d - (d - c) * k, e_, d) for a, c, e_, d in r]
    return r, e


def ve_ten(T, t):
    """Tấm son với ba dòng tên."""
    b = t / BEAT
    H, e = hop_ten(b)
    y = -40 + (SAN + 40) * e
    q = np.linspace(-40, 1960, 60)
    mep = y + (3 * np.sin(q * .021 + 1) + 2.2 * np.sin(q * .057)) * min(1, e * 4)
    T.da([np.vstack([np.stack([q, mep], 1), [(1960, 1140), (-40, 1140)]]).astype(np.float32)], SON)
    g = {95: 300, 95.25: 1500}.get(np.floor(b * 4) / 4, 900)
    for i, (w, k, mau) in enumerate(HANG):
        r = in_xuong(t, tg(k), .11, phong=.6)
        if not r:
            continue
        x0, y0, x1, y1 = H[i] if r[1] <= 0 else hop_ten(k + .9)[0][i]
        cx, cy, h = (x0 + x1) / 2, (y0 + y1) / 2, y1 - y0
        with T.dat(mt(cx, cy, r[0], (-3.5 if i == 2 else 0) * (r[0] - 1) * 3, tx=cx, ty=cy)):
            if i == 2:                                     # dòng HÀ NỘI đến trên dải giấy điệp của tờ 1956
                a, c = x0 - 34 - 40 * (1 - e), x1 + 34 + 40 * (1 - e)
                n = 40
                q = np.linspace(a, c, n)
                z = np.random.default_rng(94).normal(0, 2.4, (2, n))
                T.da([np.vstack([np.stack([q, y0 - h * .40 + z[0]], 1), np.stack([q[::-1], y1 + h * .23 + z[1]], 1)]).astype(np.float32)], GIAY, int(r[1]))
            canh2.ve_dong(T, w, y0, y1, mau, b, int(r[1]), r[2] if b < 95.4 else 0, g, bien=.10 if 95 <= b < 95.5 else 0, x0=x0, x1=x1, seed=(0, 1, 2)[i])


def canh_ten(M, f):
    b, t = f / KH, f / FPS
    s = lac(t, (tg(92), 18, 90), (tg(93), 13), (tg(94), 14), (tg(95), 9), (tg(95.25), 9))

    def ve(T, t):
        bb = t / BEAT
        with T.dat(mt(*s)):
            if bb > 95.4:
                ve_ruoc(T, t)
            ve_ten(T, t)
        V.vien(T, bb, le=bb > 95.75)
    v = max(18, toc_roi(t, tg(92), tg(93), tg(94), lau=.11, phong=.6), 90 if 95.6 < b < 96 else 0)
    h = [x[1] for x in [in_xuong(t, tg(k), .11, phong=.6) for k in (92, 93, 94)] if x and x[1] > 2]
    return in_khung(M, ve, f, v, giay=skia.Matrix.Translate(-s[0], -s[1]), tang=h[:1], bx=(b % 1) * 1.8 - .4, bw=320)


# ---------------------------------------------------------------- 96–102: đám rước
WR = 54.0
RUOC = [("gio", 300, .60), ("doc", 520, .78), ("tra", 760, .60), ("sach", 1000, .66), ("ngoi", 1250, .70), ("muc", 1480, .74), ("gio", 1700, .60), ("doc", 1930, .78), ("tra", 2160, .60)]
TAY = dict(gio=(1790, 650), doc=(1545, 440), tra=(845, 300), sach=(1340, 270), ngoi=(1180, 880), muc=(760, 830))
NHIN_PHAI = ("con1", "con2", "doc", "ngoi", "sach", "thay")


def dau_ruoc(b):
    return 1050 + 98 * (b - 95.5)


def _lung(x, b):
    """Độ cao tim thân rồng tại x: sóng chạy theo phách."""
    return 440 + 58 * np.sin(2 * np.pi * (x / 760 + b * .5)) + 16 * np.sin(2 * np.pi * (x / 330 - b * .5))


def _hop(b, j):
    """Bước nhảy của người rước thứ j: mỗi phách một bước, hàng chẵn hàng lẻ lệch nửa phách."""
    x = (b + (.5 if j % 2 else 0)) % 1
    return 46 * 4 * x * (1 - x), -.13 * float(np.exp(-x * BEAT / .05) * np.cos(2 * np.pi * 4.6 * x * BEAT)), x


def ve_ruoc(T, t):
    b = t / BEAT
    xd = dau_ruoc(b)
    for i, (x, y, s) in enumerate(((250, 190, .95), (820, 140, .8), (1420, 200, 1.0), (1980, 150, .85), (2500, 190, 1.0))):
        with T.dat(mt((x - 60 * (b - 96)) , y)):
            D.may(T, s, DIEP, 4.0, i)
    for i, d, w in ((0, 640, 118), (1, 880, 126), (2, 1120, 126)):                       # cờ đã có đi cùng đoàn, cán khuất sau thân rồng
        x = xd - d
        c, n, _ = _hop(b, i + 1)
        if x > -120:
            la_co(T, i, x, 118 - c * .35, w, t * 7 + i, can=560)
    X = np.linspace(xd, xd - 2700, 420)
    P = np.stack([X, _lung(X, b)], 1)
    P[:, 1] -= 70 * np.exp(-((X - xd) / 190) ** 2)                                       # đầu ngẩng cao
    n = int(np.searchsorted(-X, 160))
    P = P[:min(len(P), n + 6)]
    u = (xd - P[:, 0]) / WR
    for j, (ten, d, s) in enumerate(RUOC):                                               # cán múa rồng
        x = xd - d
        if x < -150:
            continue
        c, nh, _ = _hop(b, j)
        lat = ten not in NHIN_PHAI
        h, ch = TAY[ten], coc.CHAN[ten]
        hx, hy = x + (h[0] - ch[0]) * s * (-1 if lat else 1), SAN + 10 - c + (h[1] - ch[1]) * s
        yb = float(_lung(x + 26, b))
        T.da([nhat([(hx, hy + 60), (x + 26, yb)], 13, 13, j, .1, 40)], DA)
        T.da(G.vien(np.array([(hx - 7, hy + 60), (hx + 7, hy + 60), (x + 33, yb), (x + 19, yb)], float), 3.4, j), THAN)
    G.rong(T, P, WR, u, 50.0, pha=t * 9, ha=.55 + .45 * np.sin(b * np.pi), halo=5, chan=(), dau_ty=1.12)
    for j, (ten, d, s) in enumerate(RUOC):
        x = xd - d
        if x < -250:
            continue
        c, nh, _ = _hop(b, j)
        with coc.dat_coc(T, ten, x, SAN + 10 - c, s, ten not in NHIN_PHAI, 3 * np.sin(b * np.pi + j)):
            coc.roi(ten).ve(T, [coc.nhun(coc.CHAN[ten][1], nh, coc.CHAN[ten][0])], doi={k: GIAY for k in ("trang", "vang", "do", "xanh", "den")}, vien=(GIAY, 5 / s), lop=("den", "do", "trang"))
            coc.ve_coc(T, ten, t, .75 * max(0, np.sin(b * np.pi * 2 + j)), nh)
    for j, (ten, d, s) in enumerate((("con1", -150, .95), ("con2", 415, .85), ("con1", 890, .85), ("con2", 1370, .9))):   # lũ nhóc nhảy lon ton
        x = xd - d
        c, nh, _ = _hop(b * 1.0 + .25, j)
        if -100 < x < 2050:
            with coc.dat_coc(T, ten, x, SAN + 40 - c * 1.2, s, False):
                coc.ve_coc(T, ten, t, .9 * max(0, np.sin(b * np.pi * 2 + j)), nh)
    c, nh, _ = _hop(b, 1)                                                                 # thầy đi đầu, cầm cờ ngũ sắc
    x = xd + 345
    T.da([nhat([(x + 92, SAN - 60 - c), (x + 100, 372 - c * .5)], 13, 11, 5, .1, 40)], DA)
    with T.dat(mt(x + 104, 452 - c * .5)):
        D.co_ngu_sac(T, 84, t * 8)
    with coc.dat_coc(T, "thay", x, SAN + 8 - c, .72, False, 3 * np.sin(b * np.pi)):
        coc.ve_coc(T, "thay", t, .8 * max(0, np.sin(b * np.pi)), nh)
    c, nh, _ = _hop(b, 2)
    with coc.dat_coc(T, "nhay", xd + 745, SAN + 14 - c, .66, True):
        coc.ve_coc(T, "nhay", t, .8 * max(0, np.sin(b * np.pi * 2)), nh)
    for i, x, y in ((3, 560, 150), (4, 1180, 150)):                                      # cờ mới: dập to đúng năm rồi nhập đoàn
        k = CO12[i][0]
        r = in_xuong(t, tg(k), .10, phong=.55)
        if r:
            e = float(sss(ramp(b, k + .55, k + 1.35)))
            x1 = xd - (400, 160)[i - 3]
            xx, yy, w = x + (x1 - x) * e, y + (118 - y) * e, 330 + (124 - 330) * e
            with T.dat(mt(xx, yy, r[0], tx=xx, ty=yy)):
                la_co(T, i, xx, yy, w, t * 7 + i, int(r[1]), r[2], can=560 * e)


def canh_ruoc(M, f):
    b, t = f / KH, f / FPS
    s = lac(t, (tg(96), 16, 90), *[(tg(k), 4, 90) for k in (97, 99, 100)], (tg(98), 11), (tg(101), 11))

    def ve(T, t):
        with T.dat(mt(*s)):
            ve_ruoc(T, t)
            ve_ten(T, t)
        V.vien(T, t / BEAT)
    h = [x[1] for x in [in_xuong(t, tg(k), .10, phong=.55) for k in (98, 101)] if x and x[1] > 2]
    return in_khung(M, ve, f, max(18, toc_roi(t, tg(98), tg(101), phong=.55)), giay=skia.Matrix.Translate(-s[0], -s[1]), tang=h[:1], bx=(b % 1) * 1.8 - .4, bw=320)


# ---------------------------------------------------------------- 102–107,7: lớp học thời nay
# đỉnh đầu, cỡ mũ, nghiêng của từng chú cóc (toạ độ tranh gốc)
MU = dict(thay=(528, 372, 200, 9), tra=(944, 140, 122, -4), sach=(1312, 122, 128, 8), doc=(1548, 306, 96, 10), chao=(1662, 104, 140, -12), muc=(822, 722, 92, -6), ngoi=(1116, 752, 122, 12), con1=(452, 966, 74, 10), con2=(664, 964, 76, 8),
          gio=(1662, 678, 124, -4))
MU2 = [(1348, 598, 104, -16), (1362, 894, 112, -10)]      # hai chú cõng nhau
ZL = 2.0
MOC2 = [(0, 100, (960, 540, 1.0)), (102.62, 103.0, None), (103.62, 104.0, None), (104.62, 105.0, None), (105.58, 106.0, (960, 540, 1.0))]
CAN2 = {103: ((1400, 240), (1330, 520)), 104: ((880, 290), (600, 520)), 105: ((700, 560), (1420, 600))}      # chỗ nhìn trong tranh -> chỗ đặt trên màn hình
VAN2 = [(103, ["GIÁO", "DỤC"], 4, (400, 560), 560, 640, -1.8), (104, ["HỌC"], None, (1370, 560), 800, 520, 1.6), (105, ["HỎI"], None, (500, 560), 760, 520, -1.4)]


def quay_lop(b):
    ks = []
    for a, c, v in MOC2:
        if v is None:
            dau, man = CAN2[int(c)]
            x, y = 94 + .9 * dau[0], 8 + .9 * dau[1]
            v = (x - (man[0] - 960) / ZL, y - (man[1] - 540) / ZL, ZL)
        ks.append((a, c, v))
    x, y, z = giua(b, *ks)
    k = sum(float(rung((b - c) * BEAT, 6, .07)) * .012 for _, c, _ in ks[1:])
    q = Quay(x, y, z * (1 + k))
    q.y -= 1080 * float(sss(ramp(b, 107.12, 107.97)))      # ngẩng lên theo những chiếc mũ vừa tung
    return q


def _dan(T, t, k, x, y, lau=.09, phong=1.1):
    """Ngữ cảnh dập một món đồ vào đúng phách k quanh điểm (x, y); None nếu chưa tới."""
    r = in_xuong(t, tg(k), lau, phong=phong)
    return r and (mt(x, y, r[0], tx=x, ty=y), dict(cao=int(r[1] * .7), tuoi=r[2]))


TUNG = .50                                                 # mũ bay lên bao lâu (giây)
_DS_MU = [(i, n, j, m) for i, n in enumerate(coc.THU_TU) if n in coc.NGUOI for j, m in enumerate([MU[n]] if n in MU else MU2)]
_X_MU = {d[1:3]: 150 + 1640 * (k + .5) / len(_DS_MU) for k, d in enumerate(sorted(_DS_MU, key=lambda d: d[3][0]))}      # trên trời dàn đều nhau


def ve_mu(T, t, truoc=True):
    """Mũ cử nhân: rơi xuống đúng phách 106, tung lên trời ở phách 107, máy ngẩng theo; qua đỉnh thì rơi ra sau rặng núi (truoc = False)."""
    b = t / BEAT
    if not 105.7 < b < 111:
        return
    hop = float(nay((b - 107) * BEAT, .07, .09))
    for i, n, j, (x0, y0, w, g) in _DS_MU:
        z2 = t - tg(107) - .010 * (i % 4)
        if (z2 <= TUNG) != truoc:
            continue
        y = -hop * (130 if n in ("con1", "con2", "nhay") else 56) * (.7 + .3 * np.sin(i * 2.1)) if n != "thay" else 0
        nh = coc.nhip_nhun(t, .028, (i % 3) * .05) + .10 * hop
        z = t - tg(106) - .030 * ((i * 7 + j * 3) % 5 - 2)
        if z < -.30:
            continue
        q = np.float32([[x0, y0 + (y if z2 <= 0 else 0)]])
        if nh:
            q = coc.nhun(coc.CHAN[n][1], nh, coc.CHAN[n][0])(q)
        x, yy = 94 + .9 * q[0, 0], 8 + .9 * (q[0, 1] + (-900 * (1 - (1 + z / .30) ** 2) if z < 0 else -26 * float(nay(z, .03, .06))))
        gg, c = g + (60 * z / .3 if z < 0 else 7 * float(rung(z, 5, .10))), 1.0
        if z2 > 0:
            r = np.random.default_rng(70 + i * 3 + j).uniform(-1, 1, 4)
            k = 1 - (1 - min(1, z2 / TUNG)) ** 2
            xa, ya = _X_MU[(n, j)] + 26 * r[1], Y1 + 210 + 120 * r[0]
            x, yy = x + (xa - x) * min(1.25, z2 / TUNG) ** .9, yy + (ya - yy) * k
            z3 = max(0.0, z2 - TUNG)
            yy += 1500 * (z3 - .22 * (1 - np.exp(-z3 / .22)))
            c = 1 + 1.15 * k * (150 / w) ** .5 * (1 - .25 * min(1, z3))
            gg = g + 430 * r[2] * z2 + 18 * np.sin(z2 * 9 + i)
        with T.dat(mt(x, yy, 1.01 * c, gg)):
            D.mu_cu_nhan(T, w * 1.12, THAN if (i + j) % 3 else SON, HOE, t * 7 + i, day=3.4, cao=0 if z >= 0 and z2 <= 0 else 60)


def ve_lop2(T, t):
    b = t / BEAT
    hop = float(nay((b - 107) * BEAT, .07, .09))
    with T.dat(mt(94, 8, .9)):
        for i, n in enumerate(coc.THU_TU):
            nguoi = n in coc.NGUOI
            if n == "but" and b >= 105 or n in ("chu", "truong"):
                continue
            c = coc.CHAN.get(n, (960, 600))
            y = -hop * (130 if n in ("con1", "con2", "nhay") else 56) * (.7 + .3 * np.sin(i * 2.1)) if nguoi and n != "thay" else 0
            nh = coc.nhip_nhun(t, .028, (i % 3) * .05) + .10 * hop if nguoi else 0
            mo = max(float(muot(b - k, -.06, .06) * (1 - muot(b - k, .5, .8))) for k in (104, 105, 106, 107)) if nguoi and 103.8 < b < 108 else 0
            m = mt(0, y)
            with T.dat(m):
                if nguoi:
                    coc.ve_coc(T, n, t, .85 * mo, nh, min_=quay_lop(b).z > 1.5 and n in ("sach", "tra", "thay", "muc"))
                else:
                    coc.roi(n).ve(T, doi=coc.MAU.get(n))
        z = _dan(T, t, 103, 1426, 262)
        if z:                                              # cuộn sách thành máy tính
            with T.dat(z[0]):
                T.da([np.float32([(1338, 196), (1500, 200), (1502, 326), (1330, 326)])], GIAY, **z[1])
                with T.dat(mt(1428, 300, 1, 4)):
                    D.may_tinh(T, 214, DIEP, LUC, 4.2, **z[1])
        z = _dan(T, t, 104, 832, 290)
        if z:                                              # ấm trà thành bình thí nghiệm
            with T.dat(z[0]):
                T.da([np.float32([(792, 262), (872, 262), (872, 336), (792, 336)])], GIAY, **z[1])
                with T.dat(mt(834, 372, 1, -5)):
                    D.binh_cau(T, 150, LUC, t * 9, 4.2, **z[1])
        z = _dan(T, t, 105, 700, 560)
        if z:                                              # ống bút thành kính hiển vi
            with T.dat(z[0], mt(704, 664)):
                D.hien_vi(T, 268, SON, 4.6, **z[1])


def canh_lop2(M, f):
    b, t = f / KH, f / FPS
    s = lac(t, (tg(102), 20, 90), (tg(103), 11), (tg(104), 10), (tg(105), 10), (tg(106), 14), (tg(107), 12))
    r0 = in_xuong(t, tg(102), .14, phong=.5)

    def ve(T, t):
        bb = t / BEAT
        q = quay_lop(bb)
        r = in_xuong(t, tg(102), .14, phong=.5)
        if bb < 102:                                       # đám rước còn ở dưới, tờ tranh mới đang rơi xuống
            ve_ruoc(T, t)
            ve_ten(T, t)
            V.vien(T, bb)
            if not r:
                return
        vut = -1560 * (1 - float(cl((1 + (t - tg(102)) / .14) / .55))) ** 1.7                      # tờ tranh vụt từ trên xuống rồi mới ép vào giấy
        with T.dat(mt(*s), mt(960, 540 + vut, r[0] if r else 1, 3 * (r[0] - 1) if r else 0, tx=960, ty=540), q.m()):
            if bb < 102:
                T.da([np.float32([(-40, -40), (1960, -40), (1960, 1120), (-40, 1120)])], GIAY, int(r[1]))
                for a in ((34, 41, 1886, 60), (34, 1019, 1886, 1038), (34, 41, 53, 1038), (1867, 41, 1886, 1038)):
                    T.hop(*a, THAN, int(r[1]))
            if bb > 107.3:
                ve_troi(T, t)
                T.hop(-400, 0, 2400, 1400, GIAY)
            if bb < 108.2:
                if r and r[1] > 0:
                    with T.dat(mt(94, 8, .9)):
                        coc.lop_hoc(T, t, bo=("chu", "truong"), nh=0, tho=0, cao=int(r[1]))
                else:
                    ve_lop2(T, t)
            ve_mu(T, t)
        with T.dat(mt(*s)):
            for k, w, i, (x, y), W, H, g in VAN2:
                z = in_xuong(t, tg(k), .10)
                if not z or bb > k + 1:
                    continue
                ra_ = float(vao(ramp(bb, k + .60, k + 1.0), 2.2))
                x = x + (1250 if x > 960 else -1250) * ra_
                with T.dat(mt(x, y, z[0], g + 6 * ra_)):
                    if i is None:
                        D.bien(T, w, W, H, (LUC, SON)[k - 104], seed=k, cao=int(z[1] * .7), tuoi=z[2], le=.12)
                    else:
                        la_co(T, 5, 0, -330, 330, t * 7, int(z[1] * .7), z[2])
        if bb >= 102:
            V.vien(T, bb)
    h = [x[1] for x in [r0] + [in_xuong(t, tg(k), .10) for k in (103, 104, 105)] if x and x[1] > 2]

    def giay(t):
        q = quay_lop(t / BEAT)
        q.dx, q.dy = s
        return q.giay(.6)
    nh = any(.60 < b - k < 1 for k in (103, 104, 105))
    return in_khung(M, ve, f, max(14, toc(quay_lop, b), toc_roi(t, tg(102), lau=.14, phong=.5), toc_roi(t, *[tg(k) for k in (103, 104, 105)]), 200 if nh or 101.5 < b < 101.95 else 0, 90 if 105.6 < b < 106.05 or b > 107 else 0), trap=.6, giay=giay, tang=h[:1], bx=(b % 1) * 1.8 - .4, bw=320)


# ---------------------------------------------------------------- 107,4–112: Hoà Lạc
def toa_moi(T, w, h, k, ks=CHAM, cot=5, tang_=5, seed=0, cao=0, tuoi=0, mai=0, day=4.2):
    """Khối nhà mới: mảng phẳng, hàng cửa sổ, mái chéo hoặc bằng. Gốc giữa chân nhà."""
    q = [(-w / 2, 0), (-w / 2, -h), (w / 2, -h * (1 + mai)), (w / 2, 0)]
    D.hinh(T, q, k, day, seed, cao=cao, tuoi=tuoi)
    a, c = w / (cot + .6), h * .92 / (tang_ + .3)
    ds = []
    for i in range(cot):
        for j in range(tang_):
            x, y = -w / 2 + a * (i + .45), -h * .96 + c * (j + .15)
            ds.append(np.float32([(x, y), (x + a * .70, y), (x + a * .70, y + c * .58), (x, y + c * .58)]) + np.random.default_rng(seed * 100 + i * 9 + j).normal(0, .8, (4, 2)).astype(np.float32))
    T.da(ds, ks, cao, tuoi)


Y1 = -1080.0                                               # bức Hoà Lạc nằm ngay phía trên lớp học
TOA = [(108.5, 560, 905, 150, 210, DIEP, CHAM, 4, 6, 0), (109, 1240, 900, 230, 150, SON, DIEP, 7, 4, .12), (109.5, 760, 930, 210, 130, HOE, THAN, 7, 3, 0), (110, 1450, 925, 140, 250, DIEP, LUC, 4, 8, 0), (110.5, 980, 945, 190, 180, DIEP, SON, 6, 5, .10),
       (111, 330, 940, 190, 170, HOE, CHAM, 6, 5, .1), (111, 1660, 945, 170, 150, SON, HOE, 5, 4, 0)]
BAY2 = G.Duong([(-300, 330), (100, 250), (430, 300), (700, 420), (980, 380), (1250, 250), (1560, 230), (1900, 330), (2300, 300)], [30, 30, 31, 32, 33, 35, 38, 42, 46])


def ve_troi(T, t):
    """Trời, núi, chữ và nhà của Hoà Lạc (toạ độ thế giới: y từ Y1 tới Y1 + 1080)."""
    b = t / BEAT
    len_ = 1 - float(ra(ramp(b, 107.6, 108.9), 3))
    with T.dat(mt(0, Y1)):
        T.hop(-200, -300, 2200, 1080, GIAY)
        k = float(lx((b - 108) * BEAT, 2.6, .55))
        with T.dat(mt(1390, 520 + 260 * (1 - k))):
            D.tia_nang(T, 0, 0, 1700, 26, .05 * (b - 108), HOE, 236, .36)
            D.mat_trong(T, [66, 101, 145, 205])
        for i, (x, y, s) in enumerate(((300, 170, 1.1), (930, 120, .8), (1720, 190, 1.0))):
            with T.dat(mt(x + 26 * (b - 108), y)):
                D.may(T, s, DIEP, 4.0, i)
        with T.dat(mt(0, -Y1)):
            ve_mu(T, t, False)
        with T.dat(mt(0, 120 * len_)):
            D.nui(T, [(180, 560), (430, 450), (640, 540), (900, 400), (1180, 520), (1500, 430), (1780, 540)], -80, 2000, 1000, CHAM, 5, 1, kg=DIEP)
        for k, w, x0, x1 in ((109, "HOÀ", 150, 830), (110, "LẠC", 960, 1770)):              # chữ mọc lên sau rặng núi gần
            z = float(lx((b - k + .16) * BEAT, 2.9, .52)) if b > k - .16 else 0
            if z > 0:
                y0, y1 = 336, 800
                q = chu_khoi(w, x0, y0 + 620 * (1 - z), x1, y1 + 620 * (1 - z), seed=k)
                T.da([d + np.float32([10, 12]) for d in q], THAN)
                T.da(q, SON if k == 109 else HOE)
                T.da(sum((G.vien(d.astype(float), 5, i) for i, d in enumerate(q)), []), THAN)
        nang = []
        if b > 109.84:
            z = float(lx((b - 110 + .16) * BEAT, 2.9, .52))
            nang = [d for d in chu_khoi("LẠC", 960, 336 + 620 * (1 - z), 1770, 800 + 620 * (1 - z), seed=110) if d[:, 1].min() > 800 + 620 * (1 - z) - 4]
        P, W, u = BAY2.khuc(float(cong(b, (107.5, 4), (109, 22), (111, 52), (112, 66))), 44, 420, bien=.35, buoc=9, pha=b * 2.8)
        G.rong(T, P, W, u, 44, pha=t * 9, ha=.6, halo=6, chan=(.2, .27, .62, .69))
        with T.dat(mt(0, 240 * len_)):
            D.nui(T, [(60, 760), (330, 690), (600, 790), (870, 720), (1130, 800), (1420, 710), (1700, 780), (1900, 720)], -80, 2000, 1040, LUC, 5, 2, kg=THAN)
        if nang:
            T.da([d + np.float32([5, 6]) for d in nang], THAN)
            T.da(nang, HOE)
            T.da(sum((G.vien(d.astype(float), 5, 9) for d in nang), []), THAN)
        with T.dat(mt(0, 360 * len_)):
            D.nui(T, [(-20, 900), (260, 860), (620, 905), (960, 870), (1330, 910), (1640, 865), (1930, 900)], -120, 2040, 1100, HOE, 5, 3, kg=DA, gach=False)
        for i, (k, x, y, w, h, c, cs, n, m, g) in enumerate(TOA):
            z = float(lx((b - k + .10) * BEAT, 3.6, .46)) if b > k - .10 else 0
            if z > 0:
                with T.dat(mt(x, y, sx=1 / max(.6, z) ** .5, sy=max(.02, z))):
                    toa_moi(T, w, h, c, cs, n, m, i, mai=g)
        for i, x in enumerate((90, 200, 455, 650, 870, 1110, 1345, 1560, 1770, 1850)):       # hàng cây
            z = float(lx((b - 108.6 - i * .22) * BEAT, 3.6, .5)) if b > 108.6 + i * .22 else 0
            if z > 0:
                with T.dat(mt(x, 962 + 8 * (i % 3), 1, sy=max(.05, z) * (.8 + .1 * (i % 3)), sx=.8 + .1 * (i % 3))):
                    D.hinh(T, [(-6, 0), (6, 0), (5, -44), (-5, -44)], DA, 3, i)
                    D.hinh(T, G.tron_kin([(-34, -40), (-40, -74), (-18, -104), (12, -108), (38, -82), (34, -44)], 4), LUC, 4, i)
        T.hop(-200, 985, 2200, 1080, DA)
        T.da([nhat([(-100, 985), (600, 983), (1300, 987), (2100, 984)], 6, 6, 3)], THAN)
        r = in_xuong(t, tg(108), .10, phong=.55)
        if r:                                              # cờ Việt Nhật
            e = float(sss(ramp(b, 108.5, 109.2)))
            x, y, w = 470 + (980 - 470) * e, 200 + (592 - 200) * e, 330 + (104 - 330) * e
            with T.dat(mt(x, y, r[0], tx=x, ty=y)):
                la_co(T, 6, x, y, w, t * 7, int(r[1]), r[2], can=190 * e)


def canh_hoalac(M, f):
    b, t = f / KH, f / FPS
    s = lac(t, *[(tg(k), 10) for k in (109, 110, 111)])

    def ve(T, t):
        with T.dat(mt(*s), mt(960, 540, 1 + .02 * (t / BEAT - 108), tx=960, ty=540), mt(0, 1080)):
            ve_troi(T, t)
            ve_mu(T, t)
        V.vien(T, t / BEAT)
    return in_khung(M, ve, f, 90 if b < 109.6 else 34, giay=skia.Matrix.Translate(-s[0], -1080 - s[1]), bx=(b % 1) * 1.8 - .4, bw=320)


# ---------------------------------------------------------------- 112–122,7: tờ tranh cuối
UC, WC = 50.0, 34.0
# ba dòng tên, mỗi chữ một khối; khe giữa hai chữ là lối cho rồng đi, nên rồng không che chữ nào
TEN_C = [("ĐẠI", 190, 112, 562, 232, THAN), ("HỌC", 700, 112, 1100, 232, THAN), ("QUỐC", 216, 318, 640, 426, HOE), ("GIA", 780, 318, 1074, 426, HOE), ("HÀ", 190, 490, 446, 606, THAN), ("NỘI", 580, 490, 1100, 606, THAN)]
TRIEN = (1618.0, 344.0, 424.0)                             # tâm và cạnh triện
_CR = [(-900, 560), (-420, 620), (-60, 668), (240, 684), (424, 652), (512, 566), (556, 474), (650, 436), (712, 372), (694, 290), (634, 224), (640, 142), (728, 92), (870, 90), (1010, 92), (1108, 104), (1166, 154), (1206, 214)]
RONG_C = G.Duong(_CR, [WC] * len(_CR))
OC = [(150 + 147.6 * i, 118.0) for i in range(12)]          # chỗ của 12 lá cờ
YC, HC = 772.0, 1.78
DEN_C = {7: (1590, 128, 340), 8: (1420, 150, 254), 9: (1712, 150, 254), 10: (1590, 128, 340), 11: (1660, 566, 262)}      # chỗ bung to của các cờ mới


def dau_cuoi(b):
    m = lambda i: float(RONG_C.b[int(i * 30)])
    e = RONG_C.B
    q = float(cong(b, (111.9, m(1.6)), (112.5, m(2.6)), (113, m(4.6)), (114, m(8.2)), (115, m(12.4)), (116, m(15.6)), (117.5, e - .4), (119, e)))
    return q - 1.5 * float(rung((b - 120) * BEAT + .05, 2.6, .16)) * (b > 120)


def _bat(b, x):
    """Triện đóng xuống thì cả hàng cờ nhảy lên một nấc, sóng chạy từ phía triện ra xa."""
    return float(lx((b - 120) * BEAT - abs(x - TRIEN[0]) / 1500 * .09, 3.2, .40))


def can_co(T, x, w, y=YC, cao=0):
    """Cán cờ trồng sẵn, chờ cờ."""
    a = x - w * .62
    T.da([nhat([(a, y - 28), (a, 1012)], 6, 6, int(x), .1, 60)], DA, cao)
    T.da(G.vien(np.array([(a - 3.4, y - 28), (a + 3.4, y - 28), (a + 3.4, 1012), (a - 3.4, 1012)], float), 2.4, 3), THAN, cao)
    D.hinh(T, G.tron_kin([(a, y - 54), (a + 6, y - 38), (a, y - 24), (a - 6, y - 38)], 4), HOE, 2.4, 3, cao=cao)


def ve_co12(T, t, lat=None):
    """Hàng 12 lá cờ dưới chân tranh. lat(i): bề ngang đang lật (0..1) của ô i, None nếu ô đã yên."""
    b = t / BEAT
    noi = []
    for i, (x, w) in enumerate(OC):
        k = CO12[i][0]
        sx = 1.0 if lat is None else lat(i)
        if sx <= 0:
            continue
        e = _bat(b, x)
        y, h = YC - 84 * e, HC - .41 * e
        nhay = -16 * float(nay((b - np.floor(b) - (i % 4) * .06) * BEAT, .05, .07)) if b < 119.9 else 0
        with T.dat(mt(x, 0, sx=sx, sy=1, tx=x)):
            can_co(T, x, w, y)
            if k < 112:
                la_co(T, i, x, y + nhay, w, t * 6 + i * .9, h=h)
        if k >= 112:
            r = in_xuong(t, tg(k), .10, phong=.55)
            if r:
                noi.append((i, x, y, w, h, nhay, r, float(sss(ramp(b, k + (.42 if k != 118 else .30), k + (1.02 if k != 118 else .92))))))
    for i, x, y, w, h, nhay, r, e in noi:                  # cờ mới vẽ sau cùng vì còn đang to
        x0, y0, w0 = DEN_C[i]
        xx, yy, ww = x0 + (x - x0) * e, y0 + (y + nhay - y0) * e - 90 * np.sin(np.pi * e) * (1 if y0 < 500 else 0), w0 + (w - w0) * e
        with T.dat(mt(xx, yy, r[0], tx=xx, ty=yy)):
            la_co(T, i, xx, yy, ww, t * 6 + i * .9, int(r[1]), r[2], h=h)


def _dap_ten(t, k=112.0):
    b = t / BEAT
    r = in_xuong(t, tg(k), .13, phong=.55)
    if not r:
        return None
    p = 1 - .035 * float(nay((b - np.floor(b)) * BEAT, .02, .07)) * (112.9 < b < 116) + .02 * float(rung((b - 120) * BEAT, 6, .08))
    return r, mt(646, 360, r[0] * p, -2.5 * (r[0] - 1) * 3, tx=646, ty=360)


def ve_dai_cuoi(T, t):
    """Tấm hồng điều 1945 làm nền cho dòng QUỐC GIA; rồng bay trên nó, chữ nằm trên rồng."""
    z = _dap_ten(t)
    if z:
        with T.dat(z[1]):
            T.da([D.khoi_go(960, 188, 45, 3.4) + np.float32([645, 360])], SON, int(z[0][1]), z[0][2])


def ve_ten_cuoi(T, t):
    z = _dap_ten(t)
    if z:
        r = z[0]
        with T.dat(z[1]):
            for i, (w, x0, y0, x1, y1, mau) in enumerate(TEN_C):
                ds = chu_khoi(w, x0, y0, x1, y1, seed=i)
                T.vien(ds, THAN if mau == HOE else GIAY, 5 if mau == HOE else 8, int(r[1]))
                T.da(ds, mau, int(r[1]), r[2])


def ve_rong_cuoi(T, t):
    b = t / BEAT
    q = dau_cuoi(b)
    P, W, u = RONG_C.khuc(q, UC, 760, bien=.12, buoc=8.5, pha=b * 2.2)
    if len(P) < 8:
        return
    x = (b - 120) * BEAT
    ha = .5 + .4 * np.sin(b * np.pi) if b < 120 else .62 + .38 * np.exp(-x / .5)
    G.rong(T, P, W, u, UC, pha=t * 9 if b < 120 else tg(120) * 9 + x * 4, chan=(.30, .345, .68, .725), ha=ha, halo=5, vay_cao=1.5, dau_ty=1.85)


O4 = [(116, "MỘT", 0, 0), (117, "TRĂM", 1, 0), (118, "HAI", 0, 1), (119, "MƯƠI", 1, 1)]


def ve_trien(T, t):
    """Bốn miếng son phủ dần cả màn hình, chụm lại thành con triện, lật mặt rồi đóng xuống đúng phách 120."""
    b = t / BEAT
    X, Y, A = TRIEN
    if b >= 120:
        x = t - tg(120)
        with T.dat(mt(X, Y, 1 - .05 * float(rung(x, 6.5, .09)), -5)):
            D.trien(T, A, ("120", "NĂM"), SON, GIAY, 0, int(255 * np.exp(-x / .8)))
        return
    e = float(sss(ramp(b, 119.30, 119.80)))
    p = float(ramp(b, 119.30, 120.0))
    lat = float(np.cos(np.pi * sss(ramp(b, 119.42, 119.80))))
    len_ = float(np.sin(np.pi * p) ** .8) if p > 0 else 0
    cao = int(min(225, 60 * len_ + 200 * p * (1 - p ** 6))) if p > 0 else 0
    z = 1 + .42 * (1 - float(vao(ramp(b, 119.72, 120.0), 2.2))) if p > 0 else 1
    if lat < 0:
        with T.dat(mt(X + (960 - X) * (1 - e), Y + (540 - Y) * (1 - e), sx=max(.02, -lat) * z * (1 + 1.4 * (1 - e)), sy=z * (1 + 1.4 * (1 - e)), g=-5 * e)):
            D.trien(T, A, ("120", "NĂM"), SON, GIAY, cao)
        return
    k = A * .5 / 445                                       # cỡ cuối của một ô (nửa cạnh triện)
    for kk, w, i, j in O4:
        r = in_xuong(t, tg(kk), .11, phong=.5)
        if not r:
            continue
        cx, cy = 960 + (457 if i else -457), 540 + (241 if j else -241)
        W, H = 898.0, 466.0
        # khung ô: từ góc phần tư màn hình co về một phần tư con triện
        qx, qy = X + (.25 if i else -.25) * A * z, Y + (.25 if j else -.25) * A * z
        xx, yy = cx + (qx - cx) * e, cy + (qy - cy) * e
        ww, hh = W + (A * .5 * z - W) * e, H + (A * .5 * z - H) * e
        with T.dat(mt(X + (960 - X) * (1 - e), 0, sx=max(.02, lat), sy=1, tx=X + (960 - X) * (1 - e)), mt(xx, yy, r[0], (-1.4, 1.2, 1.1, -1.3)[O4.index((kk, w, i, j))] * (r[0] - 1) * 4)):
            c = max(int(r[1]), cao)
            T.da([D.khoi_go(W + 10, H + 10, kk, 3.0) * np.float32([ww / W, hh / H])], SON, c, r[2] if not p else 0)
            up = .30 if w in ("MỘT", "TRĂM", "MƯƠI") else .12
            dn = .20 if w == "MỘT" else .08
            T.da(chu_khoi(w, -ww * .43, -hh * .5 + hh * up, ww * .43, hh * .5 - hh * dn, seed=kk), HOE if kk % 2 else DIEP, c, r[2] if not p else 0)


CAU = [(120.5, "TỪNG", THAN), (120.75, "KHẮC", THAN), (121.0, "MỘT.", SON)]
Y_CAU = (852.0, 1011.0)


def ve_cau(T, t):
    """Nửa sau của câu: 120 NĂM, / TỪNG KHẮC MỘT. Ba miếng ván gõ xuống theo ba tiếng mõ."""
    r_ = [be_rong(w) for _, w, _ in CAU]
    r_ = [c - a for a, c in r_]
    le, khe = 30.0, 11.0
    f = (1858 - 62 - 2 * khe - 6 * le) / sum(r_)
    x, (y0, y1) = 62.0, Y_CAU
    for (k, w, mau), a in zip(CAU, r_):
        rong_ = a * f + 2 * le
        r = in_xuong(t, tg(k), .085, phong=.5)
        if r:
            cx, cy = x + rong_ / 2, (y0 + y1) / 2
            with T.dat(mt(cx, cy, r[0], (r[0] - 1) * 5, tx=cx, ty=cy)):
                T.da([D.khoi_go(rong_, y1 - y0, int(k * 4), 2.6) + np.float32([cx, cy])], mau, int(r[1] * .8), r[2])
                T.da(chu_khoi(w, x + le, y0 + 41, x + rong_ - le, y1 - 20, seed=int(k * 4)), DIEP, int(r[1] * .8), 0)
        x += rong_ + khe


def ve_dam(T, t):
    """Dăm gỗ và điệp bắn ra khi triện chạm giấy."""
    x = t - tg(120)
    if not 0 < x < .75:
        return
    r = np.random.default_rng(120)
    for i in range(64):
        g, v, c, w, m = r.uniform(0, 2 * np.pi), r.uniform(.25, 1), r.uniform(9, 24), r.uniform(-1, 1), int(r.integers(4))
        d = 215 + (150 + 1050 * v ** 1.5) * (1 - np.exp(-x / .16))
        k = max(0.0, 1 - (x / (.35 + .4 * v)) ** 2)
        if k > 0:
            with T.dat(mt(TRIEN[0] + d * np.cos(g), TRIEN[1] + d * np.sin(g) * .82 + 700 * x * x, c * k, 900 * w * x + 40 * i)):
                T.da([np.float32([(-1, -.32), (.9, -.5), (1.1, .28), (-.8, .46)])], (SON, HOE, THAN, SON)[m], 40)


def ve_bia(T, t, lat=None):
    """Tờ tranh cuối. Viền vẽ dưới rồng: rồng bay từ ngoài vào và vượt khung; cờ, ván, triện rơi từ phía người xem nên cũng nằm trên viền."""
    b = t / BEAT
    if b >= 120:                                           # hào quang bật ra sau triện
        x = (b - 120) * BEAT
        D.tia_nang(T, TRIEN[0], TRIEN[1], 250 + 2100 * float(ra(x / .30)), 30, .02 + .05 * x, HOE, 232, .30)
    if b > 111.6:
        for i, (x, y, s) in enumerate(((1262, 520, .92), (1770, 600, .8), (1330, 118, .62))):      # mây
            z = float(lx((b - 113 - i * .5) * BEAT, 2.6, .5))
            if z > 0:
                with T.dat(mt(x + 9 * (b - 116), y, max(.02, z))):
                    D.may(T, s, DIEP, 4.0, i)
    ve_dai_cuoi(T, t)
    V.vien(T, b, tren=False)
    if b >= 111.8:
        ve_rong_cuoi(T, t)
    ve_ten_cuoi(T, t)
    ve_co12(T, t, lat)
    if b >= 115.8:
        ve_trien(T, t)
    if b >= 120:
        ve_cau(T, t)
        ve_dam(T, t)


def _gap(b, i):
    """Mức lật của dải tranh i (0: còn là Hoà Lạc, 1: đã thành cờ)."""
    return float(sss(ramp(b, 111.30 + .028 * i, 111.72 + .028 * i)))


def canh_cuoi(M, f):
    b, t = f / KH, f / FPS
    s = lac(t, (tg(112), 22, 90), (tg(114), 9), (tg(115), 10), (tg(116), 15), (tg(117), 15), (tg(118), 15), (tg(119), 17), (tg(120), 30, 80), (tg(120.5), 7, 90), (tg(120.75), 7, 90), (tg(121), 9, 90))
    gap = b < 112.1

    def lat(i):
        c = -np.cos(np.pi * _gap(b, i))
        return max(0.0, c)

    def ve(T, t):
        with T.dat(mt(*s)):
            ve_bia(T, t, lat if gap else None)
            V.vien_tren(T, t / BEAT)
    h = [in_xuong(t, tg(112), .13, phong=.55)] + [in_xuong(t, tg(k), .10) for k in (114, 115, 116, 117, 118, 119)]
    h = [x[1] for x in h if x and x[1] > 2]
    if 119.3 < b < 120:
        h = [110, 200]
    v = max(20, toc_roi(t, tg(112), lau=.13, phong=.55), toc_roi(t, *[tg(k) for k in (114, 115, 116, 117, 118, 119)]), 110 if 119.3 < b < 120 else 0, 60 if 120 <= b < 121 else 0)
    if b > 121.3:
        v = 12
    im = in_khung(M, ve, f, v, giay=skia.Matrix.Translate(-s[0], -s[1]), tang=h[:2], bx=(b % 1) * 1.8 - .4 if b < 120 else -.35 + (b - 120) * .62, bw=340 if b < 120 else 420, uot=.30 if b < 120 else .44)
    if gap:
        im = _lat_tranh(M, im, f, b)
    return im


def _lat_tranh(M, B, f, b):
    """Bức Hoà Lạc rã thành 12 dải, mỗi dải lật và co xuống thành một lá cờ."""
    A = canh_hoalac(M, f)
    k = M.k
    o = B.astype(np.float32)
    bong = np.zeros(B.shape[:2], np.float32)
    lop = []
    for i, (x, w) in enumerate(OC):
        e = _gap(b, i)
        c = np.cos(np.pi * e)
        if c <= .02:
            continue
        xa, xb = 53 + 151.17 * i, 53 + 151.17 * (i + 1)
        m = 2 * e if e < .5 else 1.0                       # nửa đầu đã co gần xong
        g = m * m * (3 - 2 * m)
        x0, x1 = xa + (x - w * .5 - xa) * g, xb + (x + w * .5 - xb) * g
        y0, y1 = 60 + (YC - 60) * g, 1020 + (YC + 226 - 1020) * g
        cx, ww = (x0 + x1) / 2, (x1 - x0) * c
        r = [int(round(v * k)) for v in (cx - ww / 2, y0, cx + ww / 2, y1)]
        if r[2] - r[0] < 2 or r[3] - r[1] < 2:
            continue
        d = cv2.resize(A[int(60 * k):int(1020 * k), int(xa * k):int(xb * k)], (r[2] - r[0], r[3] - r[1]), interpolation=cv2.INTER_AREA).astype(np.float32) * (.50 + .50 * c)
        lop.append((r, d, e))
        if e > .02:
            bong[max(0, r[1] + int(26 * k)):r[3] + int(26 * k), max(0, r[0] + int(18 * k)):r[2] + int(18 * k)] = 1
    if bong.any():
        o *= 1 - .42 * cv2.GaussianBlur(bong, (0, 0), 14 * k)[..., None]
    for r, d, e in lop:
        o[r[1]:r[3], r[0]:r[2]] = d
    return np.clip(o + .5, 0, 255).astype(np.uint8)


def khung(M, f):
    b = f / KH
    if b < 92:
        return canh_rong(M, f)
    if b < 96:
        return canh_ten(M, f)
    if b < 101.55:
        return canh_ruoc(M, f)
    if b < 108.2:
        return canh_lop2(M, f)
    if b < 111.32:
        return canh_hoalac(M, f)
    return canh_cuoi(M, f)
