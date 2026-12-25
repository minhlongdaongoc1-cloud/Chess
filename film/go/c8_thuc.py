"""20,5 – 24,5 s. THỨC: mặt trống lùi xa thành mặt trời. Mỗi chùm ba là một giờ, mỗi giờ thêm một nét khắc;
trời sáng thì mài lớp then đi, lộ ra son, vỏ trứng và vàng."""
import cv2

from chung import *
import c7_nhin
import tieude
import tranh
import trong

A, DAWN, END = T(11), T(12), T(13)
RS, RM = 165, 104                                                    # bán kính mặt trời, mặt trăng
NHAT = [(DAWN, 470), (T(12, 2), 900), (T(12, 3), 1360), (T(12, 4), 2060)]     # mỗi phách, một lượt mài lan tới đâu


def goc(h):
    """Góc bánh xe (độ) ở giờ thứ h: đứng yên hai giờ đầu, lặn ở giờ thứ tư, mọc lại ở giờ thứ mười hai, rồi về đúng chỗ cũ."""
    return float(np.interp(h, [0, 2, 12, 24], [50, 50, 270, 410]))


def quay(t):
    h = cl((t - A) / TRI, 0, 24)
    i = math.floor(h + 1e-6)
    nac = lerp(goc(i - 1), goc(i), spring(t - A - i * TRI + .02, 4.2, .52)) if i else goc(0)
    return math.radians(lerp(goc(h), nac, .62))


def cam(t):
    k = ramp(t, A, END)
    x, y, r = shake(t, [(A, 10), (T(12), 9), (T(12, 2), 5), (T(12, 3), 9), (T(12, 4), 5)])
    z = 1 + .13 * (1 - k) ** 1.6
    return flat(lerp(1010, 960, k) + x, lerp(560, 540, k) + y, z, r * .5)


def hien(t):
    """Độ hiện của từng vật: chạm đúng tích tắc của nó."""
    def k(n):
        d = t - (A + tranh.GIO[n] * TRI)
        if n == "mai":                                               # mái rơi xuống, dằn một cái
            return inn(cl((d + .15) / .15), 2.2) if d < 0 else 1 - .05 * math.exp(-d / .07) * abs(math.sin(d * 34))
        if n in ("troi", "ruong1", "ruong2", "cheo", "den"):
            return out(cl((d + .03) / .40), 2.6)
        return 0 if d < -.035 else spring(d + .035, 2.9, .60)
    return k


@lru_cache(None)
def truong(s):
    """Trường khoảng cách tới chỗ mặt trời mọc, xô lệch bằng nhiễu nhiều cỡ để mép mài loang như thật."""
    n = lac._fft(2048, 91, 120) * 62 + lac._fft(2048, 92, 42) * 40 + lac._fft(2048, 93, 13) * 11 + lac._fft(2048, 94, 3.5) * 2.4
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    return (np.hypot(x - 540, (y - tranh.HZ) * 1.12) + n[:H, :W]).astype(np.float32)


def mep(t):
    """Mép mài đã lan tới đâu (px)."""
    r = -400.0
    for a, b in NHAT:
        if t >= a - .02:
            r = lerp(r, b, expo(ramp(t, a - .02, a + .46), 4.6))
    return r


def so_gio(c, t, m):
    """Bộ đếm giờ, lăn như công-tơ."""
    h = cl((t - A) / TRI, 0, 24)
    i = math.floor(h + 1e-6)
    k = expo(cl((t - A - i * TRI) / .11), 5) if i else 1
    z = 134
    c.save()
    c.clipRect(skia.Rect.MakeLTRB(60, 66, 800, 206), True)
    for n, dy in ((i, (1 - k) * 160), (i - 1, -k * 160)):
        if n >= 0 and abs(dy) < 158:
            g = text(BIG, str(n), z)
            c.save(); c.translate(84, 190 + dy); c.drawPath(g.path, ink(m)); c.restore()
    w = lerp(text(BIG, str(max(i - 1, 0)), z).w, text(BIG, str(i), z).w, k)
    c.translate(84 + w + 18, 190)
    c.drawPath(text(SM, "giờ", 74).path, ink(m))
    c.restore()


def troi_ve(t):
    """Đường lùi của mặt trống từ cận cảnh thành mặt trời: (k, góc nhìn)."""
    k = io(ramp(t, A - .02, A + .36), 2.2)
    if k >= 1:
        return 1, None
    V = cam(t)
    x, y = V.pt(*tranh.tren_vong(quay(t)))
    z = V.F[0, 0] / V.F[2, 2]
    a = c7_nhin.tham(A)
    q = {n: lerp(a[n], b, k) for n, b in dict(u=0, v=0, pitch=0, yaw=0, roll=0, D=1500, cx=x, cy=y).items()}
    return k, dict(q, zoom=a["zoom"] * (RS / 1000 * z / a["zoom"]) ** k)


def samples(t):
    return 16 if t < A + .4 else 11 if t < DAWN else 6


def paint(S, t):
    d = t - A
    a = quay(t)
    V = cam(t)
    k = hien(t)
    P, Q = tranh.But(False), tranh.But(True)
    sun = lambda t: (*tranh.tren_vong(quay(t)), RS)
    moon = lambda t: (*tranh.tren_vong(quay(t) + math.pi), RM)
    bay = d < .40

    def ve(but, m):
        def f(c, t):
            c.save()
            cam(t).on(c)
            tranh.ve(c, but, t, hien(t), quay(t), None if bay and troi_ve(t)[0] < 1 else sun(t), moon(t), tn=t)
            c.restore()
            so_gio(c, t, m)
        return f
    fl = sum(q * math.exp(-(t - b) / .11) for b, q in ((A, .5), (DAWN, .9), (T(12, 2), .5), (T(12, 3), .9), (T(12, 4), .5)) if t >= b)
    ng = ss(ramp(t, DAWN - .05, T(12, 3)))                           # 0 đêm, 1 ngày
    sx, sy = V.pt(*tranh.tren_vong(a))
    mx, my = V.pt(*tranh.tren_vong(a + math.pi))
    e0 = ss(ramp(t, T(11, 2, 1), T(11, 2, 3)))                       # mặt trời lặn: đèn trời chuyển sang mặt trăng
    lx, ly = lerp(lerp(sx, mx, e0), sx, ng), lerp(lerp(sy, my, e0), sy, ng)
    L = (lerp(lx, 960, .25), min(ly, 640) - 60, lerp(640, 820, ng))
    z0 = mep(t)
    F = V.par()["M"]
    s = S.s
    G = (F @ np.diag([1 / s, 1 / s, 1]))
    f = cv2.warpAffine(truong(1), (G / G[2, 2])[:2].astype(np.float32), (S.w, S.h), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
    rip = [(*V.pt(NHX, NHY), r[2], r[3], r[4]) for NHX, NHY, h in ((tranh.NX, 760, 3),) for r in wave(t, [(A + h * TRI, 0, 0, .7)], c=1700, w=60, amp=.6, tau=.2)]
    par = dict(L=L, texs=.8, tu=900, tv=1500, hole=.75, relief=1.1, expo=lerp(.92, 1.0, ng) + .55 * fl, coat=lerp(.013, .010, ng))
    S.layer(None, pre=lambda S: S.mai(ve(P, EGG), ve(Q, THEN), f, z0, 250 * (1 - ss(ramp(t, T(12, 4), T(12, 4) + .4)))), M=V.par()["M"], rip=[(tranh.NX, 760, r[2], r[3], r[4]) for r in rip], **par)
    # đèn trong nhà: thứ duy nhất thức suốt đêm
    j = cl(k("den")) * (1 - .55 * ng)
    if j > 0:
        def den(c, t):
            cam(t).on(c)
            x, y, w, h = tranh.CUA
            c.translate(tranh.NX, tranh.NY); c.scale(tranh.NS, tranh.NS)
            r = skia.Rect.MakeXYWH(x, y, w, h)
            c.drawRect(r, skia.Paint(AntiAlias=True, Color4f=skia.Color4f(1, .50, .13, .85 * j)))
            c.drawCircle(0, y + h / 2, 250, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial((0, y + h / 2), 250, [skia.Color4f(1, .46, .12, .20 * j).toColor(), 0])))
        S.light(den, 1.6, K=2)
    # mặt trống đang lùi xa, đàn chim bay quanh rồi toả đi
    if bay:
        def lui(c, t):
            q = troi_ve(t)[1]
            if q is None:
                return
            tilt(**q).on(c)
            c7_nhin.disc(c, t, c7_nhin.phase(t), False)
        q = troi_ve(t)[1]
        if q:
            S.layer(lui, **tilt(**q).par(texs=.8, relief=1.2, L=L, expo=1 + .5 * fl, **SAO))
    if d < 1.35:
        def cm(t, h=0.0):
            q = troi_ve(t)[1]
            if q:
                return tilt(**q, h=h)
            x, y = cam(t).pt(*tranh.tren_vong(math.radians(50)))
            return tilt(0, 0, zoom=RS / 1000 * cam(t).F[0, 0], D=1500, cx=x, cy=y - 1500 * max(0, t - A - .34) ** 1.7, h=h)

        def huong(t):                                                # đàn chim lượn chậm lại khi vòng bay rộng ra
            e = t - A
            return c7_nhin.angle(t) - 1.75 * (e - .22 * (1 - math.exp(-e / .22)))
        S.layer(lambda c, t: c7_nhin.birds(c, t, c7_nhin.phase(t), huong(t), False, cm, 2300 * max(0, t - A - .12) ** 1.5), K=14, L=L, relief=1.2, texs=1.0, crink=.6, expo=1.1)
    tieude.scrim(S, .55)
    tieude.paint(S, t, L=(500, 500, 700))
    c7_nhin.gan(S, t, L)
    burst(S, A + 3 * TRI, *V.pt(tranh.NX, 700), 700, 700, .2, .7, 160, 1.3, key=80)
    for i, (b, _) in enumerate(NHAT):                                # bụi vàng bay lên từ mép mài
        burst(S, b, *V.pt(540, tranh.HZ), 2600, 2600, .24, .8, max(60, (NHAT[i - 1][1] if i else 60)), 1.5, key=84 + i, ring=i > 0)
    return dict(bloom=.10 + .06 * fl, halo=.05 + .05 * fl, vig=.26)
