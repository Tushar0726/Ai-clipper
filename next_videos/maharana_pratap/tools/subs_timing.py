"""Script-line timings on the final film timeline -> final/release/subs_lines.json  [{n, i, s, e, hi}]"""
import json, os, subprocess, sys
import numpy as np
MP = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, f'{MP}/final')
import ch1, chapters as C
TRIM = 8.6
def dur(p): return float(subprocess.run([ch1.FF.replace('ffmpeg', 'ffprobe'), '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p], capture_output=True, text=True).stdout)
out = []
# ---- chapter 1 (parts 1-3): one voice file, cut by ch1.SEGS
js = f'{MP}/audio/test_upload_words.json'
if not os.path.exists(js):
    py = f'{MP}/../../studio/vendor/lemo-opuscar/.venv/bin/python'
    subprocess.run([py, '-c', f'''
from faster_whisper import WhisperModel; import json
m = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=4)
segs, _ = m.transcribe({f"{MP}/audio/test_upload.mp3"!r}, language="hi", vad_filter=True, condition_on_previous_text=False, word_timestamps=True)
json.dump([dict(s=w.start, e=w.end, t=w.word) for s in segs for w in s.words], open({js!r}, "w"), ensure_ascii=False)'''], check=True)
segs = json.load(open(js))
for k, (a, b) in enumerate(ch1.SEGS):
    n = k + 1; L = C.PARTS[n]['lines']
    sg = [s for s in segs if a - 0.3 <= s['s'] < b]
    tl = np.array([len(s['t'].strip()) for s in sg], float); tc = np.concatenate([[0], np.cumsum(tl)]) / max(1, tl.sum())
    tt = np.array([max(a, s['s']) for s in sg] + [min(b, sg[-1]['e'])])
    sc = np.concatenate([[0], np.cumsum([len(l) for l in L])]) / sum(len(l) for l in L)
    st = np.interp(sc, tc, tt); st[0] = max(a, st[0])
    import difflib, re as _re
    CON = dict(zip('कखगघचछजझटठडढणतथदधनपफबभमयरलवशषसह', ['k','kh','g','gh','ch','chh','j','jh','t','th','d','dh','n','t','th','d','dh','n','p','ph','b','bh','m','y','r','l','v','sh','sh','s','h']))
    VOW = dict(zip('अआइईउऊएऐओऔािीुूेैोौं', ['a','aa','i','i','u','u','e','ai','o','au','aa','i','i','u','u','e','ai','o','au','n']))
    def rom(t):                                      # crude Devanagari -> Roman skeleton
        o = ''
        for ch in t:
            if ch in CON: o += CON[ch]
            elif ch in VOW: o += VOW[ch]
        return o
    def sk(t): t = _re.sub(r'[^a-z ]', '', t.lower().replace('w', 'v').replace('z', 'j').replace('q', 'k')); return _re.sub(r'([aeiou])\1+', r'\1', t).replace(' ', '')
    R = [sk(rom(w['t'])) for w in sg]
    for i in range(1, len(L)):                       # find where the line's first words are actually spoken
        key = sk(' '.join(L[i].split()[:3]))
        best, bt = 0.0, None
        for j, w in enumerate(sg):
            if not (st[i] - 6 < w['s'] < st[i] + 6 and w['s'] > st[i - 1] + 0.8): continue
            cand = ''.join(R[j:j + 4])[:len(key) + 2]
            r = difflib.SequenceMatcher(None, key, cand).ratio() - abs(w['s'] - st[i]) * 0.015
            if r > best: best, bt = r, w['s']
        if bt is not None and best > 0.45: st[i] = bt
    for i, l in enumerate(L):
        out.append(dict(n=n, i=i, s=float(st[i] + ch1.OFF[k] - TRIM), e=float(st[i + 1] + ch1.OFF[k] - TRIM), hi=l))
# ---- chapters 2-8
files = [l.split("'")[1] for l in open(f'{MP}/final/film.txt') if l.strip()]
off = dur(f'{MP}/final/{files[0]}')
for ch, f in zip(range(2, 9), files[1:]):
    t = 0.0
    for n in C.CHAPTERS[ch]:
        st, d, _ = C.timing(n); L = C.PARTS[n]['lines']; st = st + [d]
        for i, l in enumerate(L):
            out.append(dict(n=n, i=i, s=off + t + C.GAP + st[i], e=off + t + C.GAP + st[i + 1], hi=l))   # voice starts GAP after the part (chapter card)
        t = t + C.GAP + d
    off += dur(f'{MP}/final/{f}')
json.dump(out, open(f'{MP}/final/release/subs_lines.json', 'w'), ensure_ascii=False, indent=0)
print(len(out), 'lines, last ends', round(out[-1]['e'], 1))
