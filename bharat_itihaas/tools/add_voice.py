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
    "part2": [
        (1, "el_03.mp3", 159.70, 170.85), (2, "el_03.mp3", 173.16, 189.00), (3, "el_03.mp3", 191.42, 206.20),
        (4, "el_03.mp3", 208.80, 223.10), (5, "el_03.mp3", 225.56, 238.40),
        (6, "el_04.mp3", 2.20, 19.75), (7, "el_04.mp3", 22.40, 35.15), (8, "el_04.mp3", 37.75, 53.90),
        (9, "el_04.mp3", 55.95, 74.75), (10, "el_04.mp3", 77.40, 96.15), (11, "el_04.mp3", 98.45, 119.40),
        (12, "el_04.mp3", 121.10, 136.70),
        (13, "el_fix.mp3", 7.35, 9.50), (13, "el_04.mp3", 139.95, 148.50, 0.35),     # Haldighati 1576 (fixed)
        (14, "el_04.mp3", 150.75, 164.90), (15, "el_04.mp3", 166.05, 184.27),
        (16, "el_05.mp3", 2.85, 18.35), (17, "el_05.mp3", 21.15, 40.85),
    ],
    "part3": [
        (1, "el_05.mp3", 49.70, 54.40),
        (2, "el_fix.mp3", 14.40, 17.59), (2, "el_05.mp3", 60.50, 68.70, 0.35),          # Vasco 1498 (fixed)
        (3, "el_05.mp3", 71.25, 83.95), (4, "el_05.mp3", 86.65, 100.35), (5, "el_05.mp3", 102.85, 111.95),
        (6, "el_05.mp3", 115.25, 134.45), (7, "el_05.mp3", 137.38, 155.40), (8, "el_05.mp3", 157.30, 168.36),
        (9, "el_06.mp3", 1.90, 9.45), (10, "el_06.mp3", 13.00, 32.75), (11, "el_06.mp3", 35.38, 49.25),
        (12, "el_06.mp3", 51.90, 65.25), (13, "el_06.mp3", 67.15, 85.60),
        (14, "el_fix.mp3", 18.55, 22.00), (14, "el_06.mp3", 91.97, 100.55, 0.35),       # Purna Swaraj 1929 (fixed)
        (15, "el_06.mp3", 103.22, 115.05), (16, "el_06.mp3", 117.25, 125.85), (17, "el_06.mp3", 128.55, 143.55),
        (18, "el_06.mp3", 146.20, 161.75), (19, "el_06.mp3", 164.12, 176.65), (20, "el_06.mp3", 180.20, 186.12),
    ],
    "part4": [
        (1, "el_07.mp3", 2.40, 8.07), (2, "el_07.mp3", 9.43, 20.73), (3, "el_07.mp3", 21.77, 39.23),
        (4, "el_07.mp3", 39.96, 56.89), (5, "el_07.mp3", 57.50, 72.63), (6, "el_07.mp3", 73.25, 87.42),
        (7, "el_07.mp3", 88.08, 100.99), (8, "el_08.mp3", 0.00, 11.61), (9, "el_08.mp3", 12.72, 28.37),
        (10, "el_09.mp3", 0.00, 22.57), (11, "el_09.mp3", 24.00, 41.39), (12, "el_09.mp3", 42.81, 55.95),
        (13, "el_10.mp3", 0.00, 20.02), (14, "el_10.mp3", 21.82, 37.57), (15, "el_10.mp3", 38.48, 65.54),
        (16, "el_10.mp3", 66.43, 74.27), (17, "el_10.mp3", 75.04, 85.95), (18, "el_10.mp3", 85.98, 104.52),
    ],
}
LEAD = {1: 1.5}
DEFAULT_LEAD = 1.1
LEAD_BY_PART = {"hook": {1: 0.5},
                "part1": {1: 1.5, **{k: 1.0 for k in range(2, 18)}},
                "part2": {k: 1.0 for k in range(1, 6)},
                "part4": {18: 1.0}}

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
              ((13, 15), "Heroic_Age", 40), ((16, 16), "Dhaka", 100), ((17, 18), "Heroic_Age", 0)],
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


def tighten(v, max_gap=0.95, keep=0.8, thr_db=-40.0):
    """Shorten internal silences longer than max_gap seconds down to `keep` seconds."""
    win = int(0.02 * SR)
    n = len(v) // win
    if n == 0:
        return v
    rms = np.sqrt(np.mean(v[: n * win].reshape(n, win) ** 2, axis=1) + 1e-12)
    quiet = 20 * np.log10(rms) < thr_db
    out, i = [], 0
    while i < n:
        j = i
        while j < n and quiet[j] == quiet[i]:
            j += 1
        seg = v[i * win: j * win]
        if quiet[i] and (j - i) * 0.02 > max_gap and i > 0 and j < n:
            k = int(keep * SR)
            seg = np.concatenate([seg[: k // 2], seg[-(k - k // 2):]])
        out.append(seg)
        i = j
    out.append(v[n * win:])
    return np.concatenate(out)


def scene_voice(part, sc):
    """Concatenate this scene's narration cuts (with gaps), tightened. Returns float array or None."""
    parts = []
    for cut in CUTS.get(part, []):
        if cut[0] != sc:
            continue
        v = load(os.path.join(VO, cut[1]), cut[2], cut[3])
        v = v / (np.max(np.abs(v)) + 1e-9) * 0.9
        if parts and len(cut) > 4:
            parts.append(np.zeros(int(cut[4] * SR)))
        parts.append(v)
    if not parts:
        return None
    return tighten(np.concatenate(parts))


TAIL = 2.1        # seconds of breathing room after narration
MIN_DUR = 9.0
TITLE_MIN = 12.0


def plan(part):
    """Write out/durations_<part>.json: tightened scene durations based on narration length."""
    import importlib
    import json
    m = importlib.import_module(f"script.{part}")
    res = {}
    for i in range(len(m.SCENES)):
        sc = i + 1
        orig = m.SCENES[i]()[0]
        v = scene_voice(part, sc)
        if v is None:
            res[sc] = orig
            continue
        lead = LEAD_BY_PART.get(part, LEAD).get(sc, DEFAULT_LEAD)
        res[sc] = round(max(TITLE_MIN if sc == 1 else MIN_DUR, lead + len(v) / SR + TAIL), 2)
    json.dump(res, open(os.path.join(ROOT, "out", f"durations_{part}.json"), "w"), indent=1)
    return res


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
    if "--plan" in sys.argv:
        print(plan(part))
        sys.exit(0)
    durs = [m.scene_dur(i) for i in range(len(m.SCENES))]
    starts = np.concatenate([[0], np.cumsum(durs)[:-1]])
    total = float(sum(durs))
    voice = np.zeros(int(total * SR) + SR)
    for i in range(len(m.SCENES)):
        sc = i + 1
        v = scene_voice(part, sc)
        if v is None:
            continue
        at = starts[i] + LEAD_BY_PART.get(part, LEAD).get(sc, DEFAULT_LEAD)
        assert at + len(v) / SR <= starts[i] + durs[i] - 0.3, f"scene {sc} narration too long"
        place(voice, v, at)
        print(f"scene {sc}: {len(v) / SR:.1f}s at {at:.1f}s (scene {durs[i]:.1f}s)")
    music = music_bed(part, starts, durs, total)
    voice = voice[: len(music)]
    out = os.path.join(ROOT, "out", f"{part}_voice.mp4")
    mix_and_mux(os.path.join(ROOT, "out", f"{part}.mp4"), out, total, voice, music, music_db=-16, voice_db=-1, duck_depth=0.82,
                lufs=-16 if CUTS.get(part) else -27)
    print(out)
