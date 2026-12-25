"""Render phim "Gõ". Cùng cách chia khúc và nén như ../render.py, chỉ thay bộ dựng hình.

    python render.py --work THƯ_MỤC --audio go.wav -o go.mp4 [--scale 1] [--jobs 4] [--only 10.5-12.5]
"""
import importlib.util
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location("render_chung", os.path.join(HERE, "..", "render.py"))      # cũng đặt mỗi tiến trình một luồng
chung_ = importlib.util.module_from_spec(_s)
_s.loader.exec_module(chung_)


def worker(q, done, scale, work):
    import film
    import lac
    from grid import FPS, N
    S, n = lac.Stage(scale), chung_.N
    while (i := q.get()) is not None:
        t0, tmp, p = time.time(), chung_.chunk(work, i) + ".part.mkv", None
        for f in range(i * n, min((i + 1) * n, N)):
            im = S.frame(f, film, film.samples(f / FPS))
            if p is None:
                h, w = im.shape[:2]
                p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(FPS),
                                      "-i", "-", "-c:v", "ffv1", "-level", "3", "-g", "1", "-threads", "1", tmp], stdin=subprocess.PIPE)
            p.stdin.write(im.tobytes())
        p.stdin.close()
        if p.wait():
            raise SystemExit(f"ffmpeg hỏng ở khúc {i}")
        os.replace(tmp, chung_.chunk(work, i))
        done.put((i, time.time() - t0))


if __name__ == "__main__":
    import lac
    lac.textures()                                                    # vân sơn chỉ tạo một lần, trước khi chia việc
    chung_.worker = worker
    chung_.main()
