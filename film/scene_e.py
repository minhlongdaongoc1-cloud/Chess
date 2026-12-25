"""E · 1 -> 1.000.000 chấm  (13.0 - 16.2 s)

Mỗi phách, từng chấm tách thành mười. Mỗi bậc có đúng 10^n chấm thật, xếp theo xoắn ốc
hoa hướng dương, và con số trên mặt đĩa do chính ngần ấy chấm vẽ ra: càng nhiều càng rõ.
"""
import os
from engine import *
import engine as EN
from grid import *

T0E, T1E = T(9, 1), T(11, 1)
RD = 500.0                                                    # bán kính đĩa
PHI = math.pi * (3 - math.sqrt(5))
NUMS = ["1", "10", "100", "1.000", "10.000", "100.000", "1.000.000"]
FILLF = .70                                                   # phần diện tích đĩa được chấm phủ
GAIN = (1, 1, 1, 1, 1, 1.24, 1.36)                            # chấm nhỏ hơn điểm ảnh để lọt nền tối: bù sáng
CACHE = os.environ.get("FILM_CACHE", "/tmp/film_dots.npz")


def _hundred():
    """100 chấm trên lưới vuông, vừa đủ để viết số 100 kiểu điểm ảnh 3x5."""
    q = [(i, j) for j in range(-5, 6) for i in range(-5, 6) if i * i + j * j <= 32 and (i, j) != (4, -4)]
    pix = dict(zip((-5, -1, 3), (".#. ##. .#. .#. ###", "### #.# #.# #.# ###", "### #.# #.# #.# ###")))
    on = {(x + i, j - 2) for x, g in pix.items() for j, row in enumerate(g.split()) for i, ch in enumerate(row) if ch == "#"}
    return np.array(q, np.float32) * math.sqrt(math.pi / 100), np.array([v in on for v in q], float)


def _face(L):
    """Ảnh mặt đĩa bậc L (1 = nét chữ), khung [-1, 1]^2."""
    n = 2400
    buf = np.zeros((n, n, 4), np.uint8)
    c = skia.Surface.MakeRasterDirect(skia.ImageInfo.MakeN32Premul(n, n), buf, n * 4).getCanvas()
    c.translate(n / 2, n / 2)
    c.scale(n / 2 / RD, n / 2 / RD)
    w = fill("#FFFFFF")
    f, tr = ("BeVietnam-800", 7) if L == 3 else ("NewsreaderD-700", 0)   # ít chấm thì cần nét dày, giãn chữ
    want = {3: 890, 4: 880, 5: 905, 6: 925}[L]
    k = want / text(f, NUMS[L], 100, tr).w
    tx = text(f, NUMS[L], 100 * k, tr * k)
    h = -tx.glyphs[0].box.top()
    y0 = h / 2 - (46 if L == 6 else 0)
    tx.draw(c, 0, y0, w, .5)
    if L == 6:
        text("NewsreaderD-600", "token, đọc một mạch.", 88).draw(c, 0, y0 + 138, w, .5)
    return buf[..., 3].astype(np.float32) / 255


def build():
    from scipy.ndimage import gaussian_filter
    from scipy.spatial import cKDTree
    o, prev = {}, None
    r = np.random.default_rng(1_000_000)
    clay, ivory = np.array(lin3(CLAY)), np.array(lin3("#FFF9EE"))
    for L in range(7):
        n = 10 ** L
        k = np.arange(n)
        rad, th = np.sqrt((k + .5) / n) * (1 if n > 1 else 0), k * PHI - math.pi / 2
        if n == 10:                                            # mười chấm đầu: 2 trong, 8 ngoài, cho cân mắt
            rad = np.where(k < 2, .275, .775)
            th = np.where(k < 2, k * math.pi, (k - 1.5) * TAU / 8)
        p = np.stack([rad * np.cos(th), rad * np.sin(th)], 1).astype(np.float32)
        if n == 100:
            p, v = _hundred()
        shade = 1 + (r.random(n) - .5) * (.16 if L else 0) + (.10 * np.sin(rad * 60) if L >= 4 else 0)
        c = clay * shade[:, None]
        if L >= 2:
            if L > 2:
                m = _face(L)
                m = gaussian_filter(m, 2400 / 2 / math.sqrt(n) * .42) if L < 5 else m
                q = np.clip(((p + 1) * 1200).astype(int), 0, 2399)
                v = np.clip((m[q[:, 1], q[:, 0]] - .30) / .30, 0, 1)
            c = c * (1 - v[:, None]) + ivory * v[:, None]
            if L >= 4:
                c *= np.where(v > .5, 1, .86)[:, None]
        c *= np.where(v > .5, 1 + (GAIN[L] - 1) * .45, GAIN[L])[:, None] if L >= 2 else 1
        o[f"p{L}"], o[f"c{L}"] = p, c.astype(np.float32)
        if prev is not None:
            _, j = cKDTree(prev[0]).query(p, workers=-1)
            o[f"a{L}"], o[f"b{L}"] = prev[0][j], prev[1][j]     # vị trí và màu của chấm mẹ
            o[f"d{L}"] = (r.random(n) * .028).astype(np.float32)
        prev = (p, o[f"c{L}"])
    return o


def data():
    global _D
    if _D is None:
        if not os.path.exists(CACHE):
            tmp = f"{CACHE}.{os.getpid()}.npz"
            np.savez(tmp, **build())
            os.replace(tmp, CACHE)
        z = np.load(CACHE)
        _D = {k: z[k] for k in z.files}
    return _D


_D = None
LUT_DT = .002
LUT = np.array([spring(i * LUT_DT, 3.9, .60) for i in range(600)], np.float32)
rho = lambda L: math.sqrt(FILLF / 10 ** L) * (1.13, .90, .95, 1, 1.03, 1.08, 1.16)[L]


# hai lần tách đầu là cả khối lớn phải dời chỗ nên khởi động sớm vài khung (chẵn khung), để mắt thấy tách đúng phách
START = [x - n / FPS for x, n in zip(TOKENS, (0, 5, 4, 1, 0, 0, 0))]


def level(t):
    return max(0, sum(t >= x for x in START) - 1)


def paint_dots(F, L):
    """Rắc bậc L lên đệm hiện tại."""
    D, R = data(), EN.CUR
    f = Field(alpha=1, eps=.05, nl=len(LUT), dtl=LUT_DT, bg=(ctypes.c_float * 3)(*lin3(INK)), **F)
    lib().field(R.buf.ctypes.data, R.w, R.h, ctypes.byref(f), 10 ** L, D[f"a{L}"], D[f"p{L}"], D[f"b{L}"], D[f"c{L}"], D[f"d{L}"], LUT)


def disc(t):
    """Tâm và độ phóng của đĩa: co giật nhẹ theo từng lần tách."""
    k = 1 + sum(.035 * pulse(t - x, .035, .09) for x in START[1:])
    k *= 1 - .025 * sum(ss(ramp(t, x - .07, x)) * (t < x) for x in START[1:])
    return W / 2, H / 2, k


def draw(c, t):
    c.clear(col(INK))
    L = level(t)
    x, y, k = disc(t)
    if L == 0:
        u = t - T0E
        # quả bóng đang choán cả màn hình thì co lại thành chấm số 1
        r = RD * rho(0) * k * lerp(2.75, 1, spring(u + .012, 3.6, .72))
        ball(c, x, y, r, flat=.72 + .28 * max(1 - cl(u / .12), ss(ramp(t, START[1] - .14, START[1]))))
    elif L < 4:
        # ít chấm: dùng Skia cho nét căng, có khối
        D, u = data(), t - START[L]
        e = np.interp(u - D[f"d{L}"], np.arange(len(LUT)) * LUT_DT, LUT, left=0)
        P = D[f"a{L}"] + (D[f"p{L}"] - D[f"a{L}"]) * e[:, None]
        q = np.clip(e * 1.25, 0, 1)
        C = D[f"b{L}"] + (D[f"c{L}"] - D[f"b{L}"]) * q[:, None]
        r = (rho(L - 1) + (rho(L) - rho(L - 1)) * q) * RD * k
        cs = np.vectorize(EN._enc)(np.clip(C, 0, 1))
        for i in range(10 ** L):
            c.drawCircle(x + P[i, 0] * RD * k, y + P[i, 1] * RD * k, r[i], fill(tuple(cs[i].tolist())))
    else:
        s = EN.CUR.s
        paint_dots(dict(cx=x * s, cy=y * s, R=RD * k * s, u=t - START[L], r0=rho(L - 1) * RD * k * s, r1=rho(L) * RD * k * s, mode=0), L)
    counter(c, t, L)


_f = "NewsreaderD-600"


def counter(c, t, L):
    """Bộ đếm góc trái, để hai bậc đầu (chưa đủ chấm vẽ số) vẫn đọc được."""
    u = t - START[L]
    s = NUMS[L] + " token"
    a = 1 - ramp(t, TOKENS[6] - .02, TOKENS[6] + .06)
    if a <= 0:
        return
    k = expo(ramp(u, 0, .14), 5)
    text(_f, s, 66).draw(c, 92, 1004 + 18 * (1 - k), fill(IVORY, a))


def look(t):
    return dict(paper=.004, bloom=.07, bloom_sigma=10, vig=.05)


def samples(t):
    u = min(abs(t - x) for x in START)
    return 16 if u < .15 else 10
