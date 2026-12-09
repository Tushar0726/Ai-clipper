"""FINAL VIDEO · Chapters 2-8 (script parts 4-28). Reuses the Chapter 1 look engine (ch1.py).
Timing: each scene/overlay is anchored to a SCRIPT LINE of a part (ELEVENLABS_PARTS.md).
 - If audio/partNN.mp3 exists: line times come from Whisper on that file (spoken headings auto-removed).
 - Otherwise: line times are estimated from character counts (~15 chars/s, same pace as the user's voice) and the
   chapter renders as a music-only preview. Re-run once the voice files arrive.
usage: python3 final/chapters.py <chapter 2-8> [workers] [stills]"""
import json, math, os, re, subprocess, sys, wave
import cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import ch1
from ch1 import (W, H, FPS, SR, F, ease, img, cam, grade, bloom, VIG, GRAIN, letterbox, shake, mblur, leak, tsprite, put,
                 fade_win, GOLD, CREAM, RED, lower_third, caption, topcap, chapter, para, MOTES, trans, load, MP, FF, MUS, X, Y, _T)
import anim20

INK = (60, 35, 20)
GAP = 2.6; CPS = 15.0

# ---------------- script ----------------
def parse_parts():
    s = open(f'{MP}/ELEVENLABS_PARTS.md').read(); out = {}
    for p, title, body in re.findall(r'## part(\d+): (.*?)\s+\(\d+ characters\)\s*```\n(.*?)```', s, re.S):
        lines, pauses = [], []
        for raw in body.split('\n'):
            tags = re.findall(r'\[([^\]]*)\]', raw); txt = re.sub(r'\[[^\]]*\]\s*', '', raw).strip()
            if txt: lines.append(txt); pauses.append(0.0)
            elif lines: pauses[-1] += 1.4 if any('long' in t for t in tags) else 0.7
        out[int(p)] = dict(title=title.strip(), lines=lines, pauses=pauses)
    return out
PARTS = parse_parts()

def whisper(path):
    js = path[:-4] + '_words.json'
    if not os.path.exists(js):
        py = f'{MP}/../../studio/vendor/lemo-opuscar/.venv/bin/python'
        subprocess.run([py, '-c', f'''
from faster_whisper import WhisperModel; import json
m = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=4)
segs, _ = m.transcribe({path!r}, language="hi", vad_filter=True)
json.dump([dict(s=s.start, e=s.end, t=s.text) for s in segs], open({js!r}, "w"), ensure_ascii=False)'''], check=True)
    return json.load(open(js))

HEADING = re.compile(r'(पार्ट|पाट|पात|पार्\S*|शून्य|शुन्य|कैरेक्टर|करेक्टर|कारेक्टर|केरेक्टर|characters?)', re.I)
def timing(n):
    """-> (line_starts[], duration, voice_array_or_None)"""
    P = PARTS[n]; L = P['lines']
    path = f'{MP}/audio/part{n:02d}.mp3'
    est = [len(l) / CPS + 0.35 + p for l, p in zip(L, P['pauses'])]
    if not os.path.exists(path):
        st = np.concatenate([[0], np.cumsum(est)[:-1]]); return [float(x) for x in st], float(sum(est)), None
    v = load(path); segs = whisper(path)
    cut = [(s['s'], s['e']) for s in segs if s['s'] < 15 and HEADING.search(s['t'])]   # spoken heading / char count
    t0 = max([e for _, e in cut], default=0.0) + (0.05 if cut else 0)
    segs = [s for s in segs if s['s'] >= t0 - 0.01]; v = v[int(t0 * SR):]
    for s in segs: s['s'] -= t0; s['e'] -= t0
    dur = len(v) / SR
    # monotonic map: script char-fraction -> time, through the transcript's char-fraction
    tl = np.array([len(s['t'].strip()) for s in segs], float); tc = np.concatenate([[0], np.cumsum(tl)]) / max(1, tl.sum())
    tt = np.array([s['s'] for s in segs] + [segs[-1]['e'] if segs else dur])
    sc = np.concatenate([[0], np.cumsum([len(l) for l in L])])[:-1] / sum(len(l) for l in L)
    st = list(np.interp(sc, tc, tt)); starts = [s['s'] for s in segs]
    for i in range(1, len(st)):                                              # snap to nearest segment start
        j = int(np.argmin([abs(a - st[i]) for a in starts])) if starts else None
        if j is not None and abs(starts[j] - st[i]) < 1.6: st[i] = starts[j]
        st[i] = max(st[i], st[i - 1] + 0.4)
    st[0] = 0.0
    return [float(x) for x in st], float(dur), v

# ---------------- shot helpers ----------------
MOVES = {'push': (1.05, 1.25, (.5, .5), (.5, .48)), 'pull': (1.25, 1.05, (.5, .48), (.5, .5)), 'panL': (1.2, 1.22, (.6, .5), (.4, .5)),
         'panR': (1.2, 1.22, (.4, .5), (.6, .5)), 'tiltU': (1.3, 1.25, (.5, .7), (.5, .35)), 'tiltD': (1.3, 1.25, (.5, .35), (.5, .65)),
         'drift': (1.12, 1.18, (.47, .5), (.53, .48)), 'slam': (1.0, 1.35, (.5, .5), (.5, .45))}
def E_lb_safe(f, t, d):                                     # letterbox that slides the picture down instead of hiding the top (heads)
    b = int(H * 0.12); out = np.zeros_like(f); out[b:H - b] = f[:H - 2 * b]; return out
EX = dict(dust=ch1.E_dust, ember=ch1.E_ember, ash=ch1.E_ash, bloom=ch1.E_bloom, lb=E_lb_safe, leak=ch1.E_leak, rays=ch1.E_rays,
          torch=ch1.E_torch, vig=ch1.E_vigd, heart=ch1.E_heart, redpulse=ch1.E_redpulse, frame=ch1.E_frame)
def E_silent(f, t, d):                                      # 1920s projector: flicker, vertical scratches, gate weave, dust
    r = np.random.default_rng(abs(int(t * 24))); f = f * (0.9 + 0.1 * r.random())
    dy = int(r.integers(-3, 4)); f = np.roll(f, dy, 0)
    for _ in range(r.integers(1, 4)):
        x = int(r.integers(0, W)); f[:, x:x + 2] = np.clip(f[:, x:x + 2] + 0.25, 0, 1)
    for _ in range(r.integers(0, 6)):
        x, y = int(r.integers(0, W - 8)), int(r.integers(0, H - 8)); f[y:y + 5, x:x + 5] *= 0.2
    return f * VIG
def E_scan(f, t, d):                                        # hologram/HUD shimmer
    off = int(t * 60) % 6; f = f.copy(); f[off::6] *= 0.75; return np.clip(f * (0.94 + 0.06 * math.sin(t * 9)), 0, 1)
EX['silentfx'] = E_silent; EX['scan'] = E_scan
def K(key, g, move='drift', *ex, shk=0, blur=0):
    z0, z1, c0, c1 = MOVES[move]; r = ch1.S_kb(key, z0, z1, c0, c1, g, shk=shk, blur=blur, extra=tuple(EX[e] for e in ex))
    r._k = (key, g, move, ex); return r
STYLE_FX = dict(silent=('silentfx',), hologram=('scan',))
STYLE_PLAN = {   # art-style mix per part (mood-matched); applied to every 2nd AI still so the look keeps changing
    4: ['watercolor', 'pencil'], 5: ['watercolor', 'miniature'], 6: ['miniature', 'engraving'], 7: ['woodcut', 'silent', 'engraving'],
    8: ['woodcut', 'silent'], 9: ['miniature', 'chalk'], 10: ['chalk', 'blueprint', 'hologram'], 11: ['engraving', 'comic'],
    12: ['blueprint', 'engraving', 'tiltshift'], 13: ['woodcut', 'comic', 'neon'], 14: ['silent', 'oil'], 15: ['woodcut', 'pencil', 'oil'],
    16: ['pencil', 'engraving'], 17: ['chalk', 'watercolor'], 18: ['silent', 'chalk'], 19: ['watercolor', 'pencil'],
    20: ['engraving', 'pencil'], 21: ['oil', 'comic'], 22: ['miniature', 'popart'], 23: ['comic', 'woodcut'], 24: ['watercolor', 'tiltshift'],
    25: ['engraving', 'watercolor'], 26: ['engraving', 'silent'], 27: ['oil', 'neon', 'popart'], 28: ['oil', 'miniature']}
def stylize(n, scenes):
    out, j, k = [], 0, 0
    for ln, r, tr in scenes:
        if getattr(r, '_k', None) and '@' not in r._k[0] and n in STYLE_PLAN:
            j += 1
            if j % 2 == 0:
                key, g, move, ex = r._k; sty = STYLE_PLAN[n][k % len(STYLE_PLAN[n])]; k += 1
                r = K(f'{key}@{sty}', 'none', move, *(tuple(e for e in ex if e not in ('frame',)) + STYLE_FX.get(sty, ())))
        out.append((ln, r, tr))
    return out
def P(key, g, move='push', *ex, fx='none'):
    z = {'push': (1.0, 1.16), 'pull': (1.16, 1.0), 'drift': (1.06, 1.1)}[move]
    return ch1.S_para(key, fx, z[0], z[1], (-25, 10), (25, -10), 0.35, 8, g, tuple(EX[e] for e in ex))
def S_word(text, key=None, g='bw', size=104, font='Cinzel.ttf', col=GOLD, sub=None):
    def r(t, d):
        f = (grade(cam(img(key), 1.2 + 0.05 * t / max(d, 1), .5, .5), g) * 0.25 * VIG) if key else np.zeros((H, W, 3), np.float32)
        f = ch1.anim20.screen(f, MOTES['ash'].draw(t) * 0.35)
        spr = tsprite(text, font, size, col, track=4); s = min(1.0, 1700 / spr.shape[1]); t = t - getattr(r, '_delay', 0.0)   # wait for the chapter card
        if t > 0: put(f, spr, W / 2, H / 2 - (30 if sub else 0), ease(t / 0.35), s * (1.12 - 0.12 * ease(t / 0.5)))
        if sub and t > 0: put(f, tsprite(sub, 'Cormorant.ttf', 46, CREAM), W / 2, H / 2 + 80, ease((t - 0.6) / 0.5))
        return f
    r._word = True; return r
def S_parch():
    def r(t, d):
        if 'paper' not in _T: ch1.E_frame(np.zeros((H, W, 3), np.float32), 0, 1)
        f = np.clip(np.ones((H, W, 3), np.float32) * np.array([0.86, 0.78, 0.62]) * (1 + _T['paper'] * 0.15) * VIG ** 0.6, 0, 1)
        return cam(f, 1.0 + 0.03 * t / max(d, 1), .5, .5)
    return r
def S_split(ka, ga, kb, gb):
    def r(t, d):
        a = grade(cam(img(ka), 1.3, 0.5 - 0.02 * t, 0.5), ga); b = grade(cam(img(kb), 1.3, 0.45 + 0.02 * t, 0.5), gb)
        k = ease(t / 0.6); edge = W / 2 + 30 * math.sin(t * 1.5); e = W * (1 - k) + edge * k
        m = np.clip((X[:1] - e) / 3 + 0.5, 0, 1)[..., None]; f = a * (1 - m) + b * m
        f[:, max(0, int(e) - 3):int(e) + 3] = np.array(GOLD) / 255
        return f * VIG
    return r
def S_map(t0):
    sys.path.insert(0, f'{MP}/maps'); import battle_map
    def r(t, d):
        fr = battle_map.frame(min(55.9, t0 + t)); fr = np.asarray(fr, np.float32)
        return fr / 255 if fr.max() > 1.5 else fr
    return r
def S_titlecard(key):
    def r(t, d):
        f = grade(cam(img(key), 1.1 + 0.03 * t, 0.5, 0.45), 'gold') * 0.35 * VIG
        f = ch1.anim20.screen(f, MOTES['ember'].draw(t + 5) * 1.3); tr = int(26 - 18 * ease(t / 2.5))
        put(f, tsprite('MAHARANA PRATAP', 'Cinzel.ttf', 128, GOLD, track=tr), W / 2, H / 2 - 20, ease(t / 0.4), 1.06 - 0.06 * ease(t / 3))
        put(f, tsprite('1540 – 1597  ·  MEWAR KA SHER', 'Cormorant.ttf', 48, CREAM, track=8), W / 2, H / 2 + 110, ease((t - 0.8) / 0.6))
        return bloom(ch1.anim20.screen(f, math.exp(-t * 3) * 0.6 * np.ones_like(f)), 0.5)
    return r

# overlays: fn(f, t, a, b)
def LT(name, sub): return lambda f, t, a, b: lower_third(f, t, a, b, name, sub)
def CAP(text, font='Cormorant.ttf', size=58, y=None, col=CREAM, mode='fade', track=0):
    fn = lambda f, t, a, b: topcap(f, t, a, b, text, font, size, y, col, mode, track); fn._cap = True; return fn
def Q(text, size=64, y=None): return CAP(text, 'Playfair.ttf', size, H / 2 if y is None else y, CREAM, 'type')
def POP(text, size=96, y=None, col=GOLD): return CAP(text, 'Khand-Bold.ttf', size, H / 2 if y is None else y, col, 'pop', 3)
def INKT(text, y, size=60, font='Cormorant.ttf'):
    def o(f, t, a, b):
        if not (a - 0.1 < t < b + 0.1): return f
        spr = tsprite(text, font, size, INK, shadow=False); return put(f, spr, W / 2, y, ease((t - a) / 0.6), min(1, 1650 / spr.shape[1]))
    return o
def SIDE(text, x, col=GOLD, size=72):
    def o(f, t, a, b):
        if not (a - 0.1 < t < b + 0.1): return f
        spr = tsprite(text, 'Cinzel.ttf', size, col, track=4); return put(f, spr, x, H / 2, ease((t - a) / 0.3), min(1, 880 / spr.shape[1]) * (1.15 - 0.15 * ease((t - a) / 0.3)))
    return o

# ---------------- the storyboard: part -> scenes [(line, shot, transition)], overlays [(line, span_lines|('to', line), overlay)], sfx ----------------
S = {}
S[4] = dict(music='Teller_of_the_Tales.mp3', scenes=[
 (0, P('x04_a', 'gold', 'pull', 'rays', 'bloom'), 'burn'), (1, K('x04_b', 'warm', 'drift', 'bloom', 'ember'), 'fade'),
 (2, S_word('PRATAP', 'x04_b', 'gold', 150), 'flash'), (3, K('x04_c', 'warm', 'panR', 'dust'), 'ink'), (4, K('x04_e', 'sepia', 'push'), 'dip'),
 (6, K('x04_e', 'night', 'drift', 'vig'), 'fade'), (8, K('x03_a', 'night', 'pull', 'torch', 'vig'), 'dip'), (9, K('x04_d', 'teal', 'panL', 'leak'), 'burn'),
 (11, K('x11_b', 'warm', 'panR', 'dust'), 'whip'), (12, K('x04_c', 'gold', 'push', 'dust'), 'fade'), (13, K('x04_d', 'warm', 'pull'), 'ink'),
 (14, K('x18_c', 'moon', 'drift', 'vig'), 'dip')],
 over=[(0, 1, LT('KUMBHALGARH', 'Bharat ki "Great Wall"')), (1, 1, CAP('JANM  ·  9 MAY 1540  ·  KUMBHALGARH', size=46, track=4)),
       (3, 1, POP('"KIKA"', 130)), (6, 1, LT('RANI DHEER BAI BHATIYANI', 'Udai Singh ki priya rani')), (7, 1, CAP('Chaah: agla Maharana JAGMAL bane')),
       (11, 1, LT('BHIL', 'Aravalli ke teer-andaaz yoddha')), (12, 1, CAP('Teer-kamaan  ·  Bina kathi ka ghoda  ·  Raat ka jungle', mode='type')),
       (13, 1, Q('"Woh bas KIKA tha. Unka apna."', y=H - 200)), (14, 1, CAP('...Mughal samrajya ka sabse bada sir-dard', 'Playfair.ttf', 60))],
 sfx=[(2, 'boom'), (11, 'wind')])
S[5] = dict(music='Meditation_Impromptu_02.mp3', scenes=[
 (0, K('x05_a', 'warm', 'panR', 'ember', 'bloom'), 'burn'), (1, K('x05_b', 'gold', 'drift', 'bloom'), 'fade'), (3, K('x05_b', 'sepia', 'push', 'frame'), 'ink'),
 (4, K('x05_c', 'warm', 'drift', 'torch'), 'fade'), (5, K('x05_a', 'teal', 'pull'), 'whip'), (7, S_word('11 RANIYAN', 'x05_a', 'sepia', 120, sub='itihaas ke mutabik'), 'flash'),
 (8, K('x05_a', 'sepia', 'drift', 'frame'), 'ink'), (9, S_word('SABSE BADA SACH...', None, size=90, col=CREAM), 'dip'), (10, S_word('UNKE BHAI.', 'x06_b', 'red', 140), 'flash'),
 (11, K('x06_b', 'red', 'push', 'vig'), 'glitch')],
 over=[(0, 1, CAP('VIVAAH  ·  lagbhag 17 saal ki umar', size=48, track=3)), (1, 1, LT('AJABDE PANWAR', 'Bijolia ke Parmar parivaar se')),
       (3, 1, Q('"Rani nahi... SAATHI."', 76, H - 200)), (5, 2, LT('AMAR SINGH', 'Sabse bade bete  ·  aage chal kar Maharana')),
       (8, 1, CAP('Us zamane mein shaadi bhi ek rajneeti thi')), (11, 1, CAP('Sabse gehra zakhm... apno ne diya', 'Playfair.ttf', 62))],
 sfx=[(10, 'boom')])
S[6] = dict(music='Curse_of_the_Scarab.mp3', scenes=[
 (0, K('x06_a', 'warm', 'drift', 'dust'), 'burn'), (2, K('x06_a', 'teal', 'panR', 'dust', shk=6, blur=5), 'whip'),
 (4, S_split('x06_b', 'red', 'x06_b', 'gold'), 'glitch'), (6, K('x06_b', 'red', 'slam', 'vig', shk=8), 'flash'), (7, P('x06_c', 'moon', 'push'), 'dip'),
 (8, K('x06_c', 'red', 'push', 'redpulse'), 'fade'), (10, K('x06_c', 'bw', 'pull', 'ash'), 'dip'), (11, P('x06_d', 'teal', 'pull', 'leak'), 'burn'),
 (12, K('x06_a', 'bw', 'drift', 'vig'), 'ink'), (13, S_word('...WAAPAS AAYENGE.', 'x06_d', 'gold', 96, sub='Ek aise mod par, jiski kisi ne ummeed nahi ki thi'), 'dip')],
 over=[(0, 2, LT('SHAKTI SINGH', 'Maharana Pratap ke sautele bhai')), (2, 2, CAP('LOK-KATHA', size=44, y=170, col=GOLD, track=10)),
       (4, 1, SIDE('"YEH MERA TEER THA"', W * 0.25, (255, 140, 120), 62)), (5, 1, SIDE('"NAHI, MERE BHAALE SE"', W * 0.75, GOLD, 62)),
       (7, 1, LT('RAJ-PUROHIT', 'dono bhaiyon ko rokne aaye')), (8, 1, CAP('parampara ke anusaar', size=42, y=170, col=GOLD)),
       (11, 1, POP('...AKBAR KI SENA MEIN', 86, H - 220, CREAM))],
 sfx=[(6, 'clang'), (8, 'heart'), (11, 'boom')])
S[7] = dict(music='Crusade_-_Heavy_Industry.mp3', scenes=[
 (0, K('x07_a', 'gold', 'panR', 'bloom'), 'whip'), (2, K('x07_a', 'sepia', 'push', 'frame'), 'ink'), (5, S_word('MEWAR', None, size=170), 'flash'),
 (6, K('x07_b', 'gold', 'tiltD', 'dust', 'lb'), 'zoom'), (8, K('x11_a', 'moon', 'panL'), 'dip'), (9, K('x07_e', 'night', 'push', 'torch'), 'fade'),
 (10, K('x07_c', 'night', 'push', 'torch', 'lb'), 'dip'), (10.6, K('x07_d', 'red', 'slam', 'ember', 'lb', shk=12), 'flash'), (11, K('x07_e', 'warm', 'drift', 'torch'), 'fade'),
 (12, K('x07_e', 'night', 'push', 'vig'), 'dip'), (13, K('x07_e', 'red', 'slam', 'redpulse', shk=5), 'flash'), (14, K('x07_a', 'sepia', 'drift', 'frame'), 'ink'),
 (15, K('x07_e', 'bw', 'pull', 'ash'), 'dip')],
 over=[(0, 1, POP('AGRA', 120)), (1, 1, LT('AKBAR', 'Jalal-ud-din Muhammad  ·  Mughal badshah')), (4, 1, CAP('Rajputana ke gharane, ek-ek karke, Mughal darbaar mein')),
       (6, 1, POP('CHITTORGARH', 110, H - 230, CREAM)), (7, 1, CAP('GHERAABANDI  ·  1567', size=50, y=170, col=GOLD, track=8)),
       (9, 1, LT('JAIMAL RATHORE  ·  PATTA SISODIA', 'Chittor ke rakshak')), (14, 1, LT('ABUL FAZL', 'Akbar ke darbaari itihaaskar')),
       (15, 1, CAP('Jaimal ka pair zakhmi ho gaya.', 'Playfair.ttf', 62))],
 sfx=[(5, 'boom'), (10.6, 'boom'), (10.6, 'boom'), (13.5, 'shot')])
S[8] = dict(music='Lightless_Dawn.mp3', scenes=[
 (0, K('x07_b', 'bw', 'pull', 'ash'), 'dip'), (2, P('x08_a', 'warm', 'push', 'ember', 'bloom', fx='fire'), 'burn'), (3, K('x08_b', 'gold', 'push', 'dust', 'rays'), 'fade'),
 (4, K('x08_b', 'warm', 'panR', 'dust', shk=6), 'whip'), (5, K('x08_c', 'red', 'push', 'lb', shk=7), 'flash'), (7, S_word('"CHAAR HAATHON WALA YODDHA!"', 'x08_c', 'red', 84), 'dip'),
 (8, K('x08_c', 'teal', 'pull', 'ash'), 'ink'), (9, K('x08_e', 'bw', 'pull', 'ash'), 'dip'), (10, S_word('Lekin ab suno ek ajeeb baat...', None, size=64, font='Playfair.ttf', col=CREAM), 'dip'),
 (11, K('x08_d', 'gold', 'tiltU', 'bloom'), 'burn'), (12, K('x08_d', 'sepia', 'drift', 'frame'), 'ink'), (13, K('x08_e', 'moon', 'drift', 'vig'), 'dip'),
 (14, K('x09_d', 'gold', 'push', 'rays', 'bloom'), 'burn')],
 over=[(1, 1, CAP('JAUHAR  ·  SAKA  ·  CHITTOR, 1568', size=50, y=170, col=GOLD, track=6)), (3, 1, CAP('KESARIYA  ·  maut ka rang', 'Cinzel.ttf', 60, col=GOLD)),
       (4, 1, POP('SAKA', 140)), (5, 1, LT('KALLA RATHORE', 'Jaimal ko kandhe par uthaya')), (8, 1, LT('PATTA KI MAA AUR PATNI', 'hathiyaar uthakar ladi')),
       (11, 1, LT('AGRA KILA', 'Jaimal aur Patta ki haathi par moortiyan')), (12, 1, Q('"Dushman ne, dushman ka sammaan kiya."', 60, H - 200)),
       (14, 1, Q('"Chittor waapas laana hai."', 76, H - 200))],
 sfx=[(2, 'fire'), (4, 'gallop'), (5, 'clang')])
S[9] = dict(music='Curse_of_the_Scarab.mp3', scenes=[
 (0, P('x09_a', 'gold', 'push', 'rays'), 'burn'), (1, K('x09_b', 'night', 'drift', 'vig'), 'dip'), (2, K('x09_b', 'moon', 'push'), 'fade'), (3, S_parch(), 'ink'),
 (4, K('x09_b', 'warm', 'drift', 'ash'), 'dip'), (5, K('x09_c', 'night', 'push', 'torch'), 'fade'), (6, K('x09_d', 'moon', 'drift', 'vig'), 'dip'),
 (8, K('x09_c', 'warm', 'panR'), 'whip'), (10, K('x09_c', 'bw', 'push', 'vig'), 'dip'), (12, P('x09_d', 'gold', 'push', 'rays', 'bloom'), 'flash'),
 (13, S_word('AUR JAGMAL?', None, size=110, col=CREAM), 'dip'), (14, K('x07_a', 'red', 'push'), 'glitch'), (16, K('x09_d', 'bw', 'pull', 'ash'), 'dip')],
 over=[(0, 1, LT('UDAIPUR', 'Udai Singh ka naya shehar')), (1, 1, CAP('GOGUNDA  ·  1572', size=50, y=170, col=GOLD, track=8)),
       (3, 1, INKT('UDAI SINGH KA FAISLA', 300, 70, 'Cinzel.ttf')), (3.35, 0.65, INKT('Agla Maharana:  Maharana Pratap  NAHI', 520)), (3.65, 0.35, INKT('balki  JAGMAL', 650, 84, 'Cinzel.ttf')),
       (5, 1, LT('JAGMAL', 'takht ki taiyaari')), (8, 2, LT('RAWAT KRISHNADAS CHUNDAWAT', 'aur RAWAT SANGA  ·  Mewar ke sardaar')),
       (11, 1, Q('"Kunwar ji, aapki jagah yahan nahi... wahan hai."', 60)), (12, 1, POP('MAHARANA PRATAP  ·  1572', 96, H - 220)),
       (14, 2, CAP('Jagmal  ->  Akbar ka darbaar  ->  jaagir')), (16, 1, CAP('Pehla dhokha nahi. Aakhri bhi nahi.', 'Playfair.ttf', 62))],
 sfx=[(12, 'boom'), (14, 'whoosh')])
S[10] = dict(music='Teller_of_the_Tales.mp3', scenes=[
 (0, K('x07_a', 'gold', 'drift', 'bloom'), 'fade'), (2, S_word('4 DOOT', 'x10_a', 'sepia', 160, sub='1572 – 1573'), 'flash'), (3, K('x10_a', 'warm', 'panR', 'dust'), 'whip'),
 (4, K('x10_a', 'sepia', 'push', 'frame'), 'ink'), (5, P('x09_d', 'gold', 'push', 'rays'), 'burn'), (6, K('x10_a', 'teal', 'push'), 'whip'),
 (8, P('x09_a', 'gold', 'drift', 'bloom'), 'burn'), (9, K('x09_a', 'sepia', 'drift'), 'fade'), (11, K('x10_c', 'night', 'push', 'vig'), 'dip'),
 (13, K('x10_c', 'red', 'slam', 'vig', shk=5), 'flash'), (14, K('x10_c', 'bw', 'drift'), 'dip'), (15, S_word('AB BAAT TALWAR KAREGI.', None, size=96), 'flash')],
 over=[(3, 0.25, LT('JALAL KHAN QURCHI', 'pehla doot')), (3.25, 0.25, LT('RAJA MAN SINGH', 'doosra doot')), (3.5, 0.25, LT('RAJA BHAGWANT DAS', 'teesra doot')),
       (3.75, 0.25, LT('RAJA TODAR MAL', 'chautha doot')), (5, 1, POP('"MEWAR AZAAD RAHEGA."', 100)), (7, 1, LT('RAJA MAN SINGH', 'Amber  ·  Akbar ke senapati')),
       (8, 1, CAP('UDAISAGAR JHEEL  ·  shaahi bhoj', size=50, y=170, col=GOLD, track=4)), (9, 1, LT('KUNWAR AMAR SINGH', '"Maharana ke pet mein dard hai"')),
       (11, 1, Q('"Is dard ka ilaaj main jaanta hoon."', 64)), (13, 1, Q('"...to mera naam Man Singh nahi!"', 76)),
       (14, 1, CAP('Itihaaskar is bhoj ki har baat pakki nahi maante', size=46, y=170, col=GOLD))],
 sfx=[(2, 'boom'), (13, 'boom'), (15, 'clang')])
S[11] = dict(music='Heroic_Age.mp3', scenes=[
 (0, K('x11_c', 'night', 'push', 'torch'), 'dip'), (2, K('x11_a', 'warm', 'panL', 'dust'), 'ink'), (3, K('x11_a', 'bleach', 'push'), 'fade'),
 (5, K('x11_c', 'warm', 'drift', 'ember'), 'burn'), (7, K('x11_b', 'warm', 'panR', 'dust'), 'whip'), (9, S_word('HARAWAL', None, size=140, sub='sena ka sabse agla hissa'), 'dip'),
 (10, K('x11_d', 'gold', 'push', 'rays'), 'flash'), (11, S_split('x12_b', 'red', 'x11_d', 'gold'), 'glitch'), (13, S_word('AZAADI  vs  ADHEENTA', None, size=110), 'flash')],
 over=[(0, 1, CAP('Mughal: tope  ·  haathi  ·  khazana', 'Cinzel.ttf', 54, col=GOLD)), (3, 2, Q('"Kheti mat karo."', 76, H - 200)),
       (6, 1, LT('RAM SHAH TANWAR', 'Gwalior  ·  apne 3 beton ke saath')), (7, 1, LT('RANA PUNJA', 'Bhil sardaar  ·  hazaaron teer-andaaz')),
       (8, 1, LT('TARACHAND', 'Bhamashah ke bhai')), (10, 1, LT('HAKIM KHAN SUR', 'Afghan Pathan  ·  Sher Shah Suri ke vansh se')),
       (12, 1, SIDE('SENAPATI: RAJPUT', W * 0.25, (255, 140, 120), 60)), (12, 1, SIDE('HARAWAL: PATHAN', W * 0.75, GOLD, 60))],
 sfx=[(10, 'boom'), (13, 'boom')])
S[12] = dict(music='Five_Armies.mp3', scenes=[
 (0, P('x12_a', 'bleach', 'push', 'dust', 'lb', fx='dust'), 'dip'), (3, S_map(1.0), 'ink'), (5, K('x12_b', 'gold', 'drift', 'dust', 'lb'), 'dip'),
 (6, K('x12_c', 'gold', 'slam', 'dust', 'lb', shk=10, blur=7), 'flash'), (7, S_map(17.5), 'whip'), (8, K('x12_d', 'teal', 'panR', 'dust', shk=8), 'whip'),
 (9, K('x12_e', 'red', 'push', 'lb', shk=10, blur=5), 'flash'), (9.5, K('x12_f', 'teal', 'tiltU', 'dust', shk=8), 'zoom'), (10, K('x12_g', 'bleach', 'drift', 'ash'), 'ink'),
 (11, K('x12_h', 'warm', 'drift', 'bloom', 'torch'), 'dip'), (13, K('x12_i', 'sepia', 'pull', 'ash'), 'fade')],
 over=[(0, 1, CAP('18 JUNE 1576', 'Cinzel.ttf', 72, col=GOLD, mode='type', track=10)), (2, 1, POP('HALDIGHATI', 150, col=CREAM)),
       (4, 1, CAP('Badayuni:  Mughal ~5,000   vs   Mewar ~3,000', 'Khand-Bold.ttf', 62, y=150, col=GOLD)),
       (11, 1, LT('BADAYUNI', 'Mughal itihaaskar  ·  yuddh ka chashmdeed gawaah')), (12, 1, Q('"Teer chalao. Koi bhi mare..."', 64)),
       (13, 1, CAP('Muntakhab-ut-Tawarikh mein khud likha', size=48, y=170, col=GOLD))],
 sfx=[(5, 'wind'), (6, 'gallop'), (6, 'boom'), (9, 'clang'), (9.5, 'boom')])
S[13] = dict(music='Clash_Defiant.mp3', scenes=[
 (0, S_word('IS YUDDH KA SABSE MASHHOOR PAL', None, size=80, col=CREAM), 'dip'), (1, P('x15_a', 'gold', 'pull', 'dust'), 'fade'),
 (3, K('x12_b', 'sepia', 'pull', 'frame'), 'fade'), (4, K('x13_b', 'red', 'tiltU', 'lb', shk=6), 'whip'), (7, K('x13_c', 'gold', 'slam', 'lb', shk=12, blur=5), 'flash'),
 (8, K('x13_c', 'red', 'push', 'redpulse'), 'zoom'), (9, K('x13_d', 'teal', 'panR', blur=9), 'whip'), (10, K('x13_b', 'bw', 'drift'), 'dip'),
 (11, K('x13_c', 'red', 'push', shk=8), 'glitch'), (12, K('x12_b', 'bw', 'pull', 'ash'), 'dip')],
 over=[(1, 2, LT('CHETAK', 'neela-safed Kathiawari ghoda')), (3, 1, CAP('Kehte hain: muh par haathi ki soond jaisa mukhauta', size=50)),
       (5, 1, LT('RAJA MAN SINGH', 'Mughal senapati  ·  oonche hauday mein')), (7, 1, POP('CHETAK HAWA MEIN UDA!', 100)),
       (10, 1, CAP('Mahavat maara gaya  ·  Man Singh bach gaye')), (12, 1, Q('"Chetak ladkhadaya. Lekin gira nahi."', 66, H - 200))],
 sfx=[(1, 'gallop'), (7, 'boom'), (9, 'whoosh'), (11, 'clang')])
S[14] = dict(music='Crusade_-_Heavy_Industry.mp3', scenes=[
 (0, S_map(27.0), 'ink'), (1, K('x14_a', 'red', 'push', 'ash', 'lb'), 'dip'), (2, K('x11_d', 'bw', 'push'), 'fade'), (4, K('x11_d', 'sepia', 'drift', 'frame'), 'ink'),
 (5, K('x12_e', 'red', 'push', 'lb', shk=9), 'flash'), (6, K('x14_b', 'gold', 'tiltU'), 'zoom'), (7, K('x14_c', 'gold', 'push', 'lb'), 'burn'),
 (9, S_word('"HUKUM! YEH CHHATRA MUJHE DE DIJIYE!"', 'x14_c', 'gold', 74, sub='Mewar ko aaj aapki zaroorat hai, meri nahi'), 'dip'),
 (10, K('x14_c', 'gold', 'slam', shk=6), 'flash'), (12, S_map(44.0), 'whip'), (13, K('x12_g', 'red', 'push', shk=8), 'glitch'),
 (14, K('x14_d', 'bw', 'pull', 'ash'), 'dip'), (15, K('x14_d', 'gold', 'drift', 'rays'), 'burn')],
 over=[(1, 1, LT('RAM SHAH TANWAR', 'aur unke teeno bete  ·  veergati')), (2, 2, LT('HAKIM KHAN SUR', 'aakhri dam tak  ·  talwar ke saath dafnaaye gaye')),
       (4, 1, CAP('Aaj bhi Haldighati mein unki mazaar hai')), (6, 1, POP('RAJ-CHHATRA', 120)), (7, 2, LT('JHALA MAAN', 'Bada Sadri ke sardaar')),
       (11, 1, POP('"MAHARANA YAHAN HAIN! AAO!"', 100)), (15, 1, Q('"Ek balidaan ne Maharana ko bacha liya."', 62, H - 200))],
 sfx=[(5, 'clang'), (10, 'boom'), (13, 'clang'), (14, 'heart')])
S[15] = dict(music='Meditation_Impromptu_02.mp3', scenes=[
 (0, K('x15_a', 'teal', 'panR', 'lb', shk=7, blur=7), 'whip'), (1, K('x15_a', 'red', 'push'), 'fade'), (2, K('x15_a', 'gold', 'push', 'dust', 'lb'), 'burn'),
 (3, K('x15_a', 'gold', 'slam', 'bloom'), 'flash'), (4, K('x01_c', 'red', 'push', 'lb', shk=8), 'whip'),
 (5, S_word('"HO... NEELA GHODA RA ASVAAR!"', 'x01_c', 'bw', 92, font='RozhaOne-Regular.ttf', sub='"Arre, neele ghode ke sawaar!"'), 'dip'),
 (8, K('x15_b', 'gold', 'push'), 'burn'), (10, K('x15_b', 'teal', 'panR', shk=6), 'whip'), (12, K('x15_c', 'warm', 'drift', 'bloom'), 'fade'),
 (13, K('x15_c', 'bw', 'push'), 'dip'), (14, K('x15_c', 'sepia', 'drift', 'vig'), 'ink'), (15, K('x15_c', 'warm', 'pull'), 'fade'),
 (17, P('x15_d', 'gold', 'push', 'rays', 'bloom'), 'burn')],
 over=[(3, 1, POP('TEEN PAIRON PAR CHHALAANG!', 96)), (8, 2, LT('SHAKTI SINGH', 'Mughal sena ke saath aaye the')),
       (10, 2, CAP('Maarne nahi... bachane aaye the', 'Playfair.ttf', 62)), (13, 1, CAP('Chetak ne dam tod diya.', 'Playfair.ttf', 66)),
       (16, 1, Q('"Bhai, aap jaiye. Mewar ko aapki zaroorat hai."', 60, H - 200)), (17, 1, LT('CHETAK SMARAK', 'Haldighati'))],
 sfx=[(0, 'gallop'), (3, 'boom'), (5, 'boom'), (13, 'heart')])
S[16] = dict(music='Lightless_Dawn.mp3', scenes=[
 (0, S_word('HALDIGHATI KAUN JEETA?', None, size=110), 'dip'), (1, K('x12_i', 'sepia', 'pull', 'ash'), 'fade'), (2, K('x16_a', 'moon', 'push'), 'ink'),
 (4, K('x16_a', 'bw', 'drift', 'vig'), 'dip'), (5, K('x07_a', 'gold', 'drift'), 'fade'), (7, K('x07_a', 'red', 'push'), 'glitch'),
 (8, K('x16_b', 'red', 'push', 'ash', shk=5), 'whip'), (10, K('x16_b', 'bw', 'pull'), 'dip'), (11, P('x16_c', 'moon', 'drift', 'vig'), 'burn')],
 over=[(1, 1, CAP('Maidan: Mughal  ·  Maharana Pratap: azaad', 'Cinzel.ttf', 54, col=GOLD)), (2, 1, LT('RAM PRASAD', 'Maharana Pratap ka priya haathi')),
       (3, 1, POP('"PIR PRASAD"', 110)), (6, 1, POP('ZINDA YA MURDA', 110, col=(255, 120, 100))),
       (7, 1, CAP('Man Singh aur Asaf Khan ka darbaar band')), (9, 1, POP('GOGUNDA  ·  UDAIPUR  ·  KUMBHALGARH', 80, col=CREAM)),
       (12, 1, CAP('Yahin se shuru hoti hai asli kahani.', 'Playfair.ttf', 70, H / 2, CREAM, 'slow'))],
 sfx=[(8, 'boom')])
S[17] = dict(music='Teller_of_the_Tales.mp3', scenes=[
 (0, K('x11_c', 'night', 'push', 'torch'), 'dip'), (2, K('x17_a', 'warm', 'drift', 'vig', 'ember'), 'fade'), (3, K('x17_b', 'moon', 'push'), 'ink'),
 (4, K('x17_d', 'gold', 'push', 'rays'), 'burn'), (5, K('x17_c', 'warm', 'push', 'bloom'), 'fade'), (8, K('x17_d', 'teal', 'pull'), 'whip'),
 (9, K('x19_c', 'night', 'drift'), 'whip'), (9.33, K('x17_b', 'moon', 'drift'), 'whip'), (9.66, K('x18_a', 'warm', 'drift'), 'whip'), (10, K('x18_c', 'moon', 'drift', 'vig'), 'dip')],
 over=[(0, 2, CAP('PRATIGYA', 'Cinzel.ttf', 64, y=170, col=GOLD, track=12)), (2, 1, Q('"Sone-chaandi ki thaali nahi... patton par khaunga."', 56)),
       (3, 1, Q('"Mehal ka bistar nahi... ghaas par soyunga."', 60)), (4, 1, Q('"...mere sir par koi taaj nahi hoga."', 66)),
       (7, 1, CAP('Chittor abhi waapas nahi aaya.', 'Playfair.ttf', 66)), (8, 1, POP('YODDHA. RAJA NAHI.', 100)),
       (9, 1, CAP('Gufa  ·  Pahad  ·  Bhil gaon', 'Cinzel.ttf', 60, col=GOLD))],
 sfx=[(9, 'whoosh')])
S[18] = dict(music='Volatile_Reaction.mp3', scenes=[
 (0, K('x11_b', 'gold', 'push', 'dust'), 'burn'), (2, K('x18_a', 'warm', 'tiltU'), 'ink'), (3, K('x18_b', 'red', 'push', 'lb', shk=8, blur=5), 'flash'),
 (4, K('x18_b', 'teal', 'panR', 'ember', shk=6), 'whip'), (5, P('x18_c', 'moon', 'push'), 'dip'), (7, S_parch(), 'ink'), (9, K('x27_b', 'gold', 'push', 'rays'), 'burn')],
 over=[(0, 2, LT('BHIL', 'jungle ki aankhein')), (4, 1, CAP('Teer  ·  Rasad loot  ·  Ghode chori  ·  Gayab', 'Cinzel.ttf', 54, col=GOLD)),
       (5, 2, CAP('Aravalli: ek bhool-bhulaiya', 'Playfair.ttf', 66)), (7, 2, INKT('MEWAR KA SHAAHI NISHAAN', 300, 72, 'Cinzel.ttf')),
       (7.4, 1.6, INKT('Ek taraf:  RAJPUT YODDHA', 520, 66)), (8, 1, INKT('Doosri taraf:  BHIL YODDHA', 640, 66)),
       (9, 1, CAP('Chaar sau saal baad bhi...', 'Playfair.ttf', 66))],
 sfx=[(3, 'boom'), (4, 'whoosh')])
S[19] = dict(music='Meditation_Impromptu_02.mp3', scenes=[
 (0, K('x19_c', 'moon', 'push', 'vig'), 'dip'), (3, K('x19_a', 'warm', 'push', 'torch'), 'fade'), (4, K('x19_a', 'sepia', 'drift'), 'ink'),
 (5, K('x19_b', 'warm', 'push'), 'fade'), (5.6, K('x19_b', 'red', 'slam', shk=6), 'whip'), (6, K('x19_b', 'bw', 'drift', 'vig'), 'dip'),
 (7, K('x19_c', 'bw', 'push', 'heart'), 'ink'), (8, S_split('x07_a', 'red', 'x18_c', 'teal'), 'glitch'), (11, K('x19_c', 'night', 'drift'), 'dip'),
 (12, S_word('KYA MEWAR KA SHER THAK JAYEGA?', None, size=90, col=CREAM), 'dip')],
 over=[(1, 1, CAP('LOK-KATHA', size=44, y=170, col=GOLD, track=10)), (3, 1, CAP('Ghaas ke beejon ki roti', 'Playfair.ttf', 62)),
       (8, 1, SIDE('SAMJHAUTA?', W * 0.25, (255, 140, 120))), (9, 1, SIDE('SINDH?', W * 0.75, GOLD)),
       (10, 1, CAP('Is kahani ka pakka aitihasik saboot nahi hai', size=48, y=170, col=GOLD))],
 sfx=[(5.6, 'whoosh'), (7, 'heart')])
S[20] = dict(music='Teller_of_the_Tales.mp3', scenes=[
 (0, K('x20_a', 'warm', 'drift', 'bloom', 'torch'), 'burn'), (2, K('x07_a', 'gold', 'push'), 'whip'), (4, K('x20_b', 'moon', 'panR'), 'ink'), (5, S_parch(), 'ink'),
 (9, K('x20_b', 'moon', 'panL'), 'whip'), (10, S_parch(), 'ink'), (14, P('x20_c', 'gold', 'push', 'rays', 'bloom'), 'burn')],
 over=[(1, 1, LT('PRITHVIRAJ RATHORE', 'Bikaner  ·  kavi  ·  Akbar ke darbaar mein')), (2, 1, CAP('Afwaah: "Maharana Pratap jhuk gaye?"', 'Playfair.ttf', 60)),
       (5, 4, INKT('DINGAL KAVITA  (bhaav)', 200, 52, 'Cinzel.ttf')), (5, 4, INKT('"Pataal ji, sach batao.', 380, 62)), (6, 3, INKT('Kya ab bhi moonchh par taav doon...', 490, 58)),
       (7, 2, INKT('ya sharm se apne muh par haath maar loon?', 600, 58)), (8, 1, INKT('Agar Pratap jhuk gaya... koi sir uthane wala nahi bachega."', 730, 52)),
       (10, 4, INKT('MAHARANA PRATAP KA JAWAB', 200, 52, 'Cinzel.ttf')), (10, 4, INKT('"Ekling ji ki saugandh.', 380, 62)), (11, 3, INKT('Jab tak suraj poorab se ugega...', 490, 58)),
       (12, 2, INKT('Akbar ke liye "badshah" shabd nahi niklega.', 600, 58)), (13, 1, INKT('Moonchh par taav dijiye. Talwar abhi zinda hai."', 730, 54)),
       (14, 1, CAP('Charan parampara', size=46, y=170, col=GOLD, track=6)), (15, 1, POP('NA JHUKNA. NA MEWAR CHHODNA.', 96))],
 sfx=[(15, 'boom')])
S[21] = dict(music='Heroic_Age.mp3', scenes=[
 (0, K('x19_c', 'night', 'drift'), 'dip'), (2, K('x21_a', 'warm', 'push', 'bloom'), 'burn'), (4, K('x21_b', 'gold', 'push', 'bloom', 'ember'), 'fade'),
 (6, K('x21_c', 'gold', 'drift'), 'ink'), (8, K('x21_a', 'warm', 'push'), 'fade'), (9, S_split('x07_a', 'red', 'x21_a', 'gold'), 'glitch'), (11, K('x21_b', 'gold', 'pull', 'bloom'), 'burn')],
 over=[(1, 1, CAP('Khazana khaali.', 'Playfair.ttf', 66)), (2, 2, LT('BHAMASHAH', 'Mewar ke mantri  ·  Jain Oswal parivaar')),
       (5, 1, POP('25,000 SAINIK  ·  12 SAAL', 96)), (6, 2, Q('"Yeh tumhari mehnat ki kamaai hai."', 60, H - 200)),
       (8, 1, Q('"Mewar hi nahi bacha, to yeh dhan kis kaam ka?"', 58, H - 200)), (9, 1, SIDE('BHAI: DUSHMAN KE PAAS', W * 0.25, (255, 140, 120), 56)),
       (10, 1, SIDE('BHAMASHAH: SAB KUCH', W * 0.75, GOLD, 56)), (11, 1, POP('"YEH TO BHAMASHAH HAI."', 100))],
 sfx=[(4, 'clang')])
S[22] = dict(music='Five_Armies.mp3', scenes=[
 (0, K('x22_a', 'gold', 'push', 'rays', 'dust'), 'burn'), (1, K('x22_b', 'teal', 'push', 'lb'), 'whip'), (3, K('x22_c', 'gold', 'slam', 'dust', 'lb', shk=10, blur=6), 'flash'),
 (4, S_word('LOK-KATHAON KA SABSE MASHHOOR PAL', None, size=74, col=CREAM), 'dip'), (5, K('x22_c', 'red', 'tiltU', 'lb', shk=5), 'fade'),
 (6, K('x22_d', 'gold', 'push'), 'zoom'), (7, K('x22_d', 'red', 'slam', shk=12), 'flash'), (9, K('x22_e', 'gold', 'push', shk=8), 'whip'),
 (10, K('x22_f', 'red', 'panR', 'ember', shk=6), 'whip'), (11, K('x22_f', 'sepia', 'drift', 'frame'), 'ink'), (12, K('x22_a', 'gold', 'drift'), 'fade'),
 (13, S_word('"MEWAR KA MARATHON"', None, size=110, sub='— James Tod'), 'flash')],
 over=[(1, 1, LT('DEWAIR', 'Mughal chowki  ·  1582')), (2, 1, LT('SULTAN KHAN  ·  BAHLOL KHAN', 'Mughal sardaar')), (5, 1, LT('BAHLOL KHAN', 'kavach pehne')),
       (8, 1, POP('GHODA AUR SAWAAR  ·  EK HI VAAR', 92)), (9, 1, LT('AMAR SINGH', 'Sultan Khan par bhaala')),
       (11, 1, CAP('Varnan badha-chadha ho sakta hai. Dewair ki jeet sach hai.', size=50))],
 sfx=[(3, 'gallop'), (3, 'boom'), (7, 'clang'), (7, 'boom'), (9, 'boom')])
S[23] = dict(music='Teller_of_the_Tales.mp3', scenes=[
 (0, K('x23_c', 'warm', 'drift', 'bloom'), 'dip'), (3, K('x23_a', 'teal', 'panR'), 'whip'), (4, K('x23_b', 'warm', 'push', 'torch'), 'fade'),
 (5, K('x23_b', 'red', 'push'), 'glitch'), (7, K('x23_b', 'night', 'drift', 'torch'), 'dip'), (10, K('x23_a', 'gold', 'panL', 'rays'), 'burn'),
 (11, K('x23_c', 'gold', 'push'), 'fade'), (12, K('x17_d', 'gold', 'pull', 'rays'), 'burn'), (13, S_word('YODDHA  ->  MAHAAN YODDHA', None, size=100), 'flash')],
 over=[(1, 1, LT('ABDUL RAHIM KHAN-E-KHANA', 'Akbar ke senapati  ·  kavi')), (2, 1, Q('"Rahiman dhaaga prem ka, mat todo chatkaay..."', 56, H - 200)),
       (7, 1, Q('"Amar! Hum Mughalon se lad rahe hain, unki auraton se nahi."', 54)), (8, 1, Q('"Rajput ki talwar auraton par nahi uthti."', 62)),
       (9, 1, Q('"Inhe poori izzat ke saath waapas pahunchao."', 60)), (12, 1, CAP('Bhookha. Ghira hua. Phir bhi usool nahi chhode.', 'Playfair.ttf', 60))],
 sfx=[(5, 'boom')])
S[24] = dict(music='Heroic_Age.mp3', scenes=[
 (0, K('x24_a', 'sepia', 'drift'), 'dip'), (2, K('x22_c', 'gold', 'panR', 'dust'), 'whip'), (3, S_parch(), 'ink'), (4, P('x24_a', 'gold', 'push', 'rays'), 'burn'),
 (6, K('x24_b', 'gold', 'panR', 'dust'), 'fade'), (7, K('x24_c', 'warm', 'tiltU', 'bloom', 'ember'), 'ink'), (8, K('x20_a', 'sepia', 'drift', 'frame'), 'ink'),
 (9, K('x24_d', 'warm', 'push'), 'fade'), (10, K('x24_a', 'gold', 'pull', 'rays', 'bloom'), 'burn')],
 over=[(1, 1, CAP('Akbar  ·  LAHORE  ·  1585 – 1598', 'Cinzel.ttf', 56, col=GOLD)), (3, 1, INKT('WAAPAS MEWAR MEIN', 300, 70, 'Cinzel.ttf')),
       (3.2, 0.8, INKT('Gogunda  ·  Kumbhalgarh  ·  Udaipur', 480, 66)), (3.6, 0.4, INKT('(Chittor aur Mandalgarh chhod kar)', 600, 50)),
       (4, 2, LT('CHAVAND', 'nayi rajdhani')), (5, 1, POP('YODDHA NAHI, SHAASAK', 96)), (7, 1, LT('CHAMUNDA MATA MANDIR', 'Chavand')),
       (8, 1, LT('CHAKRAPANI MISHRA', 'Sanskrit ke vidvaan')), (9, 1, CAP('Mewar chitrakala ki nayi shaili', 'Playfair.ttf', 62))],
 sfx=[])
S[25] = dict(music='Meditation_Impromptu_02.mp3', scenes=[
 (0, K('x25_a', 'sepia', 'drift'), 'dip'), (1, K('x25_a', 'bw', 'push'), 'ink'), (3, K('x25_b', 'night', 'push', 'torch'), 'dip'), (6, K('x25_b', 'warm', 'push', 'torch'), 'fade'),
 (9, K('x25_c', 'warm', 'push', 'ember'), 'burn'), (11, K('x25_c', 'gold', 'drift', 'bloom'), 'fade'), (12, K('x25_d', 'gold', 'pull', 'ash'), 'dip')],
 over=[(1, 1, CAP('Shikaar  ·  ek bhaari dhanush  ·  andar ki chot', size=50)), (4, 1, Q('"Hukum, aapke praan atke hue kyun hain?"', 60)),
       (6, 1, Q('"Mujhe Amar ki chinta hai."', 70)), (8, 1, Q('"...Chittor kabhi waapas nahi aayega."', 64)),
       (10, 1, Q('"Ekling ji ki saugandh..."', 66, H - 200)), (12, 1, POP('MAHARANA PRATAP  ·  1540 – 1597', 90, col=CREAM))],
 sfx=[(3, 'heart'), (12, 'boom')])
S[26] = dict(music='Lightless_Dawn.mp3', scenes=[
 (0, K('x26_a', 'gold', 'push'), 'dip'), (2, K('x26_b', 'warm', 'drift'), 'fade'), (4, S_parch(), 'ink'), (9, K('x26_b', 'red', 'push'), 'glitch'),
 (10, K('x26_b', 'gold', 'pull', 'bloom'), 'burn'), (11, S_word('DUSHMAN BHI JAANTA THA', None, size=96, sub='Maharana Pratap kaun the.'), 'dip')],
 over=[(0, 1, CAP('LAHORE  ·  1597', 'Cinzel.ttf', 60, y=170, col=GOLD, track=8)), (2, 2, LT('DURSA ADHA', 'Charan kavi  ·  Akbar ke darbaar mein')),
       (4, 5, INKT('DURSA ADHA KI KAVITA  (bhaav)', 190, 50, 'Cinzel.ttf')), (4, 5, INKT('"Ghodon par kabhi shaahi daag nahi lagne diya.', 330, 54)),
       (5, 4, INKT('Pagdi kisi ke aage nahi jhukayi.', 430, 56)), (6, 3, INKT('Nauroz ke jalse mein nahi gaya.', 530, 56)),
       (7, 2, INKT('Shaahi jharokhe ke neeche khada nahi hua.', 630, 56)), (8, 1, INKT('Aaj woh chala gaya... badshah ki aankhon mein aansu."', 760, 52)),
       (10, 1, POP('SAZA NAHI... INAAM.', 100))],
 sfx=[(9, 'boom')])
S[27] = dict(music='Heroic_Age.mp3', scenes=[
 (0, P('x27_a', 'gold', 'push', 'rays', 'bloom'), 'burn'), (1, K('x05_b', 'sepia', 'drift'), 'ink'), (2, S_word('AZAADI', None, size=190), 'flash'),
 (3, K('x27_b', 'gold', 'push', 'rays'), 'burn'), (5, K('x15_c', 'sepia', 'drift'), 'ink'), (6, S_parch(), 'ink'), (8, K('x17_a', 'warm', 'drift'), 'fade'),
 (9, S_word('MYTH  vs  SACH', None, size=120), 'glitch'), (12, K('x27_c', 'gold', 'push', 'rays', 'bloom'), 'burn')],
 over=[(1, 1, CAP('Mehal  ·  Sona  ·  Pad  ·  Aaram', 'Cinzel.ttf', 60, col=GOLD)), (3, 1, CAP('Rajput  ·  Bhil  ·  Afghan  ·  Jain', 'Cinzel.ttf', 60, col=GOLD)),
       (6, 2, INKT('BHAROSA', 260, 80, 'Cinzel.ttf')), (6.1, 1.9, INKT('Bhamashah', 420)), (6.3, 1.7, INKT('Rana Punja', 510)), (6.5, 1.5, INKT('Jhala Maan', 600)),
       (6.7, 1.3, INKT('Hakim Khan Sur', 690)), (10, 1, CAP('200 kilo bhaala-kavach?  Pakka saboot nahi.', size=54, y=H - 200)),
       (11, 1, CAP('7 feet lambe?  Baad ki kahaniyan.', size=54, y=H - 200)), (12, 1, Q('"Unki asli kahani hi kaafi hai."', 70, H - 200))],
 sfx=[(2, 'boom')])
S[28] = dict(music='Heroic_Age.mp3', scenes=[
 (0, K('x03_b', 'warm', 'drift', 'bloom'), 'fade'), (1, K('x04_d', 'warm', 'panR'), 'ink'), (2, K('x14_c', 'gold', 'push'), 'whip'), (3, K('x15_a', 'gold', 'slam'), 'flash'),
 (4, K('x19_b', 'sepia', 'drift'), 'ink'), (5, K('x28_b', 'moon', 'push'), 'dip'), (6, P('x28_a', 'gold', 'push', 'rays', 'bloom'), 'burn'),
 (7, S_titlecard('x28_a'), 'flash'), (8, K('x28_b', 'night', 'drift', 'vig'), 'dip')],
 over=[(5, 1, CAP('Na sena. Na khazana. Na mehal.', 'Playfair.ttf', 66)), (6, 1, CAP('25 SAAL  ·  SIR UTHAAKAR', 'Khand-Bold.ttf', 90, col=GOLD, mode='pop')),
       (8, 1, POP('LIKE  ·  SUBSCRIBE  ·  TY CHRONICLES', 80, col=GOLD)),
       (9, 1, CAP('Panna Dai  ·  Chetak  ·  Jhala Maan  ·  Bhamashah', 'Cinzel.ttf', 54, col=CREAM)),
       (10, 1, CAP('Comment: agli kahani kis yoddha ki?', 'Playfair.ttf', 60)), (11, 1, Q('Milte hain... agli kahani mein.', 72))],
 sfx=[(7, 'boom')])

CHAPTERS = {2: [4, 5, 6], 3: [7, 8, 9], 4: [10, 11], 5: [12, 13, 14, 15], 6: [16, 17, 18, 19], 7: [20, 21, 22, 23], 8: [24, 25, 26, 27, 28]}
TRDUR = dict(fade=0.9, dip=0.8, flash=0.3, whip=0.1, zoom=0.1, burn=0.9, ink=0.9, glitch=0.1, black=1.0, cut=0.1)

def card_title(n):
    t = PARTS[n]['title']; a, _, b = t.partition(':')
    return f'ADHYAY  {n - 1}', a.strip().replace('"', ''), b.strip().title()

R = ch1.S_real
REAL = {   # only key real places / famous period paintings (Wikimedia Commons); rest stays AI. Clean fades only.
    4:  [(0.5, R('kumbhalgarh_4', 'Kumbhalgarh Qila, Rajasthan', move='left'), 'fade')],
    7:  [(6.5, R('chittorgarh_1', 'Chittorgarh Qila, Rajasthan'), 'fade'),
         (10.6, R('akbarnama_chittor_2', 'Akbarnama mein Chittor ka gherao (1567-68)', 'painting'), 'fade')],
    8:  [(2.5, R('jauhar_kund_2', 'Purani chitrakala: Chittor ka jauhar', 'painting', g='moon'), 'fade')],
    12: [(1.0, R('haldighati_4', 'Haldighati, Rajsamand', fb='x12_a', move='right'), 'fade')],
    13: [(8.3, R('man_singh_1', 'Purani painting: Maharana Pratap aur Man Singh', 'painting', fb='x13_b'), 'fade')],
    15: [(0.5, R('pratap_painting_3', 'Purani painting: Maharana Pratap aur Chetak', 'painting', fb='x15_a'), 'fade')],
    24: [(4.3, R('chavand_2', 'Chavand, Maharana Pratap ki aakhri rajdhani'), 'fade')],
    27: [(0.5, R('moti_magri_2', 'Moti Magri smarak, Udaipur', g='gold'), 'fade')],
}

def build(ch):
    """Return timeline (SC, OVER, TOTAL, voice track pieces, sfx list, music beds)."""
    SC, OV, VO, SFX, BEDS, CAPS = [], [], [], [], [], []; t = 0.0
    for n in CHAPTERS[ch]:
        st, dur, v = timing(n); p0 = t + GAP; L = len(st)
        lt = lambda x: p0 + (st[int(x)] + (x - int(x)) * ((st[int(x) + 1] if int(x) + 1 < L else dur) - st[int(x)]) if x < L else dur)
        spec = S[n]
        rl = REAL.get(n, []); scenes = stylize(n, sorted([x for x in spec['scenes'] if x[0] == 0 or all(abs(x[0] - r[0]) >= 0.5 for r in rl)] + rl, key=lambda x: x[0]))
        for i, (ln, r, tr) in enumerate(scenes):
            s0 = t if i == 0 else lt(ln)
            if getattr(r, '_word', False) and s0 < p0 + 3.0: r._delay = p0 + 3.1 - s0   # big text never on top of the chapter card
            SC.append((s0, r, 'dip' if i == 0 else tr, 0.8 if i == 0 else TRDUR[tr]))
        num, big, sub = card_title(n)
        OV.append(lambda f, tt, a=t + 0.2, b=p0 + 3.0, num=num, big=big, sub=sub: chapter(f, tt, a, b, num, big, sub))
        for ln, span, fn in spec['over']:
            a = lt(ln) + 0.15; b = lt(min(L, ln + span)) - 0.1
            a = max(a, p0 + 3.1)                                   # never on top of the chapter card
            if b - a < 1.2: continue
            if getattr(fn, '_cap', False): CAPS.append([a, b, fn]); continue
            OV.append(lambda f, tt, a=a, b=b, fn=fn: fn(f, tt, a, b))
        if v is not None: VO.append((p0, v))
        for ln, kind in spec['sfx']: SFX.append((lt(ln) + 0.1, kind))
        BEDS.append((spec['music'], t, p0 + dur + GAP * 0.5))
        t = p0 + dur
    CAPS.sort(key=lambda c: c[0]); prev = None                  # top subtitles never overlap: each one ends before the next starts
    for c in CAPS:
        if prev is not None and c[0] < prev[1] + 0.15:
            if c[0] - prev[0] >= 1.6: prev[1] = c[0] - 0.15
            else: c[0] = prev[1] + 0.15
        if c[1] - c[0] >= 1.0: prev = c
        else: c[2] = None
    for a, b, fn in CAPS:
        if fn is not None: OV.append(lambda f, tt, a=a, b=b, fn=fn: fn(f, tt, a, b))
    return SC, OV, t + 3.5, VO, SFX, BEDS

def frame_at(i, SC, OV, TOTAL):
    t = i / FPS; k = max(j for j, s in enumerate(SC) if s[0] <= t + 1e-9)
    s0, r0, _, _ = SC[k]; d0 = (SC[k + 1][0] if k + 1 < len(SC) else TOTAL) - s0
    f = r0(float(t - s0), float(d0))
    if k + 1 < len(SC):
        s1, r1, tr, td = SC[k + 1]
        if t > s1 - td / 2: d1 = (SC[k + 2][0] if k + 2 < len(SC) else TOTAL) - s1; f = trans(f, r1(float(t - s1), float(d1)), float((t - (s1 - td / 2)) / td), tr, t)
    if k > 0:
        tr, td = SC[k][2], SC[k][3]
        if t < s0 + td / 2:
            sp, rp, _, _ = SC[k - 1]; f = trans(rp(float(t - sp), float(s0 - sp)), f, float((t - (s0 - td / 2)) / td), tr, t)
    if t < 1.0: f = f * ease(t / 1.0)
    f = np.ascontiguousarray(f, dtype=np.float32)
    for o in OV: f = o(f, t)
    f = f + GRAIN[i % 6] * 0.022
    if t > TOTAL - 1.5: f = f * ease((TOTAL - t) / 1.5)
    return (np.clip(f, 0, 1) * 255).astype(np.uint8)

def audio(path, SC, TOTAL, VO, SFX, BEDS):
    n = int(TOTAL * SR); v = np.zeros(n, np.float32)
    for at, x in VO:
        i = int(at * SR); k = min(len(x), n - i); v[i:i + k] += x[:k]
    if np.abs(v).max() > 0: v = v / np.abs(v).max() * 0.9
    env = np.convolve(np.abs(v), np.ones(int(0.4 * SR)) / int(0.4 * SR), 'same'); env = np.clip(env / (np.percentile(env, 95) + 1e-6), 0, 1) if env.max() > 0 else env
    duck = 1 - 0.55 * np.clip(np.convolve(env, np.ones(int(2.0 * SR)) / int(2.0 * SR), 'same') * 1.6, 0, 1)   # slow, even ducking: no music swell in pauses
    m = np.zeros(n, np.float32)
    for name, a, b in BEDS:
        x = load(f'{MUS}/{name}'); L = int((b - a + 1.5) * SR); x = np.resize(x, L)
        fd = int(3.0 * SR); x[:fd] *= np.sin(np.linspace(0, np.pi / 2, fd)); x[-fd:] *= np.cos(np.linspace(0, np.pi / 2, fd))   # long equal-power crossfade
        i = max(0, int((a - 0.75) * SR)); k = min(L, n - i); m[i:i + k] += x[:k] * (0.30 if VO else 0.55)
    m *= duck
    if os.environ.get('NOMUSIC'): m[:] = 0                    # voice + sfx only (Shorts: music added in the app)
    s = np.zeros(n, np.float32); r = np.random.default_rng(3); lp = lambda x, k: np.convolve(x, np.ones(k) / k, 'same')
    def add(at, sig, g=1.0):
        i = int(at * SR)
        if 0 <= i < n: k = min(len(sig), n - i); s[i:i + k] += sig[:k] * g
    def whoosh(d=0.7): m_ = int(d * SR); return lp(r.normal(0, 1, m_), 25) * np.sin(np.pi * np.arange(m_) / m_) ** 2
    def boom(d=2.5, f0=52): tt = np.arange(int(d * SR)) / SR; return np.sin(2 * np.pi * (f0 * tt - 10 * tt ** 2)) * np.exp(-tt * 1.8) + lp(r.normal(0, 1, len(tt)), 60) * np.exp(-tt * 4) * 0.5
    def thump(f0=60, d=0.18): tt = np.arange(int(d * SR)) / SR; return np.sin(2 * np.pi * f0 * tt) * np.exp(-tt * 28)
    def clang(): tt = np.arange(int(1.2 * SR)) / SR; return sum(np.sin(2 * np.pi * f * tt) for f in (1250, 2730, 4110)) * np.exp(-tt * 6) / 3
    for at, kind in SFX:
        if kind == 'boom': add(at, boom(), 0.6)
        elif kind == 'clang': add(at, clang(), 0.3)
        elif kind == 'whoosh': pass
        elif kind == 'shot': add(at, boom(0.6, 120), 0.5); add(at, lp(r.normal(0, 1, int(0.2 * SR)), 3) * np.exp(-np.arange(int(0.2 * SR)) / SR * 25), 0.6)
        elif kind == 'gallop':
            for k in np.arange(at, at + 5, 0.38):
                for off in (0, 0.08, 0.17): add(k + off, thump(85, 0.07), 0.35)
        elif kind == 'heart':
            for k in np.arange(at, at + 7, 0.9): add(k, thump(55), 0.5); add(k + 0.18, thump(50), 0.35)
        elif kind == 'wind': m_ = int(8 * SR); w = lp(r.normal(0, 1, m_), 140); add(at, w / (np.abs(w).max() + 1e-6) * np.sin(np.pi * np.arange(m_) / m_), 0.3)
        elif kind == 'fire':
            m_ = int(8 * SR); cr = lp(r.normal(0, 1, m_), 8) * 0.15
            for c in r.integers(0, m_ - 400, 200): cr[c:c + 300] += r.normal(0, 1, 300) * np.exp(-np.arange(300) / 40) * r.uniform(0.2, 0.7)
            add(at, cr * np.sin(np.pi * np.arange(m_) / m_), 0.5)
    mix = v + m * 0.55 + s * 0.5; mix = np.tanh(mix * 1.1) / np.tanh(1.1)
    with wave.open(path, 'w') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mix, -1, 1) * 32000).astype(np.int16).tobytes())

_B = None
def _chunk(args):
    a, b, path = args; SC, OV, TOTAL = _B[:3]
    p = subprocess.Popen([FF, '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p', path], stdin=subprocess.PIPE)
    for i in range(a, b):
        p.stdin.write(frame_at(i, SC, OV, TOTAL).tobytes())
        if (i - a) % 480 == 0: print(os.path.basename(path), i, b, flush=True)
    p.stdin.close(); p.wait()

if __name__ == '__main__':
    ch = int(sys.argv[1]); nw = int(sys.argv[2]) if len(sys.argv) > 2 else 3
    _B = build(ch); SC, OV, TOTAL, VO, SFX, BEDS = _B; nf = int(TOTAL * FPS)
    voiced = 'voice' if VO else 'PREVIEW (no voice yet)'
    print(f'chapter {ch}: parts {CHAPTERS[ch]}  {TOTAL:.1f}s  {nf} frames  {voiced}', flush=True)
    if len(sys.argv) > 3 and sys.argv[3] == 'stills':
        from PIL import Image
        os.makedirs(f'{HERE}/stills', exist_ok=True)
        for s0, *_ in SC: Image.fromarray(frame_at(int((s0 + 1.2) * FPS), SC, OV, TOTAL)).resize((480, 270)).save(f'{HERE}/stills/c{ch}_{s0:06.1f}.jpg')
        sys.exit()
    tag = '' if VO else '_preview'
    if len(sys.argv) > 3 and sys.argv[3] == 'remix':           # new audio mix only, keep rendered video
        audio(f'{HERE}/ch{ch}_audio.wav', SC, TOTAL, VO, SFX, BEDS); out = f'{HERE}/Ch{ch}.mp4'; tmp = f'{HERE}/Ch{ch}_remix.mp4'
        subprocess.run([FF, '-y', '-loglevel', 'error', '-i', out, '-i', f'{HERE}/ch{ch}_audio.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
                        '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-shortest', tmp], check=True)
        os.replace(tmp, out); print('remixed', out, flush=True); sys.exit()
    audio(f'{HERE}/ch{ch}_audio.wav', SC, TOTAL, VO, SFX, BEDS)
    import multiprocessing as mpc
    cuts = np.linspace(0, nf, nw + 1).astype(int); parts = [(cuts[i], cuts[i + 1], f'{HERE}/c{ch}_part_{i}.mp4') for i in range(nw)]
    with mpc.get_context('fork').Pool(nw) as pool: pool.map(_chunk, parts)
    with open(f'{HERE}/c{ch}_parts.txt', 'w') as fh: fh.writelines(f"file '{p}'\n" for *_, p in parts)
    out = f'{HERE}/Ch{ch}{tag}.mp4'
    subprocess.run([FF, '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', f'{HERE}/c{ch}_parts.txt', '-i', f'{HERE}/ch{ch}_audio.wav',
                    '-c:v', 'copy', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-shortest', out], check=True)
    for *_, p in parts: os.remove(p)
    print('done', out, flush=True)
