"""Ba giác quan ở góc trái dưới: NGHE -> NHÌN -> THỨC. Chữ N và H ở lại, các chữ khác lật như số trên công-tơ."""
from chung import *

SZ, X0, Y0 = 222, 84, 930
W3 = ["NGHE", "NHÌN", "THỨC"]
AT = [T(7), T(9), T(11)]
OUT = T(13)
KEEP = [{0: 0, 2: 1}, {1: 1}]                    # chữ nào của tiếng trước nằm lại ở chỗ nào của tiếng sau
MAT = [SON, EGG, GOLD]
CAPS = ["âm thanh đi thẳng vào mô hình", "bắt được chuyển động mà ảnh tĩnh bỏ lỡ", "tự làm việc hàng giờ, có khi hơn một ngày"]
G = [text(BIG, s, SZ) for s in W3]
FLIP = .24


def _set(c, q, x, dy, m):
    if abs(dy) >= 1.32 * SZ:
        return
    c.save()
    c.translate(x, Y0 + dy)
    c.drawPath(q.path, ink(m))
    c.restore()


def draw(c, t):
    i = sum(t >= a for a in AT) - 1
    if i < 0 or t > OUT + .4:
        return
    m = MAT[i]
    c.save()
    c.clipRect(skia.Rect.MakeLTRB(0, Y0 - SZ * 1.10, 1400, Y0 + SZ * .17), True)
    lift = -1.4 * SZ * inn(ramp(t, OUT, OUT + .22), 2.2)
    k = expo(ramp(t, AT[i] - .02, AT[i] + FLIP), 6)
    keep = KEEP[i - 1] if i else {}
    for n, q in enumerate(G[i].glyphs):
        src = [a for a, b in keep.items() if b == n]
        if src:
            _set(c, q, X0 + lerp(G[i - 1].glyphs[src[0]].x, q.x, k), lift, m)
        else:
            j = expo(ramp(t, AT[i] - .02 + .028 * n, AT[i] + FLIP + .028 * n), 6)
            _set(c, q, X0 + q.x, (1 - j) * 1.32 * SZ + lift, m)
    if i and k < 1:
        for n, q in enumerate(G[i - 1].glyphs):
            if n not in keep:
                _set(c, q, X0 + q.x, -k * 1.32 * SZ, m)
    c.restore()


@lru_cache(None)
def _cach(i):
    """Khoảng cách (px) từ mỗi điểm của khung tới nét chữ gần nhất của tiêu đề thứ i, lưới nửa độ phân giải."""
    from scipy.ndimage import distance_transform_edt as edt
    def d_(x, y, g, px):
        a = np.zeros((H // 2, W // 2, 4), np.uint8)
        with skia.Surface(a) as c:
            c.scale(.5, .5); c.translate(x, y); c.drawPath(g.path, skia.Paint(AntiAlias=True, Color=0xFFFFFFFF))
        return edt(a[..., 3] < 128) * 2 - px
    return d_(X0, Y0, G[i], 0).astype(np.float32), d_(X0 + 8, Y0 + 78, text(SM, CAPS[i], 50), 14).astype(np.float32)


def clear(x, y, i, t):
    """1 = thoáng, 0 = sát nét chữ thứ i: cát dạt ra đúng hình chữ, chữ hiện tới đâu dạt tới đó."""
    j = np.clip(y / 2, 0, H // 2 - 1).astype(np.int32), np.clip(x / 2, 0, W // 2 - 1).astype(np.int32)
    o = 1.0
    for m, a in zip(_cach(i), (np.clip((t - AT[i] - (x - X0) / 760 * .10) / .12, 0, 1), np.clip((t - AT[i] - .12 - (x - X0) / 760 * .28) / .12, 0, 1))):
        k = np.clip((m[j] - 9) / 26, 0, 1)
        o = o * (1 - a * (1 - k * k * (3 - 2 * k)))
    return o


def scrim(S, a=1.0):
    """Tối dần về góc trái dưới để tiêu đề luôn đọc được."""
    sh = skia.GradientShader.MakeRadial((0, 0), 1, [skia.Color4f(0, 0, 0, q).toColor() for q in (.97, .93, .62, 0)], [0, .52, .76, 1])

    def d_(c, t):
        c.translate(330, 960)
        c.scale(1010, 470)
        c.drawRect(skia.Rect.MakeLTRB(-2, -1, 2, 1), ink(THEN, a, sh))
    S.layer(d_, K=1, rows=(480, 1080), relief=0, coat=0, spot=0, fleck=0)


def paint(S, t, **par):
    if t < AT[0] or t > OUT + .5:
        return
    S.layer(draw, rows=(Y0 - SZ * 1.2, Y0 + SZ * .3), relief=1.4, tu=640, tv=900, K=min(S.K, 6), **par)
    caption(S, *[(q, X0 + 8, Y0 + 78, 50, a + .10, b - .16 - .018 * q.count(" ")) for q, a, b in zip(CAPS, AT, AT[1:] + [OUT])])      # rút hết đúng lúc chữ lớn lật
