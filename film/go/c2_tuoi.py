"""4,5 – 6,5 s. Gõ qua các thời: mặt trống, mõ, con dấu, ba phím G-O-X (kiểu Telex) – cùng một khối tự biến hình theo phách."""
from chung import *
import c1_go

X, Y = 960, 552
# (lúc gõ, hình khối, nền, chất khối, chất chữ, chữ)
ACT = [(T(3), "tron", SON, EGG, THEN, "TÙNG"), (T(3, 2), "mo", THEN, SON, GOLD, "CỐC"), (T(3, 3), "an", EGG, SON, EGG, "CỘP"),
       (T(3, 4), "phim", GOLD, THEN, GOLD, "G"), (T(3, 4, 2), "phim", GOLD, THEN, GOLD, "O"), (T(3, 4, 3), "phim", GOLD, THEN, GOLD, "X")]
END = T(4)
SZ = {"TÙNG": fit("TÙNG", 640), "CỐC": fit("CỐC", 640, 250), "CỘP": fit("CỘP", 560, 300), "G": 330, "O": 330, "X": 330}


def idx(t):
    return max(i for i, a in enumerate(ACT) if t >= a[0] - 1e-6)


def press(t, i):
    """Khối nảy sau cú gõ: tỉ lệ và độ lún."""
    d = t - ACT[i][0]
    if i < 3:
        return 1 - .075 * math.exp(-d / .07) * math.cos(TAU * 5 * d), 0
    return 1 - .045 * (1 - ss(ramp(d, .03, .12))), 20 * (1 - ss(ramp(d, .035, .13)))


def mallet(c, t, t0, a0, L, m1, m2, x=X + 40, y=Y - 120, lead=.30, r=1.0):
    """Dùi: vung xuống, chạm đúng lúc gõ rồi bật ra."""
    d = t - t0
    k = out(cl(d / .42), 2.2) if d >= 0 else 2.6 * inn(cl(-d / lead), 1.7)
    c.save()
    c.translate(x, y)
    c.scale(r, r)
    c.rotate(a0 - 34 * k)
    c.translate(70 * k, -300 * k)
    c.drawPath(strip([(0, 0), (L, -L * .62)], np.array([15.0, 11.0])), ink(m1))
    c.drawCircle(0, 0, 56, ink(THEN)); c.drawCircle(0, 0, 50, ink(m2)); c.drawCircle(0, 0, 50, line(GOLD, 6))
    c.restore()


def detail(c, t, i):
    """Nét trang trí trên khối thứ i."""
    d = t - ACT[i][0]
    k = expo(cl(d / .16), 5)
    if i == 0:                                                       # mặt da trống cái: đinh tán và vành đen
        c.drawCircle(0, 0, 372, line(THEN, 7))
        for j in range(40):
            a = j * TAU / 40 + .05 * (1 - k)
            c.drawCircle(394 * math.cos(a), 394 * math.sin(a), 11 * k, ink(GOLD)); c.drawCircle(394 * math.cos(a), 394 * math.sin(a), 11 * k, line(THEN, 2.4))
    elif i == 1:                                                     # mõ: miệng hở, vảy vàng
        c.drawPath(strip(bez((-470, 214), ((-250, 262), (0, 262), (196, 214))), 13), ink(THEN)); c.drawCircle(204, 211, 31, ink(THEN)); c.drawCircle(204, 211, 38, line(GOLD, 5))
        for s in (-1, 1):
            for j in range(4):
                c.drawPath(poly(bez((s * (300 + 26 * j), -170 + 20 * j), ((s * (356 + 26 * j), -120), (s * (376 + 24 * j), -40), (s * (366 + 24 * j), 40)))), line(GOLD, 6, k, "round"))
    elif i == 2:                                                     # con dấu: hai đường viền khắc
        for w, q in ((640, 9), (606, 4)):
            c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-w / 2, -w / 2, w, w), 20, 20), line(EGG, q))
    else:                                                            # phím: mặt lõm
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-262, -270, 524, 490), 62, 62), line(GOLD, 5))
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-304, -291, 608, 582), 80, 80), line(GOLD, 2.4, .55))


def paint(S, t):
    i = idx(t)
    t0, key, bg, body, tc, s = ACT[i]
    d = t - t0
    prev = ACT[i - 1] if i else None
    x, y, _ = shake(t, [(a[0], 12 if n < 3 else 6) for n, a in enumerate(ACT)])
    cx, cy = X + x, Y + y
    if i == 0:                                                       # khối đầu tiên bật ra từ chính ngôi sao
        u, v = c1_go.view(t).pt(0, 0)
        q = out(cl(d / .16), 2.6)
        cx, cy = lerp(u, cx, q), lerp(v, cy, q)
    hits = [(a[0], cx, cy, 1 if n < 3 else .3) for n, a in enumerate(ACT)]
    rip = wave(t, hits, w=80, amp=.8, tau=.22)
    n = min(i, 3)                                                    # ba phím gõ liền nhau: đèn trượt một mạch và chỉ nháy nhẹ, để cả khung không chớp quá 3 lần một giây
    L = (560 + 160 * n + 300 * (t - ACT[n][0]), 130, 780)
    fl = math.exp(-d / .07) * (1 if i < 3 else .12)
    par = dict(L=L, rip=rip, expo=1 + .5 * fl, sp1=.36, sp2=.7)

    if i in (4, 5):                                                  # ba phím chung một nền
        S.ground(bg, tu=260, tv=1240, **par)
    else:
        if i == 0:
            c1_go.paint_trong(S, t)
        else:
            S.ground(prev[2], tu=260, tv=1240, **par)
        ox, oy = c1_go.view(t).pt(0, 0) if i == 0 else (cx, cy)

        def gd(c, t):
            r = (90 if i == 0 else 380) + 1500 * out(cl((t - t0 + .012) / .17), 1.9)
            c.drawCircle(ox, oy, r, ink(bg)); c.drawCircle(ox, oy, r, line(GOLD, 16)); c.drawCircle(ox, oy, r + 22, line(GOLD, 5))
        S.layer(gd, tu=260, tv=1240, **par)
    # khối: biến hình từ khối trước, kèm vành sóng khắc trên nền
    z, dy = press(t, i)
    k = 1.0 if i in (4, 5) else spring(d + .012, 6.2, .52)
    a, b = (prev[1] if prev else "nut"), key
    ln = THEN if bg in (GOLD, EGG) else GOLD
    B = [(6 + 1500 * q + 0 * j, 2 + 5 * math.exp(-q / .2), ln, max(0, 1 - q / .5) * .9, 1.5 + 6 * q) for j in range(5) if (q := d - .035 * j) > 0]
    B += [(9, 9, THEN if body != THEN else GOLD, 1), (-4, 5, GOLD if body != THEN else GOLD, 1)] if i != 2 else []
    if i >= 3:
        B += [(34, 13, THEN, .9, 6)]
    pr = profile(B, -560, 1500, fillin=body)
    S.layer(pre=lambda S: S.rings(sdf(a), (cx, cy + dy, z), sdf(b), (cx, cy + dy, z), 2.0, k, pr, -560, .5), relief=1.5, tu=900 + 130 * i, tv=350, **par)

    def top(c, t):
        z, dy = press(t, i)
        c.save()
        c.translate(cx, cy + dy)
        q = z * ((68 + 347 * spring(t - t0 + .012, 6.2, .52)) / 415 if i == 0 else 1)      # khối đầu còn đang nở: chữ nở theo
        c.scale(q, q)
        detail(c, t, i)
        g = text(BIG, s, SZ[s])
        jit = [kick(t - t0 - .01 * n, 9, .07) * 16 for n in range(len(g.glyphs))]
        for n, q in enumerate(g.glyphs):
            c.save(); c.translate(-g.w / 2 + q.x, capmid(SZ[s]) - (10 if i > 2 else 0) + jit[n] * (1 if n % 2 else -1) * (i < 3)); c.drawPath(q.path, ink(tc)); c.restore()
        c.restore()
        if i == 0:
            mallet(c, t, t0, 0, 900, THEN, SON)
        if i == 1:
            mallet(c, t, t0, 8, 900, GOLD, EGG)
    S.layer(top, tu=500, tv=1200 + 90 * i, **par)
    if i >= 3:                                                       # chữ đang gõ trong ô nhỏ phía trên
        w = ("g", "go", "gõ")[i - 3]
        S.layer(lambda c, t: (text(SM, w, 128).draw(c, 960, 156, ink(THEN), .5), c.drawRect(skia.Rect.MakeXYWH(960 + text(SM, w, 128).w / 2 + 14, 56, 9, 116), ink(THEN))), K=1, rows=(20, 230), relief=0, **par)
    if i < 3:
        burst(S, t0, cx, cy, 2200, 2300, .2, .6, 380, key=20 + i)
    return dict(bloom=.09 + .08 * fl, halo=.05 + .05 * fl, vig=.24)
