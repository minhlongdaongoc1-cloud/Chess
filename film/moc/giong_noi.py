"""Giọng của Poddy và bầy Poddy con: đọc bằng Piper (giọng vais1000, CC BY 4.0), rồi tách ra bằng WORLD để hát đúng nốt, đổi tầm vóc, thì thầm.

    PIPER_VI=đường_dẫn/vi_VN-vais1000-medium.onnx
"""
import functools
import hashlib
import os
import sys
import warnings

import numpy as np
import pyworld as pw
import scipy.signal as sg

warnings.filterwarnings("ignore")
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "go"))
from nhaccu_go import SR, fades, filt, hz, peak

BAN = hashlib.sha1(open(os.path.abspath(__file__), "rb").read()).hexdigest()[:8]   # sửa mã thì kho cũ hết hiệu lực
FP = 5.0                                                                 # mỗi khung phân tích 5 ms
MODEL = os.environ.get("PIPER_VI", "vi_VN-vais1000-medium.onnx")
PHU = set("bcdfghjklmnpqrstvwxzŋɗɣɲʃ̪ʔ")                                   # phụ âm trong bảng âm của espeak


@functools.lru_cache(None)
def _may():
    from piper_tts import PiperVoice
    return PiperVoice.load(MODEL, include_alignments=True)


@functools.lru_cache(None)
def doc(s, cham=1.0, on=.35, hat=1):
    """Đọc một câu. Trả về tín hiệu 48 kHz và [(âm, giây bắt đầu, giây kết thúc)]."""
    from piper_tts import SynthesisConfig
    import onnxruntime
    onnxruntime.set_seed(hat)
    a = next(iter(_may().synthesize(s, SynthesisConfig(length_scale=cham, noise_scale=on, noise_w_scale=.15), include_alignments=True)))
    x = sg.resample_poly(a.audio_float_array.astype(float), 320, 147)
    al, t = [], 0.0
    for p in a.phoneme_alignments:
        d = p.num_samples / 22050
        al.append((p.phoneme, t, t + d))
        t += d
    return x, al


@functools.lru_cache(None)
def tach(s, cham=1.0, on=.35, hat=1):
    """Phân tích: cao độ, đường bao phổ, độ hơi."""
    x, al = doc(s, cham, on, hat)
    f0, t = pw.harvest(x, SR, f0_floor=110, f0_ceil=480, frame_period=FP)
    f0 = pw.stonemask(x, f0, t, SR)
    return f0, pw.cheaptrick(x, f0, t, SR), pw.d4c(x, f0, t, SR), al


def nho(f):
    """Nhớ kết quả trên đĩa (thư mục NHAC_KHO) theo tham số, để sửa nhạc không phải hát lại từ đầu."""
    @functools.wraps(f)
    def g(*a, **k):
        kho = os.environ.get("NHAC_KHO", "")
        if not kho:
            return f(*a, **k)
        p = os.path.join(kho, "hat_" + hashlib.sha1((f.__name__ + BAN + repr((a, sorted(k.items())))).encode()).hexdigest()[:20] + ".npz")
        if not os.path.exists(p):
            os.makedirs(kho, exist_ok=True)
            x, c = f(*a, **k)
            np.savez(p, x=x, c=c)
        z = np.load(p)
        return z["x"], float(z["c"])
    return g


def _khuon(sp, k):
    """Co giãn phổ theo tần số: k > 1 là đầu nhỏ, k < 1 là đầu to."""
    n = sp.shape[1]
    q = np.arange(n) / k
    i = np.minimum(q.astype(int), n - 2)
    w = np.minimum(q - i, 1)
    return np.exp(np.log(sp[:, i] + 1e-16) * (1 - w) + np.log(sp[:, i + 1] + 1e-16) * w)


THANH = {"ngang": [(0, .7), (.12, 0), (.75, -.2), (1, -1.5)], "nang": [(0, .8), (.35, 0), (1, -3.2)], "sac": [(0, -1.2), (.3, -.6), (1, 3.0)], "huyen": [(0, .3), (1, -2.4)], "hoi": [(0, 0), (.5, -2.6), (1, .8)]}


@nho
def am(chu, not_, dai, thanh="ngang", than=1.10, hoi=0.0, rung=0.0, luyen=0.0, gam=0.0, hat=2, cham=2.2):
    """Hát một âm tiết ở nốt midi not_, dài `dai` giây. Âm đầu giữ nguyên tốc độ, phần nguyên âm co giãn.
    chu: một chữ, hoặc (câu, thứ tự chữ) để lấy chữ ấy từ trong câu – phụ âm đầu rõ hơn đọc rời.
    Trả về (tín hiệu, giây mà nguyên âm bắt đầu) để đặt nguyên âm đúng phách."""
    cau, k = (chu + "!", 0) if isinstance(chu, str) else chu
    f0, sp, ap, al = tach(cau, cham, .35, hat)
    n = len(f0)
    tu, w = [], []
    for q in al:                                                           # tách câu thành từng chữ
        if q[0] in " $^":
            if w:
                tu.append(w)
            w = []
        elif q[0] not in "!?.,":
            w.append(q)
    w = tu[k]
    na = [i for i, (p, _, _) in enumerate(w) if p not in PHU and p not in "\u02c8\u02cc123456\u02d0-"]
    k0 = na[0]
    while k0 and w[k0 - 1][0] in "\u02c8\u02cc":                           # dấu nhấn thuộc về nguyên âm
        k0 -= 1
    a, b, ws = w[k0][1], w[na[-1]][2], w[0][1]
    cuoi = [z for p, y, z in w if p in PHU and y >= b - 1e-6]
    e = max(cuoi) if cuoi else b
    a, b, e, ws = (min(q / FP * 1000, n - 1) for q in (a, b, min(e + .04, n * FP / 1000), max(ws - .035, 0)))
    dau, duoi = min(a - ws, 24), e - b
    N = int(dai / FP * 1000)
    giua = max(N - duoi, 4)
    src = np.r_[np.arange(int(dau)) + a - int(dau), np.linspace(a, b, int(giua)), np.linspace(b, e, int(max(duoi, 1)))]
    i = np.clip(src.round().astype(int), 0, n - 1)
    m = len(i)
    q = np.clip((np.arange(m) - dau) / max(m - dau, 1), 0, 1)
    t = np.arange(m) * FP / 1000
    ts, vs = zip(*THANH[thanh])
    note = not_ + np.interp(q, ts, vs) + luyen * np.exp(-q * 9) + rung * np.sin(2 * np.pi * 5.6 * t) * np.clip(q * 2 - .4, 0, 1)
    f = np.where(f0[i] > 0, hz(note), 0.0)
    f[int(dau):int(dau + giua)] = hz(note)[int(dau):int(dau + giua)]
    S, A = _khuon(sp[i], than), np.clip(_khuon(ap[i], than) + hoi, 0, 1)
    if gam:                                                                # gầm: rung biên độ và cao độ theo nửa tần số
        f = f * (1 + .035 * gam * np.sin(2 * np.pi * 31 * t))
        A = np.clip(A + .25 * gam, 0, 1)
    x = pw.synthesize(f.astype(float), S.copy(order="C"), A.copy(order="C"), SR, FP)
    x = peak(x, 2900, .8, 4.0)                                             # hét thì sáng tiếng hơn nói
    x = x / (np.abs(x).max() + 1e-9)
    if thanh == "nang":                                                    # dấu nặng: tắc họng, cụt
        k = len(x) - int(.05 * SR)
        x[k:] *= np.linspace(1, 0, len(x) - k) ** 2
    return fades(x, .002, .02), int(dau) * FP / 1000


@nho
def bay(chu, not_, dai, n=8, lech=.016, than=(1.0, 1.30), rong=.85, seed=0, **k):
    """Cả bầy cùng hô: nhiều vóc dáng, lệch giờ, lệch giọng một chút."""
    r = np.random.default_rng(seed)
    o = np.zeros((int((dai + .35) * SR), 2))
    for i in range(n):
        x, c = am(chu, not_ + r.normal(0, .16) + (12 if i % 4 == 3 else 0), dai * r.uniform(.92, 1.06), than=r.uniform(*than), hat=1 + i % 3, **k)
        p = rong * ((i + .5) / n * 2 - 1) if n > 1 else 0
        j = int(max(0, .11 - c + r.normal(0, lech)) * SR)
        m = min(len(x), len(o) - j)
        o[j:j + m] += np.stack([x[:m] * np.sqrt((1 - p) / 2), x[:m] * np.sqrt((1 + p) / 2)], 1)
    return o / np.sqrt(n), .11


def thi_tham(s, dai, than=1.0, cham=1.3):
    """Thì thầm: bỏ hết thanh, chỉ còn hơi thổi qua khuôn miệng."""
    f0, sp, ap, al = tach(s, cham)
    n = len(f0)
    i = np.linspace(0, n - 1, int(dai * 1000 / FP)).round().astype(int)
    S = _khuon(sp[i], than)
    S = S / (S.mean(1, keepdims=True) + 1e-9) * (S.mean(1, keepdims=True) + 1e-9) ** .75
    x = pw.synthesize(np.zeros(len(i)), S.copy(order="C"), np.ones(S.shape), SR, FP)
    x = filt(x, "highpass", 500)
    return fades(x / np.abs(x).max(), .01, .05), al


def noi(s, dai, cao=5.0, than=1.17, cham=1.0, on=.3, hat=1, nhan=1.25):
    """Poddy nói cả câu trong đúng `dai` giây. Trả về tín hiệu và giờ bắt đầu của từng chữ (kèm giờ kết thúc)."""
    f0, sp, ap, al = tach(s, cham, on, hat)
    n = len(f0)
    x0 = al[1][1]                                                         # sau ký hiệu mở đầu
    x1 = [b for p, a, b in al if p not in "$.!? "][-1]
    N = int(dai * 1000 / FP)
    src = np.linspace(x0 / FP * 1000, min(x1 / FP * 1000 + 8, n - 1), N)
    i = src.round().astype(int).clip(0, n - 1)
    f = f0[i]
    g = f > 0
    tb = np.exp(np.log(f[g]).mean())
    f = np.where(g, tb * (np.maximum(f, 1) / tb) ** nhan * 2 ** (cao / 12), 0)
    x = pw.synthesize(f.astype(float), _khuon(sp[i], than).copy(order="C"), _khuon(ap[i], than).copy(order="C"), SR, FP)
    w = [x0] + [b for p, a, b in al if p == " "]
    k = dai / (min(x1 + .04, n * FP / 1000) - x0)
    return fades(x / np.abs(x).max(), .003, .02), np.array([(a - x0) * k for a in w] + [dai])
