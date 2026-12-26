"""Nhạc cụ và tiếng động riêng của phim "Khắc": đục, dăm gỗ, giấy dó, xơ mướp, trống con, sênh tiền, chũm choẹ, dế, thác, rồng, cóc."""
import os
import sys

O_DAY = os.path.dirname(os.path.abspath(__file__))
sys.path += [os.path.join(O_DAY, d) for d in ("..", "../go", "../moc")]
import nhaccu

nhaccu.L = int(51 * nhaccu.SR)                             # phim 45 s + 6 s đuôi vang; đặt trước khi các tệp kia chép hằng số này
import nhaccu_go
import nhaccu_moc
from nhaccu_moc import *

rng = np.random.default_rng(1906)


def gieo(n):
    """Mỗi nhóm nhạc cụ một dãy ngẫu nhiên riêng, dựng lại nhóm nào thì nhóm khác không đổi."""
    global rng
    for m in (nhaccu, nhaccu_go, nhaccu_moc):
        m.rng = np.random.default_rng(n)
    rng = nhaccu_moc.rng


def nz(n, ch=1):
    return rng.standard_normal(n if ch == 1 else (n, ch))


def doi(x, p=0.0):
    """Đơn -> đôi, đặt ở p (−1 trái .. 1 phải)."""
    a = (p + 1) * np.pi / 4
    return np.stack([x * np.cos(a), x * np.sin(a)], 1) * 1.2


def hat_vun(dur, n, v=1.0, lo=1500, hi=7000, tat=(.0015, .008), dat=None, rong=.9, seed=0):
    """Nhiều tiếng vụn: dat(r) cho giờ của từng hạt trong 0..1."""
    r = np.random.default_rng(seed)
    o = np.zeros((int((dur + .1) * SR), 2))
    for i in range(n):
        q = tt(.06)
        f = np.exp(r.uniform(np.log(lo), np.log(hi)))
        s = np.sin(2 * np.pi * f * q + r.uniform(0, 6)) * np.exp(-q / r.uniform(*tat)) * r.random() ** 1.6
        put(o, fades(s, .0002, .01), float(np.clip(dat(r) if dat else r.random(), 0, 1)) * dur, 1, r.uniform(-rong, rong))
    return o * v


# ------------------------------------------------------------- xưởng khắc ---
def nhat_duc(v=1.0, seed=0, gan=1.0):
    """Một nhát đục: dùi gõ lên cán, thép ngân, thớ gỗ toác, dăm cuộn lên rồi rơi lại."""
    r = np.random.default_rng(seed)
    t = tt(1.0)
    f = r.uniform(.96, 1.04)
    n = r.standard_normal((len(t), 2))
    x = 1.0 * res(t, ((412 * f, 1, .034), (905 * f, .8, .020), (1490 * f, .55, .012), (2330 * f, .3, .006)))
    x += 1.5 * np.sin(2 * np.pi * np.cumsum(76 + 120 * np.exp(-t / .010)) / SR) * np.exp(-t / .085)
    thep = res(t, ((3150 * f, 1, .10), (3171 * f, .6, .09), (4890 * f, .6, .06), (7020 * f, .35, .03))) * .20
    o = doi(x, -.05) + doi(thep, -.15)
    o += .95 * filt(n, "band", [1100, 7500]) * (np.exp(-t / .005) + .16 * np.exp(-t / .045))[:, None]
    # thớ gỗ toác theo lưỡi đục, dăm cuộn
    o[:int(.2 * SR)] += .75 * hat_vun(.10, 46, 1, 900, 5200, (.002, .010), lambda q: q.exponential(.22), .5, seed + 7)[:int(.2 * SR)]
    e = np.exp(-((t - .045) / .030) ** 2)
    o += .16 * gan * filt(n[::-1], "band", [2600, 9000]) * (e * (1 + .8 * np.sin(2 * np.pi * 190 * t)))[:, None]
    for i in range(int(13 * gan)):                                       # dăm rơi xuống mặt ván
        q = tt(.05)
        g = r.uniform(1900, 5200)
        s = (np.sin(2 * np.pi * g * q) + .5 * np.sin(2 * np.pi * g * 1.63 * q)) * np.exp(-q / r.uniform(.003, .008))
        put(o, fades(s, .0002, .01), r.uniform(.16, .62), .10 * r.random() ** 1.3, r.uniform(-.2, .95))
    return fades(np.tanh(o * .9) * v, .0003, .15)


def khac_nho(v=1.0, f=1.0):
    """Vạch của một năm: tiếng khắc nhỏ, gọn."""
    t = tt(.12)
    x = res(t, ((980 * f, 1, .012), (2130 * f, .6, .007), (3900 * f, .3, .004))) + .7 * filt(nz(len(t)), "band", [2200, 9000]) * np.exp(-t / .0035)
    return fades(x * v * .5, .0003, .02)


def giay_bay(dur=.215, v=1.0):
    """Tờ giấy mỏng rơi: phần phật, nhanh dần."""
    n = int(dur * SR)
    q = np.arange(n) / n
    ph = np.cumsum(11 + 26 * q) / SR
    e = (.25 + .75 * np.clip(np.sin(2 * np.pi * ph), 0, 1) ** .8) * q ** 1.2
    x = filt(nz(n, 2), "band", [380, 2900]) + .4 * filt(nz(n, 2), "band", [2900, 8000])
    return fades(chuan(x * e[:, None], v), .01, .01)


def giay_dap(v=1.0):
    """Giấy chạm ván: phập, hơi bị ép ra bốn mép."""
    t = tt(.7)
    n = nz(len(t), 2)
    x = 1.0 * np.sin(2 * np.pi * np.cumsum(92 + 90 * np.exp(-t / .016)) / SR) * np.exp(-t / .10)
    o = x[:, None] + 1.0 * filt(n, "band", [160, 1300]) * np.exp(-t / .030)[:, None] + .45 * filt(n, "band", [1300, 6500]) * (np.exp(-t / .012) + .22 * np.exp(-t / .11))[:, None]
    return fades(np.tanh(o) * v, .0006, .15)


def xoa(dur, v=1.0, tu=-.8, den=.8, seed=0):
    """Một lượt xơ mướp trên lưng giấy: to nhỏ theo tốc độ tay, thớ xơ lạo xạo, chạy từ bên này sang bên kia."""
    r = np.random.default_rng(seed)
    n = int(dur * SR)
    q = np.arange(n) / n
    toc_ = (4 * q * (1 - q)) ** 1.15
    w = r.standard_normal(n)
    x = svf(w, 900 + 2900 * toc_, 1.1, 1) + .8 * svf(r.standard_normal(n), 2600 + 4200 * toc_, 1.0, 1)
    so = filt(r.standard_normal(n), "lowpass", 230)
    x = x * (1 + .55 * so / so.std())
    g = (r.random(n) < .006 + .02 * toc_) * r.standard_normal(n)
    x = x + 3.2 * filt(g, "band", [1800, 7000]) + .8 * filt(w, "band", [140, 520])
    return fades(quet(chuan(x * toc_, v), tu, den), .004, .02)


def boc_giay(dur, v=1.0, seed=2):
    """Bóc giấy khỏi mực ướt: lách tách dày dần rồi roạt một cái."""
    r = np.random.default_rng(seed)
    n = int(dur * SR)
    q = np.arange(n) / n
    d = np.clip(q / .74, 0, 1)
    e = np.where(q < .74, d ** 1.6, np.exp(-(q - .74) / .05))
    g = (r.random((n, 2)) < (.0012 + .020 * d[:, None] ** 2.2)) * r.standard_normal((n, 2))
    x = 2.6 * filt(g, "band", [1500, 8000]) + 1.3 * filt(g, "band", [380, 1500])
    y = np.stack([svf(r.standard_normal(n), 700 * (6.5 ** d), 1.6, 1) for _ in (0, 1)], 1)
    return fades(chuan(x * e[:, None] ** .6 + 1.2 * y * (e ** 1.3)[:, None], v), .01, .03)


def phap(v=1.0, seed=0, trong_=1.0):
    """Ván in giáng xuống giấy: cộc, phạch, mực dính nhả ra."""
    r = np.random.default_rng(seed)
    t = tt(.5)
    n = r.standard_normal((len(t), 2))
    x = trong_ * 1.1 * np.sin(2 * np.pi * np.cumsum(96 + 170 * np.exp(-t / .010)) / SR) * np.exp(-t / .070)
    x += res(t, ((236, .5, .040), (391, .42, .026), (655, .30, .016)))
    o = x[:, None] + 1.0 * filt(n, "band", [300, 3800]) * np.exp(-t / .013)[:, None] + .30 * filt(n, "band", [2500, 9000]) * (np.exp(-t / .004) + .20 * np.exp(-((t - .055) / .012) ** 2))[:, None]
    return fades(np.tanh(1.2 * o) * v, .0003, .08)


def cuon_giay(dur, v=1.0, tu=.95, den=-.95, seed=5):
    """Cả tờ giấy to cuộn lại, chạy ngang màn hình."""
    r = np.random.default_rng(seed)
    n = int(dur * SR)
    q = np.arange(n) / n
    e = np.sin(np.pi * q ** .8) ** .8
    x = svf(r.standard_normal(n), 500 + 1700 * q, 1.0, 1) + .6 * svf(r.standard_normal(n), 2400 + 2600 * q, 1.2, 1)
    lan = .55 + .45 * np.clip(np.sin(2 * np.pi * np.cumsum(17 + 16 * q) / SR), 0, 1)
    g = (r.random(n) < .006) * r.standard_normal(n)
    return fades(quet(chuan((x * lan + 3.0 * filt(g, "band", [900, 6000])) * e, v), tu, den), .02, .03)


# --------------------------------------------------------------------- gõ ---
def tcon(v=1.0, f=178.0, dur=.42):
    """Trống con: da căng, gọn."""
    t = tt(dur)
    ph = 2 * np.pi * np.cumsum(f * (1 + .34 * np.exp(-t / .012))) / SR
    x = sum(a * np.sin(r * ph + r) * np.exp(-t / d) for r, a, d in ((1, 1, .095), (1.59, .62, .060), (2.14, .46, .045), (2.65, .32, .032), (3.5, .2, .022)))
    s = 1.05 * filt(nz(len(t)), "band", [1200, 8500]) * np.exp(-t / .0045) + .5 * filt(nz(len(t)), "band", [300, 1600]) * np.exp(-t / .022)
    return fades(np.tanh(1.3 * (x * .85 + .8 * s)) * v * .8, .0003, .05)


def senh(v=1.0, seed=0, vo_=1.0):
    """Sênh tiền: hai thanh gỗ vỗ vào nhau, chùm đồng xu rung theo."""
    r = np.random.default_rng(seed)
    t = tt(.30)
    o = np.zeros((len(t), 2))
    for i in range(5):
        a = int(r.uniform(0, .018 if i < 3 else .055) * SR)
        for f in r.uniform(4300, 11500, 5):
            s = np.sin(2 * np.pi * f * t[:len(t) - a] + r.uniform(0, 6)) * np.exp(-t[:len(t) - a] / r.uniform(.012, .045)) * r.uniform(.3, 1)
            o[a:] += doi(s, r.uniform(-.7, .7)) * .20
    o += doi(vo_ * .55 * res(t, ((1650, 1, .009), (2700, .6, .006))), 0)
    return fades(o * v * .7, .0004, .04)


def chum(v=1.0, dur=1.6, seed=3):
    """Chũm choẹ: hai đĩa đồng nhỏ xoè vào nhau."""
    r = np.random.default_rng(seed)
    t = tt(dur)
    o = np.zeros((len(t), 2))
    for f in np.exp(r.uniform(np.log(420), np.log(11500), 130)):
        s = (f / 1500) ** -.15 * np.sin(2 * np.pi * f * t + r.uniform(0, 6.3)) * np.exp(-t / (dur * .22 * (1500 / f) ** .30))
        o += doi(s, r.uniform(-.8, .8))
    o = o * .030 + .5 * filt(r.standard_normal((len(t), 2)), "highpass", 3200) * (np.exp(-t / .020) + .25 * np.exp(-t / (dur * .12)))[:, None]
    return fades(np.tanh(o * 1.4) * v, .0005, dur * .3)


def coc_keu(v=1.0, f=150.0, dai=.13, cao=1.25, seed=0):
    """Cóc nghiến: ộp."""
    r = np.random.default_rng(seed)
    n = int(dai * SR)
    q = np.arange(n) / n
    ph = np.cumsum(f * (1 + (cao - 1) * q)) / SR
    s = (np.clip(1 - (ph % 1) / .28, 0, 1) - .14) + .12 * r.standard_normal(n)
    rung = .45 + .55 * np.clip(np.sin(2 * np.pi * 46 * np.arange(n) / SR), 0, 1)
    y = sum(a * svf(s * rung, np.interp(q, [0, 1], c), k, 1) for a, c, k in ((1, (420, 760), 6), (.7, (1150, 1500), 7), (.25, (2600, 2800), 5)))
    return fades(chuan(y * np.sin(np.pi * q ** .6) ** .7, v), .004, .02)


# ------------------------------------------------------------ đêm và nước ---
def de_men(dur, v=1.0, seed=0):
    """Dế: mấy con, mỗi con một cao độ, gáy ba nhịp một."""
    r = np.random.default_rng(seed)
    n = int(dur * SR)
    o = np.zeros((n, 2))
    for f, p, ck, g in ((4380, -.75, .46, 1), (4720, .55, .53, .8), (5080, -.2, .71, .45), (4130, .9, .62, .6)):
        a = r.uniform(0, .3)
        while a < dur - .12:
            for j in range(3):
                q = tt(.017)
                s = np.sin(2 * np.pi * f * (1 + .004 * r.normal()) * q) * np.sin(np.pi * np.arange(len(q)) / len(q)) ** .8
                put(o, s, a + j * .026, g * r.uniform(.7, 1), p)
            a += ck * r.uniform(.94, 1.08)
    t = np.arange(n) / SR
    o += .05 * np.stack([np.sin(2 * np.pi * 6240 * t), np.sin(2 * np.pi * 6310 * t)], 1) * (.6 + .4 * np.sin(2 * np.pi * 31 * t))[:, None]
    return fades(o * v * .30, .6, .6)


def la_tre(dur, v=1.0, seed=4):
    """Gió qua lá tre."""
    r = np.random.default_rng(seed)
    n = int(dur * SR)
    t = np.arange(n) / SR
    g = .35 + .65 * np.clip(.5 + .5 * np.sin(2 * np.pi * .27 * t + 1) + .25 * np.sin(2 * np.pi * .61 * t), 0, 1.2)
    x = np.stack([svf(r.standard_normal(n), 1500 + 2500 * g, .8, 1) for _ in (0, 1)], 1) * (g ** 2)[:, None]
    return fades(x * v * .30, .8, .8)


def giot(v=1.0, f=880.0, dur=.5):
    """Một giọt nước."""
    t = tt(dur)
    x = np.sin(2 * np.pi * np.cumsum(f * (1 + 1.1 * (1 - np.exp(-t / .022)))) / SR) * np.exp(-t / .055) * (1 - np.exp(-t / .002))
    return fades(x * v, .001, .1)


def thac(dur, bao, v=1.0, seed=8):
    """Thác nước: bao = [(giây, mức)]."""
    r = np.random.default_rng(seed)
    n = int(dur * SR)
    a = curve(bao, n)
    w = r.standard_normal((n, 2))
    x = filt(w, "band", [90, 700]) * 1.0 + filt(w, "band", [700, 6500]) * .75
    m = filt(r.standard_normal((n, 2)), "lowpass", 14)
    return fades(x * (1 + .5 * m / m.std()) * a[:, None] * v * .5, .02, .05)


def dien(v=1.0):
    """Khêu đèn: xoẹt, phụt."""
    t = tt(.9)
    n = nz(len(t), 2)
    a = filt(n, "band", [2500, 9000]) * (np.exp(-((t - .035) / .020) ** 2))[:, None] * .7
    e = (1 - np.exp(-np.clip(t - .06, 0, 9) / .012)) * np.exp(-np.clip(t - .06, 0, 9) / .13)
    b = filt(n, "band", [90, 900]) * e[:, None] * 1.3 + filt(n, "band", [900, 3200]) * (e ** 1.5)[:, None] * .35
    return fades((a + b) * v, .002, .2)


def rong_gam(dur=1.7, v=1.0, seed=6):
    """Rồng gầm: dây thanh trầm rung theo cục, cổ họng mở rồi khép."""
    r = np.random.default_rng(seed)
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = curve([(0, 48), (.10, 86), (.40, 74), (.9, 52), (dur, 33)], n)
    s = np.zeros(n)
    for d in (1, 1.013, .985, .5):
        s += 2 * ((np.cumsum(f * d) / SR + r.random()) % 1) - 1
    cuc = 1 + .85 * np.sin(2 * np.pi * np.cumsum(26 + 7 * np.sin(2 * np.pi * 1.7 * t)) / SR) + .35 * filt(r.standard_normal(n), "lowpass", 60) * 12
    x = (.32 * s + .55 * r.standard_normal(n) * (.4 + .6 * np.clip(s, 0, 1))) * np.clip(cuc, 0, 3)
    F = [(0, 260), (.14, 820), (.45, 640), (dur, 230)], [(0, 700), (.14, 1650), (.5, 1250), (dur, 620)], [(0, 2000), (.2, 3300), (dur, 1700)]
    o = np.zeros((n, 2))
    for c in (0, 1):
        y = sum(a * svf(x * (1 + .1 * r.standard_normal(n)), curve([(p, q * (1 + (.03 if c else -.03))) for p, q in z], n), k, 1) for a, z, k in zip((1, .75, .4), F, (2.6, 3, 2.5)))
        o[:, c] = np.tanh(2.6 * y)
    e = np.minimum(1, t / .035) * np.exp(-np.clip(t - .55, 0, 9) / (dur * .26))
    return fades(chuan(o * e[:, None], v), .003, .2)


def tach_van(v=1.0, f=1.0, seed=0):
    """Thanh ván lật: tạch."""
    r = np.random.default_rng(seed)
    t = tt(.11)
    x = res(t, ((760 * f, 1, .016), (1340 * f, .7, .010), (2600 * f, .4, .005))) + .8 * filt(r.standard_normal(len(t)), "band", [1200, 6500]) * np.exp(-t / .005)
    return fades(x * v * .6, .0003, .02)


def dan_len(dur, m0, m1, v=1.0, seed=0):
    """Tiếng dâng lên trước cú lớn: nhiễu và răng cưa cùng vuốt lên."""
    r = np.random.default_rng(seed)
    n = int(dur * SR)
    q = np.arange(n) / n
    f = hz(m0 + (m1 - m0) * q ** 1.5)
    s = sum(2 * ((np.cumsum(f * d) / SR + r.random()) % 1) - 1 for d in (1, 1.008, .992, 2.003)) / 3
    x = np.stack([svf(r.standard_normal(n), 500 * 16 ** q, 1.4, 1) + .30 * svf(s * (1 + .03 * r.standard_normal(n)), 500 * 12 ** q, 1.2, 0) for _ in (0, 1)], 1)
    return fades(chuan(x * (q ** 2.0)[:, None], v), .02, .006)


def loe(dur=.30, v=1.0, seed=9):
    """Vệt sáng quét qua mực ướt: chùm bồi âm cao lần lượt sáng lên từ trái sang phải."""
    r = np.random.default_rng(seed)
    n = int((dur + .5) * SR)
    t = np.arange(n) / SR
    o = np.zeros((n, 2))
    for i in range(26):
        q = i / 25
        f = np.exp(np.interp(q, [0, 1], np.log([2300, 7800])) + r.normal(0, .10))
        a = np.exp(-np.abs(t - q * dur) / np.where(t < q * dur, .035, .11))
        o += doi(np.sin(2 * np.pi * f * t + r.uniform(0, 6)) * a, -.85 + 1.7 * q) * r.uniform(.4, 1)
    x = np.stack([svf(r.standard_normal(n), np.interp(t, [0, dur, dur + .5], [2500, 9000, 7000]), 1.0, 1) for _ in (0, 1)], 1)
    o += quet(x * np.exp(-((t - dur * .5) / (dur * .30)) ** 2)[:, None], -.8, .8) * 1.6
    return fades(chuan(o, v), .01, .2)


def mu_vai(v=1.0, seed=0):
    """Mũ cử nhân đáp xuống đầu: phụp."""
    r = np.random.default_rng(seed)
    t = tt(.22)
    x = .9 * np.sin(2 * np.pi * np.cumsum(120 + 90 * np.exp(-t / .012)) / SR) * np.exp(-t / .040) + 1.6 * filt(r.standard_normal(len(t)), "band", [250, 1800]) * np.exp(-t / .020)
    x += .25 * filt(r.standard_normal(len(t)), "band", [3000, 9000]) * np.exp(-((t - .030) / .018) ** 2)
    return fades(np.tanh(x) * v * .8, .001, .05)


def phim_go(v=1.0, f=1.0, seed=0):
    """Phím máy tính xách tay."""
    r = np.random.default_rng(seed)
    t = tt(.09)
    x = filt(r.standard_normal(len(t)), "band", [1500, 8000]) * np.exp(-t / .003) + .6 * np.sin(2 * np.pi * 260 * f * t) * np.exp(-t / .012) + .5 * np.sin(2 * np.pi * 2300 * f * t) * np.exp(-t / .005)
    return fades(x * v * .6, .0003, .02)
