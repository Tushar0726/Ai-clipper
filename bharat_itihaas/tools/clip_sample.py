"""Render a short voiced sample: one scene, [t0, t1], with its narration + score.

usage: python3 tools/clip_sample.py part1 2 0 15
"""
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))
from engine.audio import SR, mix_and_mux, place, score  # noqa: E402
from engine.core import FPS, VideoWriter  # noqa: E402
from add_voice import CUTS, LEAD, VO, load  # noqa: E402
import importlib  # noqa: E402

part, sc, t0, t1 = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4])
m = importlib.import_module(f"script.{part}")
ys = m.years()
scene = m.build(sc - 1, ([ys[0]] + ys[:-1])[sc - 1])
out_v = os.path.join(ROOT, "out", f"clip_{part}_s{sc:02d}.mp4")
vw = VideoWriter(out_v)
n = int(round((t1 - t0) * FPS))
for f in range(n):
    t = t0 + f / FPS
    surf = scene.frame(t)
    # soft fade at clip edges
    import cairo
    ctx = cairo.Context(surf)
    a = 1 - min(1, (t - t0) / 0.4, (t1 - t) / 0.4)
    if a > 0:
        ctx.set_source_rgba(0, 0, 0, a); ctx.paint()
    vw.write(surf)
vw.close()
dur = t1 - t0
voice = np.zeros(int(dur * SR) + SR)
for s_, f, a, b, *_ in CUTS[part]:
    if s_ == sc:
        v = load(os.path.join(VO, f), a, b)
        v = v / (np.max(np.abs(v)) + 1e-9) * 0.9
        at = LEAD.get(sc, 1.0) - t0
        if at < 0:
            v = v[int(-at * SR):]
            at = 0
        place(voice, v, at)
music = score(dur, hits=[0.3], seed=1)
out = os.path.join(ROOT, "out", f"sample15_{part}_s{sc:02d}.mp4")
mix_and_mux(out_v, out, dur, voice[: len(music)], music, music_db=-19, voice_db=-1)
print(out)
