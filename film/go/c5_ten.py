"""10,5 – 12,5 s. Tên: ngôi sao thu lại thành dấu chấm của 6.3, máy lùi ra lộ GPT-6.3 ASTRA thếp vàng trên nền son."""
from chung import *
import trong

A, B, C, E_ = T(6), T(6, 2), T(6, 3), T(7)
X0, WD = 150, 1620
S1, S2 = fit("GPT-6.3", WD), fit("ASTRA", WD)
G1, G2 = text(BIG, "GPT-6.3", S1), text(BIG, "ASTRA", S2)
Y1, Y2 = 470, 868
GL = {i: g for i, g in enumerate(G1.glyphs)}
DOT = GL[5]
DX, DY, DR = X0 + DOT.cx, Y1 - 62, .175 * S1                          # dấu chấm: tâm và bán kính mặt trống
SX0, SX1 = X0 + GL[4].x, X0 + G1.w                                    # bề ngang riêng của "6.3"


def cam(t):
    k = io(ramp(t, B - .10, B + .42), 2.6)
    z0 = 1660 / (SX1 - SX0)
    z = lerp(z0 * lerp(1, 1.05, ramp(t, A, B)), 1.0, k) * (1 + .035 * ramp(t, C, E_))
    x, y, _ = shake(t, [(A, 18), (C, 16)])
    return lerp((SX0 + SX1) / 2, 960, k) - x, lerp(Y1 - capmid(S1), 560, k) - y, z


def dot(t):
    """(tỉ lệ mặt trống, x, y) trên màn hình của dấu chấm."""
    u, v, z = cam(max(t, A))
    return DR * z / 1000, 960 + (DX - u) * z, 540 + (DY - v) * z


@lru_cache(None)
def bui_astra(n, seed):
    """Điểm bụi trên mặt chữ ASTRA."""
    return np.stack(hat_chu(moved(G2.path, X0, Y2), n, seed), 1)


def letters(c, t):
    p = ink(GOLD)
    for i, q in GL.items():
        if i == 5:
            continue
        a = A if i > 3 else B + (3 - i) * .045
        k = expo(ramp(t, a - .05, a + .16), 7)
        if k <= 0:
            continue
        dx = (-(1 - k) * 520 if i <= 4 else (1 - k) * 520)
        c.drawPath(moved(q.path, X0 + q.x + dx, Y1), p)
    for i, q in enumerate(G2.glyphs):
        a = C - .045 + .018 * abs(i - 2)
        k = expo(ramp(t, a, a + .16), 7)
        if k > 0:
            c.save()
            c.translate(X0 + q.x + q.adv / 2, Y2 + (1 - k) * 260)
            c.scale(1, 1 + .5 * (1 - k))
            c.drawPath(moved(q.path, -q.adv / 2), ink(GOLD, min(1, k * 2)))
            c.restore()


def paint(S, t):
    d = t - A
    V = flat(*cam(t))
    z, cx, cy = dot(t)
    fl, f2 = math.exp(-d / .09), math.exp(-max(0, t - C) / .10) * (t >= C)
    L = (lerp(420, 1560, ss(ramp(t, A, E_))), 150, 800)
    rip = wave(t, [(A, cx, cy, 1.2), (B, cx, cy, .8), (C, 960, 760, 1.2)], c=2500, amp=.9, tau=.3)
    par = dict(L=L, rip=rip, expo=1 + .6 * fl + .5 * f2)
    if d < .25:
        S.ground(**par)
        S.layer(lambda c, t: (c.drawCircle(cx, cy, (r := 100 + 1900 * out(cl((t - A + .012) / .2), 1.9)), ink(SON)), c.drawCircle(cx, cy, r, line(GOLD, 16)), c.drawCircle(cx, cy, r + 24, line(GOLD, 5))),
                tu=700, tv=300, **par)
    else:
        S.ground(SON, tu=700, tv=300, mott=.9, **par)
    # vành khắc chìm toả từ dấu chấm trên nền son
    def r_(c, t):
        flat(*cam(t)).on(c)
        for i in range(16):
            e = ramp(t, A + .02 + .012 * i, A + .4 + .02 * i)
            if e > 0:
                c.drawCircle(DX, DY, DR * 1.25 + (30 + 92 * i) * out(e, 3), line(THEN, 5, .55)); c.drawCircle(DX, DY, DR * 1.25 + (38 + 92 * i) * out(e, 3), line(GOLD, 1.6, .55))
    S.layer(r_, **par)
    sh = lambda c, t: (flat(*cam(t)).on(c), c.translate(9, 13), letters(c, t))
    S.layer(lambda c, t: (c.saveLayerAlpha(None, 150), sh(c, t), c.restore()) if False else sh(c, t), metal=1, amb=0, dif=0, sp1=0, sp2=0, hole=0, relief=0, coat=0, spot=0, expo=.35)
    S.layer(lambda c, t: (flat(*cam(t)).on(c), letters(c, t)), **V.par(relief=1.4, texs=1.0, tu=80, tv=1500, sp2=1.05, **par))

    def dr(c, t):
        z, cx, cy = dot(t)
        c.translate(cx, cy); c.scale(z, z)
        c.drawCircle(0, 0, 1040, ink(THEN))
        trong.drum(c, rot=dict(sao=-.4 * d, nguoi=.5 * d, chim=.7 * d, huou=-.5 * d), ph=2 * (t - A))
    S.layer(dr, **View(np.array([[z, 0, cx], [0, z, cy], [0, 0, 1.0]])).par(texs=.35, relief=.8, **{**SAO, "tu": 420, "tv": 829}, **par))
    caption(S, ("astra: tiếng Latinh, nghĩa là những vì sao", 960, 990, 50, T(6, 3, 3), E_ + 1, dict(anchor=.5)), L=L)
    burst(S, A, cx, cy, 4200, 2600, .24, 1.0, 120, key=40)
    vun(S, C, *V.pt(960, Y2 - 130), 1400, 300, 5200, 1900, .24, 1.0, 41, hat=V.pts(bui_astra(5200, 41)).T)
    return dict(bloom=.10 + .10 * max(fl, f2), halo=.05 + .07 * max(fl, f2), vig=.34)
