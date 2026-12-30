"""Close-up sound for the reel: tiny clicks, tightening, and the teeth's own little noises. No music, no words.
Built from the CC0 recordings in sounds/. Also writes out/mouth.json so each tooth's mouth opens with its sounds."""
import glob, json, os
import numpy as np, soundfile as sf
from scipy.interpolate import PchipInterpolator
from scipy.signal import butter, sosfilt, resample_poly, fftconvolve
# The story is written on a 30 s clock and played in 19 s: [story second, reel second].
KNOTS = np.array([[0, 0], [2, 1.6], [4, 2.95], [4.6, 3.35], [6.8, 5.2], [7.2, 5.5], [11, 8.2], [15, 10.1], [17.5, 11.75], [17.95, 12.2], [19, 13.0], [23, 15.4], [27, 17.2], [30, 19.0]])
warp = PchipInterpolator(KNOTS[:, 0], KNOTS[:, 1]); unwarp = PchipInterpolator(KNOTS[:, 1], KNOTS[:, 0]); slope = warp.derivative()
SR, DUR = 48000, 19.0; N = int(SR*DUR); rng = np.random.default_rng(5)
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
# 0-2 s  the gap: small, sad noises
tooth(.12, 'aah', 0, [1.25, 1.0], .5); tooth(.85, 'wee', 1, [1.7, 1.35, 1.2], .42)
for t in (.45, .8, 1.35, 1.72): click(t, .16, 'ratchet3', 1.5, rng.uniform(-.4, .4))
# 2-4 s  the chain drops in
popp(2.05, .75, 1.1); run(2.12, 2.75, 30, 12, .22, .06, 'ratchet3', 1.5, 1.2); tooth(2.28, 'gaspgirl', 0, 1.2, .55); tooth(2.85, 'huh', 1, [1.25, 1.5], .5)
for i in range(10): click(2.9+.07*i, .28, 'ratchet3', 1.2+.06*i, -.6+.13*i)
tooth(3.5, 'oh', 2, 1.35, .3); run(3.75, 4.6, 14, 26, .16, .22, 'ratchet3', 1.3, 1.2)
# 4-7 s  each ring is worked over a bracket
run(4.6, 6.75, 26, 30, .2, .26, 'ratchet3', 1.15, 1.25)
for i in range(10): snap(4.75+.2*i, .62, -.6+.13*i); rub(4.62+.2*i, .14, .16)
for t, n, w, s in ((4.8, 'grunt2', 2, 1.5), (5.28, 'small', 2, 1.45), (5.62, 'grunt1', 0, 1.35), (5.86, 'huh', 1, 1.5), (6.3, 'grunt4', 2, 1.6)): tooth(t, n, w, s, .36)
snap(6.8, .5, .5)
# 7-11 s  five pulls, each one tightening
for i in range(5):
    a = 7.2+.76*i; run(a, a+.58, 16+2*i, 34+3*i, .16, .5, 'ratchet2', .95+.04*i, 1.15+.06*i); rub(a, .6, .34+.04*i, .7+.05*i, 1.3+.08*i); snap(a+.6, .55)
    tooth(a+.1, ('grunt1', 'grunt4', 'grunt2', 'grunt1', 'grunt4')[i], i % 2, 1.15+.06*i, .62)
# 11-15 s  it is working: a surprised "ooh", then content
tooth(11.2, 'ooh', 0, [1.5, 1.15, 1.4], .55); run(11.3, 13.0, 10, 12, .2, .22, 'ratchet3', 1.2, 1.2); run(13.2, 14.9, 10, 18, .2, .28, 'ratchet3', 1.2, 1.3); tooth(14.3, 'giggle9', 1, 1.25, .4)
# 15-18 s  the last pull, then a held breath
for i in range(4):
    a = 15+.625*i; run(a, a+.52, 22+5*i, 42+7*i, .22+.05*i, .5+.08*i, 'ratchet2', 1+.08*i, 1.25+.1*i); rub(a, .55, .4+.06*i, .8+.1*i, 1.4+.15*i); tooth(a+.05, ('grunt4', 'grunt1', 'aah', 'grunt1')[i], i % 2, 1.2+.09*i, .66)
tooth(17.52, 'gasp', 0, 1.35, .3)
popp(17.95, 1., .8, 'cork'); popp(17.95, .8, .95); thump(17.95, .7); snap(17.96, .6); put('accents', 18.0, fade(W['ding'], .001, .5), .34)
tooth(18.15, 'gaspgirl', 1, 1.25, .45); tooth(18.45, 'oh', 0, 1.3, .45)
# 19-23 s  laughter
popp(19.0, .6, 1.2); popp(19.08, .55, 1.4)
for i in range(34): click(19.2+rng.uniform(0, 3.2), .06, 'ratchet3', rng.uniform(1.6, 2.2), rng.uniform(-.8, .8))
for t, n, w, s, g in ((19.12, 'babylaugh', 0, 1.25, .55), (19.45, 'giggle8', 1, 1.3, .5), (20.15, 'childgiggle', 0, 1.15, .5), (20.75, 'babylaugh', 1, 1.4, .52), (21.3, 'giggle', 0, 1.35, .48), (22.35, 'babylaugh', 0, 1.32, .5)): tooth(t, n, w, s, g)
# 23-27 s  the shine runs along the row, every tooth hops
put('accents', 23.25, fade(W['chime'], .05, 1.), .3)
for i in range(10): popp(23.35+.17*i, .3, 1.5+.07*i); popp(25.2+.12*i, .3, 1.5+.07*i)
for t, n, w, s, g in ((23.4, 'small', 2, 1.4, .34), (24.0, 'excited', 0, 1.3, .44), (25.7, 'babylaugh', 0, 1.35, .48), (26.3, 'giggle8', 1, 1.35, .4)): tooth(t, n, w, s, g)
# 27-30 s  end card
popp(27.2, .7, 1.1); tooth(27.45, 'oh', 1, 1.35, .42); tooth(27.8, 'childgiggle', 0, 1.2, .46); snap(28.48, .8); put('accents', 28.52, fade(W['ding'][:int(.9*SR)], .001, .5), .28); tooth(28.7, 'babylaugh', 1, 1.35, .46); tooth(29.25, 'small', 0, 1.35, .36)
for t in (29.0, 29.2, 29.45, 29.7): click(t, .07, 'ratchet3', 1.5)
# a small dry room so everything sits in one place
ir = rng.standard_normal((int(.14*SR), 2))*np.exp(-np.arange(int(.14*SR))/SR*38)[:, None]; ir /= np.sqrt((ir**2).sum(0)); wet = np.stack([hp(fftconvolve(mixb[:, c], ir[:, c])[:N], 350) for c in (0, 1)], 1)
x = mixb+.16*wet; x = np.tanh(x*1.2); x[-400:] *= np.linspace(1, 0, 400)[:, None]; x *= .8/np.abs(x).max(); os.makedirs('out', exist_ok=True); sf.write('out/raw.wav', x, SR, subtype='PCM_16')
json.dump([[round(float(mouth[k, min(N-1, int(i/60*SR))]), 3) for k in range(3)] for i in range(int(DUR*60)+1)], open('out/mouth.json', 'w'))
json.dump([round(float(unwarp(i/60)), 4) for i in range(int(DUR*60)+1)], open('out/clock.json', 'w'))
db = lambda b: [round(float(20*np.log10(np.sqrt((b[i*SR:(i+1)*SR]**2).mean())+1e-4))) for i in range(int(DUR))]
for k, v in lev.items(): print(k, db(v))
