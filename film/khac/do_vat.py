"""Đạo cụ vẽ theo lối tranh khắc: mảng màu phẳng, viền nét dao. Mỗi hình có gốc riêng, đặt bằng T.dat(mt(...))."""
import functools

import numpy as np

from long_ngu import _loc, dai, tron_ho, tron_kin, vien
from may_in import CHAM, DA, DIEP, GIAY, HOE, LUC, SON, THAN
from ve import be_rong, chu_khoi, chu_poly, do_hoa, nhat

TAU = 2 * np.pi


def hinh(T, q, k, day=4.0, seed=0, vk=THAN, cao=0, tuoi=0):
    q = np.asarray(q, np.float32)
    T.da([q], k, cao, tuoi)
    if day > 0:
        T.da(vien(q.astype(float), day, seed), vk, cao, tuoi)


def ke(T, p, day=4.0, day1=None, k=THAN, seed=0, cao=0, tuoi=0, lac=.2, buoc=20):
    T.da([nhat(p, day, day1, seed, lac, buoc)], k, cao, tuoi)


def vong(x, y, r, ry=None, n=40, a0=0.0, a1=TAU):
    g = np.linspace(a0, a1, n, endpoint=a1 - a0 < TAU - 1e-6)
    return np.stack([x + r * np.cos(g), y + (r if ry is None else ry) * np.sin(g)], 1)


@functools.lru_cache(512)
def khoi_go(w, h, seed=0, lech=5.0):
    """Miếng ván chữ nhật tâm (0, 0), mép gọt tay."""
    r = np.random.default_rng(seed)
    p = np.array([(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)], float) + r.normal(0, lech, (4, 2))
    q = []
    for a, b in zip(p, np.roll(p, -1, 0)):
        n = max(2, int(np.hypot(*(b - a)) / 34))
        t = (b - a) / np.hypot(*(b - a))
        for i in range(n):
            q.append(a + (b - a) * i / n + np.array([-t[1], t[0]]) * (r.normal(0, lech * .34) if i else 0))
    return np.array(q, np.float32)


def bien(T, s, w, h, k=SON, kc=GIAY, vien_=0.0, seed=0, cao=0, tuoi=0, le=.12, gian=.02):
    """Ván màu có chữ khoét thủng, tâm (0, 0). s: chữ một dòng, hoặc danh sách dòng."""
    q = khoi_go(w, h, seed)
    T.da([q], k, cao, tuoi)
    if vien_:
        T.da(vien(q.astype(float), vien_, seed), THAN, cao, tuoi)
    ds = [s] if isinstance(s, str) else s
    n = len(ds)
    H = do_hoa() / 1000
    b = h * (1 - 2 * le) / n
    co = min([b * .66 / H] + [w * (1 - 2 * le * h / w) / ((be_rong(x, "Protest", gian)[1] - be_rong(x, "Protest", gian)[0]) / 1000) for x in ds])
    for i, x in enumerate(ds):
        y = -h / 2 + h * le + b * (i + .5) + co * H / 2 + b * .03
        T.da(chu_poly(x, 0, y, co, gian=gian, seed=seed + i), kc, cao, tuoi)


def _vanh(a, c, n=96):
    return [vong(0, 0, c, n=n).astype(np.float32), vong(0, 0, a, n=n).astype(np.float32)]


def _tia_quanh(m, w, n, f):
    """n hoạ tiết quanh vành bán kính m; f: các điểm (dọc vành, ra ngoài) theo điểm ảnh."""
    f = np.asarray(f, float)
    g = TAU * np.arange(n)[:, None] / n + f[None, :, 0] / m
    r = m + f[None, :, 1]
    return list(np.stack([r * np.cos(g), r * np.sin(g)], -1).astype(np.float32))


def bang_trong(a, c, kieu):
    """Một băng hoa văn mặt trống đồng giữa hai bán kính a và c: luoc (răng lược), tron (vòng tròn tiếp tuyến), rang (răng cưa đối đỉnh)."""
    m, w = (a + c) / 2, c - a
    if kieu == "luoc":
        d = w * .085
        return _tia_quanh(m, w, int(round(TAU * m / (w * .36))), [(-d, -w * .27), (d, -w * .27), (d, w * .27), (-d, w * .27)])
    if kieu == "rang":
        n = int(round(TAU * m / (w * .46)))
        b = TAU * m / n
        return _tia_quanh(m, w, n, [(-b * .40, -w * .34), (b * .40, -w * .34), (0, w * .10)]) + _tia_quanh(m, w, n, [(b * .10, w * .34), (b * .90, w * .34), (b * .50, -w * .10)])
    n = int(round(TAU * m / (w * .98)))
    b = TAU * m / n
    ds = []
    for r in (.32, .20, .085):
        g = np.linspace(0, TAU, 19)[:-1]
        ds += _tia_quanh(m, w, n, np.stack([w * r * np.cos(g), w * r * np.sin(g)], 1))
    d = w * .035
    return ds + _tia_quanh(m, w, n, [(w * .16, w * .30 + d), (w * .16, w * .30 - d), (b - w * .16, -w * .30 - d), (b - w * .16, -w * .30 + d)])


BANG = (("sao",), ("luoc",), ("tron",), ("rang",), ("coc",), ("luoc", "tron", "luoc"), ("luoc", "tron", "luoc", "rang"))


def mat_trong(T, rs, tran=0.0, k=SON, k2=HOE, cao=0, tuoi=0, coc=None):
    """Mặt trống đồng mọc như mặt trời: rs là bán kính ngoài của từng băng đã in, băng nào cũng do một tiếng trống thêm vào.
    tran: phần đỏ tràn ra ngoài băng cuối; coc(T, a, c): vẽ đàn cóc đi quanh mặt trống ở băng thứ năm."""
    R = rs[-1] + tran
    n = 72
    g = np.linspace(0, TAU, 2 * n + 1)[:-1]
    r = R * np.where(np.arange(2 * n) % 2 == 0, 1.0, 1.045)                          # mép răng cưa
    T.da([np.stack([r * np.cos(g), r * np.sin(g)], 1).astype(np.float32)], k, cao, tuoi)
    a = 0.0
    for i, c in enumerate(rs):
        w = c - a
        if w < 3:
            break
        moi = tuoi if i == len(rs) - 1 else 0
        if BANG[i][0] == "sao":                                                      # mười bốn cánh, như trống Ngọc Lũ
            g = TAU * np.arange(28) / 28 - np.pi / 2
            r = np.where(np.arange(28) % 2 == 0, c * .90, c * .40)
            T.da([np.stack([r * np.cos(g), r * np.sin(g)], 1).astype(np.float32)], k2, cao, moi)
        elif BANG[i][0] == "coc":
            if coc:
                coc(T, a, c)
        else:
            tl = [{"luoc": .5, "tron": 1.2, "rang": .7}[x] for x in BANG[i]]
            e = a + w * np.r_[0, np.cumsum(tl)] / sum(tl)
            for x, p, q in zip(BANG[i], e[:-1], e[1:]):
                T.da(bang_trong(p, q, x), k2, cao, moi)
                if q < c - 1:
                    T.da(_vanh(q - 1.6, q + 1.6), k2, cao, moi)
        d = 1.6 + .012 * c
        T.da(_vanh(c * .985 - d, c * .985), k2, cao, moi)
        a = c


def tia_nang(T, x, y, R, n=18, quay=0.0, k=HOE, r0=0.0, ho=.5, cao=0, tuoi=0):
    """Tia nắng phủ kín màn hình từ một điểm."""
    ds = []
    for i in range(n):
        a = TAU * i / n + quay
        b = a + TAU / n * ho
        ds.append(np.float32([(x + r0 * np.cos(a), y + r0 * np.sin(a)), (x + R * np.cos(a), y + R * np.sin(a)), (x + R * np.cos(b), y + R * np.sin(b)), (x + r0 * np.cos(b), y + r0 * np.sin(b))]))
    T.da(ds, k, cao, tuoi)


# ---------------------------------------------------------------- cờ
def _rang(p0, p1, n, h, pha=0.0):
    """Mép răng lửa từ p0 tới p1, n răng cao h, chĩa về bên trái hướng đi; các răng hơi lượn."""
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
    t = (p1 - p0) / n
    u = t / np.hypot(*t)
    v = np.array([u[1], -u[0]])
    q = []
    for i in range(n):
        a = p0 + t * i
        q += [a, a + t * .30 + v * h * .55, a + t * (.72 + .12 * np.sin(pha + i * 1.7)) + v * h, a + t * .80 + v * h * .38]
    return q


def co_ngu_sac(T, r=100, pha=0.0, mau=(SON, HOE, LUC, DIEP, SON), day=3.6, cao=0, tuoi=0, gio=.10):
    """Cờ ngũ sắc: ô vuông lồng nhau, viền răng lửa. Gốc ở mép trái (cán cờ), tâm cờ ở (r, 0)."""
    def bay(q):
        q = np.asarray(q, float)
        a = q[:, 0] / (2 * r)
        return np.stack([q[:, 0] * (1 - .03 * np.cos(pha)), q[:, 1] + r * gio * a * (1.4 * np.sin(4.2 * a - pha) + .6 * np.sin(2.1 * a - pha * .6))], 1)
    p = [(0, -r), (2 * r, -r), (2 * r, r), (0, r)]
    q = [(0, -r)] + _rang(p[0], p[1], 6, r * .26, pha) + _rang(p[1], p[2], 6, r * .30, pha + 1) + _rang(p[2], p[3], 6, r * .26, pha + 2) + [(0, r)]
    hinh(T, bay(q), HOE, day, 7, cao=cao, tuoi=tuoi)
    for i, k in enumerate(mau):
        e = r * (.92 - .19 * i)
        s = np.linspace(-1, 1, 7)
        c = np.concatenate([np.stack([s, -np.ones(7)], 1), np.stack([np.ones(7), s], 1), np.stack([-s, np.ones(7)], 1), np.stack([-np.ones(7), -s], 1)]) * [e, e] + [r, 0]
        hinh(T, bay(c), k, day * .7, 20 + i, cao=cao, tuoi=tuoi)


def phuon(T, dong, w=240, h=430, k=SON, kc=HOE, pha=0.0, nam=None, day=4.0, cao=0, tuoi=0, gio=1.0, can=0.0, seed=0, rang=True):
    """Cờ phướn dọc: tên trường xếp dòng, viền răng lửa, xà ngang và tua. Gốc ở giữa xà ngang; can: độ dài cán xuống dưới."""
    def bay(q):
        q = np.asarray(q, np.float64)
        a = np.clip(q[:, 1] / h, 0, 1.3)
        return np.stack([q[:, 0] * (1 + .02 * np.sin(pha + a * 5)) + w * .10 * gio * a * np.sin(3.6 * a - pha), q[:, 1] + w * .03 * gio * np.sin(q[:, 0] / w * 5 - pha) * a], 1).astype(np.float32)
    if can:
        ke(T, [(-w * .62, -h * .10), (-w * .62, can)], w * .045, w * .045, DA, seed, cao, tuoi)
        T.da(vien(np.array([(-w * .645, -h * .10), (-w * .595, -h * .10), (-w * .595, can), (-w * .645, can)], float), day * .7, seed), THAN, cao, tuoi)
        hinh(T, tron_kin([(-w * .62, -h * .23), (-w * .575, -h * .15), (-w * .62, -h * .09), (-w * .665, -h * .15)], 5), HOE, day * .8, 3, cao=cao, tuoi=tuoi)
    y = np.linspace(0, h, 12)
    if rang:
        q = [(-w / 2, 0), (w / 2, 0)] + _rang((w / 2, 0), (w / 2, h), 9, w * .12, pha) + [(w / 2, h), (w * .25, h * 1.08), (0, h * 1.15), (-w * .25, h * 1.08), (-w / 2, h)] + _rang((-w / 2, h), (-w / 2, 0), 9, w * .12, pha + 2)
        hinh(T, bay(q), HOE if k != HOE else SON, day, 5, cao=cao, tuoi=tuoi)
    q = np.concatenate([np.stack([np.full(12, w * .46), y], 1), [(w * .22, h * 1.035), (0, h * 1.09), (-w * .22, h * 1.035)], np.stack([np.full(12, -w * .46), y[::-1]], 1)])
    hinh(T, bay(q), k, day * .85, 6, cao=cao, tuoi=tuoi)
    H = do_hoa() / 1000
    y0 = h * (.20 if nam else .07)
    if nam:
        T.da([bay(d) for d in [np.float32([(-w * .36, h * .045), (w * .36, h * .045), (w * .36, h * .165), (-w * .36, h * .165)])]], kc, cao, tuoi)
        T.da([bay(d) for d in chu_poly(str(nam), 0, h * .145, h * .083 / H, seed=seed)], k, cao, tuoi)
    n = len(dong)
    b = (h * .965 - y0) / n
    r = [(be_rong(x)[1] - be_rong(x)[0]) / 1000 for x in dong]
    c = min(b * .60, 1.8 * H * w * .83 / max(r))                                  # chữ các dòng cao bằng nhau; dòng dài thì khắc hẹp và vươn cao cho dễ đọc
    for i, x in enumerate(dong):
        e, y1 = min(w * .83, 1.15 * r[i] * c / H) / 2, y0 + b * (i + .5) + c / 2
        T.da([bay(d) for d in chu_khoi(x, -e, y1 - c, e, y1, seed=seed + i)], kc, cao, tuoi)
    hinh(T, [(-w * .66, -h * .025), (w * .56, -h * .025), (w * .56, h * .018), (-w * .66, h * .018)], DA, day * .8, 8, cao=cao, tuoi=tuoi)
    for s in (-1, 1):                                                              # tua hai đầu xà
        ke(T, [(s * w * .54, h * .01), (s * w * .54 + 4 * np.sin(pha), h * .09)], day * .8, None, THAN, 9, cao, tuoi)
        q = [(s * w * .54 - w * .03, h * .09), (s * w * .54 + w * .03, h * .09), (s * w * .54 + w * .05 + 6 * np.sin(pha - .6), h * .20), (s * w * .54 - w * .05 + 6 * np.sin(pha - .6), h * .20)]
        hinh(T, q, SON, day * .7, 10, cao=cao, tuoi=tuoi)


# ---------------------------------------------------------------- trời, trăng, nước, mây, núi
def trang(T, r, cao=0, tuoi=0, k=DIEP, vanh=(HOE,), n=60):
    """Trăng: đĩa điệp có vành."""
    for i, v in enumerate(vanh):
        T.da([vong(0, 0, r * (1.30 + .22 * (len(vanh) - 1 - i)), n=n).astype(np.float32), vong(0, 0, r * (1.18 + .22 * (len(vanh) - 1 - i)), n=n).astype(np.float32)], v, cao, tuoi)
    T.da([vong(0, 0, r, n=n).astype(np.float32)], k, cao, tuoi)


def may(T, s=1.0, k=DIEP, day=4.0, seed=0, cao=0, tuoi=0, k2=None):
    """Đám mây xoắn kiểu chạm khắc, rộng chừng 300 s."""
    q = tron_kin([(-150, 26), (-120, -6), (-84, -8), (-66, -44), (-18, -58), (18, -36), (52, -50), (88, -34), (96, -6), (140, -2), (168, 22), (120, 34), (40, 30), (-60, 36)], 6) * s
    hinh(T, q, k, day * s, seed, cao=cao, tuoi=tuoi)
    for cx, cy, r, d in ((-26, -18, 26, 1), (62, -14, 20, -1), (-104, 14, 15, 1)):
        g = np.linspace(0, 9.0, 26)
        p = np.stack([cx + d * r * np.exp(-.16 * g) * np.cos(g + 2.4), cy + r * np.exp(-.16 * g) * np.sin(g + 2.4)], 1) * s
        ke(T, p, day * .9 * s, day * .5 * s, k2 if k2 is not None else SON, seed + 1, cao, tuoi, buoc=6 * s)
    ke(T, np.array([(-150, 26), (-40, 40), (60, 36), (170, 24), (250, 30)]) * s, day * s, day * .3 * s, THAN, seed + 2, cao, tuoi)


def song_vay(T, x0, x1, y0, y1, b=90, pha=0.0, k=CHAM, k2=DIEP, cao=0, tuoi=0, nen=True, day=.10, vong_=3, nhap=7.0):
    """Sóng vảy cá: từng hàng cung tròn đồng tâm xếp mái ngói, hàng gần phủ hàng xa, nhấp nhô theo pha."""
    if nen:
        T.da([np.float32([(x0, y0 + b * .3), (x1, y0 + b * .3), (x1, y1), (x0, y1)])], k, cao, tuoi)
    y, j = y0, 0
    g = np.linspace(np.pi, TAU, 17)
    while y < y1 + b * .4:
        lech = (b if j % 2 else 0) + 26 * np.sin(pha * .5 + j * .7)
        nen_, net_ = [], []
        n = int((x1 - x0) / (2 * b)) + 3
        for i in range(-1, n):
            cx, cy = x0 + i * 2 * b + lech, y + b * .62 + nhap * np.sin(pha + i * 1.1 + j * .9)
            nen_.append(np.stack([cx + b * 1.02 * np.cos(g), cy + b * .74 * np.sin(g)], 1).astype(np.float32))
            for m in range(vong_):
                r = 1 - m * .30
                a = np.stack([cx + b * r * np.cos(g), cy + b * .72 * r * np.sin(g)], 1)
                c = np.stack([cx + b * (r - day) * np.cos(g[::-1]), cy + b * .72 * (r - day * 1.1) * np.sin(g[::-1])], 1)
                net_.append(np.concatenate([a, c]).astype(np.float32))
        T.da(nen_, k, cao, tuoi)
        T.da(net_, k2, cao, tuoi)
        y += b * .50
        j += 1


def nui(T, dinh, x0, x1, day_, k, day=5.0, seed=0, cao=0, tuoi=0, gach=True, kg=THAN):
    """Dãy núi: danh sách đỉnh [(x, y)], chân ở y = day_. Nếp núi buông từ sống núi như nếp áo, không chồng nhau."""
    p = tron_ho([(x0, day_)] + list(dinh) + [(x1, day_)], 9)
    q = np.vstack([p, [(x1, day_ + 4), (x0, day_ + 4)]])
    T.da([q.astype(np.float32)], k, cao, tuoi)
    T.da(vien(p, day, seed, kin=False), THAN, cao, tuoi)
    if gach:
        r = np.random.default_rng(seed)
        song = lambda x: np.interp(x, p[:, 0], p[:, 1])
        ds = []
        for j, (x, y) in enumerate(dinh):
            hw = .46 * min([abs(x - a[0]) for i, a in enumerate(dinh) if i != j] or [200])
            if song(x - hw) < y - 6 or song(x + hw) < y - 6:                      # yên ngựa giữa hai đỉnh: để trống
                continue
            for i in range(-3, 4):
                s = i / 3
                L = (day_ - y) * (.50 - .30 * abs(s)) * r.uniform(.85, 1.12)
                xa = x + s * hw * .86
                a = np.array([xa, song(xa) + 20 + 5 * abs(i)])
                ds.append(nhat(tron_ho([a, a + [s * hw * .10, L * .5], a + [s * hw * .34, L]], 5), day * 1.05, .8, int(r.integers(1 << 30)), .2, 18))
        T.da(ds, kg, cao, tuoi)


def tre(T, cao_, day=26, nghieng=0.0, k=LUC, seed=0, pha=0.0, la=9, cao=0, tuoi=0, dn=4.0):
    """Cây tre: gốc (0, 0) mọc lên cao_, lóng và lá; ngọn đung đưa theo pha."""
    r = np.random.default_rng(seed)
    f = lambda s: np.array([nghieng * s + cao_ * .05 * s ** 2 * np.sin(pha + seed) + cao_ * .10 * s ** 3 * (1 if nghieng >= 0 else -1), -cao_ * s])
    n = int(cao_ / 118) + 2
    for i in range(n):
        a, b = f(i / n), f((i + .97) / n)
        w = day * (1 - .45 * i / n)
        q = np.array([a + [-w / 2, 0], a + [-w * .43, -8], b + [-w * .43, 8], b + [-w / 2, 0], b + [w / 2, 0], b + [w * .43, 8], a + [w * .43, -8], a + [w / 2, 0]])
        hinh(T, q, k, dn, seed + i, cao=cao, tuoi=tuoi)
        ke(T, [a + [w * .16, -14], b + [w * .14, 18]], w * .12, w * .06, HOE, seed + 40 + i, cao, tuoi)
    for i in range(la):
        s = r.uniform(.42, 1.0)
        a, d = f(s), 1 if i % 2 else -1
        for j in range(4):
            g = -np.pi / 2 + d * (.75 + .42 * j) + .10 * np.sin(pha * 1.3 + i + j)
            q = _loc(a + [d * day * .4, 0], g, cao_ * r.uniform(.08, .13) + 34, day * .20, d * .5, .1, pha, 8, 1)
            hinh(T, q, k, dn * .7, seed + 60 + i * 4 + j, cao=cao, tuoi=tuoi)


def lan(T, w=520, h=300, sang=True, cao=0, tuoi=0, k=DA, day=4.6, ks=HOE):
    """Lán lợp lá: hai mái, cột tre, vách nan, cửa hắt sáng. Gốc giữa nền, y lên trên là âm."""
    hinh(T, [(-w * .40, -h * .50), (w * .40, -h * .50), (w * .40, 0), (-w * .40, 0)], k, day, 1, cao=cao, tuoi=tuoi)
    for i in range(13):
        x = -w * .38 + w * .76 * i / 12
        ke(T, [(x, -h * .47), (x, -4)], 2.8, None, THAN, i, cao, tuoi)
    for x0, x1 in ((-.13, .13), (-.34, -.20), (.20, .34)):
        y0 = 0 if x0 == -.13 else -h * .16
        hinh(T, [(w * x0, -h * .42), (w * x1, -h * .42), (w * x1, y0), (w * x0, y0)], ks if sang else THAN, day * .8, 14, cao=cao, tuoi=tuoi)
    for x in (-.41, .41):
        hinh(T, [(w * x - 7, -h * .52), (w * x + 7, -h * .52), (w * x + 7, 6), (w * x - 7, 6)], LUC, day * .8, 15, cao=cao, tuoi=tuoi)
    q = tron_ho([(-w * .56, -h * .40), (-w * .34, -h * .72), (-w * .10, -h * 1.0)], 6)
    m = np.vstack([q, (q * [-1, 1])[::-1]])
    hinh(T, m, HOE if not sang else k, day, 16, cao=cao, tuoi=tuoi)
    for j in range(5):
        s = (j + .6) / 5
        y = -h * (1.0 - .58 * s)
        b = w * (.10 + .45 * s)
        z = np.linspace(-b, b, int(b / 9))
        p = np.stack([z, y + (np.arange(len(z)) % 2) * h * .06], 1)
        ke(T, p, 3.4, None, THAN, 30 + j, cao, tuoi, buoc=8)


def den_dau(T, s=1.0, chay=1.0, pha=0.0, cao=0, tuoi=0, day=3.4, kl=HOE):
    """Đèn dầu: đế, bầu, bóng thuỷ tinh và ngọn lửa. Gốc ở đáy đèn, cao chừng 200 s."""
    f = lambda q: np.asarray(q, float) * s
    hinh(T, f([(-46, 0), (46, 0), (36, -14), (-36, -14)]), DA, day, 1, cao=cao, tuoi=tuoi)
    hinh(T, f([(-9, -14), (9, -14), (12, -40), (-12, -40)]), DA, day, 2, cao=cao, tuoi=tuoi)
    hinh(T, f(tron_kin([(-12, -40), (-44, -56), (-40, -82), (-14, -92), (14, -92), (40, -82), (44, -56), (12, -40)], 4)), LUC, day, 3, cao=cao, tuoi=tuoi)
    hinh(T, f([(-20, -92), (20, -92), (20, -106), (-20, -106)]), HOE, day, 4, cao=cao, tuoi=tuoi)
    b = tron_ho([(-18, -106), (-36, -136), (-30, -166), (-14, -190), (-13, -228)], 6)
    q = f(np.vstack([b, (b * [-1, 1])[::-1]]))
    T.da(vien(q, day * 1.1 * s, 5), DIEP if cao < 0 else THAN, max(cao, 0), tuoi)
    if chay > 0:
        r = 1 + .10 * np.sin(pha * 3.1) + .06 * np.sin(pha * 7.7)
        g = f(tron_kin([(0, -110), (-13, -124), (-10, -142), (3 * np.sin(pha * 2.3), -110 - 66 * r * chay), (10, -142), (13, -124)], 5))
        T.da([g.astype(np.float32)], kl, max(cao, 0), tuoi)


# ---------------------------------------------------------------- đồ học thời nay
def may_tinh(T, w=190, k=DIEP, man=LUC, day=4.0, cao=0, tuoi=0, chu=None):
    """Máy tính xách tay mở, hơi nghiêng. Gốc giữa cạnh sau bàn phím."""
    h = w * .64
    hinh(T, [(-w * .50, -2), (w * .50, -2), (w * .46, -h), (-w * .46, -h)], THAN, day, 1, cao=cao, tuoi=tuoi)
    hinh(T, [(-w * .455, -h * .09), (w * .455, -h * .09), (w * .42, -h * .92), (-w * .42, -h * .92)], man, 0, 2, cao=cao, tuoi=tuoi)
    if chu:
        T.da(chu_poly(chu, 0, -h * .36, w * .30, seed=2), HOE, cao, tuoi)
    else:
        for i, (a, b) in enumerate([(-.34, -.02), (-.34, .20), (-.24, .28), (-.24, .06), (-.34, -.10)]):
            ke(T, [(w * a, -h * (.80 - .14 * i)), (w * b, -h * (.80 - .14 * i))], w * .026, None, HOE if i % 2 else DIEP, i, cao, tuoi)
    hinh(T, [(-w * .50, 0), (w * .50, 0), (w * .60, w * .24), (-w * .60, w * .24)], k, day, 3, cao=cao, tuoi=tuoi)
    for j in range(3):
        y, s = w * (.045 + .05 * j), .50 + .02 * j
        T.da([np.float32([(w * x * s / .5, y), (w * (x + .062) * s / .5, y), (w * (x + .062) * s / .5, y + w * .03), (w * x * s / .5, y + w * .03)]) for x in np.linspace(-.43, .37, 10)], THAN, cao, tuoi)


def binh_cau(T, h=170, k=LUC, pha=0.0, day=4.0, cao=0, tuoi=0):
    """Bình tam giác sủi bọt. Gốc giữa đáy."""
    q = tron_kin([(-h * .10, -h), (-h * .10, -h * .62), (-h * .40, -h * .08), (-h * .34, 0), (h * .34, 0), (h * .40, -h * .08), (h * .10, -h * .62), (h * .10, -h)], 1)
    hinh(T, q, DIEP, day, 1, cao=cao, tuoi=tuoi)
    m = h * .02 * np.sin(pha)
    hinh(T, [(-h * .245, -h * .36 + m), (h * .245, -h * .36 - m), (h * .37, -h * .08), (h * .31, -h * .025), (-h * .31, -h * .025), (-h * .37, -h * .08)], k, 0, 2, cao=cao, tuoi=tuoi)
    hinh(T, [(-h * .15, -h * 1.03), (h * .15, -h * 1.03), (h * .15, -h * .96), (-h * .15, -h * .96)], DIEP, day * .9, 3, cao=cao, tuoi=tuoi)
    for i in range(6):
        s = (pha * .16 + i * .37) % 1
        r = h * (.022 + .014 * (i % 3))
        y = -h * (.10 + 1.25 * s)
        x = h * (.20 * np.sin(i * 2.4) * (1 - min(1, s * 1.6)) + .05 * np.sin(pha + i * 2))
        T.da([vong(x, y, r, n=12).astype(np.float32), vong(x, y, r * .5, n=12).astype(np.float32)], DIEP if s < .22 else k, cao, tuoi)


def hien_vi(T, h=230, k=SON, day=4.0, cao=0, tuoi=0):
    """Kính hiển vi nhìn nghiêng. Gốc giữa đế."""
    f = lambda q: np.asarray(q, float) * h
    hinh(T, f([(-.36, 0), (.34, 0), (.30, -.09), (-.32, -.09)]), k, day, 1, cao=cao, tuoi=tuoi)
    g = np.linspace(-.2, 1.9, 16)
    c = np.stack([.02 + .34 * np.cos(-g + .9), -.42 + .34 * np.sin(-g + .9) * -1], 1)
    c = np.stack([.04 + .30 * np.sin(np.linspace(.15, 2.75, 16)), -.42 + .34 * np.cos(np.linspace(.15, 2.75, 16)) * -1], 1)
    hinh(T, dai(c, .055, .055) * h, k, day, 2, cao=cao, tuoi=tuoi)
    hinh(T, f([(-.30, -.27), (.16, -.27), (.16, -.33), (-.30, -.33)]), THAN, day, 3, cao=cao, tuoi=tuoi)
    R = lambda q: (lambda a: np.asarray(q, float) @ np.array([[np.cos(a), np.sin(a)], [-np.sin(a), np.cos(a)]]) + [-.06, -.66])(-.36)
    hinh(T, f(R([(-.075, -.26), (.075, -.26), (.075, .20), (-.075, .20)])), DIEP, day, 4, cao=cao, tuoi=tuoi)
    hinh(T, f(R([(-.055, .20), (.055, .20), (.035, .31), (-.035, .31)])), HOE, day, 5, cao=cao, tuoi=tuoi)
    hinh(T, f(R([(-.10, -.34), (.10, -.34), (.10, -.26), (-.10, -.26)])), THAN, day, 6, cao=cao, tuoi=tuoi)
    hinh(T, f(vong(.20, -.30, .058, n=16)), HOE, day * .9, 7, cao=cao, tuoi=tuoi)


def mu_cu_nhan(T, w=150, k=THAN, tua=HOE, pha=0.0, day=3.6, cao=0, tuoi=0):
    """Mũ cử nhân. Gốc giữa vành dưới."""
    hinh(T, [(-w * .27, 0), (w * .27, 0), (w * .29, -w * .20), (-w * .29, -w * .20)], k, 0, 1, cao=cao, tuoi=tuoi)
    q = np.array([(-w * .56, -w * .22), (0, -w * .05), (w * .56, -w * .22), (0, -w * .40)])
    T.da([(q * 1.10 - [0, -w * .022]).astype(np.float32)], DIEP, cao, tuoi)
    hinh(T, q, k, 0, 2, cao=cao, tuoi=tuoi)
    s = w * .06 * np.sin(pha)
    ke(T, tron_ho([(0, -w * .225), (w * .30, -w * .16), (w * .42 + s * .3, -w * .02), (w * .43 + s, w * .16)], 5), day * 1.3, None, tua, 3, cao, tuoi, buoc=8)
    T.da([np.float32([(w * .40 + s, w * .14), (w * .46 + s, w * .14), (w * .49 + s * 1.5, w * .30), (w * .38 + s * 1.5, w * .30)])], tua, cao, tuoi)


def trien(T, a=300, dong=("120", "NĂM"), k=SON, kc=GIAY, cao=0, tuoi=0, seed=3, vien2=True):
    """Triện vuông chữ khoét, viền kép, tâm (0, 0)."""
    T.da([khoi_go(a, a, seed, a * .012)], k, cao, tuoi)
    if vien2:
        q = np.array([(-1, -1), (1, -1), (1, 1), (-1, 1)], float)
        T.da(vien(q * a * .425, a * .022, seed), kc, cao, tuoi)
    n = len(dong)
    b = a * .72 / n
    for i, x in enumerate(dong):
        y0 = -a * .36 + b * i
        up = .20 if any(c in "ĂÂÊÔƠÀẢÃÁẠẰẲẴẮẶẦẨẪẤẬỐỒỔỖỘỚỜỞỠỢ" for c in x) else .06
        T.da(chu_khoi(x, -a * .35, y0 + b * up, a * .35, y0 + b * .94, seed=seed + i), kc, cao, tuoi)
