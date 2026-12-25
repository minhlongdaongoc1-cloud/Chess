"""Bản nhạc của phim: sáng tác + tổng hợp hoàn toàn bằng code.

Đàn bầu, trống, bass, riser, hạt âm: tự tổng hợp bằng numpy.
Dàn dây / kèn / hợp xướng / piano / koto: soundfont MuseScore General (giấy phép MIT).

    python score.py OUT_DIR   ->  score.wav, stems/*.npy (đường bao theo frame trong env.npz)
"""
import os
import sys
from concurrent.futures import ThreadPoolExecutor

from pedalboard import HighShelfFilter, LowShelfFilter, PeakFilter, Pedalboard

import grid as G
from grid import T
from nhaccu import *

OUT = sys.argv[1] if len(sys.argv) > 1 else "out"
os.makedirs(OUT, exist_ok=True)

# ================================================================ PHỐI KHÍ ===
E8, S16 = 0.2, 0.1
CH = {  # hợp âm: thế bấm từ trầm lên cao
    "Dm": [50, 57, 62, 65, 69], "F": [53, 60, 65, 69, 72], "C/E": [52, 55, 60, 64, 67], "Gs": [55, 60, 62, 67, 72],
    "Bb": [46, 53, 58, 62, 65], "C": [48, 55, 60, 64, 67], "As": [45, 52, 57, 62, 67], "Gm": [43, 50, 58, 62, 67],
    "A": [45, 52, 57, 61, 67], "D": [50, 57, 62, 66, 69],
}
parts = {}


def part(name, bank, prog):
    return parts.setdefault(name, (bank, prog, []))[2]


koto, pizzV, pizzC = part("koto", 0, 107), part("pizzV", 20, 45), part("pizzC", 40, 45)
harp, piano, celesta = part("harp", 0, 46), part("piano", 0, 0), part("celesta", 0, 8)
glock, kalimba = part("glock", 0, 9), part("kalimba", 0, 108)
vlnF, vlaF, celF, basF = part("vlnF", 20, 48), part("vlaF", 30, 48), part("celF", 40, 48), part("basF", 50, 48)
vlnS, vlaS, celS, basS = part("vlnS", 20, 49), part("vlaS", 30, 49), part("celS", 40, 49), part("basS", 50, 49)
trem, choir = part("trem", 20, 44), part("choir", 0, 52)
horn, tbn, tuba, tpt = part("horn", 0, 60), part("tbn", 0, 57), part("tuba", 0, 58), part("tpt", 0, 56)
timp, taiko, okit = part("timp", 0, 47), part("taiko", 0, 116), part("okit", 128, 48)

drums, bass, lead, fx, synth, foley = buf(), buf(), buf(), buf(), buf(), buf()
KICKS = []


def K(t, v=1.0, **k):
    KICKS.append((t, v))
    put(drums, kick(v, **k), t)


# ---- A · ô 1–2: đàn bầu độc tấu, viên bi gõ nhịp ----------------------------
for i, (t, syl, tone, cont, vow) in enumerate(G.OPEN):
    nxt = G.OPEN[i + 1][0] if i + 1 < len(G.OPEN) else T(3, 1)
    gap = nxt - t
    if syl == ".":
        put(lead, bau(cont, 0.9, 0.50, vib=0, t60=1.6), t)
        put(foley, tok(0.34, 300), t)
        put(bass, sub808([(0, 38)], 0.5, 0.34, 1.2, 0.16), t)
    else:
        short = tone == "nặng" or syl[-1] in "tcp"
        put(lead, bau(cont, 1.5 if not short else 0.6, 0.92, vow, stop=0.19 if short else gap + 0.12, vib=1.3), t)
        put(foley, tok(0.42, 420 + 25 * i), t)
        put(bass, sub808([(0, 38)], 0.4, 0.22, 1.2, 0.12), t)
for t, d, m, v in [(T(2, 1), 1.65, 50, 44), (T(2, 1), 1.65, 57, 40), (T(2, 3), 0.85, 62, 42)]:
    celS.append((t, d, m, v))
whoosh(T(3, 1), fx, 0.32, up=0.45, lo=250, hi=3800)

# ---- B · ô 3–4: năm dây, chấm nảy --------------------------------------------
for i, m in enumerate(G.STRING_MIDI):
    koto.append((T(3, 1) + 0.011 * (4 - i), 0.9, m, 112))
    pizzV.append((T(3, 1) + 0.011 * (4 - i), 0.3, m + 12, 100))
put(lead, bau([(0, 74), (0.5, 74)], 1.6, 0.55, "a", vib=0.6, stop=0.5), T(3, 1))
for t, s in G.STAVE[1:]:
    m = G.STRING_MIDI[s - 1]
    koto.append((t, 0.35, m, 108))
    pizzV.append((t, 0.2, m + 12, 92))
    kalimba.append((t, 0.3, m + 12, 60))
    put(foley, tok(0.20, 380 + 70 * s), t, pan=-0.2 + 0.1 * s)
ost = [[50, 57, 62, 57, 65, 57, 62, 57] * 2, [46, 53, 58, 53, 62, 53, 58, 53] + [48, 55, 60, 55, 64, 55, 60, 55]]
for b, row in enumerate(ost):
    for i, m in enumerate(row):
        pizzC.append((T(3 + b, 1) + i * S16, 0.12, m, 56 + 22 * (b * 16 + i) / 32 + (12 if i % 4 == 0 else 0)))
for t, m, d in [(T(3, 1), 38, .5), (T(3, 2, 3), 38, .3), (T(3, 3, 3), 33, .3), (T(3, 4, 3), 36, .2), (T(4, 1), 34, .5),
                (T(4, 2, 3), 34, .3), (T(4, 3), 36, .35), (T(4, 4), 36, .3)]:
    put(bass, sub808([(0, m)], d + 0.12, 0.62, 1.8, 0.3), t)
for t, v in [(T(3, 1), .95), (T(3, 2, 3), .6), (T(3, 3, 3), .5), (T(4, 1), .85), (T(4, 2, 3), .65), (T(4, 3, 3), .55)]:
    K(t, v, click=0.6)
for t in (T(3, 3), T(4, 3)):
    put(drums, snap(0.75), t)
    put(drums, snare(0.32), t)
for i in range(32):
    put(drums, hat(0.13 + 0.10 * i / 32 + (0.10 if i % 4 == 2 else 0), 0.022), T(3, 1) + i * S16, pan=0.25 * (-1) ** i)
for i in range(4):
    taiko.append((T(4, 4) + i * S16, 0.2, 52 - 3 * i, 78 + 14 * i))
for m in (50, 57, 65):
    vlaS.append((T(3, 1), 1.6, m, 38))
for m in (46, 53, 62):
    vlaS.append((T(4, 1), 0.8, m, 46))
for m in (48, 55, 64):
    vlaS.append((T(4, 3), 0.8, m, 56))
r = swept(0.9, [(0, 700), (0.9, 9500)], [(0, 0), (0.5, 0.12), (0.86, 0.6), (0.9, 0)], 0.8)
put(fx, r, T(5, 1) - 0.9, 0.45)


# ---- C · ô 5–6: sáu thanh ----------------------------------------------------
def stab(t, chord, d, v, low=None, bright=5200, top=True, saw=0.5):
    c = CH[chord]
    for m in c:
        horn.append((t, d, m, v))
        vlaF.append((t, d, m, v + 6))
        celF.append((t, d, m - 12 if m > 52 else m, v + 4))
        vlnF.append((t, d, m + 12, v + 4))
    for m in c[:3]:
        tbn.append((t, d, m, v + 4))
    if top:
        for m in c[2:]:
            tpt.append((t, d, m, v - 8))
    b = low if low is not None else c[0]
    basF.append((t, d, b - 12 if b > 45 else b, v + 6))
    tuba.append((t, d, b - 12 if b > 45 else b, v))
    s = lp_env(saws([m for m in c] + [c[-1] + 12], d + 0.25, seed=int(t * 100)), [(0, bright), (d * 0.5, bright * 0.35), (d + 0.25, 300)])
    e = np.exp(-np.maximum(0, tt(d + 0.25) - d * 0.8) / 0.05)
    put(synth, fades(s[: len(e)] * e[:, None], 0.002, 0.02), t, saw)


plan = [("Dm", 26), ("F", 29), ("C/E", 28), ("Gs", 31), ("Bb", 22), ("C", 24)]
for i, ((t, name, cont), (ch, b)) in enumerate(zip(G.TONES, plan)):
    stab(t, ch, 0.24 if name != "hỏi" else 0.13, 104 if name != "hỏi" else 82, saw=0.55 if name != "nặng" else 0.75)
    put(lead, bau(cont, 1.0, 1.05, "a", vib=0.9, stop=0.17 if name == "nặng" else 0.37), t)
    put(bass, sub808([(0, b + 12), (0.3, b + 12)], 0.42, 0.85, 2.4, 0.4), t)
    for m, v in ((50, 100), (45, 88)):
        taiko.append((t, 0.3, m, v if name != "nặng" else 124))
t_ngang, t_sac, t_huyen, t_hoi, t_nang, t_nga = [x[0] for x in G.TONES]
put(fx, shing(0.55), t_sac - 0.03)
whoosh(t_sac, fx, 0.42, up=0.16, down=0.12, lo=900, hi=9000, pan=(-0.9, 0.9))
g = tt(0.42)
put(fx, fades(np.sin(2 * np.pi * np.cumsum(np.interp(g, [0, .4], [880, 180])) / SR) * np.exp(-g / 0.2), .01, .05), t_huyen, 0.10)
whoosh(t_huyen, fx, 0.34, up=0.14, down=0.3, lo=300, hi=2600, pan=(0.7, -0.4))
for i, m in enumerate((67, 65, 62, 66, 69)):
    pizzV.append((t_hoi + 0.0 + i * 0.045, 0.1, m + 12, 84 + 6 * i))
put(fx, boom(0.8, 120, 34, 1.4), t_nang)
for i in range(8):
    taiko.append((t_nga + i * 0.05, 0.1, 62 - 3 * i, 118 - 5 * i))
    put(drums, tok(0.30 - 0.02 * i, 900 - 85 * i), t_nga + i * 0.05, pan=0.8 - 0.2 * i)
for t, v in [(T(5, 1), 1), (T(5, 2, 3), .7), (T(5, 4, 2), .7), (T(6, 1), 1), (T(6, 1, 4), .6), (T(6, 2, 3), .75)]:
    K(t, v)
for t, v in [(T(5, 3), 0.95), (T(6, 3), 0.9)]:
    put(drums, snare(v), t)
put(drums, crash(0.50), T(5, 1))
put(drums, crash(0.30, 1.6, 0.4), T(6, 1))
for i in range(24):
    t = T(5, 1) + i * S16
    put(drums, hat(0.30 if i % 2 == 0 else 0.17, 0.028), t, pan=0.3)
for i in range(6):
    put(drums, hat(0.14 + 0.03 * i, 0.016), T(5, 4, 3) + i * S16 / 3 * 1.0, pan=-0.3)
# rút về màn hình code: băng tua chậm lại + gõ phím
x = lp_env(saws([50, 57, 62, 65], 0.9, seed=9), [(0, 3800), (0.8, 120), (0.9, 90)])
put(synth, fades(x * np.exp(-tt(0.9) / 0.4)[:, None], 0.01, 0.1), T(6, 3), 0.42)
whoosh(T(6, 3, 3), fx, 0.40, up=0.3, down=0.34, lo=240, hi=4200, pan=(0.2, -0.2))
for i in range(26):
    put(foley, key(0.26 + 0.14 * rng.random()), T(6, 3) + 0.05 + i * 0.0285 + 0.006 * rng.random(), pan=rng.uniform(-0.5, 0.5))

# ---- D · ô 7–8: chạy 5 nốt, khựng, sửa, chạy đủ 6 ----------------------------
for i in range(7):
    put(bass, sub808([(0, 38 if i % 4 != 3 else 41)], 0.17, 0.50, 1.6, 0.12), T(7, 1) + i * E8)
for i in range(13):
    put(drums, hat(0.16 if i % 2 == 0 else 0.09, 0.014), T(7, 1) + i * S16, pan=-0.2)
for t in (T(7, 1), T(7, 1, 3), T(7, 2), T(7, 2, 3)):
    put(foley, tok(0.26, 1180, 0.4), t, pan=-0.35)
    kalimba.append((t, 0.2, 74, 76))
K(T(7, 1), 0.8)
K(T(7, 2, 3), 0.55)
K(T(7, 3), 0.7)
for i, t in enumerate(G.RUN1):
    m = G.SIX[i]
    koto.append((t, 0.25, m, 96 + 5 * i))
    pizzV.append((t, 0.15, m + 12, 90 + 6 * i))
    put(lead, bau([(0, m + 12)], 0.4, 0.35, vib=0, stop=0.09), t)
# khựng: hai nốt cách nửa cung nghiến vào nhau rồi tắt phụt
e = tt(0.20)
bz = np.sign(np.sin(2 * np.pi * 73.4 * e)) + np.sign(np.sin(2 * np.pi * 77.8 * e)) + 0.7 * np.sign(np.sin(2 * np.pi * 311 * e))
bz = np.round(bz * 5) / 5
put(fx, fades(filt(bz, "lowpass", 3600), 0.001, 0.008), G.T_STOP, 0.21)
put(drums, snare(0.35), G.T_STOP)
tin = tt(0.55)
put(fx, fades(np.sin(2 * np.pi * 3520 * tin), 0.05, 0.3), G.T_STOP + 0.16, 0.010)
# sửa: nét quất bay số 5, số 6 rơi vào chỗ
whoosh(G.T_KNOCK, fx, 0.5, up=0.13, down=0.1, lo=700, hi=7600, pan=(-0.8, 0.8))
put(foley, tok(0.85, 250, 1.4), G.T_KNOCK)
K(G.T_KNOCK, 0.85)
put(drums, snap(0.6), G.T_KNOCK)
for m in (62, 69):
    piano.append((G.T_SIX, 0.8, m, 86))
put(foley, tok(0.75, 520, 0.8), G.T_SIX)
put(foley, key(0.8), G.T_SIX)
K(G.T_SIX, 0.6)
put(lead, bau([(0, 57), (0.22, 69)], 0.9, 0.60, vib=1), G.T_FLAT)
for i, t in enumerate(G.RUN2):
    m, v = G.SIX[i], 92 + 6 * i
    koto.append((t, 0.35, m, v))
    pizzV.append((t, 0.15, m + 12, v))
    celesta.append((t, 0.4, m + 12, v - 14))
    vlaF.append((t, 0.1, m, 70 + 9 * i))
    put(drums, hat(0.14 + 0.04 * i, 0.02), t)
tR = G.RUN2[-1]
for m in (50, 57, 62, 69, 74, 81):
    harp.append((tR, 1.0, m, 92))
for m in (86, 93):
    glock.append((tR, 1.0, m, 86))
put(lead, bau([(0, 74), (0.3, 74)], 1.2, 0.75, "a", vib=1, stop=0.42), tR)
K(tR, 0.9)
put(drums, snare(0.45), tR)
r = swept(0.4, [(0, 500), (0.4, 7800)], [(0, 0), (0.2, 0.1), (0.385, 0.9), (0.4, 0)], 0.9)
put(fx, r, T(9, 1) - 0.4, 0.55)

# ---- E · ô 9–10: 1 -> 1.000.000 (đúng một triệu hạt âm) -----------------------
put(fx, boom(1.0, 88, 29.1, 3.2, 0.8), T(9, 1))
bed = [(T(9, 1), 46), (T(9, 1), 53)]
for t, m in bed:
    for p, v in ((celS, 58), (vlaS, 50)):
        p.append((t, T(10, 3) - t, m, v))
    basS.append((t, T(10, 3) - t, m - 12, 58))
for n, (t, m) in enumerate(zip(G.TOKENS, G.TOKEN_MIDI)):
    end = T(10, 3) if n < 6 else T(11, 1)
    v = 62 + 8 * n
    for p, k in ((piano, 0), (celesta, 12), (harp, 0)):
        p.append((t, 1.2, m + k, v + 10))
    glock.append((t, 1.0, m + 12, 56 + 7 * n))
    choir.append((t, end - t + 0.2, m, 54 + 7 * n))
    vlnS.append((t, end - t + 0.2, m, 50 + 7 * n))
    put(foley, tok(0.30 + 0.03 * n, 300 + 60 * n), t)
    put(bass, sub808([(0, 34 if n < 6 else 36)], 0.4, 0.42 + 0.05 * n, 1.6, 0.22), t)
    taiko.append((t, 0.3, 45, 60 + 9 * n))
for m in (48, 55, 60, 64, 67, 72, 76):
    choir.append((T(10, 3), 0.95, m, 100))
    vlnS.append((T(10, 3), 0.95, m + (12 if m > 60 else 0), 92))
    vlaS.append((T(10, 3), 0.95, m, 88))
for m in (36, 48):
    basS.append((T(10, 3), 0.95, m, 92))
    celS.append((T(10, 3), 0.95, m, 92))
put(drums, crash(0.30, 2.4, 0.9), T(10, 3))
K(T(10, 3), 0.85)


def grains():
    """Bậc n có đúng 10^n hạt; bậc cuối là 1.000.000 hạt trong 0.8 giây."""
    out = buf()
    pool = np.array([82, 84, 86, 89, 91, 93, 94, 96, 98, 101, 103, 105, 108, 110])
    for n, t in enumerate(G.TOKENS):
        count, span = 10 ** n, 0.36 if n < 6 else 0.8
        r = np.random.default_rng(1000 + n)
        idx = (t + span * r.beta(1.0, 1.7, count)) * SR
        note, side = r.integers(0, len(pool), count), r.random(count)
        for j, m in enumerate(pool):
            sel = note == j
            imp = np.zeros((L, 2))
            ii = idx[sel].astype(int)
            np.add.at(imp, (ii, 0), np.sqrt(1 - side[sel]) * r.choice([-1, 1], sel.sum()))
            np.add.at(imp, (ii, 1), np.sqrt(side[sel]) * r.choice([-1, 1], sel.sum()))
            g = tt(0.055)
            gr = np.sin(2 * np.pi * hz(m) * g) * np.exp(-g / 0.013) * np.minimum(1, g / 0.001)
            a, b = int(t * SR) - 10, int((t + span + 0.1) * SR)
            seg = sg.oaconvolve(imp[a:b], gr[:, None], axes=0)
            out[a:a + len(seg)] += seg[: L - a] * (0.10 * 1.32 ** n / np.sqrt(count) * 3.2)
    return out


fx += grains() * 0.42
# tiếng đĩa than khi đĩa hiện hình
for _ in range(220):
    t = rng.uniform(T(10, 3), T(12, 3))
    put(foley, fades(filt(rng.standard_normal(200), "band", [1500, 8000]) * np.exp(-np.arange(200) / 18), .0002, .001),
        t, rng.uniform(0.02, 0.16), rng.uniform(-0.8, 0.8))

# ---- F · ô 11–12: low -> max ---------------------------------------------------
t11, tH = T(11, 1), G.T_HUSH
for i in range(8):
    put(bass, sub808([(0, 33)], 0.17, 0.42 + 0.035 * i, 1.8, 0.12), t11 + i * E8)
for i in range(12):
    put(bass, sub808([(0, 33)], 0.095, 0.66 + 0.02 * i, 2.2, 0.09), T(12, 1) + i * S16)
pat = [57, 64, 69, 62, 67, 64, 69, 64]
for i in range(28):
    t, m = t11 + i * S16, pat[i % 8]
    lv = i / 28
    pizzC.append((t, 0.1, m, 66 + 30 * lv))
    if i >= 4:
        celF.append((t, 0.09, m, 58 + 50 * lv))
    if i >= 8:
        vlaF.append((t, 0.09, m + (12 if i % 4 == 2 else 0), 62 + 52 * lv))
    if i >= 12:
        vlnF.append((t, 0.09, m + 12, 66 + 54 * lv))
    put(drums, hat(0.08 + 0.26 * lv ** 1.5, 0.018 + 0.02 * lv), t, pan=0.25 * (-1) ** i)
for n, (t, _) in enumerate(G.EFFORT):
    v = 52 + 17 * n
    for m in [45, 52, 57][: 1 + n] + [62, 67, 69][: max(0, n - 1)]:
        piano.append((t, 0.5, m, v))
    for m in (45, 40, 33)[: 1 + n]:
        taiko.append((t, 0.3, m + 5, v + 6))
    K(t, 0.35 + 0.15 * n, click=0.4 + 0.15 * n)
    put(foley, tok(0.2 + 0.06 * n, 260), t)
for m, v in ((57, 70), (64, 72), (69, 76)):
    horn.append((T(11, 4), tH - T(11, 4), m, v + 30))
for m in (45, 57, 61, 64, 67, 70):
    choir.append((T(12, 1), tH - T(12, 1), m + 12, 108))
    tbn.append((T(12, 1), tH - T(12, 1), m, 104)) if m < 65 else None
    trem.append((T(11, 3), tH - T(11, 3), m + 12, 96))
for i in range(8):
    put(drums, snare(0.10 + 0.05 * i), t11 + i * E8 + (0 if i % 2 == 0 else 0))
for i in range(4):
    put(drums, snare(0.45 + 0.05 * i), T(12, 1) + i * S16)
for i in range(16):
    put(drums, snare(0.40 + 0.03 * i), T(12, 2) + i * S16 / 2)
dR = tH - t11
r = swept(dR, [(0, 260), (dR * 0.6, 1800), (dR, 11500)], [(0, 0.02), (dR * 0.5, 0.18), (dR * 0.985, 1), (dR, 0)], 0.75)
put(fx, r, t11, 0.75)
n = int(dR * SR)
g = np.arange(n) / SR / dR
gl = np.zeros((n, 2))
for v, d in enumerate(np.linspace(-0.22, 0.22, 7)):
    for base in (45, 52, 57):
        ph = 2 * np.pi * np.cumsum(hz(base + d + 24 * g ** 1.7)) / SR
        s = sg.sawtooth(ph + v)
        gl += np.stack([s * (1 - v / 9), s * (0.4 + v / 9)], 1)
gl = lp_env(gl / 9, [(0, 300), (dR * 0.6, 1500), (dR, 9000)], 1.2) * (g ** 2.2)[:, None]
put(synth, fades(gl, 0.01, 0.004), t11, 0.75)

# ---- G · ô 13–16 ----------------------------------------------------------------
lines = {"O": ("Dm", 26), "P": ("F", 26), "U": ("Gm", 31), "S": ("As", 33), "5": ("As", 33), "6": ("Bb", 34)}
for t, ch, m in G.DROP:
    if ch == ".":
        put(foley, tok(0.95, 330, 0.9), t)
        put(lead, bau([(0, 62)], 0.8, 0.42, vib=0, stop=0.2), t)
        continue
    name, b = lines[ch]
    long = ch == "6"
    d = 0.30 if not long else 0.8
    stab(t, name, d, 122, bright=8800, saw=0.95)
    for mm in CH[name]:
        choir.append((t, d + 0.05, mm + 12, 118))
    for k in (0, 12):
        tpt.append((t, d, m - 12 + k, 112))
        vlnF.append((t, d, m + k, 118))
    put(lead, bau([(0, m - (2 if ch in "OPUS" else 1)), (0.05, m)], 1.1, 0.95, "a", vib=1.1, stop=0.34 if not long else 0.8), t)
    put(bass, sub808([(0, b), (0.34, b)], 0.40 if not long else 0.85, 1.0, 2.6, 0.55), t)
    for mm, v in ((50, 127), (43, 120), (38, 120)):
        taiko.append((t, 0.4, mm, v))
    timp.append((t, 0.5, 38 if ch in "OPU" else 45 if ch in "S5" else 46, 118))
    K(t, 1.0)
for t in (T(13, 2), T(13, 4), T(14, 3)):
    put(drums, snare(0.95), t)
put(fx, boom(1.15, 130, 36.7, 2.8), T(13, 1))
put(fx, boom(0.65, 120, 58.3, 1.6), T(14, 3))
put(drums, crash(0.85), T(13, 1))
put(drums, crash(0.55, 2.0, 0.5), T(14, 1))
put(drums, crash(0.65, 2.0, 0.5), T(14, 3))
for i in range(18):
    put(drums, hat(0.30 if i % 2 == 0 else 0.18, 0.03), T(13, 1) + i * S16, pan=0.3)
for t in (T(13, 2), T(13, 3), T(13, 4), T(14, 1), T(14, 3)):
    whoosh(t, fx, 0.34, up=0.17, down=0.08, lo=500, hi=6800, pan=(0.8, -0.8))
for i in range(4):
    put(drums, snare(0.35 + 0.15 * i), T(14, 4) + i * S16)
    taiko.append((T(14, 4) + i * S16, 0.12, 57 - 4 * i, 90 + 10 * i))
r = swept(0.5, [(0, 400), (0.5, 9000)], [(0, 0), (0.3, 0.2), (0.485, 1), (0.5, 0)], 0.8)
put(fx, r, T(15, 1) - 0.5, 0.6)

prog = [(T(15, 1), "Bb", 22, 0.8), (T(15, 3), "Gm", 31, 0.8), (T(16, 1), "C", 24, 0.8), (T(16, 3), "C", 28, 0.8)]
for i, (t, c, b, d) in enumerate(prog):
    stab(t, c, 0.55, 114, bright=7600, saw=0.80, low=b + 24)
    for mm in CH[c]:
        choir.append((t, d, mm + 12, 106))
        vlaS.append((t, d, mm, 96))
        horn.append((t, d, mm, 98))
    put(bass, sub808([(0, b + 12), (0.62, b + 12), (0.78, b + (12 if i % 2 == 0 else 17))], 0.79, 1.0, 2.4, 0.8), t)
    for mm, v in ((50, 120), (43, 112)):
        taiko.append((t, 0.4, mm, v))
    timp.append((t, 0.6, {22: 46, 31: 43, 24: 48, 28: 48}[b], 110))
put(drums, crash(0.85), T(15, 1))
put(fx, boom(0.95, 120, 29.1, 2.4), T(15, 1))
for t, v in [(T(15, 1), 1), (T(15, 2, 3), .8), (T(15, 4, 2), .7), (T(16, 1), 1), (T(16, 2, 3), .8), (T(16, 4, 1), .7)]:
    K(t, v)
for t in (T(15, 3), T(16, 3)):
    put(drums, snare(1.0), t)
    put(drums, crash(0.3, 1.4, 0.35), t)
put(drums, crash(0.35, 1.6, 0.4), T(16, 1))
arp = {"Bb": [70, 74, 77, 82], "Gm": [67, 70, 74, 79], "C": [72, 76, 79, 84]}
for i in range(32):
    t = T(15, 1) + i * S16
    c = prog[i // 8][1]
    m = arp[c][[0, 2, 1, 3, 2, 1, 3, 2][i % 8]]
    vlnF.append((t, 0.09, m, 92 + i * 0.7))
    vlaF.append((t, 0.09, m - 12, 92 + i * 0.7))
    put(drums, hat(0.32 if i % 2 == 0 else 0.20, 0.03), t, pan=0.3)
for i in range(12):
    put(drums, hat(0.10 + 0.02 * i, 0.014), T(15, 4) + i * S16 / 3, pan=-0.35)
for i in range(8):
    put(drums, snare(0.22 + 0.09 * i), T(16, 4) + i * S16 / 2)
tune = [(T(15, 1), 0.6, 72, 74), (T(15, 2, 3), 0.2, 77, 77), (T(15, 3), 0.4, 77, 79), (T(15, 4), 0.2, 77, 77),
        (T(15, 4, 3), 0.2, 74, 74), (T(16, 1), 0.4, 74, 76), (T(16, 2), 0.4, 77, 79), (T(16, 3), 0.8, 79, 81)]
for t, d, a, m in tune:
    put(lead, bau([(0, a), (0.07, m)], d + 0.35, 0.95, "a", vib=1.4 if d > 0.3 else 0.3, stop=d), t)
    tpt.append((t, d, m - 12, 98))
    horn.append((t, d, m - 12, 100))
r = swept(0.8, [(0, 500), (0.8, 10500)], [(0, 0), (0.45, 0.2), (0.785, 1), (0.8, 0)], 0.8)
put(fx, r, T(17, 1) - 0.8, 0.6)

# ---- H · ô 17–20: ngôi sao, tên, câu kết -------------------------------------------
t17 = G.T_STAR
put(fx, boom(1.15, 130, 36.7, 3.4), t17)
put(drums, crash(0.95, 3.2, 1.1), t17)
K(t17, 1.0)
stab(t17, "D", 0.9, 124, bright=9000, saw=0.9)
for m in (38, 50, 57, 62, 66, 69, 74, 76, 78, 81):
    choir.append((t17, 1.5, max(m, 45), 112))
    piano.append((t17, 3.0, m, 116))
    vlnS.append((t17, 1.55, m if m > 60 else m + 24, 98))
for m in (38, 50, 57, 62):
    celS.append((t17, 1.55, m, 100))
for m in (26, 38):
    basS.append((t17, 1.55, m, 100))
for mm, v in ((50, 127), (43, 124), (38, 124)):
    taiko.append((t17, 0.6, mm, v))
timp.append((t17, 1.2, 38, 124))
put(lead, bau([(0, 79), (0.12, 81), (0.55, 81), (0.7, 78)], 2.4, 0.95, "a", vib=1.5, stop=1.45), t17)
for i, m in enumerate((86, 81, 78, 74, 69, 66, 62)):
    harp.append((T(17, 3) + i * 0.05, 1.0, m, 74 - 3 * i))
whoosh(T(17, 3, 3), fx, 0.22, up=0.35, down=0.4, lo=300, hi=2600, pan=(-0.4, 0.4))

soft = [(T(18, 1), 1.6, [43, 50, 59, 62, 69]), (T(19, 1), 0.8, [47, 54, 57, 62, 66]), (T(19, 3), 0.8, [43, 50, 59, 62, 66]),
        (T(20, 1), 0.8, [45, 50, 57, 62, 66]), (T(20, 3), 0.4, [45, 52, 57, 61, 67]), (T(20, 4), 1.6, [38, 50, 57, 62, 66, 69])]
for t, d, c in soft:
    for j, m in enumerate(c):
        piano.append((t + 0.004 * j, d + 0.3, m, 62 if j else 74))
        vlaS.append((t, d, m if m > 47 else m + 12, 40))
        choir.append((t, d, m + 12 if m < 60 else m, 40))
    basS.append((t, d, c[0] - (12 if c[0] > 40 else 0), 52))
    celS.append((t, d, c[0], 50))
name = [74, 78, 81, None, 83]
for t, m in zip(G.T_NAME, name):
    if m is None:
        put(foley, tok(0.55, 330), t)
        continue
    piano.append((t, 1.0, m, 92))
    piano.append((t, 1.0, m - 12, 82))
    celesta.append((t, 1.0, m, 84))
    glock.append((t, 1.0, m, 62))
    put(lead, bau([(0, m - 13), (0.05, m - 12)], 1.3, 0.55, "a", vib=1.0, stop=0.5), t)
    put(foley, tok(0.34, 420), t)
    taiko.append((t, 0.3, 45, 70))
for i, (t, syl, tone, cont, vow) in enumerate(G.CLOSE):
    if syl == ".":
        put(lead, bau([(0, 74)], 1.8, 0.50, vib=0.5, t60=2.6), t)
        put(lead, bau([(0, 50)], 1.6, 0.42, vib=0, t60=2.2), t)
        put(foley, tok(0.5, 300), t)
        put(bass, sub808([(0, 38)], 1.4, 0.55, 1.2, 0.5), t)
        for m in (81, 86, 90):
            celesta.append((t, 1.5, m, 60))
        continue
    short = tone == "nặng" or syl[-1] in "cp"
    put(lead, bau(cont, 1.2 if not short else 0.6, 0.85, vow, stop=0.19 if short else 0.5, vib=1.2), t)
    put(foley, tok(0.30, 420 + 20 * i), t)
    put(bass, sub808([(0, 38 if i < 2 else 43 if i < 4 else 45)], 0.4, 0.20, 1.2, 0.12), t)
put(foley, key(0.55), G.T_CARET)

# ================================================================= HOÀ ÂM ====
print("soundfont…")
with ThreadPoolExecutor(4) as ex:
    S = dict(zip(parts, ex.map(lambda k: sampled(k, *parts[k]), parts)))


def env_seg(x, pts):
    """Tự động âm lượng theo thời gian tuyệt đối (dB)."""
    ts, db = zip(*pts)
    return x * (10 ** (np.interp(np.arange(L) / SR, ts, db) / 20))[:, None]


duck = np.ones(L)
for t, v in KICKS:
    i = int(t * SR)
    m = int(0.35 * SR)
    e = 1 - 0.62 * v * np.exp(-np.arange(m) / SR / 0.085)
    duck[i:i + m] = np.minimum(duck[i:i + m], e[: len(duck[i:i + m])])
pre = int(0.004 * SR)
duck = np.convolve(np.roll(duck, -pre), np.ones(pre) / pre, "same")[:, None]

lowcut = lambda x, f: filt(x, "highpass", f)
plucks = lowcut(S["koto"] * 1.25 + S["pizzV"] * 1.1 + S["harp"] * 0.9 + S["kalimba"] * 0.7, 130) + lowcut(S["pizzC"] * 1.15, 70)
bells = lowcut(S["celesta"] * 0.9 + S["glock"] * 0.42, 320)
keys_ = lowcut(S["piano"] * 1.0, 40)
strF = lowcut(S["vlnF"] * 0.75 + S["vlaF"] * 0.75 + S["celF"] * 0.8, 95) + S["basF"] * 0.7
strS = lowcut(S["vlnS"] * 0.75 + S["vlaS"] * 0.85 + S["celS"] * 0.8 + S["trem"] * 0.55, 80) + S["basS"] * 0.75
brass = lowcut(S["horn"] * 0.85 + S["tbn"] * 0.7 + S["tpt"] * 0.42, 85) + S["tuba"] * 0.55
voices = lowcut(S["choir"] * 1.15, 130)
perc = S["taiko"] * 0.95 + S["timp"] * 0.8
brass = peak(brass, 2600, 0.8, 2.0)
strF = peak(strF, 3400, 0.8, 1.8)

swell = [(0, 0), (T(11, 1), -9), (T(12, 1), 0), (T(12, 4), 3), (T(12, 4) + 0.01, 0), (40, 0)]
strS, voices = env_seg(strS, swell), env_seg(voices, swell)

stems = {  # tên: (tín hiệu, mức, gửi ROOM, gửi HALL, gửi VAST, có né kick)
    "drums": (drums, 0.80, 0.16, 0.05, 0, False),
    "perc": (perc, 0.62, 0.10, 0.26, 0.04, False),
    "bass": (bass, 0.62, 0, 0, 0, True),
    "lead": (lead, 0.86, 0.06, 0.26, 0.10, False),
    "plucks": (plucks, 0.62, 0.12, 0.22, 0.04, False),
    "bells": (bells, 0.50, 0.04, 0.30, 0.22, False),
    "piano": (keys_, 0.60, 0.05, 0.24, 0.08, False),
    "strF": (strF, 0.56, 0.08, 0.26, 0.03, True),
    "strS": (strS, 0.55, 0, 0.32, 0.10, True),
    "brass": (brass, 0.56, 0.05, 0.28, 0.05, True),
    "choir": (voices, 0.52, 0, 0.34, 0.16, True),
    "synth": (lowcut(synth, 120), 0.34, 0, 0.16, 0.02, True),
    "fx": (fx, 0.60, 0, 0.16, 0.10, False),
    "foley": (foley, 0.55, 0.14, 0.06, 0, False),
}
room, hall, vast = buf(), buf(), buf()
mix = buf()
keep = {}
for k, (x, g, r1, r2, r3, dk) in stems.items():
    x = x * g * (duck if dk else 1)
    keep[k] = x[: int(G.DUR * SR)]
    mix += x
    room += x * r1
    hall += x * r2
    vast += x * r3
print("reverb…")
wet = lowcut(rev(room, ROOM) * 1.0 + rev(lowcut(hall, 160), HALL) * 1.15 + rev(lowcut(vast, 220), VAST) * 1.2, 110)

# khoảng lặng trước cao trào: mọi thứ ngắt ở T_HUSH, chỉ chừa đuôi vang rất mỏng
t = np.arange(L) / SR
gate = np.where((t >= G.T_HUSH) & (t < T(13, 1)), 0.02 + 0.98 * np.exp(-(t - G.T_HUSH) / 0.035), 1.0)
gate = np.where((t >= G.T_STOP + 0.2) & (t < G.T_KNOCK - 0.13), 0.10 + 0.90 * np.exp(-np.maximum(0, t - G.T_STOP - 0.2) / 0.03), gate)
mix = (mix + wet * gate[:, None])
mix[(t >= G.T_HUSH) & (t < T(13, 1) - 0.002)] *= 0.55
fall = tt(0.36)
put(mix, fades(np.sin(2 * np.pi * np.cumsum(np.interp(fall, [0, 0.36], [1500, 420])) / SR) * np.linspace(0.2, 1, len(fall)) ** 2, .05, .004),
    T(13, 1) - 0.37, 0.010)

# ================================================================== MASTER ====
mix = mix[: int(G.DUR * SR)]
mix = filt(mix, "highpass", 30, 2)
board = Pedalboard([
    LowShelfFilter(60, -2.0, 0.7), PeakFilter(260, -2.6, 0.9), PeakFilter(3000, 2.4, 0.7), HighShelfFilter(8500, 2.6, 0.7),
])
mix = board(mix.T.astype(np.float32), SR).T.astype(float)

# kéo fader theo phân đoạn: (từ, đến, LUFS đầu, LUFS cuối)
ride = [
    (0, T(3, 1), -19.0, -18.0), (T(3, 1), T(5, 1), -16.5, -14.5), (T(5, 1), T(6, 3), -11.6, -11.6),
    (T(6, 3), T(7, 1), -16.0, -19.0), (T(7, 1), T(8, 1), -17.5, -17.0), (T(8, 1), T(9, 1), -16.5, -14.0),
    (T(9, 1), T(10, 3), -17.5, -14.5), (T(10, 3), T(11, 1), -13.2, -15.5), (T(11, 1), T(12, 4), -18.5, -10.6),
    (T(12, 4), T(13, 1), None, None), (T(13, 1), T(15, 1), -9.6, -9.6), (T(15, 1), T(17, 1), -9.6, -9.2),
    (T(17, 1), T(18, 1), -9.4, -13.5), (T(18, 1), T(19, 1), -16.0, -16.0), (T(19, 1), G.DUR, -17.5, -18.5),
]
tm = np.arange(len(mix)) / SR
gain = np.zeros(len(mix))
last = 0.0
for a, b, l0, l1 in ride:
    sel = (tm >= a) & (tm < b)
    if l0 is None:
        gain[sel] = last
        continue
    w = min(0.8, (b - a) / 2)
    ga, gb = l0 - loud(mix, a, a + w), l1 - loud(mix, max(a, b - w - (0.8 if b == G.DUR else 0)), b - (0.8 if b == G.DUR else 0))
    gain[sel] = np.interp(tm[sel], [a, b], [ga, gb])
    last = gb
k = int(0.012 * SR)
gain = np.convolve(np.pad(gain, (k, k), "edge"), np.hanning(2 * k + 1) / np.hanning(2 * k + 1).sum(), "valid")
gain = np.roll(gain, -k)  # đổi mức xong ngay trước cú đánh
mix *= (10 ** (gain / 20))[:, None]
raw = mix.copy()
meter = pyloudnorm.Meter(SR)
THR = 10 ** (-1.35 / 20)
g_out = 1.0
for _ in range(5):
    y = raw * g_out
    y = np.where(np.abs(y) > 0.8, np.sign(y) * (0.8 + 0.45 * np.tanh((np.abs(y) - 0.8) / 0.45)), y)
    mix = limit(y, THR, int(0.0035 * SR), 1 / (0.07 * SR))
    g_out *= 10 ** ((-13.8 - meter.integrated_loudness(mix)) / 20)
mix[-int(0.25 * SR):] *= np.linspace(1, 0, int(0.25 * SR))[:, None] ** 1.5
mix[: int(0.004 * SR)] *= np.linspace(0, 1, int(0.004 * SR))[:, None]
tp = np.abs(sg.resample_poly(mix, 4, 1, axis=0)).max()
mix *= min(1.0, 10 ** (-1.0 / 20) / tp)
print("LUFS %.2f  true peak %.2f dBTP" % (meter.integrated_loudness(mix), 20 * np.log10(np.abs(sg.resample_poly(mix, 4, 1, axis=0)).max())))
sf.write(os.path.join(OUT, "score.wav"), mix, SR, subtype="PCM_24")

# đường bao theo frame cho phần hình (0..1)
hop = SR // G.FPS
env = {}
for k, x in list(keep.items()) + [("mix", mix)]:
    p = np.sqrt((x[: hop * G.N_FRAMES].reshape(G.N_FRAMES, hop, 2) ** 2).mean((1, 2)))
    env[k] = p / (np.percentile(p[p > 0], 99.5) + 1e-9) if (p > 0).any() else p
np.savez(os.path.join(OUT, "env.npz"), **env)
if "--stems" in sys.argv:
    os.makedirs(os.path.join(OUT, "stems"), exist_ok=True)
    for k, x in keep.items():
        sf.write(os.path.join(OUT, "stems", k + ".wav"), x.astype(np.float32), SR, subtype="FLOAT")
