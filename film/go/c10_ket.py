"""29,5 – 33 s. Con trỏ nhấp nháy: "Đến lượt bạn gõ." Phím cuối cùng giáng xuống, trống nổ ra, rồi thu về thành dấu chấm của tên."""
from chung import *
import c5_ten as ten
import c9_tubinh
import trong

A, W4, HIT, NAME, ASTRA, LOI = T(15, 3), [T(15, 3, 2), T(15, 3, 3), T(15, 4), T(15, 4, 2)], T(16), T(16, 1, 2), T(16, 2), T(16, 2, 3)
CAU, SZ, CY = ["Đến", "lượt", "bạn", "gõ."], 128, 540
Z, UX, UY = .80, 960, 664                                            # cỡ và tâm của khối tên trên khung cuối


def cau(t):
    """(phần câu đã gõ, bề rộng, bề rộng đã làm mượt để câu luôn nằm giữa)."""
    n = sum(t >= a - .001 for a in W4)
    w = [0] + [text(SM, " ".join(CAU[:i]), SZ).w for i in range(1, 5)]
    m = w[0]
    for i, a in enumerate(W4):
        m = lerp(m, w[i + 1], out(ramp(t, a - .02, a + .15), 3))
    return n, w[n], m


def chu(c, t):
    n, w, m = cau(t)
    k = expi(ramp(t, HIT - .17, HIT), 4)                             # cả câu bị hút vào giữa trước cú gõ cuối
    c.translate(960, CY); c.scale(1 - k, 1 - .9 * k); c.translate(-960, -CY)
    x0 = 960 - m / 2
    y0 = CY + capmid(SZ, SM)
    x = x0
    for i in range(n):
        g = text(SM, CAU[i], SZ)
        j = expo(cl((t - W4[i] + .02) / .14), 6)
        c.save(); c.translate(x + g.w / 2, y0 + (1 - j) * 26); c.scale(1 + .12 * (1 - j), 1 + .12 * (1 - j)); c.translate(-g.w / 2, 0)
        c.drawPath(g.path, ink(GOLD if i == 3 else EGG))
        c.restore()
        x = x0 + text(SM, " ".join(CAU[:i + 1]) + " ", SZ).w
    if t < W4[0] and (t - A) % .5 > .30:
        return
    cx = x0 + (text(SM, " ".join(CAU[:n]), SZ).w + 20 if n else 0) + (0 if n else 0)
    r = c9_tubinh.CON
    s = 1 + .5 * math.exp(-(t - A) / .05) if n == 0 else 1
    c.drawRect(skia.Rect.MakeXYWH(cx - r[0] / 2 * s, CY - r[1] / 2, r[0] * s, r[1]), ink(GOLD))


def dia(t):
    """Mặt trống: nổ ra ở giữa, rồi thu về chỗ dấu chấm. (tỉ lệ, x, y)."""
    d = t - HIT
    k = io(ramp(t, NAME, ASTRA + .02), 2.8)
    s0 = .60 * (.04 + .96 * out(cl((d + .015) / .13), 2.2)) * (1 + .05 * d)
    q = nhin(t)
    x, y = q.pt(ten.DX, ten.DY)
    s1 = ten.DR * q.F[0, 0] / 1000
    return s0 * (s1 / s0) ** k, lerp(960, x, k), lerp(CY, y, k)


def nhin(t):
    x, y, _ = shake(t, [(HIT, 26), (ASTRA, 12)])
    return flat(UX - x, UY - y, Z * (1 + .030 * ramp(t, HIT, 33)), 0, 960, 500)


def khoi_ten(c, t):
    """Chữ bung ra hai bên từ sau mặt trống; ASTRA trồi lên ở phách hai."""
    for i, q in ten.GL.items():
        if i == 5:
            continue
        x1 = ten.X0 + q.x + q.adv / 2
        k = expo(ramp(t, NAME + .07 + .024 * abs(i - 5), NAME + .40 + .024 * abs(i - 5)), 6)
        if k > 0:
            c.save()
            c.translate(lerp(ten.DX, x1, k), lerp(ten.DY + 40, ten.Y1, k)); c.scale(lerp(.25, 1, k), lerp(.25, 1, k))
            c.drawPath(moved(q.path, -q.adv / 2), ink(GOLD, cl(k * 2)))
            c.restore()
    for i, q in enumerate(ten.G2.glyphs):
        a = ASTRA - .075 + .014 * i
        k = expo(ramp(t, a, a + .15), 7)
        if k > 0:
            c.save(); c.translate(ten.X0 + q.x + q.adv / 2, ten.Y2 + (1 - k) * 260); c.scale(1, 1 + .5 * (1 - k))
            c.drawPath(moved(q.path, -q.adv / 2), ink(GOLD, min(1, k * 2)))
            c.restore()


def chim(c, t):
    """Đàn chim bung khỏi mặt trống, bay vòng rộng dần."""
    d = t - HIT
    s, x, y = dia(t)
    e = out(cl(d / 2.3), 1.7)
    for i in range(trong.N_CHIM):
        r = 480 + 1250 * e + 90 * math.sin(i * 2.4)
        c.save()
        c.translate(lerp(960, x, .5), lerp(CY, y, .5))
        trong.place(c, r, i * TAU / trong.N_CHIM + 1.15 * d + .5, lerp(.86, 1.7, e))
        trong.d_bird(c, (2 * d + i / 6) * trong.Q)
        c.restore()


def samples(t):
    return 9 if abs(t - HIT) < .2 or NAME < t < ASTRA + .1 else 6


def paint(S, t):
    d = t - HIT
    fl, f2 = math.exp(-max(0, d) / .10) * (d >= 0), math.exp(-max(0, t - ASTRA) / .10) * (t >= ASTRA)
    if t < HIT:
        rip = wave(t, [(A, 960, CY, .7)] + [(a, 960 + cau(a + .01)[1] / 2, CY, .35) for a in W4], c=1900, w=50, amp=.7, tau=.22)
        S.ground(L=(960, 300, 850), rip=rip, coat=.014)
        S.layer(chu, L=(960, 300, 850), gap=0, crink=.5, hole=0, tu=600, tv=300, relief=.8)
        return dict(bloom=.11, halo=.05, vig=.34)
    s, x, y = dia(t)
    V = nhin(t)
    L = (lerp(380, 1540, ss(ramp(t, HIT, 33))), 130, 820)
    rip = wave(t, [(HIT, 960, CY, 1.5), (ASTRA, 960, 700, 1.0), (T(16, 3), x, y, .5), (T(16, 4), x, y, .4)], c=2300, w=95, amp=1.0, tau=.42)
    par = dict(L=L, rip=rip, expo=1 + .8 * fl + .35 * f2)
    S.ground(**par, coat=.016)

    def vanh(c, t):                                                  # tiếng ngân: các vành mảnh toả mãi ra
        s, x, y = dia(t)
        for i in range(9):
            r = (190 * i + 260 * (t - HIT)) % 1710
            a = .55 * ss(cl(r / 260)) * (1 - r / 1710) * ss(ramp(t, HIT + .2, HIT + .9))
            if a > .01:
                c.drawCircle(x, y, r, line(GOLD, 2.4, a)); c.drawCircle(x, y, r + 9, line(GOLD, 1.3, a * .8))
    S.layer(vanh, L=L, relief=.5)
    S.layer(lambda c, t: (V_(t).on(c), khoi_ten(c, t)), **V.par(relief=1.35, texs=1.0, tu=80, tv=1500, sp2=1.05, **par))

    def dr(c, t):
        s, x, y = dia(t)
        c.translate(x, y); c.scale(s, s)
        c.drawCircle(0, 0, 1040, ink(THEN))
        trong.drum(c, ph=2 * (t - HIT), rot=dict(sao=-.35 * (t - HIT), nguoi=.5 * (t - HIT), chim=.6 * (t - HIT), huou=-.4 * (t - HIT)), figures=True)
    S.layer(dr, **View(np.array([[s, 0, x], [0, s, y], [0, 0, 1.0]])).par(texs=.5, relief=.95, **{**SAO, **par}))
    if d < 2.4:
        S.layer(chim, K=8, L=L, relief=1.1, crink=.6, expo=1.1)
    y0 = 906
    caption(S, ("trong ChatGPT, Codex và API", 960, y0, 60, LOI, 99, dict(anchor=.5)), L=L)
    caption(S, ("Phim nghệ thuật không chính thức  ·  Số liệu: OpenAI", 960, 1026, 38, T(16, 3), 99, dict(anchor=.5, a=.72, lag=.02)), L=L)
    if t > T(16, 3) and (t - T(16, 3)) % 1.0 < .5:                   # con trỏ còn chờ
        w = text(SM, "trong ChatGPT, Codex và API", 60).w
        S.layer(lambda c, t: c.drawRect(skia.Rect.MakeXYWH(960 + w / 2 + 14, y0 - 47, 6, 60), ink(GOLD)), rows=(y0 - 60, y0 + 30), L=L, hole=0)
    burst(S, HIT, 960, CY, 7000, 3600, .28, 1.3, 330, 1.8, key=120, ring=True)
    vun(S, ASTRA, *V.pt(960, ten.Y2 - 130), 1200, 240, 5200, 1700, .24, 1.0, 121, hat=V.pts(ten.bui_astra(5200, 121)).T)
    return dict(bloom=.11 + .12 * fl + .04 * f2, halo=.05 + .10 * fl, vig=.32)


V_ = nhin
