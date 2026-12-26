"""Phách 59–87: tấm ván đêm. Lớp học trong rừng quanh ngọn đèn, đèn hoá trăng, đất hoá nước, cá chép vượt thác tới cổng."""

import numpy as np

import coc
import do_vat as D
import long_ngu as G
import toa_nha as N
import vien_khac as V
from chung import khac_dem, lac, tg
from dong import cong, lx, muot, nay, ra, ramp, ss, sss, vao
from may_in import CHAM, DA, DIEP, GIAY, HOE, LUC, SON, THAN
from nhip import BEAT, FPS, KH
from ve import Tam, chu_khoi, mt, nhat

CUA = 6                                                    # mã riêng: ô cửa nhìn sang ban ngày


class TamDem(Tam):
    """Bảng mực trên ván: than và giấy = gỗ chưa khắc; các màu khác = chỗ đã khắc."""
    B = {GIAY: 0, SON: SON, HOE: HOE, LUC: LUC, CHAM: CHAM, DIEP: DIEP, THAN: 0, DA: DA}

    def da(s, ds, k, cao=0, tuoi=0, tho=False):
        super().da(ds, k if tho else s.B[k], 0, 0)

    def vien(s, ds, k, day, cao=0, tuoi=0):
        super().vien(ds, s.B[k], day, 0, 0)

    def hop(s, x0, y0, x1, y1, k, cao=0, tuoi=0):
        super().hop(x0, y0, x1, y1, s.B[k])

    def tron(s, x, y, r, k, cao=0, tuoi=0):
        super().tron(x, y, r, s.B[k])


# ---------------------------------------------------------------- rừng
TRE = [(95, 1010, 46, 40, 3, .82), (250, 1190, -30, 30, 8, .70), (395, 1120, 26, 24, 5, .62), (1540, 1140, -26, 24, 21, .62), (1690, 1200, 36, 32, 13, .72), (1835, 1040, -48, 42, 17, .84),
       (560, 1260, 18, 18, 34, .52), (1370, 1260, -20, 18, 37, .52)]
DEN = (960.0, 736.0)


def _mai(T):
    """Mái lán lợp lá, hai cột tre."""
    for x in (430, 1490):
        D.hinh(T, [(x - 11, 360), (x + 11, 360), (x + 11, 850), (x - 11, 850)], LUC, 4, 1)
        for y in (480, 600, 720):
            D.ke(T, [(x - 13, y), (x + 13, y)], 5, None, THAN, 2)
    q = np.array([(300, 410), (520, 262), (1400, 262), (1620, 410), (1500, 398), (960, 384), (420, 398)], float)
    D.hinh(T, G.tron_kin(q, 1), DA, 0)
    for j in range(5):
        s = (j + .55) / 5
        y, x0, x1 = 262 + 140 * s, 520 - 215 * s, 1400 + 215 * s
        z = np.linspace(x0, x1, int((x1 - x0) / 17))
        r = np.random.default_rng(50 + j)
        p = np.stack([z, y + (np.arange(len(z)) % 2) * 17 + r.uniform(-3, 3, len(z)) - 14 * np.sin((z - 300) / 1320 * np.pi) * s], 1)
        D.ke(T, p, 4.6, None, THAN, 30 + j, buoc=10)


NGUOI = [("thay", 560, 812, .86, False), ("sach", 1452, 806, .66, True), ("ngoi", 1318, 822, .84, True), ("doc", 1150, 846, .74, True), ("con1", 812, 838, .82, False)]


def _nguoi(T, t, b, mo):
    for i, (ten, x, y, s, lat) in enumerate(NGUOI):
        with coc.dat_coc(T, ten, x, y, s, lat):
            coc.ve_coc(T, ten, t, mo * (.75 + .25 * np.sin(i * 2)), coc.nhip_nhun(t, .016, (i % 3) * .08), doi={**coc.MAU.get(ten, {}), "den": GIAY, **({"do": SON} if ten == "con1" else {})}, vien=(DA, 3.4 / s))


def _lua(k, pha):
    """Ngọn lửa (k = 0) tới vầng trăng (k = 1), cùng số đỉnh, bán kính đơn vị."""
    g = np.linspace(0, 2 * np.pi, 49)[:-1]
    x, y = np.sin(g), -np.cos(g)
    r = 1 + .08 * np.sin(pha * 3.1)
    nh = np.where(y < 0, np.abs(x) ** 1.0 * (1 + y * .55), np.abs(x))
    xl = np.sign(x) * nh * .62 + .16 * np.sin(pha * 2.3) * np.maximum(0, -y) ** 2
    yl = np.where(y < 0, y * 1.75 * r, y * .75)
    return np.stack([xl * (1 - k) + x * k, yl * (1 - k) + y * k], 1)


def _mua(n, seed, m):
    return np.random.default_rng(seed).uniform(0, 1, (n, m))


DOM = _mua(90, 65, 6)


def cam_dem(b):
    """Máy ngẩng lên từ lớp học tới bầu trời."""
    return 1330 * float(sss(ramp(b, 66.7, 71.3)))


def den_dem(b):
    """Vị trí ngọn đèn/trăng trên màn hình, bán kính, mức hoá trăng."""
    k = float(sss(ramp(b, 66.6, 70.8)))
    p = np.array([DEN[0], DEN[1] - 172]) * (1 - k) + np.array([960.0, 318.0]) * k
    p[1] -= 90 * np.sin(np.pi * k)
    return p, 27 + (128 - 27) * float(sss(ramp(b, 67.2, 71.4))), float(sss(ramp(b, 68.2, 70.8)))


def chay(b):
    """Độ sáng đèn: tắt trước phách 60, bùng lên đúng 60, sáng hẳn ở SÁNG (66)."""
    x = (b - 60) * BEAT
    s = 0 if x < 0 else 1 - np.exp(-x / .05) + .55 * np.exp(-x / .16)
    r = np.random.default_rng(int(b * 22 / 3))
    return float(s * (1 + .05 * np.sin(b * 9.1) + .035 * np.sin(b * 23) + .02 * r.normal()) * (1 + .40 * lx((b - 66) * BEAT, 2.2, .5)))


# 75–76: vầng trăng tơi ra thành vạch sáng rồi đổ xuống, máy vút từ mặt ao lên lòng thác
KEO, DA_KEO, TAT = 2100.0, 6040.0, .16                     # quãng vút (điểm ảnh), tốc độ dư lúc chạm phách 76 (điểm ảnh/phách), thời gian hãm (phách)


def keo(b):
    """Quãng máy đã vút khỏi mặt ao, nhanh dần, tới phách 76 thì nhập vào đà của thác."""
    return KEO * float(vao(ramp(b, 75.0, 76.0), 3.0))


def _trang_do(T, b, c, r):
    """Mặt trăng xẻ thành những dải dọc; mỗi dải tuột xuống, dài ra, thon lại và toả sang hai bên."""
    rg = np.random.default_rng(75)
    n, ds = 38, []
    for i in range(n):
        u0, u1 = 2 * i / n - 1, 2 * (i + 1) / n - 1
        u = (u0 + u1) / 2
        z = b - 75.04 - .20 * rg.uniform() - .10 * abs(u)
        day, cham_ = rg.uniform(5, 13), .10 + .12 * rg.uniform()
        h0, h1 = (r * np.sqrt(max(0.0, 1 - v * v)) for v in (u0, u1))
        duoi, tren = (g_ * max(0.0, z - tre) ** 2.2 for tre, g_ in ((0, 3900), (cham_, 5200)))
        m = float(ss(ramp(z, -.10, .22)))
        q = np.linspace(0, 1, 26) ** 1.7
        w = (r / n * 1.12) * (1 - m) + m * day * .5 * np.sin(np.pi * np.clip(q ** .8, 0, 1)) ** .9
        x = c[0] + u * r * (1 + float(ss(ramp(z, .04, .72))) * (1.6 + 4.8 * q ** .5))
        h0, h1 = ((h0 + h1) / 2 + d * (1 - m) for d in ((h0 - h1) / 2, (h1 - h0) / 2))              # hai mép dải theo cung tròn, tơi ra rồi thì ngang nhau
        ys = [(c[1] - h + tren) * (1 - q) + (c[1] + h + duoi) * q for h in (h0, h1)]
        ds.append(np.vstack([np.stack([x - w, ys[0]], 1), np.stack([x + w, ys[1]], 1)[::-1]]).astype(np.float32))
    T.da(ds, HOE)


CHU1 = [(60, "TRƯỜNG", 0), (61, "VÀO", 1), (62, "RỪNG", 2)]
CHU2 = [(64, "CHỮ", 0), (65, "VẪN", 1), (66, "SÁNG", 2)]


def _dong(T, t, ws, x0, x1, y0, y1, dy, cach=(260, 260)):
    """Cả dòng chia sẵn chỗ; mỗi từ khắc vào đúng phách của mình. cach: khoảng trống sau từng từ, chỉnh theo mắt."""
    from ve import be_rong
    r = [be_rong(w) for _, w, _ in ws]
    r = [b - a for a, b in r]
    f = (x1 - x0) / (sum(r) + sum(cach))
    x = x0
    for (k, w, i), a, c in zip(ws, r, (*cach, 0)):
        z = t - tg(k)
        if z >= 0:
            s = 1 + .22 * float(1 - lx(z, 4.2, .5))
            cx, cy = x + a * f / 2, (y0 + y1) / 2
            with T.dat(mt(cx, cy + dy, s, tx=cx, ty=cy)):
                T.da(chu_khoi(w, x, y0, x + a * f, y1, seed=k), HOE)
        x += (a + c) * f


def ve_rung(T, t):
    b = t / BEAT
    dy = cam_dem(b)
    p, r, k = den_dem(b)
    if dy < 1290:
        for x, h, ng, day, seed, sau in TRE:
            with T.dat(mt(x, 1050 + dy * (1.10 - .35 * (1 - sau)), 1.0)):
                D.tre(T, h * 1.0, day, ng, LUC, seed, t * 1.5 + seed, la=11, dn=3.4)
        with T.dat(mt(0, dy)):
            _mai(T)
            D.hinh(T, [(720, 736), (1200, 736), (1228, 766), (692, 766)], DA, 0)
            for x in (734, 1186):
                D.hinh(T, [(x - 11, 766), (x + 11, 766), (x + 8, 836), (x - 8, 836)], DA, 0)
            D.ke(T, [(120, 852), (520, 846), (960, 855), (1400, 847), (1800, 853)], 5, None, DA, 4)
            mo = max(float(muot(b, a - .1, a + .06) * (1 - muot(b, a + .5, a + .8))) for a in (64, 65, 66)) if 63.5 < b < 67 else 0
            _nguoi(T, t, b, mo)
            with T.dat(mt(*DEN)):
                D.den_dau(T, 1.32, 0, t * 6, cao=-1)
    _dong(T, t, CHU1, 250, 1670, 104, 214, dy)
    _dong(T, t, CHU2, 292, 1452, 886, 1000, dy, cach=(205, 345)) if b >= 64 else None
    if b > 71.0 - 3 and keo(b) < 900:
        with T.dat(mt(0, keo(b))):
            ve_nuoc(T, t, b)
    if b > 75:
        _dong_nuoc(T, b, keo(b) - KEO)
    if b >= 60 - 1e-6:                                                                   # lửa hoá trăng
        c = p + np.array([0, 0])
        if k > .02:
            for i, (a, kk) in enumerate(((1.42, CHAM), (1.22, HOE))):
                v = float(sss(ramp(b, 69.4 + i * .4, 71.2 + i * .4)))
                vo = float(ramp(b, 75.0 - .06 * i, 75.42 - .06 * i))                     # trăng vỡ: hai vành nở ra rồi tan
                if v > 0 and vo < 1:
                    R, d = r * (1 + (a - 1) * v) * (1 + 1.1 * float(ra(vo, 2))), 5 * (1 - vo)
                    T.da([D.vong(c[0], c[1], R + 1 + d, n=64).astype(np.float32), D.vong(c[0], c[1], R + 1 - d, n=64).astype(np.float32)], kk)
        if b < 74.94:
            T.da([(_lua(k, t * 6) * r + c).astype(np.float32)], HOE)
        else:
            _trang_do(T, b, c, r)
    # đom đóm: dăm khắc bay lên thành ánh sáng
    for i, a in enumerate(DOM):
        x = b - 62.5 - a[0] * 6.5
        if x < 0 or b > 74.5:
            continue
        s = min(1, x / .5) * float(1 - ramp(b, 71.5, 74.0))
        yy = 930 - x * (70 + 90 * a[1]) + 24 * np.sin(x * 1.3 + a[2] * 6) + dy * (.35 + .3 * a[4])
        xx = 160 + 1600 * a[3] + 40 * np.sin(x * .9 + a[2] * 9)
        nh = .55 + .45 * np.sin(x * 5 + a[5] * 9)
        if 60 < yy < 1020:
            T.da([D.vong(xx, yy, (2.2 + 3.0 * a[4]) * s * (.6 + .4 * nh), n=8).astype(np.float32)], HOE)


# ---------------------------------------------------------------- nước và cá
def ve_nuoc(T, t, b):
    y = 1150 - 500 * float(sss(ramp(b, 68.6, 72.0)))
    if y > 1080:
        return
    D.song_vay(T, -60, 1980, y, 1100, 104, t * 2.1, GIAY, CHAM, nen=False, day=.075, vong_=3, nhap=8)
    k = float(sss(ramp(b, 70.6, 72.4)))
    for i in range(9):                                                                   # bóng trăng vỡ trên sóng
        yy = 742 + i * 34
        w = (128 * np.sqrt(max(0.0, 1 - ((i - 3.6) / 5.2) ** 2)) + 6) * k
        xx = 960 + 20 * np.sin(t * 3.0 + i * 1.3)
        q = np.array([(xx - w, yy), (xx - w * .3, yy + 5 * np.sin(t * 4 + i)), (xx + w * .4, yy - 5 * np.sin(t * 4 + i * 2)), (xx + w, yy)])
        T.da([nhat(q, lambda s: 14 * np.sin(np.pi * np.clip(s, 0.02, .98)) ** .6 * k + .5, seed=i, lac=.1, buoc=14)], HOE)
    if b > 71.4:                                                                         # cá chép trông trăng
        C = G.tron_ho([(2350, 1120), (1900, 1000), (1560, 860), (1240, 905), (900, 960), (600, 900), (470, 740), (560, 590), (740, 520), (900, 470), (1010, 330)], 24)
        d = np.r_[0, np.cumsum(np.hypot(*np.diff(C, axis=0).T))]
        q = cong(b, (71.4, 300), (72.4, 1000), (73.4, 1650), (74.4, 2130), (75.3, 2240), (76, 2300))
        P = G.theo_duong(C, float(q), 470, 150, bien=26, buoc=430, pha=t * 9)
        G.ca(T, P, 82, t * 9, 1, (DIEP, DIEP))


def _dong_nuoc(T, b, y, seed=7, tu=0):
    """Thác: những vạch dọc lượn, chảy xuống; y là quãng đường máy đã lên."""
    r = np.random.default_rng(seed)
    ds = {CHAM: [], DIEP: []}
    for i in range(118):
        x = 70 + 1780 * (i + r.uniform(-.3, .3)) / 117
        v, L, p0, a, w, kk = r.uniform(.9, 1.5), r.uniform(240, 700), r.uniform(0, 1), r.uniform(6, 22), r.uniform(4, 13), r.uniform()
        chu_ky = 1080 + L + 240
        yy = (y * v + p0 * chu_ky) % chu_ky - L - 60 if y > 0 else y * v + p0 * chu_ky - L - 60        # trước phách 76: nước từ trên ập xuống
        s = np.linspace(0, 1, 9)
        yv = yy + s * L
        xv = x + a * np.sin(yv / 120 + i + b * 2) + 30 * np.exp(-((x - 960) / 260) ** 2) * np.sign(x - 960 + .1) * np.exp(-((yv - 560) / 260) ** 2)
        ds[CHAM if kk < .68 else DIEP].append(nhat(np.stack([xv, yv], 1), lambda z, w=w: w * np.sin(np.pi * np.clip(z, .02, .98)) ** .7, seed=i, lac=.15, buoc=46))
    for k, d in ds.items():
        T.da(d, k)


def _bot(T, y, b, n=15, seed=4):
    """Bọt cuộn xoắn ốc hai bên vách, trôi xuống."""
    r = np.random.default_rng(seed)
    hien = float(ss(ramp(b, 76.12, 76.6)))
    if hien <= 0:
        return
    for i in range(n):
        ck = 1500
        yy = (y + r.uniform(0, ck)) % ck - 200
        x = (r.uniform(20, 300) if i % 2 else 1920 - r.uniform(20, 300))
        R = r.uniform(46, 120)
        g = np.linspace(0, 11, 34)
        d = 1 if i % 2 else -1
        q = np.stack([x + d * R * np.exp(-.17 * g) * np.cos(g + b * 1.2 + i), yy + R * np.exp(-.17 * g) * np.sin(g + b * 1.2 + i)], 1)
        T.da([nhat(q, R * .13 * hien, R * .05 * hien, i, .15, 12)], DIEP)
        q = np.stack([x + d * R * 1.32 * np.exp(-.06 * g[:12]) * np.cos(g[:12] * .4 + b * 1.2 + i), yy + R * 1.32 * np.exp(-.06 * g[:12]) * np.sin(g[:12] * .4 + b * 1.2 + i)], 1)
        T.da([nhat(q, R * .09 * hien, R * .03 * hien, i + 50, .15, 12)], CHAM)


NHAY = [77, 78, 79, 80, 81, 81.5, 82, 82.5, 83, 83.5, 84, 84.25, 84.5, 84.75, 85, 85.25, 85.5]


def len_thac(b):
    """Quãng đường máy quay đã lên thác (điểm ảnh): mỗi cú quẫy một đoạn, mỗi lúc một nhanh."""
    y = 260 * (b - 76) + DA_KEO * TAT * (1 - np.exp(-(b - 76) / TAT))
    for k in NHAY:
        x = (b - k) * BEAT
        if x > 0:
            y += (330 + 34 * (k - 77)) * float(1 - np.exp(-x / .10) * (1 + x / .10))
    return y


CHU3 = [(82, "VƯỢT", (112, 318, 800, 640)), (83, "VŨ", (1126, 172, 1560, 402)), (84, "MÔN", (1126, 566, 1812, 812))]
TROI_GO = .15                                              # thớ gỗ trôi chậm hơn nước bao nhiêu
YC = 5400.0
SC = 3.05                                                  # cỡ cổng khi cá treo trước vòm


def cua_man(b):
    """Vị trí chân cổng trên màn hình, độ phóng."""
    k = float(ra(ramp(b, 84.75, 86.0), 2.6))
    z = 1 + .035 * float(ramp(b, 86, 87)) + .10 * float(vao(ramp(b, 86.62, 87.0), 2.2))
    return -420 + (1035 + 420) * k, SC * z


def ca_man(b):
    """Cá trên màn hình: gốc đầu cá, hướng (độ)."""
    quay = 0.0
    y, x = 640.0, 960.0
    for i, k in enumerate(NHAY):
        z = (b - k) * BEAT
        if z > 0:
            y -= 120 * float(nay(z, .07, .16))
            quay += (1 if i % 2 else -1) * 15 * float(nay(z, .05, .14))
            x += (1 if i % 2 else -1) * 70 * float(nay(z, .08, .22))
    k = float(ra(ramp(b, 85.4, 86.0), 2.2))
    y = y * (1 - k) + 452 * k
    x = x * (1 - k) + 960 * k
    y += 1080 * (1 - float(ra(ramp(b, 76, 77), 2.4))) - 16 * float(ramp(b, 86, 86.8))
    v = float(vao(ramp(b, 86.60, 86.98), 1.8))
    return x, y * (1 - v) + 560 * v, quay * (1 - k), 1 - .90 * v


def ve_thac(T, t):
    b = t / BEAT
    y = len_thac(b)
    lang = float(ss(ramp(b, 85.5, 86.0)))
    if lang < 1:
        with T.dat(mt(0, 1500 * lang)):
            _dong_nuoc(T, b, y)
            _bot(T, y, b)
    for k, w, (x0, y0, x1, y1) in CHU3:                                                    # chữ kẹp hai bên cá, trôi nhẹ theo mỗi cú quẫy rồi bị thác cuốn đi
        z = (b - k) * BEAT
        if z >= 0 and b < 85.9:
            dy = (len_thac(b) - len_thac(k)) * .045 + 1500 * float(vao(ramp(b, 84.72, 85.5), 2.2))
            s = 1 + .3 * float(1 - lx(z, 4.2, .5))
            cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
            if cy + dy < 1500:
                with T.dat(mt(cx, cy + dy, s, tx=cx, ty=cy)):
                    q = chu_khoi(w, x0, y0, x1, y1, seed=k)
                    T.vien(q, GIAY, 40)
                    T.da(q, GIAY)
                    T.da(q, HOE)
    yc, z = cua_man(b)
    if yc > -400:
        with T.dat(mt(960, yc + 46 * (z - SC), z)):
            F = np.float32([1, -1])
            for ban in ("them", "canh", "cong", "maicanh", "maicong"):
                for k, ds in N.tang()[ban]:
                    if k == THAN:
                        T.da([d * F for d in ds], DA)
                    elif k in (LUC, SON):
                        T.da([d * F for d in ds], k)
                    elif k == DIEP and ban in ("cong", "canh"):
                        T.da([d * F for d in ds], DIEP) if ban == "cong" else None
                    else:
                        T.da([d * F for d in ds], GIAY)
    if b > 84.9:                                                                         # giọt nước treo giữa không
        r = np.random.default_rng(9)
        s0 = float(ra(ramp(b, 85.4, 86.0), 2))
        for i in range(70):
            a, d, c = r.uniform(-2.7, -.4), r.uniform(120, 760), r.uniform(4, 15)
            roi_ = 46 * float(ramp(b, 86, 87)) * r.uniform(.4, 1.4)
            px, py = 960 + np.cos(a) * d * s0, 800 + np.sin(a) * d * .95 * s0 + roi_
            q = G.tron_kin([(px, py - c * 1.7), (px + c * .8, py + c * .3), (px, py + c), (px - c * .8, py + c * .3)], 4)
            T.da([q.astype(np.float32)], DIEP if i % 3 else HOE)
    ve_ca(T, t)
    if yc > -400:                                                                        # phía trong vòm là ban ngày: vẽ sau cùng, đè lên phần cá đã qua
        with T.dat(mt(960, yc + 46 * (z - SC), z)):
            F = np.float32([1, -1])
            T.da([N.cong_vom(0, 46, 86, 218, 40).astype(np.float32) * F], CUA, tho=True)
            T.vien([N.cong_vom(0, 46, 89, 218, 40).astype(np.float32) * F], HOE, 3)


def pha_ca(b):
    """Pha uốn thân: mỗi tiếng trống một nhát quẫy (nửa vòng, đổi bên), giữa hai nhát chỉ lượn nhẹ."""
    c = min(b, 85.75)
    p = 5.0 * (c - 76) * BEAT + .7 * (b - c)
    for k in NHAY:
        x = (c - k) * BEAT
        if x > 0:
            p += np.pi * float(1 - np.exp(-x / .085) * (1 + x / .085))
    return p


def ve_ca(T, t):
    """Con cá đang vượt thác (cùng hình học cho ván đêm và tờ ban ngày)."""
    b = t / BEAT
    lang = float(ss(ramp(b, 85.5, 86.0)))
    x, yy, g, s = ca_man(b)
    pha = pha_ca(b)
    P = G.song((x, yy), -90 + g, 560 * s, 170, bien=(40 + 26 * float(ramp(b, 78, 85))) * (1 - .55 * lang) * s, so=1.05, pha=pha)
    G.ca(T, P, 92 * s, pha - 1.1, 1, (DIEP, DIEP))


# ---------------------------------------------------------------- in một khung
def _tron_mau(a, b, k):
    A, B = (np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float) for h in (a, b))
    c = A + (B - A) * k
    return "#" + "".join(f"{int(round(v)):02X}" for v in c)


def khung(M, f, ngay=None):
    """ngay: hàm(f) -> khung ban ngày nhìn qua vòm cổng (phách 85–87)."""
    b, t = f / KH, f / FPS
    s = lac(t, (tg(59), 16, 90), (tg(60), 5), (tg(66), 6), *[(tg(k), 7) for k in (78, 80, 82, 83, 84)], (tg(85), 9))
    import skia
    if b < 76:
        p, r, k = den_dem(b)
        c = chay(b)
        trang = float(sss(ramp(b, 68.5, 71.5)))
        mau = _tron_mau("#FFB05A", "#C9DBF5", trang)
        v = float(ss(ramp(b, 75.1, 76)))                                                  # trăng tan vào ánh sáng đầu thác
        den = [(p[0], p[1] + (60 - p[1]) * v, 150 + 210 * trang + 60 * v, _tron_mau(mau, "#9DB8E8", v), (4.3 * c * (1 - trang) + 3.4 * trang), 400 + 460 * trang + 240 * v)]
        if trang < 1:
            den.append((960, 640, 420, "#FF9A48", .55 * c * (1 - trang), 900))
        if b < 60.3:                                                                     # trước khi có đèn: chỉ vạch 1965 le lói
            den.append((1800, 960, 120, "#FFB05A", 1.1 * float(1 - ramp(b, 60, 60.3)), 260))
        ban = {HOE: (_tron_mau(_tron_mau("#FFB648", "#FFF0C4", trang), "#FFD27A", v), .80 + .5 * float(lx((b - 66) * BEAT, 2, .6)) * (1 - trang))}
        nen = .018 + .035 * float(ramp(b, 59.9, 60.2))

        def ve(T, t):
            with T.dat(mt(*s)):
                bb = t / BEAT
                if bb >= 59.98:
                    ve_rung(T, t)
                V.vien_dem(T, bb)
        nhanh = 16 + 60 * float(nay((b % 1) * BEAT, .01, .04)) + 40 * float(np.sin(np.pi * ramp(b, 66.7, 71.3))) + 330 * float(ramp(b, 75.0, 76.0)) ** 2
    else:
        lang = float(ss(ramp(b, 85.3, 86.0)))
        x, yy, _, _ = ca_man(b)
        den = [(x, yy - 60 - 150 * (1 - lang), 260, "#C4D8F6", 3.3 * (1 - .55 * lang), 760), (960, 60, 420, "#9DB8E8", 1.2 + 2.2 * np.exp(-(b - 76) / .45), 1100)]
        yc, z = cua_man(b)
        if b > 84.8:
            den.append((960, yc - 170 * z, 240, "#FFDFA0", 5.2 * float(ramp(b, 84.8, 86)) * (1 + 2.6 * float(vao(ramp(b, 86.6, 87), 2))), 620 + 700 * float(vao(ramp(b, 86.6, 87), 2))))
        ban = {HOE: ("#FFD27A", .95), CUA: ("#F6E6C2", 1.0)}
        nen = .035

        def ve(T, t):
            with T.dat(mt(*s)):
                ve_thac(T, t)
                V.vien_dem(T, t / BEAT)
        nhanh = (60 if b < 85.5 else 18 if b < 86.55 else 60) + 300 * np.exp(-(b - 76) / TAT)
    go = _tron_mau("#DDA05F", "#B9C3CF", float(sss(ramp(b, 69, 72))))
    im = khac_dem(M, lambda T, t: ve(TamDem(T.c, T.a), t), f, nhanh, trap=.6, den=den, ban=ban, go=go, nen=nen, bong=.42, vig=.62,
                  mau={SON: "#C24A22", LUC: "#5F7F4B", DIEP: "#F2DDB2" if b < 70 else "#E9EEF2", CHAM: "#5E86B8", DA: "#D9964F" if b < 70 else "#A9B6C6"},
                  giay=lambda t: skia.Matrix.Translate(0, -cam_dem(t / BEAT) * .5 - keo(t / BEAT) * TROI_GO - s[1]) if b < 76 else skia.Matrix.Translate(0, -cam_dem(76) * .5 - (KEO + len_thac(min(t / BEAT, 86))) * TROI_GO))
    if b > 84.7 and ngay is not None:
        m = M.mat(CUA)[..., None]
        if m.max() > 0:
            n = ngay(f).astype(np.float32)
            im = np.clip(im * (1 - m) + n * m + .5, 0, 255).astype(np.uint8)
    return im
