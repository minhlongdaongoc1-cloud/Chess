"""Nhạc của phim "Khắc", viết và tổng hợp bằng code trên đúng lưới nhịp của hình (nhip.py): 163,64 BPM, một phách là một năm.

Nét nhạc chính là sáu dấu thanh của "Đại học Quốc gia Hà Nội": nặng nặng / sắc ngang / huyền nặng -> rê rê / la son / mi rê.
Đàn bầu nói nó lần đầu ở 1906, đàn nguyệt lấy làm câu đàn ở 1930, cả dàn hô ở 1993, rồi vút lên giọng mi cho tám nhịp cuối.
Đoạn vượt thác ở điệu Nam (rê fa son la đô), qua cổng thì sang điệu Bắc có quãng ba trưởng: tối thành sáng.
Tiếng khắc nhỏ ở mỗi phách là một năm được chạm lên viền ván.

    NHAC_KHO=thư_mục_nhớ PIPER_VI=….onnx python music.py THU_MUC [--bang] [--stem]
        ->  khac.wav (48 kHz, 24 bit)
"""
import os
import sys
from concurrent.futures import ThreadPoolExecutor

O_DAY = os.path.dirname(os.path.abspath(__file__))
os.environ.setdefault("PIPER_VI", os.path.join(O_DAY, "..", "moc", "giong", "vi_VN-vais1000-medium.onnx"))

from nhaccu_khac import *                                            # phải nạp trước: đặt độ dài đoạn nhạc
import pyloudnorm
from pedalboard import Compressor, HighShelfFilter, LowShelfFilter, PeakFilter, Pedalboard

import giong_noi
from giong_noi import am, bay

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))         # nhip.py của phim này, không phải của phim trước
import nhip as G
from nhip import BEAT, P

OUT = sys.argv[1] if len(sys.argv) > 1 else "out"
os.makedirs(OUT, exist_ok=True)
HAT = {"ngang": [(0, -.6), (.10, 0), (.85, 0), (1, -.8)], "sac": [(0, -3.4), (.14, -2.8), (.42, 0), (1, .3)], "huyen": [(0, 2.2), (.18, 1.7), (.48, 0), (1, -.4)],
       "hoi": [(0, 0), (.22, -.8), (.50, -3.0), (.80, 0), (1, .2)], "nga": [(0, -1.6), (.28, -2.4), (.40, -3.6), (.47, .2), (1, .3)], "nang": [(0, .7), (.18, 0), (.70, -.2), (1, -3.0)],
       "ho": [(0, -2.0), (.25, 0), (.7, 0), (1, -1.0)]}                  # dấu thanh khi hát: vuốt vào, rồi đậu đúng nốt của hoà âm
giong_noi.THANH.update({"h_" + k: v for k, v in HAT.items()})

# ============================================================= CÁCH GHI ====
TEN = {"C": 0, "C#": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "G": 7, "G#": 8, "Ab": 8, "A": 9, "Bb": 10, "B": 11}
parts, uon, bao = {}, {}, {}


def m(s):
    return TEN[s[:-1]] + 12 * (int(s[-1]) + 1) if isinstance(s, str) else s


def hop(s):
    """"D2 A2 D3" -> các nốt midi."""
    return [m(q) for q in s.split()]


def cau(b, s):
    """"D4/.5 -/1 A4" -> [(phách, độ dài, nốt)]; không ghi độ dài là nửa phách."""
    o = []
    for q in s.split():
        n, _, d = q.partition("/")
        d = float(d or .5)
        if n != "-":
            o.append((b, d, m(n)))
        b += d
    return o


def part(name, bank, prog):
    return parts.setdefault(name, (bank, prog, []))[2]


tranh, nguyet, ken, nhi, taiko, timp, trung_ = (part(*q) for q in (("tranh", 0, 107), ("nguyet", 0, 106), ("ken", 0, 111), ("nhi", 0, 110), ("taiko", 0, 116), ("timp", 0, 47), ("harp", 0, 46)))
day_, mar, trem, pizz, tram_ = (part(*q) for q in (("day", 0, 48), ("mar", 0, 48), ("trem", 0, 44), ("pizz", 0, 45), ("tram", 0, 43)))
horn, tbn, tuba, tpt, choir, ooh, glock = (part(*q) for q in (("horn", 0, 60), ("tbn", 0, 57), ("tuba", 0, 58), ("tpt", 0, 56), ("choir", 0, 52), ("ooh", 0, 53), ("glock", 0, 9)))
uon["ken"], uon["nhi"] = [(0, 0)], [(0, 0)]

xuong, giay, trong, con, go_, dong_, bau_, sao_, tre, nguoi, fx, dem, tram, vach = (buf() for _ in range(14))
NHAN = []                                                            # cú trống lớn: tiếng trầm và đệm né


def F(dst, x, b, g=1.0, pan=0.0):
    """Đặt một tiếng vào phách b."""
    put(dst, x, P(b), g, pan)


def T_(b, v=1.0, f=55.0, pan=0.0, da=1.0, dur=1.3):
    """Trống cái."""
    if v >= .55:
        NHAN.append((P(b), min(1, v)))
    put(trong, tung(.95 * v, f, dur, da), P(b), 1, pan)
    taiko.append((P(b), .5, 41 if f < 60 else 45, 127 * min(1, v) ** .7))


def t_(b, v=1.0, pan=None, f=178.0):
    """Trống con."""
    put(con, tcon(v, f * rng.uniform(.985, 1.015)), P(b) + rng.uniform(-.002, .002), 1, rng.choice([-.4, .4]) if pan is None else pan)


def go(b, big="", con_="", cac_="", senh_="", chum_="", mo="", v=1.0, v1=None):
    """Lưới móc kép, bốn dấu một phách: hoa = mạnh, thường = vừa, o = nhẹ."""
    n = max(len(s.replace("|", "").replace(" ", "")) for s in (big, con_, cac_, senh_, chum_, mo))
    lv = lambda c: 1.0 if c.isupper() else .34 if c == "o" else .66
    for s, kind in ((big, "T"), (con_, "t"), (cac_, "c"), (senh_, "s"), (chum_, "x"), (mo, "m")):
        for i, c in enumerate(s.replace("|", "").replace(" ", "")):
            if c == ".":
                continue
            w = lv(c) * (v if v1 is None else v + (v1 - v) * i / max(n - 1, 1))
            q = b + i / 4
            if kind == "T":
                T_(q, w)
            elif kind == "t":
                t_(q, w, (-.45, .30, -.15, .45)[i % 4])
            elif kind == "c":
                F(go_, cac(.62 * w, (1, 1.06)[i % 2]), q, 1, .35)
            elif kind == "s":
                F(dong_, senh(.55 * w, i % 7), q)
            elif kind == "x":
                F(dong_, chum(.55 * w, .42 if c != "X" else 1.5, 3 + i % 3), q)
            elif kind == "m":
                F(go_, coc(.62 * w, (560, 700)[c in "nN"]), q, 1, -.35)


def ron(b0, b1, n, v0, v1, f=178.0, cong=1.6):
    """Vê trống con dồn dần."""
    for i in range(n):
        q = i / n
        t_(b0 + (b1 - b0) * q, v0 + (v1 - v0) * q ** cong, (-.35, .35)[i % 2], f)


def DONG(b, d, s, v=1.0):
    """Kèn đồng: nốt thấp cho tuba, giữa cho trombone và horn, cao cho trumpet."""
    for n in hop(s) if isinstance(s, str) else s:
        a = (P(b), d * BEAT * .96, n, 122 * v)
        (tuba if n < 45 else tbn).append(a)
        if 45 <= n < 70:
            horn.append(a)
        if n >= 62:
            tpt.append((a[0], a[1], n, 112 * v))


def VI(b, d, s, v=1.0, dst=None):
    for n in hop(s) if isinstance(s, str) else s:
        (day_ if dst is None else dst).append((P(b), d * BEAT, n, 118 * v))


def CA(b, d, s, v=1.0, dst=None):
    for n in hop(s) if isinstance(s, str) else s:
        (choir if dst is None else dst).append((P(b), d * BEAT, n, 118 * v))


def TRAM(b, d, n, v=1.0):
    """Bè trầm: contrabass, lót một lớp sin."""
    n = m(n)
    tram_.append((P(b), d * BEAT * .95, n + 12 if n < 36 else n, 118 * v))
    t = tt(d * BEAT + .05)
    f = float(hz(n if n < 43 else n - 12))
    x = np.tanh(1.6 * (np.sin(2 * np.pi * f * t) + .28 * np.sin(4 * np.pi * f * t))) * np.exp(-t / max(.25, d * BEAT))
    put(tram, fades(x, .005, .05), P(b), .50 * v)


def LUYEN(ten, dst, b, s, v=1.0, vuot=-.9, quang=()):
    """Kèn bầu, nhị: nốt nào cũng vuốt vào từ dưới, nốt dài thì rung."""
    for q, d, n in cau(b, s):
        t, L_ = P(q), d * BEAT
        for o in (0, *quang):
            dst.append((t, L_ * .97, n + o, 116 * v))
        u = uon[ten]
        a = [(t - .001, vuot), (t + .038, 0)]
        if L_ > .24:
            for i, z in enumerate(np.arange(.13, L_ - .03, .0455)):
                a.append((t + z, (.26 if i % 2 else -.20) * min(1, (z - .08) / .2)))
        a.append((t + max(L_ * .93, .045), 0))
        u.extend(a)


def TR(b, s, d=.9, v=1.0, tang=0.0):
    """Đàn tranh: cả chùm, có thể rải."""
    for i, n in enumerate(hop(s) if isinstance(s, str) else s):
        tranh.append((P(b) + i * tang, d * BEAT, n, 112 * v))


def A_(b0, b1, tu, den, v=1.0, thang=(2, 4, 7, 9, 11), dst=None):
    """Tiếng á của đàn tranh: lướt cả hàng dây."""
    tu, den = m(tu), m(den)
    ds = [n for n in range(min(tu, den), max(tu, den) + 1) if n % 12 in thang]
    ds = ds if den > tu else ds[::-1]
    for i, n in enumerate(ds):
        (tranh if dst is None else dst).append((P(b0) + (P(b1) - P(b0)) * i / len(ds), .8, n, (62 + 50 * i / len(ds)) * v))


def NG(b, s, v=1.0, day=(0,)):
    """Đàn nguyệt."""
    for i, (q, d, n) in enumerate(cau(b, s)):
        for o in day:
            nguyet.append((P(q) + rng.uniform(-.003, .003), max(d, .5) * BEAT, n + o, (108 if i % 2 == 0 else 92) * v))


def BAU(b, diem, dai, v=1.0, **k):
    """Đàn bầu: diem = [(phách kể từ lúc gảy, nốt)], dai tính bằng phách."""
    F(bau_, bau([(q * BEAT, m(n)) for q, n in diem], dai * BEAT, v, **k), b)


def SAO(b, s, v=1.0, vib=1.0, gap=.94):
    """Sáo: từng nốt, có láy vào từ dưới."""
    for q, d, n in cau(b, s):
        L_ = max(d * BEAT * gap, .075)
        F(sao_, sao([(0, n - (1.2 if d >= .5 else .5)), (.030, n)], L_, v, vib), q)


def TRE(b, n, v=1.0, pan=0.0):
    F(tre, trung(m(n), v), b, 1, pan)


def NOI(xc, b, g=1.0, pan=0.0):
    """Giọng: nguyên âm rơi đúng phách."""
    x, c = xc
    put(nguoi, x, P(b) - c, g, pan)


LOI = [(16, .6), (17, .6), (18, .8), (64, .7), (65, .7), (66, 1.4)]       # (phách, dài) của từng tiếng hô: nhạc đệm né và giọng được kéo lên cho rõ


def HO(chu, n, b, d, thanh="ngang", g=1.0, seed=0, tre_=True, lon=True):
    """Cả sân cùng hô: người lớn một quãng tám dưới, trẻ con ở trên. chu = (cả câu, thứ tự chữ): cắt chữ ra từ câu đọc liền thì nghe rõ hơn đọc rời."""
    n, ch = m(n), .80 if d < .5 else 1.15
    LOI.append((b, d))
    if lon:
        NOI(bay(chu, n - 12, d * BEAT, 10, .008, (.88, 1.02), .8, seed, thanh="h_" + thanh, cham=ch), b, 1.0 * g)
    if tre_:
        NOI(bay(chu, n, d * BEAT, 10, .008, (1.06, 1.26), .95, seed + 1, thanh="h_" + thanh, cham=ch), b, .85 * g)


def LON(b, v=1.0, f1=36.7, dur=3.0, chi=True):
    """Cú lớn: sấm trầm, ba mặt trống, chiêng, chũm choẹ."""
    F(fx, boom(1.25 * v, 120, f1, dur), b)
    for f, p in ((50, 0), (58, -.45), (66, .45)):
        T_(b, 1.0 * v, f, p)
    if chi:
        F(dong_, chieng(1.0 * v, 5.0, 2), b)
        F(dong_, chum(1.0 * v, 2.2, 4), b)


def HUT(b0, b1, v=1.0, seed=2):
    """Hút vào trước cú gõ: chiêng đảo ngược."""
    d = P(b1) - P(b0)
    x = nguoc(chieng(1.0, max(d * 1.2, .5), seed, .15))[-int(d * SR):]
    F(dong_, fades(chuan(x, .8) * (np.linspace(0, 1, len(x)) ** 1.6)[:, None], .01, .004), b0, v)


def VUT(b, v=.7, up=.6, down=.3, pan=(-.6, .6), lo=350, hi=5200):
    """Tiếng vút, đỉnh ở phách b; up, down tính bằng phách."""
    whoosh(P(b), fx, v, up * BEAT, down * BEAT, lo, hi, pan)


IN = lambda b, v=1.0, seed=0, t=1.0: F(giay, phap(v, int(b * 4) + seed, t), b)
QUAC = lambda b, v=.5, f=150, pan=0.0, seed=0: F(xuong, coc_keu(v, f, .13, 1.25, seed), b, 1, pan)

# mỗi phách một vạch khắc trên viền ván; mười năm một vạch dài
gieo(1)
for k in range(3, 121):
    if k == 86:
        continue
    lon = .30 if k < 8 else .42 if 16 <= k < 20 else .50 if 59 <= k < 76 else .20
    F(vach, khac_nho(lon * (1.35 if (k + 6) % 10 == 0 else 1), .82 if (k + 6) % 10 == 0 else 1.0), k, 1, .55)

# ================================================== 0–8 · XƯỞNG KHẮC ===
gieo(2)
for k, v in ((0, 1.0), (1, .88), (2, 1.0)):
    F(xuong, nhat_duc(v, 11 + k, 1.0), k)
    T_(k, (.62, .50, .66)[k], 49, 0, .5, 1.5)
F(fx, swept(P(1.5), [(0, 260), (P(.8), 900), (P(1.5), 300)], [(0, 0), (P(.8), .5), (P(1.5), 0)], .9), 2.05, .55)
VI(2.15, 5.85, "D2 A2 D3", .62)
F(dong_, loe(P(.42), .62), 2.86)
F(giay, giay_bay(P(.58), .50), 3.42)
F(giay, giay_dap(.95), 4); T_(4, .60, 52)
F(xuong, xoa(P(.92), 1.0, -.85, .85, 3), 4.52); F(xuong, xoa(P(.92), 1.0, .85, -.85, 4), 5.52)
go(4, "", "....|..o.|..oo|o.oooo", "..o.|c.o.|c.oo|c.cc", "", "", "", .75)
T_(5, .38, 62); T_(6, .42, 62); T_(7, .50, 62)
NG(4.5, "D3 D3 D3 D3 D3 D3/.25 D3/.25 D3/.25 D3/.25", .62, (0, 7))
F(giay, boc_giay(P(1.31), 1.0), 6.66)
F(fx, dan_len(P(1.7), 50, 74, .55, 1), 6.3); HUT(6.6, 8, .75)
VUT(7.94, .75, .62, .22, (-.3, .3), 500, 7000)
bao["day"] = [(0, 0), (2.15, .15), (4, .55), (7.9, 1.25), (8, 1)]

# ========================================================= 8–12 · 1906 ===
gieo(3)
LON(8, .92); IN(8, .8)
VI(8, 2.3, "D2 A2 D3 A3 D4 A4", .95); DONG(8, 1.9, "D2 A2 D3 A3 D4", .92); CA(8, 2.3, "D3 A3 D4 A4", .75)
F(giay, cop(.95), 9); IN(9, .75); F(go_, cac(.6), 9, 1, .3)
for i, (q, n) in enumerate(cau2 for cau2 in ((8.5, "D4"), (9, "D4"), (9.5, "A4"), (10, "G4"), (10.5, "E4"), (11, "D4"))):   # đàn bầu nói sáu dấu thanh
    n = m(n)
    BAU(q, [(0, n + (-2, -2, -3, 2, 3, 2)[i]), (.16, n)], 1.6 if i < 5 else 1.2, .95, bright=1.05, t60=1.6)
for k, ns in ((9, "D5 E5 G5 A5"), (10, "E5 G5 A5 B5")):                # bốn chữ số nhún
    for i, n in enumerate(hop(ns)):
        TRE(k + i * .125, n, .62, -.5 + .33 * i); TR(k + i * .125, [n], .5, .8)
go(8, "....|....|....|....", "....|..oo|o.oo|oooo", "....|..o.|c.oo|c.cc", "", "", "", .9)
ron(11, 12, 8, .22, .85)
VI(10.4, 1.6, "A4 D5 E5 A5", .95, trem); bao["trem"] = [(10.4, .10), (11.9, 1.35), (12, .9)]
F(fx, dan_len(P(1.55), 50, 74, .85, 2), 10.45); HUT(10.8, 12, .7)

# ================================================ 12–16 · BỐN BẢN MÀU ===
gieo(4)
MAU = [(12, "son", "ngang", "A4", "D2 D3 A3 E4 A4 D5"), (13, "hoè", "huyen", "G4", "G2 D3 G3 B3 D4 G4"), (14, "chàm", "huyen", "E4", "E2 E3 B3 D4 G4 B4"), (15, "than", "ngang", "A4", "A2 E3 A3 D4 E4 A4")]
for k, w, th, n, ch in MAU:
    IN(k, 1.0); T_(k, 1.0, 52); T_(k, .7, 66, .4)
    F(fx, boom(.62, 110, (36.7, 49.0, 41.2, 55.0)[k - 12], 1.2, .6), k)
    DONG(k, .55, ch, .95); VI(k, .8, ch, .95); HO(("Son, hoè, chàm, than!", k - 12), n, k, .62, th, .95, k * 7, True, False)
    HUT(k - .42, k, .35, k)
F(dong_, chum(.7, 1.4, 5), 15)
NG(12, "D4 D4 A3 D4 G3 G4 D4 G4 E4 B3 E4 G4 A3 A4 E4 A4", .95, (0, -12))         # son: đàn nguyệt vào
LUYEN("nhi", nhi, 12, "D5/1", .95)
for b, ns in ((13, "G4 B4 D5 G5"), (14, "E4 G4 B4 E5"), (15, "A4 D5 E5 A5")):     # hoè: đàn tranh vào
    for i, n in enumerate(hop(ns)):
        TR(b + i / 4, [n], .7, .92)
SAO(14, "B5/.25 D6/.25 B5/.25 G5/.25 A5/.25 B5/.25 D6/.25 E6/.25", .60)           # chàm: sáo vào
go(12, "", "....|..oo|..t.|..tt", "..c.|..c.|c.cc|....", "....|....|s.s.|ssss", "", "", .85)
go(15, "..T.", "tttT")                                                            # than: dàn trống vào

# ================================================= 16–24 · ĐỌC BÀI ===
gieo(5)
IN(16, .85); IN(17, .85); IN(18, .85)
for k, w, d, n in ((16, "nhân", .62, 50), (17, "chi", .62, 50), (18, "sơ", .80, 50)):
    NOI(am(("Nhân chi sơ!", k - 16), n, d * BEAT, "h_ngang", .84, .04, .15, -1.5, .30, cham=1.2), k, 1.15, (.25, -.25, .2)[k - 16])
    NOI(am(("Nhân chi sơ!", k - 16), n - 12, d * BEAT, "h_ngang", .82, .10, 0, -1.5, .4, cham=1.2), k, .45)
    T_(k, .62, 58); F(go_, coc(.40, 520), k + .5, 1, -.3)
    F(tram, sub808([(0, 38), (.3, 38)], .34, .30, 1.6, .20), k)
VI(16, 3.0, "D2 A2 D3", .50)
for k, p in ((16.92, (.2, 1)), (17.92, (-.2, -1)), (18.92, (.2, 1))):
    VUT(k, .50, .34, .12, p, 500, 6500)
F(go_, coc(1.15, 640), 19); F(go_, cac(.7), 19)                                   # thầy gõ thước: cốc!
for i, (f, p) in enumerate(((150, -.6), (205, .5), (178, .1), (240, .8), (128, -.2))):
    QUAC(19.07 + .05 * i, .50, f, p, i)
F(xuong, coi([(0, 62), (.13, 81)], .15, .28, .15), 19.05)
CAO = [(20, "D2 A2 D3 A3 D4", 36.7), (21, "E2 B2 E3 B3 E4", 41.2), (22, "G2 D3 G3 D4 G4", 49.0), (23, "A2 E3 A3 E4 A4 E5", 55.0)]
for i, (k, ch, f1) in enumerate(CAO):                                             # bốn bản của toà nhà, mỗi bản một tầng
    v = .86 + .07 * i
    HUT(k - .45, k, .42 + .06 * i, 5 + i); IN(k, .95); T_(k, v, 50 + 3 * i); T_(k, .7 * v, 64, .45); F(fx, boom(.62 + .10 * i, 115, f1, 1.3, .6), k)
    DONG(k, .8, ch, v); VI(k, .95, ch, v); F(dong_, chum(.35 + .15 * i, .9, 6), k)
go(20, "", "..oo|..tt|..tt|t.tt", "..c.|..c.|..cc|....", "", "", "", .8, 1.0)
ron(23.5, 24, 4, .5, 1.0)

# ======================================== 24–39 · TOÀ NHÀ, MẶT TRỜI ===
gieo(6)
for k, w, th, n, d, ch in ((24, "tính", "sac", "A4", .62, "D2 D3 A3 D4 A4"), (25, "bản", "hoi", "E4", .62, "A2 E3 A3 E4 A4"), (26, "thiện", "nang", "D4", .80, "G2 D3 G3 B3 D4")):
    HO(("Tính bản thiện!", k - 24), n, k, d, th, 1.25, k * 5, True, False); NOI(bay(("Tính bản thiện!", k - 24), m(n) - 12, d * BEAT, 6, .010, (.95, 1.1), .6, k, thanh="h_" + th, cham=1.15), k, .55)
    IN(k, .8); T_(k, .85, 54); DONG(k, .5, ch, .80); VI(k, .9, ch, .85); CA(k, .9, [q for q in hop(ch) if q > 54], .70)
for i, n in enumerate(hop("D5 E5 A5")):                                          # ba chữ nhún nối nhau
    F(go_, coc(.62, (520, 610, 760)[i]), 27 + .16 * i, 1, -.4 + .4 * i); pizz.append((P(27 + .16 * i), .3, n, 104)); TRE(27 + .16 * i, n, .5)
go(24, "", "..o.|..oo|..o.|..tt", "..c.|..c.|..c.|..cc", "..s.|..s.|..s.|s.s.", "", "", .9)
IN(28, .8); IN(29, .8)
for b in (28, 32, 36):                                                            # câu đàn nguyệt: chính là nét nhạc chủ đạo
    NG(b, "D4 D4 A4 G4 E4 D4 E4 G4" if b < 36 else "D4 D4 A4 G4 E4 D4/.25 E4/.25", (.95, 1.0, 1.05)[(b - 28) // 4], (0, -12))
    for q, d, n in cau(b, "D5 D5 A5 G5 E5 D5 E5 G5" if b < 36 else "D5 D5 A5 G5 E5 D5"):
        if b >= 32:
            TR(q, [n], .6, .80)
for k, n in zip(range(28, 39), "D2 D2 G2 A2 D2 D2 D2 D2 D2 D2 D2".split()):
    TRAM(k, .5, n, .9); TRAM(k + .5, .4, n, .55)
go(28, "T...|..t.|T...|..t.", "..o.|o.oo|..o.|o.tt", "c.c.|c.c.|c.c.|c.cc", "..s.|..s.|..s.|..ss", "", "", .78)
for i in range(21):                                                               # cóc nhảy: nửa phách một cú đáp
    F(go_, coc(.34 + .010 * i, (500, 640)[i % 2] * (1 + .006 * i)), 28 + i * .5, 1, (-.5, .5)[i % 2])
for i, b in enumerate((32, 32.5, 33, 33.5, 34, 34.5, 35, 35.6)):
    QUAC(b, .26, (150, 190, 165, 215)[i % 4], (-.4, .4)[i % 2], 20 + i)
SAO(30, "B5/.5 A5/.25 G5/.25 A5/.75 B5/.25", .42)
for i, (k, n) in enumerate(zip(range(32, 39), "D5 E5 G5 A5 B5 D6 E6".split())):   # mặt trống đồng: bảy băng hoa văn, băng sau rộng hơn băng trước
    v = .55 + .085 * i
    IN(k, .55 + .07 * i); T_(k, v, 52); T_(k, .6 * v, 64, (-.45, .45)[i % 2]); F(dong_, chum(.18 + .11 * i, .5 + .12 * i, 7), k); F(dong_, chieng(.14 + .09 * i, 2.4, 3), k)
    F(fx, boom(.30 + .10 * i, 110, 36.7, 1.0, .6), k)
    VI(k, .96, [m(n), m(n) - 12], .72 + .04 * i); VI(k, .98, "D3 A3 D4", .75, trem)
    if i >= 2:
        DONG(k, .7, [38, 50, 57, m(n) - 12, m(n) - 24], .62 + .07 * i)
    if i >= 3:
        CA(k, .95, [50, 57, 62, m(n) - 12], .5 + .07 * i)
    c = (2, 2, 3, 4, 4, 6, 8)[i]                                                  # tiếng trống trường dồn dần
    for j in range(1, c):
        t_(k + j / c, (.24 + .10 * i) * (.8 + .2 * j / c), (-.3, .3)[j % 2])
bao["trem"] += [(31.9, .9), (32, .25), (38.6, 1.5), (39, .9)]
F(fx, dan_len(P(3.9), 38, 74, .95, 3), 35.05); HUT(37.4, 39, 1.0)

# ================================================== 39–50 · 1945, TRỐNG HỘI ===
gieo(7)
LON(39, 1.05); IN(39, 1.0)
DONG(39, .95, "D2 A2 D3 A3 D4 A4 D5", 1.0); VI(39, 1.0, "D2 A2 D3 A3 D4 A4 D5", 1.0); CA(39, 1.0, "D3 A3 D4 A4 D5", .95)
for k, a, c, ch, f1 in ((40, "D4", "D4", "D2 A2 D3 A3", 36.7), (42, "A4", "G4", "F2 C3 F3 C4", 43.65), (44, "D4", "G4", "Bb1 F2 Bb2 F3 Bb3", 58.3)):   # đại học / quốc gia / việt nam
    IN(k, 1.0); T_(k, 1.0, 52); T_(k, .8, 64, -.4); T_(k + .5, .85, 58, .4); F(fx, boom(.75, 115, f1, 1.4, .6), k); F(dong_, chum(.6, .9, 8), k)
    for j, n in enumerate((a, c)):
        if k == 44 and j:
            ch = "C2 G2 C3 G3 C4"
        DONG(k + j * .5, .46, hop(ch) + [m(n), m(n) + 12], .98); VI(k + j * .5, .5, hop(ch) + [m(n), m(n) + 12], .95); CA(k + j * .5, .5, [m(n) - 12, m(n)], .80)
        LUYEN("ken", ken, k + j * .5, n[0] + "5/.46", .95)
go(39, "..o.|...o|T.ot|...o|TtTT|...o", ".ttt|.t.t|ttTt|.t.t|tTtT|.t.t", "..c.|..c.|C.cc|..c.|cccc|..c.", "..s.|s.s.|ssss|s.s.|ssss|s.s.", "....|....|x...|....|x...|....", "", .98)
for i, (k, p, ch) in enumerate(((45, -.6, "D2 D3 A3 D4 D5"), (46, 0, "F2 F3 C4 F4 F5"), (47, .6, "G2 G3 D4 G4 G5"), (48, -.55, "A2 A3 E4 A4 A5"), (48.5, 0, "C3 C4 G4 C5"), (49, .5, "D2 A2 D3 A3 D4 A4 D5 A5"))):
    v = .98 + .035 * i                                                            # sáu cú: chồng chữ co giãn theo chỗ gõ
    T_(k, v, 50, p); T_(k, .9 * v, 60, p * .5); T_(k, .6, 72, -p); F(fx, boom(.70 + .06 * i, 120, (36.7, 43.65, 49, 55, 65.4, 36.7)[i], 1.2, .7), k); F(dong_, chum(.45 + .08 * i, .7 if k < 49 else .5, 9), k)
    DONG(k, .40, ch, .95); VI(k, .45, ch, .95)
    HO("hây", 62 + (0, 3, 5, 7, 10, 12)[i], k, .40, "ho", .62, 60 + i)
go(45, "", ".ttt|.ttt|.ttt|.t.t", "..c.|..c.|..cc|....", "ssss|ssss|ssss|ssss", "", "", .95, 1.1)
F(giay, cuon_giay(P(.98), 1.0), 49.08)                                            # cả tờ hồng điều cuốn đi

# =================================================== 50–59 · 1956, CÓC CHƠI CHỮ ===
gieo(8)
for k, v, ch in ((50, .8, "D3 A3 D4"), (51, .55, "D3 A3 D4"), (52, .8, "G2 D3 G3")):
    IN(k, .85 * v + .1); T_(k, .62 * v, 60); VI(k, .5, ch, .7, pizz); VI(k, .9, ch, .45)
SAO(50, "A5/.5 B5/.25 A5/.25 G5/.5 E5/.5 D5/.25 E5/.25 G5/.5", .80)
SAO(53, "-/.5 A5/.25 G5/.25 -/.5 B5/.25 A5/.25 -/.5 D6/.25 B5/.25 -/.5 E6/.25 D6/.25 -/.5 B5/.25 A5/.25", .74)
for i, (k, n, th) in enumerate(zip(range(53, 59), "D5 E5 G5 A5 B5 D6".split(), "D2 E2 G2 A2 B1 D2".split())):   # toán lý hoá sinh văn sử: mỗi môn một bậc
    n = m(n)
    IN(k, .62); F(go_, coc(.85, 380 + 70 * i), k, 1, (-.6, .6, -.7, .1, -.1, .2)[i]); TRE(k, n, .90, (-.5, .6, -.6, .1, -.1, .2)[i]); TR(k, [n - 12, n], .8, 1.0)
    pizz.append((P(k), .3, n - 12, 112)); pizz.append((P(k), .3, n - 24, 108)); glock.append((P(k), .5, n + 12, 74)); T_(k, .48, 66); TRAM(k, .45, th, .85)
    QUAC(k + .02, .70, (170, 140, 230, 118, 200, 185)[i], (-.6, .6, -.7, .1, -.1, .2)[i], 40 + i)
    F(xuong, coi([(0, 74 + i), (.10, 86 + i)], .11, .13, .1), k - .48, 1, (-.6, .6, -.7, .1, -.1, .2)[i])
NG(50, "D4 D3 A3 D3 G3 D3 E4 E3 -/.5 D4 -/.5 E4 -/.5 G4 -/.5 A4 -/.5 B4", .80)
go(50, "", "..o.|..o.|..o.|..oo|..o.|..oo|..o.|..oo|", "c.c.|c.c.|c.cc|..c.|..c.|..c.|..c.|..cc", "..s.|..ss|..s.|..ss|..s.|..ss|..s.|..ss", "", "", .80)
F(sao_, sao([(0, 86), (.06, 86), (.30, 50)], .32, .70), 58)                       # chui vào lòng mực đen
F(fx, swept(P(.80), [(0, 5200), (P(.70), 140), (P(.80), 90)], [(0, 0), (P(.45), .8), (P(.68), 1.2), (P(.80), 0)], 1.0), 58.28, 1.1)
A_(58.36, 59, "D6", "D3", .8, (2, 5, 7, 9, 0))

# ============================================= 59–76 · 1965, TRƯỜNG VÀO RỪNG ===
gieo(9)
T_(59, .60, 44, 0, .25, 1.8)
F(dem, de_men(P(16.2), 1.0, 1), 59.3); F(dem, la_tre(P(17.5), .8, 4), 59)
F(xuong, dien(.75), 59.9); F(sao_, chuong(74, .22, 2.6), 60); F(sao_, chuong(81, .12, 2.6), 60)
BAU(60, [(0, "G4"), (.22, "G4"), (.55, "F4")], 2.2, .95, vowel="ô", t60=2.6)       # trường vào rừng: ba dấu huyền đi xuống
BAU(61, [(0, "F4"), (.20, "F4"), (.55, "D4")], 2.2, .92, vowel="a", t60=2.6)
BAU(62, [(0, "D4"), (.25, "D4"), (.60, "C4"), (1.1, "C4"), (1.35, "D4")], 3.4, .95, vowel="ô", t60=3.4)
BAU(64, [(0, "F4"), (.16, 64.0), (.36, 63.6), (.52, "G4")], 2.0, .95, vowel="u", t60=2.6)   # chữ vẫn: hai dấu ngã, gãy rồi bật
BAU(65, [(0, "G4"), (.16, 66.0), (.36, 65.6), (.52, "A4")], 2.0, .97, vowel="â", t60=2.6)
BAU(66, [(0, "A4"), (.12, "A4"), (.62, "D5")], 6.0, 1.15, vowel="a", t60=5.2, vib=1.2)      # sáng: dấu sắc vút lên
for k, w, th, n, d in ((64, "chữ", "nga", 65, .7), (65, "vẫn", "nga", 67, .7), (66, "sáng", "sac", 69, 1.5)):
    NOI(bay(("Chữ vẫn sáng!", k - 64), n, d * BEAT, 5, .010, (1.10, 1.28), .7, k, thanh="h_" + th, cham=1.2, hoi=.18), k, .46)
NEN = [(60, 4, "D2 A2 F3 A3 E4"), (64, 1, "Bb1 F2 D3 F3 C4"), (65, 1, "C2 G2 E3 G3 D4"), (66, 3.2, "D2 A2 F#3 A3 E4 A4"), (69, 3, "Bb1 F2 D3 A3 C4 F4"), (72, 2, "G1 D2 Bb2 F3 A3 D4"), (74, 2.1, "A1 E2 G2 D3 E3 A3")]
for k, d, ch in NEN:
    VI(k, d + .25, ch, .62)
CA(66, 3.2, "F#4 A4 D5", .52, ooh); CA(69, 3, "F4 A4 D5", .48, ooh)
for i in range(22):                                                               # đom đóm, sao
    q = 66.6 + i * .24
    n = hop("A5 D6 E6 F#6 A6" if q < 69 else "A5 C6 D6 F6 A6")[(i * 3) % 5]
    glock.append((P(q), .6, n, 30 + 1.0 * (i % 7))); trung_.append((P(q + .06), .9, n - 12, 44 + 2 * (i % 5)))
SAO(69, "A5/1 G5/.5 F5/.5 D5/1.5", .30, 1.3); F(sao_, sao([(0, 77), (.06, 79), (P(1), 79), (P(1.25), 81)], P(2.0), .26, 1.3), 72.5)
F(dem, thac(P(7.4), [(0, 0), (P(2), .16), (P(3.2), .10), (P(4.4), .20), (P(5.4), .12), (P(7.4), .34)], .5, 5), 68.8)
for q, f, v in ((70.4, 820, .16), (71.5, 660, .26), (71.75, 990, .16), (72.7, 740, .22), (73.1, 1100, .14), (74.2, 620, .24), (74.6, 880, .16)):
    F(dem, giot(v, f), q, 1, np.sin(q * 5) * .6)
BAU(72, [(0, "D4"), (.3, "D4"), (.7, "C4")], 1.6, .62, t60=2.4); BAU(73, [(0, "C4"), (.2, "C4"), (.6, "A3")], 1.6, .62, t60=2.4); BAU(74, [(0, "A3"), (.3, "G3"), (1.0, "A3")], 2.4, .70, t60=3.0)
for b, v in ((72, .24), (73, .24), (74, .30), (74.5, .24), (75, .36), (75.5, .30)):
    T_(b, v, 46, 0, .3)
bao["day"] += [(58.5, 1), (59.8, .2), (61, 1), (63.8, .75), (66, 1.5), (68, 1.1), (71, 1.0), (75.9, .9), (76, 1)]

# ============================================== 76–86 · VƯỢT THÁC ===
gieo(10)
NHAY = [77, 78, 79, 80, 81, 81.5, 82, 82.5, 83, 83.5, 84, 84.25, 84.5, 84.75, 85, 85.25, 85.5]
T_(76, .80, 50); F(fx, boom(.62, 105, 36.7, 1.5, .4), 76)
DO_ = [n for n in range(m("A6"), m("D3") - 1, -1) if n % 12 in (2, 5, 7, 9, 0)]
for q, n in zip(75.04 + .93 * np.linspace(0, 1, len(DO_)) ** .62, DO_):               # trăng đổ xuống thành thác: lướt hàng dây từ cao xuống thấp, mỗi lúc một gấp
    tranh.append((P(q), .9, n, 58 + 50 * (q - 75)))
VUT(75.97, .62, .80, .45, (-.15, .15), 260, 6500); F(dem, thac(P(1.5), [(0, 0), (P(.55), .22), (P(.95), .85), (P(1.5), 0)], .9, 12), 75.1)
for i, k in enumerate(NHAY):                                                      # mỗi cú quẫy một tiếng trống, dồn dần
    v = .56 + .034 * i
    T_(k, v, 50 + .8 * i, (-.35, .35)[i % 2]); F(fx, toe(.30 + .018 * i, 30 + i, .7), k, 1, (-.4, .4)[i % 2])
ron(76, 78, 8, .16, .24); ron(78, 82, 32, .22, .55, 190); ron(82, 85, 24, .52, .85, 200); ron(85, 85.75, 9, .85, 1.1, 210)
F(dem, thac(P(10.2), [(0, .12), (P(2), .30), (P(6), .55), (P(9), .95), (P(9.75), 1.1), (P(10), 0), (P(10.2), 0)], .9, 8), 75.9)
OST = [(76, "D3 D3 F3 D3"), (77, "D3 D3 G3 F3"), (78, "F3 F3 A3 F3"), (79, "F3 F3 C4 A3"), (80, "G3 G3 C4 G3"), (81, "G3 G3 D4 C4"), (82, "Bb3 Bb3 D4 F4"), (83, "C4 C4 F4 A4"), (84, "D4 D4 A4 D5"), (85, "E4 E4 A4 E5")]
for b, s in OST:
    for i, n in enumerate(hop(s)):
        if b + i / 4 < 85.6:
            mar.append((P(b + i / 4), .075, n, 78 + 4.2 * (b - 76))); mar.append((P(b + i / 4), .075, n - 12, 74 + 4.2 * (b - 76)))
            if b >= 80:
                nguyet.append((P(b + i / 4), .16, n, 70 + 4 * (b - 76)))
for b, d, ch, v in ((76, 2, "D2 A2 D3 A3", .45), (78, 2, "F2 C3 F3 C4", .55), (80, 2, "G2 D3 G3 D4", .66), (82, 1, "Bb1 F2 Bb2 F3 D4", .85), (83, 1, "F2 C3 F3 C4 F4", .92), (84, .98, "D2 A2 D3 A3 D4 A4", .98), (85, .72, "A1 E2 A2 E3 A3 E4 A4", 1.0)):
    VI(b, d, ch, .75 * v + .1, trem); DONG(b, d, ch, v); CA(b, d, [n for n in hop(ch) if n > 48], .85 * v)
for k, w, th, n in ((82, "vượt", "nang", "D4"), (83, "vũ", "nga", "F4"), (84, "môn", "ngang", "A4")):
    IN(k, .85); HO(("Vượt vũ môn!", k - 82), n, k, .62, th, 1.2, k * 3); LUYEN("ken", ken, k, n[0] + "5/.8", .85); F(fx, boom(.62, 115, (58.3, 43.65, 36.7)[k - 82], 1.0, .5), k)
bao["trem"] += [(75.9, .9), (76, .45), (82, 1.0), (85.6, 1.5), (86, 0), (87, .9)]
F(fx, dan_len(P(5.1), 38, 81, 1.05, 4), 80.85); HUT(84, 86, 1.0)

# ================================================== 86 · 1992, LẶNG ===
F(xuong, giot(.50, 700, .5), 86.18); F(sao_, chuong(93, .07, 1.0), 86.18)
F(xuong, tho(P(.42), .22), 86.52)

# ============================================= 87–96 · QUA CỔNG, HOÁ RỒNG ===
gieo(11)
HUT(86.5, 87, .55, 7)
LON(87, 1.18, 36.7, 3.4); T_(87, 1.0, 44); F(fx, rong_gam(1.75, 1.30, 6), 86.93); IN(87, .8)
SANG = "D2 A2 D3 A3 D4 F#4 A4 D5"
DONG(87, .95, SANG, 1.0); VI(87, 1.0, SANG, 1.0); CA(87, 1.0, "D3 A3 D4 F#4 A4 D5", 1.0)
go(87, "....", "..tt", "....", "..ss", "", "", 1.0)
KHUC = [(88, "D2", "D2 A2 D3 A3 D4 F#4 A4"), (89, "G2", "G2 D3 G3 B3 D4 G4"), (90, "E2", "E2 B2 E3 G3 B3 E4 G4"), (91, "A1", "A2 E3 A3 D4 E4 A4")]
for k, r, ch in KHUC:
    DONG(k, .42, ch, .98); VI(k, .85, ch, .92); CA(k, .9, [n for n in hop(ch) if n > 54], .80)
    TRAM(k, .45, r, 1.0); TRAM(k + .75, .22, r, .8); IN(k, .9)
    for i in range(8):
        mar.append((P(k + i / 8 * 1.0), .08, m(r) + (24, 24, 31, 24, 36, 31, 24, 31)[i], 92 + 3 * (i % 2 == 0)))
go(88, "T..T|T.T.|T..T|TTTT", "..tt|.ttt|..tt|tttt", "", "ssss|ssss|ssss|ssss", "X.x.|X.x.|X.x.|x.x.", "", 1.0)
HO(("Hoá rồng!", 0), "A4", 88, .45, "sac", 1.2, 301); HO(("Hoá rồng!", 1), "D4", 88.5, .60, "huyen", 1.2, 303); IN(88.5, .9)
LUYEN("ken", ken, 88, "A5/.5 D5/.5 E5/.25 G5/.25 A5/.5 B5/.5 A5/.25 G5/.25 E5/.25 G5/.25 A5/.25 B5/.25", 1.0)
LUYEN("nhi", nhi, 88, "A5/.5 D5/.5 E5/.25 G5/.25 A5/.5 B5/.5 A5/.25 G5/.25 E5/.25 G5/.25 A5/.25 B5/.25", .9)
F(fx, boom(.62, 115, 49, 1.0, .5), 89); F(fx, boom(.62, 115, 41.2, 1.0, .5), 90); F(fx, boom(.62, 115, 55, 1.0, .5), 91)
F(fx, dan_len(P(1.05), 50, 81, .85, 5), 90.95); VUT(91.86, .85, .85, .25, (-.7, .5), 300, 7000)
TEN_TRUONG = [(92, "D4 D4", ("đại", "học"), ("nang", "nang"), ("D2 A2 D3 A3 D4 F#4", "D2 A2 D3 A3 D4 F#4"), 36.7),
              (93, "A4 G4", ("quốc", "gia"), ("sac", "ngang"), ("G2 D3 G3 B3 D4", "G2 D3 G3 B3 D4"), 49.0),
              (94, "E4 D4", ("hà", "nội"), ("huyen", "nang"), ("A2 E3 A3 C#4", "D2 A2 D3 A3 F#4"), 55.0)]
for k, ns, w, th, ch, f1 in TEN_TRUONG:                                           # cả dàn cùng hô sáu dấu thanh
    IN(k, 1.1); LON(k, .80, f1, 1.8, k == 92); F(dong_, chum(.8, 1.2, 11), k); T_(k + .5, .82, 58, .3)
    for j, n in enumerate(hop(ns)):
        b = k + j * .5
        DONG(b, .47, hop(ch[j]) + [n, n + 12], 1.0); VI(b, .5, hop(ch[j]) + [n, n + 12, n + 24], 1.0); CA(b, .5, [n - 12, n, n + 12], 1.0)
        LUYEN("ken", ken, b, [k_ for k_, v_ in TEN.items() if v_ == n % 12][0] + "5/.48", 1.0); TR(b, [n, n + 12], .5, .9)
        HO(("Đại học Quốc gia Hà Nội!", 2 * (k - 92) + j), n, b, .46, th[j], 1.35, 400 + 2 * k + j)
        TRAM(b, .42, hop(ch[j])[0], 1.0)
go(92, "", ".t.t|.t.t|.t.t", "", "ssss|ssss|ssss", "", "", 1.0)
for b, p in ((95, -.5), (95.25, .5)):                                             # hai cú nảy
    T_(b, 1.0, 54, p); T_(b, .7, 70, -p); DONG(b, .2, "D2 A2 D3 A3 D4", .9); BAU(b, [(0, "D3"), (.06, "A3"), (.22, "D3")], .5, .9, bright=1.1, t60=.6)
A_(95.5, 95.98, "D6", "D4", 1.0); HUT(95.4, 96, .9, 8); ron(95.5, 96, 6, .4, .9)

# ============================================= 96–102 · ĐÁM RƯỚC ===
gieo(12)
LON(96, .85); DONG(96, .6, "D2 A2 D3 A3 D4 F#4", .95); VI(96, 1.0, "D3 A3 D4 F#4", .85)
RUOC = "D5/.5 D5/.25 E5/.25 A5/.75 B5/.25 G5/.5 E5/.5 D5/.5 E5/.25 G5/.25 A5/.5 G5/.25 E5/.25 D5/1"
LUYEN("ken", ken, 96, RUOC, 1.08); LUYEN("nhi", nhi, 96, RUOC, .80)
SAO(97, "-/.75 B5/.25 D6/.5 B5/.5 A5/.5 B5/.25 D6/.25 E6/.5 D6/.25 B5/.25 D6/.8", .34)
for k, r, ch in ((96, "D2", "D3 A3 D4"), (97, "D2", "D3 A3 E4"), (98, "G2", "D3 G3 B3"), (99, "E2", "E3 G3 B3"), (100, "A1", "E3 A3 D4"), (101, "D2", "D3 A3 D4")):
    TRAM(k, .45, r, 1.0); TRAM(k + .5, .4, m(r) + 7 if k % 2 == 0 else r, .75); VI(k, .95, ch, .62)
    NG(k, "D4/.25 D4/.25 A3/.25 D4/.25" if r != "G2" else "G3/.25 G4/.25 D4/.25 G4/.25", .75)
    if k in (98, 101):
        IN(k, .95); DONG(k, .45, hop(ch) + [m(r)], .90); HO("hây", "A4", k, .38, "ho", .55, k); F(fx, boom(.6, 115, 49 if k == 98 else 36.7, 1.0, .5), k)
go(96, "T...|T.T.|T...|T.T.|T...|T.TT", "..tt|.t.t|..tt|.t.t|..tt|.ttt", "..c.|..c.|..c.|..c.|..c.|....", "s.ss|s.ss|s.ss|s.ss|s.ss|s.ss", "..X.|....|..X.|....|..X.|....", "", .88)

# ============================================= 102–108 · LỚP HỌC HÔM NAY ===
gieo(13)
IN(102, 1.2); LON(102, .72, 36.7, 1.4, False); DONG(102, .3, "D2 A2 D3 A3 D4 A4", .95); F(dong_, chum(.7, .35, 12), 102)
F(go_, coc(.70, 640), 102.5, 1, -.2); F(go_, coc(.80, 640), 102.75, 1, -.2)
for k, w, th, ns, ch, r in ((103, ("giáo", "dục"), ("sac", "nang"), "B4 G4", "G3 D4 G4 B4", "G2"), (104, ("học",), ("nang",), "E4", "E3 B3 E4 G4", "E2"), (105, ("hỏi",), ("hoi",), "A4", "A3 E4 A4 D5", "A1")):
    IN(k, .95); T_(k, .75, 58); TRAM(k, .45, r, .9); TRAM(k + .5, .3, r, .6); TR(k, ch, .7, .95, .008); VI(k, .4, ch, .85, pizz); VI(k, .7, ch, .45)
    for j, (a, n) in enumerate(zip(w, ns.split())):
        HO((("Giáo dục!", j) if k == 103 else ("Học hỏi!", k - 104)), n, k + j * .5, .46 if len(w) > 1 else .60, th[j], 1.25, 500 + k + j, True, False)
    VUT(k + .93, .55, .36, .10, ((-.2, -1), (.2, 1), (-.2, -1))[k - 103], 500, 6500)
for i in range(6):                                                                # máy tính, bình cầu, kính hiển vi
    F(xuong, phim_go(.55, 1 + .07 * ((i * 3) % 5), i), 103.25 + i * .125, 1, .4)
for i in range(6):
    F(xuong, giot(.34, 520 * 1.17 ** i, .3), 104.28 + i * .11, 1, .5)
F(xuong, chuong(98, .20, .8), 104.02, 1, .5)
for i in range(5):
    F(xuong, khac_nho(.50, 1.2 + .14 * i), 105.28 + i * .075, 1, .4)
F(xuong, chuong(93, .24, 1.0), 105.66, 1, .4)
NG(102.5, "D4/.25 D4/.25 G3/.5 G4/.25 D4/.25 E3/.5 E4/.25 B3/.25 A3/.5 A4/.25 E4/.25", .85)
go(102, "", "....|..oo|..o.|..oo", "..cc|..c.|..c.|..cc", "....|..s.|..s.|..ss", "", "", .85)
for i in range(6):                                                                # mũ đáp xuống đầu, lệch nhau vài phần trăm giây
    F(xuong, mu_vai(.75, i), 106, 1, (-.7, .6, -.3, .3, .8, 0)[i]); put(xuong, mu_vai(.5, i + 9), P(106) + (-.06, -.03, .03, .06, .045, -.045)[i], 1, (.5, -.5, .2, -.2, .7, -.8)[i])
T_(106, .85, 56); DONG(106, .4, "A2 E3 A3 C#4 E4 A4", .85); VI(106, .95, "A2 E3 A3 C#4 E4 A4", .80); CA(106, .9, "A3 C#4 E4 A4", .70)
go(106, "..T.", "t.tt", "", "s.ss", "", "", .9)
LON(107, .88, 55, 1.8); DONG(107, .8, "A2 E3 A3 C#4 E4 A4 C#5", 1.0); VI(107, .98, "A2 E3 A3 C#4 E4 A4 C#5 E5", 1.0); CA(107, .98, "A3 C#4 E4 A4 C#5", .95)
HO("a", "A4", 107, .95, "sac", .95, 700); HO("ô", "E4", 107.03, .95, "sac", .55, 704)
A_(107.05, 107.98, "A4", "A7", 1.0, (9, 11, 1, 4, 6)); A_(107.08, 107.98, "E4", "E7", .8, (9, 11, 1, 4, 6), trung_)
VUT(107.60, .70, .5, .4, (0, 0), 300, 8000); F(fx, swept(P(.9), [(0, 700), (P(.9), 8000)], [(0, 0), (P(.8), .7), (P(.9), 0)], .9), 107.1, .55)

# ============================================= 108–112 · HOÀ LẠC ===
gieo(14)
LON(108, .82, 49, 2.6); IN(108, .85)
MO = [(108, "G1", "G2 D3 G3 B3 D4 G4 B4", 49), (109, "A1", "A2 E3 A3 C#4 E4 A4", 55), (110, "B1", "B2 F#3 B3 E4 F#4 B4", 61.7), (111, "B1", "B2 F#3 B3 D#4 F#4 B4", 61.7)]
for i, (k, r, ch, f1) in enumerate(MO):
    v = .86 + .04 * i
    VI(k, 1.0, ch, v); DONG(k, .95, [n for n in hop(ch) if n < 68], .74 + .06 * i); CA(k, 1.0, [n for n in hop(ch) if n > 54], .72 + .07 * i)
    TRAM(k, .5, r, .95); TRAM(k + .5, .4, r, .7)
    if k in (109, 110):
        T_(k, .85, 54); F(fx, boom(.6, 115, f1, 1.2, .5), k)
LUYEN("nhi", nhi, 108, "D5/.5 G5/.5 E5/.5 A5/.5 F#5/.5 B5/.5 F#5/.25 A5/.25 B5/.25 C#6/.25", 1.05)
SAO(108, "D6/1 E6/1 F#6/1.2", .40, 1.2)
HO(("Hoà Lạc!", 0), "E4", 109, .70, "huyen", .95, 801); HO(("Hoà Lạc!", 1), "F#4", 110, .60, "nang", .95, 803)
TR(108, "G4 B4 D5 E5 G5", 1.2, .95, .035)
for i, (b, n) in enumerate(((108.5, "B4"), (109, "C#5"), (109.5, "E5"), (110, "F#5"), (110.5, "B5"), (111, "D#6"))):   # nhà mọc: bật một tiếng, lên một bậc
    F(go_, tok(1.25, 300 + 45 * i), b, 1, (-.4, .3, -.2, .5, 0, -.6)[i]); TRE(b, n, 1.35, (-.4, .3, -.2, .5, 0, -.6)[i]); T_(b, .50, 62, (-.4, .3, -.2, .5, 0, -.6)[i]); TR(b, [m(n) - 12, m(n)], .6, 1.0); pizz.append((P(b), .3, m(n), 118)); F(xuong, coi([(0, m(n) - 7), (.05, m(n))], .07, .16, .2), b - .10)
go(108, "", "..oo|..tt|t.tt|tttt", "..c.|..c.|..c.|....", "s.ss|s.ss|ssss|ssss", "", "", .70, 1.05)
ron(111, 112, 12, .45, 1.05, 200)
for i in range(12):                                                               # mười hai thanh ván lật thành mười hai lá cờ
    F(giay, tach_van(.62 + .03 * i, .85 * 1.045 ** i, i), 111.51 + .028 * i, 1, -.8 + .145 * i)
F(fx, dan_len(P(2.4), 47, 76, .95, 6), 109.6); HUT(110.8, 112, .9, 9)
bao["day"] += [(107.9, 1), (108, .95), (111.9, 1.3), (112, 1)]

# ============================================= 112–120 · CẢ DÀN, GIỌNG MI ===
gieo(15)
LON(112, 1.10, 41.2, 3.2); IN(112, 1.2)
CUOI = [(112, "E4 E4", ("đại", "học"), ("nang", "nang"), "E2 B2 E3 G#3 B3", 41.2), (113, "B4 A4", ("quốc", "gia"), ("sac", "ngang"), "A2 E3 A3 C#4", 55.0), (114, "F#4 E4", ("hà", "nội"), ("huyen", "nang"), "B2 F#3 A3 B3", 61.7)]
for k, ns, w, th, ch, f1 in CUOI:
    for j, n in enumerate(hop(ns)):
        b = k + j * .5
        DONG(b, .48, hop(ch) + [n, n + 12], 1.0); VI(b, .5, hop(ch) + [n, n + 12, n + 24], 1.0); CA(b, .5, [n - 12, n, n + 12], 1.0); TR(b, [n, n + 12], .5, .95)
        HO(("Đại học Quốc gia Hà Nội!", 2 * (k - 112) + j), n, b, .46, th[j], 1.35, 900 + 2 * k + j); TRAM(b, .42, hop(ch)[0] - 12, 1.0)
    F(fx, boom(.66, 115, f1, 1.1, .5), k) if k > 112 else None
CHU = "E5/.5 E5/.5 B5/.5 A5/.5 F#5/.5 E5/.5 F#5/.25 A5/.25 B5/.25 C#6/.25"
LUYEN("ken", ken, 112, CHU, 1.08); LUYEN("nhi", nhi, 112, CHU, .95)
for b, s in ((115, "C#3 E3 G#3 B3"),):
    DONG(b, .9, s, .92); VI(b, .98, hop(s) + [64, 68, 71, 76], .95); CA(b, .95, "E4 G#4 B4", .9); TRAM(b, .45, "C#2", 1.0); TRAM(b + .5, .4, "C#2", .8)
for k, p in ((113, (.7, -.2)), (114, (.4, -.5)), (115, (.1, -.8))):               # rồng lách qua khe chữ
    VUT(k + .05, .62, .5, .4, p, 250, 4200); F(fx, rong_gam(.55, .34, k), k, 1)
IN(114, .85); IN(115, .9)
go(112, "T..T|T.T.|T..T|T.TT", "..tt|.ttt|..tt|tttt", "", "ssss|ssss|ssss|ssss", "X.x.|X.x.|X.x.|X.x.", "", 1.0)
DEM = [(116, "một", "nang", "E4", "A1 A2 E3 A3 C#4", 55.0), (117, "trăm", "ngang", "F#4", "B1 B2 F#3 B3 D#4", 61.7), (118, "hai", "ngang", "G4", "C2 C3 G3 C4 E4", 65.4), (119, "mươi", "ngang", "A4", "D2 D3 A3 D4 F#4", 73.4)]
for i, (k, w, th, n, ch, f1) in enumerate(DEM):                                   # một trăm hai mươi: bốn hợp âm trưởng bước lên
    n = m(n)
    LON(k, .84 + .05 * i, f1 / 2 if f1 > 60 else f1, 1.6, False); IN(k, 1.15); F(dong_, chum(.80 + .06 * i, 1.0, 13 + i), k)
    d = .72 if i < 3 else .55
    DONG(k, d, hop(ch) + [n, n + 12], 1.0); VI(k, d + .1, hop(ch) + [n, n + 12, n + 24], 1.0); CA(k, d + .1, [n - 12, n, n + 12], 1.0); TRAM(k, .8, hop(ch)[0], 1.0)
    HO(("Một trăm hai mươi năm!", i), n, k, .66, th, 1.45, 1000 + 4 * i); LUYEN("ken", ken, k, "E5 F#5 G5 A5".split()[i] + "/%.2f" % d, 1.0)
go(116, "...T|...T|..TT|....", ".ttt|.ttt|tttt|....", "", "..ss|..ss|ssss|", "", "", .95, 1.05)
ron(119.25, 120, 12, .6, 1.15, 205); HUT(118.9, 120, 1.0, 10); F(fx, dan_len(P(1.5), 50, 76, 1.0, 7), 118.45)
F(giay, tach_van(.8, .8, 40), 119.46); F(giay, tach_van(.9, .95, 41), 119.74)

# ============================================= 120 · 2026 ===
gieo(16)
LON(120, 1.22, 41.2, 3.6); T_(120, 1.0, 44); IN(120, 1.2); F(giay, cop(1.0), 120)
KET = "E2 B2 E3 B3 E4 G#4 B4 E5"
DONG(120, 1.15, KET, 1.0); VI(120, 2.7, KET, 1.0); CA(120, 2.3, "E3 B3 E4 G#4 B4 E5", 1.0); TRAM(120, 2.4, "E1", 1.0)
HO(("Một trăm hai mươi năm!", 4), "B4", 120, 1.5, "ngang", 1.35, 1100); HO(("Một trăm hai mươi năm!", 4), "E4", 120.01, 1.5, "ngang", 1.0, 1106)
A_(120, 120.45, "E4", "E6", .9, (4, 6, 9, 11, 1)); LUYEN("ken", ken, 120, "B5/.9", 1.0)
F(dong_, cong(52, .8, 3.0, 1.0, 3), 120)
for i, k in enumerate((120.5, 120.75, 121.0)):                                    # từng / khắc / một: đúng ba nhát đục của phút mở đầu
    F(vach, nhat_duc((.78, .84, 1.0)[i], 11 + i, .8 if i < 2 else 1.0), k, 1.15); F(vach, cop(.42 + .1 * i), k)

# ================================================================= HOÀ ÂM ====
print("soundfont…", flush=True)
with ThreadPoolExecutor(int(os.environ.get("LUONG", "2"))) as ex:
    S = dict(zip(parts, ex.map(lambda k: choi(k, *parts[k], sorted(set(uon.get(k, ()))) if len(uon.get(k, ())) > 1 else ()), parts)))
t = np.arange(L) / SR
for k, d in bao.items():                                                          # to nhỏ dần trong lúc ngân
    S[k] = S[k] * np.interp(t / BEAT, *zip(*sorted(d)))[:, None]

cao = lambda x, f: filt(x, "highpass", f)
ne = np.ones(L)                                                      # né cú trống lớn
for a, v in NHAN:
    i, n = int(a * SR), int(.30 * SR)
    e = 1 - .42 * min(1, v) * np.exp(-np.arange(n) / SR / .075)
    ne[i:i + n] = np.minimum(ne[i:i + n], e[:len(ne[i:i + n])])
p = int(.004 * SR)
ne = np.convolve(np.roll(ne, -p), np.ones(p) / p, "same")[:, None]


def nen(x, thr, ti, att=4, rel=90, bu=0.0):
    return Pedalboard([Compressor(thr, ti, att, rel)])(x.T.astype(np.float32), SR).T.astype(float) * 10 ** (bu / 20)


ng = nen(peak(peak(cao(nguoi, 90), 420, 1.0, -2.5), 2700, .8, 3.0), -20, 3, 3, 90, 3)
e = np.sqrt(sg.sosfiltfilt(sos("lowpass", 12), filt(ng, "band", [300, 4000]).mean(1) ** 2).clip(0))
e = np.clip(e / (np.percentile(e[e > 1e-3], 75) + 1e-9), 0, 1)[:, None]
e *= np.interp(t / BEAT, [91, 92, 96, 97, 111, 112], [1, .85, .85, 1, 1, .6])[:, None]      # lúc cả dàn cùng dồn thì né ít thôi
nn, nb = 1 - .38 * e, .52 * e                                        # đệm né giọng người: nhẹ ở mọi dải, sâu hơn ở dải của lời
kdong = cao(S["horn"] * .80 + S["tpt"] * .50 + S["tbn"] * .72, 80) + cao(S["tuba"] * .55, 45)
kdong = peak(np.tanh(kdong * 1.5) / 1.5, 2300, .8, 1.5)
stems = {  # tên: (tín hiệu, mức, gửi phòng nhỏ, gửi nhà hát, gửi không gian lớn, có né trống)
    "xuong": (xuong, .80, .16, .07, .02, False),
    "vach": (vach, .60, .14, .06, 0, False),
    "giay": (giay, .85, .12, .05, 0, False),
    "trong": (nen(trong, -9, 2.5, 6, 90, 1), .80, .10, .10, .02, False),
    "taiko": (cao(S["taiko"], 45), .60, .08, .12, .02, False),
    "con": (con, .74, .14, .08, 0, False),
    "go": (go_, .74, .16, .08, .01, False),
    "dong": (cao(dong_, 60), .74, .04, .10, .04, False),
    "tram": (cao(tram + S["tram"] * .75, 34), .78, 0, .02, 0, True),
    "nguyet": (cao(S["nguyet"], 110), 2.0, .14, .06, 0, False),
    "tranh": (cao(S["tranh"], 130), 1.18, .10, .16, .03, False),
    "bau": (bau_, .72, .08, .22, .12, False),
    "sao": (sao_, .54, .08, .22, .08, False),
    "tre": (tre, .60, .14, .14, .02, False),
    "ken": (peak(cao(S["ken"], 250), 1800, .9, -2.0), .70, .10, .16, .03, False),
    "nhi": (cao(S["nhi"], 220), 1.7, .08, .20, .04, False),
    "dong_ken": (kdong, .70, .08, .18, .03, True),
    "day": (cao(S["day"] * .85 + S["trem"] * .85 + S["mar"] * .95 + S["pizz"] * .9, 50), .82, .03, .22, .05, True),
    "ca": (cao(S["choir"] * 1.0 + S["ooh"] * .8, 130), 1.20, 0, .30, .10, True),
    "nguoi": (ng, 1.35, .18, .12, .02, False),
    "chuong": (cao(S["glock"] * .45 + S["harp"] * .9, 250), 1.35, .04, .26, .12, False),
    "fx": (filt(cao(fx, 28), "lowpass", 10000, 1), .43, .02, .10, .04, False),
    "dem": (dem, .55, .04, .10, .03, False),
}
CAM = ((P(49.12), P(50) - .004), (P(86) - .004, P(87) - .004))       # khoảng lặng có chủ đích: giấy cuốn, năm 1992
cam = np.ones(L)
for a, b in CAM:
    cam *= np.where((t >= a) & (t < b), np.exp(-(t - a) / .016), 1)
cam = cam[:, None]
GIU = {"giay", "xuong", "sao"}                                       # những thứ vẫn nghe trong khoảng lặng
NE_NGUOI = {"nguyet", "tranh", "sao", "tre", "ken", "nhi", "dong_ken", "day", "ca", "fx", "dong", "con", "go", "xuong", "giay"}
room, hall, vast, mix, keep = buf(), buf(), buf(), buf(), {}
for k, (x, g, r1, r2, r3, dk) in stems.items():
    x = x * g * (ne if dk else 1) * (1 if k in GIU else cam)
    if k in NE_NGUOI:
        x = (x - filt(x, "band", [500, 3800]) * nb) * nn
    keep[k] = x
kn = np.ones(L)                                                      # kéo từng tiếng hô lên trên nhạc 0–2 dB trong dải của lời
dai = lambda x: filt(x, "band", [400, 4000])
giong, dem_ = dai(keep["nguoi"]), dai(sum(x for k, x in keep.items() if k != "nguoi"))
for b, d in sorted(LOI):
    i0, i1 = int(P(b) * SR), int(P(b + d) * SR)
    kn[i0 - int(.03 * SR):i1] = np.clip(np.interp(b, [91, 92, 96, 97, 111, 112], [1.26, 1.15, 1.15, 1.26, 1.26, 1.0]) * np.sqrt((dem_[i0:i1] ** 2).mean() / ((giong[i0:i1] ** 2).mean() + 1e-12)), .8, 2.2)
w = np.hanning(int(.05 * SR))
keep["nguoi"] = keep["nguoi"] * np.convolve(kn, w / w.sum(), "same")[:, None]
for k, (_, _, r1, r2, r3, _) in stems.items():
    x = keep[k]
    mix += x; room += x * r1; hall += x * r2; vast += x * r3
keep_vach = keep["vach"]
MOC = [0, 4, 8, 12, 16, 20, 24, 28, 32, 39, 45, 50, 53, 59, 64, 69, 76, 82, 86, 87, 88, 92, 96, 102, 106, 108, 112, 116, 120, 122.7]
if "--bang" in sys.argv:                                              # mức từng nhóm theo đoạn, để cân hoà âm
    print("%-9s" % "", " ".join("%4g" % a for a in MOC[:-1]))
    for k, x in keep.items():
        y = peak(cao(x, 90), 2500, .5, 4)
        print("%-9s" % k, " ".join("%4.0f" % max(-99, 20 * np.log10(np.sqrt((y[int(P(a) * SR):int(P(b) * SR)] ** 2).mean()) + 1e-6)) for a, b in zip(MOC, MOC[1:])))
print("vang…", flush=True)
a, b, c = rev(room, ROOM), rev(cao(hall, 150), HALL), rev(cao(vast, 220), VAST)
wet = cao(a + b * 1.1 + c * 1.1, 100)
im = np.ones(L)
for a, b, d in ((P(49.10), P(50) - .004, .05), (P(86) - .002, P(87) - .004, .03), (P(102.12), P(103), .35)):
    im *= np.where((t >= a) & (t < b), d + (1 - d) * np.exp(-(t - a) / .040), 1)
mix += wet * im[:, None]
nho_ = np.ones(L)
for b in (120.5, 120.75, 121.0):                                     # ba nhát đục cuối: tiếng ngân né ra
    nho_ = np.minimum(nho_, 1 - .72 * np.where(t < P(b), smooth((t - P(b) + .030) / .028), np.exp(-(t - P(b)) / .060)))
mix = (mix - keep_vach) * nho_[:, None] + keep_vach * (1 + .5 * (t > P(120.2)))[:, None]
# 58,4–59: chui vào lòng mực, mọi tiếng đục dần
q = np.interp(t / BEAT, [58.35, 58.95, 59.0, 59.05], [0, 1, 1, 0])[:, None]
mix = mix * (1 - q) + filt(mix, "lowpass", 260, 2) * q * 1.5

# ================================================================== MASTER ====
mix = filt(mix[:int(G.DUR * SR)], "highpass", 28, 2)
board = Pedalboard([LowShelfFilter(120, -2.5, .7), PeakFilter(290, -1.5, .9), PeakFilter(2800, 2.0, .6), HighShelfFilter(7500, 1.5, .7)])
mix = board(mix.T.astype(np.float32), SR).T.astype(float)
ben = cao((mix[:, 0] - mix[:, 1]) / 2, 240)                              # mở rộng hai bên, giữ tiếng trầm ở giữa
mix += np.stack([ben, -ben], 1) * .35

# kéo fader theo đoạn: (từ phách, đến phách, LUFS đầu, LUFS cuối); None: giữ mức của đoạn sau
ride = [
    (0, 3.4, -13.0, -17.5), (3.4, 8, -17.0, -12.5), (8, 10.4, -10.4, -11.8), (10.4, 12, -11.5, -8.6), (12, 16, -9.4, -8.8), (16, 19, -13.2, -13.2), (19, 20, -15.5, -15.5),
    (20, 24, -10.2, -8.8), (24, 28, -10.2, -11.5), (28, 32, -12.2, -11.8), (32, 39, -12.0, -7.8), (39, 45, -7.6, -7.4), (45, 49.12, -7.0, -6.8), (49.12, 50, -14.5, -14.5),
    (50, 58.3, -11.8, -11.8), (58.3, 59, -12.5, -15.5), (59, 60, -23.0, -25.0), (60, 64, -19.0, -18.8), (64, 69, -18.0, -16.8), (69, 75, -16.8, -16.8), (75, 76.5, -13.2, -11.4),
    (76.5, 82, -15.4, -10.0), (82, 86, -8.8, -6.8), (86, 87, None, None), (87, 92, -6.2, -7.0), (92, 95.5, -6.4, -6.6), (95.5, 96, -9.0, -9.0), (96, 102, -8.6, -9.0),
    (102, 103, -11.5, -11.5), (103, 106, -12.0, -11.5), (106, 108, -10.0, -8.4), (108, 112, -9.6, -7.6), (112, 116, -6.6, -6.6), (116, 120, -6.2, -6.0), (120, 122.727, -5.6, None),
]
tm = np.arange(len(mix)) / SR
gain, bang = np.zeros(len(mix)), []
for i, (a, b, l0, l1) in enumerate(ride):
    a, b = P(a), min(P(b), G.DUR)
    s = (tm >= a) & (tm < b)
    if l0 is None:
        continue
    w = min(.8, (b - a) / 2) if b - a > .9 else b - a
    ga = l0 - loud(mix, a, a + (.75 if l1 is None else w))
    gb = ga if l1 is None else l1 - loud(mix, b - w, b)
    gain[s] = np.interp(tm[s], [a, b], [ga, gb]) if b - a > .9 else (ga if l0 == l1 or l1 is None else ga + (l1 - l0) * (tm[s] - a) / (b - a) - (l1 - l0) / 2)
    bang.append("%g:%+.1f/%+.1f" % (ride[i][0], ga, gb))
s = (tm >= P(86)) & (tm < P(87))
gain[s] = -9.0
print("fader dB:", " ".join(bang))
k = int(.010 * SR)
w = np.hanning(2 * k + 1)
gain = np.roll(np.convolve(np.pad(gain, (k, k), "edge"), w / w.sum(), "valid"), -k)            # đổi mức xong ngay trước cú gõ
mix *= (10 ** (gain / 20))[:, None]

hut_hoi = np.ones(len(mix))                                          # hụt một nhịp thở ngay trước mỗi cú lớn
for b, v in [(8, .7), (12, .55), (13, .3), (14, .3), (15, .3), (20, .5), (21, .4), (22, .4), (23, .4), (24, .4), (39, .8), (40, .3), (42, .3), (44, .3), (45, .3), (46, .3), (47, .3), (48, .3), (49, .3), (50, .5),
             (82, .3), (83, .3), (84, .3), (88, .35), (92, .7), (93, .4), (94, .4), (96, .7), (102, .5), (107, .4), (108, .6), (112, .8), (116, .5), (117, .5), (118, .5), (119, .5), (120, .85)]:
    i0, i1 = int((P(b) - .070) * SR), int((P(b) - .002) * SR)
    hut_hoi[i0:i1] = np.minimum(hut_hoi[i0:i1], 1 - v * smooth(np.linspace(0, 1.35, i1 - i0)))
mix *= hut_hoi[:, None]

raw, meter, g_out = mix.copy(), pyloudnorm.Meter(SR), 1.0
DINH = 10 ** (-1.7 / 20)                                             # đỉnh thật, chừa chỗ cho sai số khi nén AAC


def ep_(g, k=4):
    """Bão hoà nhẹ rồi chặn đỉnh ở tần số lấy mẫu gấp k lần, để bắt cả đỉnh nằm giữa hai mẫu."""
    y = raw * g
    y = np.where(np.abs(y) > .8, np.sign(y) * (.8 + .45 * np.tanh((np.abs(y) - .8) / .45)), y)
    if k > 1:
        y = sg.resample_poly(y, k, 1, axis=0)
    y = limit(y, DINH, int(.0035 * SR * k), 1 / (.07 * SR * k))
    return sg.resample_poly(y, 1, k, axis=0) if k > 1 else y


for _ in range(5):
    mix = ep_(g_out, 1)
    g_out *= 10 ** ((-13.9 - meter.integrated_loudness(mix)) / 20)
mix = ep_(g_out)
n = int(.30 * SR)
mix[-n:] *= np.cos(np.linspace(0, np.pi / 2, n))[:, None] ** 1.4
mix[:int(.001 * SR)] *= np.linspace(0, 1, int(.001 * SR))[:, None]
tp = np.abs(sg.resample_poly(mix, 4, 1, axis=0)).max()
mix *= min(1.0, DINH / tp)
print("LUFS %.2f  true peak %.2f dBTP  g_out %.2f dB" % (meter.integrated_loudness(mix), 20 * np.log10(np.abs(sg.resample_poly(mix, 4, 1, axis=0)).max()), 20 * np.log10(g_out)))
sf.write(os.path.join(OUT, "khac.wav"), mix, SR, subtype="PCM_24")
if "--stem" in sys.argv:
    np.savez(os.path.join(OUT, "stem.npz"), **{k: x[:int(G.DUR * SR)].astype(np.float32) for k, x in keep.items()})
