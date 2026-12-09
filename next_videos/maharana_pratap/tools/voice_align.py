"""Align the ElevenLabs voice files (audio/up1..N.mp3, Devanagari whisper transcripts) to the Roman-Hinglish script
of parts 4-28, then cut one audio/partNN.mp3 per part. Matching is done on consonant skeletons (script-agnostic)."""
import json, os, re, subprocess, sys, difflib
import numpy as np
MP = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, f'{MP}/final')
FF = f'{MP}/../../studio/bin/ffmpeg'
DEV = {'क':'k','ख':'k','ग':'g','घ':'g','ङ':'n','च':'c','छ':'c','ज':'j','झ':'j','ञ':'n','ट':'t','ठ':'t','ड':'d','ढ':'d','ण':'n',
       'त':'t','थ':'t','द':'d','ध':'d','न':'n','प':'p','फ':'f','ब':'b','भ':'b','म':'m','य':'y','र':'r','ल':'l','व':'v','श':'s',
       'ष':'s','स':'s','ह':'h','ड़':'d','ढ़':'d','क़':'k','ख़':'k','ग़':'g','ज़':'j','फ़':'f','ं':'n','ँ':'n','ॉ':'', 'ळ':'l'}
def sk_dev(s):
    s = s.replace('़', ''); out = []
    for ch in s:
        if ch in DEV: out.append(DEV[ch])
        elif ch.isdigit(): out.append(ch)
    return ''.join(out)
def sk_rom(s):
    s = s.lower()
    for a, b in [('ch', 'c'), ('sh', 's'), ('kh', 'k'), ('gh', 'g'), ('th', 't'), ('dh', 'd'), ('ph', 'f'), ('bh', 'b'), ('jh', 'j'),
                 ('w', 'v'), ('z', 'j'), ('q', 'k'), ('x', 'ks'), ('c', 'c')]:
        s = s.replace(a, b)
    s = re.sub(r'(?<=[aeiou])h', '', s)
    return ''.join(c for c in s if c in 'bcdfgjklmnprstvy' or c.isdigit())
if __name__ == '__main__':
    import chapters as C
    files = sorted(f for f in os.listdir(f'{MP}/audio') if re.fullmatch(r'up\d+\.mp3', f))
    T, tmap, off = '', [], 0.0                       # transcript skeleton, per-char (time)
    for f in files:
        segs = json.load(open(f'{MP}/audio/{f[:-4]}_words.json'))
        dur = float(subprocess.run([FF.replace('ffmpeg', 'ffprobe'), '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f'{MP}/audio/{f}'], capture_output=True, text=True).stdout)
        for s in segs:
            k = sk_dev(s['t']); n = max(1, len(k))
            T += k; tmap += [(f, s['s'] + (s['e'] - s['s']) * i / n) for i in range(len(k))]
        print(f, round(dur), 'segs', len(segs), 'first:', segs[0]['t'][:60] if segs else '', '| last:', segs[-1]['t'][-60:] if segs else '')
    S, smap = '', []
    for n in range(4, 29):
        for li, l in enumerate(C.PARTS[n]['lines']):
            k = sk_rom(l); smap += [(n, li)] * len(k); S += k
    sm = difflib.SequenceMatcher(None, S, T, autojunk=False)
    blocks = sm.get_matching_blocks(); print('match ratio', round(sum(b.size for b in blocks) / len(S), 3))
    # script index -> transcript index via matching blocks (interpolate)
    xs, ys = [], []
    for b in blocks:
        if b.size >= 3: xs += [b.a, b.a + b.size - 1]; ys += [b.b, b.b + b.size - 1]
    xs, ys = np.array(xs), np.array(ys)
    res = {}
    for i, key in enumerate(smap):
        if key not in res:
            j = int(round(np.interp(i, xs, ys))); j = min(max(j, 0), len(tmap) - 1); res[key] = tmap[j]
    json.dump({f'{n}:{li}': v for (n, li), v in res.items()}, open(f'{MP}/audio/align.json', 'w'))
    for n in range(4, 29):
        print(n, res[(n, 0)], '->', res[(n, len(C.PARTS[n]['lines']) - 1)])
