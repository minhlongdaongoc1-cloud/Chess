"""F · Nghĩ sâu đến đâu, bạn chọn.  (16.2 - 19.4 s)

Mặt đĩa một triệu chấm là một tấm màng: chấm nặng rơi vào giữa, mỗi mức effort lún sâu
thêm một bậc, tới max thì thủng hẳn. Rồi im lặng.
"""
import scene_e as E5
from engine import *
import engine as EN
from grid import *

T0F, T1F = T(11, 1), T(13, 1)
TE = [t for t, _ in EFFORT]
NAMES = [n for _, n in EFFORT]
FL = 1600.0
#        độ sâu, nghiêng, cao,  tốc độ xoáy
LV = [(.16, 63, 1.95, .10), (.38, 56, 2.05, .17), (.72, 46, 2.22, .30), (1.15, 34, 2.45, .52), (1.95, 17, 2.62, 1.05)]
DIVE = TE[4] + .18
WIND = 1.6                                                  # lượng xoáy thêm khi lao xuống đáy
T_IN = T0F - .36                                            # mặt đĩa bắt đầu nghiêng; trước đó còn là cảnh E


def steps(t, k, f=3.0, z=.5, first=0.0):
    """Đi qua các giá trị cột k của LV, mỗi phách một bậc, bằng lò xo."""
    v, p = first, first
    for x, row in zip(TE, LV):
        v += (row[k] - p) * spring(t - x, f, z)
        p = row[k]
    return v


def fall(t):
    """0 -> 1: rơi theo giếng xuống đáy."""
    return ramp(t, DIVE, T_HUSH + .02)


def state(t):
    g = fall(t)
    A = steps(t, 0, 3.0, .46) * math.exp(1.75 * g ** 1.8)
    tilt = sss(ramp(t, T_IN, T0F + .14))
    beta = lerp(0, steps(t, 1, 1.5, 1, 63), tilt) * (1 - sss(ramp(t, DIVE - .1, DIVE + .45)))
    D = lerp(FL / E5.RD, steps(t, 2, 1.5, 1, 1.95), tilt)
    D = lerp(D, -A * .80, inn(g, 2.1))
    sw, spin = 0.0, 0.0
    for i, (x, row) in enumerate(zip(TE, LV)):
        d = max(0, min(t, TE[i + 1] if i < 4 else 99) - x)
        sw += row[3] * d
    sw += WIND * g ** 2
    cx = W / 2 + 285 * tilt * (1 - sss(ramp(t, DIVE - .1, DIVE + .5)))
    cy = H / 2 + (80 * tilt - 95 * ss(ramp(t, TE[1], TE[4]))) * (1 - g)
    return A, beta, D, sw, cx, cy, g


def matrix(beta, D, cx, cy, s=1.0, roll=0.0):
    b = math.radians(beta)
    sb, cb = math.sin(b), math.cos(b)
    w = np.array([0, -sb, -cb, D])
    X, Y = np.array([FL, 0, 0, 0.0]), np.array([0, FL * cb, -FL * sb, 0.0])
    r = math.radians(roll)
    X, Y = X * math.cos(r) - Y * math.sin(r), X * math.sin(r) + Y * math.cos(r)
    return np.stack([(X + cx * w) * s, (Y + cy * w) * s, w])


def depth(rho, A, eps):
    return -A * math.log((rho + eps) / (1 + eps)) / math.log(eps / (1 + eps))


def ball_h(t):
    """Chấm nặng: đĩa nghiêng đi rồi chấm mới rơi từ mép trên khung, chạm tâm đúng phách 11.1."""
    u = max(0, T0F - t)
    return 9.0 * u + 26 * u * u


RB = .062


def draw(c, t):
    # khi đĩa đã trùm kín khung, nền lộ qua kẽ chấm ngả sang đất nung tối: còn thấy hạt mà không thành sọc sáng tối gắt
    c.clear(col(mix(INK, CLAY, GAP * ss(ramp(t, FADE[0] + .03, FADE[0] + .17)) if t < T_HUSH else 0)))
    if t >= T_HUSH:
        return hush(c, t)
    s = EN.CUR.s
    A, beta, D, sw, cx, cy, g = state(t)
    eps = lerp(.20, .045, ss(ramp(t, TE[1], TE[4] + .25)))
    M = matrix(beta, D, cx, cy, s, 0)
    hits = sum(math.exp(-(t - x) / .16) * (t >= x) for x in TE)
    ph = (t - T0F) * 21
    # chấm mốc: khoảng cách từ máy quay tới bi
    h = -A + ball_h(t) + RB * .9
    q = M @ np.array([0, 0, h, 1.0])
    _dots(t, s, M, A, eps, sw, hits, ph, q, g)
    if q[2] > .03:
        x, y, r = q[0] / q[2] / s, q[1] / q[2] / s, RB * FL / q[2]
        v = 0
        if t < T0F:
            A2 = ball_h(t + .004)
            q2 = M @ np.array([0, 0, -A + A2 + RB * .9, 1.0])
            v = (q2[1] / q2[2] / s - y) / .004
        sq = .34 * sum(math.exp(-(t - x0) / .035) * (t >= x0) for x0 in TE)
        d = ramp(t, T0F - .02, TE[1]) * (1 - g)               # bóng tiếp xúc đậm dần để chấm nổi khỏi mặt đĩa cùng màu
        soft(c, x + r * .25, y + r * .45, r * 2.5, r * 1.9, .55 + .35 * d)
        ball(c, x, y, r, 0, v, sq)
        c.drawCircle(x - r * .10, y - r * .12, r * .92, fill("#FFD9C6", .20 * d, skia.GradientShader.MakeRadial(
            center=(x - r * .34, y - r * .42), radius=r * .95, colors=[0xE6FFE9DC, 0x00FFD9C6])))
    scrim = ss(ramp(t, T0F - .1, T0F + .2)) * (1 - ramp(t, DIVE + .1, DIVE + .4))
    if scrim > 0:
        c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeLinear(
            points=[(0, 0), (760, 0)], positions=[0, .5, 1], colors=[col(INK, .94 * scrim).toColor(), col(INK, .80 * scrim).toColor(), col(INK, 0).toColor()])))
        soft(c, 440, 1000, 860, 230, .97 * scrim)
    slider(c, t)


FADE = (18.55, 18.85, .65)                                # từ giây, đến giây, mức tan
GAP = .62                                                 # nền ngả sang màu đất nung bao nhiêu


@lru_cache(None)
def _plain():
    """Màu các chấm khi chữ trắng đã tan hết vào mặt đĩa."""
    c = E5.data()["c6"]
    white = c[:, 2] > .3
    p = c.copy()
    p[white] = np.median(c[~white][::50], 0)
    return p


def _dots(t, s, M, A, eps, sw, hits, ph, q, g):
    D, R = E5.data(), EN.CUR
    # lao xuống đáy: chữ trắng tan dần vào nền, nếu để nguyên thì vệt trắng quét qua khung như đèn chớp
    k = FADE[2] * ss(ramp(t, *FADE[:2]))
    col6 = D["c6"] if k <= 0 else D["c6"] + (_plain() - D["c6"]) * np.float32(k)
    f = Field(cx=0, cy=0, R=FL * s, u=9.0, r0=1, r1=E5.rho(6), mode=1, m=(ctypes.c_float * 12)(*M.reshape(-1).tolist()),
              spin=0, swirl=-sw, A=A, eps=eps, rip=.022 * hits * (1 - g), ripk=26, ripw=ph,
              focus=1 / max(.2, q[2]), coc=.0034 * ramp(t, T0F - .2, T0F + .1) * (1 - .6 * g), fog0=lerp(3.25, 2.6, ramp(t, T0F - .2, T0F + .3)) + g, fog1=6.5, alpha=1,
              deep=.30 * ramp(t, T0F, TE[3]) * (1 - g), lit=.85 * ramp(t, T0F, TE[1]) * (1 - .8 * g), grow=.9 * ss(ramp(t, TE[2], TE[4])),
              bg=(ctypes.c_float * 3)(*lin3(INK)), nl=len(E5.LUT), dtl=E5.LUT_DT)
    lib().field(R.buf.ctypes.data, R.w, R.h, ctypes.byref(f), 10 ** 6, D["a6"], D["p6"], D["b6"], col6, D["d6"], E5.LUT)


# --- thanh trượt: một đường, một chấm ---------------------------------------------------
SX, SY0, SDY = 122.0, 262.0, 142.0


@lru_cache(None)
def word(i):
    """Độ đậm tăng theo mức: nội suy đường nét giữa Archivo 100 và 900."""
    a, b = (Text(f"Archivo-w{w}-d125", NAMES[i], 100) for w in (100, 900))
    k = (.10, .30, .52, .76, 1.0)[i]
    o, x = [], 0.0
    for g, h in zip(a.glyphs, b.glyphs):
        p = skia.Path()
        if g.path.isInterpolatable(h.path):
            h.path.interpolate(g.path, k, p)
        else:
            p = h.path if k > .5 else g.path
        o.append(moved(p, x))
        x += lerp(g.adv, h.adv, k)
    return join(o), x


def slider(c, t):
    a = ss(ramp(t, T0F - .06, T0F + .10))
    gone = inn(ramp(t, DIVE + .12, DIVE + .42), 2)
    if a <= 0 or gone >= 1:
        return
    c.save()
    c.translate(-520 * gone, 0)
    y1 = SY0 + 4 * SDY
    c.drawLine(SX, SY0, SX, lerp(SY0, y1, expo(a, 5)), pen(IVORY, 5, .55))
    pos = 0.0
    for i in range(1, 5):
        pos += spring(t - TE[i], 4.6, .55)
    for i in range(5):
        k = cl(1 - abs(pos - i))
        on = ss(k)
        y = SY0 + i * SDY
        c.drawCircle(SX, y, 7.5, fill(IVORY, a * .8))
        p, w = word(i)
        sc = lerp(.50, 1.16, on)
        c.save()
        c.translate(SX + 58, y + sc * 26)
        c.scale(sc, sc)
        c.drawPath(p, fill(IVORY, a * lerp(.34, 1, on)))
        c.restore()
    y = SY0 + pos * SDY
    c.drawLine(SX, SY0, SX, y, pen(CLAY, 7, a))
    v = 0
    ball(c, SX, y, 27 * a, 0, v)
    c.restore()
    k = [expo(ramp(t, T0F + .02 + i * .05, T0F + .24 + i * .05), 5) for i in range(6)]
    x = 92.0
    for i, wd in enumerate(["Nghĩ", "sâu", "đến", "đâu,", "bạn", "chọn."]):
        tx = text("NewsreaderD-600", wd, 74)
        if k[i] > 0:
            tx.draw(c, x - 900 * gone, 1004 + 50 * (1 - k[i]), fill(IVORY, k[i] * (1 - gone)))
        x += tx.w + 19


def hush(c, t):
    """Lặng: một đường, một chấm rơi."""
    u = (t - T_HUSH) / (T1F - T_HUSH)
    k = expo(ramp(t, T_HUSH + .02, T_HUSH + .20), 5)
    c.drawLine(W / 2 - W * .6 * k, H / 2, W / 2 + W * .6 * k, H / 2, pen(IVORY, 5, .9, "butt"))
    r = 30 * 2.55                                         # đúng cỡ chấm ở khung đầu của cảnh G
    y = lerp(-r - 60, H / 2 - r * .8, u ** 2.1)
    vy = 2.1 * u ** 1.1 * (H / 2 + 60) / (T1F - T_HUSH)
    ball(c, W / 2, y, r, 0, vy)


def look(t):
    if t >= T_HUSH:
        return dict(paper=0, bloom=.08, vig=0)
    k = ss(ramp(t, T_IN, T0F + .1))
    return dict(paper=lerp(.004, .002, k), bloom=lerp(.07, .09, k), bloom_sigma=lerp(10, 12, k), halo=.05 * k, halo_sigma=70,
                vig=lerp(.05, .16, k) + .20 * ss(ramp(t, FADE[0], T_HUSH)))   # càng lao sâu rìa khung càng tối


def samples(t):
    return 14 if t >= T_HUSH else 40 if t > FADE[0] else 24 if t > DIVE + .3 else 16
