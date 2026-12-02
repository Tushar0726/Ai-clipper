"""Lay ElevenLabs narration (cut per scene) + generated score onto a rendered part.

usage: python3 tools/add_voice.py part1
"""
import os
import subprocess
import sys
import wave

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from engine.audio import SR, mix_and_mux, place, score  # noqa: E402

VO = os.path.join(ROOT, "assets", "voiceover")

# (scene number, source file, start s, end s) — spoken "Scene N, title" headers are excluded.
CUTS = {
    "part1": [
        (1, "el_01.mp3", 1.68, 19.30), (2, "el_01.mp3", 22.22, 42.30), (3, "el_01.mp3", 45.12, 68.90),
        (4, "el_01.mp3", 71.40, 89.30), (5, "el_01.mp3", 91.70, 109.42), (6, "el_01.mp3", 111.90, 129.10),
        (7, "el_01.mp3", 131.42, 152.10), (8, "el_01.mp3", 153.32, 169.78), (9, "el_01.mp3", 172.66, 194.36),
        (10, "el_01.mp3", 196.48, 214.67),
    ],
}
LEAD = {1: 1.5}  # seconds into the scene before narration starts (default 1.0)


TEMPO = 0.9  # narration speed (must match script TEMPO)


def load(path, start, end, tempo=TEMPO):
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", str(start), "-to", str(end), "-i", path,
                          "-af", f"afade=t=in:d=0.04,areverse,afade=t=in:d=0.08,areverse,atempo={tempo}",
                          "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float64) / 32768


if __name__ == "__main__":
    part = sys.argv[1]
    sys.path.insert(0, os.path.join(ROOT, "script"))
    import importlib
    m = importlib.import_module(f"script.{part}")
    durs = [m.SCENES[i]()[0] for i in range(len(m.SCENES))]
    starts = np.concatenate([[0], np.cumsum(durs)[:-1]])
    total = float(sum(durs))
    voice = np.zeros(int(total * SR) + SR)
    for sc, f, a, b in CUTS[part]:
        v = load(os.path.join(VO, f), a, b)
        v = v / (np.max(np.abs(v)) + 1e-9) * 0.9
        at = starts[sc - 1] + LEAD.get(sc, 1.0)
        assert at + len(v) / SR <= starts[sc - 1] + durs[sc - 1] - 0.4, f"scene {sc} narration too long"
        place(voice, v, at)
        print(f"scene {sc}: {len(v) / SR:.1f}s at {at:.1f}s")
    music = score(total, hits=[0.6] + [float(s) + 0.3 for s in starts[1:]], chimes=[], seed=1)
    voice = voice[: len(music)]
    out = os.path.join(ROOT, "out", f"{part}_voice.mp4")
    mix_and_mux(os.path.join(ROOT, "out", f"{part}.mp4"), out, total, voice, music, music_db=-19, voice_db=-1)
    print(out)
