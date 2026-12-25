"""Nhạc cụ và tiếng động riêng của phim "Mọc": đàn môi, còi trượt, tiếng bật, tiếng lông mọc, bộ hơi có luyến."""
import hashlib
import os
import sys

O_DAY = os.path.dirname(os.path.abspath(__file__))
sys.path += [os.path.join(O_DAY, ".."), os.path.join(O_DAY, "..", "go")]
import nhaccu
from nhaccu_go import *
from nhaccu_go import mido, subprocess

rng = np.random.default_rng(1972)


def nz(n, ch=1):
    return rng.standard_normal(n if ch == 1 else (n, ch))


def chuan(x, v=1.0):
    """Đưa đỉnh về v."""
    return x * v / (np.abs(x).max() + 1e-9)


# ---------------------------------------------------------------- nhạc cụ ---
def moi(m, dur, mieng, v=1.0, q=5.0, tat=.40, dap=1.0):
    """Đàn môi: lưỡi đồng bật một nốt trầm, khuôn miệng đổi hình để tiếng đàn "nói".
    m: nốt, hoặc [(giây, nốt)]; mieng: [(giây, tần số cộng hưởng của miệng)]."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = hz(curve(m if isinstance(m, (list, tuple)) else [(0, m)], n))
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.zeros(n)
    for k in range(1, int(7500 / f.max()) + 1):
        x += np.sin(k * ph + .7 * k * k) / k ** .30 * np.exp(-t * (1 + .028 * k) / tat)
    F = curve(mieng, n)
    y = 1.00 * svf(x, F, q, 1) + .55 * svf(x, 2.6 * F, q, 1) + .10 * x
    y += .6 * dap * filt(nz(n), "band", [900, 5200]) * np.exp(-t / .005)
    return fades(np.tanh(chuan(y, 1.5)) * v, .0006, .03)


def coi(pts, dur, v=1.0, hoi=.22, rung=0.0, a=.012, r=.03):
    """Còi trượt: gần như âm thuần, có hơi. pts = [(giây, nốt)]."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = hz(curve(pts, n) + rung * np.sin(2 * np.pi * 6.4 * t))
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.sin(ph) + .20 * np.sin(2 * ph) + .09 * np.sin(3 * ph)
    return fades((x * .8 + hoi * 3 * svf(nz(n), f, 8, 1)) * v, a, r)


def roi(t60=.55, cao=94, thap=70, v=1.0):
    """Hạt rơi: cao độ tụt theo đúng quãng rơi có gia tốc của hình."""
    q = np.linspace(0, 1, 40)
    x = coi([(a * t60, cao + (thap - cao) * a ** 2.3) for a in q], t60, v, .16, .25, .05, .004)
    return x * np.linspace(.35, 1, len(x))


def boc(v=1.0, f=520.0, d=.050, len_=2.1):
    """Bật môi: póc."""
    t = tt(.16)
    x = np.sin(2 * np.pi * np.cumsum(f * len_ ** np.clip(t / d, 0, 1.3)) / SR) * np.exp(-(t / d) ** 2 * 1.5) * (1 - np.exp(-t / .0009))
    x += .22 * filt(nz(len(t)), "band", [1500, 6000]) * np.exp(-t / .0025)
    return fades(x * v, .0003, .03)


def lep(v=1.0, f=260.0):
    """Lưỡi thè ra: môi bật, lưỡi chép một cái, rồi rơi xuống: blép."""
    x = np.zeros(int(.24 * SR))
    k = int(.05 * SR)
    for y, t, g in ((boc(1.0, f, .045, 2.6), 0, 1.0), (chuan(svf(nz(k), np.linspace(1500, 3800, k), 3, 1) * np.hanning(k)), .05, .8), (boc(1.0, f * 2.2, .035, .45), .095, .8)):
        i = int(t * SR)
        m = min(len(y), len(x) - i)
        x[i:i + m] += g * y[:m]
    return fades(np.tanh(1.3 * x) * v, .001, .03)


def kit(v=1.0, f=1150.0, d=.10, len_=1.5):
    """Cao su chun: kít."""
    t = tt(d + .02)
    g = f * (1 + (len_ - 1) * np.sin(np.pi * np.clip(t / d, 0, 1)) ** 1.4) * (1 + .012 * np.sin(2 * np.pi * 74 * t))
    x = np.sin(2 * np.pi * np.cumsum(g) / SR)
    x = np.tanh(2.2 * x) + .25 * np.sin(4 * np.pi * np.cumsum(g) / SR)
    return fades(x * np.sin(np.pi * np.clip(t / d, 0, 1)) ** .5 * v * .7, .003, .01)


def khit(v=1.0, d=.085, f=1500.0):
    """Khịt mũi."""
    t = tt(d)
    e = np.sin(np.pi * (t / d) ** .7) ** 1.5
    x = svf(nz(len(t)), f * (.7 + .9 * t / d), 2.2, 1) + .5 * svf(nz(len(t)), np.full(len(t), 3900.0), 3, 1) + .5 * svf(nz(len(t)), np.full(len(t), 620.0), 5, 1)
    return fades(chuan(x * e, v), .004, .01)


def dat(dur, v=1.0, nhip=14.0, seed=1):
    """Bới đất: đất xốp xô nhau theo nhịp chân cào, lẫn ít sỏi vụn."""
    r = np.random.default_rng(seed)
    n = int(dur * SR)
    t = np.arange(n) / SR
    am = .2 + .8 * np.clip(np.sin(2 * np.pi * nhip * t), 0, 1) ** .7
    x = []
    for _ in range(2):
        d = (r.random(n) < .02 * am) * r.standard_normal(n)
        x.append(1.2 * filt(r.standard_normal(n), "band", [90, 500]) * am + 1.25 * filt(d, "band", [900, 6500]) + .75 * filt(d, "band", [300, 1500]))
    return fades(chuan(np.stack(x, 1), v), .02, .05)


def rit(dur=.30, v=1.0, lo=420.0, hi=6200.0, day=60, seed=2):
    """Lông mọc: hàng chục sợi bật lên nối nhau, càng lúc càng cao."""
    r = np.random.default_rng(seed)
    n = int((dur + .12) * SR)
    t = np.arange(n) / SR
    x = np.zeros((n, 2))
    for i in range(day):
        q = (i + r.uniform(0, .8)) / day
        a = int(q ** .8 * dur * SR)
        k = int(.05 * SR)
        f = lo * (hi / lo) ** (q * .85) * r.uniform(.93, 1.07)
        s = np.sin(2 * np.pi * f * (1 + .10 * np.arange(k) / k) * np.arange(k) / SR) * np.exp(-np.arange(k) / SR / .009)
        p = r.uniform(-.85, .85)
        m = min(k, n - a)
        x[a:a + m] += np.outer(s[:m], [1 - p, 1 + p]) * (.4 + .6 * q)
    e = np.clip(t / dur, 0, 1) ** 1.2 * np.exp(-np.clip(t - dur, 0, 1) / .03)
    for c in (0, 1):
        x[:, c] += 2.4 * svf(r.standard_normal(n), lo * (hi / lo) ** np.clip(t / dur, 0, 1), 1.6, 1) * e
    return fades(chuan(x, v), .002, .03)


def brr(dur=.4, v=1.0, m=50, nhip=27.0, F=(620, 1500)):
    """Rung môi: brừừừ."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    ph = np.cumsum(hz(m + 1.2 * np.sin(np.pi * t / dur))) / SR
    s = 2 * (ph % 1) - 1 + .35 * nz(n)
    g = np.clip(np.sin(2 * np.pi * np.cumsum(nhip * (1 + .10 * np.sin(2 * np.pi * 3 * t))) / SR), -.15, 1) + .15
    y = sum(a * svf(s * g, np.full(n, float(f)), 5, 1) for f, a in zip((*F, 2700), (1, .8, .35)))
    return fades(chuan(y * np.sin(np.pi * np.clip(t / dur, 0, 1)) ** .4, v), .01, .04)


def ngay(dur=1.1, v=1.0, seed=3, f=80.0):
    """Quả đồi ngáy: khò lúc hít vào (màng họng rung thành từng xung), phì lúc thở ra."""
    r = np.random.default_rng(seed)
    n = int(dur * SR)
    u = np.arange(n) / n
    vao = np.sin(np.pi * np.clip(u / .5, 0, 1)) ** .8 * np.clip(u / .5, 0, 1) ** .5
    ra = np.sin(np.pi * np.clip((u - .54) / .44, 0, 1)) ** 1.2
    e, p = np.zeros(n), 0.0
    while p < dur * .5:
        i = int(p * SR)
        k = min(int(.010 * SR), n - i)
        e[i:i + k] += np.hanning(2 * k)[k:] * r.uniform(.6, 1.1) * (r.standard_normal(k) * .5 + 1)
        p += 1 / (f * (1 + .25 * np.sin(2 * np.pi * p / dur)) * (1 + r.normal(0, .10)))
    s = e * vao + .10 * r.standard_normal(n) * vao
    x = sum(a * svf(s, c * (1 + .15 * u), b, 1) for c, b, a in ((450, 4, 1), (1200, 6, .8), (2500, 6, .35)))
    w = r.standard_normal(n)
    y = (svf(w, 1100 - 500 * np.clip(u * 2 - 1, 0, 1), 1.5, 1) + .4 * svf(w, np.full(n, 2600.0), 2, 1)) * ra
    return fades(chuan(chuan(x) + .32 * chuan(y), v), .02, .05)


def tho(dur, v=1.0, vao=True):
    """Hít vào (hoặc thở phù ra) bằng miệng to."""
    n = int(dur * SR)
    q = np.arange(n) / n
    if not vao:
        q = 1 - q
    e = q ** 1.6 * (1 - np.clip((q - .97) / .03, 0, 1))
    w = nz(n)
    x = svf(w, 340 + 900 * q ** 1.5, 3.0, 1) + .7 * svf(w, 1100 + 2300 * q ** 1.4, 4, 1) + .3 * svf(w, 3000 + 3500 * q, 2, 1)
    return fades(chuan(x * e, v), .01, .008)


def cang(dur=.2, v=1.0, a=90.0, b=260.0):
    """Quả căng dần: vỏ kéo ken két, càng lúc càng cao."""
    n = int(dur * SR)
    q = np.arange(n) / n
    ph = np.cumsum(a * (b / a) ** q * (1 + .06 * np.sin(2 * np.pi * 31 * q * dur))) / SR
    s = (ph % 1 < .10).astype(float) - .10
    x = svf(s, 700 + 1500 * q, 6, 1) + .6 * svf(s, 2100 + 1700 * q, 7, 1)
    return fades(chuan(x * (.35 + .65 * q), v), .01, .006)


def xoay(dur, vong, v=1.0, lo=500, hi=2600):
    """Vật xoay tít: gió đảo từ tai này sang tai kia, mỗi vòng một lượt."""
    n = int(dur * SR)
    q = np.arange(n) / n
    p = np.sin(2 * np.pi * vong * q)
    x = svf(nz(n), lo + (hi - lo) * (.5 + .5 * np.cos(2 * np.pi * vong * q)) * np.sin(np.pi * q), 1.6, 1) * np.sin(np.pi * q) ** .7
    return fades(chuan(np.stack([x * np.sqrt((1 - .9 * p) / 2), x * np.sqrt((1 + .9 * p) / 2)], 1), v), .01, .03)


def quet(x, tu, den, cong=1.0):
    """Kéo một tiếng chạy từ trái sang phải (−1..1)."""
    x = x if x.ndim == 2 else np.stack([x, x], 1) * .707
    p = tu + (den - tu) * np.linspace(0, 1, len(x)) ** cong
    return np.stack([x[:, 0] * np.sqrt((1 - p) / 2), x[:, 1] * np.sqrt((1 + p) / 2)], 1) * 1.414


def wah(x, no, lo=340.0, hi=2300.0, len_=.016, xuong=.13, q=3.6, kho=.22):
    """Bàn đạp wah tự động: mỗi nốt trong no = [(giây, độ mạnh 0..1)] mở miệng lọc ra rồi khép lại."""
    e = np.zeros(len(x))
    n = int(.6 * SR)
    t = np.arange(n) / SR
    h = np.minimum(t / len_, 1) * np.exp(-np.clip(t - len_, 0, 9) / xuong)
    for a, k in no:
        i = int(a * SR)
        m = min(n, len(x) - i)
        if m > 0:
            e[i:i + m] = np.maximum(e[i:i + m], h[:m] * k)
    fc = lo * (hi / lo) ** e
    return np.stack([.9 * svf(x[:, c].copy(), fc, q, 1) + .35 * svf(x[:, c].copy(), fc * 1.5, .9, 0) + kho * x[:, c] for c in (0, 1)], 1)


# ------------------------------------------------- soundfont, có luyến, có nhớ ---
KHO = os.environ.get("NHAC_KHO", "")


def choi(name, bank, prog, notes, luyen=()):
    """Như sampled(), thêm uốn cao độ: luyen = [(giây, nửa cung)], nối tuyến tính. Kết quả được nhớ lại theo nội dung."""
    key = hashlib.sha1(repr((bank, prog, [tuple(round(float(q), 5) for q in x) for x in notes], [tuple(map(float, q)) for q in luyen])).encode()).hexdigest()[:20]
    p = os.path.join(KHO, key + ".npy")
    if KHO and os.path.exists(p):
        return np.load(p).astype(float)
    if not luyen:
        x = nhaccu.sampled(name, bank, prog, notes)
    else:
        mid = mido.MidiFile(ticks_per_beat=4800)
        tr = mido.MidiTrack()
        mid.tracks.append(tr)
        tr.append(mido.MetaMessage("set_tempo", tempo=400000))
        cc = lambda c, q: tr.append(mido.Message("control_change", channel=0, control=c, value=q))
        cc(0, bank)
        tr.append(mido.Message("program_change", channel=0, program=prog))
        for c, q in ((101, 0), (100, 0), (6, 12), (38, 0)):                # tầm uốn ±12 nửa cung
            cc(c, q)
        ev = []
        for t, d, m, v in notes:
            ev += [(t, 2, int(m), int(np.clip(v, 1, 127))), (t + d, 0, int(m), 0)]
        ts, bs = zip(*luyen)
        for t in np.arange(0, ts[-1] + .01, .004):
            ev.append((t, 1, float(np.interp(t, ts, bs)), 0))
        ev.sort(key=lambda q: q[:2])
        now, cu = 0, None
        for t, k, a, v in ev:
            if k == 1:
                b = int(np.clip(round(a / 12 * 8191), -8192, 8191))
                if b == cu:
                    continue
                cu = b
            tick = int(round(t / .4 * 4800))
            msg = mido.Message("pitchwheel", channel=0, pitch=b, time=tick - now) if k == 1 else mido.Message("note_on" if k else "note_off", channel=0, note=a, velocity=v, time=tick - now)
            tr.append(msg)
            now = tick
        tr.append(mido.MetaMessage("end_of_track", time=4800 * 12))
        q = os.path.join(TMP, name + "_l")
        mid.save(q + ".mid")
        subprocess.run(["fluidsynth", "-ni", "-q", "-r", str(SR), "-O", "float", "-T", "wav", "-R", "0", "-C", "0", "-g", "1.0", "-o", "synth.dynamic-sample-loading=1", "-F", q + ".wav", SF2, q + ".mid"],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        y, _ = sf.read(q + ".wav")
        x = buf()
        n = min(L, len(y))
        x[:n] = y[:n]
    if KHO:
        os.makedirs(KHO, exist_ok=True)
        np.save(p, x.astype(np.float32))
    return x
