"""Xem thử: python xem.py 0 0.5 1.2 ... [--s 0.4] [--k 4] [--cols 4] [-o file.png] [--m tên_cảnh]"""
import argparse
import importlib
import time

import cv2
import numpy as np

import film
import lac

p = argparse.ArgumentParser()
p.add_argument("t", nargs="+", type=float)
p.add_argument("--s", type=float, default=.4); p.add_argument("--k", type=int, default=4); p.add_argument("--cols", type=int, default=4)
p.add_argument("-o", default="xem.png"); p.add_argument("--m")
a = p.parse_args()
M = importlib.import_module(a.m) if a.m else film
if a.m and not hasattr(M, "samples"):
    M.samples = lambda t: 6
S, fr = lac.Stage(a.s), []
for t in a.t:
    t1 = time.time()
    f = round(t * 60)
    im = S.frame(f, M, a.k or None).copy()
    if len(a.t) > 1:
        cv2.putText(im, f"{f / 60:.3f}", (8, 20), cv2.FONT_HERSHEY_SIMPLEX, .55, (120, 255, 160), 1, cv2.LINE_AA)
    fr.append(im)
    print(f"{f / 60:.2f}:{(time.time() - t1) * 1000:.0f}ms", end=" ")
while len(fr) % a.cols and len(fr) > 1:
    fr.append(np.zeros_like(fr[0]))
n = a.cols if len(fr) > 1 else 1
cv2.imwrite(a.o, np.concatenate([np.concatenate(fr[i:i + n], 1) for i in range(0, len(fr), n)], 0)[..., ::-1])
print()
