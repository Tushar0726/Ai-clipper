"""Synthesises the reel's music and ASMR cues (no samples, no vocals) to out/audio.wav."""
import os, wave
import numpy as np
SR, DUR, BPM = 48000, 30.0, 116.0   # 116 BPM = exactly 58 beats in 30 s
N, B = int(SR*DUR), 60/BPM
rng = np.random.default_rng(7)
music, fx = np.zeros((N, 2)), np.zeros((N, 2))
tt = lambda d: np.arange(int(d*SR))/SR
def put(bus, at, x, g=1.0, pan=0.0):
    i = int(at*SR); x = x[:max(0, N-i)]
    bus[i:i+len(x), 0] += x*g*np.sqrt((1-pan)/2)*1.414; bus[i:i+len(x), 1] += x*g*np.sqrt((1+pan)/2)*1.414
def fade(x, a=.004, r=.01):
    n, m = max(1, int(a*SR)), max(1, int(r*SR)); x = x.copy(); x[:n] *= np.linspace(0, 1, n); x[-m:] *= np.linspace(1, 0, m); return x
def sweep(f): return 2*np.pi*np.cumsum(f)/SR
def noise(d, lo, hi):
    n = int(d*SR); X = np.fft.rfft(rng.standard_normal(n)); f = np.fft.rfftfreq(n, 1/SR)
    X *= 1/(1+(lo/np.maximum(f, 1))**4)/(1+(f/hi)**4); x = np.fft.irfft(X, n); return x/np.abs(x).max()
hz = lambda m: 440*2**((m-69)/12)
def marimba(m, d=.6): t = tt(d); f = hz(m); return fade(np.sin(2*np.pi*f*t)*np.exp(-6*t)+.35*np.sin(2*np.pi*4*f*t)*np.exp(-22*t))
def bell(m, d=1.2, k=4): t = tt(d); f = hz(m); return fade((np.sin(2*np.pi*f*t)+.4*np.sin(2*np.pi*2.76*f*t)*np.exp(-5*t)+.2*np.sin(2*np.pi*5.4*f*t)*np.exp(-9*t))*np.exp(-k*t))
def piano(m, d=1.6): t = tt(d); f = hz(m); return fade(sum(np.sin(2*np.pi*f*h*t)*np.exp(-(2+h)*t)/h**1.4 for h in range(1, 7)))
def bass(m, d): t = tt(d); f = hz(m); return fade((np.sin(2*np.pi*f*t)+.3*np.sin(4*np.pi*f*t))*np.exp(-2.5*t), .006, .03)
def pad(ms, d): t = tt(d); return fade(sum(np.sin(2*np.pi*hz(m)*t+p)+.5*np.sin(2*np.pi*hz(m)*1.004*t) for p, m in enumerate(ms)), .12, .25)/len(ms)
def kick(): t = tt(.22); return fade(np.sin(sweep(48+90*np.exp(-32*t)))*np.exp(-15*t), .001)
def hat(): t = tt(.05); return fade(noise(.05, 7000, 14000)*np.exp(-80*t), .001)
def clap(): t = tt(.14); return fade(noise(.14, 1100, 5200)*np.exp(-30*t), .001)
# cues
def pop(f=420, d=.11): t = tt(d); return fade(np.sin(sweep(f*(1+1.6*t/d)))*np.exp(-26*t), .002)
def whoosh(d=.35): t = tt(d); return noise(d, 350, 4200)*np.sin(np.pi*t/d)**2
def boing(f=210, d=.5): t = tt(d); return fade(np.sin(sweep(f*(1+.5*t/d)+45*np.sin(2*np.pi*17*t)*np.exp(-5*t)))*np.exp(-6*t))
def click(): t = tt(.07); return fade(noise(.07, 2200, 9000)*np.exp(-130*t)+.7*np.sin(2*np.pi*2300*t)*np.exp(-75*t)+.6*np.sin(2*np.pi*330*t)*np.exp(-55*t), .0005)
def stretch(d=.7, f0=130, f1=330):
    t = tt(d); f = f0+(f1-f0)*(t/d)**1.5; g = .55+.45*np.sign(np.sin(sweep(18+34*t/d)))*.7   # stick-slip creak
    return fade((np.sin(sweep(f))+.4*np.sin(sweep(2.02*f))+.35*noise(d, 500, 2600))*np.convolve(g, np.ones(200)/200, 'same')*np.sin(np.pi*np.minimum(1, t/d*1.05))**.6, .02, .05)
def squeak(d=.22, f=900): t = tt(d); return fade(np.sin(sweep(f*(1+.45*np.sin(np.pi*t/d))))*np.sin(np.pi*t/d))
def heart(): t = tt(.3); return fade(np.sin(sweep(46+34*np.exp(-22*t)))*np.exp(-11*t), .003)
def tick(f=2600): t = tt(.03); return fade(np.sin(2*np.pi*f*t)*np.exp(-190*t)+.4*noise(.03, 3000, 9000)*np.exp(-220*t), .0005)
def shimmer(at, d, g, lo=84, hi=103, n=16):
    for i in range(n): put(fx, at+d*i/n+rng.uniform(0, .015), bell(int(rng.integers(lo, hi)), .5, 9), g*rng.uniform(.5, 1), rng.uniform(-.7, .7))
def arp(at, ms, step, g):
    for i, m in enumerate(ms): put(fx, at+i*step, bell(m), g, -.4+.8*i/max(1, len(ms)-1))

# ---- music: C major, C-G-Am-F, enters on the question at 1 s ----
def level(t): return np.interp(t, [0, .95, 1.05, 2, 2.2, 4.8, 5.2, 14, 18.9, 19.05, 19.95, 20.1, 21, 21.12, 23.5, 26, 26.2, 27, 27.1, 29, 29.4, 30],
                                  [0, 0, .75, .75, .42, .42, 1, .9, .9, .25, .25, .5, .85, 1.15, 1, .95, .5, .5, 1, 1, .7, .0])
chords = [(48, [60, 64, 67]), (43, [59, 62, 67]), (45, [57, 60, 64]), (41, [57, 60, 65])]
tune = [76, None, 79, 76, None, 72, 74, None, 74, None, 79, 74, None, 71, 74, None, 72, None, 76, 72, None, 69, 72, None, 69, 72, 77, None, 76, 74, 72, 74]
for b in range(58):
    at = b*B; bs, ch = chords[(b//4) % 4]; full = 5 <= at < 19 or 21 <= at < 26 or 27 <= at < 29.2; soft = 2 <= at < 5 or 26 <= at < 27
    if at < 1: continue
    if b % 4 == 0 or b == 2: put(music, at, pad(ch, B*(4-b % 4)), .11)
    if not soft and at < 29.2:
        put(music, at, kick(), .5 if full else .3)
        if b % 2 and full: put(music, at, clap(), .17)
        put(music, at+B/2, hat(), .13, .3)
        if full: put(music, at+B/4, hat(), .06, -.3); put(music, at+3*B/4, hat(), .06, -.3)
    if at < 29.4: put(music, at, bass(bs, B*.95), .3 if not soft else .15)
    for h in range(2):
        m = tune[(b*2+h) % 32]
        if m and at < 29.2: put(music, at+h*B/2, marimba(m-(12 if soft else 0)), .22, -.15+.3*h)
    if full: put(music, at+B/2, marimba(ch[b % 3]+12, .3), .09, .4)
for m in (60, 64, 67, 72): put(music, 29.48, piano(m, .52), .2)
music *= level(np.arange(N)/SR)[:, None]

# ---- ASMR cues, timed to the animation ----
put(fx, 0, whoosh(.26), .55); put(fx, .13, pop(300, .16), .8); t = tt(.16); put(fx, .42, fade(np.sin(sweep(900*np.exp(-9*t)+120))*(.6+.4*np.sin(2*np.pi*55*t))), .22); put(fx, .6, pop(520), .4)
put(fx, 1.04, boing(), .5)
t = tt(.95); put(fx, 2.05, fade(sum(np.sin(2*np.pi*hz(69)*h*t+.05*h*np.sin(2*np.pi*5.5*t))/h for h in range(1, 8)), .16, .3), .11)
for j in range(6): put(fx, 3.1+j*.13, bell(96+[0, 4, 7, 12, 7, 12][j], .5, 9), .16, -.7+.28*j)
t = tt(.8); put(fx, 4.03, fade(np.sin(sweep(170+60*np.sin(2*np.pi*13*t)*np.exp(-3*t)))*np.exp(-4*t)), .4)
put(fx, 5.0, whoosh(.3), .5); put(fx, 5.2, boing(150, .4), .3); shimmer(5.22, .5, .13)
for j in range(13): put(fx, 6.1+j*.06, pop(380+38*j, .07), .34, -.6+.1*j)
put(fx, 7.05, stretch(.9), .3)
for a, d in ((8.12, .24), (18.42, .133)):
    for j in range(4): put(fx, a+j*d, click(), .75, -.5+.33*j); put(fx, a+j*d+.01, pop(600+60*j, .06), .25)
put(fx, 9.0, stretch(1.0, 90, 150), .24); put(fx, 10.0, stretch(.9, 110, 135), .2)
for a, n, g in ((11.0, 10, .3), (20.0, 8, .26)):
    for j in range(n): put(fx, a+j*(.98/n), tick(2600 if j % 2 else 2100), g+.012*j, .3*(-1)**j)
for a in (11.05, 11.4, 11.7, 20.05, 20.42, 20.75): put(fx, a, whoosh(.24), .3)
shimmer(12.05, .85, .14, n=24)
t = tt(.14); put(fx, 13.14, fade(np.sin(sweep(1500+900*np.sin(2*np.pi*70*t)))*np.exp(-20*t)), .22); put(fx, 13.1, pop(460, .12), .55); arp(13.2, [84, 88, 91], .05, .16)
put(fx, 14.0, whoosh(.22), .4); put(fx, 14.1, pop(350), .35); put(fx, 14.84, whoosh(.16), .3)
for j, a in enumerate((15.05, 15.25, 15.45)): put(fx, a, squeak(.17, 700+90*j), .17)
arp(16.35, [79, 84, 88], .08, .2)
for j in range(3): put(fx, 16.05+j*.385, pop(500+80*j), .25)
t = tt(.8); put(fx, 17.05, fade(np.sin(sweep(200-90*t+35*np.sin(2*np.pi*9*t)))*np.exp(-2.2*t)), .3); put(fx, 17.32, pop(420), .3)
put(fx, 18.1, whoosh(.2), .4); put(fx, 18.13, pop(260), .45); arp(18.82, [88, 91, 96], .04, .15)
put(fx, 19.02, pop(240, .16), .6); t = tt(.6); put(fx, 19.05, fade((np.sin(2*np.pi*392*t)+.4*np.sin(2*np.pi*784*t))*np.exp(-5*t), .01), .3)
for a in (20.04, 20.54): put(fx, a, heart(), .85); put(fx, a+.15, heart(), .55)
put(fx, 21.1, pop(320, .18), .9); put(fx, 21.08, whoosh(.45), .45); put(fx, 21.1, kick(), .7); arp(21.13, [72, 76, 79, 84, 88, 91, 96], .055, .24); shimmer(21.3, .6, .1)
for j in range(6): put(fx, 22.1+j*.08, pop(420+50*j, .08), .28, -.6+.24*j)
put(fx, 23.05, pop(380), .4); arp(23.1, [79, 86], .09, .24)
put(fx, 24.02, whoosh(.2), .35); put(fx, 24.2, bell(88), .32); put(fx, 24.2, bell(83), .2)
for j in range(3): put(fx, 25.05+.27*j, pop(400+110*j, .12), .6, -.5+.5*j)
for j, m in enumerate((72, 76, 79)): put(fx, 26.05+.2*j, piano(m), .28)
arp(27.03, [84, 91], .08, .3); put(fx, 27.0, pop(450), .4)
put(fx, 28.1, boing(260, .4), .45); put(fx, 28.25, pop(620), .25)
arp(29.04, [84, 79], .1, .16); put(fx, 29.62, pop(300, .16), .6)

mix = np.tanh((music*.62+fx*.95)*1.0)
mix[-240:] *= np.linspace(1, 0, 240)[:, None]
mix *= .7/np.abs(mix).max()
os.makedirs('out', exist_ok=True)
with wave.open('out/raw.wav', 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix*32767).astype('<i2').tobytes())
