"""Three layers for every second of the reel: tooth sounds, physics sounds, music arc. All synthesised, no speech."""
import os, wave
import numpy as np
from scipy.signal import lfilter, butter, sosfilt
SR, DUR = 48000, 30.0; N = int(SR*DUR); rng = np.random.default_rng(3)
music, phys, tooth = (np.zeros((N, 2)) for _ in range(3))
tt = lambda d: np.arange(int(d*SR))/SR
cyc = lambda f: 2*np.pi*np.cumsum(f)/SR
hz = lambda m: 440*2**((m-69)/12)
def fade(x, a=.005, r=.02):
    x = np.array(x, float); n, m = max(1, int(a*SR)), max(1, int(r*SR)); x[:n] *= np.linspace(0, 1, n); x[-m:] *= np.linspace(1, 0, m); return x
def put(bus, at, x, g=1., pan=0.):
    i = int(at*SR); x = x[:max(0, N-i)]; bus[i:i+len(x), 0] += x*g*np.sqrt((1-pan)/2)*1.414; bus[i:i+len(x), 1] += x*g*np.sqrt((1+pan)/2)*1.414
def band(x, lo, hi): return sosfilt(butter(2, [lo, hi], 'band', fs=SR, output='sos'), x)
def noise(d, lo, hi): x = band(rng.standard_normal(int(d*SR)), lo, hi); return x/np.abs(x).max()
# ---------- layer 1: tooth sounds (small creature voice, never words) ----------
def voice(pitch, d, form=((700, 1.), (1500, .5), (3200, .2)), env=None, breath=.06, vib=(6.5, .02)):
    t = tt(d); k = t/d; f = np.interp(k, np.linspace(0, 1, len(pitch)), pitch)*(1+vib[1]*np.sin(2*np.pi*vib[0]*t)); ph = cyc(f)
    src = sum(np.sin(h*ph)/h**1.1 for h in range(1, 12))+breath*8*rng.standard_normal(len(t)); y = np.zeros(len(t))
    for fc, g in form: r = np.exp(-np.pi*fc*.16/SR); y += g*lfilter([1-r], [1, -2*r*np.cos(2*np.pi*fc/SR), r*r], src)
    e = np.interp(k, np.linspace(0, 1, len(env)), env) if env is not None else np.sin(np.pi*k)**.6; y = y*e; return fade(y/np.abs(y).max())
OO, AH, EE, MM = ((380, 1.), (900, .35), (2600, .1)), ((850, 1.), (1500, .6), (3000, .2)), ((420, .8), (2500, .7), (3400, .3)), ((300, 1.), (700, .2), (2300, .05))
whimper = lambda p=1: voice(np.array([620, 760, 690, 600, 520])*p, .62, OO, [0, 1, .7, .8, 0], vib=(9, .045))
sniff = lambda: fade(noise(.16, 1800, 6500)*np.interp(tt(.16)/.16, [0, .6, 1], [0, 1, 0]))
gasp = lambda p=1: fade(.55*voice(np.array([520, 780, 980])*p, .3, AH, [0, .5, 1, .2], breath=.5)+.5*noise(.3, 1200, 5200)*np.interp(tt(.3)/.3, [0, .7, 1], [0, 1, 0]))
squeak = lambda p=1: voice(np.array([900, 1350, 1150])*p, .16, EE, [0, 1, .8, 0])
strain = lambda p=1, d=.7: voice(np.array([430, 470, 520, 500])*p, d, MM, [0, .8, 1, .9, 0], breath=.12, vib=(24, .05))
gulp = lambda: fade(np.concatenate([.7*np.sin(cyc(np.linspace(420, 150, int(.09*SR))))*np.hanning(int(.09*SR)), np.zeros(int(.03*SR)), np.sin(cyc(np.linspace(170, 420, int(.1*SR))))*np.hanning(int(.1*SR))]))
def hum(ms, p=1, step=.28): return np.concatenate([voice(np.array([hz(m)*.98, hz(m), hz(m)])*p, step, MM, [0, 1, .9, .3], breath=.03) for m in ms])
def giggle(p=1, n=5): return np.concatenate([np.concatenate([voice(np.array([880, 1050, 760])*p*(1+.05*np.sin(i*2)), .095, AH, [0, 1, .3, 0], breath=.15)*(1-.08*i), np.zeros(int(.035*SR))]) for i in range(n)])
cheer = lambda p=1: voice(np.array([700, 1050, 1250, 1180, 900])*p, .65, EE, [0, .9, 1, .8, 0], vib=(8, .03))
sigh = lambda p=1: voice(np.array([760, 700, 560, 440])*p, .75, AH, [0, 1, .6, 0], breath=.35)
# ---------- layer 2: physics ----------
def popp(f=420, d=.12): t = tt(d); return fade(np.sin(cyc(f*(1+1.7*t/d)))*np.exp(-24*t), .001)
def boing(f=200, d=.55): t = tt(d); return fade(np.sin(cyc(f*(1+.4*t/d)+50*np.sin(2*np.pi*15*t)*np.exp(-5*t)))*np.exp(-5.5*t))
def click(): t = tt(.08); return fade(noise(.08, 2200, 9000)*np.exp(-120*t)+.8*np.sin(2*np.pi*2100*t)*np.exp(-70*t)+.6*np.sin(2*np.pi*310*t)*np.exp(-50*t), .0005)
def creak(d=.8, f0=120, f1=260): # stick-slip: a train of little rubber ticks that speeds up with tension
    n = int(d*SR); imp = np.zeros(n); ph = cyc(np.linspace(26, 78, n)*(1+.15*np.sin(np.linspace(0, 9, n)))); hits = np.nonzero(np.diff(np.floor(ph/(2*np.pi))) > 0)[0]; imp[hits] = rng.uniform(.5, 1, len(hits)); y = np.zeros(n)
    for fc, g in ((f0*3.1, 1), (f1*3.4, .8), (1650, .45), (2700, .25)): r = np.exp(-np.pi*fc*.07/SR); y += g*lfilter([1-r], [1, -2*r*np.cos(2*np.pi*fc/SR), r*r], imp)
    return fade(y/np.abs(y).max()*np.sin(np.pi*np.linspace(0, 1, n))**.5, .02, .05)
def bell(m, d=1., k=5): t = tt(d); f = hz(m); return fade((np.sin(2*np.pi*f*t)+.4*np.sin(2*np.pi*2.76*f*t)*np.exp(-5*t)+.2*np.sin(2*np.pi*5.4*f*t)*np.exp(-9*t))*np.exp(-k*t), .001)
def heart(): t = tt(.32); return fade(np.sin(cyc(48+40*np.exp(-24*t)))*np.exp(-10*t)+.25*np.sin(cyc(96+60*np.exp(-24*t)))*np.exp(-16*t), .003)
def drip(): t = tt(.1); return fade(np.sin(cyc(900+1500*t/.1))*np.exp(-38*t), .001)
def tremble(d=.4): t = tt(d); return fade(noise(d, 900, 3200)*(.5+.5*np.sign(np.sin(2*np.pi*27*t)))*.6*np.sin(np.pi*t/d))
def sparkle(at, d, g, n=12, lo=88, hi=105):
    for i in range(n): put(phys, at+d*i/n+rng.uniform(0, .02), bell(int(rng.choice([m for m in range(lo, hi) if m % 12 in (0, 2, 4, 7, 9)])), .5, 9), g*rng.uniform(.5, 1), rng.uniform(-.7, .7))
# ---------- layer 3: instruments ----------
def pluck(m, d=.5): t = tt(d); f = hz(m); return fade(sum(np.sin(2*np.pi*f*h*t)*np.exp(-(7+4*h)*t)/h for h in range(1, 7)), .002)
def piano(m, d=1.8): t = tt(d); f = hz(m); return fade(sum(np.sin(2*np.pi*f*h*(1+.0004*h*h)*t)*np.exp(-(1.6+.9*h)*t)/h**1.35 for h in range(1, 9)), .003)
def strings(ms, d, trem=0., a=.4): 
    t = tt(d); y = np.zeros(len(t))
    for m in ms:
        for det in (-.06, 0, .07): f = hz(m+det); y += sum(np.sin(2*np.pi*f*h*t+h*det*40+.12*h*np.sin(2*np.pi*5.2*t+m))/h**1.25 for h in range(1, 9))
    y *= 1-trem*(.5+.5*np.sin(2*np.pi*12*t)); return fade(y/len(ms)/3, a, .3)
def bass(m, d=.45): t = tt(d); f = hz(m); return fade((np.sin(2*np.pi*f*t)+.35*np.sin(4*np.pi*f*t))*np.exp(-3*t), .005, .04)
def kick(): t = tt(.24); return fade(np.sin(cyc(48+95*np.exp(-32*t)))*np.exp(-13*t), .001)
def hat(): return fade(noise(.05, 7000, 14000)*np.exp(-75*tt(.05)), .001)
def clap(): return fade(noise(.15, 1100, 5200)*np.exp(-27*tt(.15)), .001)
def pl(bus, seq, at, step, g, ins, pan=0):
    for i, m in enumerate(seq):
        if m: put(bus, at+i*step, ins(m), g, pan+.25*(-1)**i)
# 0-2 soft piano, 0-8 curious plucks (120 bpm, so beats land on the cuts)
pl(music, [69, 64, 60, 64], 0, .5, .3, piano)
pl(music, [None, None, 57, None, 60, None, 59, None], 0, .25, .22, pluck)
pl(music, [57, 64, None, 69, 68, None, 64, None, 57, 65, None, 69, 71, None, 72, 71], 2, .25, .36, pluck)
pl(music, [57, 64, None, 69, 68, None, 64, 63, 62, 65, 69, None, 68, 65, 62, 59], 4, .25, .3, pluck); pl(music, [57, 60, 64, 60], 7, .25, .22, pluck)
for b in range(2, 8): put(music, b, bass([45, 41, 45, 40, 38, 40][b-2]), .26)
# 8-17.5 tension, entering quietly under the instrument at 6
put(music, 5.8, strings([45, 57], 2.4, .5, 1.6), .16)
for at, d, ms, g in ((8, 1.6, [45, 57, 60], .24), (9.5, 1.6, [44, 56, 62], .26), (11, 2.1, [41, 57, 60, 65], .2), (13, 2.1, [43, 59, 62, 67], .2), (15, 1.35, [45, 57, 64, 69], .24), (16.2, 1.4, [47, 59, 65, 71], .3)): put(music, at, strings(ms, d, .45 if at < 11 or at >= 15 else .1), g)
pl(music, [65, 69, 72, 77, 76, 72, 69, 72, 67, 71, 74, 79, 78, 74, 71, 74], 11, .25, .24, piano)
for i in range(20): put(music, 15+i*.125, pluck(57+i//2, .2), .09+.008*i, .3*(-1)**i)
# 18-25 hope, 25-30 joy
ch = [(48, [60, 64, 67, 72]), (43, [59, 62, 67, 71]), (45, [60, 64, 69, 72]), (41, [60, 65, 69, 72])]
tune = [79, None, 76, 79, 84, None, 83, 79, 78, None, 74, 79, 83, None, 79, 74, 76, None, 72, 76, 81, None, 79, 76, 77, 76, 77, 79, 81, 79, 77, 74]
put(music, 17.97, strings([60, 64, 67, 72], 1.3, 0, .05), .26); pl(music, [72, 76, 79, 84], 18, .25, .28, piano)
for k in range(38):  # quarter notes from 19 s
    at = 19+k*.5; root, tri = ch[(k//4) % 4]; joy = at >= 25
    if at >= 28.4: break
    if k % 4 == 0: put(music, at, strings(tri, 2.1, 0, .15), .2 if not joy else .26)
    put(music, at, bass(root, .45), .3); put(music, at, kick(), .42 if not joy else .55); put(music, at+.25, hat(), .1, .3)
    if k % 2: put(music, at, clap(), .13 if not joy else .19)
    for h in range(2):
        m = tune[(2*k+h) % 32]
        if m: put(music, at+.25*h, pluck(m), .3 if not joy else .36, -.15+.3*h)
    put(music, at+.25, piano(tri[k % 4], .7), .16, .35)
    if joy: put(music, at+.375, bell(tri[(k+2) % 4]+24, .4, 10), .045, -.4); put(music, at+.125, hat(), .05, -.3)
pl(music, [79, 76, 72, 67], 28.5, .25, .26, pluck); 
for m in (48, 60, 64, 69): put(music, 29.35, piano(m, .65), .2)
music[int(17.52*SR):int(17.95*SR)] *= np.linspace(1, 0, int(17.95*SR)-int(17.52*SR))[:, None]**4
# ---------- cues ----------
V = lambda at, x, g=.5, pan=0: put(tooth, at, x, g, pan); Q = lambda at, x, g=.5, pan=0: put(phys, at, x, g, pan)
V(.15, whimper(), .55, -.3); V(.9, sniff(), .3, .3); V(1.1, whimper(1.18), .5, .3); V(1.75, sniff(), .25, -.3)
Q(.03, popp(240, .16), .6); Q(.62, drip(), .3, -.3); Q(1.3, drip(), .28, .3); Q(1.72, drip(), .25, -.2)
Q(2.08, popp(330, .15), .9); sparkle(2.15, .6, .14); Q(2.25, boing(170), .35); V(2.3, gasp(), .55, -.25); V(2.5, gasp(1.2), .5, .3); V(3.2, voice(np.array([520, 560, 820]), .42, OO, [0, 1, .8, 0]), .4, -.1)
for i in range(10): Q(2.9+i*.07, popp(420+40*i, .07), .28, -.6+.13*i)
V(3.7, squeak(.8), .22, .3); Q(4.08, click(), .3, .5); Q(4.2, creak(.55), .4); V(4.3, gulp(), .5)
for i in range(10): Q(4.75+.2*i, click(), .6, -.7+.15*i); Q(4.77+.2*i, popp(520+35*i, .06), .22, -.7+.15*i); V(4.83+.2*i, squeak(.85+.06*(i % 4)), .2, -.7+.15*i)
Q(4.9, creak(1.0), .3, -.3); Q(5.9, creak(.95, 135, 290), .32, .3); V(6.75, sigh(1.1), .3); Q(6.75, tremble(), .14)
for i in range(5):
    a = 7.2+i*.76; Q(a, creak(.7, 110+14*i, 230+26*i), .5, .15*(-1)**i); V(a+.12, strain(1+.06*i, .52), .36, -.3 if i % 2 else .3); Q(a+.42, popp(200+20*i, .08), .2)
for i in range(8): Q(7.1+i*.5, heart(), .55)
V(9.05, gulp(), .5, .2); V(10.6, gulp(), .45, -.2)
Q(11.05, popp(420), .4); sparkle(11.1, .7, .1); V(11.35, hum([72, 76, 79], 1), .3, -.25); V(12.5, hum([77, 76, 79], 1), .3, .25); V(13.5, giggle(1, 3), .3, -.2); V(14.2, hum([79, 81, 84], 1), .32, .2)
for a in (11.9, 12.7, 13.3, 14.0, 14.6): Q(a, creak(.4, 100, 160), .16); Q(a+.2, bell(91, .6, 8), .1, .3)
for i in range(4): Q(15.02+i*.62, creak(.6, 140+24*i, 290+40*i), .4+.06*i)
for a in (15.0, 15.5, 16.0, 16.4, 16.75, 17.05, 17.3): Q(a, heart(), .6)
V(15.3, gasp(1.05), .35, .2); V(16.0, strain(1.15, .55), .36, -.25); V(16.6, strain(1.3, .5), .4, .25); V(17.1, strain(1.5, .42), .45)
Q(17.95, popp(260, .2), 1.15); Q(17.96, kick(), .7); Q(17.96, click(), .5)
for i, m in enumerate((84, 88, 91, 96, 100)): Q(18.0+i*.055, bell(m), .22, -.4+.2*i)
V(18.12, gasp(1.15), .45, -.2); V(18.4, cheer(1.0), .3, .2); sparkle(18.3, .6, .09)
for s, p in ((19.0, -.6), (19.09, .6)): Q(s, popp(180, .14), .9, p); Q(s, fade(noise(.22, 900, 6000)*np.exp(-22*tt(.22)), .001), .5, p)
for i in range(26): Q(19.25+rng.uniform(0, 3.4), fade(noise(.03, 3500, 9000)*np.exp(-150*tt(.03)), .001), .1, rng.uniform(-.8, .8))
V(19.15, giggle(1), .48, -.3); V(19.8, giggle(1.15), .42, .3); V(20.7, cheer(1.1), .32); V(21.3, giggle(1.08, 4), .4, -.2); V(22.1, giggle(1.2, 5), .38, .25); V(22.75, hum([84], 1, .2), .2)
for a in (20.0, 20.98, 21.96): Q(a, boing(230, .35), .24); Q(a+.5, popp(480), .22)
for i in range(18): Q(23.3+i*.105, bell(84+[0, 2, 4, 7, 9][i % 5]+12*(i//9), .6, 8), .13, -.8+1.6*i/17)
for i in range(10): Q(23.35+i*.17, boing(240+22*i, .22), .13, -.7+.15*i); Q(25.2+i*.12, popp(400+45*i, .08), .26, -.7+.15*i)
V(23.5, cheer(1), .36, -.3); V(24.1, cheer(1.2), .34, .3); V(25.25, cheer(1.1), .4); V(25.9, giggle(1.1, 5), .38, -.2); V(26.4, cheer(1.25), .3, .3); sparkle(26.2, .7, .1)
Q(27.2, popp(300, .16), .8); Q(27.24, boing(210, .5), .3); V(27.5, giggle(1.05, 4), .34, -.2); Q(28.0, popp(520), .2); V(28.1, hum([79, 84], 1, .2), .3, .2); Q(28.48, click(), .7); sparkle(28.55, .5, .13); V(28.75, giggle(1.12, 3), .32, .1)
Q(29.3, bell(88, .7), .12); V(29.3, sigh(1.25), .24); Q(29.75, popp(300, .14), .3)
x = music*.62+phys*.72+tooth*.62
duck = np.convolve(np.abs(phys+tooth).max(1), np.ones(2400)/2400, 'same'); x -= music*.62*(np.clip(duck*1.6, 0, .4))[:, None]   # music gives way to the cues
x = np.tanh(x*1.15); x[-300:] *= np.linspace(1, 0, 300)[:, None]; x *= .75/np.abs(x).max()
os.makedirs('out', exist_ok=True)
with wave.open('out/raw.wav', 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x*32767).astype('<i2').tobytes())
lv = lambda b: [round(float(20*np.log10(np.sqrt((b[i*SR:(i+1)*SR]**2).mean())+1e-9))) for i in range(30)]
print('music', lv(music*.62)); print('physics', lv(phys*.72)); print('tooth', lv(tooth*.62))
