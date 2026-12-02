"""Remix a rendered clip with narration + a music file. usage: music_sample.py <clip.mp4> <scene> <music.mp3> <offset> <out>"""
import os
import subprocess
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))
from engine.audio import SR, mix_and_mux, place  # noqa: E402
from add_voice import CUTS, LEAD, VO, load  # noqa: E402

clip, sc, mfile, off, out = sys.argv[1], int(sys.argv[2]), sys.argv[3], float(sys.argv[4]), sys.argv[5]
dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", clip],
                           capture_output=True, text=True).stdout)
voice = np.zeros(int(dur * SR))
for s_, f, a, b, *_ in CUTS["part1"]:
    if s_ == sc:
        v = load(os.path.join(VO, f), a, b)
        place(voice, v / (np.max(np.abs(v)) + 1e-9) * 0.9, LEAD.get(sc, 1.0))
raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", str(off), "-t", str(dur), "-i", mfile, "-ac", "1", "-ar", str(SR),
                      "-af", f"afade=t=in:d=1.0,afade=t=out:st={dur - 1.5}:d=1.5", "-f", "s16le", "-"],
                     capture_output=True, check=True).stdout
music = np.frombuffer(raw, np.int16).astype(np.float64) / 32768
music = np.pad(music, (0, max(0, len(voice) - len(music))))[: len(voice)]
music /= np.max(np.abs(music)) + 1e-9
mix_and_mux(clip, out, dur, voice, music, music_db=-13, voice_db=-1)
print(out)
