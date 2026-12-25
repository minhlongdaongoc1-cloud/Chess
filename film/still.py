"""Xem thử: python still.py scene_a 0 0.2 0.25 ... [--s 0.5] [--k 8] [--cols 4] [-o file.png]"""
import argparse, importlib, sys, time
import cv2
import numpy as np
import engine as E

p = argparse.ArgumentParser()
p.add_argument("scene"); p.add_argument("t", nargs="+", type=float)
p.add_argument("--s", type=float, default=.5); p.add_argument("--k", type=int, default=6)
p.add_argument("--cols", type=int, default=3); p.add_argument("-o", default="still.png")
a = p.parse_args()
t0 = time.time(); M = importlib.import_module(a.scene); print(f"nạp {time.time()-t0:.2f}s")
R = E.Renderer(a.s); fr = []
for t in a.t:
    f = round(t * 60); t1 = time.time()
    im = R.frame(f, M.draw, M.look(f / 60), a.k or M.samples(f / 60)).copy()
    dt = time.time() - t1
    if len(a.t) > 1: cv2.putText(im, f"{f/60:.3f}", (8, 22), cv2.FONT_HERSHEY_SIMPLEX, .6, (217, 60, 40), 2)
    fr.append(im); print(f"{f/60:.3f}s {dt*1000:.0f}ms", end="  ")
while len(fr) % a.cols and len(fr) > 1: fr.append(np.zeros_like(fr[0]))
n = a.cols if len(fr) > 1 else 1
g = np.concatenate([np.concatenate(fr[i:i + n], 1) for i in range(0, len(fr), n)], 0)
cv2.imwrite(a.o, g[..., ::-1]); print("\n", a.o, g.shape)
