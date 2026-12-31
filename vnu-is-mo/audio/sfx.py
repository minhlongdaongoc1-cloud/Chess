"""Sound design: every cut, step, wing and page gets its own sound, placed on the picture's own times.
   sfx.py <stems dir>  ->  <stems dir>/sfx.npy"""
import sys, os
import numpy as np
from synth import *

D = buf()
PENTA = [0, 2, 4, 7, 9]


def put(x, t, g=1.0, pan=0.0):
    place(D, x, max(0, t), g, pan)


def env(n, a, d):
    u = np.arange(n) / SR
    return np.clip(u / a, 0, 1) * np.exp(-np.maximum(u - a, 0) / d)


def move(x, p0, p1):
    p = np.linspace(p0, p1, len(x)) * .5 + .5
    return np.stack([x * np.cos(p * np.pi / 2), x * np.sin(p * np.pi / 2)], 1)


def swish(dur, pk, lo, hi, p0=-.6, p1=.6, seed=0, q=1.1, fall=4.5):
    n = int(dur * SR); u = np.linspace(0, 1, n)
    e = np.where(u < pk, (u / pk) ** 2.4, np.exp(-(u - pk) / (1.0001 - pk) * fall)) * np.clip((1 - u) * 12, 0, 1)
    f = lo * (hi / lo) ** np.where(u < pk, (u / pk) ** 1.2, 1 - .8 * (u - pk) / (1.0001 - pk))
    return move(svf(noise(n, seed + 300), f, q, 'bp') * e, p0, p1)


def tick(f=2400, d=.012):
    n = int(.05 * SR); return np.sin(2 * np.pi * f * np.arange(n) / SR) * env(n, .0004, d)


def pop(f0=420, f1=900, d=.07):
    n = int(.3 * SR); u = np.arange(n) / SR; f = f0 + (f1 - f0) * (1 - np.exp(-u / .035))
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, .002, d)


def thud(f=62, d=.16, click=.4, seed=0):
    n = int(.7 * SR); u = np.arange(n) / SR; g = f * (1 + 1.6 * np.exp(-u / .018))
    return np.tanh(1.6 * np.sin(2 * np.pi * np.cumsum(g) / SR) * env(n, .001, d)) + click * lp(noise(n, seed + 40), 1900) * env(n, .0005, .012)


def crack(d=.035, seed=0):
    n = int(.25 * SR); x = np.stack([hp(noise(n, seed + 60 + k), 1700) for k in (0, 1)], 1); return x * env(n, .0004, d)[:, None]


def grains(dur, count, make, seed, dens=lambda u: 1.0, spread=.9):
    r = np.random.default_rng(seed); out = np.zeros((int((dur + 1.2) * SR), 2)); k = 0
    while k < count:
        u = r.random()
        if r.random() > dens(u):
            continue
        x = make(r, u); i = int(u * dur * SR); p = (r.random() * 2 - 1) * spread; j = min(len(x), len(out) - i)
        out[i:i + j] += np.stack([x[:j] * np.cos((p * .5 + .5) * np.pi / 2), x[:j] * np.sin((p * .5 + .5) * np.pi / 2)], 1); k += 1
    return out


def leafgrain(r, u):
    n = int(SR * (.008 + .05 * r.random())); f = 1500 * 4 ** r.random(); return bp(r.standard_normal(n + 64), f * .7, min(f * 1.6, 15000))[:n] * np.hanning(n) * (.3 + r.random())


def ping(f, d=.35, bright=.35):
    n = int((d * 4 + .02) * SR); u = np.arange(n) / SR
    return (np.sin(2 * np.pi * f * u) + bright * np.sin(2 * np.pi * f * 2.756 * u) * np.exp(-u / (d * .4)) + .5 * bright * np.sin(2 * np.pi * f * 5.404 * u) * np.exp(-u / (d * .18))) * env(n, .001, d)


def spark(base=81, lo=0, hi=20, d=.16, up=0):
    def make(r, u):
        k = int(lo + (hi - lo) * np.clip((r.random() * (1 - abs(up)) + (u if up > 0 else 1 - u) * abs(up)), 0, .999)); return ping(m2f(base + 12 * (k // 5) + PENTA[k % 5]), d * (.5 + r.random()), .2) * (.25 + .75 * r.random() ** 2)
    return make


def flaps(k, gap=.105, seed=0, lo=140, hi=900):
    out = np.zeros(int((k * gap + .25) * SR))
    for i in range(k):
        n = int(.13 * SR); x = bp(noise(n, seed + 90 + i), lo, hi) * np.hanning(n) ** 1.5; j = int(i * gap * SR); out[j:j + n] += x * (.7 + .3 * (i % 2))
    return out


def page(seed=0):
    n = int(.16 * SR); u = np.linspace(0, 1, n); f = 1400 + 4200 * np.sin(np.pi * u) ** 2
    return svf(noise(n, seed + 130), f, .9, 'bp') * np.sin(np.pi * u ** .6) ** 1.6 * (1 + .6 * np.sin(2 * np.pi * 38 * u + seed))


def step(seed=0):
    n = int(.3 * SR); r = np.random.default_rng(seed); g = np.zeros(n)
    for _ in range(26):
        i = int(r.random() ** 1.6 * .11 * SR); m = int(.004 * SR * (1 + r.random())); g[i:i + m] += r.standard_normal(m) * np.hanning(m) * r.random()
    return thud(88, .045, .5, seed)[:n] * .9 + hp(g, 1800) * .5


def clank(f=900, seed=0):
    n = int(.4 * SR); u = np.arange(n) / SR; return sum(a * np.sin(2 * np.pi * f * k * u) * np.exp(-u / d) for k, a, d in ((1, 1, .06), (1.483, .8, .045), (2.31, .6, .05), (3.87, .5, .03), (5.12, .35, .02))) * np.clip(u / .0006, 0, 1) * .5


# ---- S1 the eye
for i in range(13):
    put(tick(2100 + 260 * (i % 3)), .12 + .028 * i, .07, -.45 + .03 * i)
put(swish(.30, .35, 500, 2600, -.2, .2, 1), T(2) - .10, .30); put(ping(2093, .5), T(2) + .03, .10, .2); put(ping(3136, .4), T(2) + .09, .07, -.2)
# the flock crossing the cornea, and the five louvres of the catch-light turning
put(move(flaps(6, .07, 22, 320, 2600), -.6, .6), T(2, 3) - .02, .20); put(swish(.60, .5, 900, 5200, -.5, .6, 23, 1.6), T(2, 3) + .02, .10)
put(ping(2637, .5), T(2, 4) + .01, .07, .1)
for i in range(5):
    put(tick(3000 + 220 * i), T(2, 4) - .03 + .035 * i, .09, -.35 + .06 * i)
put(swish(.34, .93, 260, 4600, -.95, -.1, 2), T(3) - .32, .75); put(thud(70, .12, .5, 1), T(3), .42)
put(pop(430, 860), T(3, 2), .40, .25); put(pop(560, 1180), T(3, 3), .40, .15)
# ---- S2 the flight
put(swish(1.75, .86, 130, 2600, -.1, .1, 3, 1.6, 3), T(4), .62)
for t, k, p in ((4.86, 5, -.6), (5.05, 5, .7), (5.32, 6, -.5), (6.25, 6, .3), (6.6, 6, -.3)):
    put(flaps(k, .094, int(t * 10)), t, .30, p)
n = int(2.6 * SR); u = np.linspace(0, 1, n); put(move(svf(noise(n, 71), 420 + 520 * np.sin(np.pi * u) ** 2 + 120 * np.sin(17 * u), 1.0, 'bp') * np.sin(np.pi * u) ** 1.3, .5, -.5), 6.0, .20)
# ---- S3 the run
put(grains(1.0, 420, leafgrain, 5, lambda u: np.exp(-((u - .5) / .20) ** 2)), 8.5, .50); put(swish(.9, .5, 240, 3000, .95, -.95, 6), 8.55, .50)
for i in range(4):
    put(step(i), T(7) + i * BEAT, .62, (-1) ** i * .15); put(page(i + 20) * .5, T(7) + i * BEAT + .12, .16, .3)
put(swish(.42, .35, 260, 2600, -.3, .5, 8), T(8) - .02, .50); put(flaps(4, .07, 44, 250, 1800), T(8) + .06, .30, .1); put(step(9), T(8) + .01, .6)
for i in range(3):
    put(crack(.05, i), T(8, 2 + i), .24)
# ---- S4 the drum
for i in range(3):
    put(ping(523 * (1 + .122 * i), 1.0, .8), T(9, 1 + i), .055); put(crack(.02, 10 + i), T(9, 1 + i), .10)
put(grains(.9, 60, spark(76, 0, 18, .22, -.4), 14), T(9, 4), .10)
n = int(.78 * SR); u = np.linspace(0, 1, n); gr = bp(noise(n, 81), 60, 420) * (1 + .7 * np.sign(np.sin(2 * np.pi * (14 * u + 16 * u ** 2)))) * u ** 1.4 * np.clip((1 - u) * 30, 0, 1)
put(np.stack([gr, np.roll(gr, 300)], 1), 14.24, 1.0); put(swish(.8, .95, 300, 9000, 0, 0, 12, .8), 14.22, .55)
# ---- S5 the manga
for i in range(1, 6):
    s = (-1) ** i; put(swish(.24, .55, 700, 5600, -.9 * s, .9 * s, 20 + i, 1.0, 5), T(11, 1) + i * BEAT - .115, .55); put(page(i), T(11, 1) + i * BEAT - .05, .36, .4 * s)
put(thud(54, .2, .9, 3), T(12, 2), .55); put(crack(.05, 22), T(12, 2), .30); put(crack(.02, 23), T(12, 2) + .16, .14)
put(grains(.42, 260, leafgrain, 25, lambda u: 1 - .6 * u), T(12, 4), .22); put(grains(.42, 70, spark(79, 0, 22, .09, .75), 26), T(12, 4), .13)
# ---- S6 the inventions, one per beat
put(ping(1760, .5, .6), T(13), .12); put(tick(3400, .004), T(13) - .02, .3)
for i in range(4):
    put(clank(760 + 140 * (i % 2), i), T(13, 2) + i * .0469 * 2, .17, .3 - .2 * i)
for i in range(6):
    put(pop(300 + 90 * i, 620 + 170 * i, .04), T(13, 3) + i * .055, .16, -.5 + .2 * i)
for i, f in enumerate((1319, 1976, 1568, 2637, 2093, 3136, 2349)):
    m = int(.034 * SR); put(np.sign(np.sin(2 * np.pi * f * np.arange(m) / SR)) * np.hanning(m) ** .3 * .5, T(13, 4) + i * .0469, .07, .5 - .16 * i)
put(swish(.42, .5, 300, 2400, -.8, .8, 31, 2.2), T(14) - .02, .42); put(grains(.75, 90, spark(76, 0, 20, .2, .5), 33), T(14, 2), .12); put(thud(58, .2, .3, 5), T(14, 2), .30)
# ---- S7 the world
for i in range(8):
    put(ping(m2f(83 + [0, 2, 4, 7, 9, 12, 14, 16][i]), .28, .25), T(15, 2) + i * BEAT / 2, .07, -.6 + .17 * i); put(swish(.32, .3, 900, 3800, -.2, .6 * (-1) ** i, 40 + i), T(15, 2) + i * BEAT / 2, .12)
for t, p in ((21.9, -.4), (22.6, .5), (23.2, .1)):
    put(flaps(5, .09, int(t * 9)), t, .18, p)
# ---- S8 the lake
# the falling star that becomes the dot in "7.500"
put(grains(.62, 46, spark(88, 0, 14, .16, -.5), 53, lambda u: .25 + u), T(18, 3) - .62, .24, -.2); put(swish(.62, .93, 900, 5600, .1, -.6, 54, 1.8), T(18, 3) - .58, .30)
put(ping(2349, 1.0, .3), T(18, 3), .42, -.45); put(ping(3520, .9, .25), T(18, 3.25), .20, -.25); put(pop(520, 1180), T(18, 3), .80, -.45); put(thud(96, .09, .25, 55), T(18, 3), .55, -.3)
for t, f, p in ((24.55, 380, -.4), (25.2, 460, .5), (26.4, 340, -.6), (27.35, 430, .3)):
    put(pop(f, f * 2.1, .05), t, .16, p); put(pop(f * 1.2, f * 2.7, .03), t + .09, .09, p)
put(grains(.65, 60, spark(76, 0, 18, .3, .8), 51), T(19, 4) - .3, .10); put(ping(1568, .9, .3), T(20), .10)
put(grains(1.45, 260, spark(74, 0, 24, .20, .7), 52, lambda u: .12 + .88 * u ** 2), T(20), .13); put(swish(1.5, .97, 180, 5200, -.6, .4, 53, 1.8), T(20), .34)
put(swish(1.0, .07, 260, 5200, 0, 0, 54, .8, 3.4), T(21) - .05, .66); put(grains(.7, 110, spark(79, 0, 20, .22, -.6), 55), T(21), .12)
# ---- S9 her face
put(swish(.26, .55, 900, 6400, .95, -.9, 61), T(21, 3) - .15, .62); put(swish(.30, .4, 600, 4800, .9, -.95, 62), T(21, 3) - .03, .46); put(flaps(3, .06, 63, 300, 2200), T(21, 3) - .05, .2, -.4)
put(ping(2349, .6, .4), T(21, 4), .13, -.2); put(ping(3520, .5, .3), T(21, 4) + .05, .09, .2); put(swish(.52, .88, 200, 4400, 0, 0, 64, 1.5), T(22) - .36, .60)
# ---- S10a ways to open
for k in range(1, 5):
    put(swish(.50, .70, 190 * 1.16 ** k, 4200 * 1.1 ** k, -.3 * (-1) ** k, .3 * (-1) ** k, 70 + k, 1.4, 5), T(22) + k * 2 * BEAT - .36, .70)
for i in range(6):
    put(page(30 + i), T(22) + .02 + i * .045, .34, -.6 + .24 * i)
put(tick(700, .01), T(22, 3), .5); put(clank(420, 3), T(22, 3) + .012, .22); put(thud(48, .20, .2, 6), T(22, 3) + .10, .30)
for a in (0, .28):
    put(thud(52, .11, .15, 7), T(23) + a, .62); put(thud(46, .10, .1, 8), T(23) + a + .11, .40)
put(flaps(7, .08, 80), T(23, 3), .30, -.3); put(flaps(6, .087, 81), T(23, 3) + .12, .26, .5); put(grains(.6, 50, spark(81, 0, 18, .18, .6), 82), T(24), .11)
put(swish(.62, .90, 170, 5200, 0, 0, 83, 1.4, 5), T(25) - .52, .72)
# ---- S10b the name rises
for t0, m, dt, b in ((T(25), 6, .045, 0), (T(25, 3), 4, .04, 3), (T(25, 4), 2, .05, 7)):
    for i in range(m):
        put(thud(64 + 5 * (b + i), .09, .3, i), t0 + i * dt, .30, -.5 + .2 * i)
    put(swish(.4, .25, 200, 1700, -.3, .3, 90 + b, 1.0, 5), t0 - .02, .40)
for i in range(5):
    put(flaps(8, .085 + .004 * i, 95 + i), 36.98 + i * .06, .15, -.8 + .4 * i)
put(swish(.46, .97, 160, 6200, 0, 0, 99, 1.4), T(27) - .45, .74)
# ---- S11 seven strokes
for k in range(7):
    put(crack(.05, 110 + k), T(27) + k * BEAT, .24); put(thud(56, .12, .5, 11 + k), T(27) + k * BEAT, .32)
for i in range(4):
    put(page(50 + i), T(27) + .02 + i * .04, .28, -.5 + .3 * i)
put(swish(.32, .4, 500, 4600, -.9, .9, 120), T(27, 2) - .04, .40); put(ping(2093, .4, .6), T(27, 3), .11); put(grains(.3, 30, spark(83, 0, 15, .1), 121), T(27, 3), .12)
for i in range(4):
    put(clank(700 + 120 * (i % 2), i), T(27, 4) + i * .09375, .16)
put(flaps(4, .08, 125), T(28), .34, .3); put(swish(.34, .4, 400, 3000, -.8, .8, 126, 2), T(28, 2) - .02, .30)
n = int(.26 * SR); u = np.arange(n) / SR; f = 1500 * np.exp(-u / .075) + 70; put(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.clip(u / .02, 0, 1) * np.clip((.26 - u) / .03, 0, 1), T(28, 4) - .20, .22)
put(grains(.34, 170, spark(83, 0, 20, .05, .8), 130, lambda u: u ** 2), T(28, 4) + .03, .14); put(swish(.36, .97, 300, 8000, 0, 0, 131, 1.2), T(29) - .36, .60)
# ---- S12 the mark
put(grains(1.1, 240, spark(76, 0, 25, .26, -.5), 140, lambda u: np.exp(-u * 3.2)), T(29), .14); put(swish(.62, .45, 260, 1800, .4, -.6, 141), T(29) + .38, .26)
put(swish(.9, .4, 1500, 5200, -.3, .8, 142, .8, 3), T(29) + .58, .12); put(ping(3136, .9, .3), T(29) + 1.12, .06, -.5); put(ping(4186, .7, .2), T(29) + 1.20, .05, -.4)
for i, m in enumerate((100, 97, 95)):
    put(ping(m2f(m), .8, .2), T(30, 1 + i), .05, -.3 + .3 * i)
np.save(os.path.join(sys.argv[1], 'sfx.npy'), D.astype(np.float32))
x = D[:N]; print(f'sfx peak {np.abs(x).max():.2f}  rms {rms_db(x):.1f} dB')
