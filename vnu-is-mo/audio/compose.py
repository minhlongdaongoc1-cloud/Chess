"""Original score for "MỞ": 160 BPM, 30 bars = exactly 45.000 s.

Harmony   royal-road progression (IV-V-iii-vi) in D, lifted a whole tone to E
          for the last chorus, landing through bVI-bVII-I (C-D-E).
Melody    anhemitonic five-note scale (điệu Bắc colour) carried by đàn tranh,
          supersaw and piano; the breakdown is a đàn bầu solo with slides.
Map       1 heartbeat | 2 eye opens | 5 flight | 7 run | 8.2 "TÙNG" x3 |
          9 chorus | 17 breakdown | 21 last chorus | 27 stops | 29 landing
"""
import sys, os
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from synth import *

OUT = sys.argv[1] if len(sys.argv) > 1 else 'stems'
E8 = BEAT / 2
S16 = BEAT / 4

# ---------------------------------------------------------------- harmony --
G_, A_, Fm, Bm = [59, 62, 67, 69], [57, 61, 64, 71], [57, 61, 64, 66], [57, 62, 66, 71]
Em, As, B7, B4 = [59, 62, 67, 71], [57, 62, 64, 67], [57, 63, 66, 71], [57, 64, 66, 71]
XA, XB, XG, XC = [61, 64, 69, 71], [59, 63, 66, 73], [59, 63, 66, 68], [59, 64, 68, 73]
XF, C7, D9, E9 = [61, 64, 69, 73], [60, 64, 67, 71], [62, 66, 69, 76], [59, 64, 66, 68, 71, 76]
# (bar, beat, beats, voicing, root)
CH = [
    (1, 1, 8, [62, 66, 67, 71, 74], 31), (3, 1, 4, [61, 64, 69, 71, 76], 33), (4, 1, 4, [62, 64, 67, 69, 76], 33),
    (5, 1, 4, G_, 31), (6, 1, 4, A_, 33), (7, 1, 4, Bm, 35), (8, 1, 1, As, 33),
    (9, 1, 4, G_, 31), (10, 1, 4, A_, 33), (11, 1, 4, Fm, 30), (12, 1, 4, Bm, 35),
    (13, 1, 4, G_, 31), (14, 1, 4, A_, 33), (15, 1, 2, Fm, 30), (15, 3, 2, B7, 35), (16, 1, 2, Em, 28), (16, 3, 2, As, 33),
    (17, 1, 4, [59, 62, 66, 67], 31), (18, 1, 4, Fm, 30), (19, 1, 4, [59, 62, 66, 67], 28), (20, 1, 2, B4, 35), (20, 3, 2, B7, 35),
    (21, 1, 4, XA, 33), (22, 1, 4, XB, 35), (23, 1, 4, XG, 32), (24, 1, 4, XC, 37),
    (25, 1, 4, XF, 30), (26, 1, 4, XB, 35), (27, 1, 4, C7, 36), (28, 1, 3, D9, 38), (29, 1, 8, E9, 28),
]


def chords(a, b):
    return [c for c in CH if a <= c[0] <= b]


# melody: bar -> [(eighth index, length in eighths, midi)]
MEL1 = {
    9: [(0, 3, 74), (3, 3, 71), (6, 2, 69)], 10: [(0, 3, 76), (3, 2, 74), (5, 1, 76), (6, 2, 78)],
    11: [(0, 3, 81), (3, 3, 78), (6, 2, 76)], 12: [(0, 3, 74), (3, 1, 76), (4, 4, 78)],
    13: [(0, 3, 74), (3, 3, 71), (6, 2, 74)], 14: [(0, 3, 76), (3, 3, 78), (6, 2, 81)],
    15: [(0, 3, 83), (3, 1, 81), (4, 2, 78), (6, 2, 81)], 16: [(0, 3, 83), (3, 3, 81), (6, 2, 76)],
}
MEL2 = {
    21: [(0, 3, 76), (3, 3, 73), (6, 2, 71)], 22: [(0, 3, 78), (3, 2, 76), (5, 1, 78), (6, 2, 80)],
    23: [(0, 3, 83), (3, 3, 80), (6, 2, 78)], 24: [(0, 3, 76), (3, 1, 78), (4, 4, 80)],
    25: [(0, 3, 85), (3, 3, 83), (6, 2, 80)], 26: [(0, 3, 83), (3, 3, 85), (6, 2, 88)],
    27: [(0, 2, 88), (2, 2, 86), (4, 2, 83), (6, 2, 86)], 28: [(0, 2, 86), (2, 2, 88), (4, 2, 90)],
    29: [(0, 12, 88)],
}


def mel_notes(m):
    return [(T(b) + i * E8, l * E8, n) for b, row in m.items() for i, l, n in row]


# ---------------------------------------------------------------- drums ----
def s_kick(v=1.0):
    n = int(.42 * SR); t = np.arange(n) / SR
    f = 47 + 150 * np.exp(-t / .018) + 60 * np.exp(-t / .055)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / .135)
    ck = hp(noise(n, 3), 2500) * np.exp(-t / .0035) * .55
    x = np.tanh((x + ck) * 1.9) * .9
    x[-400:] *= np.linspace(1, 0, 400)
    return x * v


def s_snare(v=1.0, seed=5):
    n = int(.42 * SR); t = np.arange(n) / SR
    body = np.sin(2 * np.pi * (188 * t + 5 * np.exp(-t / .01) * -1)) * np.exp(-t / .075) + .6 * np.sin(2 * np.pi * 331 * t) * np.exp(-t / .05)
    nz = bp(noise(n, seed), 1200, 11000) * np.exp(-t / .105) * 1.15 + bp(noise(n, seed + 1), 350, 1500) * np.exp(-t / .06) * .7
    tr = hp(noise(n, seed + 2), 3000) * np.exp(-t / .003)
    x = np.tanh((body * .85 + nz + tr * .9) * 1.35) * .85
    x[-400:] *= np.linspace(1, 0, 400)
    return x * v


def s_hat(v=1.0, open_=False, seed=9):
    n = int((.30 if open_ else .075) * SR); t = np.arange(n) / SR
    met = sum(signal.square(2 * np.pi * f * t) for f in (3170, 4210, 5310, 6620, 7930, 8840)) / 6
    x = hp(met * .5 + noise(n, seed) * .7, 7200, 4) * np.exp(-t / (.10 if open_ else .020))
    x[-100:] *= np.linspace(1, 0, 100)
    return x * v * .5


def s_clap(v=1.0, seed=21):
    n = int(.30 * SR); t = np.arange(n) / SR
    e = np.exp(-t / .085) * .7
    for d in (0, .011, .021):
        e += np.where(t >= d, np.exp(-(t - d).clip(0) / .005), 0) * .8
    return bp(noise(n, seed), 900, 7500) * e * v * .55


def s_drum(v=1.0, f0=78, dec=.85, seed=33, stick=1.0):
    """Trống trường: a big goat-skin drum, circular-membrane modes + stick."""
    n = int(1.9 * SR); t = np.arange(n) / SR
    x = np.zeros(n)
    for r, a, d in ((1, 1, 1), (1.594, .62, .6), (2.136, .42, .42), (2.296, .3, .4), (2.653, .24, .32), (2.918, .2, .28), (3.6, .13, .2), (4.23, .1, .15)):
        x += a * np.sin(2 * np.pi * (f0 * r * t + 1.15 * r * (1 - np.exp(-t / .03)))) * np.exp(-t / (dec * d))
    x += bp(noise(n, seed), 500, 4200) * np.exp(-t / .012) * 1.5 * stick + bp(noise(n, seed + 1), 120, 900) * np.exp(-t / .05) * .8
    x = np.tanh(x * 1.25) * v
    x[-2000:] *= np.linspace(1, 0, 2000)
    return x


def s_boom(v=1.0, f=36, dec=1.4):
    n = int(3.2 * SR); t = np.arange(n) / SR
    x = np.sin(2 * np.pi * np.cumsum(f + 55 * np.exp(-t / .07)) / SR) * np.exp(-t / dec)
    x += lp(noise(n, 77), 220) * np.exp(-t / .35) * 1.6
    x = np.tanh(x * 1.5) * v
    x[-2000:] *= np.linspace(1, 0, 2000)
    return x


def groove(bars, dense=False):
    """Double-time J-rock kit; returns hit lists on the 16th grid."""
    K, S, H = [], [], []
    for j, b in enumerate(bars):
        K += [(T(b) + i * S16, v) for i, v in ([(0, 1), (6, .85), (8, .95)] if j % 2 == 0 else [(0, 1), (3, .7), (8, .95), (10, .85)])]
        if dense:
            K += [(T(b) + 14 * S16, .7)]
        S += [(T(b) + 4 * S16, 1), (T(b) + 12 * S16, 1)]
        if j % 2 == 1:
            S += [(T(b) + 15 * S16, .35)]
        H += [(T(b) + i * E8, .95 if i % 2 else .7, i % 2 == 1) for i in range(8)]
        if dense:
            H += [(T(b) + (2 * i + 1) * S16, .34, False) for i in range(8)]
    return K, S, H


def drum_map():
    K, S, H = groove(range(9, 17))
    K2, S2, H2 = groove(range(21, 27), True)
    K += K2; S += S2; H += H2
    # 5-6 half time, 7-8 four on the floor under the run (footfalls)
    for b in (5, 6):
        K += [(T(b), .9), (T(b, 2.5), .55)]; S += [(T(b, 3), .62)]
        H += [(T(b) + i * E8, .55 if i % 2 else .4, False) for i in range(8)]
    for k in range(4):
        K.append((T(7) + k * BEAT, .95))
    K.append((T(8), 1))
    # accelerating snare roll across bar 7
    S += [(T(7) + i * E8, .20 + .05 * i) for i in range(4)] + [(T(7, 3) + i * S16, .38 + .055 * i) for i in range(8)]
    # stop-time bars 27-28
    for b, bt in ((27, 1), (27, 2), (27, 3), (27, 4), (28, 1), (28, 2), (28, 3)):
        K.append((T(b, bt), 1)); S.append((T(b, bt), .8))
    # fills (snare 16ths into the section changes)
    S = [s for s in S if not (T(12, 4) <= s[0] < T(13)) and not (T(16, 3.9) <= s[0] < T(17)) and not (T(26, 3.9) <= s[0] < T(27))]
    for b, a in ((12, .6), (26, .7)):
        S += [(T(b, 4) + i * S16, a + .1 * i) for i in range(4)]
    K.append((T(29), 1))
    return K, S, H


def stem_kick(_):
    d = buf()
    for t, v in drum_map()[0]:
        place(d, s_kick(v), t)
    return d


def stem_snare(_):
    d = buf()
    K, S, H = drum_map()
    for i, (t, v) in enumerate(S):
        place(d, s_snare(v, 5 + i % 7), t)
        if t >= T(21) and v > .6:
            place(d, s_clap(v, 21 + i % 5), t, .8)
    return d


def stem_hats(_):
    d = buf()
    for i, (t, v, o) in enumerate(drum_map()[2]):
        place(d, s_hat(v, o, 9 + i % 11), t, pan=.28 if i % 2 else .12)
    return d


def stem_kit(_):
    """Sampled cymbals and toms: human-sounding metal on top of the synth kit."""
    n = []
    for b in (9, 13, 17, 21, 23, 25, 27, 29):
        n.append((T(b), 1.2, 49, 118)); n.append((T(b), 1.2, 57, 96))
    for b in (10, 11, 12, 14, 15, 16, 22, 24, 26):
        n += [(T(b) + i * BEAT, .5, 51, 74) for i in range(4)]
    for bt in (2, 3, 4):
        n.append((T(27, bt), 1, 49 if bt % 2 else 57, 112))
    n += [(T(28, 1), 1, 57, 114), (T(28, 2), 1, 49, 116), (T(28, 3), 1, 55, 122)]
    for i, m in enumerate((50, 50, 48, 48, 47, 45, 43, 41)):       # tom run into the breakdown
        n.append((T(16, 3) + i * S16, .3, m, 84 + 5 * i))
    for i, m in enumerate((50, 48, 45, 41)):
        n.append((T(12, 4) + i * S16, .3, m, 96 + 6 * i)); n.append((T(26, 4) + i * S16, .3, m, 100 + 6 * i))
    return sf_render(n, drums=True, gain=.55)


def stem_trong(_):
    """School drum: heartbeats, the three TÙNG, and stop-time weight."""
    d = buf()
    for t, v in ((T(1), .50), (T(1, 1.62), .32), (T(1, 3), .56), (T(1, 3.62), .36)):
        place(d, lp(s_drum(v, 52, .30, 40, .15), 260), t)
    place(d, s_drum(.80, 74, .85, 33), T(8, 2)); place(d, s_drum(.92, 72, .9, 34), T(8, 3)); place(d, s_drum(1.12, 70, 1.0, 35), T(8, 4))
    for b in (9, 11, 13, 15, 21, 23, 25):
        place(d, s_drum(.55, 66, .7, 36 + b), T(b))
    for i, (b, bt) in enumerate(((27, 1), (27, 2), (27, 3), (27, 4), (28, 1), (28, 2), (28, 3))):
        place(d, s_drum(.72 + .05 * i, 72 + i * 1.5, .5, 50 + i), T(b, bt))
    place(d, s_drum(1.0, 66, 1.1, 61), T(29))
    for i in range(4):                                             # soft heartbeats return in the breakdown
        place(d, lp(s_drum(.30, 52, .3, 70 + i, .1), 240), T(17 + i)); place(d, lp(s_drum(.2, 52, .3, 80 + i, .1), 240), T(17 + i, 1.62))
    return d


# ---------------------------------------------------------------- low end --
def stem_bass(_):
    d = buf()

    def note(t, dur, m, v, drive=1.6, cut=1100):
        n = int(dur * SR); f = m2f(m); tt = np.arange(n) / SR
        x = saw(f, n, .1) * .5 + saw(f * 1.004, n, .6) * .4 + np.sin(2 * np.pi * f * tt) * .9
        x = svf(x, 180 + cut * np.exp(-tt / .11), 1.1)
        x = np.tanh(x * drive) * env_adsr(n, .003, .12, .78, .025)
        place(d, x, t, v)
    for b, bt, L, v, r in CH:
        if b in (5, 6):
            note(T(b, bt), BEAT * 2.4, r + 12, .62, 1.2, 700); note(T(b, 3.5), BEAT * .5, r + 12, .5); note(T(b, 4), BEAT * .95, r + 19, .5)
        elif b == 7:
            for i in range(8):
                note(T(b) + i * E8, E8 * .86, r + (12 if i % 2 else 0), .5 + .03 * i, 1.6, 700 + 160 * i)
        elif b == 8:
            note(T(8), BEAT * .8, r, .85)
        elif 9 <= b <= 16 or 21 <= b <= 26:
            for i in range(int(L * 2)):
                note(T(b, bt) + i * E8, E8 * .9, r + (12 if i % 8 in (3, 6) else 0), .92 if i % 2 == 0 else .8, 1.9, 1500)
        elif b in (17, 18, 19, 20):
            note(T(b, bt), BEAT * L * .98, r + 12, .34, .9, 160)
        elif b in (27, 28):
            for i in range(int(L)):
                note(T(b, bt) + i * BEAT, BEAT * .72, r - (12 if r > 34 else 0), 1.0, 2.0, 1700)
        elif b == 29:
            note(T(29), BAR * 1.75, r, .9, 1.5, 600)
    x = d.mean(1, keepdims=True)
    return np.repeat(hp(x, 32), 2, 1)


# ---------------------------------------------------------------- synths ---
def stem_saws(_):
    d = buf()
    for b, bt, L, v, r in CH:
        if b == 7 or b == 8:
            dur, g = BEAT * L, .55
        elif 9 <= b <= 16:
            dur, g = BEAT * L, .8
        elif 21 <= b <= 26:
            dur, g = BEAT * L, .9
        elif b in (27, 28):
            for i in range(int(L)):
                n = int(BEAT * .78 * SR)
                for k, m in enumerate(v + [r + 12]):
                    place(d, supersaw(m2f(m), n, .17, seed=b * 100 + i * 10 + k) * env_adsr(n, .002, .12, .7, .05)[:, None], T(b, bt) + i * BEAT, .95)
            continue
        elif b == 29:
            dur, g = BAR * 1.9, .8
        else:
            continue
        n = int(dur * SR)
        for k, m in enumerate(v + [r + 12, r + 24]):
            e = env_adsr(n, .006, .3, .85, .06) if b != 29 else env_adsr(n, .004, .9, .35, 1.6)
            place(d, supersaw(m2f(m), n, .15, seed=b * 50 + int(bt) * 9 + k) * e[:, None], T(b, bt), g)
    t = np.arange(len(d)) / SR
    fc = np.interp(t, [T(7), T(8), T(8, 2), T(9), T(9, 1.5), T(12), T(16, 3), T(17), T(21), T(21, 1.5), T(27), T(29), T(30)],
                   [420, 2600, 3200, 9500, 6800, 6000, 9000, 9000, 11000, 8000, 11500, 7000, 1500])
    return hp(svf(d, fc, .72), 210)


def stem_lead(_):
    d = buf()
    for t, dur, m in mel_notes(MEL1) + mel_notes(MEL2):
        n = int((dur + .05) * SR); tt = np.arange(n) / SR
        vib = 2 ** ((.10 * np.sin(2 * np.pi * 5.8 * tt) * np.clip((tt - .16) / .15, 0, 1)) / 12)
        gl = 2 ** (-.7 * np.exp(-tt / .012) / 12)
        e = env_adsr(n, .004, .16, .72, .05) if t < T(29) - .01 else env_adsr(n, .004, 1.0, .3, 1.2)
        x = supersaw(1, n, .07, .5, int(t * 100) % 9999) * 0
        f = m2f(m) * vib * gl
        for o, p, a in ((-.07, -.5, .8), (0, 0, 1), (.075, .5, .8)):
            s = saw(f * 2 ** (o / 12), n, (o * 7) % 1) * a
            x[:, 0] += s * np.cos((p + 1) * np.pi / 4); x[:, 1] += s * np.sin((p + 1) * np.pi / 4)
        sq = np.sign(np.sin(2 * np.pi * np.cumsum(f / 2) / SR)) * .35
        x += sq[:, None]
        place(d, x * e[:, None], t, .30)
        if t >= T(25) - .01:                                       # octave shine for the climb
            place(d, saw(f * 2, n, .3) * e, t, .085, .2)
    return hp(lp(d, 9000), 260)


def stem_gtr(_):
    """Double-tracked power chords: plucked-string model into a clipped amp."""
    out = buf()
    for side, pan in ((0, -.88), (1, .88)):
        dry = np.zeros(N + TAIL)
        r = np.random.default_rng(100 + side)

        def strum(t, dur, root, v, mute=False):
            j = r.uniform(-.006, .006) + .004 * side
            for k, iv in enumerate((0, 7, 12)):
                f = m2f(root + iv) * 2 ** (r.uniform(-.06, .06) / 12)
                y = pluck(f, dur, .82, .16 if mute else 2.6, .11, int(r.integers(1e6)))
                i = int((t + j + k * .0035) * SR)
                if i >= 0:
                    dry[i:i + len(y)] += y[:len(dry) - i] * v * (1 - .12 * k)
        for b, bt, L, v, rt in CH:
            rt = rt + 12 if rt < 36 else rt
            if b == 7:
                for i in range(8):
                    strum(T(b) + i * E8, E8 * .95, rt, .55 + .05 * i, True)
            elif 9 <= b <= 16 or 21 <= b <= 26:
                hits = [(0, 3), (3, 3), (6, 2)] if L == 4 else [(0, 3), (3, 1)]
                for i, l in hits:
                    strum(T(b, bt) + i * E8, l * E8 * .97, rt, 1)
            elif b in (27, 28):
                for i in range(int(L)):
                    strum(T(b, bt) + i * BEAT, BEAT * .75, rt, 1.05)
            elif b == 29:
                strum(T(29), BAR * 1.8, rt + 12, 1.0)
        x = hp(dry, 130)
        x = peak(x, 900, .8, 7)
        x = np.tanh(x * 9.0) * .75 + np.tanh(x * 2.2) * .25          # two gain stages
        x = hp(lp(lp(x, 5200, 4), 7000), 95)                         # 4x12 cabinet, roughly
        x = peak(peak(x, 2600, 1.0, 4), 420, 1.0, -4)
        e = np.abs(dry); e = signal.sosfilt(signal.butter(1, 18, fs=SR, output='sos'), e)
        x *= np.clip(e * 14, 0, 1)
        out += np.stack([x * np.cos((pan + 1) * np.pi / 4), x * np.sin((pan + 1) * np.pi / 4)], 1)
    return out * .5


# ---------------------------------------------------------------- Vietnam --
def tranh_note(d, t, dur, m, v, seed, orn=True, pan=-.2):
    """Đàn tranh: bright steel string, scooped attack, left-hand 'nhấn' vibrato."""
    if orn and dur > .3:
        tt = np.linspace(0, dur + .9, 220)
        b = -1.1 * np.exp(-tt / .022) + .22 * np.sin(2 * np.pi * 6.0 * tt) * np.clip((tt - .13) / .12, 0, 1) * np.exp(-tt / .9)
        bend = (tt, b)
    else:
        bend = None
    y = pluck(m2f(m), dur + .9, .93, 1.5, .09, seed, bend)
    y = peak(peak(peak(y, 420, 2, 3), 1150, 2, 3), 3200, 1.2, 4)
    place(d, y, t, v, pan)


def gliss(d, t0, t1, lo, hi, v0, v1, scale=(0, 2, 4, 7, 9), root=62, up=True, seed=0, pan=(-.5, .5)):
    """The signature 'á' sweep across the open strings."""
    ns = [m for m in range(lo, hi + 1) if (m - root) % 12 in scale]
    ns = ns if up else ns[::-1]
    for i, m in enumerate(ns):
        u = i / max(1, len(ns) - 1)
        tranh_note(d, t0 + (t1 - t0) * (u ** .92), .25, m, v0 + (v1 - v0) * u, seed + i, False, pan[0] + (pan[1] - pan[0]) * u)


def stem_tranh(_):
    d = buf()
    gliss(d, T(2) - .02, T(2, 2.6), 62, 98, .40, .30, seed=10)
    for i, (t, m) in enumerate(((T(2, 3), 86), (T(3, 1), 83), (T(3, 2.5), 81), (T(3, 4), 83))):
        tranh_note(d, t, .6, m, .34, 40 + i)
    gliss(d, T(4, 2), T(4, 4), 57, 100, .25, .62, seed=60)
    for i, (b, e, m) in enumerate(((5, 0, 81), (5, 1, 83), (5, 3, 86), (5, 6, 83), (6, 0, 88), (6, 3, 86), (6, 4, 83), (6, 6, 81), (6, 7, 83))):
        tranh_note(d, T(b) + e * E8, .5, m, .42, 90 + i, pan=.25)
    k = 0
    for t, dur, m in mel_notes(MEL1) + mel_notes(MEL2):
        k += 1
        tranh_note(d, t, dur, m + (12 if m < 76 else 0), .62, 200 + k)
        if t >= T(21):
            tranh_note(d, t + .004, dur, m, .4, 500 + k, pan=.3)
        if dur >= 3 * E8 - .01 and t < T(29) - .01:                # quick re-plucks (gẩy) fill the long notes
            for j in (4, 5):
                tranh_note(d, t + j * S16, .12, m + (12 if m < 76 else 0), .26, 900 + k * 3 + j, False)
    gliss(d, T(16, 4), T(17), 62, 98, .35, .6, seed=1200)
    gliss(d, T(20, 4), T(21), 64, 100, .3, .7, root=64, seed=1300)
    gliss(d, T(29, 1.02), T(29, 3.2), 64, 100, .62, .3, root=64, seed=1400)
    gliss(d, T(29, 4), T(30, 3), 64, 93, .20, .07, root=64, up=False, seed=1500, pan=(.5, -.5))
    return hp(d, 240)


def stem_bau(_):
    """Đàn bầu: one string, harmonics only; pitch is bent by the whip rod."""
    d = buf()
    # (start beat from bar 17, length, midi, slide-from)
    line = [(0, 3, 69, 66), (3, 1, 71, 69), (4, 2, 69, 71), (6, 1, 66, 69), (7, 1, 64, 66),
            (8, .5, 62, 64), (8.5, .5, 64, 62), (9, 2, 71, 66), (11, 1, 74, 71), (12, 2, 76, 74), (14, 2, 75, 76)]
    n = int(16.6 * BEAT * SR); t = np.arange(n) / SR
    p = np.full(n, 69.0); a = np.zeros(n)
    for s, L, m, fr in line:
        i0, i1 = int(s * BEAT * SR), min(n, int((s + L) * BEAT * SR))
        u = (np.arange(i0, n) - i0) / SR
        g = 1 - np.exp(-(u / .075) ** 1.6)
        p[i0:] = fr + (m - fr) * g
        p[i0:] += .30 * np.sin(2 * np.pi * 5.4 * u) * np.clip((u - .28) / .3, 0, 1)
        a[i0:] = np.maximum(a[i0:] * np.exp(-u / .03), (1 - np.exp(-u / .004)) * np.exp(-u / (1.15 if L > 1 else .7)))
    a *= np.interp(t, [0, 15.8 * BEAT, 16.5 * BEAT], [1, 1, 0])
    ph = 2 * np.pi * np.cumsum(m2f(p)) / SR
    x = np.sin(ph) + .42 * np.sin(2 * ph + .3) * a ** .5 + .20 * np.sin(3 * ph) * a + .09 * np.sin(4 * ph) * a ** 1.5 + .05 * np.sin(5 * ph) * a ** 2
    pk = bp(noise(n, 4), 1500, 5000) * 0
    for s, L, m, fr in line:
        i0 = int(s * BEAT * SR); k = np.arange(min(2400, n - i0))
        pk[i0:i0 + len(k)] += bp(noise(2400, int(s * 10)), 1200, 4800)[:len(k)] * np.exp(-k / 260) * .10
    place(d, x * a * .5 + pk, T(17), 1.0)
    return hp(d, 180)


# ---------------------------------------------------------------- keys -----
def stem_piano(_):
    n = []
    # leitmotif, sparse, under the closed and opening eye
    for t, m, v, L in ((T(1, 2), 86, 38, 2), (T(1, 4), 81, 34, 2), (T(2), 43, 62, 4), (T(2), 55, 56, 4), (T(2), 86, 66, 1.5), (T(2, 2.5), 83, 56, 1.5), (T(2, 4), 81, 52, 1.5),
                       (T(3), 45, 62, 4), (T(3), 57, 54, 4), (T(3), 88, 68, 1.5), (T(3, 2.5), 86, 58, 1), (T(3, 3.5), 88, 60, .5), (T(3, 4), 90, 66, 1.5)):
        n.append((t, L * BEAT, m, min(127, v * 1.25)))
    for i, m in enumerate((69, 74, 76, 79, 81, 86, 88, 91, 93, 98, 100, 103)):   # bar 4 climb, stops before the drop-in
        n.append((T(4) + i * S16, S16 * 1.5, m, 50 + 4 * i))
    for b, bt, L, v, r in CH:
        t = T(b, bt)
        if b in (5, 6):
            arp = [r + 12, v[0], v[1], v[2], v[3], v[2] + 12 if v[2] < 70 else v[2], v[3], v[1]]
            n += [(t + i * E8, E8 * 1.8, m, 70 + (8 if i % 2 == 0 else 0)) for i, m in enumerate(arp)]
            n += [(t, BEAT * 3, r, 76)]
        elif b == 7:
            n += [(t + i * BEAT, BEAT * .8, m, 72 + 7 * i) for i in range(4) for m in v]
        elif b == 8:
            n += [(t, BEAT * .8, m, 104) for m in v + [r + 12, r]]
        elif 9 <= b <= 16 or 21 <= b <= 26:
            for i, l in ([(0, 3), (3, 3), (6, 2)] if L == 4 else [(0, 3), (3, 1)]):
                n += [(t + i * E8, l * E8 * .9, m + 12, 88) for m in v] + [(t + i * E8, l * E8 * .9, r + 12, 92)]
        elif b in (17, 18, 19, 20):
            seq = [r + 12, r + 19, v[1], v[2], v[3], v[2], v[1], v[0]] if L == 4 else [r + 12, r + 19, v[1], v[2]]
            n += [(t + i * E8, BEAT * 2, m, 54 + (8 if i == 0 else 0) + (3 if i % 2 == 0 else 0)) for i, m in enumerate(seq)]
        elif b in (27, 28):
            for i in range(int(L)):
                n += [(t + i * BEAT, BEAT * .7, m + 12, 108) for m in v] + [(t + i * BEAT, BEAT * .7, r, 110), (t + i * BEAT, BEAT * .7, r + 12, 104)]
        elif b == 29:
            n += [(t, BAR * 1.95, m, 104) for m in (28, 40, 52, 59, 64, 68, 71, 76, 80, 83, 88)]
    for t, dur, m in mel_notes(MEL1) + mel_notes(MEL2):
        if t < T(27):
            n += [(t, dur * .92, m, 98), (t, dur * .92, m + 12, 90)]
    # last word: the leitmotif's first three notes, alone
    n += [(T(30), BEAT * 2, 88, 54), (T(30, 2), BEAT * 2, 85, 48), (T(30, 3), BEAT * 2, 83, 46)]
    cc = [(T(17) + i * BAR, 64, 127) for i in range(4)] + [(T(18) - .03 + i * BAR, 64, 0) for i in range(4)]
    cc += [(T(2) - .01, 64, 127), (T(3) - .03, 64, 0), (T(3) + .01, 64, 127), (T(4) - .03, 64, 0), (T(29) + .01, 64, 127)]
    return sf_render(n, 0, font=SF3, gain=.55, cc=cc)


def stem_strings(_):
    n, cc = [], []
    for b, bt, L, v, r in CH:
        t, d = T(b, bt), BEAT * L
        if b in (3, 4):
            n += [(t, d * 1.0, m, 62) for m in v]
        elif b in (5, 6):
            n += [(t, d, m + 12, 78) for m in v[1:]] + [(t, d, r + 12, 70)]
        elif b == 7:
            n += [(t, d, m + 12, 86) for m in v]
        elif 9 <= b <= 16:
            n += [(t, d, m + 12, 84) for m in v[-3:]]
        elif b in (17, 18, 19, 20):
            n += [(t, d, m, 58) for m in v]
        elif 21 <= b <= 26:
            n += [(t, d, m + 12, 96) for m in v] + [(t, d, r + 12, 84)]
        elif b in (27, 28):
            n += [(t + i * BEAT, BEAT * .8, m + 12, 116) for i in range(int(L)) for m in v]
        elif b == 29:
            n += [(t, BAR * 1.7, m, 108) for m in (52, 59, 64, 68, 71, 76, 80, 83, 88)]
    # high counter-line that answers the tune in the last chorus
    for b, e, l, m in ((21, 0, 4, 85), (21, 4, 4, 83), (22, 0, 4, 83), (22, 4, 4, 87), (23, 0, 6, 90), (23, 6, 2, 87), (24, 0, 4, 88), (24, 4, 4, 85),
                       (25, 0, 4, 81), (25, 4, 4, 85), (26, 0, 4, 87), (26, 4, 4, 90)):
        n.append((T(b) + e * E8, l * E8, m, 108))
    cc += [(T(3), 11, 40)] + [(T(4) + i * S16, 11, 40 + 5.4 * i) for i in range(16)] + [(T(5), 11, 104), (T(7), 11, 88)] + [(T(7) + i * E8, 11, 88 + 5 * i) for i in range(8)]
    cc += [(T(9), 11, 108), (T(17), 11, 60)] + [(T(17) + i * BEAT, 11, 58 + 3.2 * i) for i in range(16)] + [(T(21), 11, 118), (T(29), 11, 120)] + [(T(29, 2) + i * BEAT / 2, 11, 118 - 7 * i) for i in range(13)]
    return sf_render(n, 48, font=SF3, gain=.5, cc=cc)


def stem_choir(_):
    n = []
    for b, bt, L, v, r in CH:
        if b in (1, 3):
            n += [(T(b, bt), BEAT * L, m, 50) for m in v]
        elif 17 <= b <= 20:
            n += [(T(b, bt), BEAT * L, m, 48) for m in v]
        elif 21 <= b <= 26:
            n += [(T(b, bt), BEAT * L, m, 92) for m in v]
        elif b in (27, 28):
            n += [(T(b, bt) + i * BEAT, BEAT * .85, m, 112) for i in range(int(L)) for m in v + [v[0] + 12]]
        elif b == 29:
            n += [(T(29), BAR * 1.6, m, 104) for m in (59, 64, 68, 71, 76)]
    cc = [(0, 11, 30)] + [(i * BEAT, 11, 30 + 6 * i) for i in range(10)] + [(T(17), 11, 70), (T(21), 11, 112)] + [(T(29, 2) + i * BEAT / 2, 11, 112 - 8 * i) for i in range(13)]
    return sf_render(n, 52, font=SF3, gain=.5, cc=cc)


def stem_bells(_):
    """Glockenspiel + celesta sparkle on turning points."""
    n = [(T(2) + i * .028, 1.6, m, 92 - 5 * i) for i, m in enumerate((79, 83, 86, 90, 93, 98))]
    n += [(T(17) + i * BEAT * 1.5, 1.2, m, 44) for i, m in enumerate((98, 93, 90, 95, 88, 93, 86, 90, 95, 99))]
    for b in (9, 13):
        n += [(T(b), 1, 98, 84), (T(b), 1, 90, 80)]
    for t, dur, m in mel_notes(MEL2):
        n.append((t, dur, min(m + 12, 100), 80))
    n += [(T(29) + i * .03, 2.4, m, 96 - 5 * i) for i, m in enumerate((76, 80, 83, 88, 92, 95, 100))]
    return sf_render(n, 9, font=SF3, gain=.5) + .7 * sf_render(n, 8, font=SF3, gain=.5)


def stem_arp(_):
    """Sixteenth-note glass pluck that opens slowly with the eye and keeps the film breathing."""
    d = buf()
    k = 0
    for b, bt, L, v, r in CH:
        if b == 1 or b == 8 or b in (27, 28):
            continue
        if b == 29:
            L = 6
        base = [m + 12 for m in v[:4]]
        pat = [base[0], base[2], base[1], base[3], base[2], base[0] + 12, base[3], base[1] + 12]
        for i in range(int(L * 4)):
            t0 = T(b, bt) + i * S16
            pos = t0 / BAR + 1
            cut = np.interp(pos, [2, 4, 5, 5.01, 8, 9, 17, 17.01, 20, 21, 29, 30.5], [700, 2300, 5200, 2600, 5200, 5200, 5200, 900, 2400, 6200, 5200, 900])
            v0 = np.interp(pos, [2, 3, 5, 9, 17, 17.01, 20.9, 21, 29, 30.5], [.25, .6, 1, .9, .9, .42, .8, 1, .9, 0]) * (1 if i % 4 == 0 else .72 if i % 2 == 0 else .55)
            n = int(.34 * SR); tt = np.arange(n) / SR; f = m2f(pat[i % 8])
            x = saw(f, n, .3) * .6 + np.sign(np.sin(2 * np.pi * f * 1.003 * tt)) * .3 + np.sin(4 * np.pi * f * tt) * .25
            x = svf(x, 260 + cut * np.exp(-tt / .055), 1.5) * env_adsr(n, .0015, .10, .22, .14)
            place(d, x, t0, v0 * .5, -.55 if k % 2 else .55)
            k += 1
    return hp(d, 320)


# ---------------------------------------------------------------- effects --
def riser(dur, f0, f1, seed=0, curve=2.2):
    n = int(dur * SR); u = np.linspace(0, 1, n)
    x = noise(n, seed)
    y = np.stack([svf(noise(n, seed + k), f0 * (f1 / f0) ** (u ** 1.3), 1.6, 'bp') for k in (1, 2)], 1)
    tone = saw(110 * 2 ** (u * 2.0), n, .2) * .10 + saw(110.7 * 2 ** (u * 2.0), n, .7) * .10
    y += svf(tone, 300 + 7000 * u ** 2, .9)[:, None] * .9
    return y * (u ** curve)[:, None]


def whoosh(dur, peak_at=.6, lo=300, hi=5200, seed=0):
    n = int(dur * SR); u = np.linspace(0, 1, n)
    e = np.where(u < peak_at, (u / peak_at) ** 2.2, np.exp(-(u - peak_at) / (1 - peak_at) * 4.2))
    f = lo * (hi / lo) ** np.where(u < peak_at, u / peak_at, 1 - .7 * (u - peak_at) / (1 - peak_at))
    a = svf(noise(n, seed + 11), f, 1.2, 'bp'); b = svf(noise(n, seed + 12), f, 1.2, 'bp')
    p = np.clip(u * 1.6 - .3, 0, 1)
    return np.stack([a * np.cos(p * np.pi / 2) + b * .3, a * np.sin(p * np.pi / 2) + b * .3], 1) * e[:, None]


def rev_swell(dur, seed=0, f=2600):
    n = int(dur * SR); u = np.linspace(0, 1, n)
    x = np.stack([bp(noise(n, seed + 20 + k), 500, 9000) for k in range(2)], 1)
    return x * (np.exp((u - 1) * 5.2) - np.exp(-5.2))[:, None]


def stem_fx(_):
    d = buf()
    place(d, s_boom(.55, 38, 1.0), 0.0)
    place(d, rev_swell(1.15, 1), T(2) - 1.15, .30)
    place(d, s_boom(.75, 34, 1.3), T(2))
    place(d, riser(BAR * .94, 260, 7800, 3), T(4), .42)
    place(d, whoosh(1.1, .5, 220, 6000, 5), T(5) - .55, .55)
    place(d, s_boom(.75, 38, 1.0), T(5))
    place(d, riser(BAR + BEAT, 320, 9500, 6, 1.7), T(7), .42)
    place(d, s_boom(1.0, 33, 1.5), T(9))
    for b in (11, 13, 15):                                         # scene turns inside the chorus
        place(d, whoosh(.62, .62, 400, 7000, b), T(b) - .384, .5)
    place(d, rev_swell(.9, 5), T(17) - .9, .32)
    place(d, s_boom(.6, 36, 2.0), T(17))
    place(d, riser(BAR * 1.0, 240, 9800, 8, 2.6), T(20), .48)
    place(d, s_boom(1.0, 34, 1.5), T(21))
    for b in (23, 25):
        place(d, whoosh(.62, .62, 400, 7400, b), T(b) - .384, .45)
    place(d, rev_swell(BEAT * .98, 9), T(28, 4), .62)
    place(d, s_boom(1.15, 31, 2.0), T(29))
    # air: a quiet breath of wind / cicadas outside the window, then over the lake
    n = N + TAIL; t = np.arange(n) / SR
    air = np.stack([lp(bp(noise(n, 300 + k), 200, 1800), 1500) for k in range(2)], 1) * (.5 + .5 * np.sin(2 * np.pi * .23 * t + 1))[:, None]
    ge = np.interp(t, [0, .4, T(4), T(5), T(7), T(8, 2), T(9), T(17), T(18), T(20), T(21), T(30), 45], [.03, .05, .06, .10, .08, .05, 0, 0, .07, .06, 0, .02, 0])
    d += air * ge[:, None]
    ci = bp(noise(n, 310), 4300, 6200) * (.55 + .45 * signal.sawtooth(2 * np.pi * 17 * t, .5)) * (.6 + .4 * np.sin(2 * np.pi * .8 * t))
    ce = np.interp(t, [0, T(4, 4), T(5), T(6, 3), T(7, 2)], [.010, .010, .055, .055, 0], right=0)
    place(d, ci * ce, 0, 1, .4)
    cr = np.sin(2 * np.pi * 4350 * t) * (signal.square(2 * np.pi * 28 * t, .4) * .5 + .5) * (np.sin(2 * np.pi * 1.35 * t) > .1)
    place(d, bp(cr, 3500, 5500) * np.interp(t, [T(17), T(18), T(20), T(20, 3)], [0, .018, .018, 0], left=0, right=0), 0, 1, -.5)
    return d


STEMS = {k[5:]: v for k, v in list(globals().items()) if k.startswith('stem_')}


def run(name):
    y = STEMS[name](0).astype(np.float32)
    np.save(os.path.join(OUT, name + '.npy'), y)
    return name, rms_db(y[:N]), float(np.abs(y).max())


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    only = sys.argv[2].split(',') if len(sys.argv) > 2 else list(STEMS)
    order = sorted(only, key=lambda k: k not in ('gtr', 'tranh', 'saws', 'lead'))
    with ProcessPoolExecutor(4) as ex:
        for n, r, p in ex.map(run, order):
            print(f'{n:9s} rms {r:6.1f} dB  peak {p:5.2f}')
    import json
    K, S, H = drum_map()
    json.dump({'bpm': BPM, 'bar': BAR, 'dur': DUR, 'kick': sorted(K), 'snare': sorted(S),
               'mel': sorted(mel_notes(MEL1) + mel_notes(MEL2))}, open(os.path.join(OUT, 'map.json'), 'w'))
