"""Nhạc cụ, không gian và limiter dùng chung cho nhạc của cả hai phim.

Đàn bầu, trống, bass, riser: tổng hợp bằng numpy. Dây, kèn, hợp xướng, đàn tranh: soundfont MuseScore General (giấy phép MIT).
"""
import os
import subprocess
import tempfile

import mido
import numpy as np
import pyloudnorm
import scipy.signal as sg
import soundfile as sf
from numba import njit

SR = 48000
L = int(38 * SR)                                                     # phim 33 s + 5 s đuôi vang
TMP = tempfile.mkdtemp(prefix="nhac-")
SF2 = "/usr/share/sounds/sf2/MuseScore_General_Full.sf2"
rng = np.random.default_rng(56)


# ---------------------------------------------------------------- tiện ích ---
def hz(m):
    return 440.0 * 2 ** ((np.asarray(m, float) - 69) / 12)


def buf():
    return np.zeros((L, 2))


def put(dst, x, t, g=1.0, pan=0.0):
    i = int(round(t * SR))
    if x.ndim == 1:
        a = (pan + 1) * np.pi / 4
        x = np.stack([x * np.cos(a), x * np.sin(a)], 1) * 1.2
    a, b = max(i, 0), min(i + len(x), len(dst))
    if b > a:
        dst[a:b] += g * x[a - i:b - i]


def tt(d):
    return np.arange(int(d * SR)) / SR


def smooth(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def fades(x, a=0.002, r=0.01):
    n, m = max(1, int(a * SR)), max(1, int(r * SR))
    x = x.copy()
    ra, rb = np.linspace(0, 1, n), np.linspace(1, 0, m)
    if x.ndim == 2:
        ra, rb = ra[:, None], rb[:, None]
    x[:n] *= ra
    x[-m:] *= rb
    return x


def sos(kind, f, order=2):
    return sg.butter(order, f, kind, fs=SR, output="sos")


def filt(x, kind, f, order=2):
    return sg.sosfilt(sos(kind, f, order), x, axis=0)


def peak(x, f, q, db):
    A, w = 10 ** (db / 40), 2 * np.pi * f / SR
    al, c = np.sin(w) / (2 * q), np.cos(w)
    b = np.array([1 + al * A, -2 * c, 1 - al * A])
    a = np.array([1 + al / A, -2 * c, 1 - al / A])
    return sg.lfilter(b / a[0], a / a[0], x, axis=0)


@njit(cache=True)
def svf(x, fc, q, mode):
    """Bộ lọc trạng thái TPT, tần số cắt thay đổi theo từng mẫu. 0=LP 1=BP 2=HP"""
    y = np.empty_like(x)
    s1 = s2 = 0.0
    k = 1.0 / q
    for i in range(len(x)):
        g = np.tan(np.pi * min(max(fc[i], 12.0), 0.45 * 48000) / 48000)
        a1 = 1.0 / (1.0 + g * (g + k))
        v3 = x[i] - s2
        v1 = a1 * s1 + g * a1 * v3
        v2 = s2 + g * v1
        s1 = 2 * v1 - s1
        s2 = 2 * v2 - s2
        y[i] = v2 if mode == 0 else (v1 * k if mode == 1 else x[i] - k * v1 - v2)
    return y


def curve(points, n):
    ts, vs = zip(*points)
    return np.interp(np.arange(n) / SR, ts, vs)


# --------------------------------------------------------------- không gian ---
def make_ir(t60, dur, pre, seed, early=10):
    r = np.random.default_rng(seed)
    n = int(dur * SR)
    t = np.arange(n) / SR
    out = np.zeros((n, 2))
    edges = [60, 180, 360, 720, 1440, 2880, 5760, 14000]
    for (lo, hi), rt in zip(zip(edges[:-1], edges[1:]), t60):
        w = r.standard_normal((n, 2))
        out += sg.sosfilt(sos("band", [lo, hi], 2), w, axis=0) * np.exp(-6.91 * t / rt)[:, None] * (hi - lo) ** -0.18
    out *= np.minimum(1, t / 0.012)[:, None]
    out /= np.sqrt((out ** 2).sum(0))
    for _ in range(early):
        i, p = int(r.uniform(0.006, 0.06) * SR), r.uniform(-1, 1)
        out[i] += np.array([1 - p, 1 + p]) * r.choice([-1, 1]) * 0.09
    return np.vstack([np.zeros((int(pre * SR), 2)), out])


HALL = make_ir([3.6, 3.3, 3.0, 2.6, 2.1, 1.4, 0.8], 3.8, 0.022, 1)
ROOM = make_ir([0.7, 0.75, 0.8, 0.8, 0.7, 0.55, 0.4], 0.9, 0.006, 2, 16)
VAST = make_ir([6.5, 6.0, 5.4, 4.6, 3.6, 2.4, 1.3], 6.0, 0.035, 3)


def rev(x, ir):
    return sg.oaconvolve(x, ir, axes=0)[:L]


# --------------------------------------------------------------- nhạc cụ -----
VOWEL = {  # (F1, F2, F3) – để đàn bầu "nói" được nguyên âm
    "ô": (430, 820, 2650), "â": (640, 1250, 2600), "e": (620, 1850, 2600), "u": (340, 780, 2450),
    "ê": (430, 2050, 2750), "ă": (820, 1450, 2650), "âu": (560, 1000, 2500), "a": (840, 1350, 2650),
}


def bau(contour, dur, vel=1.0, vowel="", vib=1.0, stop=None, bright=1.0, t60=3.2):
    """Đàn bầu: một dây, gảy ở điểm bồi âm, uốn cần để luyến."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    ts, ms = np.array([c[0] for c in contour], float), np.array([c[1] for c in contour], float)
    m = np.interp(t, ts, ms)
    k = int(0.022 * SR)
    m = np.convolve(np.pad(m, (k, k), "edge"), np.hanning(2 * k + 1) / np.hanning(2 * k + 1).sum(), "valid")
    last = ts[-1]
    depth = 0.26 * vib * smooth((t - last - 0.06) / 0.28)
    m = m + depth * np.sin(2 * np.pi * (5.7 * t + 0.25 * np.sin(2 * np.pi * 0.7 * t)))
    ph = 2 * np.pi * np.cumsum(hz(m)) / SR
    amps = [1, 0.66, 0.47, 0.36, 0.29, 0.23, 0.19, 0.16, 0.135, 0.11, 0.09, 0.075, 0.062, 0.05, 0.04, 0.035]
    x = np.zeros(n)
    f0 = float(hz(ms.mean()))
    for j, a in enumerate(amps, 1):
        if j * f0 > 15000:
            break
        d = 6.91 / t60 * (1 + 0.55 * (j - 1) ** 0.9)
        x += a * bright ** (j - 1) * np.sin(j * np.sqrt(1 + 8e-5 * j * j) * ph + 0.9 * j) * np.exp(-d * t)
    x *= 1 - np.exp(-t / 0.0016)
    pick = filt(rng.standard_normal(n), "band", [1700, 6200]) * np.exp(-t / 0.006)
    pick += 0.35 * filt(rng.standard_normal(n), "highpass", 6500) * np.exp(-t / 0.018)
    thumb = np.sin(2 * np.pi * 172 * t) * np.exp(-t / 0.02)
    x = x + 0.62 * pick + 0.35 * thumb
    if vowel in VOWEL:
        y = x
        for f, q, db in zip(VOWEL[vowel], (4.5, 6, 6), (11, 13, 9)):
            y = peak(y, f, q, db)
        y = filt(y, "lowpass", 6500)
        x = 0.45 * x + 0.42 * y
    x = peak(x, 290, 1.4, 3.0)
    x = np.tanh(1.25 * x) / 1.25
    if stop:
        x *= np.where(t < stop, 1, np.exp(-(t - stop) / 0.03))
    return fades(x * vel / 1.6, 0.0005, 0.05)


def kick(vel=1.0, tune=47, dur=0.5, click=1.0):
    t = tt(dur)
    f = tune + 170 * np.exp(-t / 0.014) + 48 * np.exp(-t / 0.055)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.17)
    x += click * 0.5 * filt(rng.standard_normal(len(t)), "band", [1800, 7000]) * np.exp(-t / 0.0035)
    return fades(np.tanh(2.1 * x) * vel, 0.0004, 0.04)


def snare(vel=1.0):
    t = tt(0.45)
    body = np.sin(2 * np.pi * (182 * t + 1.1 * (1 - np.exp(-t / 0.012)))) * np.exp(-t / 0.07)
    body += 0.6 * np.sin(2 * np.pi * 331 * t) * np.exp(-t / 0.045)
    n = rng.standard_normal((len(t), 2))
    nz = filt(filt(n, "highpass", 1100), "lowpass", 11000) * (0.75 * np.exp(-t / 0.085) + 0.25 * np.exp(-t / 0.2))[:, None]
    clap = np.zeros((len(t), 2))
    for d in (0, 0.010, 0.021, 0.033):
        i = int(d * SR)
        e = np.exp(-tt(0.45)[: len(t) - i] / (0.007 if d < 0.03 else 0.07))
        clap[i:] += filt(rng.standard_normal((len(t) - i, 2)), "band", [900, 4200]) * e[:, None]
    x = 0.8 * body[:, None] + 0.75 * nz + 0.75 * clap
    return fades(np.tanh(1.5 * x) * vel * 0.8, 0.0004, 0.06)


def snap(vel=1.0):
    t = tt(0.25)
    x = filt(rng.standard_normal((len(t), 2)), "band", [1300, 3600]) * np.exp(-t / 0.028)[:, None]
    x += (np.sin(2 * np.pi * 1650 * t) * np.exp(-t / 0.012))[:, None] * 0.5
    return fades(x * vel, 0.0005, 0.05)


_hat_t = tt(0.5)
_metal = sum(np.sign(np.sin(2 * np.pi * 327 * r * _hat_t + i)) for i, r in enumerate((2.0, 3.003, 4.16, 5.43, 6.79, 8.21)))
_metal = filt(_metal, "highpass", 7200, 4) * 0.22


def hat(vel=1.0, decay=0.03):
    n = int(min(0.5, decay * 7 + 0.02) * SR)
    t = _hat_t[:n]
    x = (_metal[:n] + 0.5 * filt(rng.standard_normal(n), "highpass", 8200)) * np.exp(-t / decay)
    return fades(x * vel * 0.6, 0.0004, 0.01)


def tok(vel=1.0, f=420.0, wood=1.0):
    """Tiếng viên bi chạm dây: gỗ nhỏ, khô."""
    t = tt(0.16)
    x = np.sin(2 * np.pi * f * t * (1 + 0.25 * np.exp(-t / 0.006))) * np.exp(-t / 0.022)
    x += 0.45 * np.sin(2 * np.pi * f * 2.71 * t) * np.exp(-t / 0.010)
    x += wood * 0.5 * filt(rng.standard_normal(len(t)), "band", [900, 4200]) * np.exp(-t / 0.004)
    return fades(x * vel, 0.0003, 0.03)


def boom(vel=1.0, f0=95, f1=31, dur=2.6, noise=1.0):
    t = tt(dur)
    f = f1 + (f0 - f1) * np.exp(-t / 0.13)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / (dur * 0.17))
    x = 0.75 * np.tanh(3.2 * x) + 0.35 * filt(np.tanh(9 * x), "band", [120, 1400]) * np.exp(-t / 0.25)
    n = filt(rng.standard_normal((len(t), 2)), "lowpass", 1400) * np.exp(-t / 0.2)[:, None]
    c = filt(rng.standard_normal((len(t), 2)), "band", [1200, 9000]) * np.exp(-t / 0.05)[:, None]
    return fades((x[:, None] + noise * (0.55 * n + 0.35 * c)) * vel, 0.0005, 0.3)


def crash(vel=1.0, dur=2.6, decay=0.7):
    t = tt(dur)
    n = rng.standard_normal((len(t), 2))
    x = filt(n, "highpass", 3800) * (0.55 * np.exp(-t / decay) + 0.45 * np.exp(-t / 0.09))[:, None]
    m = np.zeros(len(t))
    for f in rng.uniform(2600, 11000, 46):
        m += np.sin(2 * np.pi * f * t + rng.uniform(0, 6.3)) * np.exp(-t / rng.uniform(0.25, 1.1) / decay * 0.7)
    return fades((0.5 * x + 0.022 * m[:, None]) * vel, 0.001, 0.4)


def swept(dur, f, amp, q=1.1, mode=1, stereo=True):
    """Nhiễu qua bộ lọc quét: whoosh, riser, gió."""
    n = int(dur * SR)
    fc, a = curve(f, n), curve(amp, n)
    ch = [svf(rng.standard_normal(n), fc * (1 + 0.04 * s), q, mode) * a for s in ((-1, 1) if stereo else (0,))]
    return np.stack(ch, 1) if stereo else ch[0]


def whoosh(t_hit, dst, vel=1.0, up=0.28, down=0.16, lo=350, hi=5200, pan=(-0.6, 0.6)):
    d = up + down
    e = [(0, 0), (up * 0.55, 0.16), (up * 0.92, 0.85), (up, 1), (up + down * 0.35, 0.3), (d, 0)]
    x = swept(d, [(0, lo), (up, hi), (d, lo * 1.4)], e, 1.3)
    p = np.linspace(pan[0], pan[1], len(x))
    x[:, 0] *= np.sqrt((1 - p) / 2) * 1.4
    x[:, 1] *= np.sqrt((1 + p) / 2) * 1.4
    put(dst, x, t_hit - up, vel)


def shing(vel=1.0):
    t = tt(1.1)
    x = np.zeros((len(t), 2))
    for f in (2310, 3170, 3890, 4730, 5930, 7110, 8620):
        d, p = rng.uniform(0.12, 0.34), rng.uniform(-0.8, 0.8)
        s = np.sin(2 * np.pi * f * (t + 0.006 * (1 - np.exp(-t / 0.05))) + rng.uniform(0, 6)) * np.exp(-t / d)
        x += np.stack([s * (1 - p), s * (1 + p)], 1) * 0.16
    x += swept(1.1, [(0, 3000), (0.05, 11000), (1.1, 9000)], [(0, 0), (0.012, 1), (0.06, 0.25), (0.2, 0), (1.1, 0)], 1.0) * 0.8
    return fades(x * vel, 0.001, 0.2)


def saws(notes, dur, detune=0.13, voices=7, seed=0):
    r = np.random.default_rng(seed)
    n = int(dur * SR)
    t2 = np.arange(n * 2) / (SR * 2)
    out = np.zeros((n * 2, 2))
    for m in notes:
        for v in range(voices):
            d = (v / (voices - 1) * 2 - 1) if voices > 1 else 0
            s = sg.sawtooth(2 * np.pi * hz(m + detune * d) * t2 + r.uniform(0, 6.28))
            p = d * 0.85
            out += np.stack([s * np.sqrt((1 - p) / 2), s * np.sqrt((1 + p) / 2)], 1)
    return sg.resample_poly(out, 1, 2, axis=0)[:n] / np.sqrt(len(notes) * voices)


def lp_env(x, pts, q=0.8):
    fc = curve(pts, len(x))
    return np.stack([svf(x[:, i].copy(), fc, q, 0) for i in (0, 1)], 1)


def sub808(points, dur, vel=1.0, drive=2.2, decay=0.55):
    """points: [(giây, midi)] – có trượt cao độ."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    m = curve(points, n)
    f = hz(m) * (1 + 1.6 * np.exp(-t / 0.011))
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / decay)
    x = np.tanh(drive * x) / np.tanh(drive)
    x += 0.16 * filt(np.tanh(6 * x), "band", [140, 900])
    return fades(x * vel, 0.002, 0.04)


def key(vel=1.0):
    """Phím gõ."""
    t = tt(0.06)
    f = rng.uniform(1700, 2600)
    x = filt(rng.standard_normal(len(t)), "band", [1400, 7500]) * np.exp(-t / 0.0045)
    x += 0.5 * np.sin(2 * np.pi * f * t) * np.exp(-t / 0.006) + 0.6 * np.sin(2 * np.pi * 240 * t) * np.exp(-t / 0.012)
    return fades(x * vel * 0.7, 0.0003, 0.01)


# --------------------------------------------------------------- soundfont ---
def sampled(name, bank, prog, notes):
    """notes: [(t, dur, midi, vel)] -> stereo khô."""
    mid = mido.MidiFile(ticks_per_beat=4800)
    tr = mido.MidiTrack()
    mid.tracks.append(tr)
    tr.append(mido.MetaMessage("set_tempo", tempo=400000))
    ch = 9 if bank == 128 else 0
    if bank != 128:
        tr.append(mido.Message("control_change", channel=ch, control=0, value=bank))
    tr.append(mido.Message("program_change", channel=ch, program=prog))
    ev = []
    for t, d, m, v in notes:
        ev.append((t, 1, m, int(np.clip(v, 1, 127))))
        ev.append((t + d, 0, m, 0))
    ev.sort()
    now = 0
    for t, on, m, v in ev:
        tick = int(round(t / 0.4 * 4800))
        tr.append(mido.Message("note_on" if on else "note_off", channel=ch, note=int(m), velocity=v, time=tick - now))
        now = tick
    tr.append(mido.MetaMessage("end_of_track", time=4800 * 12))
    p = os.path.join(TMP, name)
    mid.save(p + ".mid")
    subprocess.run(["fluidsynth", "-ni", "-q", "-r", str(SR), "-O", "float", "-T", "wav", "-R", "0", "-C", "0", "-g", "1.0",
                    "-o", "synth.dynamic-sample-loading=1", "-F", p + ".wav", SF2, p + ".mid"],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    x, _ = sf.read(p + ".wav")
    out = buf()
    n = min(L, len(x))
    out[:n] = x[:n]
    return out


# ---------------------------------------------------------------- âm lượng ---
@njit(cache=True)
def limit(x, thr, look, rel):
    """Limiter nhìn trước, không bù âm lượng."""
    n = len(x)
    need = np.empty(n)
    for i in range(n):
        p = max(abs(x[i, 0]), abs(x[i, 1]))
        need[i] = min(1.0, thr / p) if p > 0 else 1.0
    lo = need.copy()
    for i in range(n - 2, -1, -1):  # kéo mức giảm về trước `look` mẫu
        lo[i] = min(need[i], lo[i + 1] + (1.0 - lo[i + 1]) / look)
    g = 1.0
    out = np.empty_like(x)
    for i in range(n):
        g = min(lo[i], g + (1.0 - g) * rel)
        out[i] = x[i] * g
    return out


def loud(x, a, b):
    seg = x[int(a * SR):int(b * SR)]
    return pyloudnorm.Meter(SR, block_size=min(0.4, (b - a) * 0.9)).integrated_loudness(seg)
