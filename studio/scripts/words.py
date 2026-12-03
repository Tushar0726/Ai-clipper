"""Word-level timestamps with Whisper (faster-whisper, local). usage: .venv/bin/python scripts/words.py audio.wav [model] > words.json"""
import json
import sys

from faster_whisper import WhisperModel

audio = sys.argv[1]
model = sys.argv[2] if len(sys.argv) > 2 else "small"
m = WhisperModel(model, device="cpu", compute_type="int8", download_root="models/whisper")
segs, info = m.transcribe(audio, word_timestamps=True)
words = [{"text": w.word.strip(), "start": round(w.start, 3), "end": round(w.end, 3)} for s in segs for w in s.words]
json.dump({"language": info.language, "words": words}, sys.stdout, ensure_ascii=False, indent=1)
