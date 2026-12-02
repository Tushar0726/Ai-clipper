"""Cinematic 16 s sample narrated in the user's cloned voice (F5-Hindi).

usage: python3 samples/myvoice_sample.py <tag> <ref_wav> <ref_text>
"""
import os
import subprocess
import sys

import numpy as np
import soundfile as sf

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from engine.audio import SR, mix_and_mux, place, score  # noqa: E402
from engine.clone import clone_say  # noqa: E402

DUR = 16.0
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "out", "samples")
TMP = os.path.join(ROOT, "out", "audio")
LINES = [(0.9, "भारत का इतिहास।"),
         (2.6, "प्राचीन भारत, पाषाण युग से हर्ष तक।"),
         (6.4, "करीब तीन सौ इक्कीस ईसा पूर्व, चंद्रगुप्त मौर्य ने, चाणक्य के साथ मिलकर, मौर्य साम्राज्य की नींव रखी।")]
POLISH = ("highpass=f=70,equalizer=f=120:t=q:w=1:g=2,equalizer=f=330:t=q:w=1.4:g=-2,"
          "equalizer=f=3000:t=q:w=1.5:g=2,deesser=i=0.3,"
          "acompressor=threshold=-22dB:ratio=3:attack=8:release=150:makeup=1.5,aresample=44100")


def load(path):
    a, sr = sf.read(path, dtype="float64", always_2d=True)
    return a[:, 0]


if __name__ == "__main__":
    tag, ref_wav, ref_text = sys.argv[1], sys.argv[2], sys.argv[3]
    os.makedirs(TMP, exist_ok=True)
    track = np.zeros(int(DUR * SR))
    for i, (t0, s) in enumerate(LINES):
        raw = os.path.join(TMP, f"{tag}_{i}_raw.wav")
        pol = os.path.join(TMP, f"{tag}_{i}.wav")
        clone_say(ref_wav, ref_text, s, raw, speed=1.0)
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", raw, "-af", POLISH, "-ac", "1", pol], check=True)
        v = load(pol)
        v = v / (np.max(np.abs(v)) + 1e-9)
        print(f"line {i}: {len(v) / SR:.2f}s", flush=True)
        place(track, v, t0)
    music = score(DUR, hits=[0.6, 5.0], chimes=[2.6, 7.0])
    mix_and_mux(os.path.join(OUT, "sample_cinematic_16s.mp4"), os.path.join(OUT, f"cinematic_myvoice_{tag}.mp4"),
                DUR, track, music)
    print("done", tag)
