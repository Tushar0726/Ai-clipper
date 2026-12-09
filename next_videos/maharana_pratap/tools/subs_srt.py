"""English SRT from subs_lines.json + subs_en_{a,b,c}.txt -> final/release/Maharana_Pratap_English.srt"""
import json, os, textwrap
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/final/release/'
d = json.load(open(R + 'subs_lines.json'))
en = [l.rstrip('\n') for f in 'abc' for l in open(R + f'subs_en_{f}.txt', encoding='utf-8') if l.strip()]
assert len(en) == len(d), (len(en), len(d))
def ts(x):
    ms = int(round(x * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000); return f'{h:02d}:{m:02d}:{s:02d},{ms:03d}'
cues = []
for x, t in zip(d, en):
    s, e = x['s'], min(x['e'], x['s'] + max(2.0, len(t) / 14) + 1.0)
    chunks, cur = [], ''
    for w in t.split():
        if len(cur) + len(w) + 1 > 84 and cur: chunks.append(cur); cur = w
        else: cur = (cur + ' ' + w).strip()
    chunks.append(cur); tot = sum(len(c) for c in chunks); t0 = s
    for c in chunks:
        t1 = t0 + (e - s) * len(c) / tot; cues.append([t0, t1 - 0.05, '\n'.join(textwrap.wrap(c, 42))]); t0 = t1
cues.sort(key=lambda c: c[0])
for i in range(len(cues) - 1): cues[i][1] = min(cues[i][1], cues[i + 1][0] - 0.04)
with open(R + 'Maharana_Pratap_English.srt', 'w', encoding='utf-8') as f:
    for i, (a, b, t) in enumerate(cues, 1): f.write(f'{i}\n{ts(a)} --> {ts(b)}\n{t}\n\n')
print(len(cues), 'cues; bad:', sum(1 for a, b, _ in cues if b <= a))
