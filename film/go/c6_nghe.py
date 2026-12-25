"""12,5 – 16,5 s. NGHE: tên phim vỡ thành bụi vàng; mỗi nốt nhạc làm bụi dồn về các đường nút của mặt trống (hình Chladni)."""
import os

from scipy.ndimage import map_coordinates
from scipy.special import jv

from chung import *
import c5_ten
import tieude

NP, CX, CY, RR = 170000, 1300, 470, 1250
AT = [T(7), T(7, 3), T(7, 4), T(8), T(8, 2), T(8, 3), T(8, 4)]           # lúc đổi hình; hình cuối là chính mặt trống
END = T(9)
# w(r, a) = tổng c·J_n(k r)·cos(n a): các kiểu rung của mặt trống tròn
MODE = [[(1, 3, 19), (.9, 9, 19)], [(1, 2, 26), (1, 10, 26)], [(1, 6, 24), (1.1, 0, 24)], [(1, 8, 30), (1, 16, 30), (.8, 0, 30)],
        [(1, 4, 34), (1, 20, 34)], [(1, 14, 40), (1.1, 0, 40)]]


def _pair(a, b):
    """Ghép hạt với đích theo hướng rồi theo bán kính, để không hạt nào phải bay quá xa."""
    def key(p):
        q = np.arctan2(p[:, 1] - CY, p[:, 0] - CX)
        return np.lexsort((np.hypot(p[:, 0] - CX, p[:, 1] - CY), np.floor(q / TAU * 220)))
    o = np.empty_like(b)
    o[key(a)] = b[key(b)]
    return o


def _pick(draw, n, r, s=.75):
    """n điểm ngẫu nhiên trong phần vàng của một hình vẽ."""
    w, h = int(W * s), int(H * s)
    sf = skia.Surface(w, h)
    c = sf.getCanvas()
    c.clear(0xFF000000)
    c.scale(s, s)
    draw(c)
    m = sf.toarray(colorType=skia.kRGBA_8888_ColorType)
    yy, xx = np.nonzero(m[..., 0] > 120)
    i = r.integers(0, len(xx), n)
    return np.stack([(xx[i] + r.random(n)) / s, (yy[i] + r.random(n)) / s], 1)


@lru_cache(None)
def stages():
    f = os.path.join(os.path.dirname(lac.CACHE), "chladni.npy")
    if os.path.exists(f):
        return np.load(f)
    import c7_nhin
    r = np.random.default_rng(7)
    st, mg = 2.5, 120
    gx, gy = np.meshgrid(np.arange(-mg, W + mg, st), np.arange(-mg, H + mg, st))
    rad, ang = np.hypot(gx - CX, gy - CY), np.arctan2(gy - CY, gx - CX)
    V = flat(*c5_ten.cam(T(7)))
    P = [_pick(lambda c: (V.on(c), c5_ten.letters(c, T(7))), NP, r)]
    p = np.stack([r.uniform(-60, W + 60, NP), r.uniform(-60, H + 60, NP)], 1)
    p = _pair(P[0], p)
    for m in MODE:
        w = sum(c * jv(n, k * rad / RR) * np.cos(n * ang) for c, n, k in m)
        dy, dx = np.gradient(w, st)
        F = [w, dx, dy]
        q = p + r.normal(0, 70, p.shape)
        for _ in range(14):
            ij = [(q[:, 1] + mg) / st, (q[:, 0] + mg) / st]
            v, a, b = (map_coordinates(g, ij, order=1, mode="nearest") for g in F)
            d = -v / (a * a + b * b + 2e-8)
            z = np.minimum(1, 22 / np.maximum(np.hypot(d * a, d * b), 1e-6))
            q += np.stack([d * a * z, d * b * z], 1)
        q += seeds(NP, 60)["g"] * 1.9
        P.append(q.copy())
        p = q
    P.append(_pair(p, _pick(lambda c: c7_nhin.dust_target(c), NP, r)))
    o = np.stack(P).astype(np.float32)
    lac.luu(f, o)
    return o


def positions(t):
    P = stages()
    i = max(n for n, a in enumerate(AT) if t >= a - 1e-6)
    d = t - AT[i]
    q = seeds(NP, 60)
    a, b = P[i], P[i + 1]
    dur = .46 if i == 0 else .30
    k = np.clip((d - .10 * q["v"] * dur) / (dur * (.62 + .38 * q["u"])), 0, 1)
    k = (1 - (1 - k) ** 3)[:, None]
    p = a + (b - a) * k
    hop = (150 if i == 0 else 42) * np.sin(np.pi * k) * (1 - k * .5)
    p = p + q["g"] * hop
    if i == 0:                                                           # chữ nổ tung ra trước khi tìm chỗ đứng
        o = a - [960, 560]
        p = p + o * (np.sin(np.pi * k) * .55 * (.4 + q["w"][:, None]))
    return p + q["g"] * (1.6 * math.exp(-d / .18) * math.sin(TAU * 21 * d)), d, i


def paint(S, t):
    p, d, i = positions(t)
    fl = math.exp(-d / .10)
    L = (lerp(620, 1480, ss(ramp(t, T(7), END))), 150, 800)
    rip = wave(t, [(a, CX, CY, 1.1 if n in (0, 6) else .8) for n, a in enumerate(AT)], c=2300, w=70, amp=.9, tau=.26)
    par = dict(L=L, rip=rip)
    x, y, _ = shake(t, [(a, 14 if n == 0 else 5) for n, a in enumerate(AT)])
    if t < T(7) + .24:                                                   # nền son tắt đi từ tâm trống
        S.ground(SON, tu=700, tv=300, mott=.9, **par)
        S.layer(lambda c, t: (c.drawCircle(CX, CY, (r := 40 + 1900 * out(cl((t - T(7) + .012) / .2), 1.8)), ink(THEN)), c.drawCircle(CX, CY, r, line(GOLD, 16)), c.drawCircle(CX, CY, r + 24, line(GOLD, 5))), **par)
    else:
        S.ground(**par, coat=.016 + .03 * fl)
    q = seeds(NP, 60)
    lx = np.clip(1.25 - np.hypot(p[:, 0] - L[0], (p[:, 1] - 420) * 1.2) / 1500, .35, 1.2)
    side = q["g"] @ (np.array([L[0] - CX, L[1] - 520]) / math.hypot(L[0] - CX, L[1] - 520))    # gờ bụi: sườn hướng đèn sáng hơn
    v = (.50 + .30 * np.clip(side, -1.2, 1.4) + .65 * q["u"] ** 3 + .5 * fl) * lx
    n2 = 2 if d < .3 else 1
    for z in range(n2):                                                 # hai lớp lệch nửa khung khi bụi bay nhanh
        pp = positions(t + (z - .5) * .006)[0] if n2 == 2 else p
        S.dust(pp[:, 0] + x, pp[:, 1] + y, .75 + .75 * q["w"], v, (.92 if n2 == 1 else .6) * tieude.clear(pp[:, 0], pp[:, 1], 0, t))
    tieude.paint(S, t, **par)
    return dict(bloom=.12 + .06 * fl, halo=.05 + .05 * fl, vig=.30)
