"""Nhạc của phim "Gõ", viết và tổng hợp bằng code trên đúng lưới nhịp của hình (grid.py): 120 BPM, 12/8.

La ngũ cung (la đô rê mi sol), kết ở la trưởng khi ngôi sao "trả lời". Câu chữ trên hình được đàn bầu, t'rưng đọc theo dấu thanh.

    python music.py THU_MUC   ->  go.wav (48 kHz, 24 bit) và go_env.npz (đường bao từng nhóm nhạc cụ theo khung hình)
"""
import os
import sys
from concurrent.futures import ThreadPoolExecutor

import grid as G
from grid import T, TRI
from nhaccu_go import *
from pedalboard import HighShelfFilter, LowShelfFilter, PeakFilter, Pedalboard

OUT = sys.argv[1] if len(sys.argv) > 1 else "out"
os.makedirs(OUT, exist_ok=True)

CH = {  # hợp âm, từ trầm lên cao
    "Am": [45, 52, 57, 60, 64], "F": [41, 53, 57, 60, 65], "G": [43, 50, 55, 59, 62], "C": [48, 55, 60, 64, 67], "Dm": [50, 57, 62, 65, 69],
    "Es": [40, 52, 57, 59, 64], "A": [45, 52, 57, 61, 64], "A5": [45, 52, 57, 64, 69], "Gb": [47, 55, 62, 67, 71],
}
SUB = {"Am": 33, "A5": 33, "A": 33, "F": 29, "G": 31, "C": 36, "Dm": 38, "Es": 28, "Gb": 35}
parts = {}


def part(name, bank, prog):
    return parts.setdefault(name, (bank, prog, []))[2]


koto, marimba, harp, piano = part("koto", 0, 107), part("marimba", 0, 12), part("harp", 0, 46), part("piano", 0, 0)
celesta, glock = part("celesta", 0, 8), part("glock", 0, 9)
vlnF, vlaF, celF, basF = part("vlnF", 20, 48), part("vlaF", 30, 48), part("celF", 40, 48), part("basF", 50, 48)
vlnS, vlaS, celS, basS = part("vlnS", 20, 49), part("vlaS", 30, 49), part("celS", 40, 49), part("basS", 50, 49)
trem, choir = part("trem", 20, 44), part("choir", 0, 52)
horn, tbn, tuba, tpt = part("horn", 0, 60), part("tbn", 0, 57), part("tuba", 0, 58), part("tpt", 0, 56)
timp, taiko = part("timp", 0, 47), part("taiko", 0, 116)

trong, go_, dong, bass, lead, tre, fx, foley = (buf() for _ in range(8))
NHAN = []                                                            # cú gõ lớn: bass và dàn nhạc né


def TUNG(t, v=1.0, f=62.0, **k):
    if v >= .6:
        NHAN.append((t, v))
    put(trong, tung(v, f, **k), t)


def CAC(t, v=1.0, f=1.0, pan=0.0):
    put(go_, cac(v * rng.uniform(.93, 1.05), f * rng.uniform(.985, 1.015)), t, 1, pan)


def SUBB(t, m, d, v=1.0, to=None):
    put(bass, sub808([(0, m), (d * .7, m), (d, to if to else m)], d + .06, v, 2.2, max(.25, d * .7)), t)


def nhip(t0, s, v=1.0, tv=1.0):
    """Câu gõ, mỗi ký tự một chùm ba. T t: tùng mạnh / nhẹ; C c: cắc mạnh / nhẹ; + : cả hai."""
    for i, ch in enumerate(s.replace(" ", "")):
        t = t0 + i * TRI
        if ch in "T+":
            TUNG(t, .85 * v * tv)
        if ch == "t":
            TUNG(t, .48 * v * tv, 70)
        if ch in "C+":
            CAC(t, .8 * v, 1, .25)
        if ch == "c":
            CAC(t, .42 * v, 1.12 if i % 2 else 1.0, .4 if i % 2 else -.3)


def dan(t, chord, d, v, top=True, low=True, tp=0):
    """Cả dàn giáng một hợp âm."""
    c = [m + tp for m in CH[chord]]
    for m in c:
        horn.append((t, d, m, v)); vlaF.append((t, d, m, v + 4)); vlnF.append((t, d, m + 12, v + 4))
        celF.append((t, d, m - 12 if m > 52 else m, v + 4))
    for m in c[:3]:
        tbn.append((t, d, m, v + 4))
    if top:
        for m in c[2:]:
            tpt.append((t, d, m, v - 10))
    if low:
        b = SUB[chord] + tp
        basF.append((t, d, b + (12 if b < 31 else 0), v + 4)); tuba.append((t, d, b + (12 if b < 29 else 0), v))


def ca(t, d, notes, v):
    for m in notes:
        choir.append((t, d, m, v))


def day(t, d, notes, v):
    """Dây kéo dài."""
    for m in notes:
        (celS if m < 55 else vlaS if m < 67 else vlnS).append((t, d, m, v))


def hut(t, d, v, dst=None, m=None):
    """Tiếng hút ngược vào đúng thời điểm t."""
    x = nguoc(chieng(1.0, d * 1.6, 7, .5)[: int(d * SR)])
    put(fx if dst is None else dst, fades(x, .02, .003), t - d, v)
    if m:
        put(fx if dst is None else dst, fades(nguoc(cong(m, 1.0, d * 2.2, 1.4, 9)[: int(d * SR)]), .02, .003), t - d, v * .8)


# ============================================================ GÕ · 0 – 4,5 ===
hut(T(1), .48, .95, m=45)
r = swept(.5, [(0, 300), (.5, 7500)], [(0, 0), (.3, .12), (.49, 1), (.5, 0)], .9)
put(fx, r, 0.0, .40)

TUNG(T(1), 1.15, 58); put(fx, boom(1.05, 120, 41, 2.6), T(1)); put(dong, cong(45, 1.0, 6.5, 1.8, 1), T(1)); put(dong, chieng(.85, 4.0, 2, .5), T(1)); put(trong, crash(.42, 2.4, .7), T(1)); CAC(T(1), 1.0)
SUBB(T(1), 33, 1.3, .95)
put(lead, bau([(0, 57), (.07, 57), (.13, 55), (.20, 60), (.6, 60)], 1.6, .85, "ô", vib=1.3, stop=1.0), T(1))            # "Gõ": dấu ngã
TUNG(T(1, 3), .90, 60); put(dong, cong(45, .55, 4, 1.3, 2), T(1, 3)); CAC(T(1, 3), .8); SUBB(T(1, 3), 33, .45, .7)
for i, v in enumerate((.55, .62, .75)):
    TUNG(T(1, 4, 1 + i), v, 64 + 3 * i); CAC(T(1, 4, 1 + i), .45 + .1 * i, 1 + .06 * i)
hut(T(2), .46, .55)

TUNG(T(2), 1.1, 58); put(fx, boom(.85, 110, 41, 2.2), T(2)); put(dong, cong(45, .9, 6, 1.6, 3), T(2)); put(dong, chieng(.85, 4.5, 4, .6), T(2)); put(trong, crash(.40, 2.4, .7), T(2)); SUBB(T(2), 33, .9, .9)
gl = [57, 60, 62, 64, 67, 69, 72, 74, 76, 79, 81, 84]                # mỗi vành của mặt trống hiện ra là một dây đàn tranh
for i, m in enumerate(gl):
    t = T(2) + max(0, i - 1) * TRI * .58
    koto.append((t, 1.2, m, 84 + 3 * i)); put(tre, trung(m, .16 + .012 * i), t, 1, -.5 + .09 * i)
    if i > 8:
        celesta.append((t, .8, m + 12, 60))
day(T(2), 1.95, [45, 52, 57], 58); day(T(2, 3), .95, [64], 60)
nhip(T(2), "+cc tcc", .62)
nhip(T(2, 3), "+cc", .72)
nhip(T(2, 4), "+Cc", .85)
for i in range(6):                                                   # vành quay nhanh dần: rung trống
    TUNG(T(2, 4) + i * TRI / 2, .30 + .06 * i, 72); CAC(T(2, 4) + i * TRI / 2, .22 + .07 * i, 1.1, .3 * (-1) ** i)
SUBB(T(2, 3), 33, .45, .8); SUBB(T(2, 4), 31, .46, .85)
put(lead, bau([(0, 69), (.05, 69)], .5, .62, "a", vib=.4, stop=.30), T(2, 3))                                            # "một ngôi sao"
put(lead, bau([(0, 72)], .5, .66, "ô", vib=.4, stop=.30), T(2, 3, 3))
put(lead, bau([(0, 74), (.10, 76), (.5, 76)], 1.0, .78, "a", vib=1.6, stop=.62), T(2, 4, 1))
for m in (69, 76):
    trem.append((T(2, 3), .97, m, 74))
hut(T(3), .40, .55)

# ============================================================ TÙNG CỐC CỘP G-O-X · 4,5 – 6,5 ===
TUNG(T(3), 1.25, 55, dur=1.8, da=1.4); put(fx, boom(.70, 100, 38, 1.6, .6), T(3)); put(dong, cong(45, .35, 3, 1, 5), T(3)); SUBB(T(3), 33, .42, .9)
put(foley, coc(1.15, 540), T(3, 2)); put(foley, coc(.40, 1085), T(3, 2)); put(tre, trung(76, .75), T(3, 2)); SUBB(T(3, 2), 40, .16, .55)
put(foley, cop(1.35), T(3, 3)); put(fx, boom(.45, 95, 45, .9, .4), T(3, 3)); koto.append((T(3, 3), .3, 50, 96)); SUBB(T(3, 3), 38, .20, .75)
for i, (m, f) in enumerate(((64, .92), (67, 1.0), (69, 1.10))):
    t = T(3, 4, 1 + i)
    put(foley, phim(1.25, f), t); put(tre, trung(m, .55), t); koto.append((t, .3, m, 98)); marimba.append((t, .3, m - 12, 92)); SUBB(t, (33, 36, 38)[i], .13, .62)
nhip(T(3), ".cc .cc .cc ...", .55)
for b in (2, 3):
    put(go_, cac(.10, 1.6), T(3, b, 3))
for t, up in ((T(3, 2), .16), (T(3, 3), .18)):
    whoosh(t, fx, .22, up=up, down=.06, lo=500, hi=4200)

# ============================================================ Ô TRỐNG · 6,5 – 8,5 ===
put(fx, boom(.40, 80, 41, 1.4, .3), T(4)); put(dong, cong(57, .30, 4.5, .5, 6), T(4))
day(T(4), 1.42, [57, 64], 30); day(T(4, 2), .92, [69, 76], 26)
for i, m in enumerate((69, 69, 69, 72, 64, 62, 69, 76)):             # Hôm nay, ta gõ vào một ô trống: cao độ theo dấu thanh
    t = T(4) + (i + 1) * TRI
    put(tre, trung(m, .62), t, 1, -.35 + .1 * i); marimba.append((t, .25, m - 12, 54)); celesta.append((t, .5, m + 12, 40))
    for j in range(3):
        put(foley, phim((.42, .22, .26)[j], rng.uniform(.9, 1.15)), t + j * .034, 1, rng.uniform(-.25, .25))
put(foley, chuong(88, .16, 1.0), T(4) + 8 * TRI + .12); put(foley, chuong(95, .08, .8), T(4) + 8 * TRI + .15)                # nút sáng lên
d = .34                                                              # rồi chỉ còn tiếng dùi xé gió
put(fx, swept(d, [(0, 240), (d * .8, 1500), (d, 5200)], [(0, 0), (d * .5, .10), (d * .97, 1), (d, 0)], 1.2), T(5) - d, .55)

# ============================================================ NGÔI SAO TRẢ LỜI · 8,5 – 10,5 ===
TUNG(T(5), 1.35, 55, dur=1.8, da=1.3); put(fx, boom(1.2, 130, 38, 3.0), T(5)); put(dong, cong(45, 1.2, 7, 2.2, 7), T(5)); put(dong, chieng(1.0, 4.0, 8, .5), T(5)); put(trong, crash(.55, 1.8, .40), T(5))
SUBB(T(5), 33, .44, 1.0); SUBB(T(5, 2), 33, .28, .95); SUBB(T(5, 2, 3), 36, .15, .9); SUBB(T(5, 3), 38, .30, .95); SUBB(T(5, 3, 3), 38, .16, .9); SUBB(T(5, 4), 40, .15, .95); SUBB(T(5, 4, 2), 40, .15, .95); SUBB(T(5, 4, 3), 43, .15, .95, 41)
dan(T(5), "Am", .36, 118); ca(T(5), .40, [57, 64, 69, 72, 76], 112); day(T(5), .40, [69, 76, 81], 96)
for t, c, d in ((T(5, 2), "Am", .27), (T(5, 2, 3), "C", .13), (T(5, 3), "Dm", .27), (T(5, 3, 3), "F", .14)):          # mỗi tiếng một cú
    dan(t, c, d, 112); ca(t, d, [x + 12 for x in CH[c][1:]], 112); TUNG(t, 1.0, 58); CAC(t, .9)
dan(T(5, 4), "Es", .15, 106); dan(T(5, 4, 2), "Es", .15, 108); dan(T(5, 4, 3), "Es", .15, 114)
nhip(T(5), ".cc .c. .c. TTT", 1.0)
for t in (T(5, 2), T(5, 4)):
    put(trong, snare(.60), t)
for i, (t, c, dd, vw, m) in enumerate((  # bốn tiếng, bốn dấu: ngang, ngang, hỏi, huyền
        (T(5, 2), [(0, 69)], .34, "ô", 69), (T(5, 2, 3), [(0, 72)], .18, "a", 72), (T(5, 3), [(0, 76), (.10, 71), (.17, 71), (.27, 77)], .36, "a", 76), (T(5, 3, 3), [(0, 74), (.20, 69), (.5, 69)], .60, "ê", 69))):
    put(lead, bau(c, dd + .5, 1.0, vw, vib=1.0, stop=dd), t)
    tpt.append((t, dd, m, 104)); horn.append((t, dd, m, 108)); horn.append((t, dd, m - 12, 104)); vlnF.append((t, dd, m + 12, 108)); koto.append((t, .5, m + 12, 100))
    put(dong, cong(m, .34, 2.4, 1.3, 20 + i), t)
for i in range(18):                                                  # các vành quay của quả cầu: đàn tranh cuộn vòng
    t = T(5) + .16 + i * TRI / 2
    koto.append((t, .3, [69, 72, 76, 79, 81, 84][i % 6], 62 + i))
    put(tre, trung([69, 72, 76, 79, 81, 84][(i * 2) % 6], .20), t, 1, float(np.sin(i * .9)) * .8)
put(fx, shing(.38), T(5) + .05)
hut(T(6), .40, .80, m=41)

# ============================================================ GPT-6.3 ASTRA · 10,5 – 12,5 ===
for t, c, d, v, m, f in ((T(6), "F", .48, 120, 72, 55), (T(6, 2), "G", .47, 116, 74, 57), (T(6, 3), "A5", .98, 124, 76, 55)):
    TUNG(t, 1.3, f, dur=1.7, da=1.2); dan(t, c, d, v); ca(t, d + .02, [x + 12 for x in CH[c][1:]], 116); SUBB(t, SUB[c], d, 1.0)
    put(trong, crash(.55 if c != "G" else .32, 2.2, .7), t); put(fx, boom(1.0 if c != "G" else .6, 120, float(hz(SUB[c])), 2.2), t); put(dong, cong(m - 24, .8, 5, 1.8, int(m)), t)
    tpt.append((t, d, m, 112)); tpt.append((t, d, m + 12, 96)); horn.append((t, d, m, 114)); vlnS.append((t, d, m + 12, 108)); vlnS.append((t, d, m, 100)); timp.append((t, .5, {"F": 41, "G": 43, "A5": 45}[c], 118))
    put(lead, bau([(0, m - 2), (.05, m)], d + .5, .9, "a", vib=1.2, stop=d - .03), t)
    for mm in (50, 43):
        taiko.append((t, .4, mm, 124))
put(dong, chieng(.95, 5, 11, .6), T(6)); put(dong, chieng(.95, 5.5, 12, .7), T(6, 3))
nhip(T(6), ".cc .Cc .cc cCc", .9)
whoosh(T(6, 2), fx, .45, up=.24, down=.20, lo=300, hi=5200, pan=(.7, -.7))
for i, m in enumerate((64, 69, 72, 76, 81, 84, 88)):
    harp.append((T(6, 3) + .02 * i, 1.4, m, 92))
put(lead, bau([(0, 76), (.10, 81), (.5, 81)], 1.1, .80, "a", vib=1.6, stop=.44), T(6, 4))
for i in range(6):
    t = T(6, 4) + i * TRI / 2
    TUNG(t, .40 + .07 * i, 74 - 2 * i); put(trong, snare(.20 + .09 * i), t); taiko.append((t, .1, 57 - 2 * i, 88 + 6 * i))
r = swept(.5, [(0, 500), (.5, 9500)], [(0, 0), (.3, .2), (.487, 1), (.5, 0)], .8)
put(fx, r, T(7) - .5, .5)

# ============================================================ NGHE · 12,5 – 16,5 ===
put(foley, vo(1.5, 190, .24, 3), T(7)); put(fx, boom(.85, 110, 41, 2.2, .7), T(7)); TUNG(T(7), .95, 58); put(dong, chieng(.30, 4, 13, .3), T(7)); SUBB(T(7), 33, .9, .75)
hinh = [(T(7), 57), (T(7, 3), 60), (T(7, 4), 62), (T(8), 64), (T(8, 2), 67), (T(8, 3), 69)]                              # mỗi nốt nắn cát vàng thành một hình
nen = [[45, 52, 57], [48, 55, 60], [50, 57, 62], [52, 59, 64], [43, 55, 62, 67], [45, 57, 64, 69]]
for i, ((t, m), c) in enumerate(zip(hinh, nen)):
    e = hinh[i + 1][0] if i < 5 else T(8, 4)
    d = e - t
    put(dong, cong(m, .80, d + 2.2, .9, 30 + i), t)
    n = tt(d + .25)                                                  # âm thuần đang rung mặt trống
    s = np.sin(2 * np.pi * hz(m) * n) + .35 * np.sin(4 * np.pi * hz(m) * n) + .12 * np.sin(6 * np.pi * hz(m) * n)
    put(lead, fades(s * (.55 + .45 * np.exp(-n / .15)) * (1 + .12 * np.sin(2 * np.pi * 6 * n)), .004, .22), t, .20 + .012 * i)
    put(foley, cat(.62 if i else .95, .95 if i else 1.2), t, .55)
    day(t, d + .02, c, 40 + 5 * i); ca(t, d + .02, [x + 12 for x in c[-2:]], 34 + 6 * i)
    put(tre, trung(m + 12, .55), t); marimba.append((t, .5, m, 86)); celesta.append((t, .8, m + 24, 62)); koto.append((t, .8, m + 12, 80))
    if i:
        TUNG(t, .52 + .03 * i, 62); SUBB(t, {48: 36, 50: 38, 52: 40, 43: 31, 45: 33}[c[0]], .40, .62)
arp = [[69, 76, 81], [72, 79, 84], [74, 81, 86], [76, 83, 88], [79, 86, 91], [81, 88, 93]]
for k in range(21):                                                  # t'rưng đi chùm ba bên dưới
    t = T(7) + k * TRI
    i = max(j for j, h in enumerate(hinh) if t >= h[0] - .001)
    if k % 3:
        put(tre, trung(arp[i][k % 3] - 12, .20 + .008 * k), t, 1, .45 * (-1) ** k)
    CAC(t, .13 + .010 * k + (.10 if k % 3 == 0 else 0), 1.25, .5 * (-1) ** k)
    if k % 3 == 0 and k and all(abs(t - h[0]) > .01 for h in hinh):
        TUNG(t, .34, 66)
TUNG(T(8, 4), 1.0, 58); put(dong, cong(45, .75, 5, 1.6, 40), T(8, 4)); SUBB(T(8, 4), 33, .30, .85); CAC(T(8, 4), .8); put(foley, vo(.5, 60, .1, 9), T(8, 4))
TUNG(T(8, 4, 2), .55, 66); TUNG(T(8, 4, 3), .75, 64); day(T(8, 4), .5, [45, 57, 64, 69, 76], 74)
hut(T(9), .34, .45)

# ============================================================ NHÌN · 16,5 – 20,5 ===
LOCK = T(9, 3)
TUNG(T(9), 1.05, 58); put(dong, cong(45, .7, 5, 1.6, 41), T(9)); put(dong, chieng(.55, 3, 42, .6), T(9)); SUBB(T(9), 33, .8, .85)
d = LOCK - .16 - T(9)
n = int((d + .10) * SR)
g = np.arange(n) / SR / d
fr = 3 * (16 ** np.clip(g, 0, 1))                                    # hình trên trống lướt qua mắt: 3 rồi 48 lần mỗi giây
am = .5 + .5 * np.sin(2 * np.pi * np.cumsum(fr) / SR)
w = np.stack([svf(nz(n), 350 * (14 ** np.clip(g, 0, 1)), 1.6, 1) * (am if s else 1 - .8 * am) for s in (0, 1)], 1) * (.15 + .85 * np.clip(g, 0, 1) ** 1.4)[:, None]
put(fx, fades(w, .02, .08), T(9), .80)
gl = np.zeros(n)
for b in (45, 52, 57, 64):
    gl += sg.sawtooth(2 * np.pi * np.cumsum(hz(b + 12 * np.clip(g, 0, 1) ** 1.6)) / SR + b)
put(fx, fades(filt(gl * np.clip(g, 0, 1) ** 1.8, "lowpass", 3200), .02, .06), T(9), .13)
t, k = T(9) + TRI, 0
while t < LOCK - .17:                                                # tùng dồn dần
    q = (t - T(9)) / d
    TUNG(t, .38 + .38 * q, 64 + 8 * q); CAC(t, .25 + .4 * q, 1.05, .3 * (-1) ** k); put(trong, snare(.10 + .28 * q), t)
    t, k = t + TRI * (1 if q < .4 else .5 if q < .78 else .25), k + 1

TUNG(LOCK, 1.25, 55, da=1.3); put(fx, boom(.95, 120, 41, 2.2), LOCK); put(dong, cong(57, .8, 5, 2.2, 43), LOCK); put(dong, chieng(.75, 4, 44, .35), LOCK); put(trong, crash(.50, 2.2, .6), LOCK); put(fx, shing(.45), LOCK - .01)
prog = [(T(9, 3), "Am", 1.0), (T(10), "F", .5), (T(10, 2), "G", .5), (T(10, 3), "C", .5), (T(10, 4), "Gb", .5)]
for i, (t, c, d) in enumerate(prog):
    dan(t, c, min(.26, d) if i < 4 else .2, 108 - 8 * (i == 4), top=i < 4); day(t, d, [x + 12 for x in CH[c][1:]], 74 if i < 4 else 56); ca(t, d, [x + 12 for x in CH[c][2:]], 76 if i < 4 else 50)
    SUBB(t, SUB[c], .30, .98 if i < 4 else .7)
    if i:
        SUBB(t + 2 * TRI, SUB[c], .15, .85 if i < 4 else .5)
SUBB(T(9, 4), 33, .15, .9); SUBB(T(9, 4, 3), 31, .15, .9)
nhip(LOCK, "+cc Tct", 1.0); nhip(T(10), "+ct Tcc +ct", 1.0); nhip(T(10, 4), "tc. ...", .7)
for t in (T(9, 4), T(10, 2)):
    put(trong, snare(.62), t)
ost = [69, 76, 81, 72, 76, 79, 69, 72, 77, 67, 74, 79, 72, 76, 79, 71, 74, 79]
for k, m in enumerate(ost):                                          # mỗi chùm ba một nốt, như từng khung của hình động
    t = LOCK + k * TRI
    a = 1 if k < 15 else .6 - .12 * (k - 15)
    put(tre, trung(m, .58 * a), t, 1, .55 * (-1) ** k); put(tre, trung(m - 12, .34 * a), t, 1, -.3 * (-1) ** k); marimba.append((t, .2, m, 84 * a)); put(go_, hat(.20 * a, .02), t + TRI / 2, 1, .3)
    if k % 3 == 0:
        koto.append((t, .5, m, 96 * a))
for t, c, d, v in ((LOCK, [(0, 74), (.06, 76), (.7, 76)], .80, .55), (T(9, 4, 3), [(0, 79)], .15, .5), (T(10), [(0, 79), (.05, 81), (.45, 81)], .48, .58), (T(10, 2), [(0, 79)], .32, .52), (T(10, 2, 3), [(0, 76)], .15, .48)):
    put(lead, sao(c, d, v), t)
    put(lead, bau([(q, m - 12) for q, m in c], d + .3, .55, "a", vib=.8, stop=d), t)
run = [76, 79, 81, 84, 86, 88, 91]                                   # chim cất cánh
for i, m in enumerate(run):
    put(lead, sao([(0, m)], .09, .42), T(10, 3) + i * TRI / 3, 1, .1 * i - .3)
put(lead, sao([(q, 93 + (2 if int(q * 17) % 2 else 0)) for q in np.arange(0, .55, .0295)], .58, .42, 0), T(10, 3) + 7 * TRI / 3)
for i, (t0, p) in enumerate(((T(10, 3), -.5), (T(10, 3) + .05, .4), (T(10, 3) + .13, 0), (T(10, 4), .7), (T(10, 4) + .08, -.7))):
    put(foley, canh(.85, 10.5 + i, 1.15, 50 + i), t0, 1, p)
for i, m in enumerate((60, 64, 67, 72, 76, 79, 84, 88)):
    harp.append((T(10, 3) + .035 * i, 1.4, m, 88 - 3 * i))
    if m > 66:
        vlnS.append((T(10, 3) + .035 * i, .5, m, 72 - 4 * i))
for t0, p0, p1 in ((T(10, 4) + .05, .2, -.8), (T(10, 4, 3) + .02, .1, -.9), (T(11) + .06, .9, -.9)):      # ba con lướt sát ống kính: vút qua từ phải sang trái
    x = swept(.52, [(0, 420), (.30, 2600), (.52, 700)], [(0, 0), (.18, .10), (.30, 1), (.40, .35), (.52, 0)], 1.1, stereo=False)
    for j, (a0, a1) in enumerate(((0, .26), (.26, .34), (.34, .52))):
        w = np.zeros(len(x)); i0, i1 = int(a0 * SR), int(a1 * SR); w[i0:i1] = 1
        w = np.convolve(w, np.ones(960) / 960, "same")
        put(foley, x * w * .62, t0 - .30, 1, p0 + (p1 - p0) * j / 2)
hut(T(11), .42, .30)

# ============================================================ THỨC · 20,5 – 24,5 ===
A = T(11)
put(dong, cong(41, .75, 6, .8, 60), A); put(fx, boom(.45, 80, 43.6, 2.0, .3), A); SUBB(A, 29, 1.0, .55)
day(A, 1.0, [41, 53, 57, 60, 64], 44); day(T(11, 3), 1.0, [45, 52, 59, 64], 46); ca(A, 2.0, [69, 76], 26)
phep = [0, 57, 64, 0, 76, 72, 74, 67, 69, 72, 76, 74, 65, 69, 72, 77, 67, 74, 79, 83, 76, 81, 84, 88]                    # 24 giờ, mỗi giờ một nốt
for i, m in enumerate(phep):
    t = A + i * TRI
    ng = max(0.0, (i - 11) / 12)                               # về sáng thì to dần
    put(foley, tok(.34 + .15 * ng, 980 if i % 2 == 0 else 760, .6), t, 1, .12 * (-1) ** i)
    if m:
        v = .30 + .25 * ng
        celesta.append((t, 1.0, m + 12, 56 + 36 * ng)); koto.append((t, .8, m, 60 + 40 * ng)); put(tre, trung(m, v), t, 1, .5 * (-1) ** i)
        if i >= 12:
            marimba.append((t, .3, m, 66 + 40 * ng)); vlnF.append((t, .12, m, 50 + 50 * ng)); vlaF.append((t, .12, m - 12, 50 + 50 * ng))
put(foley, cop(.62), A + 3 * TRI); TUNG(A + 3 * TRI, .45, 58)                                                             # mái nhà rơi xuống
put(dong, chuong(76, .85, 3.0), A + 4 * TRI); put(dong, chuong(81, .45, 2.6), A + 4 * TRI + .01); piano.append((A + 4 * TRI, 2.0, 64, 60)); piano.append((A + 4 * TRI, 2.0, 57, 56))     # đèn sáng
for i in range(8):                                                   # dế
    for j in range(3):
        g = tt(.034)
        put(foley, np.sin(2 * np.pi * (4350 + 60 * (i % 2)) * g) * np.sin(np.pi * g / .034) ** 2, A + .25 + i * .24 + j * .045, .018, .7 * (-1) ** i)
put(lead, bau([(0, 62), (.10, 64), (.3, 64)], .75, .60, "ô", vib=1.2, stop=.48), A + TRI)
put(lead, bau([(0, 67), (.09, 69), (.6, 69)], 1.3, .72, "ư", vib=1.5, stop=.80), A + 4 * TRI)
put(lead, bau([(0, 72), (.12, 71), (.18, 69)], .7, .60, "a", vib=1.0, stop=.30), A + 9 * TRI)
put(lead, bau([(0, 67), (.10, 64), (.4, 64)], .7, .62, "ô", vib=1.2, stop=.34), A + 10.5 * TRI)

sang = [(T(12), "F", 60), (T(12, 2), "G", 72), (T(12, 3), "Am", 86), (T(12, 4), "Gb", 100)]                              # mỗi phách mài đi một lớp
for i, (t, c, v) in enumerate(sang):
    put(foley, mai(.44, .75 + .12 * i), t - .02, 1, -.4 + .25 * i); put(foley, mai(.22, .50 + .1 * i), t + TRI, 1, .5 - .25 * i)
    TUNG(t, .62 + .13 * i, 60); SUBB(t, SUB[c], .46, .62 + .11 * i); day(t, .5, CH[c] + [x + 12 for x in CH[c][2:]], v); ca(t, .5, [x + 12 for x in CH[c][1:]], v - 6)
    for m in CH[c][:4]:
        horn.append((t, .5, m, v))
    if i > 1:
        for m in CH[c][1:]:
            tpt.append((t, .5, m, v - 14)); tbn.append((t, .5, m, v - 8))
    put(dong, cong(CH[c][0] + (12 if CH[c][0] < 45 else 0), .35 + .1 * i, 3, 1.2, 70 + i), t)
mel = [(T(12), 72, .5), (T(12, 2), 74, .5), (T(12, 3), 76, .33), (T(12, 3, 3), 79, .17), (T(12, 4), 79, .33), (T(12, 4, 3), 83, .17)]
for t, m, d in mel:
    put(lead, bau([(0, m - 2), (.05, m)], d + .3, .72, "a", vib=1.0, stop=d), t); vlnS.append((t, d, m + 12, 88)); horn.append((t, d, m - 12, 92))
nhip(T(12), ".cc tcc .Cc tCc", .75)
for i in range(6):
    t = T(12, 4) + i * TRI / 2
    TUNG(t, .40 + .08 * i, 72 - 2 * i); put(trong, snare(.18 + .09 * i), t); taiko.append((t, .1, 57 - 2 * i, 84 + 7 * i))
r = swept(1.5, [(0, 300), (1.0, 1600), (1.5, 9800)], [(0, 0), (.9, .16), (1.48, 1), (1.5, 0)], .8)
put(fx, r, T(13) - 1.5, .55)

# ============================================================ TỨ BÌNH · 24,5 – 28,5 ===
TUNG(T(13), 1.3, 55, da=1.2); put(fx, boom(1.1, 125, 41, 2.6), T(13)); put(dong, cong(48, 1.0, 6, 2.0, 80), T(13)); put(dong, chieng(1.0, 5, 81, .6), T(13)); put(trong, crash(.75, 3, .9), T(13)); put(foley, vo(1.0, 90, .05, 17), T(13))
whoosh(T(13, 1, 2), fx, .45, up=.10, down=.62, lo=2600, hi=4200, pan=(-.2, .5))
for t, c, d, v in ((T(13), "C", .98, 118), (T(13, 3), "Am", .48, 106), (T(13, 4), "G", .46, 110)):
    dan(t, c, d, v); ca(t, d, [x + 12 for x in CH[c][1:]], 108); day(t, d, [x + 12 for x in CH[c][1:]], 92); SUBB(t, SUB[c], .40, 1.0); timp.append((t, .5, {"C": 48, "Am": 45, "G": 43}[c], 104))
nhip(T(13), ".cc Tct +cc Tct", 1.0)
SUBB(T(13, 2), 36, .16, .9); SUBB(T(13, 2, 3), 36, .16, .85); SUBB(T(13, 4, 3), 31, .15, .85)
for t in (T(13, 2), T(13, 4)):
    put(trong, snare(.70), t)
mel = [(T(13), 76, .33), (T(13, 1, 3), 79, .17), (T(13, 2), 81, .5), (T(13, 3), 84, .33), (T(13, 3, 3), 81, .17), (T(13, 4), 79, .17), (T(13, 4, 2), 81, .17), (T(13, 4, 3), 83, .16)]
for t, m, d in mel:
    put(lead, bau([(0, m - 2), (.045, m)], d + .35, .92, "a", vib=1.2, stop=d), t); tpt.append((t, d, m - 12, 110)); horn.append((t, d, m - 12, 112)); vlnF.append((t, d, m, 112)); vlnF.append((t, d, m + 12, 100)); koto.append((t, .5, m, 104))
for k in range(12):
    t = T(13) + k * TRI
    put(tre, trung([72, 79, 84, 76, 79, 84, 69, 76, 81, 67, 74, 79][k], .34), t, 1, .5 * (-1) ** k); put(go_, hat(.24, .03), t + TRI / 2, 1, .3)
for i in range(6):
    t = T(13, 4) + i * TRI / 2
    TUNG(t, .36 + .09 * i, 74 - 2 * i); put(trong, snare(.20 + .10 * i), t); taiko.append((t, .1, 57 - 2 * i, 86 + 7 * i))
for t0, d in ((T(13, 3) - 8 * .042, 1), (T(13, 4) - 8 * .042, -1)):  # cá chép: á lên tới đỉnh nhảy, á xuống tới mặt nước
    for i, m in enumerate([64, 67, 69, 72, 74, 76, 79, 81][::d]):
        koto.append((t0 + i * .042, .5, m, 82 + 3 * i)); harp.append((t0 + i * .042, .4, m, 66 + 3 * i))
put(foley, toe(.95, 5), T(13, 2), 1, -.35); put(foley, toe(1.35, 8), T(13, 4), 1, -.10)
r = swept(.9, [(0, 400), (.9, 10500)], [(0, 0), (.5, .16), (.885, 1), (.9, 0)], .8)
put(fx, r, T(14) - .9, .60)

so = [("F", 81), ("G", 83), ("Am", 84), ("C", 88)]                   # bốn con số, bốn bậc thang đi lên
for i, (c, m) in enumerate(so):
    t = T(14, i + 1)
    TUNG(t, 1.35, 55 + 1.5 * i, dur=1.4, da=1.3); put(fx, boom(1.05, 125, float(hz(SUB[c])), 1.9), t); put(trong, crash(.60 + .06 * i, 1.8, .5), t); put(foley, coc(.55, 400 + 40 * i), t); put(trong, snare(.55), t)
    put(dong, cong(m - 24, .85, 4.5, 2.0, 90 + i), t); dan(t, c, .30 if i < 3 else .44, 124); ca(t, .42, [x + 12 for x in CH[c][1:]], 118); SUBB(t, SUB[c], .30, 1.0)
    for mm in (50, 43, 38):
        taiko.append((t, .4, mm, 125))
    timp.append((t, .5, {"F": 41, "G": 43, "Am": 45, "C": 48}[c], 120))
    for q in (0, -12):
        tpt.append((t, .34 if i < 3 else .46, m + q, 116)); vlnF.append((t, .34 if i < 3 else .46, m + q + 12, 116))
    horn.append((t, .4, m - 12, 118)); put(lead, bau([(0, m - 14), (.045, m - 12)], .8, .95, "a", vib=1.0, stop=.36), t); glock.append((t, .8, m + 12, 88)); koto.append((t, .6, m, 112))
    whoosh(t, fx, .50, up=.17, down=.09, lo=500, hi=7200, pan=(.8 - .5 * i, -.4 + .3 * i))
    if i < 3:                                                        # lấy đà sang cánh kế tiếp
        TUNG(t + TRI, .42, 70); TUNG(t + 2 * TRI, .66, 66); CAC(t + TRI, .7, 1, .4); CAC(t + 2 * TRI, .9, 1.06, -.4); SUBB(t + 2 * TRI, SUB[so[i + 1][0]], .15, .9)
        for q, mm in enumerate((0, 2)):
            put(tre, trung(m - 12 - 5 + 2 * q, .4), t + (q + 1) * TRI)
put(dong, chieng(.95, 5.5, 95, .6), T(14)); put(dong, chieng(.95, 6, 96, .6), T(14, 4))
CAC(T(14, 4, 2), .5); CAC(T(14, 4, 3), .7); TUNG(T(14, 4, 3), .5, 66)

# ============================================================ GOM LẠI, GÕ CÂU CUỐI · 28,5 – 30,5 ===
put(fx, boom(.50, 85, 41, 1.6, .3), T(15)); put(dong, cong(52, .55, 4, .8, 100), T(15)); day(T(15), .98, [40, 52, 57, 59, 64], 46); SUBB(T(15), 28, .5, .6)
put(lead, bau([(0, 74), (.10, 71), (.4, 71)], 1.0, .50, "a", vib=1.2, stop=.42), T(15, 1, 2))
for i in range(4):                                                   # bốn cánh khép lại
    t = T(15, 2) + .24 + .05 * (i // 2) + .03 * (i % 2) + .02 * i
    put(foley, coc(.34 + .05 * i, 330 + 45 * i), t, 1, (-.6, .6, -.25, .25)[i]); put(foley, cop(.30), t)
d = .5
put(fx, swept(d, [(0, 500), (d, 5200)], [(0, 0), (d * .6, .2), (d * .97, 1), (d, 0)], 1.1), T(15, 3) - d, .36)
put(foley, phim(1.0, 1.0), T(15, 3)); put(foley, chuong(81, .22, 1.2), T(15, 3)); SUBB(T(15, 3), 33, .12, .40)
for i, (t, m, c) in enumerate(((T(15, 3, 2), 76, None), (T(15, 3, 3), 67, None), (T(15, 4), 69, None), (T(15, 4, 2), 74, [(0, 74), (.07, 71), (.12, 71), (.17, 77), (.2, 77)]))):       # Đến lượt bạn gõ.
    put(tre, trung(m, .72), t); marimba.append((t, .3, m - 12, 70)); celesta.append((t, .6, m + 12, 50))
    for j in range(4 if i < 3 else 3):
        put(foley, phim((.62, .26, .30, .24)[j], rng.uniform(.9, 1.15)), t + j * .030, 1, rng.uniform(-.2, .2))
    if c:
        put(lead, bau(c, .5, .70, "ô", vib=0, stop=.20), t)
hut(T(16), .28, .75, m=45)

# ============================================================ NGÔI SAO TRẢ LỜI · 30,5 – 33 ===
H = T(16)
TUNG(H, 1.45, 52, dur=2.2, da=1.3); put(fx, boom(1.3, 130, 38, 3.2), H); put(dong, cong(45, 1.35, 7, 2.3, 110), H); put(dong, cong(52, .6, 6, 1.5, 111), H); put(dong, chieng(1.15, 6.5, 112, .6), H); put(trong, crash(1.0, 2.6, .55), H)
SUBB(H, 33, 2.2, 1.0)
dan(H, "A", .38, 124); ca(H, .40, [57, 64, 69, 73, 76], 118); day(H, .40, [57, 64, 69, 73, 76, 81], 104)
for mm in (50, 43, 38):
    taiko.append((H, .6, mm, 127))
for i, m in enumerate((45, 52, 57, 61, 64, 69, 73, 76, 81, 85, 88, 93)):
    harp.append((H + .03 * i, 1.6, m, 104 - 3 * i)); koto.append((H + .03 * i, 1.2, m, 100 - 3 * i))
put(lead, bau([(0, 71), (.06, 73), (.4, 73)], 1.0, .95, "a", vib=1.3, stop=.46), H)
whoosh(T(16, 2), fx, .42, up=.30, down=.12, lo=300, hi=6200, pan=(-.7, .5))
nhip(T(16), "... ..T", .6)
t = T(16, 2)                                                         # ASTRA
TUNG(t, 1.45, 56, dur=1.8, da=1.4); CAC(t, 1.0); put(trong, snare(.55), t); put(fx, boom(1.0, 120, 41, 2.4), t); put(dong, cong(57, .85, 6, 1.8, 113), t); put(trong, crash(.60, 3.0, 1.1), t); put(foley, vo(.6, 60, .2, 23), t)
dan(t, "A", 1.15, 116); ca(t, 1.35, [57, 64, 69, 73, 76, 81], 112); day(t, 1.45, [45, 57, 64, 69, 73, 76, 81, 88], 98); timp.append((t, .8, 45, 116))
tpt.append((t, 1.1, 76, 112)); horn.append((t, 1.2, 64, 114)); vlnS.append((t, 1.4, 88, 96))
put(lead, bau([(0, 74), (.07, 76), (.42, 76), (.56, 81), (1.0, 81)], 2.2, .92, "a", vib=1.7, stop=1.55), t)
for i, m in enumerate((88, 85, 81, 76, 73, 69)):
    celesta.append((T(16, 3) + i * TRI / 2, 1.0, m, 66 - 5 * i)); put(tre, trung(m - 12, .30 - .03 * i), T(16, 3) + i * TRI / 2, 1, .5 * (-1) ** i)
TUNG(T(16, 3), .42, 60); TUNG(T(16, 4), .30, 60); put(dong, chuong(81, .30, 2.4), T(16, 4)); put(dong, chuong(88, .16, 2.0), T(16, 4) + .02)
for q in (T(16, 3), T(16, 3) + 1.0):
    put(foley, phim(.30, 1.1), q)

# ================================================================= HOÀ ÂM ====
print("soundfont…")
with ThreadPoolExecutor(4) as ex:
    S = dict(zip(parts, ex.map(lambda k: sampled(k, *parts[k]), parts)))

ne = np.ones(L)                                                      # né cú gõ
for t, v in NHAN:
    i, m = int(t * SR), int(.40 * SR)
    e = 1 - .60 * min(1, v) * np.exp(-np.arange(m) / SR / .10)
    ne[i:i + m] = np.minimum(ne[i:i + m], e[:len(ne[i:i + m])])
p = int(.004 * SR)
ne = np.convolve(np.roll(ne, -p), np.ones(p) / p, "same")[:, None]

cao = lambda x, f: filt(x, "highpass", f)
day_ = peak(cao(S["vlnF"] * .75 + S["vlaF"] * .75 + S["celF"] * .8, 95), 3400, .8, 1.8) + S["basF"] * .7
keo = cao(S["vlnS"] * .75 + S["vlaS"] * .85 + S["celS"] * .8 + S["trem"] * .5, 80) + S["basS"] * .75
ken = peak(cao(S["horn"] * .85 + S["tbn"] * .7 + S["tpt"] * .42, 85) + S["tuba"] * .55, 2600, .8, 2.0)

stems = {  # tên: (tín hiệu, mức, gửi phòng nhỏ, gửi nhà hát, gửi không gian lớn, có né cú gõ)
    "trong": (trong, .92, .14, .08, .02, False),
    "go": (go_, 1.05, .20, .10, 0, False),
    "taiko": (S["taiko"] * .95 + S["timp"] * .8, .85, .08, .26, .04, False),
    "dong": (cao(dong, 80), .50, 0, .18, .10, False),
    "bass": (bass, .50, 0, 0, 0, True),
    "lead": (lead, .90, .06, .26, .10, False),
    "tre": (tre, .90, .20, .18, .03, False),
    "gay": (cao(S["koto"] * 1.25 + S["harp"] * .9 + S["marimba"] * .9 + S["piano"], 110), .95, .12, .20, .04, False),
    "chuong": (cao(S["celesta"] * .9 + S["glock"] * .42, 320), .85, .04, .30, .20, False),
    "day": (day_, .74, .08, .26, .03, True),
    "keo": (keo, .95, 0, .28, .08, True),
    "ken": (ken, .74, .05, .28, .05, True),
    "ca": (cao(S["choir"] * 1.15, 130), .95, 0, .30, .12, True),
    "fx": (cao(fx, 45), .54, 0, .16, .10, False),
    "foley": (foley, .80, .16, .08, .01, False),
}
room, hall, vast, mix, keep = buf(), buf(), buf(), buf(), {}
for k, (x, g, r1, r2, r3, dk) in stems.items():
    x = x * g * (ne if dk else 1)
    keep[k] = x[:int(G.DUR * SR)]
    mix += x; room += x * r1; hall += x * r2; vast += x * r3
if "--bang" in sys.argv:                                              # mức từng nhóm theo đoạn, để cân hoà âm
    moc = [.5, 2.5, 4.5, 6.5, 8.5, 10.5, 12.5, 16.5, 17.5, 20.5, 22.5, 24.5, 26.5, 28.5, 29.5, 30.5, 33]
    print("%-8s" % "", " ".join("%5.1f" % a for a in moc[:-1]))
    for k, x in keep.items():
        y = peak(cao(x, 90), 2500, .5, 4)
        print("%-8s" % k, " ".join("%5.0f" % (20 * np.log10(np.sqrt((y[int(a * SR):int(b * SR)] ** 2).mean()) + 1e-6)) for a, b in zip(moc, moc[1:])))
print("vang…")
with ThreadPoolExecutor(3) as ex:
    a, b, c = ex.map(lambda q: rev(*q), ((room, ROOM), (cao(hall, 160), HALL), (cao(vast, 220), VAST)))
wet = cao(a + b * 1.15 + c * 1.2, 110)

# các khoảng lặng có chủ đích: trước cú gõ vào ô trống, trước cú gõ cuối
t = np.arange(L) / SR
im = np.ones(L)
for a, b, lv in ((T(4) + 8 * TRI + .30, T(5) - .001, .05), (T(16) - .30, T(16) - .001, .10)):
    im *= np.where((t >= a) & (t < b), lv + (1 - lv) * np.exp(-(t - a) / .05), 1)
mix += wet * im[:, None]

# mi mắt khép: tiếng bị bịt dần rồi bật mở đúng phách ba
i0, i1 = int((T(9, 3) - .30) * SR), int(T(9, 3) * SR)
q = np.linspace(0, 1, i1 - i0)
fc = 17000 * (160 / 17000) ** np.clip(q / .72, 0, 1) ** .8
for c in (0, 1):
    mix[i0:i1, c] = svf(mix[i0:i1, c].copy(), fc, .75, 0) * (1 - .55 * smooth((q - .55) / .3))

# ================================================================== MASTER ====
mix = filt(mix[:int(G.DUR * SR)], "highpass", 30, 2)
board = Pedalboard([LowShelfFilter(75, -2.5, .7), PeakFilter(260, -2.0, .9), PeakFilter(3200, 3.2, .6), HighShelfFilter(7000, 4.5, .7)])
mix = board(mix.T.astype(np.float32), SR).T.astype(float)
ben = cao((mix[:, 0] - mix[:, 1]) / 2, 220)                              # mở rộng hai bên, giữ tiếng trầm ở giữa
mix += np.stack([ben, -ben], 1) * .45

# kéo fader theo đoạn: (từ, đến, LUFS đầu, LUFS cuối); None = giữ mức của đoạn kế sau
ride = [
    (0, T(1), None, None), (T(1), T(2), -12.0, -12.5), (T(2), T(3), -12.0, -10.4), (T(3), T(4), -12.6, -13.0),
    (T(4), T(4, 4), -20.0, -20.0), (T(4, 4), T(5), None, None), (T(5), T(6), -9.3, -9.3), (T(6), T(7), -8.9, -8.9),
    (T(7), T(8, 4), -13.6, -12.0), (T(8, 4), T(9), -11.5, -11.5), (T(9), T(9, 2, 2), -13.0, -10.6), (T(9, 2, 2), T(9, 3), None, None),
    (T(9, 3), T(10, 3), -9.8, -10.0), (T(10, 3), T(11), -11.0, -14.5), (T(11), T(12), -18.5, -18.0), (T(12), T(13), -14.5, -9.8),
    (T(13), T(14), -9.4, -9.4), (T(14), T(15), -8.6, -8.6), (T(15), T(15, 3), -16.5, -18.0), (T(15, 3), T(16) - .30, -19.0, -19.0), (T(16) - .30, T(16), None, None),
    (T(16), T(16, 3), -8.7, -8.7), (T(16, 3), G.DUR, -13.5, -17.0),
]
tm = np.arange(len(mix)) / SR
gain = np.zeros(len(mix))
gan = []
for a, b, l0, l1 in ride:
    if l0 is None:
        gan.append(None); continue
    w = min(.8, (b - a) / 2) if b - a > .9 else b - a
    gan.append((l0 - loud(mix, a, a + w), l1 - loud(mix, b - w, b)))
for i, (a, b, l0, _) in enumerate(ride):
    ga, gb = gan[i] or (gan[i + 1][0],) * 2 if i + 1 < len(gan) and (gan[i] or gan[i + 1]) else gan[i]
    gain[(tm >= a) & (tm < b)] = np.interp(tm[(tm >= a) & (tm < b)], [a, b], [ga, gb])
print("fader dB:", " ".join("%.1f:%+.1f/%+.1f" % (r[0], *(g or (0, 0))) for r, g in zip(ride, gan)))
k = int(.012 * SR)
w = np.hanning(2 * k + 1)
gain = np.roll(np.convolve(np.pad(gain, (k, k), "edge"), w / w.sum(), "valid"), -k)            # đổi mức xong ngay trước cú gõ
mix *= (10 ** (gain / 20))[:, None]

# hụt một nhịp thở ngay trước mỗi cú lớn để cú gõ bật ra
hut_hoi = np.ones(len(mix))
for t0, v in [(T(1, 3), .5), (T(2), .6), (T(2, 3), .3), (T(3), .6), (T(5, 2), .62), (T(5, 2, 3), .55), (T(5, 3), .6), (T(5, 3, 3), .55), (T(5, 4), .4), (T(6), .65), (T(6, 2), .6), (T(6, 3), .65), (T(7), .72),
              (T(7, 3), .4), (T(8, 4), .5), (T(9), .6), (T(10), .45), (T(10, 2), .4), (T(10, 3), .45), (T(11), .5), (T(12), .5), (T(12, 2), .4), (T(12, 3), .5), (T(12, 4), .4), (T(13), .72), (T(13, 3), .45), (T(13, 4), .4),
              (T(14), .72), (T(14, 2), .6), (T(14, 3), .6), (T(14, 4), .6), (T(16, 2), .68)]:
    i0, i1 = int((t0 - .095) * SR), int((t0 - .002) * SR)
    hut_hoi[i0:i1] = np.minimum(hut_hoi[i0:i1], 1 - v * smooth(np.linspace(0, 1.35, i1 - i0)))
mix *= hut_hoi[:, None]
raw, meter, g_out = mix.copy(), pyloudnorm.Meter(SR), 1.0
DINH = 10 ** (-1.7 / 20)                                             # đỉnh thật, chừa chỗ cho sai số khi nén AAC


def ep(g, k=4):
    """Bão hoà nhẹ rồi chặn đỉnh ở tần số lấy mẫu gấp k lần, để bắt cả đỉnh nằm giữa hai mẫu."""
    y = raw * g
    y = np.where(np.abs(y) > .8, np.sign(y) * (.8 + .45 * np.tanh((np.abs(y) - .8) / .45)), y)
    if k > 1:
        y = sg.resample_poly(y, k, 1, axis=0)
    y = limit(y, DINH, int(.0035 * SR * k), 1 / (.07 * SR * k))
    return sg.resample_poly(y, 1, k, axis=0) if k > 1 else y


for _ in range(6):
    mix = ep(g_out, 1)
    g_out *= 10 ** ((-13.9 - meter.integrated_loudness(mix)) / 20)
mix = ep(g_out)
mix[-int(.35 * SR):] *= np.linspace(1, 0, int(.35 * SR))[:, None] ** 1.5
mix[:int(.004 * SR)] *= np.linspace(0, 1, int(.004 * SR))[:, None]
tp = np.abs(sg.resample_poly(mix, 4, 1, axis=0)).max()
mix *= min(1.0, DINH / tp)
print("LUFS %.2f  true peak %.2f dBTP" % (meter.integrated_loudness(mix), 20 * np.log10(np.abs(sg.resample_poly(mix, 4, 1, axis=0)).max())))
sf.write(os.path.join(OUT, "go.wav"), mix, SR, subtype="PCM_24")

hop, env = SR // G.FPS, {}                                           # đường bao theo khung hình, 0..1
for k, x in [*keep.items(), ("mix", mix)]:
    p = np.sqrt((x[:hop * G.N].reshape(G.N, hop, 2) ** 2).mean((1, 2)))
    env[k] = p / (np.percentile(p[p > 0], 99.5) + 1e-9) if (p > 0).any() else p
np.savez(os.path.join(OUT, "go_env.npz"), **env)
