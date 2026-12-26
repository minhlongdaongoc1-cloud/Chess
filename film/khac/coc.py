"""Lớp học Thầy đồ Cóc: các con rối, khớp hàm, thở, nhún theo phách."""
import functools

import numpy as np

from may_in import DA, HOE
from nhip import BEAT
from ve import Roi, ham, mieng, mt, nhun, phinh

# khoé miệng, đầu môi, phía hàm, tầm ảnh hưởng, độ mở tối đa
HAM = dict(thay=((548, 447), (612, 409), 1, 70, 21), chao=((1652, 153), (1621, 127), -1, 34, 26), ngoi=((1136, 813), (1151, 786), 1, 34, 20), sach=((1328, 168), (1358, 144), 1, 36, 26),
           muc=((812, 753), (795, 736), -1, 26, 24), gio=((1645, 727), (1613, 703), -1, 40, 26), doc=((1571, 331), (1590, 318), 1, 26, 26), con1=((458, 1000), (487, 1000), 1, 22, 24),
           tra=((926, 183), (905, 160), -1, 32, 22))
HAM2 = dict(nhay=[((1342, 634), (1309, 604), -1, 34, 22), ((1361, 943), (1318, 936), -1, 34, 20)])
CHAN = dict(thay=(390, 748), tra=(1010, 607), sach=(1205, 535), doc=(1500, 565), chao=(1770, 428), muc=(835, 1075), ngoi=(1070, 1103), con1=(400, 1055), con2=(620, 1110), nhay=(1480, 1114), gio=(1730, 1110))
BUNG = dict(thay=((330, 640), 120), tra=(990, 350), sach=((1190, 230), 70), doc=((1470, 420), 60), chao=((1700, 280), 80), muc=((830, 850), 60), ngoi=((1020, 960), 100), con1=((400, 970), 40), con2=((620, 1040), 40),
            nhay=((1440, 960), 70), gio=((1690, 880), 80))
BUNG["tra"] = ((990, 350), 80)
MAU = dict(cay={"do": DA}, sap={"do": HOE}, ban={"do": HOE}, but={"do": HOE}, con1={"do": HOE}, sach={"do": HOE})      # bản mực của từng hình, khác mặc định
DO_VAT = ("cay", "sap", "but", "ban", "nghien", "den")
NGUOI = ("thay", "tra", "sach", "doc", "chao", "muc", "ngoi", "con1", "con2", "nhay", "gio")
THU_TU = ("cay", "sap", "thay", "but", "ban", "nghien", "den", "tra", "sach", "doc", "chao", "muc", "ngoi", "con1", "con2", "nhay", "gio", "chu", "truong")


@functools.lru_cache(None)
def roi(ten, min_=False):
    return Roi(ten, min_)


def nhip_nhun(t, bien=.030, lech=0.0):
    """Nhún theo phách: bẹp nhanh đúng phách rồi bật lên."""
    b = t / BEAT - lech
    x = (b - np.floor(b)) * BEAT
    return -bien * np.exp(-x / .07) * np.cos(2 * np.pi * 4.2 * x)


def ve_coc(T, ten, t=0.0, mo=0.0, nh=0.0, tho=1.0, them=(), min_=False, **kw):
    """Vẽ một chú cóc trong toạ độ tranh gốc. mo: miệng 0..1; nh: bẹp/duỗi; tho: phập phồng."""
    u = list(them)
    if tho and ten in BUNG:
        c, r = BUNG[ten]
        u.append(phinh(c, r * 1.5, .035 * tho * np.sin(2 * np.pi * t / (BEAT * 4) + c[0] * .01), .6, 1))
    ds = [HAM[ten]] if ten in HAM else HAM2.get(ten, []) if mo else []
    if mo > .02:
        for g, m, p, s, d in ds:
            u.append(ham(g, m, d * mo, s, p))
    if nh:
        u.append(nhun(CHAN[ten][1], nh, CHAN[ten][0]))
    kw["doi"] = {**MAU.get(ten, {}), **(kw.get("doi") or {})}
    roi(ten, min_).ve(T, u, **kw)
    if mo > .02 and "lop" not in kw and not kw.get("chi_muc"):
        for g, m, p, s, d in ds:
            f = u[-1] if nh else (lambda q: q)
            a = f(np.float32([g, m]))
            mieng(T, a[0], a[1], d * mo, p, kw.get("cao", 0), kw.get("tuoi", 0))


def dat_coc(T, ten, x, y, s=1.0, lat=False, g=0.0):
    """Ngữ cảnh đặt chú cóc sao cho chân ở (x, y) trên màn hình."""
    c = CHAN[ten]
    return T.dat(mt(x, y, g=g, sx=-s if lat else s, sy=s, tx=c[0], ty=c[1]))


def buoc_nhay(b, k0, cao=120.0, dai=1.0, xa=.62):
    """Bước nhảy theo phách b: bật ở phách k0 - xa, tiếp đất đúng k0. Trả về (đi được 0..1, độ cao, bẹp/duỗi)."""
    x = (b - k0 + xa) / xa
    if x <= 0:
        return 0.0, 0.0, -.16 * np.exp(-((b - k0 + xa) * BEAT / .05) ** 2) if x > -.25 else 0.0
    if x >= 1:
        y = (b - k0) * BEAT
        return 1.0, 0.0, -.20 * np.exp(-y / .06) * np.cos(2 * np.pi * 5 * y)
    return x, cao * 4 * x * (1 - x), .20 * np.cos(np.pi * x) ** 2 * np.sin(np.pi * min(1, x * 3)) + .03


def lop_hoc(T, t, mo=None, bo=(), chi=None, nh=.022, tho=1.0, **kw):
    """Cả lớp học. mo: {tên: 0..1}; bo: các hình bỏ qua; chi: chỉ vẽ các hình này."""
    mo = mo or {}
    for i, n in enumerate(THU_TU):
        if n in bo or (chi and n not in chi):
            continue
        if n in NGUOI:
            ve_coc(T, n, t, mo.get(n, 0), nhip_nhun(t, nh, (i % 3) * .06), tho, **kw)
        else:
            roi(n).ve(T, **{**kw, "doi": {**MAU.get(n, {}), **(kw.get("doi") or {})}})
