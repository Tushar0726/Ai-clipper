"""Emotional narration: each caption line is split into phrases with their own speed and pause after."""
import soundfile as sf, numpy as np, json
from kokoro_onnx import Kokoro
k = Kokoro("../models/kokoro-v1.0.onnx", "../models/voices-v1.0.bin")
SR = 24000
# (caption, [(phrase, speed, pause_after)])
SCRIPT = [
 ("Seven ninety three. Off the cold north coast of England, there lay a small island... Lindisfarne.",
  [("Seven ninety three.", .82, 1.0), ("Off the cold north coast of England...", .9, .45),
   ("there lay a small island.", .9, .7), ("Lindisfarne.", .78, 1.1)]),
 ("Here, the monks lived in peace. They prayed, they wrote... and the world felt very far away.",
  [("Here, the monks lived in peace.", .86, .55), ("They prayed... they wrote...", .84, .4),
   ("and the world felt very, very far away.", .84, 1.0)]),
 ("But one summer morning, out of the grey sea, came ships. Strange ships.",
  [("But one summer morning...", .88, .7), ("out of the grey sea...", .88, .5),
   ("came ships.", .85, .45), ("Strange ships.", .8, 1.0)]),
 ("They were Vikings. And after that day, Europe would never be the same again.",
  [("They were Vikings.", .76, 1.4), ("And after that day...", .86, .5),
   ("Europe would never... be the same again.", .8, 0.0)]),
]
lead = 1.0
out = [np.zeros(int(SR*lead), np.float32)]; t = lead; meta = []; ph_times = []
for cap, phrases in SCRIPT:
    st = t
    for i, (ph, sp, pause) in enumerate(phrases):
        s, _ = k.create(ph, voice="bm_george", speed=sp, lang="en-gb")
        ph_times.append({"text": ph, "start": round(t, 2)})
        s = s.astype(np.float32); out.append(s); t += len(s)/SR
        end = t
        out.append(np.zeros(int(SR*pause), np.float32)); t += pause
    meta.append({"text": cap, "start": round(st, 2), "end": round(end, 2)})
out.append(np.zeros(int(SR*2.0), np.float32)); t += 2.0
sf.write("narration.wav", np.concatenate(out), SR)
json.dump({"total": round(t, 2), "lines": meta, "phrases": ph_times}, open("lines.json", "w"), indent=1)
print(json.dumps(meta, indent=1), "total", round(t, 2))
