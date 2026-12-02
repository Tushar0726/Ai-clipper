"""Render a part: one MP4 per scene (frames piped to ffmpeg), then concat with -c copy.

usage:
  python3 render.py part1                 # render all scenes + concat
  python3 render.py part1 --scenes 3,4    # only these scenes (1-based)
  python3 render.py part1 --stills 4:20,12:10   # save full-size PNG stills (scene:time)
"""
import importlib
import os
import subprocess
import sys
import time
from multiprocessing import Pool

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
from engine.core import FPS, VideoWriter  # noqa: E402


def mod(part):
    return importlib.import_module(f"script.{part}")


def prev_years(m):
    ys = m.years()
    return [getattr(m, "PREV_PART_LAST_YEAR", ys[0])] + ys[:-1]


def render_scene(args):
    part, i = args
    m = mod(part)
    sc = m.build(i, prev_years(m)[i])
    out = os.path.join(ROOT, "out", part, f"s{i + 1:02d}.mp4")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    t0 = time.time()
    vw = VideoWriter(out)
    n = int(round(sc.dur * FPS))
    for f in range(n):
        vw.write(sc.frame(f / FPS))
    vw.close()
    return i, time.time() - t0


def concat(part, n):
    d = os.path.join(ROOT, "out", part)
    lst = os.path.join(d, "list.txt")
    with open(lst, "w") as f:
        for i in range(n):
            f.write(f"file 's{i + 1:02d}.mp4'\n")
    out = os.path.join(ROOT, "out", f"{part}.mp4")
    tmp = out[:-4] + ".tmp.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy",
                    "-movflags", "+faststart", tmp], check=True)
    os.replace(tmp, out)
    return out


if __name__ == "__main__":
    part = sys.argv[1]
    m = mod(part)
    n = len(m.SCENES)
    if "--stills" in sys.argv:
        spec = sys.argv[sys.argv.index("--stills") + 1]
        py = prev_years(m)
        os.makedirs(os.path.join(ROOT, "out", "stills"), exist_ok=True)
        for item in spec.split(","):
            s, t = item.split(":")
            i = int(s) - 1
            sc = m.build(i, py[i])
            p = os.path.join(ROOT, "out", "stills", f"{part}_s{i + 1:02d}_{float(t):.1f}.png")
            sc.frame(float(t)).write_to_png(p)
            print(p)
        sys.exit(0)
    idx = list(range(n))
    if "--scenes" in sys.argv:
        idx = [int(x) - 1 for x in sys.argv[sys.argv.index("--scenes") + 1].split(",")]
    # resume: skip scenes already rendered (pass --force to re-render)
    if "--force" not in sys.argv and "--scenes" not in sys.argv:
        idx = [i for i in idx if not os.path.exists(os.path.join(ROOT, "out", part, f"s{i + 1:02d}.mp4"))]
        print("to render:", [i + 1 for i in idx], flush=True)
    # longest first for better load balance
    durs = {i: m.SCENES[i]()[0] for i in idx}
    idx.sort(key=lambda i: -durs[i])
    with Pool(int(os.environ.get("JOBS", "4"))) as pool:
        for i, secs in pool.imap_unordered(render_scene, [(part, i) for i in idx]):
            print(f"scene {i + 1} done in {secs:.0f}s", flush=True)
    if "--scenes" not in sys.argv:
        print(concat(part, n))
