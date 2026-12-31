"""Small synthesis toolbox used by compose.py. Everything is deterministic."""
import subprocess, struct, os, tempfile
import numpy as np
from numba import njit
from scipy import signal
import soundfile as sf

SR = 48000
BPM = 160.0
BEAT = 60.0 / BPM          # 0.375 s
BAR = 4 * BEAT             # 1.5 s
DUR = 45.0
N = int(SR * DUR)
TAIL = SR * 4              # room for tails, trimmed at the very end
rng = np.random.default_rng(26)


def T(bar, beat=1.0):
    """Musical position (1-based bar, 1-based beat) -> seconds."""
    return (bar - 1) * BAR + (beat - 1) * BEAT


def m2f(m):
    return 440.0 * 2 ** ((np.asarray(m, dtype=float) - 69) / 12)


def buf():
    return np.zeros((N + TAIL, 2), dtype=np.float64)


def place(dst, src, t, gain=1.0, pan=0.0):
    """Mix src (mono or stereo) into dst at time t with equal-power pan."""
    i = int(round(t * SR))
    if src.ndim == 1:
        a = (pan + 1) * np.pi / 4
        src = np.stack([src * np.cos(a) * 1.4142, src * np.sin(a) * 1.4142], 1)
    if i < 0:
        src = src[-i:]
        i = 0
    n = min(len(src), len(dst) - i)
    if n > 0:
        dst[i:i + n] += src[:n] * gain


def env_adsr(n, a, d, s, r, sr=SR):
    """n = total samples including release."""
    a, d, r = int(a * sr), int(d * sr), int(r * sr)
    hold = max(0, n - a - d - r)
    e = np.concatenate([
        np.linspace(0, 1, max(a, 1), endpoint=False),
        1 + (s - 1) * (1 - np.exp(-np.linspace(0, 5, max(d, 1)))),
        np.full(hold, s),
        s * np.exp(-np.linspace(0, 6, max(r, 1))),
    ])
    return e[:n] if len(e) >= n else np.pad(e, (0, n - len(e)))


# ---------- filters -------------------------------------------------------
def hp(x, f, order=2):
    return signal.sosfilt(signal.butter(order, f, 'hp', fs=SR, output='sos'), x, axis=0)


def lp(x, f, order=2):
    return signal.sosfilt(signal.butter(order, min(f, SR * .49), 'lp', fs=SR, output='sos'), x, axis=0)


def bp(x, lo, hi, order=2):
    return signal.sosfilt(signal.butter(order, [lo, hi], 'bp', fs=SR, output='sos'), x, axis=0)


def peak(x, f, q, db):
    A = 10 ** (db / 40)
    w = 2 * np.pi * f / SR
    al = np.sin(w) / (2 * q)
    b = np.array([1 + al * A, -2 * np.cos(w), 1 - al * A])
    a = np.array([1 + al / A, -2 * np.cos(w), 1 - al / A])
    return signal.lfilter(b / a[0], a / a[0], x, axis=0)


def shelf(x, f, db, kind='high'):
    A = 10 ** (db / 40)
    w = 2 * np.pi * f / SR
    al = np.sin(w) / 2 * np.sqrt(2)
    c = np.cos(w)
    s = 2 * np.sqrt(A) * al
    if kind == 'high':
        b = [A * ((A + 1) + (A - 1) * c + s), -2 * A * ((A - 1) + (A + 1) * c), A * ((A + 1) + (A - 1) * c - s)]
        a = [(A + 1) - (A - 1) * c + s, 2 * ((A - 1) - (A + 1) * c), (A + 1) - (A - 1) * c - s]
    else:
        b = [A * ((A + 1) - (A - 1) * c + s), 2 * A * ((A - 1) - (A + 1) * c), A * ((A + 1) - (A - 1) * c - s)]
        a = [(A + 1) + (A - 1) * c + s, -2 * ((A - 1) + (A + 1) * c), (A + 1) + (A - 1) * c - s]
    b, a = np.array(b), np.array(a)
    return signal.lfilter(b / a[0], a / a[0], x, axis=0)


@njit(cache=True)
def _svf(x, fc, q, sr, mode):
    n = len(x)
    y = np.empty(n)
    ic1 = ic2 = 0.0
    k = 1.0 / q
    for i in range(n):
        g = np.tan(np.pi * min(fc[i], sr * 0.45) / sr)
        a1 = 1.0 / (1.0 + g * (g + k))
        a2 = g * a1
        a3 = g * a2
        v3 = x[i] - ic2
        v1 = a1 * ic1 + a2 * v3
        v2 = ic2 + a2 * ic1 + a3 * v3
        ic1 = 2 * v1 - ic1
        ic2 = 2 * v2 - ic2
        if mode == 0:
            y[i] = v2
        elif mode == 1:
            y[i] = v1
        else:
            y[i] = x[i] - k * v1 - v2
    return y


def svf(x, fc, q=0.8, mode='lp'):
    """Time-varying state-variable filter; fc may be an array of Hz."""
    m = {'lp': 0, 'bp': 1, 'hp': 2}[mode]
    fc = np.broadcast_to(np.asarray(fc, dtype=float), (len(x),)).copy()
    if x.ndim == 1:
        return _svf(x.astype(float), fc, q, SR, m)
    return np.stack([_svf(x[:, c].astype(float), fc, q, SR, m) for c in range(x.shape[1])], 1)


# ---------- oscillators ---------------------------------------------------
@njit(cache=True)
def _saw(freq, phase, n, sr):
    y = np.empty(n)
    p = phase
    for i in range(n):
        dt = freq[i] / sr
        v = 2 * p - 1
        if p < dt:
            t = p / dt
            v -= t + t - t * t - 1
        elif p > 1 - dt:
            t = (p - 1) / dt
            v -= t * t + t + t + 1
        y[i] = v
        p += dt
        if p >= 1:
            p -= 1
    return y


def saw(f, n, phase=0.0):
    f = np.broadcast_to(np.asarray(f, dtype=float), (n,)).copy()
    return _saw(f, phase, n, SR)


def supersaw(f, n, detune=0.16, width=0.9, seed=0):
    r = np.random.default_rng(seed)
    off = np.array([-1.0, -0.63, -0.2, 0.0, 0.21, 0.62, 0.99]) * detune
    pans = np.array([-0.95, 0.7, -0.4, 0.0, 0.45, -0.75, 0.9]) * width
    g = np.array([.55, .7, .85, 1.0, .85, .7, .55])
    L = np.zeros(n)
    R = np.zeros(n)
    for o, p, a in zip(off, pans, g):
        s = saw(f * 2 ** (o / 12), n, r.random()) * a
        L += s * np.cos((p + 1) * np.pi / 4)
        R += s * np.sin((p + 1) * np.pi / 4)
    return np.stack([L, R], 1) / 3.2


# ---------- plucked strings (Karplus-Strong with bend) --------------------
@njit(cache=True)
def _ks(freq, n, sr, exc, damp, loss):
    size = 8192
    d = np.zeros(size)
    w = 0
    lpz = 0.0
    y = np.empty(n)
    ne = len(exc)
    for i in range(n):
        D = sr / freq[i] - damp * 0.5 - 0.5
        r = w - D
        while r < 0:
            r += size
        i0 = int(r)
        fr = r - i0
        xm = d[(i0 - 1) % size]
        x0 = d[i0 % size]
        x1 = d[(i0 + 1) % size]
        x2 = d[(i0 + 2) % size]
        # 4-point Hermite keeps the top end alive while pitch moves
        c1 = 0.5 * (x1 - xm)
        c2 = xm - 2.5 * x0 + 2 * x1 - 0.5 * x2
        c3 = 0.5 * (x2 - xm) + 1.5 * (x0 - x1)
        s = ((c3 * fr + c2) * fr + c1) * fr + x0
        lpz = (1 - damp) * s + damp * lpz
        v = lpz * loss
        if i < ne:
            v += exc[i]
        d[w] = v
        w = (w + 1) % size
        y[i] = v
    return y


def pluck(f, dur, bright=0.8, decay=1.6, pick=0.13, seed=0, bend=None):
    """bend: array of semitone offsets over the note (optional)."""
    n = int(dur * SR)
    r = np.random.default_rng(seed)
    fr = np.full(n, float(f))
    if bend is not None:
        fr = f * 2 ** (np.interp(np.arange(n) / SR, bend[0], bend[1]) / 12)
    per = int(SR / f)
    e = r.uniform(-1, 1, per)
    e = signal.lfilter([bright], [1, -(1 - bright)], e)
    k = max(1, int(per * pick))
    e = e - np.roll(e, k)
    e -= e.mean()
    e /= np.abs(e).max() + 1e-9
    loss = 10 ** (-3 / (decay * f))
    damp = np.clip(0.5 - 0.45 * bright, 0.02, 0.6)
    y = _ks(fr, n, SR, e, damp, loss)
    fade = int(0.02 * SR)
    y[-fade:] *= np.linspace(1, 0, fade)
    return y / (np.abs(y).max() + 1e-9)


# ---------- SoundFont rendering ------------------------------------------
SF2 = '/usr/share/sounds/sf2/FluidR3_GM.sf2'
SF3 = '/usr/share/sounds/sf3/MuseScore_General_Full.sf3'
PPQ = 960


def _vlq(n):
    out = [n & 0x7F]
    n >>= 7
    while n:
        out.append((n & 0x7F) | 0x80)
        n >>= 7
    return bytes(reversed(out))


def sf_render(notes, program=0, bank=0, font=SF3, drums=False, gain=0.6, cc=None):
    """notes: list of (t, dur, midi, vel). Returns stereo buffer aligned to t=0."""
    ch = 9 if drums else 0
    ev = []
    if not drums:
        ev.append((0, 0, bytes([0xB0 | ch, 0, bank])))
        ev.append((0, 1, bytes([0xC0 | ch, program])))
    else:
        ev.append((0, 1, bytes([0xC0 | ch, program])))
    tick = lambda t: int(round(t / BEAT * PPQ))
    for t, c, v in (cc or []):
        ev.append((tick(t), 1, bytes([0xB0 | ch, c, int(np.clip(v, 0, 127))])))
    for t, d, m, v in notes:
        v = int(np.clip(round(v), 1, 127))
        ev.append((tick(t), 3, bytes([0x90 | ch, int(m), v])))
        ev.append((tick(t + d), 2, bytes([0x80 | ch, int(m), 0])))
    ev.sort(key=lambda e: (e[0], e[1]))
    trk = b'\x00\xff\x51\x03' + int(60e6 / BPM).to_bytes(3, 'big')
    last = 0
    for tk, _, b in ev:
        trk += _vlq(tk - last) + b
        last = tk
    trk += _vlq(PPQ * 8) + b'\xff\x2f\x00'
    mid = b'MThd' + struct.pack('>IHHH', 6, 0, 1, PPQ) + b'MTrk' + struct.pack('>I', len(trk)) + trk
    with tempfile.TemporaryDirectory() as td:
        mp, wp = os.path.join(td, 'a.mid'), os.path.join(td, 'a.wav')
        open(mp, 'wb').write(mid)
        subprocess.run(['fluidsynth', '-ni', '-q', '-R', '0', '-C', '0', '-g', str(gain), '-r', str(SR),
                        '-O', 'float', '-F', wp, font, mp], check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        y, sr = sf.read(wp, always_2d=True)
    assert sr == SR
    out = buf()
    n = min(len(y), len(out))
    out[:n] = y[:n]
    return out


# ---------- space ---------------------------------------------------------
def make_ir(t60, pre=0.02, bright=6500, low=180, seed=1, width=1.0, build=0.0):
    """Dense diffuse stereo tail whose highs die faster than its lows."""
    r = np.random.default_rng(seed)
    n = int((t60 * 1.15) * SR)
    t = np.arange(n) / SR
    bands = [(low, 500, 1.05), (500, 1500, 1.0), (1500, 4000, .78), (4000, bright, .5)]
    ir = np.zeros((n, 2))
    for lo, hi, k in bands:
        nz = r.standard_normal((n, 2))
        if width < 1:
            m = nz.mean(1, keepdims=True)
            nz = m + (nz - m) * width
        ir += bp(nz, lo, hi) * np.exp(-6.91 * t / (t60 * k))[:, None]
    if build > 0:
        b = int(build * SR)
        ir[:b] *= np.linspace(0, 1, b)[:, None] ** 1.5
    ir = np.concatenate([np.zeros((int(pre * SR), 2)), ir])
    return ir / np.sqrt((ir ** 2).sum(0)).mean()


def conv(x, ir):
    return np.stack([signal.oaconvolve(x[:, c], ir[:, c])[:len(x)] for c in range(2)], 1)


@njit(cache=True)
def _release(g, coef):
    y = np.empty_like(g)
    e = 1.0
    for i in range(len(g)):
        e = g[i] if g[i] < e else e + (g[i] - e) * coef
        y[i] = e
    return y


def limit(x, ceil_db=-1.2, look=.004, rel=.07, os=4):
    """Look-ahead brickwall limiter working on the 4x oversampled signal."""
    from scipy.ndimage import minimum_filter1d, uniform_filter1d
    up = signal.resample_poly(x, os, 1, axis=0)
    c = 10 ** (ceil_db / 20)
    g = np.minimum(1.0, c / np.maximum(np.abs(up).max(1), 1e-9))
    L = int(look * SR * os) | 1
    g = minimum_filter1d(g, L)
    g = _release(g, 1 - np.exp(-1 / (rel * SR * os)))
    g = uniform_filter1d(minimum_filter1d(g, L), L)
    y = signal.resample_poly(up * g[:, None], 1, os, axis=0)[:len(x)]
    return y, 20 * np.log10(g.min())


def noise(n, seed=0):
    return np.random.default_rng(seed).standard_normal(n)


def rms_db(x):
    return 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-12)
