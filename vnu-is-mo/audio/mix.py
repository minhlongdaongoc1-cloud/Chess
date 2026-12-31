"""Balance, space, side-chain and master. Levels are set by K-weighted loudness."""
import sys, os, json
import numpy as np
from concurrent.futures import ThreadPoolExecutor
from pedalboard import Pedalboard, Compressor, HighShelfFilter, LowShelfFilter, HighpassFilter
import soundfile as sf
from synth import *

S = sys.argv[1]
OUT = sys.argv[2]
LOUD = float(sys.argv[3]) if len(sys.argv) > 3 else -12.3     # chorus 2; the whole film then sits at -14 LUFS
MAP = json.load(open(os.path.join(S, 'map.json')))


def kw(x):
    """BS.1770 K-weighting at 48 kHz."""
    y = signal.lfilter([1.53512485958697, -2.69169618940638, 1.19839281085285], [1, -1.69065929318241, 0.73248077421585], x, axis=0)
    return signal.lfilter([1, -2, 1], [1, -1.99004745483398, 0.99007225036621], y, axis=0)


def lufs(x, a, b):
    y = kw(x)[int(a * SR):int(b * SR)]
    return -0.691 + 10 * np.log10((y ** 2).mean(0).sum() + 1e-12)


# stem: (target LUFS, window bars, reverb send, delay send, side-chain depth)
CH1, CH2, BRK, INT = (9, 17), (21, 27), (17, 21), (2, 5)
PLAN = {
    'kick':    (-14.6, CH1, .00, 0, 0),    'snare':  (-16.6, CH1, .10, 0, 0),
    'hats':    (-30.5, CH1, .03, 0, 0),    'kit':    (-25.5, CH1, .12, 0, 0),
    'trong':   (-21.5, CH1, .22, 0, 0),    'bass':   (-14.2, CH1, .00, 0, .55),
    'saws':    (-18.2, CH1, .16, 0, .50),  'gtr':    (-18.2, CH1, .06, 0, .22),
    'lead':    (-16.8, CH1, .20, .16, .12), 'tranh': (-18.6, CH1, .24, .16, .06),
    'bau':     (-17.6, BRK, .42, .20, 0),  'piano':  (-20.0, CH1, .20, .05, .15),
    'strings': (-21.0, CH1, .30, 0, .30),  'choir':  (-22.5, CH2, .40, 0, .30),
    'bells':   (-26.0, CH2, .45, .10, 0),  'fx':     (None, None, .18, 0, 0),
}
# section rides in dB, (bar, dB) breakpoints
RIDE = {
    'piano':   [(1, 9), (4, 9.5), (5, 5), (7, 3), (8.3, 3), (9, 0), (17, 7.5), (21, .5), (27, 0), (29, 1), (30, 5)],
    'strings': [(1, 2), (5, 1.5), (7, 2), (9, 0), (17, 5), (20, 7), (21, 1.0), (27, 1.5), (31, 1)],
    'tranh':   [(1, 1), (5, 0), (9, 0), (21, .3), (31, -1)],
    'choir':   [(1, 6), (5, 0), (17, 5), (21, 0), (31, 0)],
    'bells':   [(1, 6), (5, 0), (9, 4), (17, 9), (21, 0), (31, 1)],
    'arp':     [(1, 7), (4, 9), (5, 4), (9, 0), (16.9, 0), (17, 7), (20, 8), (21, 0), (29, 3), (31, 3)],
    'saws':    [(1, -1), (8.3, 1), (9, 0), (21, .4), (27, 1), (31, -.5)],
    'bass':    [(1, 0), (5, 1.5), (9, 0), (17, 2), (21, 0), (31, 0)],
    'kick':    [(1, 0), (5, -2.5), (7, -1.5), (9, 0), (31, .3)],
    'trong':   [(1, 3), (4, 3), (8.2, 6.0), (8.99, 6.0), (9, 0), (27, 3), (31, 3)],
    'fx':      [(1, -7.5), (4.9, -7.5), (5, -9), (9, -8.5), (17, -8), (21, -8.5), (29, -7.5), (31, -8)],
}
t = np.arange(N + TAIL) / SR

duck = np.zeros(N + TAIL)
keys = [k for k, v in MAP['kick'] if v > .8] + [T(b, q) for b in list(range(9, 17)) + list(range(21, 27)) for q in (1, 2, 3, 4)]
for k in keys:
    i = int(k * SR); L = int(.36 * SR); u = np.arange(L) / SR
    e = np.exp(-u / .095) * np.clip(u / .003, 0, 1)
    seg = duck[i:i + L]; np.maximum(seg, e[:len(seg)], out=seg)

IR_H = make_ir(2.1, .024, 7200, 230, 5)
IR_L = make_ir(4.6, .040, 6200, 240, 9, build=.05)
IR_R = make_ir(.42, .006, 8000, 260, 7, .8)


def pingpong(x, d=3 * BEAT / 4, fb=.42, n=5):
    m = bp(x.mean(1), 380, 5200)
    o = np.zeros_like(x)
    for i in range(1, n + 1):
        k = int(d * i * SR)
        o[k:, i % 2] += m[:-k] * fb ** (i - 1)
    return o


def prep(name):
    x = np.load(os.path.join(S, name + '.npy')).astype(np.float64)
    tgt, win, rv, dl, sc = PLAN[name]
    if name in ('piano', 'strings', 'choir', 'bells', 'kit'):
        x = hp(x, {'piano': 85, 'strings': 170, 'choir': 200, 'bells': 600, 'kit': 180}[name])
    if name == 'piano':
        x = shelf(peak(x, 330, 1, -3), 5200, 4.0)
    if name == 'strings':
        x = shelf(x, 6000, 3)
    if name == 'gtr':
        x = shelf(peak(x, 1800, .7, -2), 240, 3.5, 'low')
    if name == 'bass':
        x = peak(peak(x, 118, .9, 3.5), 700, 1, 2)
    if name == 'saws':
        x = shelf(shelf(x, 330, 3, 'low'), 7000, -1.5)
    if name == 'lead':
        x = peak(shelf(x, 6500, -2), 2600, .8, -1.5)
    if name == 'snare':
        x = Compressor(-20, 3, 6, 80)(x.astype(np.float32).T, SR).T.astype(np.float64)
    if tgt is not None:
        x = x * 10 ** ((tgt - lufs(x, T(win[0]), T(win[1]))) / 20)
    if name in RIDE:
        b, g = zip(*RIDE[name])
        x = x * 10 ** (np.interp(t, [T(int(q)) + (q % 1) * BAR for q in b], g) / 20)[:, None]
    x = x * (1 - sc * duck)[:, None]
    return name, x, x * rv, x * dl


with ThreadPoolExecutor(4) as ex:
    parts = list(ex.map(prep, PLAN))
stems = {n: x for n, x, _, _ in parts}
# full stop for the three TÙNG, and the held breath before the landing
cut = np.interp(t, [T(8, 2) - .012, T(8, 2), T(9) - .002, T(9), T(28, 4) - .02, T(28, 4) + .03, T(29) - .002, T(29)], [1, .0, .0, 1, 1, .06, .06, 1])
for n in stems:
    if n not in ('trong', 'fx'):
        stems[n] *= cut[:, None]
dry = sum(stems.values())
sfx = np.load(os.path.join(S, 'sfx.npy')).astype(np.float64)[:N + TAIL]
sfx = np.pad(sfx, ((0, N + TAIL - len(sfx)), (0, 0)))
SFX = np.interp(t, [0, T(4), T(4) + .01, T(9) - .01, T(9), T(17) - .01, T(17), T(21) - .01, T(21), T(29) - .01, T(29), 45], [-10, -10, -12.5, -12.5, -6.5, -6.5, -9, -9, -6.5, -6.5, -8, -9])
sfx *= 10 ** (SFX / 20)[:, None]
dry += sfx * (1 - .15 * duck)[:, None]
send = sfx * .10 + sum(r for _, _, r, _ in parts) + .5 * pingpong(sum(d for *_, d in parts))
room = conv(stems['snare'] * .22 + stems['kit'] * .12 + stems['trong'] * .10 + stems['gtr'] * .05, IR_R)
wet_long = np.interp(t, [0, T(4), T(5), T(9), T(16, 3), T(17), T(20, 3), T(21), T(28), T(29), 45], [1, .9, .35, .12, .15, 1, .9, .12, .2, 1, 1])
wet = conv(hp(send, 260) * (1 - .55 * wet_long)[:, None], IR_H) * .95 + conv(hp(send, 260) * wet_long[:, None], IR_L) * .95
wet *= np.interp(t, [T(8, 2), T(8, 2) + .25, T(9) - .01, T(9)], [1, .35, .35, 1])[:, None]
mix = dry + wet * (1 - .28 * duck)[:, None] + room
# mono below 120 Hz keeps the bottom solid
lowm = lp(mix, 120, 2)
mix = mix - lowm + lowm.mean(1, keepdims=True)
mix = mix[:N + SR // 2]
arc = np.interp(t[:len(mix)], [T(1), T(4), T(5) - .02, T(5), T(7), T(8, 2), T(9), T(16, 3.9), T(17), T(20), T(21) - .02, T(21), T(29), T(30, 2)],
                [-2.2, -2.0, -1.4, -1.4, -1.4, 0, 0, 0, -2.6, -2.4, -1.2, 0, 0, -.3])
mix = mix * 10 ** (arc / 20)[:, None]                              # macro dynamics: quiet parts stay quiet
pre = 10 ** ((-16.0 - lufs(mix, T(21), T(27))) / 20)
bus = Pedalboard([HighpassFilter(27), LowShelfFilter(180, 1.2, .6), Compressor(-15, 1.7, 24, 170), HighShelfFilter(9500, .4, .7)])
y = bus((mix * pre).astype(np.float32).T, SR).T.astype(np.float64)
y = y * 10 ** ((LOUD - lufs(y, T(21), T(27))) / 20)
y = np.where(np.abs(y) < .6, y, np.sign(y) * (.6 + .55 * np.tanh((np.abs(y) - .6) / .55)))   # soft knee above -4 dBFS
y, gr = limit(y[:N], -1.25)
print(f'limiter max gain reduction {gr:.1f} dB')
fade = np.interp(np.arange(N) / SR, [0, .004, T(30, 3), 44.96, 45], [0, 1, 1, .02, 0])
y *= fade[:, None]
np.save(os.path.join(S, '_master_raw.npy'), y.astype(np.float32))
sf.write(OUT, y, SR, subtype='PCM_24')

for nm, a, b in (('intro', 1, 5), ('flight', 5, 7), ('run', 7, 8.25), ('chorus1', 9, 17), ('break', 17, 21), ('chorus2', 21, 27), ('stops', 27, 29), ('tail', 29, 31)):
    print(f'{nm:8s} {lufs(y, T(int(a)) + (a % 1) * BAR, T(int(b)) + (b % 1) * BAR):6.1f} LUFS')
seg = y[int(T(9) * SR):int(T(17) * SR)].mean(1)
f, P = signal.welch(seg, SR, nperseg=8192)
print('octave balance (dB re 1k):', end=' ')
ref = None
vals = []
for c in (40, 63, 125, 250, 500, 1000, 2000, 4000, 8000, 14000):
    m = (f >= c / 1.414) & (f < c * 1.414)
    vals.append((c, 10 * np.log10(P[m].sum() + 1e-15)))
r = dict(vals)[1000]
print('  '.join(f'{c}:{v - r:+.1f}' for c, v in vals))
corr = np.corrcoef(y[:, 0], y[:, 1])[0, 1]
print(f'L/R correlation {corr:.2f}   crest {20*np.log10(np.abs(y).max()/np.sqrt((y**2).mean())):.1f} dB')
