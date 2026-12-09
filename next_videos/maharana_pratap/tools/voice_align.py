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

HEAD = re.compile(r'^\s*(पा[टतर]|पार्ट|पाड|बाट|पार)|क[ैाे]?र[ेै]?क्[टत]|कैरक्ट|characters?', re.I)
def cut_parts(res):
    """One audio/partNN.mp3 per part (+ cached _words.json). The voice speaks each part's heading ("Part 04 ... N characters"):
    cut right after that heading when found near the aligned start, else at the aligned start. Parts may span files."""
    files = sorted((f for f in os.listdir(f'{MP}/audio') if re.fullmatch(r'up\d+\.mp3', f)), key=lambda f: int(f[2:-4]))
    segs = {f: json.load(open(f'{MP}/audio/{f[:-4]}_words.json')) for f in files}
    dur = {f: float(subprocess.run([FF.replace('ffmpeg', 'ffprobe'), '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0',
                                    f'{MP}/audio/{f}'], capture_output=True, text=True).stdout) for f in files}
    bound = {}                                   # n -> (file, content_start, heading_start)
    for n in range(4, 29):
        f, t = res[(n, 0)]; cands = [x for x in segs[f] if abs(x['s'] - t) < 25 and HEAD.search(x['t'][:40])]
        if cands:
            h = min(cands, key=lambda x: abs(x['s'] - t)); st = h['e']
            nx = [x for x in segs[f] if h['e'] - 0.05 <= x['s'] < h['e'] + 4 and HEAD.search(x['t']) and len(x['t']) < 40]
            if nx: st = nx[0]['e']                   # separate "1384 characters" segment
            bound[n] = (f, st + 0.05, h['s'] - 0.1, 'heading')
        else:
            st = [x['s'] for x in segs[f]]; j = int(np.argmin([abs(a - t) for a in st])); t2 = st[j] if abs(st[j] - t) < 4 else t
            bound[n] = (f, t2 - 0.2, t2 - 0.2, 'align')
    hp = f'{MP}/audio/heads.json'
    if os.path.exists(hp):                       # exact word-level heading boundaries (tools/headings.py)
        for k, (f, hs, cs) in json.load(open(hp)).items(): bound[int(k)] = (f, cs, hs, 'exact')
    order = {f: i for i, f in enumerate(files)}
    for n in range(4, 29):
        f, a, _, how = bound[n]
        if n < 28: g, _, b, _ = bound[n + 1]
        else: g, b = files[-1], dur[files[-1]]
        pieces = [(f, a, b if g == f else dur[f])] + [(h, 0.0, dur[h]) for h in files[order[f] + 1:order[g]]] + ([(g, 0.0, b)] if g != f else [])
        pieces = [p for p in pieces if p[2] - p[1] > 0.3]
        out = f'{MP}/audio/part{n:02d}.mp3'; args, fc, words, off = [], '', [], 0.0
        for i, (h, x, y) in enumerate(pieces):
            args += ['-ss', f'{x:.3f}', '-to', f'{y:.3f}', '-i', f'{MP}/audio/{h}']; fc += f'[{i}:a]'
            words += [dict(s=max(0.0, w['s'] - x) + off, e=w['e'] - x + off, t=w['t']) for w in segs[h] if x - 0.6 <= w['s'] < y - 0.3]; off += y - x
        subprocess.run([FF, '-y', '-loglevel', 'error', *args, '-filter_complex', f'{fc}concat=n={len(pieces)}:v=0:a=1[a]', '-map', '[a]',
                        '-c:a', 'libmp3lame', '-q:a', '2', out], check=True)
        json.dump(words, open(out[:-4] + '_words.json', 'w'), ensure_ascii=False)
        print(f'part{n:02d} {how:7s} {f}@{a:.1f} -> {g}@{b:.1f}  {off:.0f}s  | {words[0]["t"][:45] if words else ""}', flush=True)

if __name__ == '__main__':
    r = align()
    if 'cut' in sys.argv: cut_parts(r)
