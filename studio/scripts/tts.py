"""Kokoro v1.0 TTS (local, ONNX). usage: .venv/bin/python scripts/tts.py "text" out.wav [voice] [speed] [lang]"""
import os
import sys

import soundfile as sf
from kokoro_onnx import Kokoro

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
M = os.path.join(HERE, "models", "kokoro")

text, out = sys.argv[1], sys.argv[2]
voice = sys.argv[3] if len(sys.argv) > 3 else "bm_george"
speed = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0
lang = sys.argv[5] if len(sys.argv) > 5 else ("en-gb" if voice[0] == "b" else "en-us")
k = Kokoro(os.path.join(M, "kokoro-v1.0.onnx"), os.path.join(M, "voices-v1.0.bin"))
samples, sr = k.create(text, voice=voice, speed=speed, lang=lang)
sf.write(out, samples, sr)
print(f"{out}: {len(samples) / sr:.2f}s @ {sr} Hz, voice={voice}")
