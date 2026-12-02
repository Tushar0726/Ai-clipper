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
    "hook": [(1, "el_02.mp3", 1.30, 20.69)],
    "part1": [
        (1, "el_01.mp3", 1.68, 15.05), (1, "el_01.mp3", 15.90, 19.30, 0.35), (2, "el_01.mp3", 22.22, 42.30), (3, "el_01.mp3", 45.12, 68.90),
        (4, "el_01.mp3", 71.40, 89.30), (5, "el_01.mp3", 91.70, 109.42), (6, "el_01.mp3", 111.90, 129.10),
        (7, "el_01.mp3", 131.42, 152.10), (8, "el_01.mp3", 153.32, 169.78), (9, "el_01.mp3", 172.66, 194.36),
        (10, "el_01.mp3", 196.48, 214.67),
        (11, "el_03.mp3", 9.05, 28.30), (12, "el_03.mp3", 30.68, 51.38), (13, "el_03.mp3", 53.70, 69.00),
        (14, "el_03.mp3", 71.36, 93.65), (15, "el_03.mp3", 96.00, 104.65), (16, "el_03.mp3", 107.38, 123.90),
        (17, "el_03.mp3", 126.06, 151.30),
    ],
    # Adhyay 2 (partial): scene 4 start to be refined when its visuals are built
    "part3": [],
    "part4": [],
    "part2": [
        (1, "el_03.mp3", 159.70, 170.85), (2, "el_03.mp3", 173.16, 189.00), (3, "el_03.mp3", 191.42, 206.20),
        (4, "el_03.mp3", 208.80, 223.10), (5, "el_03.mp3", 225.56, 238.40),
    ],
}
LEAD = {1: 1.5}
LEAD_BY_PART = {"hook": {1: 0.5}}

MUSIC_DIR = os.path.join(ROOT, "assets", "music")
# scene ranges (1-based, inclusive) -> (track, start offset in track)
MUSIC = {
    "hook": [((1, 1), "Curse_of_the_Scarab", 20)],
    "part3": [((1, 1), "Heroic_Age", 0), ((2, 3), "Curse_of_the_Scarab", 60), ((4, 5), "Lightless_Dawn", 0),
              ((6, 6), "Teller_of_the_Tales", 0), ((7, 7), "Five_Armies", 0), ((8, 10), "Volatile_Reaction", 30),
              ((11, 11), "Lightless_Dawn", 120), ((12, 15), "Heroic_Age", 20), ((16, 18), "Five_Armies", 60),
              ((19, 19), "Lightless_Dawn", 200), ((20, 20), "Heroic_Age", 0)],
    "part4": [((1, 2), "Heroic_Age", 0), ((3, 5), "Teller_of_the_Tales", 0), ((6, 6), "Five_Armies", 0),
              ((7, 7), "Dhaka", 0), ((8, 9), "Volatile_Reaction", 0), ((10, 12), "Lightless_Dawn", 60),
              ((13, 15), "Heroic_Age", 40), ((16, 16), "Dhaka", 100), ((17, 17), "Heroic_Age", 0)],
    "part2": [((1, 1), "Heroic_Age", 0), ((2, 2), "Dhaka", 60), ((3, 3), "Teller_of_the_Tales", 0),
              ((4, 6), "Five_Armies", 0), ((7, 8), "Volatile_Reaction", 0), ((9, 9), "Dhaka", 0),
              ((10, 10), "Meditation_Impromptu_02", 0), ((11, 13), "Heroic_Age", 0), ((14, 14), "Teller_of_the_Tales", 60),
              ((15, 16), "Five_Armies", 40), ((17, 17), "Lightless_Dawn", 0)],
    "part1": [((1, 1), "Heroic_Age", 0), ((2, 4), "Dhaka", 0), ((5, 6), "Curse_of_the_Scarab", 20),
              ((7, 9), "Meditation_Impromptu_02", 0), ((10, 11), "Heroic_Age", 0), ((12, 12), "Lightless_Dawn", 0),
              ((13, 16), "Teller_of_the_Tales", 0), ((17, 17), "Heroic_Age", 30)],
}
XFADE = 2.0


def load_track(name, off, dur):
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-stream_loop", "-1", "-ss", str(off), "-i",
                          os.path.join(MUSIC_DIR, name + ".mp3"), "-t", str(dur), "-ac", "1", "-ar", str(SR),
                          "-f", "s16le", "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.int16).astype(np.float64) / 32768
    # loudness-match tracks (RMS)
    return x / (np.sqrt(np.mean(x ** 2)) + 1e-9) * 0.12


def music_bed(part, starts, durs, total):
    bed = np.zeros(int(total * SR) + SR)
    for (a, b), name, off in MUSIC[part]:
        t0 = float(starts[a - 1])
        t1 = float(starts[b - 1] + durs[b - 1])
        s0 = max(0.0, t0 - XFADE / 2)
        s1 = min(total, t1 + XFADE / 2)
        x = load_track(name, off, s1 - s0)
        n = len(x)
        env = np.ones(n)
        k = int(XFADE * SR)
        if s0 > 0:
            env[:k] = np.linspace(0, 1, k)
        else:
            env[: int(1.0 * SR)] = np.linspace(0, 1, int(1.0 * SR))
        if s1 < total:
            env[-k:] = np.linspace(1, 0, k)
        else:
            env[-int(2.5 * SR):] = np.linspace(1, 0, int(2.5 * SR))
        place(bed, x * env, s0)
    bed = bed[: int(total * SR)]
    return bed / (np.max(np.abs(bed)) + 1e-9)  # seconds into the scene before narration starts (default 1.0)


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
    cursor = {}
    for cut in CUTS[part]:
        sc, f, a, b = cut[:4]
        gap = cut[4] if len(cut) > 4 else None
        v = load(os.path.join(VO, f), a, b)
        v = v / (np.max(np.abs(v)) + 1e-9) * 0.9
        at = cursor[sc] + gap if (gap is not None and sc in cursor) else starts[sc - 1] + LEAD_BY_PART.get(part, LEAD).get(sc, 1.0)
        assert at + len(v) / SR <= starts[sc - 1] + durs[sc - 1] - 0.4, f"scene {sc} narration too long"
        place(voice, v, at)
        cursor[sc] = at + len(v) / SR
        print(f"scene {sc}: {len(v) / SR:.1f}s at {at:.1f}s")
    music = music_bed(part, starts, durs, total)
    voice = voice[: len(music)]
    out = os.path.join(ROOT, "out", f"{part}_voice.mp4")
    mix_and_mux(os.path.join(ROOT, "out", f"{part}.mp4"), out, total, voice, music, music_db=-16, voice_db=-1, duck_depth=0.82,
                lufs=-16 if CUTS[part] else -27)
    print(out)
