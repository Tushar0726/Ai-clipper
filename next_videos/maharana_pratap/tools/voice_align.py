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
def align():
    import chapters as C
    files = sorted((f for f in os.listdir(f'{MP}/audio') if re.fullmatch(r'up\d+\.mp3', f)), key=lambda f: int(f[2:-4]))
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
    return res

def cut_parts(res):
    """Cut audio/partNN.mp3 (+ cached partNN_words.json) at whisper segment starts nearest each part's first line."""
    import chapters as C
    files = sorted((f for f in os.listdir(f'{MP}/audio') if re.fullmatch(r'up\d+\.mp3', f)), key=lambda f: int(f[2:-4]))
    segs = {f: json.load(open(f'{MP}/audio/{f[:-4]}_words.json')) for f in files}
    dur = {f: float(subprocess.run([FF.replace('ffmpeg', 'ffprobe'), '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0',
                                    f'{MP}/audio/{f}'], capture_output=True, text=True).stdout) for f in files}
    def snap(f, t):
        st = [s['s'] for s in segs[f]]; j = int(np.argmin([abs(a - t) for a in st])); return st[j] if abs(st[j] - t) < 4 else t
    starts = {n: (res[(n, 0)][0], snap(*res[(n, 0)])) for n in range(4, 29)}
    for n in range(4, 29):
        f, a = starts[n]
        nxt = starts.get(n + 1); b = nxt[1] if nxt and nxt[0] == f else dur[f]
        a0 = max(0.0, a - 0.25); b0 = max(a0 + 1, b - 0.15)
        out = f'{MP}/audio/part{n:02d}.mp3'
        subprocess.run([FF, '-y', '-loglevel', 'error', '-ss', f'{a0:.3f}', '-to', f'{b0:.3f}', '-i', f'{MP}/audio/{f}', '-c:a', 'libmp3lame', '-q:a', '2', out], check=True)
        w = [dict(s=s['s'] - a0, e=s['e'] - a0, t=s['t']) for s in segs[f] if a0 - 0.01 <= s['s'] < b0]
        json.dump(w, open(out[:-4] + '_words.json', 'w'), ensure_ascii=False)
        print(f'part{n:02d}', f, round(a0, 1), round(b0, 1), round(b0 - a0, 1), 's', w[0]['t'][:40] if w else '')

if __name__ == '__main__':
    r = align()
    if 'cut' in sys.argv: cut_parts(r)
