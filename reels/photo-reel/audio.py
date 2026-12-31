"""Close-up sound for the reel: tiny clicks, tightening, and the teeth's own little noises. No music, no words.
Built from the CC0 recordings in sounds/. Usage: python3 audio.py <story>. Also writes mouth.json so each tooth's mouth opens with its sounds."""
import glob, json, os, sys
import numpy as np, soundfile as sf
from scipy.interpolate import PchipInterpolator
from scipy.signal import butter, sosfilt, resample_poly, fftconvolve
story = sys.argv[1]; KNOTS = [[0, 0], [60, 60]]; exec(open(f'stories/{story}.py').read()) # sets KNOTS, DUR, cues
KNOTS = np.array(KNOTS); warp = PchipInterpolator(KNOTS[:, 0], KNOTS[:, 1]); unwarp = PchipInterpolator(KNOTS[:, 1], KNOTS[:, 0]); slope = warp.derivative()
OUT = f'out/{story}'; SR = 48000; N = int(SR*DUR); rng = np.random.default_rng(5)
mixb = np.zeros((N, 2)); lev = {'clicks': np.zeros(N), 'teeth': np.zeros(N), 'accents': np.zeros(N)}; mouth = np.zeros((3, N))
hp = lambda x, f: sosfilt(butter(2, f, 'high', fs=SR, output='sos'), x)
def fade(x, a=.004, r=.03): x = x.copy(); n, m = int(a*SR)+1, min(len(x), int(r*SR)+1); x[:n] *= np.linspace(0, 1, n); x[-m:] *= np.linspace(1, 0, m); return x
W = {}
for f in glob.glob('sounds/*.wav'): x, sr = sf.read(f); x = resample_poly(x, SR, sr) if sr != SR else x; x = hp(x, 110); W[os.path.basename(f)[:-4]] = x/np.abs(x).max()
def put(kind, at, x, g, pan=0.):
    i = int(warp(min(at, 30))*SR); x = x[:max(0, N-i)]*g; mixb[i:i+len(x), 0] += x*np.sqrt((1-pan)/2)*1.414; mixb[i:i+len(x), 1] += x*np.sqrt((1+pan)/2)*1.414; lev[kind][i:i+len(x)] += x
def bend(x, curve): # play back at a changing speed, for the rise and fall of a little "ooh?"
    n = int(len(x)/np.mean(curve)); s = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(curve)), curve); p = np.cumsum(s); p *= (len(x)-1)/p[-1]; return np.interp(p, np.arange(len(x)), x)
def tooth(at, name, who, speed=1.25, g=.5): # who: 0 left, 1 right, 2 neighbours
    x = bend(W[name], speed if isinstance(speed, (list, tuple)) else [speed]*2); x = fade(x/np.abs(x).max()); put('teeth', at, x, g, (-.28, .28, rng.uniform(-.6, .6))[who])
    e = np.convolve(np.abs(x), np.hanning(2400)/1200, 'same'); e = np.clip(e/e.max(), 0, 1); i = int(warp(at)*SR); e = e[:max(0, N-i)]; mouth[who, i:i+len(e)] = np.maximum(mouth[who, i:i+len(e)], e)
# ---------- clicks: single hits cut out of real ratchets ----------
def grains(x, d=.05):
    h = int(.004*SR); e = np.array([np.abs(x[k:k+h]).max() for k in range(0, len(x)-h, h)]); o = []
    for k in range(4, len(e)-14):
        if e[k] == e[k-4:k+5].max() and e[k] > .22: s = max(0, k*h-int(.002*SR)); g = x[s:s+int(d*SR)]; o.append(fade(g/np.abs(g).max(), .0005, .03)*np.exp(-np.arange(len(g))/SR*45))
    return o
G = {n: grains(hp(W[n], 500)) for n in ('ratchet', 'ratchet2', 'ratchet3')}; print({n: len(g) for n, g in G.items()})
def click(at, g=.3, src='ratchet3', speed=1., pan=0.): put('clicks', at, bend(G[src][rng.integers(len(G[src]))], [speed]*2), g*1.35*rng.uniform(.7, 1.1), pan)
def run(a, b, r0, r1, g0, g1, src='ratchet3', s0=1., s1=1., pan=0.): # clicks that speed up while the chain tightens
    t = a
    while t < b: k = (t-a)/(b-a); click(t, g0+(g1-g0)*k, src, s0+(s1-s0)*k, pan+rng.uniform(-.12, .12)); t += rng.uniform(.88, 1.12)/(r0+(r1-r0)*k)/slope(min(t, 30))
def rub(at, d, g, s0=.8, s1=1.3): x = bend(W['rub'], [s0, s1]); n = int(d*SR*slope(at)); o = rng.integers(0, max(1, len(x)-n)); x = x[o:o+n]; put('clicks', at, x*np.hanning(len(x))**.5, g)
def snap(at, g=.6, pan=0.): click(at, g, 'ratchet', .8, pan); click(at+.018, g*.7, 'ratchet2', 1.1, pan); put('clicks', at, fade(np.sin(2*np.pi*190*np.arange(int(.05*SR))/SR)*np.exp(-np.arange(int(.05*SR))/SR*70), .001), g*.45, pan)
def popp(at, g=.8, speed=1., name='pop'): put('accents', at, fade(bend(W[name], [speed]*2)), g)
def thump(at, g): t = np.arange(int(.22*SR))/SR; put('accents', at, fade(np.sin(2*np.pi*(62*t+2.2*(1-np.exp(-30*t))))*np.exp(-17*t), .001), g)
# ---------- a quiet bed of music, for the stories that want one ----------
hz = lambda m: 440*2**((m-69)/12); music = np.zeros(N)
def note(at, m, g=.1, kind='pluck', d=None):
    d = d or {'pluck': .6, 'piano': 1.9, 'pad': 2.4, 'bass': .5}[kind]; t = np.arange(int(d*SR))/SR; f = hz(m)
    if kind == 'pluck': x = sum(np.sin(2*np.pi*f*h*t)*np.exp(-(6+5*h)*t)/h**1.4 for h in (1, 2, 3, 4.1))
    elif kind == 'piano': x = sum(np.sin(2*np.pi*f*h*(1+.0004*h*h)*t)*np.exp(-(1.5+.9*h)*t)/h**1.5 for h in range(1, 8))
    elif kind == 'bass': x = (np.sin(2*np.pi*f*t)+.3*np.sin(4*np.pi*f*t))*np.exp(-3.5*t)
    else: x = sum(np.sin(2*np.pi*f*h*(1+v)*t+h)/h**1.7 for h in range(1, 6) for v in (-.002, .002))*np.sin(np.pi*t/d)**.7*.5
    i = int(at*SR); x = fade(x, .004, .05)[:max(0, N-i)]; music[i:i+len(x)] += x*g
def tune(at, step, ms, g=.1, kind='pluck'):
    for i, m in enumerate(ms):
        if m: note(at+i*step, m, g, kind)
# ---------- pieces the stories share ----------
def cut(name, a=0, b=None, speed=1., fi=.004, fo=.06): x = W[name][int(a*SR):int(b*SR) if b else None]; return fade(bend(x, speed if isinstance(speed, (list, tuple)) else [speed]*2), fi, fo)
def fx(at, name, g=.4, a=0, b=None, speed=1., fi=.004, fo=.06, pan=0., kind='accents'): put(kind, at, cut(name, a, b, speed, fi, fo), g, pan)
def voices(*v):
    for q in v: tooth(*q)
def laughs(t, n=8):
    for i in range(n): popp(t+.13*i, .3, 1.2+.07*i)
def ending(E): # joyful hops, a shine, then the follow button is tapped
    voices((E+.05, 'babylaugh', 0, 1.3, .5), (E+.4, 'childgiggle', 1, 1.2, .44), (E+.85, 'excited', 2, 1.3, .38), (E+2.0, 'childgiggle', 0, 1.25, .42), (E+2.95, 'babylaugh', 1, 1.35, .46), (E+3.6, 'small', 0, 1.35, .34)); fx(E+.5, 'chime', .26, fi=.05, fo=1.)
    popp(E+1.35, .7, 1.1); tooth(E+1.6, 'oh', 1, 1.35, .4); snap(E+2.63, .8); fx(E+2.67, 'ding', .28, 0, .9, fo=.5)
def bed(a, b, key=0, feel=0): # music: sad until a, curious and hopeful until b, happy to the end; key and feel make each reel its own tune
    k = key; end = DUR; sad = (((45, (57, 60, 64)), (41, (57, 60, 65)), (40, (56, 59, 64))), ((45, (57, 60, 64)), (38, (57, 62, 65)), (40, (56, 59, 64))))[feel % 2]
    lines = ((76, None, 72, 71), (69, None, 72, 71), (68, None, 71, None)) if feel % 2 == 0 else ((69, 72, 76, None), (74, None, 72, 69), (71, None, 68, None)); t = 0; i = 0
    while t < a-.3: r, c = sad[i % 3]; [note(t, m+k, .02, 'pad', 2.5) for m in c]; note(t, r+k, .05, 'bass', 1.2); tune(t, .5, [m and m+k for m in lines[i % 3]][:int((a-t)*2+.5)], .05, 'piano'); t += 2; i += 1
    mid = (((60, 64, 67), (72, None, 76, 79, None, 76, None, 74)), ((57, 60, 65), (72, None, 77, 81, None, 77, 76, None)), ((59, 62, 67), (74, None, 79, 83, None, 79, None, 74))); t = a; i = 0
    while t < b-.3: c, l = mid[(i+feel) % 3]; [note(t, m+k, .018, 'pad', 2.4) for m in c]; tune(t, .25, [m and m+k for m in l][:int((b-t)*4)], .058, ('pluck', 'piano')[(i+feel) % 2]); t += 2; i += 1
    prog = ((48, (72, 76, 79, 84)), (43, (71, 74, 79, 83)), (45, (72, 76, 81, 84)), (41, (72, 77, 81, 84))); order = ((0, 1, 2, 3), (0, 3, 1, 0), (3, 1, 0, 2))[feel % 3]; arp = ((0, 1, 2, 3), (0, 2, 1, 3), (3, 1, 2, 0))[feel % 3]; t = b; i = 0
    while t < end-1.0: r, c = prog[order[(i//2) % 4]]; note(t, r+k, .08, 'bass'); [note(t+.125*j, c[m]+k, .055) for j, m in enumerate(arp)]; [note(t, m-12+k, .012, 'pad', 1.) for m in c[:3]] if i % 2 == 0 else None; t += .5; i += 1
    tune(t, .2, [m+k for m in (84, 79, 76, 72)][:max(0, int((end-t)/.2)-1)], .055)
cues()
# a small dry room so everything sits in one place
ir = rng.standard_normal((int(.14*SR), 2))*np.exp(-np.arange(int(.14*SR))/SR*38)[:, None]; ir /= np.sqrt((ir**2).sum(0)); wet = np.stack([hp(fftconvolve(mixb[:, c], ir[:, c])[:N], 350) for c in (0, 1)], 1)
duck = np.clip(np.convolve(np.abs(mixb).max(1), np.ones(4800)/4800, 'same')*2.2, 0, .45)
x = mixb+.16*wet; x = np.tanh(x*1.2)+(music*(1-duck))[:, None]; x[-400:] *= np.linspace(1, 0, 400)[:, None]; x *= .8/np.abs(x).max(); os.makedirs(OUT, exist_ok=True); sf.write(f'{OUT}/raw.wav', x, SR, subtype='PCM_16')
json.dump([[round(float(mouth[k, min(N-1, int(i/60*SR))]), 3) for k in range(3)] for i in range(int(DUR*60)+1)], open(f'{OUT}/mouth.json', 'w'))
json.dump([round(float(unwarp(i/60)), 4) for i in range(int(DUR*60)+1)], open(f'{OUT}/clock.json', 'w'))
db = lambda b: [round(float(20*np.log10(np.sqrt((b[i*SR:(i+1)*SR]**2).mean())+1e-4))) for i in range(int(DUR))]
for k, v in [*lev.items(), ('music', music)]: print(k, db(v))
