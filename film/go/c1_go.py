"""0,0 – 4,5 s. GÕ: chữ dát vàng rung lên, các vành sóng quanh chữ co thành mặt trống có ngôi sao ở giữa."""
from chung import *
import trong

HIT = [T(1), T(1, 3), T(1, 4), T(1, 4, 2), T(1, 4, 3), T(2)]          # các cú gõ của ô nhịp đầu
Z = .53                                                              # cỡ mặt trống khi vừa thành hình
EDGE = [214, 258, 302, 344, 354, 523, 566, 571, 693, 736, 741, 887, 922, 970, 998]
SPD, LAM = 1250, 46


def _word(t):
    """(tỉ lệ chữ, độ biến hình chữ -> sao)"""
    k = io(ramp(t, T(1, 3) - .02, T(2)), 2.6)
    s = lerp(1, .15, k)
    hit = 1 + .07 * math.exp(-max(0, t - T(1)) / .05) if t >= T(1) else 1
    for h in HIT[1:5]:
        if t >= h:
            hit += .028 * math.exp(-(t - h) / .06)
    return s * hit, sss(ramp(t, T(1, 4) - .10, T(2) - .03))


def _lines(t):
    """Vành sóng (khoảng cách tới mép hình, px): đợt đầu toả ra, đợt sau dừng đúng chỗ các vành của trống."""
    o = []
    for h, n, a in ((T(1), 5, 1), (T(1, 3), 0, 1)):
        for j in range(n):
            d = t - h - j * .062
            if d > 0:
                x = SPD * d * (1 + .35 * d) + 6
                o.append((x, 1.0 + 2.4 * math.exp(-d / .5), GOLD, a * (1 - ramp(d, .45, 1.15)) * (1 - .12 * j), 2.2 + 5 * d))
    for i, r in enumerate(EDGE):
        e = lerp(T(1, 3), T(1, 4, 3) + .02, 1 - i / (len(EDGE) - 1))
        if t > e:
            k = out(ramp(t, e, T(2) + .02), 2.4)
            over = 1 + .16 * math.sin(math.pi * k) * (1 - k)
            o.append((max((r - 205) * Z * k * over, 2 + 3 * k), lerp(3.2, 1.5, k), GOLD, min(1, (t - e) / .05), 1.3))
    return o


def _inner(t):
    """Nét khắc chạy bên trong nét chữ sau mỗi cú gõ."""
    o = []
    for h, a in ((T(1), 1), (T(1, 3), .9), (T(1, 4), .7), (T(1, 4, 2), .7), (T(1, 4, 3), .7)):
        d = t - h
        if 0 <= d < .8:
            for j in range(5):
                o.append((-(10 + 300 * d + j * 15), 2.1 * math.exp(-d / .35), THEN, a * math.exp(-d / .42) * (1 - .14 * j), 1.4))
    return o


def paint_go(S, t):
    x, y, _ = shake(t, [(T(1), 16), (T(1, 3), 9), (T(1, 4), 5), (T(1, 4, 2), 5), (T(1, 4, 3), 5)])
    cx, cy = 960 + x, 556 + y - 16 * _word(t)[1]
    if t < T(1):                                                     # sóng chụm vào tâm trước cú gõ
        d = T(1) - t
        rip = [(cx, cy, 2300 * d ** 1.15 + 20 * i, 90, -.75 * ramp(t, .0, .3) * (1 - .3 * i)) for i in (0, 3)]
        L = (960 + 500 * d, 260 + 280 * (1 - 2 * d), 760)
        S.ground(L=L, rip=rip, coat=.014 * ramp(t, 0, .4), spot=.05 + .16 * ramp(t, .2, .5) ** 3, fleck=1.5)
        return dict(vig=.32)
    d = t - T(1)
    L = (lerp(420, 1500, ss(ramp(t, T(1), T(2)))), 170, 820)
    rip = wave(t, [(h, cx, cy, 1.0 if i in (0, 1) else .55) for i, h in enumerate(HIT[:5])])
    s, k = _word(t)
    fl = math.exp(-d / .09)
    par = dict(L=L, rip=rip, expo=1 + 1.1 * fl)
    S.ground(**par, coat=.013 + .05 * fl)
    spray(S, T(1), cx, cy, "go", 7000, 1500, .22, 1.0, 1)
    spray(S, T(1, 3), cx, cy, "go", 4500, 1300, .22, .9, 2)
    prof = profile(_lines(t) + _inner(t) if t < T(1, 4) + .1 else _lines(t), -260, 2400, fillin=GOLD)
    S.layer(pre=lambda S: S.rings(sdf("go"), (cx, cy, s), sdf("sao"), (cx, cy, Z), 2.0, k, prof, -260, .5),
            M=flat(cx=cx, cy=cy, z=lerp(1, .8, k)).par()["M"], relief=1.2, tu=700 * (1 - k) + 420 * k, tv=560 * (1 - k) + 829 * k,
            sp2=1.0, **par)
    return dict(bloom=.10 + .12 * fl, halo=.06 + .10 * fl, vig=.22)


# --- mặt trống nghiêng sang phải, câu chữ bên trái ------------------------------------------------------------
def view(t):
    k = io(ramp(t, T(2) + .04, T(2, 3)), 2.8)
    j = ramp(t, T(2), T(3))
    x, y, r = shake(t, [(T(2), 13), (T(2, 3), 8)])
    return tilt(0, 0, pitch=lerp(0, 34, k) + 3 * j * k, yaw=lerp(0, -17, k), roll=lerp(0, 7, k) + r, zoom=lerp(Z, .80, k) * (1 + .05 * j),
                D=2600, cx=lerp(960, 1496, k) + x, cy=lerp(540, 590, k) + y)


ORDER = ["sao", "v1", "v2", "v3", "nguoi", "v4", "huou", "v5", "chim", "v6", "v7", "vien"]


def paint_trong(S, t):
    V = view(t)
    hits = [(T(2) + i * TRI, 0, 0, .9 if i % 3 == 0 else .4) for i in range(12)]
    rip = wave(t, hits, c=2700, w=80, amp=.8, tau=.30)
    L = (lerp(700, 1500, ramp(t, T(2), T(3))), 120, 760)
    d = t - T(2)
    fl = math.exp(-max(0, d) / .10)
    S.ground(L=L, coat=.012 + .04 * fl, rip=[(V.pt(0, 0) + (r[2] * .75, r[3], r[4] * .8)) for r in rip])
    on = {n: expo(ramp(t, T(2) + max(0, i - 1) * TRI * .58 - .02, T(2) + max(0, i - 1) * TRI * .58 + .22), 6) for i, n in enumerate(ORDER)}
    spin = lambda t: .10 * (t - T(2)) + .5 * inn(ramp(t, T(2, 3), T(3)), 2)

    def d_(c, t):
        v = view(t)
        v.on(c)
        q = spin(t)
        c.drawCircle(0, 0, 1000, ink(THEN))
        for r in EDGE:
            c.drawCircle(0, 0, r, line(GOLD, 3.8))
        trong.drum(c, on, base=False, rot=dict(nguoi=q + (1 - on["nguoi"]) * .5, huou=-q * .8 - (1 - on["huou"]) * .5, chim=q * 1.2 + (1 - on["chim"]) * .5, v7=-q, v2=q * 1.5), ph=.08)
    S.layer(d_, **V.par(L=L, rip=rip, texs=.8, expo=1 + .7 * fl, relief=1.1, **SAO))
    burst(S, T(2), 960, 540, 4200, 2100, .22, 1.0, 200, key=3)
    a, b, e = T(2) + .06, T(2, 3) - .07, T(3) + .1
    S.layer(lambda c, t: (words(c, t, "2.000", 90, 594, 130, a + .05, b, BIG, GOLD, dur=.34), words(c, t, "ngôi", 92, 548, 184, b + .24, e, BIG, GOLD, dur=.3),
                          words(c, t, "sao", 92, 736, 184, b + .24 + TRI, e, BIG, GOLD, dur=.3)), K=4, rows=(330, 840), L=(500, 100, 700), relief=1.1, tu=300, tv=1500)
    caption(S, ("hơn", 98, 432, 74, a, b), ("năm trước", 98, 692, 74, a + .12, b), ("ta gõ vào một", 98, 356, 72, b + .15, e))
    return dict(bloom=.10 + .10 * fl, halo=.06 + .08 * fl, vig=.22)


def paint(S, t):
    return paint_go(S, t) if t < T(2) else paint_trong(S, t)
