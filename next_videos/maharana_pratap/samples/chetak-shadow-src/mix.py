# Percussion-first shadow-theatre mix for "Chetak": synthesized dhol, gong, woodblock, hooves, drone and reed.
import json, os, numpy as np, soundfile as sf
from scipy.signal import resample_poly, butter, sosfilt
D = os.path.dirname(os.path.abspath(__file__))
SR = 48000; EV = json.load(open(f'{D}/events.json')); DUR = EV['dur']; N = int(DUR * SR) + SR
rng = np.random.default_rng(7)
L = np.zeros(N); Rr = np.zeros(N); VOX = np.zeros(N)
def tt(d): return np.arange(int(d * SR)) / SR
def put(sig, t, v=1., pan=0., bus=None):
    i = int(t * SR); sig = sig[:max(0, N - i)]
    if bus is not None: bus[i:i + len(sig)] += sig * v; return
    L[i:i + len(sig)] += sig * v * (1 - pan) ** .5 / 1.0; Rr[i:i + len(sig)] += sig * v * (1 + pan) ** .5 / 1.0
def lp(x, f): return sosfilt(butter(2, f, 'low', fs=SR, output='sos'), x)
def hp(x, f): return sosfilt(butter(2, f, 'high', fs=SR, output='sos'), x)
def bp(x, a, b): return sosfilt(butter(2, [a, b], 'band', fs=SR, output='sos'), x)
noise = lambda d: rng.standard_normal(int(d * SR))
# ---- instruments ----
def dhol_bass(v=1):
    t = tt(.5); f = 70 + 60 * np.exp(-t * 30); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7) * v
def dhol_tik(v=1):
    t = tt(.12); return hp(noise(.12), 1800) * np.exp(-t * 45) * .5 * v
def woodblock(v=1):
    t = tt(.15); return (np.sin(2 * np.pi * 900 * t) + .5 * np.sin(2 * np.pi * 1870 * t)) * np.exp(-t * 40) * .5 * v
def gong(v=1, d=4.):
    t = tt(d); fs = [110, 162, 231, 297, 383, 470]; s = sum(np.sin(2 * np.pi * f * t * (1 + .002 * np.sin(t * 3 + i))) * np.exp(-t * (.6 + i * .25)) / (i + 1) ** .5 for i, f in enumerate(fs))
    s += hp(noise(d), 2000) * np.exp(-t * 12) * .2; return s * .35 * v
def hoof(v=1):
    t = tt(.09); return (lp(noise(.09), 900) * 2 + np.sin(2 * np.pi * 160 * t)) * np.exp(-t * 60) * .35 * v
def whoosh(v=1, d=.45):
    t = tt(d); env = np.sin(np.pi * t / d) ** 2; x = noise(d); return bp(x, 400, 3000) * env * .25 * v
def splash(v=1):
    t = tt(1.0); return (bp(noise(1.0), 600, 6000) * np.exp(-t * 4) + .3 * hp(noise(1.0), 3000) * np.exp(-t * 9)) * .3 * v
def thud(v=1):
    t = tt(.4); return (np.sin(2 * np.pi * (55 + 30 * np.exp(-t * 20)) * t) + lp(noise(.4), 300)) * np.exp(-t * 10) * .5 * v
def snuff(v=1):
    t = tt(.35); return bp(noise(.35), 300, 1500) * np.exp(-t * 12) * .3 * v
def trumpet(v=1, d=1.2):     # elephant: nasal brassy glide
    t = tt(d); f = 420 + 260 * np.sin(np.pi * t / d); ph = 2 * np.pi * np.cumsum(f) / SR
    s = sum(np.sin(ph * k) / k for k in range(1, 9)); s += .3 * bp(noise(d), 800, 3000)
    return bp(s, 300, 4000) * np.sin(np.pi * t / d) ** .5 * .18 * v
def neigh(v=1, d=1.1):
    t = tt(d); f = 700 + 250 * np.sin(t * 38) * np.exp(-t * 1.5) - 200 * t; ph = 2 * np.pi * np.cumsum(f) / SR
    s = sum(np.sin(ph * k) / k ** 1.3 for k in range(1, 6)); return bp(s, 400, 4000) * np.exp(-t * 2) * np.minimum(1, t * 20) * .2 * v
def clap(v=1):
    t = tt(.2); return bp(noise(.2), 900, 5000) * np.exp(-t * 35) * .6 * v
def reed(f0, d, v=1):        # shehnai-like reed
    t = tt(d); vib = 1 + .006 * np.sin(2 * np.pi * 5.2 * t) * np.minimum(1, t * 2); ph = 2 * np.pi * np.cumsum(f0 * vib) / SR
    s = sum(np.sin(ph * k) * (.8 ** k) for k in range(1, 10)); env = np.minimum(1, t * 6) * np.minimum(1, (d - t) * 4)
    return bp(s, 250, 5000) * env * .07 * v
# ---- events ----
for e in EV['ev']:
    ty, t, v = e['type'], e['t'], e.get('v', 1)
    if ty == 'clap': put(clap(v), t); put(clap(v * .8), t + .12)
    elif ty == 'match': put(hp(noise(.25), 2500) * np.exp(-tt(.25) * 14) * .2, t)
    elif ty == 'ignite': put(lp(noise(.6), 700) * np.exp(-tt(.6) * 5) * .35 * v, t)
    elif ty in ('rodtap',): put(woodblock(v), t)
    elif ty == 'liftoff': put(whoosh(.5 * v, .35), t)
    elif ty == 'trumpet': put(trumpet(v), t, pan=.5)
    elif ty == 'step': put(hoof(v), t, pan=-.2)
    elif ty == 'neigh': put(neigh(v), t, pan=-.2)
    elif ty == 'gong': put(gong(1.4, 5), t); put(dhol_bass(1.4), t)
    elif ty == 'whoosh': put(whoosh(v), t)
    elif ty == 'hit': put(woodblock(1.2), t, pan=.4); put(thud(.6), t, pan=.4)
    elif ty == 'splash': put(splash(v), t)
    elif ty == 'land': put(thud(.7), t)
    elif ty == 'thud': put(thud(v), t)
    elif ty == 'snuff': put(snuff(v), t)
    elif ty == 'vo':
        x, sr = sf.read(f"{D}/voices/{e['id']}.wav"); x = resample_poly(x, SR, sr); x = x / (np.abs(x).max() + 1e-9) * .8
        put(x, t, bus=VOX)
T = {k: e['t'] for e in EV['ev'] for k in [e['type']]}
# ---- score: dhol rhythm (duel + run), drone everywhere, reed lament in rest ----
bpm_t = .3
t = 4.9
while t < 15.3:
    if 8.6 <= t < 9.6: t += bpm_t; continue
    k = int(round((t - 4.9) / bpm_t)) % 8
    ramp = min(1, (t - 4.9) / 1.5)
    if k in (0, 3, 6): put(dhol_bass(.7 * ramp), t)
    if k in (2, 4, 7): put(dhol_tik(.8 * ramp), t, pan=.3)
    if k in (1, 5): put(dhol_tik(.4 * ramp), t + .15, pan=-.3)
    t += bpm_t
dt = tt(DUR); drone_env = np.clip(np.minimum((dt - .8) / 2, 1), 0, 1) * np.clip((DUR - .3 - dt) / 2.5, 0, 1)
drone = sum(np.sin(2 * np.pi * f * dt + i) * a for i, (f, a) in enumerate([(73.4, 1), (110, .6), (146.8, .5), (220, .25), (293.6, .12)]))
drone = lp(drone * (1 + .2 * np.sin(2 * np.pi * .7 * dt)), 1200) * .05 * drone_env
put(drone, 0)
# lament: D minor-ish (Bhairavi feel) phrase
notes = [(15.6, 293.6, 1.2), (16.8, 311.1, .6), (17.4, 293.6, .8), (18.2, 261.6, .6), (18.8, 233.1, 1.4), (20.2, 220, 1.0), (21.2, 293.6, 2.2)]
for st, f, d in notes: put(reed(f, d + .15), st, pan=.15)
put(gong(.6, 3), 21.2)
# ---- duck under voice, master ----
venv = np.convolve(np.abs(VOX), np.ones(int(.08 * SR)) / int(.08 * SR), 'same'); duck = 1 - .5 * np.clip(venv * 6, 0, 1)
L *= duck; Rr *= duck
L += VOX; Rr += VOX
M = np.stack([L, Rr], 1)[:int(DUR * SR)]
M = np.tanh(M / (np.abs(M).max() + 1e-9) * 1.6) * .89
os.makedirs(f'{D}/out', exist_ok=True); sf.write(f'{D}/out/mix.wav', M, SR)
print('mix', M.shape, 'peak', np.abs(M).max())
