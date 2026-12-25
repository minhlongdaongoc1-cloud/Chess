"""Bộ gõ riêng của phim "Gõ": trống cái, rìa trống, mõ, con dấu, phím, cồng, chiêng, t'rưng, sáo và các tiếng động."""
import os
import sys

sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from nhaccu import *

rng = np.random.default_rng(63)


def nz(n, ch=1):
    return rng.standard_normal(n if ch == 1 else (n, ch))


def res(t, modes):
    """Tổng các mode tắt dần: (tần số, biên độ, thời gian tắt)."""
    return sum(a * np.sin(2 * np.pi * f * t + f) * np.exp(-t / d) for f, a, d in modes)


# --------------------------------------------------------------- da, gỗ, giấy, nhựa ---
def tung(v=1.0, f=62.0, dur=1.5, da=1.0):
    """Trống cái: mặt da lớn, cao độ chùng xuống ngay sau cú gõ."""
    t = tt(dur)
    ph = 2 * np.pi * np.cumsum(f * (1 + .60 * np.exp(-t / .018) + .10 * np.exp(-t / .12))) / SR
    x = sum(a * np.sin(r * ph + r) * np.exp(-t / d) for r, a, d in
            ((1, .74, .32), (1.59, .72, .21), (2.14, .60, .17), (2.30, .42, .14), (2.65, .40, .12), (2.92, .34, .10), (3.50, .27, .08), (4.06, .22, .06), (4.83, .17, .05), (6.2, .12, .035)))
    skin = 1.2 * filt(nz(len(t)), "band", [900, 7500]) * np.exp(-t / .0055) + .7 * filt(nz(len(t)), "band", [180, 1100]) * np.exp(-t / .040)
    skin += .22 * filt(nz(len(t)), "highpass", 2500) * np.exp(-t / .055)
    return fades((np.tanh(1.6 * x) * .80 + .75 * da * skin) * v, .0003, .1)


def cac(v=1.0, f=1.0):
    """Dùi gõ vào tang trống."""
    t = tt(.14)
    x = res(t, ((1180 * f, 1, .015), (1870 * f, .7, .010), (2960 * f, .45, .007), (520 * f, .5, .013)))
    return fades((x + .8 * filt(nz(len(t)), "band", [1800, 9000]) * np.exp(-t / .0035)) * v * .5, .0003, .02)


def coc(v=1.0, f=590.0):
    """Mõ gỗ rỗng."""
    t = tt(.5)
    ph = 2 * np.pi * np.cumsum(f * (1 + .07 * np.exp(-t / .010))) / SR
    x = np.sin(ph) * np.exp(-t / .062) + .5 * np.sin(2.37 * ph) * np.exp(-t / .030) + .3 * np.sin(3.9 * ph) * np.exp(-t / .013)
    return fades((x + .5 * filt(nz(len(t)), "band", [800, 4200]) * np.exp(-t / .003)) * v, .0003, .05)


def cop(v=1.0):
    """Con dấu giáng xuống mặt bàn có lót giấy."""
    t = tt(.6)
    x = 1.1 * np.sin(2 * np.pi * np.cumsum(88 + 150 * np.exp(-t / .011)) / SR) * np.exp(-t / .085) + res(t, ((212, .5, .05), (347, .40, .035), (560, .25, .02)))
    x += .9 * filt(nz(len(t)), "lowpass", 2600) * np.exp(-t / .010) + .22 * filt(nz(len(t)), "highpass", 3000) * np.exp(-t / .040)
    return fades(np.tanh(1.3 * x) * v, .0003, .06)


def phim(v=1.0, f=1.0):
    """Phím cơ: tiếng chạm đáy rồi tiếng nảy lên."""
    t = tt(.17)
    x = np.zeros(len(t))
    for t0, a, q in ((0, 1, 1), (.072, .34, 1.22)):
        i = int(t0 * SR)
        s = t[:len(t) - i]
        x[i:] += a * (.7 * filt(nz(len(s)), "band", [1500, 8500]) * np.exp(-s / .0026) + res(s, ((305 * f * q, .8, .015), (815 * f * q, .5, .008), (2450 * f * q, .45, .004))))
    return fades(x * v * .8, .0003, .02)


# --------------------------------------------------------------------- đồng ---
def cong(m, v=1.0, dur=6.0, sang=1.0, seed=0):
    """Cồng núm: nghe rõ cao độ; bồi âm càng cao nở ra càng chậm và tắt càng sớm."""
    r = np.random.default_rng(seed)
    t = tt(dur)
    f0, o = float(hz(m)), np.zeros((len(t), 2))
    for q, a, d in ((.5, .07, 3.0), (1, 1, 2.8), (1.003, .5, 2.4), (1.49, .24, 1.6), (2, .62, 2.0), (2.007, .3, 1.8), (2.52, .28, 1.3), (3.01, .34, 1.2), (3.67, .26, 1.0),
                    (4.21, .24, .9), (4.98, .20, .8), (5.83, .18, .7), (6.7, .16, .6), (7.9, .14, .55), (9.3, .12, .5), (11.1, .10, .45), (13.2, .08, .4), (15.7, .07, .35), (18.4, .06, .3)):
        f = f0 * q * (1 + r.normal(0, .0015))
        if f > 15000:
            continue
        e = (1 - np.exp(-t / (.002 + (.010 * q ** 1.15 if q > 1.2 else .002)))) * np.exp(-t / (d * dur / 6))
        s = a * (1.6 * sang if q > 2.4 else 1) * np.sin(2 * np.pi * f * (t + .010 * (1 - np.exp(-t / .2))) + r.uniform(0, 6.3)) * e
        s *= 1 + .22 * np.sin(2 * np.pi * r.uniform(.5, 4) * t + r.uniform(0, 6.3))
        p = r.uniform(-.55, .55)
        o += np.stack([s * np.sqrt((1 - p) / 2), s * np.sqrt((1 + p) / 2)], 1) * 1.3
    hit = filt(nz(len(t)), "band", [300, 3500]) * np.exp(-t / .009)
    return fades((o * .42 + .30 * hit[:, None]) * v, .0005, min(.4, dur * .4))


def chieng(v=1.0, dur=5.0, seed=1, no=1.0):
    """Chiêng lớn: hàng trăm mode không điều hoà, sáng dần lên rồi mới tắt."""
    r = np.random.default_rng(seed)
    t = tt(dur)
    o = np.zeros((len(t), 2))
    for f in np.exp(r.uniform(np.log(95), np.log(9500), 170)):
        s = (f / 300) ** -.12 * np.sin(2 * np.pi * f * t + r.uniform(0, 6.3)) * (1 - np.exp(-t / (.004 + no * .34 * (f / 9500) ** .75))) * np.exp(-t / (dur * .36 * (220 / f) ** .28))
        p = r.uniform(-.9, .9)
        o += np.stack([s * np.sqrt((1 - p) / 2), s * np.sqrt((1 + p) / 2)], 1)
    o += 4.2 * filt(nz(len(t), 2), "highpass", 3500) * ((1 - np.exp(-t / (.05 * no + .002))) * np.exp(-t / (dur * .13)))[:, None]
    return fades(o * .034 * v, .0006, min(.6, dur * .4))


def chuong(m, v=1.0, dur=2.4):
    """Chuông nhỏ, ấm."""
    t = tt(dur)
    f = float(hz(m))
    return fades(res(t, ((f, 1, .75), (f * 1.004, .5, .7), (f * 2.76, .30, .30), (f * 5.4, .12, .12), (f * .5, .25, .5))) * v * .5, .002, .3)


# ------------------------------------------------------------------ tre, trúc ---
def trung(m, v=1.0):
    """T'rưng: ống tre, vang ngắn, có hơi trong lòng ống."""
    t = tt(.6)
    f = float(hz(m))
    k = (440 / f) ** .35
    x = res(t, ((f, 1, .13 * k), (f * 2.02, .30, .055 * k), (f * 3.93, .24, .026), (f * 6.9, .10, .010)))
    x += .5 * filt(nz(len(t)), "band", [f * .85, f * 1.18]) * np.exp(-t / .05) + .32 * filt(nz(len(t)), "band", [900, 4200]) * np.exp(-t / .004)
    return fades(x * v * .6, .0004, .06)


def sao(contour, dur, v=1.0, vib=1.0):
    """Sáo trúc: gần như âm thuần, có hơi thở, luyến và rung. contour = [(giây, nốt)]."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    ts, ms = zip(*contour)
    m = np.interp(t, ts, ms)
    k = int(.014 * SR)
    w = np.hanning(2 * k + 1)
    m = np.convolve(np.pad(m, (k, k), "edge"), w / w.sum(), "valid")
    lfo = np.sin(2 * np.pi * (5.5 * t + .2 * np.sin(2 * np.pi * .6 * t)))
    d = smooth((t - ts[-1] - .10) / .25)
    ph = 2 * np.pi * np.cumsum(hz(m + .20 * vib * d * lfo)) / SR
    env = smooth(t / .035) * smooth((dur - t) / .09) * (1 + .13 * vib * d * lfo)
    x = sum(a * np.sin(j * ph + j) for j, a in enumerate((1, .40, .24, .10, .05, .025), 1))
    hoi = filt(nz(n), "band", [1200, 6500])
    return fades((x * .62 + hoi * (.045 + .30 * np.exp(-t / .028))) * env * v, .001, .01)


# ------------------------------------------------------------------ tiếng động ---
def cat(dur, v=1.0, day=.05, lo=2600):
    """Cát vàng chạy trên mặt trống."""
    n = int(dur * SR)
    t = np.arange(n) / SR / dur
    hat = (rng.random((n, 2)) < day * (1 - t[:, None]) ** 1.6) * nz(n, 2)
    x = filt(hat, "highpass", lo) + .16 * filt(nz(n, 2), "band", [lo, 9500]) * ((1 - t) ** 2.2)[:, None]
    return fades(x * v, .012, dur * .3)


def mai(dur=.42, v=1.0):
    """Một lượt mài sơn: xoạt."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    e = np.sin(np.pi * np.clip(t / dur, 0, 1) ** .6) ** 1.4
    nham = 1 + .5 * filt(nz(n), "lowpass", 160) * 9
    x = np.stack([svf(nz(n), np.interp(t, [0, dur * .4, dur], [1500, 4600, 2300]), 1.1, 1) for _ in (0, 1)], 1)
    return fades(x * (e * nham)[:, None] * v * .8, .004, .06)


def vo(v=1.0, n=130, span=.20, seed=3):
    """Vỏ trứng, sơn khô nứt vỡ."""
    r = np.random.default_rng(seed)
    o = np.zeros((int(1.6 * SR), 2))
    for i in range(n):
        t = tt(.07)
        f = r.uniform(1500, 7800) if i % 5 else r.uniform(420, 1100)
        s = np.sin(2 * np.pi * f * t) * np.exp(-t / r.uniform(.0015, .010)) * r.random() ** 1.5
        put(o, fades(s, .0002, .01), min(1.4, r.exponential(span)) if i > 12 else r.uniform(0, .012), 1.0, r.uniform(-.9, .9))
    return o * v * .6


def canh(v=1.0, nhip=11.0, dur=1.0, seed=5):
    """Đập cánh."""
    r = np.random.default_rng(seed)
    n = int(dur * SR)
    t = np.arange(n) / SR
    ph = nhip * t * (1 - .12 * t / dur)
    e = np.exp(-(((ph % 1) - .3) / .16) ** 2) * (1 - t / dur) ** .9 * smooth(t / .03)
    return fades((filt(r.standard_normal(n), "band", [220, 1500]) + .30 * filt(r.standard_normal(n), "band", [2000, 6000])) * e * v, .002, .03)


def toe(v=1.0, seed=1, dur=1.2):
    """Nước toé: một tiếng xoà, một tiếng tõm, rồi các giọt rơi lại."""
    r = np.random.default_rng(seed)
    n = int(dur * SR)
    t = np.arange(n) / SR
    e = (1 - np.exp(-t / .004)) * (.8 * np.exp(-t / .070) + .28 * np.exp(-t / .24))
    fc = np.interp(t, [0, .06, .45, dur], [5600, 3900, 2100, 1700])
    o = np.stack([svf(r.standard_normal(n), fc, .8, 1) for _ in (0, 1)], 1) * e[:, None] * 1.1
    o += (np.sin(2 * np.pi * np.cumsum(92 + 210 * np.exp(-t / .028)) / SR) * np.exp(-t / .075) * .75)[:, None]
    for _ in range(int(16 * v)):
        q = tt(.09)
        f = r.uniform(620, 1900)
        put(o, fades(np.sin(2 * np.pi * np.cumsum(f * (1 + 11 * q)) / SR) * np.exp(-q / .014), .0006, .02), min(dur - .12, .11 + r.exponential(.19)), r.uniform(.08, .30), r.uniform(-.8, .8))
    return fades(o * v, .0005, .08)


def nguoc(x):
    """Đảo ngược: tiếng hút vào trước cú gõ."""
    return x[::-1].copy()
