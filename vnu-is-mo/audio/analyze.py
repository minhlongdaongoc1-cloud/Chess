"""Beat / climax analysis of the finished mix. Writes per-frame envelopes for the picture."""
import sys, json, os
import numpy as np, soundfile as sf
from scipy import signal
from scipy.ndimage import maximum_filter1d, gaussian_filter1d
S, WAV, OUT = sys.argv[1:4]
FPS = 60
x, SR = sf.read(WAV); m = x.mean(1); N = len(m)
H = 128
f, t, Z = signal.stft(m, SR, nperseg=1024, noverlap=1024 - H, boundary=None)
M = np.log1p(60 * np.abs(Z)); t = t
flux = np.maximum(np.diff(M, axis=1, prepend=M[:, :1]), 0).mean(0)
flux = flux / flux.max()
# tempo: autocorrelation of the onset curve inside chorus 1, parabolic peak
sel = flux[(t > 12) & (t < 24)]; sel = sel - sel.mean()
ac = signal.correlate(sel, sel, 'full')[len(sel) - 1:]
dt = H / SR
lo, hi = int(.30 / dt), int(.46 / dt)
k = lo + np.argmax(ac[lo:hi]); d = (ac[k - 1] - ac[k + 1]) / (2 * (ac[k - 1] - 2 * ac[k] + ac[k + 1]))
print(f'measured tempo {60 / ((k + d) * dt):.2f} BPM (written 160.00)')
# onset time error against the kick/snare score
mp = json.load(open(os.path.join(S, 'map.json')))
hits = sorted({round(a, 5) for a, v in mp['kick'] + mp['snare'] if v > .6})
err = []
for h in hits:
    w = (t > h - .045) & (t < h + .045)
    if w.any():
        i = np.where(w)[0][np.argmax(flux[w])]; err.append(t[i] - h)
err = np.array(err) * 1000
print(f'{len(hits)} drum hits: median offset {np.median(err):+.1f} ms, 95% within {np.percentile(np.abs(err - np.median(err)), 95):.1f} ms (1 frame = 16.7 ms)')
# climaxes: jumps of short-term energy
hop = SR // FPS
n = int(np.ceil(N / hop))
e = np.array([np.sqrt((m[i * hop:(i + 1) * hop] ** 2).mean() + 1e-12) for i in range(n)])
st = 20 * np.log10(gaussian_filter1d(e, 18) + 1e-6)
w = 45
jump = np.array([st[min(n - 1, i + w)] - st[max(0, i - w)] for i in range(n)])
pk = [i for i in range(n) if jump[i] == jump[max(0, i - 60):i + 60].max() and jump[i] > 3.5]
print('energy surges at', ', '.join(f'{i / FPS:.2f}s (+{jump[i]:.0f} dB)' for i in pk))
# per-frame control curves from the stems
def curve(name, rel, lohi=None):
    y = np.load(os.path.join(S, name + '.npy')).mean(1)[:N]
    if lohi: y = signal.sosfilt(signal.butter(2, lohi, 'bp', fs=SR, output='sos'), y)
    v = np.array([np.sqrt((y[i * hop:(i + 1) * hop] ** 2).mean()) for i in range(n)])
    o = np.zeros(n); a = 0
    c = np.exp(-1 / (rel * FPS))
    for i in range(n):
        a = max(v[i], a * c); o[i] = a
    return o / (o.max() + 1e-9)
env = {k: [round(float(q), 4) for q in curve(k, r)] for k, r in (('kick', .09), ('snare', .10), ('trong', .22), ('bass', .06), ('tranh', .12), ('lead', .07), ('bau', .10), ('hats', .04), ('piano', .15), ('arp', .05))}
bands = [(60, 120), (120, 240), (240, 480), (480, 960), (960, 1900), (1900, 3800), (3800, 7600), (7600, 15000)]
sp = []
for a, b in bands:
    y = signal.sosfilt(signal.butter(2, (a, b), 'bp', fs=SR, output='sos'), m)
    v = np.array([np.sqrt((y[i * hop:(i + 1) * hop] ** 2).mean()) for i in range(n)])
    v = np.clip((20 * np.log10(v + 1e-6) + 52) / 40, 0, 1); sp.append(v)
env['spec'] = [[round(float(sp[b][i]), 3) for b in range(8)] for i in range(n)]
env['rms'] = [round(float(np.clip((q + 45) / 38, 0, 1)), 4) for q in st]
json.dump({'fps': FPS, 'n': n, 'env': env, 'melody': mp['mel'], 'kick': mp['kick'], 'snare': mp['snare']}, open(OUT, 'w'))
import cv2
mel = np.array([M[(f >= a) & (f < b)].mean(0) for a, b in zip(np.geomspace(30, 16000, 181)[:-1], np.geomspace(30, 16000, 181)[1:]) if ((f >= a) & (f < b)).any()])
im = cv2.resize(mel[::-1] / mel.max(), (1800, 420)); im = cv2.applyColorMap((im ** .7 * 255).astype(np.uint8), cv2.COLORMAP_INFERNO)
for b in range(1, 31):
    cv2.line(im, (int((b - 1) * 60), 0), (int((b - 1) * 60), 8), (255, 255, 255), 1); cv2.putText(im, str(b), (int((b - 1) * 60) + 3, 20), 0, .4, (255, 255, 255), 1)
wv = np.full((160, 1800, 3), 20, np.uint8)
for c in range(1800):
    q = np.abs(m[int(c * N / 1800):int((c + 1) * N / 1800)]).max(); cv2.line(wv, (c, int(80 - 78 * q)), (c, int(80 + 78 * q)), (90, 190, 250), 1)
cv2.imwrite(os.path.join(os.path.dirname(OUT), 'spectro.png'), np.vstack([im, wv]))
