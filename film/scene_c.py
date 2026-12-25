"""C · Thành chữ.  (6.6 - 9.8 s)

Một chữ "ma", sáu thanh. Chỉ một nét đổi dáng; mỗi lần đổi, cả khung hình diễn đúng
nghĩa đen của tên thanh: ngang, sắc (cắt), huyền (treo), hỏi, nặng, ngã.
"""
from engine import *
from grid import *

TT = [t for t, *_ in TONES]
NAMES = [n for _, n, _ in TONES]
BASE = 800.0
MY = 205.0                                                # tâm của dấu
#        phông, chiều cao thân chữ, nền, chữ, nét
CARDS = [("Archivo-w900-d125", 430, INK, IVORY, CLAY),
         ("PlayfairI-900", 440, CLAY, INK, IVORY),
         ("BigShoulders-900", 428, BLUE, IVORY, INK),
         ("NewsreaderD-600", 420, IVORY, INK, CLAY),
         ("AlfaSlab", 430, GREEN, IVORY, CLAY),
         ("JBMono-800", 440, INK, IVORY, CLAY)]
CARDS = [(f, h / -text(f, "x", 1000).box.top() * 1000, *r) for f, h, *r in CARDS]
WORDS = [text(f, "ma", s) for f, s, *_ in CARDS]
X0 = [W / 2 - w.w / 2 for w in WORDS]
MX = [x + w.glyphs[1].cx for x, w in zip(X0, WORDS)]      # tâm chữ a

# --- một nét, sáu dáng: 81 điểm + nửa bề dày ------------------------------------------
N = 81
_u = np.linspace(0, 1, N)


def _mark(pts, half):
    p, _ = resample(pts, N)
    return p, np.interp(_u, np.linspace(0, 1, len(half)), half)


MARKS = [
    _mark([(-205, 0), (205, 0)], [27, 27]),
    _mark([(-92, 104), (118, -112)], [9, 40]),
    _mark([(-118, -112), (92, 104)], [40, 9]),
    _mark(bez((-70, -42), ((-62, -112), (74, -122), (74, -46)), ((74, 6), (-6, 4), (-6, 66))), [24, 26, 25, 22]),
    _mark([(-1, 0), (1, 0)], [54, 54]),
    _mark(bez((-172, 34), ((-150, -62), (-66, -58), (0, -2)), ((62, 52), (146, 60), (172, -40))), [22, 30, 31, 30, 22]),
]


def mark(c, i, j, k, x, y, color, scale=1.0, rot=0.0):
    """Nét đang đổi từ dáng i sang dáng j."""
    (a, ha), (b, hb_) = MARKS[i], MARKS[j]
    p, h = a + (b - a) * k, ha + (hb_ - ha) * k
    c.save()
    c.translate(x, y)
    c.rotate(rot)
    c.scale(scale, scale)
    pt = fill(color)
    if np.hypot(*(p[-1] - p[0])) > 8:
        c.drawPath(strip(p, h), pt)
    for e in (0, -1):
        c.drawCircle(p[e][0], p[e][1], h[e], pt)
    c.restore()


CAP1, CAP2 = "Thành chữ.", "Đổi một nét, đổi cả nghĩa."


def caption(c, i, ink, acc, t):
    u = t - TT[i]
    k = expo(ramp(u, -.05, .16), 6)
    s = CAP1 if i < 2 else CAP2
    kk = expo(ramp(t, TT[0], TT[0] + .2), 6) if i == 0 else 1
    text("NewsreaderD-600", s, 66).draw(c, 92, 1004 + 60 * (1 - kk), fill(ink))
    n = text(CARDS[i][0], NAMES[i], 74 if i != 0 else 66)
    n.draw(c, W - 92 + 40 * (1 - k), 1004, fill(ink), 1.0)


def letters(c, i, t):
    """Chữ m và a của tấm i, mỗi thanh một kiểu vào."""
    f, s, bg, ink, acc = CARDS[i]
    w, u, p = WORDS[i], t - TT[i], fill(CARDS[i][3])
    for n, g in enumerate(w.glyphs):
        c.save()
        x = X0[i] + g.x
        if i == 0:      # ngang: hai chữ trượt ngang rồi khép lại
            k = expo(ramp(u, -.02, .20), 7)
            c.translate(x + (-1 if n == 0 else 1) * 1500 * (1 - k), BASE)
        elif i == 1:    # sắc: xô theo hướng nhát chém
            k = 1 - spring(u + .015, 5.2, .5)
            c.translate(x + (-1 if n == 0 else 1) * 90 * k, BASE + (1 if n == 0 else -1) * 90 * k)
        elif i == 2:    # huyền: treo từ trên, đung đưa
            k = 1 - spring(u + .06 - n * .02, 4.6, .52)
            a = 9 * math.exp(-max(u, 0) / .16) * math.sin(TAU * 2.6 * u + n * .7)
            c.translate(x + g.adv / 2, -260 - 900 * k)
            c.rotate(a)
            c.translate(-g.adv / 2, BASE + 260)
            for q in ((.13, .85) if n == 0 else (.5,)):
                c.drawLine(g.adv * q, -BASE - 900, g.adv * q, g.box.top() + 14, pen(ink, 5))
        elif i == 3:    # hỏi: nghiêng đầu
            k = 1 - spring(u + .02, 3.6, .42)
            c.translate(x + g.adv / 2, BASE)
            c.rotate((-13 if n == 0 else -21) * k)
            c.scale(1, 1 - .12 * k)
            c.translate(-g.adv / 2, 0)
        elif i == 4:    # nặng: bẹp dưới sức nặng
            q = .34 * math.exp(-max(u, 0) / .085) * math.cos(TAU * 5.0 * max(u, 0))
            c.translate(x + g.adv / 2, BASE)
            c.scale(1 + q * .55, 1 - q)
            c.translate(-g.adv / 2, 0)
        else:           # ngã: đổ nhào rồi gượng dậy
            v = max(0, u + .07 - n * .035)
            k = spring(v, 3.7, .40)
            px = g.adv * (.92 if n == 0 else .9)
            c.translate(x + px, BASE - 190 * math.exp(-v / .07) * (1 - k))
            c.rotate(-88 * (1 - k))
            c.translate(-px, 0)
        c.drawPath(g.path, p)
        c.restore()


def card(c, i, t):
    f, s, bg, ink, acc = CARDS[i]
    u = t - TT[i]
    c.drawPaint(fill(bg))
    caption(c, i, INK if i in (2, 4) else ink, acc, t)       # chữ nhỏ trên hai nền xanh: màu mực cho đủ tương phản
    if i != 4:
        letters(c, i, t)
    if i == 0:
        # nét ngang lao vào từ lòng dây, rồi trước nhát chém thì dựng dần lên
        k = expo(ramp(u, -.03, .16), 7)
        p = inn(ramp(t, TT[1] - .13, TT[1]), 2.4)
        c.save()
        c.translate(MX[0], MY)
        c.scale(lerp(9, 1, k), 1)
        mark(c, 0, 1, p, 0, 0, acc)
        c.restore()
    elif i == 1:
        k = expo(ramp(u, 0, .20), 7)
        a = math.atan2(-216, 210)
        c.save()
        c.translate(lerp(W / 2, MX[1] + 26, k), lerp(H / 2, MY - 14, k))
        c.rotate(math.degrees(a))
        c.scale(lerp(11, 1, k), lerp(.55, 1, k))
        c.rotate(-math.degrees(a))
        mark(c, 1, 1, 0, 0, 0, acc)
        c.restore()
    elif i == 2:
        # con lắc: quay quanh đầu trên, từ sắc đổ sang huyền
        k = spring(u + .05, 3.4, .36)
        c.save()
        c.translate(MX[2] - 60, MY - 118)
        c.rotate(-91 * k + 91)
        c.translate(118 - 0, 112)
        mark(c, 2, 2, 0, 0, 0, acc)
        c.restore()
    elif i == 3:
        k = spring(u + .02, 4.6, .5)
        mark(c, 2, 3, k, MX[3] + 6, MY - 44, acc, 1.0, -26 * (1 - spring(u, 3.4, .4)))
        b = spring(u - .02, 5.4, .45)
        ball(c, MX[3], MY + 78 - 120 * (1 - b), 25 * min(1, max(0, b)), flat=.5)
    elif i == 4:
        letters(c, i, t)
        q = math.exp(-max(u, 0) / .06)
        # chấm nặng: lõm nền, bẹp rồi tròn lại; trước khi ngã thì rướn thành nét
        y = BASE + 112 - 40 * q
        s_ = .30 * math.exp(-max(u, 0) / .09) * math.cos(TAU * 5.4 * max(u, 0))
        ball(c, MX[4], y, 58, squash=s_, flat=.35)
    else:
        v = u + .02
        k = spring(v, 4.0, .42)
        kk = expo(ramp(v, 0, .18), 5)
        mark(c, 4, 5, k, MX[5], lerp(BASE + 100, MY + 14, kk) - 90 * math.sin(math.pi * cl(v / .16)) * .5, acc, 1, 34 * (1 - spring(v, 3.2, .35)))


def draw(c, t):
    i = max(0, sum(t >= x for x in TT) - 1)
    hits = [(TT[1], 9), (TT[4], 30), (TT[5], 12)]
    dx, dy, r = shake(t, hits, tau=.07)
    c.save()
    c.translate(W / 2 + dx, H / 2 + dy)
    c.rotate(r)
    c.translate(-W / 2, -H / 2)
    nxt = i + 1
    if nxt == 2 and t > TT[2] - .085:                      # huyền: màn xanh buông xuống, mép là sợi dây võng
        card(c, 1, t)
        _curtain(c, t)
    elif i == 1 and t < TT[1] + .24:                        # sắc: khung hình bị chém đôi
        card(c, 1, t)
        _slice(c, t)
    elif i == 2 and t < TT[2] + .05:
        card(c, 1, t)
        _curtain(c, t)
    elif i == 3 and t < TT[3] + .26:                        # hỏi: mở ra từ dấu chấm hỏi
        card(c, 2, t)
        rr = 1420 * expo(ramp(t, TT[3] - .012, TT[3] + .25), 5.5)
        c.save()
        p = skia.Path()
        p.addCircle(MX[3], MY + 78, rr)
        c.clipPath(p, skia.ClipOp.kIntersect, True)
        card(c, 3, t)
        c.restore()
        if rr < 1400:
            c.drawCircle(MX[3], MY + 78, rr, pen(CLAY, 26 * (1 - rr / 1420) + 3))
    elif nxt == 4 and t > TT[4] - .10:                      # nặng: tấm xanh rơi xuống, ép dẹp tất cả
        k = ramp(t, TT[4] - .10, TT[4]) ** 2.3
        y = H * k
        c.drawPaint(fill(INK))
        c.save()
        c.translate(0, y)
        c.scale(1, max(.001, 1 - k))
        card(c, 3, t)
        c.restore()
        c.save()
        c.translate(0, y - H)
        c.clipRect(skia.Rect.MakeLTRB(-200, -200, W + 200, H))
        card(c, 4, t)
        c.restore()
        for q, a in ((10, .20), (26, .12), (60, .07)):
            c.drawRect(skia.Rect.MakeLTRB(-100, y, W + 100, y + q), fill(INK, a))
    elif (nxt == 5 and t > TT[5] - .13) or (i == 5 and t < TT[5] + .16):   # ngã: tấm xanh đổ nhào quanh góc phải dưới
        card(c, 5, t)
        k = ramp(t, TT[5] - .13, TT[5] + .16)
        a = 112 * k ** 2.1
        c.save()
        c.translate(W + 60, H + 60)
        c.rotate(a)
        c.translate(-W - 60, -H - 60)
        for q, al in ((70, .10), (34, .16), (12, .2)):
            c.drawRect(skia.Rect.MakeLTRB(-q, -q, W + 80, H + 80), fill("#000000", al))
        c.clipRect(skia.Rect.MakeLTRB(0, 0, W + 80, H + 80), skia.ClipOp.kIntersect, True)
        card(c, 4, t)
        c.restore()
    else:
        card(c, i, t)
    c.restore()


def _slice(c, t):
    """Hai nửa tấm "ngang" trượt dọc theo nhát chém rồi văng khỏi khung."""
    u = t - TT[1]
    a = math.atan2(-216, 210)
    d, n = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)])
    k = expo(ramp(u, 0, .24), 5)
    m = np.array([W / 2, H / 2])
    for s in (-1, 1):
        off = s * n * 1240 * k + s * d * 420 * k
        far = 3000
        q = [m - d * far, m + d * far, m + d * far + s * n * far, m - d * far + s * n * far]
        c.save()
        c.translate(*off.tolist())
        c.rotate(s * 7 * k, W / 2, H / 2)
        c.clipPath(poly(q, True), skia.ClipOp.kIntersect, True)
        card(c, 0, TT[1] - 1e-4)
        c.restore()


def _curtain(c, t):
    k = ramp(t, TT[2] - .085, TT[2] + .045)
    y = lerp(-420, H + 40, k ** 1.7)
    sag = 330 * (1 - k * .75)
    x = np.linspace(-20, W + 20, 60)
    e = y + sag * (1 - ((x - W / 2) / (W / 2)) ** 2)
    c.save()
    c.clipPath(poly(np.concatenate([np.stack([x, e], 1), [[W + 20, -900], [-20, -900]]]), True), skia.ClipOp.kIntersect, True)
    card(c, 2, t)
    c.restore()
    c.drawPath(poly(np.stack([x, e], 1)), pen(INK, 9))


def look(t):
    return dict(paper=.006, bloom=.04, vig=.04)


def samples(t):
    d = min(abs(t - x) for x in TT)
    return 28 if d < .12 else 14
