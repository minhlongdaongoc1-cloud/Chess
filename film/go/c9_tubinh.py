"""24,5 – 29,5 s. Bức tranh hoá ra là một tấm bình phong bốn cánh; mỗi phách một cánh lật, mặt sau là một con số.
Rồi cả bốn cánh khép lại thành bốn vạch, chập vào nhau thành một con trỏ."""
from chung import *
import c8_thuc
import ca_chep
import tieude
import tranh
import trong

A, FLIP, HOLD, KHEP, END = T(13), T(14), T(15), T(15, 2, 1), T(15, 3)
PW, HB = 480, 540
CON = (10, 124)                                                      # con trỏ: rộng, cao
SO = [("78", ",5%", ("toán nghiên cứu", "từng bỏ ngỏ")), ("89", ",6%", ("Vals Code", "Migration v1.1")),
      ("67", ",3%", ("Terminal-Bench", "4.1")), ("1,05", "triệu", ("token", "ngữ cảnh"))]
NEN = [(SON, GOLD, GOLD, THEN), (EGG, THEN, SON, THEN), (GOLD, THEN, THEN, THEN), (THEN, GOLD, GOLD, SON)]       # nền, số, nét trống, biển chữ


# --- mặt sau ------------------------------------------------------------------------------
def so(c, i):
    """Mặt sau cánh i, toạ độ tranh 1920 x 1080: bốn nền khác nhau, chung một mặt trống vẽ nét."""
    nen, ms, mn, mc = NEN[i]
    x0 = PW * i + PW / 2
    c.save()
    c.clipRect(skia.Rect.MakeLTRB(PW * i, 0, PW * i + PW, 1080))
    c.drawPaint(ink(nen))
    c.save(); c.translate(960, 540); c.scale(.93, .93)
    for r in (222, 258, 300, 344, 352, 524, 570, 694, 738, 888, 922, 968, 1000):
        c.drawCircle(0, 0, r, line(mn, 2.6, .55))
    for p, w in ((trong.star_path(), 3.4), (trong.tangents(280, 30, 12), 2.4), (trong.dots(280, 30, 12), 2.4), (trong.ess(323, 34, 11), 3), (trong.tangents(547, 64, 11), 2.4), (trong.dots(547, 64, 11), 2.4),
                 (trong.tangents(717, 84, 11), 2.4), (trong.dots(717, 84, 11), 2.4), (trong.saw(924, 964, 126), 2.2)):
        c.drawPath(p, line(mn, w, .55))
    for j in range(trong.N_CHIM):
        c.save(); trong.place(c, 806, (j + .5) * TAU / trong.N_CHIM, 1.46)
        b = trong.bird((j * 5) % trong.Q); [c.drawPath(z, line(mn, 2.2, .6)) for z in (b[0], b[1])]
        c.restore()
    c.restore()
    s1, s2 = fit(SO[i][0], 408, 300), fit(SO[i][1], 408, 210)
    g1, g2 = text(BIG, SO[i][0], s1), text(BIG, SO[i][1], s2)
    h1, h2 = 2 * capmid(s1), 2 * capmid(s2)
    y1 = 398 + (20 if i == 3 else 0)
    y2 = y1 + 50 + h2 + (24 if i == 3 else 0)
    chu = [moved(g.path, x0 - g.w / 2, y) for g, y in ((g1, y1), (g2, y2))]
    for p in chu:                                                    # xoá nét trống quanh số trước, rồi mới đặt số
        c.drawPath(p, line(nen, 20, 1, join=skia.Paint.kRound_Join))
    for p in chu:
        c.drawPath(p, ink(ms))
    r = skia.Rect.MakeXYWH(x0 - 208, 782, 416, 176)                  # biển chữ
    c.drawRect(r, line(nen, 26)); c.drawRect(r, ink(mc)); c.drawRect(r, line(GOLD if i != 2 else THEN, 3.4))
    if i == 2:
        r.inset(8, 8); c.drawRect(r, line(GOLD, 2.6))
    c.restore()


def bien(c, i):
    """Chữ trên biển: ngà trơn để đọc được ngay."""
    for j, s in enumerate(SO[i][2]):
        g = text(SM, s, 50)
        c.drawPath(moved(g.path, PW * i + PW / 2 - g.w / 2, 854 + 62 * j), ink(EGG))


def khung(c, i, b, m):
    """Viền sơn quanh cánh, dày b."""
    if b <= .2:
        return
    r = skia.Rect.MakeLTRB(PW * i + b / 2, b / 2, PW * i + PW - b / 2, 1080 - b / 2)
    c.drawRect(r, line(THEN, b)); r.inset(b * .5 + 3, b * .5 + 3); c.drawRect(r, line(GOLD if m != GOLD else THEN, 3.2, cl(b / 6)))


def anh(s, draw):
    """Vẽ một lần ra ảnh trọng số để dán lên các cánh."""
    info = skia.ImageInfo.Make(round(W * s), round(H * s), skia.kRGBA_F16_ColorType, skia.kPremul_AlphaType, skia.ColorSpace.MakeSRGBLinear())
    f = skia.Surface.MakeRaster(info)
    c = f.getCanvas()
    c.clear(0); c.scale(s, s)
    draw(c)
    return f.makeImageSnapshot()


@lru_cache(None)
def mat_sau(s):
    return anh(s, lambda c: [(so(c, i), khung(c, i, 15, NEN[i][0])) for i in range(4)])


# --- hình học ------------------------------------------------------------------------------------
def may(t):
    """Máy quay: lùi ra, vòng qua một bên, rồi tiến lại chính diện để xem số."""
    k = io(ramp(t, A - .02, A + .95), 2.6)
    e = io(ramp(t, A + .75, FLIP + .10), 2.0)
    h = ss(ramp(t, FLIP, KHEP + .4))
    x, y, r = shake(t, [(A, 10)] + [(T(14, b), 13) for b in (1, 2, 3, 4)])
    z = lerp(lerp(1, .69, k), .835, e) * (1 + .035 * h)
    return Cam3(0, 0, lerp(3.5 * k, 0, e), lerp(-19 * k, 0, e), r * .4, z, 2700, 960 + x, 540 + lerp(-26 * k, -18, e) + y)


def gap(t):
    """Độ gập zíc zắc (độ)."""
    return lerp(lerp(0, 27, io(ramp(t, A - .02, A + .80), 2.4)), 7.0, io(ramp(t, A + .9, FLIP + .15), 2)) + 3.2 * math.exp(-max(0, t - A) / .10) * (t >= A)


def lat(t, i):
    """Góc lật của cánh i: lấy đà một chút rồi quật qua, dội lại."""
    b = T(14, i + 1)
    lui = -13 * math.sin(math.pi * ramp(t, b - .34, b - .06)) if t < b - .06 else 0
    return lui + 180 * spring(t - b + .075, 2.6, .50)


def khep(t, i):
    """Khép: cánh quay cạnh về phía ta, rồi trượt vào giữa thành con trỏ."""
    j = abs(i - 1.5) - .5
    return io(ramp(t, KHEP + .05 * j, KHEP + .24 + .05 * j), 2.4), expi(ramp(t, KHEP + .20, END), 5)


def canh(t, i, cam):
    """(ma trận tranh -> màn hình, xoay pháp tuyến, có phải mặt sau, độ hẹp)."""
    f = math.radians(gap(t) * (1 if i % 2 else -1))
    k, m = khep(t, i)
    a = f * (1 - k) + math.radians(lat(t, i)) + k * math.pi / 2
    x = (i - 1.5) * PW * math.cos(f) * (1 - m) * (1 + .012 * k)
    co, si = math.cos(a), math.sin(a)
    v = lerp(1, CON[1] / (1080 * cam.F / cam.D), m)
    X = cam.M[:, :3] @ np.array([[co, 0, x], [0, v, 0], [si, 0, 0]]) + np.outer(cam.M[:, 3], [0, 0, 1])
    q = X @ [0, 0, 1]
    ux = X @ [1, 0, 1]
    back = (ux[0] / ux[2]) < (q[0] / q[2])                           # trục u chạy ngược trên màn hình: đang thấy mặt sau
    s = -1 if back else 1
    F = X @ np.array([[s, 0, -s * (PW * i + PW / 2)], [0, 1, -HB], [0, 0, 1.0]])
    R = np.diag([1, 1, -1.0]) @ cam.R @ np.array([[s * co, 0, -s * si], [0, 1, 0], [s * si, 0, s * co]])
    return View(F, R), back, k


def samples(t):
    return 9 if FLIP - .2 < t < T(14, 4) + .5 or t > KHEP else 6


def paint(S, t):
    d = t - A
    sm = skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)
    q = c8_thuc.quay(t)
    sun, moon = (*tranh.tren_vong(q), c8_thuc.RS), (*tranh.tren_vong(q + math.pi), c8_thuc.RM)
    b = 15 * out(ramp(t, A - .01, A + .16), 2.5)

    def truoc(c):
        tranh.ve(c, tranh.But(True), t, c8_thuc.hien(t), q, sun, moon, tn=t)
        ca_chep.ve(c, t)
        if d < .5:
            c.save(); c.translate(0, -230 * inn(ramp(t, A + .16, A + .34), 2)); c8_thuc.so_gio(c, t, THEN); c.restore()
        for i in range(4):
            khung(c, i, b, None)
    front = anh(S.s, truoc) if t < T(14, 4) + .3 else None
    back = mat_sau(S.s)
    fl = [math.exp(-(t - T(14, i + 1)) / .10) if t >= T(14, i + 1) else 0 for i in range(4)]
    e = ss(ramp(t, A, FLIP))
    h = ss(ramp(t, HOLD - .1, KHEP))
    L = (lerp(1360, 560, e) if t < FLIP else lerp(560, 1500, h), lerp(315, 180, min(1, d / .5)), lerp(820, 760, e))
    toi = ss(ramp(t, A, A + .5))
    S.ground(L=(960, -120, 800), coat=.016, coatw=900, expo=lerp(.3, 1, toi))

    def dan(c, t, i, guong=False):
        cam = may(t)
        V, sau, k = canh(t, i, cam)
        r = skia.Rect.MakeXYWH(PW * i, 0, PW, 1080)
        c.save()
        V.on(c)
        if guong:
            c.concat(skia.Matrix.Translate(0, 2 * 1080 + 26)); c.scale(1, -1)
        c.drawImageRect(back if sau else front or back, skia.Rect.MakeXYWH(r.x() * S.s, 0, PW * S.s, 1080 * S.s), r, sm)
        c.restore()
    gt = lambda i: canh(t, i, may(t))
    order = sorted(range(4), key=lambda i: abs(lat(t, i) % 180 - 90) < 80)     # cánh đang lật vẽ sau cùng
    if t > A + .05 and t < KHEP + .3:                                # soi bóng trên sàn sơn
        S.layer(lambda c, t: [dan(c, t, i, True) for i in order], K=3, texs=.8, relief=.3, L=L, expo=.42 * toi, coat=0, spot=0)

        def mo(c, t):
            y = may(t).pt(0, HB)[1]
            sh = skia.GradientShader.MakeLinear([(0, y - 30), (0, y + 210)], [skia.Color4f(0, 0, 0, q).toColor() for q in (.30, 1)])
            c.drawRect(skia.Rect.MakeLTRB(0, y - 30, W, H + 10), ink(THEN, 1, sh))
        S.layer(mo, K=1, relief=0, L=(960, 900, 700), coat=.010, spot=0)
    for i in order:
        V, sau, k = gt(i)
        kw = dict(texs=.8, hole=.75, relief=1.1, coat=.010, L=L, expo=1 + .75 * fl[i])
        if not sau:
            kw.update(tu=900, tv=1500)
        else:
            kw.update(tu=(300, 700, 1190, 60)[i], tv=(300, 200, 760, 300)[i], hole=.5)
        if k < .995:
            S.layer(lambda c, t: dan(c, t, i), **V.par(**kw))
            if sau:
                S.layer(lambda c, t: (canh(t, i, may(t))[0].on(c), bien(c, i)), **V.par(L=L, gap=0, relief=.35, hole=0, crink=.35, coat=0, spot=0, expo=1 + .6 * fl[i]))
    if t > KHEP:                                                     # cạnh vàng của bốn cánh -> con trỏ
        def vach(c, t):
            cam = may(t)
            z = cam.F / cam.D
            for i in range(4):
                k, m = khep(t, i)
                w = CON[0] * ss(cl((k - .55) / .45))
                if w > .1:
                    x = cam.pt((i - 1.5) * PW * (1 - m), 0)[0]
                    hh = lerp(1080 * z, CON[1], m)
                    c.drawRect(skia.Rect.MakeXYWH(lerp(x, 960, m) - w / 2, lerp(cam.pt(0, 0)[1], 540, m) - hh / 2, w, hh), ink(GOLD))
        S.layer(vach, K=8, L=(960, 300, 800), tu=600, tv=300, hole=0, expo=1.15)
    for i in range(4):
        x, y, _ = may(t).pt((i - 1.5) * PW, 0)
        vun(S, T(14, i + 1), x, y, 390, 880, 3400, 1500, .24, 1.0, 100 + i)
    if d < .5:
        tieude.paint(S, t, L=(500, 500, 700))
    caption(S, ("Số liệu do OpenAI công bố", 960, 1052, 40, T(14, 2), KHEP - .06, dict(anchor=.5)), L=L)
    q = max(fl)
    return dict(bloom=.10 + .05 * q, halo=.05 + .04 * q, vig=.26 + .08 * toi)
