"""Exact part boundaries in the voice files: word-level whisper around each spoken heading
("Part NN, <title>, <N> characters"). Writes audio/heads.json {n: [file, heading_start, content_start]}."""
import json, os, re, subprocess, sys
MP = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); FF = f'{MP}/../../studio/bin/ffmpeg'
APPROX = {4: ('up1', 6.2), 5: ('up1', 105.7), 6: ('up1', 184), 7: ('up1', 272.5), 8: ('up2', 30.1), 9: ('up2', 99), 10: ('up2', 190.1),
          11: ('up3', 30.1), 12: ('up3', 89), 13: ('up3', 177), 14: ('up3', 252), 15: ('up3', 350.8), 16: ('up4', 10.4), 17: ('up4', 83.2),
          18: ('up4', 140.2), 19: ('up5', 7.1), 20: ('up5', 96.9), 21: ('up5', 190.9), 22: ('up5', 273.7), 23: ('up5', 372), 24: ('up5', 456),
          25: ('up6', 7), 26: ('up6', 95), 27: ('up7', 10.5), 28: ('up7', 97.9)}
PAAT = re.compile(r'^(पा[टतड़डर]|पार्ट|बाट|पाट)')
CHARS = re.compile(r'(क[ैाे]?र[ेै]?क्?[टतत्])|(कैरक)|(करेक)|(कारेक)|(केरेक)|character')
from faster_whisper import WhisperModel
m = WhisperModel('small', device='cpu', compute_type='int8', cpu_threads=4)
out = json.load(open(f'{MP}/audio/heads.json')) if os.path.exists(f'{MP}/audio/heads.json') else {}
tmp = f'{MP}/audio/_win.wav'
for n, (f, t) in APPROX.items():
    if str(n) in out: continue
    a = max(0.0, t - 28); b = t + 12
    subprocess.run([FF, '-y', '-loglevel', 'error', '-ss', str(a), '-to', str(b), '-i', f'{MP}/audio/{f}.mp3', tmp], check=True)
    segs, _ = m.transcribe(tmp, language='hi', vad_filter=False, word_timestamps=True)
    ws = [(w.word.strip(), a + w.start, a + w.end) for s in segs for w in s.words]
    ps = [i for i, w in enumerate(ws) if PAAT.match(w[0])]
    best = None
    for i in ps:
        ch = [j for j in range(i + 1, min(len(ws), i + 25)) if CHARS.search(ws[j][0]) and ws[j][1] - ws[i][1] < 14]
        if ch: best = (i, ch[0]); break
    if best is None and ps:
        i = min(ps, key=lambda i: abs(ws[i][1] - (t - 4))); j = i
        while j + 1 < len(ws) and ws[j + 1][1] - ws[j][2] < 0.45 and ws[j + 1][1] - ws[i][1] < 7: j += 1
        best = (i, j)
    if best:
        i, j = best; out[str(n)] = [f + '.mp3', round(ws[i][1] - 0.12, 2), round(ws[j][2] + 0.12, 2)]
        print(n, out[str(n)], ' '.join(w[0] for w in ws[i:j + 4]), flush=True)
    else:
        print(n, 'NO HEADING FOUND', ' '.join(w[0] for w in ws), flush=True)
    json.dump(out, open(f'{MP}/audio/heads.json', 'w'), ensure_ascii=False, indent=0)
os.remove(tmp)
