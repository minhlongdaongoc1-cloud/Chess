"""Toà 19 Lê Thánh Tông vẽ theo lối tranh khắc: từng tầng là một bản riêng để in chồng lên nhau theo phách.

Gốc toạ độ ở giữa chân nhà, y dương hướng lên; ngang 1500, cao chừng 960. Tỉ lệ và chi tiết theo ảnh và bản vẽ:
hai cánh ba gian, cổng giữa có hai trụ và vòm lưới tròn, mái lớn vươn ra, lầu bát giác hai tầng mái, chóp nhọn.
"""
import functools

import numpy as np

from may_in import CHAM, DA, DIEP, HOE, LUC, SON, THAN
from ve import nhat

_r = np.random.default_rng(19)


def tay(p, a=1.3):
    """Đỉnh đa giác hơi lệch tay; cạnh dài được chia nhỏ cho mép gợn."""
    p = np.asarray(p, float)
    r = []
    for a0, b0 in zip(p, np.roll(p, -1, 0)):
        n = max(1, int(np.hypot(*(b0 - a0)) / 60))
        r += [a0 + (b0 - a0) * i / n for i in range(n)]
    return (np.array(r) + _r.normal(0, a * .55, (len(r), 2))).astype(np.float32)


def chu_nhat(x0, y0, x1, y1, a=1.0):
    return tay([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], a)


def ke(p, day=5.0, day1=None, lac=.22):
    return nhat(p, day, day1, int(_r.integers(1 << 30)), lac, 26)


def vien(p, day=5.0, du=2.0):
    """Viền đa giác: mỗi cạnh một nhát, hơi quá góc như nét dao."""
    p = np.asarray(p, float)
    r = []
    for a, b in zip(p, np.roll(p, -1, 0)):
        t = (b - a) / max(np.hypot(*(b - a)), 1e-6)
        r.append(ke([a - t * du, b + t * du], day * _r.uniform(.85, 1.15)))
    return r


class Lop:
    """Danh sách có thứ tự các mẻ (mã mực, [đa giác])."""

    def __init__(s):
        s.d = []

    def __call__(s, k, *p):
        q = []
        for x in p:
            q += x if isinstance(x, list) else [x]
        s.d.append((k, q))
        return s


def mai(L, xt, yt, xb, yb, x=0.0, vuot=16, cao_dao=20, mau=DA, buoc=17, diem=True):
    """Mái ngói: đỉnh rộng 2*xt ở yt, chân rộng 2*xb ở yb, hai đầu đao cong vút."""
    s = np.linspace(-1, 1, 25)
    chan = np.stack([x + s * (xb + vuot * np.abs(s) ** 6), yb + cao_dao * np.abs(s) ** 5], 1)
    dinh = np.stack([x + s[::-1] * xt, np.full(25, yt)], 1)
    than = np.vstack([chan, dinh])
    L(mau, tay(than, .8))
    n = int(2 * xb / buoc)
    ng = []
    for i in range(1, n):
        k = -1 + 2 * i / n
        a = np.array([x + k * xt, yt - 3])
        b = np.array([x + k * (xb + vuot * abs(k) ** 6), yb + cao_dao * abs(k) ** 5 + 4])
        g = a + (b - a) * np.array([[0], [.5], [1]])
        g[1, 0] += (a[0] - b[0]) * .06
        ng.append(ke(g, 2.6, 4.2, .3))
    L(THAN, ng)
    # diềm ngói tròn dọc chân mái
    dm = []
    for i in range(n):
        k = -1 + 2 * (i + .5) / n
        cx, cy, r = x + k * (xb + vuot * abs(k) ** 6), yb + cao_dao * abs(k) ** 5, buoc * .47
        g = np.linspace(np.pi, 2 * np.pi, 8)
        dm.append(np.stack([cx + r * np.cos(g), cy + 2 + r * 1.05 * np.sin(g)], 1).astype(np.float32))
    if diem:
        L(THAN, dm)
        L(HOE, [np.float32((d - d.mean(0)) * .48 + d.mean(0) + [0, 1]) for d in dm])
    L(THAN, ke(chan + [0, 3], 5.5), ke(dinh, 7.5), ke([than[0], than[-1]], 5), ke([than[24], than[25]], 5))
    L(DIEP, ke(dinh + [0, 5], 3.6))
    return L


def cong_vom(cx, y0, r, ych, n=22):
    """Đường bao ô vòm: chân y0, chân vòm ych, bán kính r."""
    g = np.linspace(0, np.pi, n)
    return np.vstack([[[cx + r, y0]], np.stack([cx + r * np.cos(g), ych + r * np.sin(g)], 1), [[cx - r, y0]]])


def cua_so(L, x, y0, w, h, mai_nho=True):
    """Cửa sổ chớp xanh, có mái hắt nhỏ trên hai con sơn."""
    L(DIEP, chu_nhat(x - w / 2 - 9, y0 - 8, x + w / 2 + 9, y0 + h + 6))
    L(LUC, chu_nhat(x - w / 2, y0, x - 2, y0 + h), chu_nhat(x + 2, y0, x + w / 2, y0 + h))
    L(THAN, vien([(x - w / 2, y0), (x + w / 2, y0), (x + w / 2, y0 + h), (x - w / 2, y0 + h)], 4.2), ke([(x, y0), (x, y0 + h)], 3.8),
      [ke([(x + a, y0 + k), (x + a + w * .32, y0 + k)], 2.6) for a in (-w * .42, w * .10) for k in np.arange(9, h - 4, 11)], ke([(x - w / 2 - 12, y0 - 9), (x + w / 2 + 12, y0 - 9)], 5))
    if mai_nho:
        a = y0 + h + 10
        p = [(x - w / 2 - 26, a), (x + w / 2 + 26, a), (x + w / 2 + 6, a + 25), (x - w / 2 - 6, a + 25)]
        L(DA, tay(p, .8))
        L(THAN, vien(p, 4.2), [ke([(x + k * (w / 2 + 4), a + 24), (x + k * (w / 2 + 22), a + 2)], 2.6) for k in np.linspace(-.8, .8, 8)],
          [ke([(x + k * (w / 2 + 8), a - 1), (x + k * (w / 2 + 8), a - 15), (x + k * (w / 2 - 2), a - 22)], 3.4) for k in (-1, 1)])


@functools.lru_cache(None)
def tang():
    """{tên bản: danh sách mẻ}. Thứ tự in: them, canh, cong, maicanh, bien, maicong, lau, choi."""
    B = {}
    # thềm và bậc
    L = Lop()
    for i, (w, y) in enumerate([(330, 0), (285, 11), (240, 22), (200, 33)]):
        g = np.linspace(np.pi, 2 * np.pi, 21)
        c = np.stack([w * np.cos(g), y + 4 + 17 * (1 + np.sin(g) * 0) - 17], 1)
        L(DIEP, tay([(-w, y), (w, y), (w - 8, y + 12), (-w + 8, y + 12)], .7))
        L(THAN, ke([(-w - 4, y), (w + 4, y)], 4.4), ke([(-w + 6, y + 12), (w - 6, y + 12)], 3.2))
    L(HOE, chu_nhat(-762, 0, -332, 40), chu_nhat(332, 0, 762, 40))
    L(THAN, ke([(-770, 1), (-330, 1)], 6), ke([(330, 1), (770, 1)], 6), ke([(-764, 40), (-205, 40)], 4.6), ke([(205, 40), (764, 40)], 4.6),
      [ke([(s * x, 3), (s * x, 39)], 2.8) for s in (-1, 1) for x in range(372, 762, 43)])
    B["them"] = L.d
    # hai cánh
    L = Lop()
    for s in (-1, 1):
        a, b = sorted((s * 748, s * 188))
        L(HOE, chu_nhat(a, 40, b, 372))
        L(THAN, ke([(s * 748, 38), (s * 748, 372)], 6), ke([(s * 742, 196), (s * 190, 196)], 3.4), ke([(s * 742, 204), (s * 190, 204)], 2.6))
        for x in (300, 468, 636):
            cua_so(L, s * x, 74, 62, 78)
            cua_so(L, s * x, 232, 54, 62, False)
        for x in (216, 384, 552, 716):
            L(DIEP, chu_nhat(s * x - 9, 42, s * x + 9, 330))
            L(THAN, ke([(s * x - 9, 42), (s * x - 9, 330)], 3.2), ke([(s * x + 9, 42), (s * x + 9, 330)], 3.2), ke([(s * x - 14, 332), (s * x + 14, 332)], 5))
    B["canh"] = L.d
    # cổng giữa: thân, hai trụ, vòm
    L = Lop()
    L(HOE, chu_nhat(-190, 44, 190, 470))
    for s in (-1, 1):
        a, b = sorted((s * 196, s * 122))
        L(DIEP, chu_nhat(a, 44, b, 452))
        L(HOE, chu_nhat(a + 15, 92, b - 15, 414))
        L(THAN, vien([(a, 44), (b, 44), (b, 452), (a, 452)], 5.5), vien([(a + 15, 92), (b - 15, 92), (b - 15, 414), (a + 15, 414)], 3.4), chu_nhat(a - 9, 72, b + 9, 80), chu_nhat(a - 9, 424, b + 9, 432),
          chu_nhat(a - 13, 452, b + 13, 464))
        L(SON, chu_nhat(a + 26, 206, b - 26, 296))
        L(THAN, vien([(a + 26, 206), (b - 26, 206), (b - 26, 296), (a + 26, 296)], 3))
    v0, v1 = cong_vom(0, 46, 112, 218), cong_vom(0, 46, 86, 218)
    L(DIEP, tay(v0, .6))
    L(THAN, ke(v0, 5.5), [ke([(k[0] * 90, 218 + k[1] * 90), (k[0] * 110, 218 + k[1] * 110)], 3.2) for k in [(np.cos(g), np.sin(g)) for g in np.linspace(0, np.pi, 14)]])
    L(CHAM, tay(v1, .6))
    B["cong"] = L.d
    B["vom"] = luoi_vom()
    # mái hiên hai cánh, bờ tường và mái cánh
    L = Lop()
    for s in (-1, 1):
        L(HOE, chu_nhat(*sorted((s * 748, s * 196))[:1], 388, sorted((s * 748, s * 196))[1], 440))
        L(THAN, [chu_nhat(s * x - 15, 402, s * x + 15, 428) for x in range(240, 740, 56)])
        L(HOE, [chu_nhat(s * x - 8, 408, s * x + 8, 422) for x in range(240, 740, 56)])
        mai(L, 268, 392, 292, 346, s * 474, 14, 13)
        L(THAN, [ke([(s * x, 346), (s * x, 326), (s * (x - 12), 316)], 4) for x in range(222, 748, 46)], ke([(s * 752, 441), (s * 196, 441)], 6))
        mai(L, 196, 530, 262, 446, s * 470, 12, 12)
        L(DIEP, [np.float32([(s * 470 - 196 * k - 9, 530), (s * 470 - 196 * k + 9, 530), (s * 470 - 196 * k + 3, 556), (s * 470 - 196 * k - 3, 556)]) for k in (-1, 1)])
        L(THAN, [vien([(s * 470 - 196 * k - 9, 530), (s * 470 - 196 * k + 9, 530), (s * 470 - 196 * k + 3, 556), (s * 470 - 196 * k - 3, 556)], 3) for k in (-1, 1)][0])
    B["maicanh"] = L.d
    # mái lớn vươn ra trên cổng, có tay chống
    L = Lop()
    L(HOE, chu_nhat(-168, 462, 168, 560))
    L(THAN, vien([(-168, 462), (168, 462), (168, 560), (-168, 560)], 5), [chu_nhat(x - 13, 486, x + 13, 524) for x in (-116, -58, 0, 58, 116)], [ke([(x, 462), (x * 1.22, 520), (x * 1.34, 556)], 5) for x in (-160, -84, 84, 160)])
    mai(L, 176, 622, 262, 548, 0, 24, 26)
    B["maicong"] = L.d
    # lầu bát giác hai tầng mái
    L = Lop()
    L(HOE, chu_nhat(-140, 618, 140, 690))
    L(THAN, vien([(-140, 618), (140, 618), (140, 690), (-140, 690)], 5), [chu_nhat(x - 9, 634, x + 9, 668) for x in (-108, -72, -36, 0, 36, 72, 108)])
    mai(L, 118, 742, 196, 682, 0, 22, 24)
    L(HOE, chu_nhat(-92, 738, 92, 790))
    L(LUC, [chu_nhat(x - 13, 748, x + 13, 782) for x in (-62, -21, 21, 62)])
    L(THAN, vien([(-92, 738), (92, 738), (92, 790), (-92, 790)], 5), [vien([(x - 13, 748), (x + 13, 748), (x + 13, 782), (x - 13, 782)], 3)[i] for x in (-62, -21, 21, 62) for i in range(4)])
    mai(L, 14, 880, 142, 782, 0, 24, 28, buoc=16)
    B["lau"] = L.d
    # chóp
    L = Lop()
    L(HOE, tay([(-17, 878), (17, 878), (10, 902), (-10, 902)], .5), tay([(-13, 906), (13, 906), (3, 975), (-3, 975)], .4))
    L(THAN, vien([(-17, 878), (17, 878), (10, 902), (-10, 902)], 4), ke([(-15, 904), (15, 904)], 5), ke([(-12, 906), (-1.5, 978)], 3.6), ke([(12, 906), (1.5, 978)], 3.6), ke([(0, 970), (0, 1012)], 5, 2))
    B["chop"] = L.d
    return B


def luoi_vom(cx=0.0, y0=46, r=86, ych=218, k=1.0):
    """Lưới vòm: các vòng tròn đan nhau như ở cửa chính, và cửa hai cánh bên dưới."""
    L = Lop()
    v = []
    b = 21.5 * k
    for j in range(-1, 12):
        for i in range(-6, 7):
            x, y = cx + (i + .5 * (j % 2)) * b * 2, 128 + j * b * 1.72
            if y - b * .6 < 124 or np.hypot(x - cx, max(0, y - ych)) + b * .9 > r + 3 or abs(x - cx) + b * .8 > r + 2:
                continue
            g = np.linspace(0, 2 * np.pi, 15)
            v.append(nhat(np.stack([x + b * .84 * np.cos(g), y + b * .84 * np.sin(g)], 1), 3.6, 3.6, int(_r.integers(1 << 30)), .2, 9))
            v.append(nhat([(x - b * .45, y), (x + b * .45, y)], 2.4, 2.4, 1, .2, 9))
            v.append(nhat([(x, y - b * .45), (x, y + b * .45)], 2.4, 2.4, 1, .2, 9))
    L(HOE, v)
    L(DIEP, chu_nhat(cx - 60, y0, cx + 60, 126))
    L(SON, chu_nhat(cx - 44, y0, cx - 3, 112), chu_nhat(cx + 3, y0, cx + 44, 112))
    L(THAN, vien([(cx - 60, y0), (cx + 60, y0), (cx + 60, 126), (cx - 60, 126)], 4), vien([(cx - 44, y0), (cx + 44, y0), (cx + 44, 112), (cx - 44, 112)], 3.6), ke([(cx, y0), (cx, 112)], 4),
      [chu_nhat(cx + s * 23 - 12, a, cx + s * 23 + 12, a + 22) for s in (-1, 1) for a in (54, 82)])
    return L.d


@functools.lru_cache(None)
def _vom_mo():
    """Vòm lúc mở cửa: giữ lưới tròn phía trên, dưới là lối vào tối có hai cánh son mở sang bên."""
    L = Lop()
    L.d += luoi_vom()[:1]
    L(DIEP, chu_nhat(-74, 46, 74, 130))
    L(THAN, chu_nhat(-62, 46, 62, 122), vien([(-74, 46), (74, 46), (74, 130), (-74, 130)], 4))
    for s in (-1, 1):
        L(SON, tay([(s * 62, 46), (s * 46, 40), (s * 46, 116), (s * 62, 122)], .4))
        L(THAN, vien([(s * 62, 46), (s * 46, 40), (s * 46, 116), (s * 62, 122)], 3))
    return L.d


def ve_vom_mo(T, cao=0, tuoi=0, uon=None):
    for k, ds in _vom_mo():
        q = [d * np.float32([1, -1]) for d in ds]
        T.da([uon(d) for d in q] if uon else q, k, cao, tuoi)


THU_TU = ["them", "canh", "cong", "vom", "maicanh", "maicong", "lau", "chop"]


def ve_nha(T, ban=THU_TU, cao=0, tuoi=0, doi=None, uon=None):
    """Vẽ các bản đã cho. Hệ toạ độ: y hướng lên (đã lật ở đây). cao, tuoi: số hoặc {bản: số}."""
    B = tang()
    F = np.float32([1, -1])
    for t in ban:
        c, u = (v.get(t, 0) if isinstance(v, dict) else v for v in (cao, tuoi))
        for k, ds in B[t]:
            q = [d * F for d in ds]
            if uon:
                q = [uon(d) for d in q]
            T.da(q, (doi or {}).get(k, k), c, u)
