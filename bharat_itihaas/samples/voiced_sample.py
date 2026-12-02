"""Cinematic sample with background score + Hindi narration, one file per voice."""
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from engine.audio import SR, mix_and_mux, place, score, tts  # noqa: E402
import numpy as np  # noqa: E402

DUR = 16.0
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "out", "samples")
LINES = [(0.9, "भारत का इतिहास।"),
         (2.7, "प्राचीन भारत — पाषाण युग से हर्ष तक।"),
         (6.5, "लगभग तीन सौ इक्कीस ईसा पूर्व, चंद्रगुप्त मौर्य ने, चाणक्य के साथ मिलकर, मौर्य साम्राज्य की नींव रखी।")]

video = os.path.join(OUT, "sample_cinematic_16s.mp4")
if not os.path.exists(video):
    env = dict(os.environ, SAMPLE_DUR=str(DUR))
    subprocess.run([sys.executable, os.path.join(ROOT, "samples", "style_samples.py"), "cinematic"], env=env, check=True)
    os.replace(os.path.join(OUT, "sample_cinematic.mp4"), video)

music = score(DUR, hits=[0.6, 5.0], chimes=[2.6, 7.0])
for v in sys.argv[1:] or ["pratham", "rohan", "priyamvada"]:
    track = np.zeros(int(DUR * SR))
    for t0, s in LINES:
        place(track, tts(s, v, length_scale=1.02), t0)
    end = max(t0 + 0 for t0, _ in LINES)
    mix_and_mux(video, os.path.join(OUT, f"cinematic_voice_{v}.mp4"), DUR, track, music)
    print("done", v, flush=True)
