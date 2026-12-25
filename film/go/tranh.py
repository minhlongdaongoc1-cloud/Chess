"""Bức tranh sơn mài của cảnh THỨC: núi đá vôi, ruộng bậc thang, nhà sàn mái cong, thuyền dài, tre, sen, mây.

Mỗi vật có hai bản cùng một nét: ban đêm chỉ là nét vàng khắc trên then, ban ngày đủ son, vỏ trứng, vàng lá.
Toạ độ là toạ độ màn hình 1920 x 1080; k = độ hiện của vật (0 -> 1, có nảy).
"""
from chung import *
import trong

HZ = 716                                         # đường chân trời
WX, WY, WR = 1080, HZ + 6, 540                   # bánh xe ngày đêm: tâm, bán kính
MX, MY = 1180, 560                               # điểm mài bắt đầu lan
RJ = skia.Paint.kRound_Join


class But:
    """Cây bút: ngay = False thì mọi mảng đều là then và mọi nét đều là vàng."""

    def __init__(s, ngay):
        s.ngay = ngay

    def f(s, m, a=1.0):
        return ink(m if s.ngay else THEN, a)

    def l(s, w, m=GOLD, a=1.0):
        return line(m if s.ngay else GOLD, w, a, "round", RJ)


# --- núi đá vôi ---------------------------------------------------------------------------
@lru_cache(None)
def cot(w, h, seed):
    """Một cột núi: (viền kín, các nét vọng, búi cây)."""
    r = np.random.default_rng(seed)
    a = np.linspace(math.pi, 0, 120)
    p, q = r.uniform(.72, 1.08), r.uniform(.58, .80)
    nz = sum(r.normal(0, 1) * np.sin(f * a + r.uniform(0, TAU)) / f ** .7 for f in range(2, 19)) * .034
    lean = r.uniform(-.16, .16)

    def net(sx, sy, nk):
        x = w / 2 * sx * np.sign(np.cos(a)) * np.abs(np.cos(a)) ** p * (1 + nz * nk)
        y = -h * sy * np.sin(a) ** q * (1 + nz * 1.2 * nk)
        return np.stack([x + lean * -y, y], 1)
    v = net(1, 1, 1)
    e = []
    for i in range(1, 6):
        g = net(1 - .165 * i, 1 - .085 * i - .012 * i * i, 1 + .25 * i)
        for _ in range(2):
            c, l = r.uniform(.12, .88), r.uniform(.10, .26)
            i0, i1 = int(max(3, (c - l) * 119)), int(min(116, (c + l) * 119))
            if i1 - i0 > 8:
                e.append(strip(g[i0:i1], 1.9 * np.sin(np.linspace(0, math.pi, i1 - i0)) ** .6 + .3))
    b = []
    for _ in range(int(w / 26)):                 # cây bám trên vách
        i = int(r.uniform(14, 105))
        x, y = net(.94, .95, 1)[i]
        for z in r.uniform(-70, 70, 4):
            z = math.radians(z - 90)
            l = r.uniform(9, 19)
            b.append(trong.leaf(x, y + 5, x + l * math.cos(z), y + 5 + l * math.sin(z), 2.6))
    day = np.concatenate([v, [v[-1] + [0, 160], v[0] + [0, 160]]])                    # chân dài thêm để khi nảy lên không hở
    return poly(day, True), poly(v), join(e), join(b) if b else skia.Path()


def nui(c, P, k, x, w, h, seed, m=THEN):
    nen, v, e, b = cot(w, h, seed)
    c.save()
    c.clipRect(skia.Rect.MakeLTRB(-50, -200, 2000, HZ + 1))
    c.translate(x, HZ + (1 - k) * (h + 60))
    c.drawPath(nen, P.f(m))
    c.drawPath(e, ink(GOLD))
    c.drawPath(v, P.l(3.6))
    c.drawPath(b, P.f(SON) if P.ngay else ink(GOLD, .7))
    c.restore()


# --- ruộng bậc thang ------------------------------------------------------------------------------
@lru_cache(None)
def bac(cx, w, yb, H_, n, seed, skew):
    r = np.random.default_rng(seed)
    u = np.linspace(-1, 1, 150)
    f = [(r.uniform(2, 9), r.uniform(0, TAU), r.normal(0, 1), r.uniform(-.35, .35)) for _ in range(6)]
    o = []
    for i in range(n):
        q = i / n
        y = np.cos(u * math.pi / 2) ** (.95 + .25 * q) * (1 - q) ** 1.12
        y = y * (1 + sum(a * np.sin(fr * u * 2.2 + ph + dr * i) for fr, ph, a, dr in f) * .030)
        o.append(np.stack([cx + skew * q + u * w / 2 * (1 - .50 * q), yb - H_ * y], 1))
    return [(poly(np.concatenate([z, [[z[-1, 0], yb + 60], [z[0, 0], yb + 60]]]), True), poly(z)) for z in o]


def ruong(c, P, k, cx, w, yb, h, n, seed, skew, ms):
    """Các bậc mọc lên lần lượt từ ngoài vào trong; bờ dưới cong theo mép nước."""
    c.save()
    bo = bez((cx - w / 2 - 20, yb - 4), ((cx - w / 4, yb + 14), (cx, yb - 16), (cx + w / 2 + 20, yb + 8)))
    c.clipPath(poly(np.concatenate([bo, [(cx + w / 2 + 20, -300), (cx - w / 2 - 20, -300)]]), True), True)
    for i, (v, l) in enumerate(bac(cx, w, yb, h, n, seed, skew)):
        j = out(cl(k * 1.9 - .9 * i / n), 2.4) if k < 1 else 1
        if j <= 0:
            continue
        c.save()
        c.translate(0, (1 - j) * h * .8)
        m = ms[i % len(ms)]
        c.drawPath(v, P.f(m))
        c.drawPath(l, P.l(3.4, THEN if m == GOLD else GOLD))
        c.restore()
    c.restore()
    if k > .5:
        n = int(len(bo) * cl(k * 2 - 1))
        if n > 1:
            c.drawPath(poly(bo[:n]), line(GOLD, 3.4))


# --- nhà sàn mái cong --------------------------------------------------------------------------------
NX, NY, NS = 1296, 800, .86                     # chỗ đặt nhà
CUA = (-31, -156, 62, 58)


def nha(c, P, k1, k2, k3):
    """k1 cọc và sàn, k2 vách, k3 mái."""
    c.save()
    c.translate(NX, NY)
    c.scale(NS, NS)
    if k1 > 0:
        c.save()
        c.clipRect(skia.Rect.MakeLTRB(-300, -500, 300, 26))
        c.translate(0, (1 - k1) * 130)
        for x in (-126, -72, 72, 126):
            c.drawRect(skia.Rect.MakeXYWH(x - 6, -84, 12, 112), P.f(SON)); c.drawRect(skia.Rect.MakeXYWH(x - 6, -84, 12, 112), P.l(2.6))
        for a, b in (((-126, -20), (-72, -70)), ((126, -20), (72, -70)), ((-72, -20), (-126, -70)), ((72, -20), (126, -70))):
            c.drawLine(*a, *b, P.l(3))
        for i in range(7):                       # cầu thang
            c.drawLine(186 + i * 7, -80 + i * 15, 214 + i * 7, -80 + i * 15, P.l(3.4))
        c.drawLine(186, -88, 235, 20, P.l(4)); c.drawLine(214, -88, 263, 20, P.l(4))
        r = skia.Rect.MakeXYWH(-172, -98, 396, 17)
        c.drawRect(r, P.f(THEN)); c.drawRect(r, P.l(3.6))
        c.restore()
    if k2 > 0:
        c.save()
        c.translate(0, -98)
        c.scale(1, k2)
        c.translate(0, 98)
        r = skia.Rect.MakeXYWH(-130, -176, 260, 78)
        c.drawRect(r, P.f(EGG))
        for i in range(1, 13):                   # phên đan
            x = -130 + i * 20
            if not -36 < x < 36:
                c.drawLine(x, -176, x, -98, P.l(2.2, THEN))
        c.drawRect(r, P.l(3.6))
        r = skia.Rect.MakeXYWH(*CUA)
        c.drawRect(r, ink(GOLD) if P.ngay else ink(SON)); c.drawRect(r, P.l(4))
        c.restore()
    if k3 > 0:
        c.save()
        c.translate(0, (1 - k3) * -420)
        dinh, diem = bez((-262, -372), ((-150, -262), (150, -262), (262, -372))), bez((-188, -160), ((-90, -172), (90, -172), (188, -160)))
        m = poly(np.concatenate([dinh, bez((262, -372), ((232, -290), (206, -220), (188, -160)))[1:], diem[::-1], bez((-188, -160), ((-206, -220), (-232, -290), (-262, -372)))[1:]]), True)
        c.drawPath(m, P.f(SON))
        for u in np.linspace(.04, .96, 25):
            a, b = dinh[int(u * 40)], diem[int(u * 40)]
            c.drawLine(a[0], a[1] + 13, b[0], b[1], P.l(2.6))
        c.drawPath(m, P.l(4.4))
        c.drawPath(strip(dinh, np.interp(np.linspace(0, 1, 41), [0, .5, 1], [3.5, 8, 3.5])), ink(GOLD))
        for s in (-1, 1):                        # đôi chim đậu trên nóc
            c.save(); c.translate(s * 206, -346); c.scale(s * .62, .62); trong.d_bird(c, 16, GOLD if not P.ngay else SON); c.restore()
        c.restore()
    c.restore()


# --- thuyền dài ------------------------------------------------------------------------------------------
TX, TY, TS = 1262, 934, .96


@lru_cache(None)
def than_thuyen():
    d = bez((-262, -74), ((-226, -22), (-160, -8), (0, -8)), ((160, -8), (222, -22), (256, -84)))
    v = strip(d, np.interp(np.linspace(0, 1, len(d)), [0, .1, .3, .7, .9, 1], [3, 9, 15, 15, 9, 3]))
    dau = join([poly([(250, -78), (262, -112), (282, -114), (330, -97), (284, -96), (268, -72)], True)])     # mũi hình đầu chim
    duoi = join([trong.leaf(-256, -70, -256 + 74 * math.cos(z), -70 + 74 * math.sin(z), 5) for z in np.radians([-168, -146, -124, -102])])
    return v, dau, duoi


@lru_cache(None)
def cheo(j):
    """Người chèo ở pha j / 24: (người, mái chèo)."""
    f = j / 24
    s, co = math.sin(TAU * f), math.cos(TAU * f)
    hip, neck = np.array([-6, -20.0]), np.array([4 + 7 * s, -53 - 1.5 * co])
    head = neck + [3, -9]
    ps = [poly([hip + [-8, 0], hip + [9, 0], neck + [8, 2], neck + [-7, 0]], True)]
    h = skia.Path(); h.addOval(skia.Rect.MakeXYWH(head[0] - 5.4, head[1] - 6, 11, 12)); ps.append(h)
    for a, l in ((-34, 30), (-14, 34), (8, 29)):
        z = math.radians(a - 90)
        ps.append(trong.leaf(head[0] - 1, head[1] - 4, head[0] + l * math.cos(z), head[1] - 4 + l * math.sin(z), 3.4, -.1))
    g = np.array([20 + 9 * s, -34 - 4 * co])
    ps.append(strip([neck + [2, 5], (neck + g) / 2 + [1, 5], g], [3.8, 3.2, 2.6]))
    t = np.array([-8 - 34 * s, 26 - 7 * max(0, co)])
    d = (t - g) / np.hypot(*(t - g))
    o = join([strip([g - d * 14, t], 1.7), trong.leaf(*(t - d * 6), *(t + d * 26), 5.4)])
    return join(ps), o


def thuyen(c, P, k, k2, t):
    if k <= 0:
        return
    c.save()
    c.translate(TX + (1 - k) * -520 + 14 * (t - T(12)), TY + 2.5 * math.sin(TAU * t / 2))
    c.rotate(.7 * math.sin(TAU * t / 2 + 1))
    c.scale(TS, TS)
    v, dau, duoi = than_thuyen()
    if k2 > 0:
        for i in range(8):
            j = cl(k2 * 2 - i / 8)
            if j <= 0:
                continue
            n, o = cheo(int((t / 1.0 + i * .025) * 24) % 24)
            c.save(); c.translate(-178 + i * 50, -14 + (1 - out(j, 2)) * 70)
            c.drawPath(n, ink(GOLD)); c.restore()
    c.drawPath(v, ink(GOLD)); c.drawPath(dau, ink(GOLD)); c.drawPath(duoi, ink(GOLD))
    for i in range(23):
        x = -198 + i * 18
        c.drawCircle(x, -9 - .00016 * x * x * 1.4, 3.6, line(THEN, 2))
    c.drawCircle(272, -103, 3.2, ink(THEN))
    if k2 > 0:
        for i in range(8):
            j = cl(k2 * 2 - i / 8)
            if j > 0:
                o = cheo(int((t / 1.0 + i * .025) * 24) % 24)[1]
                c.save(); c.translate(-178 + i * 50, -14 + (1 - out(j, 2)) * 70)
                c.drawPath(o, line(THEN, 3.4)); c.drawPath(o, ink(GOLD)); c.restore()
    c.restore()


# --- mây, tre, sen, nước --------------------------------------------------------------------------------------
@lru_cache(None)
def hinh_may(seed):
    r = np.random.default_rng(seed)
    L = [(-168, -6, 40), (-104, -34, 56), (-20, -58, 74), (72, -36, 60), (142, -8, 42)]
    v = strip(bez((-350, 16), ((-180, 34), (180, 34), (360, 10))), 26 * np.sin(np.linspace(0, math.pi, 41)) ** .7 + .5)
    xo = []
    for x, y, q in L:
        p = skia.Path(); p.addCircle(x, y, q); v = skia.Op(v, p, skia.kUnion_PathOp)
        a = np.linspace(0, TAU * 1.55, 60) + r.uniform(0, TAU)
        s = np.linspace(.74, .12, 60) * q
        xo.append(poly(np.stack([x + s * np.cos(a), y + s * np.sin(a)], 1)))
    return v, join(xo)


def may(c, P, k, x, y, s, seed, side, t):
    v, xo = hinh_may(seed)
    c.save()
    c.translate(x + (1 - k) * side * 900 + side * -7 * (t - T(13)), y)
    c.scale(s, s)
    c.drawPath(v, P.f(EGG)); c.drawPath(xo, P.l(4.2, THEN)); c.drawPath(v, P.l(4.6, THEN))
    c.restore()


@lru_cache(None)
def khom_tre():
    r = np.random.default_rng(8)
    th, la, dot = [], [], []
    for x0, x1, w, y1 in ((1900, 1862, 12, -30), (1846, 1822, 7.5, 210)):
        p = bez((x0, 1110), ((x0 - 14, 760), (x1 - 14, 420), (x1, y1)), n=90)
        L = np.linspace(0, len(p) - 1, 9).astype(int)
        for i in range(8):
            z = p[L[i]:L[i + 1] + 1]
            th.append(strip(z[:-1], np.interp(np.linspace(0, 1, len(z) - 1), [0, .08, .9, 1], [1.15, .92, .92, 1.12]) * w * (1 - .45 * i / 8)))
    for x, y, a, l in ((1858, 60, 196, 230), (1856, 176, 172, 200), (1828, 262, 205, 150), (1864, 300, 168, 120), (1870, 40, 160, 110)):
        a = math.radians(a)
        e = np.array([x + l * math.cos(a), y - l * math.sin(a) * .5])
        q = np.array([x, y], float)
        dot.append(strip(bez(q, ((q + e) / 2 + [0, -26], (q + e) / 2 + [-20, -22], e), n=20), np.linspace(3, 1.2, 21)))
        for j in range(7):
            u = .30 + .70 * j / 6
            n = q + (e - q) * u + [0, -78 * u * (1 - u)]
            b = math.radians(180 - (62 - 52 * u) * (1 if j % 2 else .25) + r.uniform(-8, 8)) if j < 6 else math.radians(176)
            m = r.uniform(96, 150) * (.75 + .35 * u)
            la.append(trong.leaf(*n, n[0] + m * math.cos(b), n[1] + m * math.sin(b) * .72 + 12, 9.5, r.uniform(-.10, .10)))
    return join(th), join(dot), join(la)


def tre(c, P, k1, k2):
    th, dot, la = khom_tre()
    c.save()
    c.translate(0, (1 - k1) * 1150)
    c.drawPath(th, line(THEN, 9)); c.drawPath(th, P.f(SON)); c.drawPath(th, P.l(2.8))
    c.restore()
    if k2 > 0:
        c.save()
        c.translate(1880, 160); c.scale(k2, k2); c.translate(-1880, -160)
        c.drawPath(dot, P.f(THEN) if P.ngay else ink(GOLD)); c.drawPath(la, P.f(THEN)); c.drawPath(la, P.l(2.2))
        c.restore()


def la_sen(c, P, x, y, rx, ry, m):
    c.save(); c.translate(x, y); c.scale(1, ry / rx)
    c.drawCircle(0, 0, rx, P.f(m))
    for i in range(16):
        a = i * TAU / 16 + .1
        c.drawLine(rx * .10 * math.cos(a), rx * .10 * math.sin(a), rx * .92 * math.cos(a), rx * .92 * math.sin(a), P.l(2.6, THEN if m == GOLD else GOLD))
    c.drawCircle(0, 0, rx, P.l(4, THEN if m == GOLD else GOLD))
    c.restore()


def hoa_sen(c, P, k, x, y, s):
    c.save(); c.translate(x, y); c.scale(s, s)
    for j, (n, l, w, z) in enumerate(((7, 118, 24, 74), (6, 98, 23, 50), (3, 84, 24, 20))):
        for i in range(n):
            a = math.radians(-90 + (-z + 2 * z * i / (n - 1)) * k)
            v = trong.leaf(0, 0, l * k * math.cos(a), l * k * math.sin(a), w * k)
            c.drawPath(v, P.f(SON if j != 1 else EGG)); c.drawPath(v, P.l(3))
    c.restore()


def sen(c, P, k1, k2):
    if k1 > 0:
        c.save(); c.translate(0, (1 - k1) * 260)
        for q in ((1772, 1034, 122, 40, GOLD), (1590, 1054, 92, 28, SON), (1888, 984, 84, 26, SON)):
            la_sen(c, P, *q)
        c.restore()
    if k2 > 0:
        c.drawPath(strip(bez((1706, 1100), ((1702, 1040), (1690, 1000), (1690, 960))), 4), ink(GOLD))
        hoa_sen(c, P, k2, 1690, 962, .92)
        c.drawPath(strip(bez((1836, 1100), ((1840, 1040), (1846, 960), (1838, 912))), 3.4), ink(GOLD))
        hoa_sen(c, P, k2 * .62, 1838, 914, .92)


@lru_cache(None)
def vay_nuoc():
    """Gợn nước: các vạch hình thoi dẹt, càng gần càng dài."""
    r = np.random.default_rng(17)
    o = []
    y = HZ + 9.0
    while y < 1085:
        d = (y - HZ) / 364
        x = r.uniform(-200, 0)
        while x < 2100:
            l = r.uniform(40, 130) * (.5 + 1.9 * d)
            if r.random() < .80:
                o.append((x, y + r.normal(0, 1 + 3 * d), l, .9 + 2.2 * d, r.random()))
            x += l + r.uniform(30, 190) * (.5 + 1.4 * d)
        y += 8 + 30 * d
    return o


@lru_cache(None)
def hat_suong():
    r = np.random.default_rng(23)
    o = []
    for n, w in ((5200, 1.7), (2300, 2.5), (620, 3.6)):
        x, y = r.uniform(-20, 1940, n), HZ - r.exponential(52, n) * (1 + .7 * np.sin(r.uniform(0, 1) + np.arange(n)))
        o.append(([skia.Point(float(a), float(b)) for a, b in zip(x, y) if b < HZ], w))
    return o


def suong(c, k):
    """Bụi vàng rắc dày dần xuống chân núi, thay cho sương."""
    for p, w in hat_suong():
        c.drawPoints(skia.Canvas.kPoints_PointMode, p[:int(len(p) * cl(k))], line(GOLD, w, .85, "round"))


def nuoc(c, P, k, t, dem=True):
    """k: mép nước lan từ giữa ra."""
    c.drawRect(skia.Rect.MakeLTRB(-60, HZ, 1980, 1100), ink(THEN))
    p = ink(GOLD, .8)
    b = skia.PathBuilder()
    for x, y, l, w, u in vay_nuoc():
        j = cl(k * 2.2 - abs(x + l / 2 - 1000) / 900)
        if j <= 0:
            continue
        x += 10 * math.sin(t * .9 + u * 6) + 14 * (u - .5) * (t - T(12))
        l2 = l * j * (.78 + .22 * math.sin(t * 2.4 + u * 40))
        xm = x + l / 2
        b.moveTo(xm - l2 / 2, y); b.quadTo(xm, y - w, xm + l2 / 2, y); b.quadTo(xm, y + w, xm - l2 / 2, y)
    c.drawPath(b.detach(), p)
    c.drawRect(skia.Rect.MakeXYWH(1000 - 1100 * k, HZ - 2.4, 2200 * k, 4.8), ink(GOLD))


def bong(c, x, w, t, m, a):
    """Vệt phản chiếu của mặt trời, mặt trăng hay ô cửa trên nước."""
    if a <= 0:
        return
    b = skia.PathBuilder()
    for i in range(17):
        d = i / 16
        y = HZ + 12 + 330 * d ** 1.25
        l = w * (1 + .55 * d) * (.55 + .45 * math.sin(i * 2.4 + t * 3.1)) * (1 - .35 * d)
        q = 14 * math.sin(i * 1.7 + t * 2.2) * d
        h = 2 + 4.6 * d
        b.moveTo(x + q - l / 2, y); b.quadTo(x + q, y - h, x + q + l / 2, y); b.quadTo(x + q, y + h, x + q - l / 2, y)
    c.drawPath(b.detach(), ink(m, a))


# --- trời ------------------------------------------------------------------------------------------------------------
def troi(c, P):
    c.drawRect(skia.Rect.MakeLTRB(-60, -60, 1980, HZ + 2), P.f(GOLD))


def banh_xe(c, P, k, a):
    """Mặt đồng hồ 24 vạch sau dãy núi, quay theo giờ."""
    c.save()
    c.translate(WX, WY)
    m = THEN if P.ngay else GOLD
    for q, w in ((WR - 34, 2.4), (WR + 34, 2.4), (WR + 46, 1.6)):
        c.drawPath(poly(np.stack([q * np.cos(z := np.linspace(math.pi, math.pi + math.pi * k, 90)), q * np.sin(z)], 1)), line(m, w, .8))
    for i in range(24):
        c.save(); c.rotate(math.degrees(a) + i * 15 + 7.5)
        c.drawLine(0, -WR + 24, 0, -WR - 24, line(m, 3.4 if i % 6 else 6, .8 * k))
        c.restore()
    c.restore()


def tren_vong(a):
    """Vị trí trên bánh xe: a = 0 là đỉnh, dương là về phía tây (phải)."""
    return WX + WR * math.sin(a), WY - WR * math.cos(a)


def trang(c, x, y, r):
    """Mặt trăng: cũng là mặt trống, nhưng cẩn vỏ trứng."""
    c.save(); c.translate(x, y); c.scale(r / 1000, r / 1000)
    c.drawCircle(0, 0, 1000, ink(EGG)); c.drawCircle(0, 0, 985, line(GOLD, 40))
    c.drawPath(xform(trong.star_path(), skia.Matrix.Scale(2.6, 2.6)), line(THEN, 20)); c.drawCircle(0, 0, 640, line(THEN, 14)); c.drawCircle(0, 0, 760, line(THEN, 14))
    c.restore()


def mat_troi(c, x, y, r, t, bird=True):
    c.save(); c.translate(x, y); c.scale(r / 1000, r / 1000)
    c.drawCircle(0, 0, 1000, ink(THEN))
    trong.drum(c, ph=2 * t, rot=dict(nguoi=.3 * t, huou=-.25 * t, chim=.35 * t))
    c.restore()


# --- cả bức tranh -------------------------------------------------------------------------------------------------------
GIO = {k: i for i, k in enumerate("troi coc vach mai den nui1 nui2 nui3 nui4 nui5 ruong1 ruong2 sang thuyen cheo may1 may2 tre la sen hoa huou mua chim het".split())}
NUI = {1: ((1846, 190, 486, 11, THEN), (1742, 170, 316, 12, SON)), 2: ((806, 170, 352, 33, THEN), (694, 150, 232, 14, THEN), (900, 150, 200, 27, SON)),
       3: ((214, 150, 322, 45, THEN), (78, 200, 214, 16, THEN), (318, 170, 196, 31, SON)),
       4: ((1040, 190, 268, 17, THEN), (1156, 160, 176, 18, THEN), (968, 130, 150, 29, SON)), 5: ((452, 190, 168, 19, THEN), (560, 150, 122, 20, SON))}


def ve(c, P, t, k, a=0.0, sun=None, moon=None, tn=None):
    """Vẽ cả tranh bằng bút P. k(tên) = độ hiện; a = góc bánh xe; sun, moon = (x, y, r) hoặc None."""
    tn = t if tn is None else tn
    troi(c, P)
    banh_xe(c, P, cl(k("troi")), a)
    c.save(); c.clipRect(skia.Rect.MakeLTRB(-60, -900, 1980, HZ + 1))
    if moon:
        trang(c, *moon)
    if sun:
        mat_troi(c, *sun, tn)
    c.restore()
    if k("may1") > 0:
        may(c, P, k("may1"), 640, 356, .80, 1, -1, t)
    if k("may2") > 0:
        may(c, P, k("may2"), 1236, 236, .66, 2, 1, t)
    for i in (5, 4, 3, 2, 1):
        if k(f"nui{i}") > 0:
            for q in NUI[i][::-1]:
                nui(c, P, k(f"nui{i}"), *q)
    suong(c, k("nui1"))
    if k("ruong1") > 0:
        ruong(c, P, k("ruong1"), 1716, 900, 812, 262, 8, 3, -60, (SON, EGG, SON, THEN))
    if k("huou") > 0:
        for i, (x, y) in enumerate(((1560, 602), (1640, 566))):
            c.save(); c.translate(x, y + (1 - k("huou")) * 60); c.scale(.70, .70 * cl(k("huou"))); trong.d_deer(c, (t * 1.0 + i * .4) * 24, THEN if P.ngay else GOLD, EGG if P.ngay else THEN); c.restore()
    nuoc(c, P, cl(k("troi")), t)
    if sun:
        bong(c, sun[0], 190, t, GOLD, ss(cl((HZ + 60 - sun[1]) / 200)) * .95)
    if moon:
        bong(c, moon[0], 120, t, EGG, ss(cl((HZ + 60 - moon[1]) / 200)) * .8)
    if k("ruong2") > 0:
        ruong(c, P, k("ruong2"), 1640, 1060, 836, 112, 4, 8, 40, (EGG, SON, THEN, SON))
    if k("mua") > 0:
        for i in range(5):
            c.save(); c.translate(1520 + i * 62, 792 - 9 * math.sin(i * .8) + (1 - k("mua")) * 90); c.scale(-.72, .72); trong.d_dancer(c, (t * 2 + i / 5) * 24, GOLD, THEN); c.restore()
    nha(c, P, k("coc"), k("vach"), k("mai"))
    if k("den") > 0:
        bong(c, NX, 74, t + .4, GOLD, .9 * cl(k("den")))
    thuyen(c, P, k("thuyen"), k("cheo"), t)
    sen(c, P, k("sen"), k("hoa"))
    if k("tre") > 0:
        tre(c, P, k("tre"), k("la"))
