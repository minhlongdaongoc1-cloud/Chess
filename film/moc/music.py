"""Nhạc của phim "Mọc", viết và tổng hợp bằng code trên đúng lưới nhịp của hình (nhip.py): 109,09 BPM, giọng mi.

Funk quái vật: bass vỗ, clavinet, kèn, đàn môi; t'rưng và sáo trúc cho cánh đồng; cả bầy Poddy hô "Hạt – mọc! Cây – mọc! Nắng – mọc! Lông – mọc!".

    NHAC_KHO=thư_mục_nhớ python music.py THU_MUC [--bang] [--stem]
        ->  moc.wav (48 kHz, 24 bit), moc_env.npz (đường bao từng nhóm theo khung hình) và giong.npz cạnh mã nguồn (khẩu hình đọc khuyến cáo)
"""
import os
import sys
from concurrent.futures import ThreadPoolExecutor

os.environ.setdefault("PIPER_VI", os.path.join(os.path.dirname(os.path.abspath(__file__)), "giong", "vi_VN-vais1000-medium.onnx"))

import giong_noi
import nhip as G
from giong_noi import am, bay, noi, thi_tham
from nhaccu_moc import *
from nhip import BEAT, S16, T
from pedalboard import Compressor, HighShelfFilter, LowShelfFilter, PeakFilter, Pedalboard

OUT = sys.argv[1] if len(sys.argv) > 1 else "out"
os.makedirs(OUT, exist_ok=True)
SW = .012                                                            # móc kép yếu lùi lại một chút cho nhịp lắc
KHUYEN_CAO = "Thực phẩm này không phải là thuốc và không có tác dụng thay thế thuốc chữa bệnh."

giong_noi.THANH["hu"] = [(0, 0), (.30, 4.0), (1, 4.2)]                # tiếng hú: vọt lên một quãng ba rồi giữ

parts, uon = {}, {}


def part(name, bank, prog):
    return parts.setdefault(name, (bank, prog, []))[2]


ks, hh, go_ = part("ks", 128, 8), part("hh", 128, 1), part("go", 128, 1)
slap, pop_, clav, ghita, ep = part("slap", 0, 36), part("pop", 0, 37), part("clav", 0, 7), part("ghita", 8, 28), part("ep", 0, 4)
tpt, tbn, tsax, bsax, hoi_ = part("tpt", 0, 56), part("tbn", 0, 57), part("tsax", 0, 66), part("bsax", 0, 67), part("hoi", 0, 61)
tptL, tbnL = part("tptL", 0, 61), part("tbnL", 0, 57)                # kèn có luyến
marimba, kalimba, glock, celesta, koto, harp = part("marimba", 0, 12), part("kalimba", 0, 108), part("glock", 0, 9), part("celesta", 0, 8), part("koto", 0, 107), part("harp", 0, 46)
day_, pizz, trem, choir, ooh = part("day", 0, 48), part("pizz", 0, 45), part("trem", 0, 44), part("choir", 0, 52), part("ooh", 0, 53)
uon["tptL"], uon["tbnL"] = [(0, 0)], [(0, 0)]

trong, bass, tre, fx, foley, nguoi, canhcao, moi_ = (buf() for _ in range(8))
NHAN = []                                                            # cú kick: bass và đệm né


def B(bar, s):
    """Móc kép thứ s (1..16, có thể vượt ô) của ô nhịp, có lắc."""
    return T(bar, 1, s) + (SW if s % 2 == 0 else 0)


def KICK(t, v=1.0, tune=50):
    if v >= .5:
        NHAN.append((t, v))
    put(trong, kick(.92 * v, tune, .42, .8), t); ks.append((t, .2, 36, 118 * v))


def SNARE(t, v=1.0, tay=True):
    put(trong, snare(.62 * v), t); ks.append((t, .2, 38, 122 * v))
    if tay and v > .7:
        go_.append((t + .004, .2, 39, 110 * v))


def trongcau(bar, kick="", snare="", hat="", mo="", tam="", v=1.0):
    """Câu trống theo ô 16 bước. X mạnh, x vừa, o ma; mo: hi-hat mở."""
    lv = {"X": 1.0, "x": .74, "o": .36}
    for i, c in enumerate(kick.replace(" ", ""), 1):
        if c in lv:
            KICK(B(bar, i), lv[c] * v)
    for i, c in enumerate(snare.replace(" ", ""), 1):
        if c == "o":
            ks.append((B(bar, i), .1, 38, 44 * v))
        elif c in lv:
            SNARE(B(bar, i), lv[c] * v)
    for i, c in enumerate(hat.replace(" ", ""), 1):
        if c in lv:
            hh.append((B(bar, i), .1, 42, (112 * lv[c] + rng.uniform(-5, 5)) * v)); put(trong, hat_(.13 * lv[c] * v), B(bar, i), 1, .3)
    for i, c in enumerate(mo.replace(" ", ""), 1):
        if c in lv:
            hh.append((B(bar, i), .16, 46, 104 * lv[c] * v))
    for i, c in enumerate(tam.replace(" ", ""), 1):
        if c in lv:
            hh.append((B(bar, i), .1, 54, 92 * lv[c] * v))


hat_ = hat
_crash = crash


def crash(v=1.0, dur=2.6, decay=.7):
    """Chũm choẹ tối hơn bản gốc: phim này nhiều tiếng xù xì rồi."""
    return filt(_crash(.60 * v, dur, decay), "lowpass", 8500)


def BA(t, m, d, v=1.0, bat=False, den=None):
    """Bass: vỗ ngón cái, hoặc móc (bat); lót một lớp sin cho chắc."""
    (pop_ if bat else slap).append((t, d, m, 118 * v))
    k = m if m < 41 else m - 12
    n = int((d + .05) * SR)
    q = np.arange(n) / SR
    f = hz(np.interp(q, [0, d * .6, d], [k, k, den if den is not None else k]))
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.tanh(1.5 * (np.sin(ph) + .30 * np.sin(2 * ph))) * np.exp(-q / max(.18, d * .9))
    put(bass, fades(x, .004, .035), t, .62 * v * (.55 if bat else 1))


def bacau(bar, cau, v=1.0):
    """[(bước, nốt, số bước dài, lực, có móc)]"""
    for s, m, d, k, *b in cau:
        BA(B(bar, s), m, d * S16 * .92, k * v, bool(b))


CLAV = {"E": [52, 56, 62, 67], "A": [52, 55, 61, 64], "C": [52, 55, 58, 62], "D": [54, 57, 60, 64], "G": [53, 57, 59, 64], "B": [51, 57, 62, 66]}
WAH = []


def clavcau(bar, cau, v=1.0):
    """[(hợp âm, "x..x" 16 bước)] chồng lên nhau."""
    lv = {"X": 1.0, "x": .78, "o": .45}
    for i, c in enumerate(cau[1].replace(" ", ""), 1):
        if c in lv:
            a = cau[0] if isinstance(cau[0], str) else cau[0][(i - 1) // 4]
            t = B(bar, i)
            for m in CLAV[a]:
                clav.append((t, S16 * (.55 if c == "o" else .85), m, 104 * lv[c] * v))
            WAH.append((t, lv[c] * v))


def ghitacau(bar, ch, s, v=1.0):
    lv = {"X": 1.0, "x": .75, "o": .42}
    G_ = {"E": [64, 68, 74], "A": [64, 67, 73], "C": [64, 70, 74], "D": [66, 72, 76], "G": [65, 71, 74], "Am": [64, 67, 72], "B": [66, 69, 74], "GM": [66, 71, 74], "BM": [66, 69, 75]}
    for i, c in enumerate(s.replace(" ", ""), 1):
        if c in lv:
            for m in G_[ch if isinstance(ch, str) else ch[(i - 1) // 4]]:
                ghita.append((B(bar, i), S16 * .5, m, 96 * lv[c] * v))


def KEN(t, d, r, v=1.0, dao=0, thap=True):
    """Kèn giáng một hợp âm trưởng, gốc r (quanh 64); dao: thế đảo."""
    a = [r, r + 4, r + 7]
    for _ in range(dao):
        a = sorted(a[1:] + [a[0] + 12])
    w = 122 * v
    tpt.append((t, d, a[2] + 0, w)); tpt.append((t, d, a[0] + 12, w)); hoi_.extend((t, d, m, w - 6) for m in a)
    tsax.append((t, d, a[1], w)); tsax.append((t, d, a[0], w - 4)); tbn.append((t, d, r - 12, w)); tbn.append((t, d, r - 5, w - 4))
    if thap:
        bsax.append((t, d, r - 24 if r - 24 >= 36 else r - 12, w))


def KENL(t, d, r, v, cung):
    """Kèn có luyến: cung = [(giây sau t, nửa cung)]."""
    w = 124 * v
    for m in (r, r + 4, r + 7, r + 12):
        tptL.append((t, d, m, w))
    for m in (r - 12, r - 5):
        tbnL.append((t, d, m, w))
    for k in ("tptL", "tbnL"):
        uon[k] += [(t - .02, 0)] + [(t + a, b) for a, b in cung] + [(t + d + .03, cung[-1][1]), (t + d + .06, 0)]


def NOI(o, x, t, v=1.0, pan=0.0):
    """Đặt nguyên âm đúng vào t. x = (tín hiệu, giây tới nguyên âm)."""
    put(o, x[0], t - x[1], v, pan)


def BOC(t, m, v=1.0, pan=0.0):
    """Tiếng bật có cao độ (nốt lúc kết)."""
    put(foley, boc(v, float(hz(m)) / 2.1), t, 1, pan)


def day(t, d, notes, v, p=None):
    for m in notes:
        (day_ if p is None else p).append((t, d, m, v))


def hut(t, d, v, seed=7):
    x = nguoc(crash(1.0, d * 1.9, .5)[: int(d * SR)])
    put(fx, fades(x, .02, .003), t - d, v)


# ============================================================ HẠT · 0 – 2,2 ===
n = int(2.25 * SR)
q = np.arange(n) / SR
for f, p, a0 in ((4150, -.7, .02), (4720, .75, .19), (3890, .2, .31)):      # dế kêu; im bặt khi hạt rơi, rồi rụt rè kêu lại
    g = ((q - a0) % .47 < .19) * np.clip(np.sin(2 * np.pi * 31 * (q - a0)), 0, 1) ** 1.5
    g *= np.interp(q, [0, .02, .50, .56, .80, .95, 1.60, 1.70, 2.0, 2.2], [0, 1, 1, 0, 0, .8, .8, .2, .3, 0])
    put(canhcao, np.sin(2 * np.pi * f * q) * g, 0, .055, p)
put(canhcao, swept(2.3, [(0, 260), (1.1, 420), (2.3, 300)], [(0, .6), (.5, .8), (1.9, .8), (2.2, 0), (2.3, 0)], .7), 0, .10)
glock.append((0.0, 1.0, 88, 74)); celesta.append((0.0, 1.0, 76, 70)); put(foley, chuong(88, .30, 1.4), 0.0)
put(foley, roi(.55, 95, 71, .30), 0.0)
put(trong, tung(.62, 74, .7, .5), G.ROI); put(fx, boom(.40, 105, 44, 1.1, .3), G.ROI); put(foley, filt(nz(int(.22 * SR)), "lowpass", 900) * np.exp(-tt(.22) / .05), G.ROI, .9)
for i, m in enumerate((76, 83, 88, 92)):                             # vòng sóng lan ra
    celesta.append((G.ROI + .02 + .075 * i, .7, m, 66 - 11 * i)); put(tre, trung(m - 12, .16 - .03 * i), G.ROI + .02 + .075 * i, 1, .35 * (-1) ** i * i / 2)
put(foley, quet(dat(.30, .55, 14, 1), -.85, -.22), .96)               # con gì đào đất chạy tới
for i in range(5):
    put(foley, tok(.22 + .03 * i, 150 + 12 * (i % 2), .4), .99 + .055 * i, 1, -.8 + .13 * i)
put(foley, khit(.62, .080, 1450), 1.235, 1, -.22); put(foley, khit(.72, .085, 1750), 1.335, 1, -.20)
x, c = am("Ơ", 67, .15, "hoi", 1.16)
NOI(nguoi, (filt(x, "lowpass", 1500, 2), c), 1.455, .75, -.12)       # "ơ?" ở dưới đất
put(foley, dat(.20, .30, 11, 4), 1.42, 1, -.1)
put(moi_, moi([(0, 40), (.10, 47), (.26, 45)], .34, [(0, 420), (.12, 2300), (.34, 1100)], .80, tat=.22), T(1, 4))
put(foley, coi([(0, 71), (.14, 87), (.30, 74)], .305, .24, .2), T(1, 4))
x = am("Hấp", 69, .13, "sac", 1.16)
NOI(nguoi, (filt(x[0], "lowpass", 2600, 2), x[1]), T(1, 4), .60)
put(foley, tok(.85, 640, 1.0), 1.955); BOC(1.955, 76, .45); put(moi_, moi(38, .22, [(0, 900), (.05, 500), (.10, 850), (.16, 480), (.22, 600)], .42, tat=.10), 1.965)
glock.append((1.955, .5, 88, 60))
r = filt(nz(int(.30 * SR), 2), "band", [38, 170]) * (np.linspace(0, 1, int(.30 * SR)) ** 1.6)[:, None]
put(fx, fades(r, .01, .012), 1.90, 1.5)
for i in range(8):                                                   # đất rùng mình
    v = .20 + .075 * i
    go_.append((1.925 + .0344 * i, .1, 41 if i % 2 else 43, 110 * v)); ks.append((1.925 + .0344 * i, .05, 38, 100 * v * v))
hut(G.HAT, .42, .42)

# ============================================================ HẠT MỌC, CÂY MỌC, NẮNG MỌC, LÔNG MỌC · 2,2 – 6,6 ===
trongcau(2, "X.X. ...x X..x ..x.", ".... X..o .o.. X..o", "x.xo xoxo xoxo xoxx", "...x .... .... ....", "", .92)
trongcau(3, "X..x ..x. X..x ....", ".... X..o .o.. X...", "xoxo xoxo xoxo x...", ".... ...x .... ....", "x.X. x.X. x.X. X...", .96)
put(trong, crash(.34, 1.8, .5), G.HAT); put(trong, crash(.30, 2.0, .6), G.NANG); put(fx, boom(.62, 110, 41, 1.3, .6), G.HAT); put(fx, boom(.45, 100, 32.7, 1.4, .3), G.NANG); put(fx, boom(.62, 110, 41, 1.4, .4), G.LONG)
for t, m, r_, p in ((G.HAT, 76, 64, -.55), (T(2, 1, 3), 79, 67, 0), (T(2, 2), 81, 69, .55)):   # M, Ọ, C trồi lên
    put(fx, quet(rit(.10, .55, 300, 4200, 22, int(m)), p, p), t - .02); BOC(t, m, .75, p); put(foley, dat(.16, .40, 30, int(m)), t, 1, p); KEN(t, .13 if m < 81 else .20, r_, .92)
    put(tre, trung(m - 12, .55), t, 1, p)
bacau(2, [(1, 28, 1.6, 1), (3, 31, 1.6, .95), (5, 33, 1.2, 1), (7, 40, .7, .85, 1), (8, 38, .8, .7), (9, 33, 2.4, 1), (12, 45, .7, .9, 1), (14, 43, .7, .7), (15, 45, .9, .9, 1), (16, 35, .9, .8)])
bacau(3, [(1, 36, 2.4, 1), (4, 48, .7, .9, 1), (5, 38, 1.6, 1), (7, 50, .7, .9, 1), (8, 38, .8, .75), (9, 28, 2.4, 1), (12, 40, .8, .9, 1)])
clavcau(2, (("E", "A", "A", "A"), ".... ..xo .x.X .xx."), .85)
clavcau(3, (("C", "D", "E", "E"), "..x. X.xo ..xX ...."), .9)
ghitacau(2, ("E", "A", "A", "A"), ".... x.ox oxox x.xo", .75); ghitacau(3, ("C", "D", "E", "E"), "x.xo x.xo x.xo ....", .8)
put(fx, quet(rit(.75, .34, 500, 5200, 90, 8), -.1, .1), G.CAY)       # cỏ lan thành vòng
put(fx, quet(swept(.8, [(0, 900), (.35, 5200), (.8, 2600)], [(0, 0), (.06, .9), (.4, .5), (.8, 0)], .8), 0, 0), G.CAY, .26)
KEN(G.NANG, .42, 60, .80, 1); KEN(T(3, 2), .16, 62, .95, 1); KEN(T(3, 2, 3), .10, 62, .7, 1)
for i, m in enumerate((60, 64, 67, 72, 74, 76, 79, 84, 86, 88, 91, 96)):   # mặt trời lên
    harp.append((G.NANG - .03 + .035 * i, 1.2, m, 92 - 2 * i)); koto.append((G.NANG - .03 + .035 * i, .9, m, 74 - 2 * i))
day(G.NANG - .02, .60, (48, 60, 64, 67, 72, 76), 88); day(T(3, 2), .55, (50, 62, 66, 69, 74, 78), 92)
for i, m in enumerate((76, 78, 79, 76, 81, 78, 83, 88)):             # hoa bật nở theo móc đơn
    t = T(2, 4) + i * 2 * S16
    p = (-.5, .35, -.2, .6, -.65, .15, .5, 0)[i]
    BOC(t, m, .55, p); marimba.append((t, .3, m, 96)); kalimba.append((t, .5, m, 92)); put(tre, trung(m, .34), t, 1, p)
put(fx, rit(.42, .80, 190, 4800, 110, 9), G.LONG - .03)               # lông xù
KENL(G.LONG, .50, 64, .98, [(0, 0), (.30, 0), (.50, -8)])
put(moi_, moi([(0, 28), (.12, 40), (.5, 40)], .52, [(0, 260), (.20, 2500), (.52, 700)], .75), G.LONG)
put(foley, brr(.42, .70, 52, 27), T(3, 4) + .02)                      # rùng mình
for i in range(4):
    hh.append((T(3, 4) + i * S16 / 2 + .02, .06, 70, 80 - 8 * i))
# thanh nặng rơi một quãng ba thứ, thanh sắc vút lên: đặt sao cho chữ nào cũng rơi trúng nốt của hợp âm dưới nó
for (w, m, d, th, dap), t in zip((("Hạt", 67, .24, "nang", 64), ("Cây", 69, .30, "ngang", 67), ("Nắng", 73, .30, "sac", 69), ("Lông", 71, .32, "ngang", 71)), (G.HAT, G.CAY, G.NANG, G.LONG)):
    NOI(nguoi, am((w + " mọc!", 0), m, d, th, 1.12, cham=1.6), t, .80)
    NOI(nguoi, bay((w + " mọc!", 0), m, d, 5, seed=int(t * 10), thanh=th, cham=1.6), t, .55)
    NOI(nguoi, bay((w + " mọc!", 1), dap, .23, 11, .010, seed=int(t * 10) + 1, thanh="nang", cham=1.6), t + BEAT, .95)
    NOI(nguoi, am((w + " mọc!", 1), dap, .22, "nang", 1.08, cham=1.6), t + BEAT, .85)
    put(foley, vo(.22, 26, .010, int(t)), t + BEAT)

# ============================================================ PODDY RA ĐỜI · 6,6 – 8,8 ===
SINH = G.SINH
KICK(SINH, .9); BA(SINH, 28, .20, .9)
for i in range(16):
    if i < 12:
        hh.append((B(4, i + 1), .06, 42, (70, 34, 52, 34)[i % 4]))
for b in (2, 4):                                                     # búng tay
    put(foley, snap(.55), T(4, b), 1, .25); go_.append((T(4, b), .1, 37, 70))
for s, m in ((1, 40), (3, 43), (5, 45), (7, 46), (9, 47), (11, 50), (13, 52)):  # bass rón rén
    pizz.append((B(4, s), .16, m, 104)); put(bass, sub808([(0, m - 12)], .16, .5, 1.5, .10), B(4, s), .8)
BOC(SINH, 76, .95, -.25); put(tre, trung(76, .45), SINH, 1, -.25); marimba.append((SINH, .3, 64, 88))
BOC(T(4, 1, 3), 80, .95, .25); put(tre, trung(80, .45), T(4, 1, 3), 1, .25); marimba.append((T(4, 1, 3), .3, 68, 88))
put(foley, kit(.34, 1250, .07, 1.35), T(4, 2), 1, .35); put(foley, kit(.30, 1500, .06, 1.3), T(4, 2) + .075, 1, .4)
for q_ in (.140, .185):                                              # chớp mắt
    put(foley, coc(.34, 1180 if q_ < .15 else 1420), T(4, 2) + q_)
put(moi_, moi([(0, 38), (.05, 45), (.3, 43)], .32, [(0, 330), (.07, 1900), (.17, 520), (.30, 420)], .95, tat=.20), T(4, 2, 3)); BOC(T(4, 2, 3), 64, .5)
put(foley, lep(.95, 270), T(4, 3) - .015)
for i, p in enumerate((-.6, .6)):
    whoosh(T(4, 3, 3) + .03 * i, foley, .30, .06, .06, 700, 4200, (p * .3, p)); BOC(T(4, 3, 3) + .03 * i, 83 + 5 * i, .55, p)
put(foley, phim(.55, 1.2), T(4, 3, 4)); put(foley, tok(.5, 980, .8), T(4, 3, 4), 1, .2); put(tre, trung(83, .35), T(4, 3, 4), 1, .2)
for i, p in enumerate((-.3, .3)):
    put(trong, tung(.62, 96, .4, .7), T(4, 4) + .055 * i, 1, p); put(foley, cop(.35), T(4, 4) + .055 * i, 1, p)
put(foley, roi(.215, 97, 84, .30), T(4, 4, 3) - .215)
put(foley, cop(.55), T(4, 4, 3)); put(foley, coc(.6, 470), T(4, 4, 3)); put(foley, chuong(88, .55, 1.2), T(4, 4, 3)); glock.append((T(4, 4, 3), .8, 88, 96)); glock.append((T(4, 4, 3), .8, 95, 70))
put(moi_, moi([(0, 45), (.15, 33)], .17, [(0, 1700), (.16, 380)], .55, tat=.3), 8.585); put(foley, kit(.24, 760, .13, .72), 8.60)
for i in range(22):                                                  # rung trống dồn lên
    t = T(4, 4) + i * BEAT / 22
    v = .16 + .84 * (i / 21) ** 2
    if t < 8.765:
        ks.append((t, .04, 38, 104 * v)); go_.append((t, .05, (41, 43, 45, 47)[min(3, i // 6)], 104 * v))
put(fx, swept(1.0, [(0, 300), (1.0, 6800)], [(0, 0), (.6, .14), (.965, 1), (.985, 0), (1.0, 0)], .9), G.NHAY1 - 1.0, .55); hut(G.NHAY1 - .02, .5, .6)
r = filt(nz(int(.55 * SR), 2), "band", [36, 150]) * (np.linspace(0, 1, int(.55 * SR)) ** 2)[:, None]
put(fx, fades(r, .01, .02), T(4, 4) - .02, 1.4)

# ============================================================ P-O-D-D-Y · 8,8 – 13,2 ===
trongcau(5, "X..x X..x X..x X..x", ".... X..o .o.. X.o.", "xoxo xoxo xoxo xoxo", ".... ...x .... ...x", "x.X. x.X. x.X. x.X.")
trongcau(6, "X..x X..x X..x X...", ".... X..o .o.. X.xx", "xoxo xoxo xoxo x...", "..x. .... .... ....", "x.X. x.X. x.X. x...")
CHU = (("P", "Pi", 64, 64, "ngang", 1.0), ("O", "Âu", 67, 67, "ngang", 1.0), ("D", "Đi", 69, 69, "ngang", 1.0), ("D", "Đi", 71, 71, "ngang", 1.0), ("Y", "Oai", 74, 74, "ngang", 1.0))
for i, (_, w, m, r_, th, v) in enumerate(CHU):
    t = T(5, 1 + i)
    big = i in (0, 4)
    put(fx, boom(.95 if big else .60, 120, 41, 1.8 if big else 1.0, .8), t); put(trong, crash(.55 if big else .26, 2.2, .55), t); put(trong, tung(.55, 66, .8, .9), t)
    KEN(t, .20 if i < 4 else .34, r_ if r_ < 74 else 62, .94, 0 if i < 4 else 1)
    put(fx, rit(.09, .55, 300, 4600, 20, 20 + i), t - .02); BOC(t, m + 12, .5, -.6 + .3 * i)
    NOI(nguoi, bay(w, m, .30, 12, .010, (1.0, 1.32), seed=30 + i, thanh=th), t, 1.0); NOI(nguoi, am(w, m, .28, th, 1.12), t, .85)
    if i < 4:                                                         # bay lên rồi rơi xuống chữ kế tiếp
        put(moi_, moi([(0, 40 + 2 * i), (.18, 52 + 2 * i), (.42, 45 + 2 * i)], .46, [(0, 380), (.20, 2500), (.46, 620)], .55, tat=.25), t + .05)
        put(foley, coi([(a * .44, 74 + 2 * i + 44 * a * (1 - a)) for a in np.linspace(0, 1, 14)], .44, .17, .2), t + .08, 1, -.45 + .3 * i)
put(foley, xoay(.46, 1.0, .55), T(5, 2) + .05); put(foley, xoay(.46, 1.25, .60, 400, 3400), T(5, 4) + .05)
for i, m in enumerate((69, 73, 76, 81, 85, 88)):                     # dáng ngôi sao
    glock.append((T(5, 3) + .16 + .022 * i, .6, m + 12, 84)); koto.append((T(5, 3) + .16 + .022 * i, .7, m, 92))
bacau(5, [(1, 28, 2.4, 1), (4, 40, .8, .95, 1), (5, 31, 1.6, 1), (7, 43, .7, .8, 1), (8, 43, .8, .95, 1), (9, 33, 1.6, 1), (11, 45, .7, .8, 1), (12, 45, .8, .95, 1), (13, 35, 1.6, 1), (15, 47, .7, .9, 1), (16, 45, .8, .9, 1)])
bacau(6, [(1, 38, 1.6, 1), (3, 50, .7, .9, 1), (4, 38, .8, .8), (5, 28, 1.7, 1), (7, 40, .7, .95, 1), (8, 38, .8, .8), (9, 28, 1.7, 1), (11, 40, .7, .95, 1), (12, 43, .8, .9, 1), (13, 28, 1.7, 1)])
BA(BAY := T(6, 4, 3), 28, .27, 1.0, False, 40)
clavcau(5, (("E", "G", "A", "B"), "..xX .xxo ..xX .xxX")); clavcau(6, (("D", "E", "E", "E"), "..xX .xxX ..xX .x.."))
ghitacau(5, ("E", "G", "A", "B"), "oxxo xoxx oxxo xoxx", .85); ghitacau(6, ("D", "E", "E", "E"), "oxxo xoxx oxxo xo..", .85)
for s, m in ((7, 71), (8, 74), (11, 73), (12, 76), (15, 75), (16, 78)):  # kèn đáp
    tsax.append((B(5, s), .11, m, 112)); tpt.append((B(5, s), .11, m, 104)); tbn.append((B(5, s), .11, m - 12, 104))
for i, (t, so, dao) in enumerate(((T(6, 2), 5, 0), (T(6, 3), 12, 1), (T(6, 4), 30, 2))):   # giậm chân: 4, 9, rồi cả cánh đồng
    put(trong, tung(1.05, 58, 1.1, 1.1), t); put(fx, boom(.85 + .1 * i, 120, 41, 1.6, .8), t); put(trong, crash(.30 + .08 * i, 1.6, .5), t); put(foley, dat(.20, .5, 26, 40 + i), t)
    KEN(t, .13, 64, .86, dao)
    NOI(nguoi, bay(("Pót đi!", 0), (67, 71, 74)[i], .15, so, .012 + .004 * i, (1.0, 1.4), seed=50 + i, thanh="sac", cham=1.6), t + .012, 1.6 + .2 * i); NOI(nguoi, am(("Pót đi!", 0), (67, 71, 74)[i], .15, "sac", 1.10, cham=1.6), t + .012, 1.25)
    if i < 2:
        NOI(nguoi, bay(("Pót đi!", 1), (64, 67)[i], .26, so, .012 + .004 * i, (1.0, 1.4), seed=60 + i, thanh="ngang", cham=1.6), t + 2 * S16, .85 + .1 * i); NOI(nguoi, am(("Pót đi!", 1), (64, 67)[i], .26, "ngang", 1.10, cham=1.6), t + 2 * S16, .70)
    for j in range(min(so, 10)):                                     # con mới bật lên khỏi đất
        BOC(t + .03 + .016 * j, 76 + (0, 4, 7, 12, 2, 9, 14, 5, 16, 11)[j], .30, rng.uniform(-.9, .9))
NOI(nguoi, bay("Hú", 71, .34, 26, .018, (1.0, 1.45), seed=70, thanh="hu", luyen=-7), BAY, 1.25)
KENL(BAY, .27, 64, 1.0, [(0, 0), (.04, 0), (.27, 10)])
put(moi_, moi([(0, 28), (.27, 52)], .29, [(0, 300), (.27, 3000)], .8, tat=.6), BAY); put(foley, coi([(0, 72), (.27, 100)], .275, .30, .25), BAY)
put(fx, swept(.60, [(0, 400), (.6, 8800)], [(0, 0), (.3, .22), (.585, 1), (.6, 0)], .9), G.TRAI - .60, .75); hut(G.TRAI, .55, .7)
for i in range(4):
    go_.append((BAY + i * S16 / 2, .1, (50, 48, 45, 41)[i], 116)); ks.append((BAY + i * S16 / 2, .05, 38, 100 + 6 * i))

# ============================================================ TRÁI ĐẤT · 13,2 – 17,6 ===
TRAI, UCC = G.TRAI, T(7, 2, 3)
KICK(TRAI, 1.0); put(fx, boom(1.25, 130, 32.7, 3.0), TRAI); put(trong, crash(.62, 3.0, .9), TRAI); put(trong, tung(.8, 56, 1.4), TRAI)
KEN(TRAI, .40, 60, 1.0, 1)
for k in range(1, 46):                                               # bánh xe quay chậm dần rồi dừng ở nước Úc
    z = (30 * k / 2100) ** (1 / 2.2)
    if z < UCC - TRAI - .02:
        put(foley, tok(.16 + .34 * (1 - z / .83), 1500 - 420 * z, .5), UCC - z, 1, .5 * np.sin(k * 1.3)); hh.append((UCC - z, .04, 75, 46 + 40 * (1 - z / .83)))
put(fx, swept(.95, [(0, 4200), (.95, 700)], [(0, .9), (.5, .35), (.95, 0)], 1.1), TRAI, .34)
day(TRAI, 1.08, (48, 55, 64, 67, 71, 74), 74); choir += [(TRAI, 1.0, m, 82) for m in (60, 64, 67, 71)]
day(T(7, 3), .55, (45, 55, 60, 64, 67, 72), 66); day(T(7, 4), .55, (50, 54, 60, 64, 69, 72), 70)
day(T(8), .55, (43, 55, 59, 62, 66, 69), 70); day(T(8, 2), .55, (47, 57, 59, 63, 66, 69), 78)
put(foley, chuong(88, .60, 2.0), UCC); put(foley, chuong(95, .35, 1.6), UCC + .05); glock.append((UCC, 1.0, 88, 104)); glock.append((UCC, 1.0, 83, 90))
put(fx, rit(.36, .62, 260, 5200, 80, 77), UCC - .02); put(moi_, moi([(0, 33), (.12, 45), (.4, 45)], .42, [(0, 300), (.16, 2200), (.42, 600)], .60), UCC)
trongcau(7, ".... .... X..x ..x.", ".... .... X... ...o", ".... .... xoxo xoxo", ".... .... .... ...x", "", .80)
trongcau(8, "X..x ..x. .... ....", ".... X..o .... ....", "xoxo xoxo .... ....", "", "", .80)
bacau(7, [(1, 36, 3.4, .9), (7, 33, 1.6, .9), (9, 33, 2.4, .9), (12, 45, .8, .8, 1), (13, 38, 1.6, .9), (15, 50, .8, .8, 1), (16, 42, .8, .7)], .9)
bacau(8, [(1, 31, 2.4, .9), (4, 43, .8, .8, 1), (5, 35, 2.4, .9), (8, 47, .8, .8, 1)], .9)
ghitacau(7, ("Am", "Am", "Am", "D"), ".... .... .xoX xoXx", .95); ghitacau(8, ("GM", "BM", "E", "E"), "xoXx xoXx .... ....", .85)   # 1972: ghita wah
for t, c in ((TRAI, (52, 59, 64, 67, 71)), (UCC, (55, 60, 64, 71)), (T(7, 3, 3), (55, 60, 64, 67)), (T(7, 4), (54, 60, 64, 69)), (T(8), (55, 59, 66, 69)), (T(8, 1, 4), (55, 59, 66, 69)), (T(8, 2), (57, 59, 63, 66)), (T(8, 2, 4), (57, 59, 63, 66))):
    ep += [(t + .006 * i, .42, m, 88) for i, m in enumerate(c)]
for s, m in ((9, 76), (10, 79), (11, 81), (13, 78), (14, 76), (15, 74)):  # câu đáp nhỏ của kèn
    tsax.append((B(7, s), .12, m - 12, 84)); tpt.append((B(7, s), .12, m, 66))
TH = [55, 59, 62, 66, 57, 62, 66, 69, 59, 64, 67, 71, 62, 66, 69, 74, 59, 63, 66, 69, 63, 66, 69, 71, 66, 69, 71, 75, 69, 71, 75, 78, 64, 68, 71, 76, 68, 71, 76, 80, 71]
for j in range(1, 42):                                               # 41 sợi vàng: rời Úc rồi chạm đất nước khác
    a = T(8) + S16 * ((j - 1) // 4) + .022 * ((j - 1) % 4)
    m, p = TH[j - 1] + 12, .85 * np.sin(j * 2.4)
    w = 1.0 if a < 16.4 else .45
    koto.append((a, .5, m, 92 * w)); put(tre, trung(m, .20 * w), a, 1, p * .4)
    b = a + .42
    glock.append((b, .5, m + 12, 58 * (1 if b < 16.45 else .35))); BOC(b, m + 12, .16 * (1 if b < 16.45 else .4), p)
x = coi([(0, 76), (.25, 81), (.55, 88)], .55, .22, .12, .25, .06, .02)
put(foley, x * np.linspace(.2, 1, len(x)), T(8, 2)); day(T(8, 2), .56, (71, 75, 78), 60, trem)
hut(G.T(8, 3), .5, .45)
VN = T(8, 3)                                                         # Việt Nam
KICK(VN, .8, 44); put(fx, boom(.95, 90, 41, 3.0, .25), VN); BA(VN, 28, .95, .9)
choir += [(VN, 1.0, m, 92) for m in (52, 59, 64, 68, 71)]; day(VN, 1.05, (40, 52, 59, 64, 68, 71, 76), 82); ooh += [(VN, 1.0, m, 80) for m in (64, 71)]
put(foley, chuong(88, .50, 2.4), VN); put(foley, chuong(76, .50, 2.4), VN)
for w, m, d, th, t in (("Việt", 64, .20, "nang", VN), ("Nam", 71, .50, "ngang", VN + 2 * S16)):
    NOI(nguoi, bay(("Việt Nam!", 0 if w == "Việt" else 1), m, d, 14, .012, (.95, 1.30), seed=int(m), thanh=th, cham=1.6), t, 1.0); NOI(nguoi, am(("Việt Nam!", 0 if w == "Việt" else 1), m, d, th, 1.05, cham=1.6), t, .55)
for i, m in enumerate((76, 80, 83, 88, 83, 88, 92, 95)):
    put(tre, trung(m - 12, .42 - .02 * i), VN + S16 * i, 1, .5 * (-1) ** i); marimba.append((VN + S16 * i, .3, m - 12, 70))
put(fx, swept(.62, [(0, 260), (.45, 3200), (.62, 7000)], [(0, 0), (.25, .2), (.56, 1), (.62, 0)], .9), G.DONG - .62, .62)   # sà xuống
put(fx, sub808([(0, 52), (.5, 28)], .54, .5, 1.6, .5), T(8, 4), .6); put(foley, coi([(0, 88), (.52, 64)], .54, .10, .5), T(8, 4))

# ============================================================ CÁNH ĐỒNG · 17,6 – 22 ===
DONG, GIO = G.DONG, G.GIO
gio = swept(4.6, [(0, 700), (.5, 1500), (1.1, 900), (1.65, 2100), (2.2, 1100), (3.3, 700), (3.9, 2600), (4.3, 1200), (4.6, 900)],
            [(0, 1), (.25, .55), (1.0, .30), (1.3, .75), (2.1, .60), (2.5, .22), (3.7, .30), (4.0, 1.0), (4.3, .25), (4.5, 0), (4.6, 0)], .8)
put(canhcao, gio, DONG - .04, .30)
put(canhcao, quet(swept(1.25, [(0, 1600), (.35, 4200), (.6, 2400), (.95, 5200), (1.25, 2600)], [(0, 0), (.12, 1), (.5, .35), (.72, 1), (1.25, 0)], 1.2), -.9, .9), VIET := T(9, 3), .30)   # gió viết chữ, từ trái sang phải
put(canhcao, quet(swept(.62, [(0, 1200), (.3, 5600), (.62, 1500)], [(0, 0), (.22, 1), (.62, 0)], 1.0), -.9, .9), T(10, 4), .42)          # gió xoá chữ
day(DONG, 1.08, (45, 52, 61, 64, 68, 71), 60); day(VIET, 1.08, (44, 52, 59, 64, 66, 71), 60); day(GIO, 1.08, (42, 54, 57, 61, 64, 68), 58); day(T(10, 3), .60, (35, 47, 57, 61, 64, 66), 58)
for t, m, d in ((DONG, 33, 1.0), (VIET, 32, 1.0), (GIO, 30, 1.0), (T(10, 3), 35, .55)):
    put(bass, sub808([(0, m)], d, .55, 1.4, .8), t, .85); pizz.append((t, .4, m + 12, 92)); pizz.append((t + 3 * S16, .3, m + 19, 70))
TR = {0: (57, 64, 68, 71, 73, 71, 68, 64), 1: (56, 64, 66, 71, 76, 71, 66, 64), 2: (54, 61, 64, 68, 71, 68, 64, 61), 3: (59, 64, 66, 69)}
for k, ns in TR.items():
    for i, m in enumerate(ns):
        t = DONG + k * 1.1 + i * S16 + (SW if i % 2 else 0)
        put(tre, trung(m, (.80, .46, .62, .50)[i % 4]), t, 1, -.55 + .16 * i); marimba.append((t, .2, m, (88, 56, 72, 60)[i % 4]))
for t in (DONG, VIET, GIO, T(10, 3)):
    put(trong, tung(.32, 64, .7, .3), t)
    for i in range(1, 8, 2):
        if t + i * S16 < 21.5:
            hh.append((t + i * S16 + SW, .05, 70, 40))
put(tre, sao([(0, 80), (.24, 80), (.30, 83), (.55, 83)], .55, .30, .6), 18.15)
put(tre, sao([(0, 80), (.05, 80), (.17, 85), (.27, 85)], .285, .36, .3), VIET)             # cách (sắc)
put(tre, sao([(0, 83), (.09, 79.4), (.20, 83.4), (.27, 83)], .285, .36, .3), VIET + 2 * S16)  # của (hỏi)
put(tre, sao([(0, 85), (.26, 85)], .285, .38, .3), VIET + 4 * S16)                          # thiên
put(tre, sao([(0, 88), (.9, 88)], 1.05, .40, 1.4), VIET + 6 * S16)                          # nhiên
put(tre, sao([(0, 85), (.24, 85), (.29, 83), (.52, 83), (.57, 80), (.9, 80)], .95, .27, 1.2), T(10, 2, 3))
x, _ = thi_tham("Cách của thiên nhiên.", 1.12, 1.0)
put(nguoi, quet(x, -.6, .6), VIET - .04, .42)
put(foley, quet(canh(.34, 5.2, 1.9, 9), -.8, .1), 18.3); put(foley, quet(canh(.22, 5.6, 1.5, 10), -.3, .8), 18.9)
for k in range(2):                                                   # quả đồi ngáy
    put(foley, ngay(1.08, (.42, .62)[k], 5 + k), GIO + 1.1 * k, 1, .05)
for i, m in enumerate((88, 85, 83, 80, 78, 76, 73, 71)):
    celesta.append((T(10, 3, 1) + i * S16 / 2, .6, m, 54 - 3 * i))

# ============================================================ NGỌN ĐỒI THỨC DẬY · 22 – 24,2 ===
DAY = G.DAY
BOC(DAY, 64, 1.0, -.3); put(tre, trung(76, .55), DAY, 1, -.3); put(foley, cop(.35), DAY); marimba.append((DAY, .3, 64, 100)); pizz.append((DAY, .2, 40, 112))
BOC(T(11, 1, 3), 68, 1.0, .3); put(tre, trung(80, .55), T(11, 1, 3), 1, .3); put(foley, cop(.35), T(11, 1, 3)); marimba.append((T(11, 1, 3), .3, 68, 100)); pizz.append((T(11, 1, 3), .2, 44, 112))
for q_ in (.0, .045):
    put(foley, coc(.40, 1180 + 5000 * q_), 22.47 + q_)
put(foley, kit(.26, 900, .08, 1.4), 22.41, 1, .3)
LUI = T(11, 2)
put(fx, swept(1.15, [(0, 200), (.55, 1800), (1.10, 5200), (1.15, 5200)], [(0, 0), (.12, .55), (.6, .6), (1.08, 1), (1.12, 0), (1.15, 0)], .8), LUI, .50)      # máy quay lùi xa
put(fx, boom(.75, 90, 32.7, 2.2, .5), LUI); put(trong, tung(.7, 54, 1.2), LUI)
day(LUI, .54, (36, 48, 60, 64, 67, 72), 84, trem); day(T(11, 3), .54, (38, 50, 62, 66, 69, 74), 94, trem); day(T(11, 4), .50, (35, 47, 59, 63, 66, 69, 75, 78), 108, trem)
choir += [(LUI, .54, m, 76) for m in (60, 64, 67)] + [(T(11, 3), .54, m, 88) for m in (62, 66, 69)] + [(T(11, 4), .46, m, 104) for m in (63, 66, 69, 75)]
KEN(LUI, .46, 60, .70, 1); KEN(T(11, 3), .46, 62, .82, 1); KEN(T(11, 4), .30, 59, 1.0, 2)
for t, m in ((LUI, 36), (T(11, 3), 38), (T(11, 4), 35)):
    KICK(t, .85); BA(t, m, .46, .95)
put(moi_, moi([(0, 33), (.06, 40), (.3, 38)], .34, [(0, 300), (.08, 1700), (.20, 480), (.34, 400)], .95, tat=.22), T(11, 2, 3)); BOC(T(11, 2, 3), 57, .6)
for q_ in (.0, .045):
    put(foley, coc(.36, 1180 + 5000 * q_), 23.15 + q_)
put(foley, lep(1.0, 215), T(11, 3, 3) - .015)
put(foley, roi(.24, 95, 80, .26), T(11, 4) - .24); put(foley, cop(.6), T(11, 4)); put(foley, coc(.65, 390), T(11, 4)); put(foley, chuong(83, .6, 1.5), T(11, 4)); glock.append((T(11, 4), .8, 83, 104)); glock.append((T(11, 4), .8, 90, 84))
put(trong, crash(.40, 1.8, .5), T(11, 4))
put(foley, tho(.74, .95), 23.42)                                     # hít một hơi thật sâu
put(foley, coi([(0, 62), (.70, 86)], .72, .14, .8), 23.43)
for i in range(24):
    t = T(11, 3) + i * 1.02 / 24
    v = .14 + .86 * (i / 23) ** 1.8
    ks.append((t, .04, 38, 108 * v))
    if i % 2 == 0:
        go_.append((t, .05, (41, 43, 45, 47)[min(3, i // 6)], 108 * v)); hh.append((t, .04, 42, 90 * v))
hut(G.NHAY2 - .03, .7, .75)

# ============================================================ GIŨ LÔNG, ĐỨNG HÌNH · 24,2 – 26,4 ===
NH, DUNG = G.NHAY2, T(12, 3)
KICK(NH, 1.0); put(fx, boom(1.15, 125, 41, 2.2), NH); put(trong, crash(.70, 1.6, .5), NH); put(trong, tung(1.0, 58, 1.2), NH)
trongcau(12, "X.xx X.xx .... ....", "..o. X.oX .... ....", "XxXx XxXx .... ....", "", "X.X. X.X. .... ....")
bacau(12, [(1, 28, .9, 1), (2, 40, .7, .9, 1), (3, 28, .9, .9), (4, 38, .7, .9, 1), (5, 40, .8, 1, 1), (6, 38, .8, .8), (7, 35, .8, .9), (8, 38, .7, 1, 1)])
clavcau(12, ("E", "XxXx XxXX .... ....")); ghitacau(12, "E", "XoXo XoXo .... ....", 1.0)
for i in range(8):                                                   # giũ như chó ướt: mỗi móc kép một bên tai
    p = .95 * (-1) ** i
    x = svf(nz(int(.13 * SR)), np.interp(tt(.13), [0, .05, .13], [600, 3600 + 200 * i, 900]), 1.3, 1) * np.sin(np.pi * tt(.13) / .13)
    put(foley, fades(x, .003, .01), NH + i * S16 - .02, .70, p); KEN(NH + i * S16, .075, 64 if i % 4 != 3 else 67, .90 if i % 2 == 0 else .74, 0, i % 2 == 0)
put(foley, brr(.98, .70, 57, 22, (700, 1750)), NH + .02); put(fx, rit(.85, .70, 900, 7800, 150, 12), NH + .08)
for i in range(16):
    go_.append((NH + i * S16 / 2, .05, 63 if i % 4 else 62, 70 + 3 * i))
KENL(DUNG - 2 * S16, .20, 64, 1.0, [(0, 0), (.08, 0), (.20, 6)])
KICK(DUNG, .7); BOC(DUNG, 88, .55); hh.append((DUNG, .03, 42, 70))    # ngắt
for t in (T(12, 3, 3), T(12, 4) - .1375):                            # chớp mắt trong im lặng
    for q_ in (.0, .042):
        put(foley, coc(.42, 1180 + 5200 * q_), t - .02 + q_)
put(foley, coi([(0, 81), (.17, 74)], .18, .15, .15), T(12, 4) - .02)  # nhìn xuống
put(foley, kit(.42, 1150, .10, 1.8), T(12, 4, 2)); put(foley, tho(.13, .45), T(12, 4, 2) - .02)
put(foley, coi([(0, 88), (.11, 66)], .12, .26, .35), T(12, 4, 3)); put(foley, quet(dat(.12, .22, 20, 5), 0, 0), T(12, 4, 3) + .02)
put(foley, roi(.385, 99, 86, .20), G.XU + 2 * S16 - .385)

# ============================================================ MỌC! · 26,4 – 28,6 ===
XU, CHAM = G.XU, T(13, 1, 3)
KICK(XU, 1.0); put(fx, boom(1.45, 135, 41, 3.0, 1.2), XU); put(trong, crash(1.0, 2.6, .7), XU); put(trong, tung(1.25, 52, 1.6, 1.2), XU); put(fx, rit(.26, .95, 160, 6800, 120, 13), XU - .03)
hut(XU, .22, .5)
trongcau(13, "X..x X..x X..x X...", ".... X..o .o.. X.xx", "xoxo xoxo xoxo x...", "..x. ...x ..x. ....", "x.X. x.X. x.X. x.X.")
KEN(XU, .50, 64, 1.0, 0); KEN(XU, .50, 64, .9, 2, False); choir += [(XU, .50, m, 120) for m in (52, 59, 64, 68, 71, 76)]; day(XU, .50, (40, 52, 59, 64, 68, 71, 76, 80), 112)
NOI(nguoi, bay(("Hạt mọc!", 1), 71, .30, 16, .010, (1.0, 1.40), seed=90, thanh="nang", cham=1.6), XU + .012, 1.05); NOI(nguoi, bay(("Hạt mọc!", 1), 59, .32, 14, .010, (.92, 1.15), seed=92, thanh="nang", cham=1.6), XU + .012, 1.05)
NOI(nguoi, am(("Hạt mọc!", 1), 47, .42, "nang", .80, gam=.5, cham=1.6), XU + .012, 1.05); NOI(nguoi, am(("Hạt mọc!", 1), 59, .36, "nang", 1.02, cham=1.6), XU + .012, .95)
put(moi_, moi([(0, 28), (.10, 40), (.55, 40)], .58, [(0, 260), (.12, 2600), (.58, 500)], 1.0), XU)
put(foley, chuong(88, .85, 1.6), CHAM); BOC(CHAM, 88, .9); glock.append((CHAM, .8, 88, 118)); glock.append((CHAM, .8, 92, 100)); put(trong, tung(.5, 84, .5), CHAM)   # dấu nặng
bacau(13, [(1, 28, 2.4, 1), (4, 40, .8, 1, 1), (5, 31, 1.6, 1), (7, 43, .7, .9, 1), (8, 40, .8, 1, 1), (9, 36, 2.4, 1), (12, 48, .8, 1, 1), (13, 38, 2.4, 1), (16, 50, .8, 1, 1)])
clavcau(13, (("E", "G", "C", "D"), "..xX .xxX ..xX .xxX")); ghitacau(13, ("E", "G", "C", "D"), "oxxo xoxx oxxo xoxx", .9)
for s, r_, v in ((5, 67, 1.0), (7, 67, .8), (8, 69, .95)):
    KEN(B(13, s), .12, r_, v)
KEN(T(13, 3), .48, 60, 1.0, 1); KEN(T(13, 4), .40, 62, 1.0, 1); day(T(13, 3), .54, (48, 60, 64, 67, 72, 76, 79), 104); day(T(13, 4), .54, (50, 62, 66, 69, 74, 78, 81), 112)
choir += [(T(13, 3), .54, m, 104) for m in (60, 64, 67, 72)] + [(T(13, 4), .54, m, 114) for m in (62, 66, 69, 74)]
put(foley, lep(.8, 270), T(13, 2) - .01); put(trong, tung(.7, 70, .7), XU + .5)
put(moi_, moi([(0, 45), (.10, 33)], .12, [(0, 1700), (.11, 380)], .6, tat=.3), T(13, 2, 4) - .01)
DI = T(13, 3)
put(moi_, moi([(0, 33), (.30, 57)], .40, [(0, 320), (.30, 2900), (.40, 2600)], .95, tat=.6), DI); put(foley, coi([(0, 74), (.36, 103)], .38, .30, .3), DI)
x, c = bay("Hú", 72, .40, 6, .008, (1.05, 1.25), .3, 91, thanh="hu", luyen=-9)
NOI(nguoi, (x * np.linspace(1, .15, len(x))[:, None], c), DI, .9)
q = np.linspace(0, 1, int(1.06 * SR))                                # sợi lông bay xoáy vào mặt trời
x = svf(nz(len(q)), 700 * 9 ** q, 1.2, 1) * q ** .8
put(fx, fades(np.stack([x * (1 + .9 * np.sin(2 * np.pi * 1.8 * q)), x * (1 - .9 * np.sin(2 * np.pi * 1.8 * q))], 1), .03, .008), DI + .02, .55)
for i in range(30):
    m = (76, 79, 81, 83, 86)[i % 5] + 12 * (i // 10)
    t = DI + .08 + i * .0325
    harp.append((t, .6, min(m, 103), 72 + i)); glock.append((t, .3, min(m, 103), 44 + 1.4 * i)); put(tre, trung(min(m, 98) - 12, .16 + .006 * i), t, 1, .9 * np.sin(i * .75))
put(fx, swept(.9, [(0, 400), (.9, 9000)], [(0, 0), (.5, .2), (.88, 1), (.9, 0)], .9), G.LOGO - .9, .55); hut(G.LOGO, .8, .75)
for i in range(12):
    ks.append((T(13, 4) + i * BEAT / 12, .04, 38, 50 + 5.6 * i)); go_.append((T(13, 4) + i * BEAT / 12, .05, (48, 47, 45, 43)[i // 3], 60 + 4.8 * i))

# ============================================================ LOGO · 28,6 – 33 ===
LO, DAP = G.LOGO, T(14, 1, 3)
KICK(LO, 1.0); put(fx, boom(1.25, 125, 41, 3.0), LO); put(trong, crash(.85, 3.0, .9), LO); put(trong, tung(1.0, 56, 1.5), LO)
KEN(LO, .50, 64, 1.0, 0); choir += [(LO, .80, m, 112) for m in (52, 59, 64, 68, 71, 76)]; day(LO, .85, (40, 52, 59, 64, 68, 71, 76, 80), 104); BA(LO, 28, .26, 1.0)
for i, m in enumerate((64, 68, 71, 76, 78, 80, 83, 85, 88, 92)):     # mười chữ cái bật lên
    t = LO + .02 + i * S16 / 2
    BOC(t, m + 12, .50, -.65 + .14 * i); put(tre, trung(m, .42), t, 1, -.65 + .14 * i); glock.append((t, .8, m + 12 if m < 88 else m, 86)); marimba.append((t, .3, m, 88)); koto.append((t, .6, m, 80))
put(trong, tung(.85, 72, .8, .9), DAP); put(fx, boom(.55, 105, 41, 1.0, .5), DAP); put(foley, cop(.5), DAP); put(moi_, moi([(0, 45), (.05, 33), (.30, 40)], .36, [(0, 1900), (.07, 420), (.16, 1500), (.36, 500)], .70, tat=.20), DAP)
put(foley, roi(.26, 99, 85, .18), 29.20 - .26); put(foley, coc(.5, 470), 29.20); put(foley, chuong(88, .36, 1.2), 29.20)
put(tre, trung(88, .30), LO + .75 + .02, 1, .5)
trongcau(14, ".... X..x X... X..x", ".... ....  .... ....", ".... o.xo x.xo x.xo", "", "", .62)
trongcau(15, "X..x X..x .... ....", ".... .... .... ....", "x.xo x.xo .... ....", "", "", .62)
for b, s in ((14, 5), (14, 13), (15, 5)):
    put(foley, snap(.42), B(b, s), 1, .3); go_.append((B(b, s), .1, 37, 64))
bacau(14, [(5, 28, 1.4, .8), (7, 40, .7, .7, 1), (9, 33, 2.2, .8), (12, 45, .7, .7, 1), (13, 33, 1.4, .75), (15, 43, .7, .6), (16, 45, .7, .7, 1)], .9)
bacau(15, [(1, 36, 2.2, .8), (4, 48, .7, .7, 1), (5, 38, 2.2, .85), (8, 50, .7, .7, 1)], .9)
for t, c in ((T(14, 2), (56, 62, 66, 71)), (T(14, 3), (55, 61, 64, 71)), (T(14, 4), (55, 61, 64, 71)), (T(15), (55, 59, 64, 67)), (T(15, 2), (57, 60, 66, 69))):
    ep += [(t + .008 * i, .46, m, 66) for i, m in enumerate(c)]
for k, ns in enumerate(((64, 71, 68, 76), (69, 76, 73, 81), (67, 72, 76, 79), (69, 74, 78, 81))):
    t0 = (T(14, 2, 3), T(14, 3, 3), T(15, 1), T(15, 2))[k]
    for i, m in enumerate(ns):
        put(tre, trung(m, .24), t0 + i * S16 + (SW if i % 2 else 0), 1, -.5 + .33 * i)
CANG, RUNG, KET = T(15, 3), T(15, 3, 2) + .06, G.KET
BA(CANG, 35, .10, .7); KICK(CANG, .5); hh.append((CANG, .04, 42, 60))
put(foley, cang(RUNG - CANG, .42), CANG); BOC(RUNG, 84, .55, .1)
put(foley, roi(KET - RUNG, 97, 76, .26), RUNG)
KICK(KET, 1.0); SNARE(KET, .85); put(fx, boom(1.0, 120, 41, 1.6, .7), KET); put(trong, tung(1.0, 58, .9, 1.0), KET); put(trong, crash(.42, .8, .25), KET); BA(KET, 28, .22, 1.0)   # dấu phẩy: hết
KEN(KET, .13, 64, 1.0, 0); KEN(KET, .13, 64, .9, 2, False); choir += [(KET, .12, m, 112) for m in (59, 64, 68, 71, 76)]; clav += [(KET, .11, m, 116) for m in CLAV["E"]]; WAH.append((KET, 1.0))
NOI(nguoi, bay(("Hạt mọc!", 1), 71, .20, 14, .008, (1.0, 1.35), seed=95, thanh="nang", cham=1.6), KET + .008, .9); NOI(nguoi, am(("Hạt mọc!", 1), 59, .22, "nang", 1.10, cham=1.6), KET + .008, .9)
put(foley, chuong(88, .60, .9), KET + .004); glock.append((KET, .5, 88, 112)); glock.append((KET, .5, 95, 96)); BOC(KET, 88, .7)
put(foley, lep(.95, 280), KET + .18 - .015)

# ================================================================= GIỌNG ĐỌC ====
W0 = T(14, 2) + .02
p = os.path.join(os.environ.get("NHAC_KHO") or OUT, "khuyen_cao.npz")    # mỗi lần đọc một khác: giữ lại một bản, khẩu hình trong phim đi theo bản ấy
if not os.path.exists(p):
    np.savez(p, **dict(zip("xc", noi(KHUYEN_CAO, 2.70, 4.0, 1.12, cham=1.0, nhan=1.15))))
giong, chu = (np.load(p)[k] for k in "xc")
giong = filt(giong, "highpass", 110)
e = np.sqrt(sg.sosfiltfilt(sos("lowpass", 30), giong ** 2).clip(0) + 1e-7)
giong = giong * (e / e.max()) ** -.35                                # nén nhẹ để chữ nào cũng rõ như nhau
giong = peak(peak(giong, 300, .9, -2.0), 3200, .8, 3.0)
giong = np.tanh(1.15 * giong / np.percentile(np.abs(giong), 99.5)) / np.tanh(1.15)          # tiếng bật của "thuốc" không được chọc thủng
doc_ = buf()
put(doc_, giong, W0, .9)
f0 = int((W0 - .10) * 60)
e = filt(giong, "band", [250, 3200]) ** 2
e = np.sqrt(sg.sosfiltfilt(sos("lowpass", 13), np.r_[np.zeros(SR // 5), e, np.zeros(SR // 2)]).clip(0))
mo = np.interp(np.arange(200) / 60 + f0 / 60 - W0 + .015, np.arange(len(e)) / SR - .2, e)
mo = np.clip(mo / np.percentile(mo[mo > .02 * mo.max()], 88), 0, 1) ** .8
np.savez(os.path.join(O_DAY, "giong.npz"), chu=chu + W0, mo=mo, dau=f0 / 60)

# ================================================================= HOÀ ÂM ====
print("soundfont…", flush=True)
with ThreadPoolExecutor(3) as ex:
    S = dict(zip(parts, ex.map(lambda k: choi(k, *parts[k], sorted(set(uon.get(k, ()))) if len(uon.get(k, ())) > 1 else ()), parts)))

cao = lambda x, f: filt(x, "highpass", f)
ne = np.ones(L)                                                      # né cú kick
for t, v in NHAN:
    i, m = int(t * SR), int(.35 * SR)
    e = 1 - .52 * min(1, v) * np.exp(-np.arange(m) / SR / .085)
    ne[i:i + m] = np.minimum(ne[i:i + m], e[:len(ne[i:i + m])])
p = int(.004 * SR)
ne = np.convolve(np.roll(ne, -p), np.ones(p) / p, "same")[:, None]


def nen(x, thr, ti, att=4, rel=90, bu=0.0):
    return Pedalboard([Compressor(thr, ti, att, rel)])(x.T.astype(np.float32), SR).T.astype(float) * 10 ** (bu / 20)


ghi = cao(S["ghita"], 220)
gn = [(t, .9) for t, d, m, v in ghita if m == 64 or m == 65 or m == 66]
i0, i1 = int(14.5 * SR), int(16.6 * SR)                              # "từ 1972": ghita qua bàn đạp wah
ghi[i0:i1] = wah(ghi[i0:i1], [(t - 14.5, .95 if i % 3 else .7) for i, (t, _) in enumerate(sorted(set(gn))) if 14.5 <= t < 16.55], 420, 2600, .03, .10, 5, .1) * 1.7
cl_ = wah(cao(S["clav"], 170), WAH, 360, 2500, .014, .12, 3.4, .25)
ken = cao(S["hoi"] * .80 + S["tpt"] * .62 + S["tsax"] * .72 + S["tptL"] * .95, 170) + cao(S["tbn"] * .80 + S["bsax"] * .60 + S["tbnL"] * .8, 80)
ken = peak(np.tanh(ken * 1.6) / 1.6, 2300, .8, 2.5)
tram = nen(S["slap"] * 1.15 + S["pop"] * .85, -22, 4, 6, 80, 4)
tram = peak(cao(tram, 55), 900, .9, 2.0)
ng = nen(peak(cao(nguoi, 170), 420, 1.0, -2.0), -20, 3, 3, 90, 3)

e = np.sqrt(sg.sosfiltfilt(sos("lowpass", 12), filt(ng, "band", [300, 4000]).mean(1) ** 2).clip(0))
nn = (1 - .34 * np.clip(e / (np.percentile(e[e > 1e-3], 75) + 1e-9), 0, 1))[:, None]    # đệm né tiếng hô
stems = {  # tên: (tín hiệu, mức, gửi phòng nhỏ, gửi nhà hát, gửi không gian lớn, có né kick)
    "trong": (trong + S["ks"] * .80, .96, .10, .03, 0, False),
    "go": (S["go"] * .80, .80, .16, .06, 0, False),
    "hat": (cao(S["hh"], 1800), 1.25, .08, .02, 0, False),
    "sub": (bass, .56, 0, 0, 0, True),
    "bass": (tram, 1.30, .03, 0, 0, True),
    "clav": (cl_, .95, .12, .03, 0, False),
    "ghita": (ghi, .88, .14, .05, 0, False),
    "ep": (cao(S["ep"], 160), .75, .10, .12, 0, True),
    "ken": (ken, 1.12, .16, .10, .02, False),
    "moi": (cao(moi_, 45), .55, .14, .06, 0, False),
    "tre": (tre, .66, .16, .16, .04, False),
    "gay": (cao(S["marimba"] * .85 + S["kalimba"] * .8 + S["koto"] * .9 + S["harp"] * .8 + S["pizz"] * 1.0, 90), 1.10, .14, .14, .03, False),
    "chuong": (cao(S["glock"] * .42 + S["celesta"] * .8, 300), 1.10, .05, .22, .10, False),
    "day": (cao(S["day"] * .8 + S["trem"] * .75, 70), .95, .04, .24, .05, True),
    "ca": (cao(S["choir"] * 1.05 + S["ooh"] * .7, 150), .85, 0, .30, .10, True),
    "nguoi": (ng, 1.30, .20, .07, .015, False),
    "fx": (filt(cao(fx, 32), "lowpass", 9000, 1), .44, .02, .12, .06, False),
    "foley": (foley, .60, .16, .05, 0, False),
    "canh": (canhcao, .85, .06, .12, .03, False),
}
# khoảng lặng có chủ đích: Poddy trụi lông đứng giữa im phăng phắc; hạt căng rồi rơi
t = np.arange(L) / SR
CAM = ((DUNG + .035, G.XU - .24), (CANG + .10, KET - .003), (KET + .15, 40.0))
cam = np.ones(L)
for a, b in CAM:
    cam *= np.where((t >= a) & (t < b), np.exp(-(t - a) / .018), 1)
cam = cam[:, None]
NE_HO = {"clav", "ghita", "ep", "ken", "moi", "tre", "gay", "day", "ca", "fx", "foley", "hat"}
GIU = {"foley", "nguoi", "canh"}                                      # những thứ vẫn nghe trong khoảng lặng
rong = np.interp(t, [0, 16.45, 16.5, 17.5, 17.6, 26.38, 26.4, 26.9, 27.2, 40], [1, 1, 4.5, 4.5, 1, 1, 2.2, 2.2, 1, 1])[:, None]   # tiếng hô "Việt Nam" vang xa
room, hall, vast, mix, keep = buf(), buf(), buf(), buf(), {}
for k, (x, g, r1, r2, r3, dk) in stems.items():
    x = x * g * (ne if dk else 1) * (1 if k in GIU else cam) * (nn if k in NE_HO else 1)
    keep[k] = x[:int(G.DUR * SR)]
    m = rong if k == "nguoi" else 1
    mix += x; room += x * r1; hall += x * r2 * m; vast += x * r3 * m
if "--bang" in sys.argv:                                              # mức từng nhóm theo đoạn, để cân hoà âm
    moc = [0, .55, 2.2, 4.4, 6.6, 8.8, 11.0, 13.2, 15.4, 16.5, 17.6, 19.8, 22.0, 24.2, 25.3, 26.4, 27.5, 28.6, 29.2, 31.9, 32.45, 33]
    print("%-7s" % "", " ".join("%4.1f" % a for a in moc[:-1]))
    for k, x in keep.items():
        y = peak(cao(x, 90), 2500, .5, 4)
        print("%-7s" % k, " ".join("%4.0f" % max(-99, 20 * np.log10(np.sqrt((y[int(a * SR):int(b * SR)] ** 2).mean()) + 1e-6)) for a, b in zip(moc, moc[1:])))
print("vang…", flush=True)
with ThreadPoolExecutor(3) as ex:
    a, b, c = ex.map(lambda q: rev(*q), ((room, ROOM), (cao(hall, 170), HALL), (cao(vast, 220), VAST)))
wet = cao(a + b * 1.1 + c * 1.1, 110)
im = np.ones(L)
for a, b in ((DUNG + .02, G.XU - .02), (CANG + .06, KET - .002), (KET + .18, 40.0)):
    im *= np.where((t >= a) & (t < b), .05 + .95 * np.exp(-(t - a) / .045), 1)
mix += wet * im[:, None]

# ================================================================== MASTER ====
mix = filt(mix[:int(G.DUR * SR)], "highpass", 28, 2)
board = Pedalboard([LowShelfFilter(70, -1.5, .7), PeakFilter(280, -2.0, .9), PeakFilter(3000, 1.0, .6), HighShelfFilter(9000, -2.0, .7)])
mix = board(mix.T.astype(np.float32), SR).T.astype(float)
ben = cao((mix[:, 0] - mix[:, 1]) / 2, 240)                              # mở rộng hai bên, giữ tiếng trầm ở giữa
mix += np.stack([ben, -ben], 1) * .35

# kéo fader theo đoạn: (từ, đến, LUFS đầu, LUFS cuối)
ride = [
    (0, G.ROI, -22.0, -18.5), (G.ROI, T(1, 4), -20.0, -20.0), (T(1, 4), G.HAT, -17.0, -13.5), (G.HAT, G.NANG, -11.6, -11.2), (G.NANG, SINH, -10.4, -10.0),
    (SINH, T(4, 4), -15.5, -14.5), (T(4, 4), G.NHAY1, -13.5, -10.0), (G.NHAY1, G.NAM, -8.4, -8.4), (G.NAM, TRAI, -8.0, -7.8), (TRAI, UCC, -9.0, -13.0), (UCC, G.DUONG, -12.0, -12.0),
    (G.DUONG, VN, -11.6, -11.6), (VN, T(8, 4), -11.5, -14.0), (T(8, 4), DONG, -14.0, -12.0), (DONG, GIO, -17.0, -16.0), (GIO, T(10, 4), -17.5, -18.0), (T(10, 4), DAY, -18.5, -20.5),
    (DAY, LUI, -18.0, -18.0), (LUI, T(11, 4), -13.5, -11.0), (T(11, 4), NH, -10.5, -9.5), (NH, DUNG, -7.8, -7.8), (DUNG, XU, -20.5, -20.5), (XU, DI, -7.2, -7.6), (DI, LO, -9.0, -8.6),
    (LO, T(14, 2), -8.2, -9.5), (T(14, 2), CANG, -22.0, -22.0), (CANG, KET, -21.0, -20.0), (KET, G.DUR, -11.0, -11.0),
]
tm = np.arange(len(mix)) / SR
gain, bao = np.zeros(len(mix)), []
for a, b, l0, l1 in ride:
    w = min(.8, (b - a) / 2) if b - a > .9 else b - a
    ga, gb = l0 - loud(mix, a, a + w), l1 - loud(mix, b - w, b)
    s = (tm >= a) & (tm < b)
    gain[s] = np.interp(tm[s], [a, b], [ga, gb]) if b - a > .9 else (ga if l0 == l1 else ga + (l1 - l0) * (tm[s] - a) / (b - a) - (l1 - l0) / 2)
    bao.append("%.1f:%+.1f/%+.1f" % (a, ga, gb))
print("fader dB:", " ".join(bao))
k = int(.010 * SR)
w = np.hanning(2 * k + 1)
gain = np.roll(np.convolve(np.pad(gain, (k, k), "edge"), w / w.sum(), "valid"), -k)            # đổi mức xong ngay trước cú gõ
mix *= (10 ** (gain / 20))[:, None]

hut_hoi = np.ones(len(mix))                                          # hụt một nhịp thở ngay trước mỗi cú lớn
for t0, v in [(G.HAT, .6), (G.NANG, .4), (G.NHAY1, .75), (T(5, 2), .35), (T(5, 3), .35), (T(5, 4), .35), (G.NAM, .5), (T(6, 2), .5), (T(6, 3), .5), (T(6, 4), .5), (TRAI, .75), (VN, .6), (DONG, .7), (NH, .8), (LO, .7)]:
    i0, i1 = int((t0 - .080) * SR), int((t0 - .002) * SR)
    hut_hoi[i0:i1] = np.minimum(hut_hoi[i0:i1], 1 - v * smooth(np.linspace(0, 1.35, i1 - i0)))
mix *= hut_hoi[:, None]

# giọng đọc khuyến cáo nằm trên hết, nhạc né theo từng chữ
gd = doc_[:len(mix)] * 10 ** ((-12.6 - loud(doc_[:len(mix)] + 1e-9, W0, W0 + 2.7)) / 20)
e = np.sqrt(sg.sosfiltfilt(sos("lowpass", 9), gd.mean(1) ** 2).clip(0))
mix *= (1 - .30 * np.clip(e / (np.percentile(e[e > 1e-4], 70) + 1e-9), 0, 1))[:, None]
gd = gd + .10 * rev(gd, ROOM)[:len(gd)]
keep["doc"] = gd
mix += gd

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
mix[-int(.10 * SR):] *= np.linspace(1, 0, int(.10 * SR))[:, None] ** 1.5
mix[:int(.002 * SR)] *= np.linspace(0, 1, int(.002 * SR))[:, None]
tp = np.abs(sg.resample_poly(mix, 4, 1, axis=0)).max()
mix *= min(1.0, DINH / tp)
print("LUFS %.2f  true peak %.2f dBTP  g_out %.2f dB" % (meter.integrated_loudness(mix), 20 * np.log10(np.abs(sg.resample_poly(mix, 4, 1, axis=0)).max()), 20 * np.log10(g_out)))
sf.write(os.path.join(OUT, "moc.wav"), mix, SR, subtype="PCM_24")

hop, env = SR // G.FPS, {}                                           # đường bao theo khung hình, 0..1
for k, x in [*keep.items(), ("mix", mix)]:
    p = np.sqrt((x[:hop * G.N].reshape(G.N, hop, 2) ** 2).mean((1, 2)))
    env[k] = p / (np.percentile(p[p > 0], 99.5) + 1e-9) if (p > 0).any() else p
np.savez(os.path.join(OUT, "moc_env.npz"), **env)
if "--stem" in sys.argv:
    np.savez(os.path.join(OUT, "stem.npz"), **{k: x.astype(np.float32) for k, x in keep.items()})
