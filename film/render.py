"""Render cả phim: python render.py [--scale 1] [--jobs 4] [--only 13.0-16.2,19.4-20] --work THƯ_MỤC --audio score.wav -o phim.mp4

Phim chia thành khúc 30 khung, mỗi khúc là một tệp không mất dữ liệu (FFV1). Sửa cảnh nào thì
chỉ render lại khúc đó (--only), rồi nén một lần duy nhất cho toàn phim.
"""
import argparse
import multiprocessing as mp
import os
import subprocess
import sys
import time

for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMBA_NUM_THREADS"):
    os.environ.setdefault(k, "1")                       # mỗi tiến trình một luồng, song song ở mức khúc

N = 30


def chunk(work, i):
    return os.path.join(work, f"k{i:03d}.mkv")


def worker(q, done, scale, work):
    import engine
    import film
    from grid import DUR, FPS
    R, total = engine.Renderer(scale), round(DUR * FPS)
    while (i := q.get()) is not None:
        t0, tmp, p = time.time(), chunk(work, i) + ".part.mkv", None
        for f in range(i * N, min((i + 1) * N, total)):
            t = f / FPS
            im = R.frame(f, film.draw, film.look(t), film.samples(t))
            if p is None:
                h, w = im.shape[:2]
                p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(FPS),
                                      "-i", "-", "-c:v", "ffv1", "-level", "3", "-g", "1", "-threads", "1", tmp], stdin=subprocess.PIPE)
            p.stdin.write(im.tobytes())
        p.stdin.close()
        if p.wait():
            raise SystemExit(f"ffmpeg hỏng ở khúc {i}")
        os.replace(tmp, chunk(work, i))
        done.put((i, time.time() - t0))


def encode(work, n, audio, out, crf, extra, mbps=0, x264="chroma-qp-offset=-8:no-dct-decimate=1"):
    lst, log = os.path.join(work, "list.txt"), os.path.join(work, "x264")
    with open(lst, "w") as f:
        f.writelines(f"file '{chunk(work, i)}'\n" for i in range(n))
    vf = "scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p"

    def nen(rate, aud, dst):
        subprocess.check_call(
            ["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst] + (["-i", audio] if aud else [])
            + ["-vf", extra + vf, "-c:v", "libx264", "-profile:v", "high", "-preset", "slow"] + rate + ["-g", "60", "-bf", "3", "-refs", "4",
               "-aq-mode", "3", "-aq-strength", ".9", "-psy-rd", "1.0:0.15",
               "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv"]
            # hạ 0,4 dB vì nén AAC làm đỉnh nhô lên; giữ đỉnh thật dưới -1 dBTP
            + (["-af", "volume=-0.4dB", "-c:a", "aac", "-b:a", "320k", "-ar", "48000"] if aud else []) + dst)
    ra = ["-movflags", "+faststart", out]
    if not mbps:
        return nen(["-crf", str(crf)], audio, ra)
    # hai lượt: biết trước chỗ nào cần nhiều bit. Nén màu nhẹ tay hơn, nếu không các đốm vàng nhỏ sẽ bạc thành trắng
    rate = ["-b:v", f"{mbps}M", "-maxrate", f"{3 * mbps}M", "-bufsize", f"{3 * mbps}M", "-x264-params", x264, "-passlogfile", log]
    nen(rate + ["-pass", "1"], None, ["-an", "-f", "null", os.devnull])
    nen(rate + ["-pass", "2"], audio, ra)


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--scale", type=float, default=1)
    a.add_argument("--jobs", type=int, default=4)
    a.add_argument("--only", default="", help="khoảng giây cần render lại, ví dụ 13.0-16.2,19.4-20")
    a.add_argument("--work", required=True)
    a.add_argument("--audio")
    a.add_argument("--crf", type=float, default=17)
    a.add_argument("--mbps", type=float, default=0, help="nén hai lượt theo tốc độ bit này, thay cho --crf")
    a.add_argument("--x264", default="chroma-qp-offset=-8:no-dct-decimate=1", help="tham số x264 khi nén hai lượt")
    a.add_argument("--vf", default="", help="bộ lọc thêm trước khi nén, kết thúc bằng dấu phẩy")
    a.add_argument("-o", "--out")
    a = a.parse_args()
    from grid import DUR, FPS
    os.makedirs(a.work, exist_ok=True)
    n = -(-round(DUR * FPS) // N)
    if a.only:
        todo = {i for r in a.only.split(",") for x, y in [map(float, r.split("-"))]
                for i in range(n) if i * N / FPS < y - 1e-6 and (i + 1) * N / FPS > x + 1e-6}
    else:
        todo = {i for i in range(n) if not os.path.exists(chunk(a.work, i))}
    if todo:
        ctx = mp.get_context("spawn")
        q, done = ctx.Queue(), ctx.Queue()
        for i in sorted(todo):
            q.put(i)
        ps = [ctx.Process(target=worker, args=(q, done, a.scale, a.work), daemon=True) for _ in range(min(a.jobs, len(todo)))]
        for p in ps:
            q.put(None)
            p.start()
        t0, k = time.time(), 0
        while k < len(todo):
            try:
                i, s = done.get(timeout=5)
            except Exception:
                if any(p.exitcode not in (None, 0) for p in ps):
                    sys.exit("một tiến trình render bị lỗi")
                continue
            k += 1
            print(f"{k}/{len(todo)} khúc {i} ({i * N / FPS:.1f}s) {s:.0f}s · đã chạy {time.time() - t0:.0f}s", flush=True)
        for p in ps:
            p.join()
    if a.out:
        encode(a.work, n, a.audio, a.out, a.crf, a.vf, a.mbps, a.x264)
        print("xong", a.out, f"{os.path.getsize(a.out) / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
