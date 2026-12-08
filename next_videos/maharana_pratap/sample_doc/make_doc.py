"""Documentary-style sample: animated Mewar map -> depth-parallax shots, lower thirds, subtitles, narration, music.
usage: python3 make_doc.py [--still t1,t2,...]"""
import os, sys, json, math, subprocess, numpy as np, cv2, soundfile as sf
from PIL import Image, ImageDraw, ImageFont
from scipy.signal import resample_poly, butter, sosfilt
HERE = os.path.dirname(os.path.abspath(__file__)); MPD = os.path.dirname(HERE)
sys.path.insert(0, f'{MPD}/sample15'); import anim20 as A
FF = os.path.abspath(f'{MPD}/../../studio/bin/ffmpeg'); FONTS = os.path.abspath(f'{MPD}/../../bharat_itihaas/assets/fonts')
MUSIC = os.path.abspath(f'{MPD}/../../bharat_itihaas/assets/music/Heroic_Age.mp3')
W, H, FPS = 1920, 1080, 24
rng = np.random.default_rng(5)
F = lambda n, s: ImageFont.truetype(f'{FONTS}/{n}', s)
ss = lambda x: (lambda y: y * y * (3 - 2 * y))(min(1, max(0, x)))
seg = lambda t, a, b: min(1, max(0, (t - a) / (b - a)))
DUR = json.load(open(f'{HERE}/voices/dur.json'))

# ---------------- timeline ----------------
VO = [('D1', .6, 'April 1576. Raja Man Singh ki Mughal sena, Ajmer se Mewar ki ore nikli.'),
      ('D2', 8.3, 'Haldighati ke sankare darre mein, Maharana Pratap unka intezaar kar rahe the.'),
      ('D3', 14.7, '18 June ki subah, yuddh shuru hua.'),
      ('D4', 18.5, 'Kehte hain, ghayal Chetak apne swami ko ranbhoomi se bahar le gaya.'),
      ('D5', 24.4, 'Aaj bhi Haldighati mein Chetak ki samadhi, us wafadari ki gawah hai.')]
SHOTS = [  # key, t0, t1, fx, camera
    ('p12_a', 8.0, 14.4, 'dust', 'pan'),
    ('p13_b', 14.4, 18.3, 'dust', 'push'),
    ('p28_a', 18.3, 24.1, 'sun', 'track'),
    ('p15_d', 24.1, 31.0, 'none', 'rise')]
LOWER = [('HALDIGHATI', 'Rajsamand, Rajasthan', 9.2, 13.6), ('18 JUNE 1576', 'Battle of Haldighati', 15.0, 18.0), ('CHETAK', "Maharana Pratap's horse", 19.4, 23.4)]
TOTAL = 31.0

# ---------------- map ----------------
MW, MH = 2880, 1620
LON0, LON1, LAT0, LAT1 = 71.8, 76.5, 24.3, 26.7
def P(lat, lon): return ((lon - LON0) / (LON1 - LON0) * MW, (LAT1 - lat) / (LAT1 - LAT0) * MH)
CITY = {'Ajmer': (26.45, 74.64), 'Mandalgarh': (25.20, 75.07), 'Molela': (24.93, 73.81), 'Haldighati': (24.89, 73.70), 'Gogunda': (24.75, 73.53),
        'Kumbhalgarh': (25.15, 73.59), 'Udaipur': (24.58, 73.71), 'Chittorgarh': (24.88, 74.62)}
INK = (58, 40, 26); RED = (150, 30, 24); SAF = (214, 120, 20)
def map_base():
    r = np.random.default_rng(2)
    n = cv2.resize(r.standard_normal((MH // 16, MW // 16)).astype(np.float32), (MW, MH), interpolation=cv2.INTER_CUBIC)
    f = r.standard_normal((MH, MW)).astype(np.float32)
    yy, xx = np.mgrid[0:MH, 0:MW]; rr = np.hypot((xx - MW / 2) / (MW / 2), (yy - MH / 2) / (MH / 2))
    base = np.array([226, 208, 168], np.float32) * (1 + .025 * n + .008 * f)[..., None] * (1 - .35 * np.clip(rr - .55, 0, 1) ** 1.3)[..., None]
    im = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    # graticule
    for lon in np.arange(72, 76.6, .5):
        x, _ = P(25, lon); d.line((x, 0, x, MH), fill=(170, 150, 115), width=1)
        if abs(lon - round(lon)) < .01: d.text((x + 6, MH - 40), f'{int(lon)}°E', font=F('Cormorant.ttf', 26), fill=(130, 105, 75))
    for lat in np.arange(24.5, 26.7, .5):
        _, y = P(lat, 72); d.line((0, y, MW, y), fill=(170, 150, 115), width=1)
        if abs(lat - round(lat)) < .01: d.text((12, y + 4), f'{int(lat)}°N', font=F('Cormorant.ttf', 26), fill=(130, 105, 75))
    # Aravalli hills along a SW-NE band
    for k in range(420):
        u = r.random(); v = r.normal(0, .16)
        lat = 24.35 + u * 2.35 + v * .3; lon = 73.15 + u * 1.65 - v * .55
        x, y = P(lat, lon); s = r.uniform(10, 20)
        d.line((x - s, y + s * .5, x, y - s * .5, x + s, y + s * .5), fill=(140, 110, 75), width=2)
    x, y = P(25.65, 73.45); lab = F('Cormorant.ttf', 40)
    txt = Image.new('RGBA', (520, 70), (0, 0, 0, 0)); ImageDraw.Draw(txt).text((0, 0), 'A R A V A L L I   H I L L S', font=lab, fill=(110, 82, 52, 255))
    im.paste(txt.rotate(56, expand=True, resample=Image.BICUBIC), (int(x) - 200, int(y) - 260), txt.rotate(56, expand=True, resample=Image.BICUBIC))
    # cartouche
    d.rectangle((60, 60, 760, 230), fill=(236, 222, 190), outline=INK, width=4); d.rectangle((74, 74, 746, 216), outline=INK, width=1)
    d.text((100, 84), 'MEWAR', font=F('Cinzel.ttf', 78), fill=INK); d.text((104, 172), 'Rajputana, 1576', font=F('Cormorant.ttf', 36), fill=(110, 80, 50))
    # compass
    cx, cy = MW - 170, 190
    d.polygon([(cx, cy - 90), (cx + 18, cy), (cx, cy + 90), (cx - 18, cy)], outline=INK, fill=(236, 222, 190)); d.polygon([(cx, cy - 90), (cx + 18, cy), (cx - 18, cy)], fill=INK)
    d.text((cx - 12, cy - 140), 'N', font=F('Cinzel.ttf', 40), fill=INK)
    return im
BASE = None
def poly_part(pts, u):
    seglen = [math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]; L = sum(seglen) * u; out = [pts[0]]
    for i, s in enumerate(seglen):
        if L >= s: out.append(pts[i + 1]); L -= s
        else: a = L / s; out.append((pts[i][0] + (pts[i + 1][0] - pts[i][0]) * a, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * a)); break
    return out
def dashed(d, pts, col, w, dash=26, gap=16):
    for i in range(len(pts) - 1):
        (x0, y0), (x1, y1) = pts[i], pts[i + 1]; L = math.dist(pts[i], pts[i + 1]); k = 0
        while k < L:
            a, b = k / L, min(L, k + dash) / L; d.line((x0 + (x1 - x0) * a, y0 + (y1 - y0) * a, x0 + (x1 - x0) * b, y0 + (y1 - y0) * b), fill=col, width=w); k += dash + gap
def arrowhead(d, a, b, col, s=34):
    ang = math.atan2(b[1] - a[1], b[0] - a[0])
    d.polygon([b, (b[0] - s * math.cos(ang - .45), b[1] - s * math.sin(ang - .45)), (b[0] - s * math.cos(ang + .45), b[1] - s * math.sin(ang + .45))], fill=col)
def map_frame(t):
    global BASE
    if BASE is None: BASE = map_base()
    im = BASE.copy(); d = ImageDraw.Draw(im, 'RGBA')
    fnt, fs = F('Cinzel.ttf', 54), F('Cormorant.ttf', 40)
    order = ['Chittorgarh', 'Udaipur', 'Kumbhalgarh', 'Ajmer', 'Gogunda', 'Mandalgarh', 'Molela', 'Haldighati']
    sub = {'Chittorgarh': 'under Mughal control since 1568', 'Ajmer': '3 April 1576 — Mughal army sets out', 'Mandalgarh': 'Mughal camp', 'Gogunda': "Maharana Pratap's base", 'Haldighati': ''}
    for i, c in enumerate(order):
        a = ss(seg(t, .4 + i * .18, .9 + i * .18))
        if a <= 0: continue
        x, y = P(*CITY[c]); al = int(255 * a)
        d.ellipse((x - 11, y - 11, x + 11, y + 11), fill=(*INK, al)); d.ellipse((x - 5, y - 5, x + 5, y + 5), fill=(236, 222, 190, al))
        dx = 22 if c not in ('Molela',) else 22; dy = -52 if c not in ('Gogunda', 'Udaipur') else 14
        if c == 'Haldighati': dx, dy = -400, -80
        d.text((x + dx, y + dy), c.upper(), font=fnt, fill=(*INK, al))
        if sub.get(c): d.text((x + dx, y + dy + 60), sub[c], font=fs, fill=(110, 80, 50, al))
    # Mughal route
    route = [P(*CITY[k]) for k in ('Ajmer', 'Mandalgarh', 'Molela')]
    u = ss(seg(t, 2.2, 5.0))
    if u > 0:
        pts = poly_part(route, u); dashed(d, pts, (*RED, 235), 9)
        if len(pts) > 1: arrowhead(d, pts[-2], pts[-1], RED)
    v = ss(seg(t, 4.6, 5.8))
    if v > 0:
        pr = poly_part([P(*CITY['Gogunda']), P(24.86, 73.66)], v); d.line(pr, fill=(*SAF, 240), width=10)
        if len(pr) > 1: arrowhead(d, pr[-2], pr[-1], SAF)
    w = seg(t, 5.6, 8.0)
    if w > 0:
        x, y = P(*CITY['Haldighati']); r = 30 + 60 * ((t * 1.2) % 1); al = int(200 * (1 - (t * 1.2) % 1) * min(1, w * 4))
        d.ellipse((x - r, y - r, x + r, y + r), outline=(*RED, al), width=5)
        for s in (-1, 1): d.line((x - 26 * s, y - 26, x + 26 * s, y + 26), fill=(*RED, int(255 * min(1, w * 4))), width=7)
        d.text((x - 300, y + 40), '18 JUNE 1576', font=F('Cinzel.ttf', 44), fill=(*RED, int(255 * min(1, w * 4))))
    # legend
    lg = ss(seg(t, 2.4, 3.2))
    if lg > 0:
        x0, y0 = 70, MH - 230; al = int(255 * lg)
        d.rectangle((x0, y0, x0 + 600, y0 + 150), fill=(236, 222, 190, int(220 * lg)), outline=(*INK, al), width=3)
        dashed(d, [(x0 + 30, y0 + 48), (x0 + 120, y0 + 48)], (*RED, al), 8); d.text((x0 + 140, y0 + 28), 'Mughal army (Raja Man Singh)', font=fs, fill=(*INK, al))
        d.line((x0 + 30, y0 + 105, x0 + 120, y0 + 105), fill=(*SAF, al), width=9); d.text((x0 + 140, y0 + 85), 'Mewar army (Maharana Pratap)', font=fs, fill=(*INK, al))
    arr = np.asarray(im).astype(np.float32) / 255
    # camera: wide -> push in on Haldighati
    hx, hy = P(*CITY['Haldighati']); e = ss(seg(t, 5.2, 8.2))
    z = (1 + .05 * seg(t, 0, 5.2)) * (1 + 1.4 * e) * W / MW
    cx = MW / 2 + (hx - MW / 2) * e; cy = MH / 2 + (hy - MH / 2) * e
    M = np.float32([[z, 0, W / 2 - cx * z], [0, z, H / 2 - cy * z]])
    return cv2.warpAffine(arr, M, (W, H), flags=cv2.INTER_AREA if z < 1 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

# ---------------- overlays ----------------
def layer(draw):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); draw(ImageDraw.Draw(im)); a = np.asarray(im).astype(np.float32) / 255; return a[..., :3], a[..., 3:4]
def comp(fr, L, k):
    if k <= 0: return fr
    rgb, a = L; return fr * (1 - a * k) + rgb * a * k
def mk_lower(title, sub):
    def dr(d):
        x, y = 110, 780
        for k in range(60): d.rectangle((0, y - 40 + k * 3, 1100 - k * 8, y - 37 + k * 3), fill=(0, 0, 0, int(90 * min(1, k / 15))))
        d.rectangle((x, y, x + 6, y + 120), fill=(232, 170, 70, 255))
        d.text((x + 28, y - 6), title, font=F('Cinzel.ttf', 62), fill=(255, 240, 215, 255), stroke_width=2, stroke_fill=(0, 0, 0, 255))
        d.text((x + 30, y + 74), sub, font=F('Cormorant.ttf', 42), fill=(240, 222, 190, 255), stroke_width=1, stroke_fill=(0, 0, 0, 255))
    return layer(dr)
def mk_sub(text):
    def dr(d):
        f = F('Mukta-ExtraBold.ttf', 44); w = d.textlength(text, font=f)
        d.text(((W - w) / 2, 975), text, font=f, fill=(255, 255, 255, 255), stroke_width=4, stroke_fill=(0, 0, 0, 200))
    return layer(dr)
def mk_title():
    def dr(d):
        f = F('Cinzel.ttf', 110); t = 'MAHARANA PRATAP'; w = d.textlength(t, font=f)
        d.text(((W - w) / 2, 380), t, font=f, fill=(255, 214, 140, 255), stroke_width=3, stroke_fill=(0, 0, 0, 200))
        f2 = F('Cormorant.ttf', 44); t2 = 'The Lion of Mewar   |   TY Chronicles'; w2 = d.textlength(t2, font=f2)
        d.text(((W - w2) / 2, 530), t2, font=f2, fill=(240, 230, 210, 255), stroke_width=2, stroke_fill=(0, 0, 0, 160))
    return layer(dr)
LOWS = [(mk_lower(a, b), t0, t1) for a, b, t0, t1 in LOWER]
SUBS = [(mk_sub(s), t, t + DUR[k] + .3) for k, t, s in VO]
TITLE = mk_title()

# ---------------- frame ----------------
SH = None; PART = None
Y_, X_ = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = np.clip(1 - .45 * (((X_ - W / 2) / (W * .65)) ** 2 + ((Y_ - H / 2) / (H * .65)) ** 2) ** 1.2, .35, 1)[..., None]
def shot_frame(i, t):
    key, t0, t1, fx, cam = SHOTS[i]; sh = SH[key]; p = (t - t0) / (t1 - t0); e = ss(p)
    if cam == 'pan': fr = sh.render(t, 1.03 + .04 * e, (-110 + 220 * e, 10), .08, (40 * e, 0))
    elif cam == 'push': k = 3 * math.sin(t * 23) * (t < t0 + 1.2); fr = sh.render(t, 1.02 + .10 * e, (40 - 80 * e + k, k), .12, (20, 0))
    elif cam == 'track': fr = sh.render(t, 1.08 + .05 * e, (60 - 120 * e, 0), .10, (30 * e, 0))
    else: fr = sh.render(t, 1.10 - .07 * e, (0, 50 - 80 * e), .10, (0, 0))
    if fx == 'dust':
        dl = PART.draw(t, 1 / FPS); fr = fr * (1 - np.clip(dl * 5, 0, .4)) + dl * 2.4
    if fx == 'sun': fr = A.screen(fr, A.sun_rays(t, W * .56, H * .33) * min(1, (t - t0) / 1.5))
    return fr
def grade(fr):   # documentary grade: gentle contrast, teal shadows / warm highlights, vignette
    l = fr.mean(2, keepdims=True)
    fr = fr + (1 - l) * np.array([-.02, .0, .03]) * .8 + l * np.array([.03, .01, -.03])
    fr = np.clip((fr - .5) * 1.08 + .5, 0, 1) * VIG
    g = cv2.resize(rng.normal(0, .02, (H // 2, W // 2)).astype(np.float32), (W, H))
    return np.clip(fr + g[..., None], 0, 1)
def frame(t):
    global SH, PART
    if SH is None:
        SH = {k: A.Shot(k, fx if fx in ('fire', 'water') else 'none') for k, _, _, fx, _ in SHOTS}; PART = A.Particles(26, 'dust')
    if t < 8.0: fr = map_frame(t)
    else: fr = None
    for i, (k, t0, t1, fx, cam) in enumerate(SHOTS):
        if t0 - .5 <= t < t1:
            f2 = shot_frame(i, t); a = ss(seg(t, t0 - .5, t0 + .1)) if i == 0 else 1
            if fr is None or i > 0: fr = f2 if fr is None else fr * (1 - a) + f2 * a
            else: fr = fr * (1 - a) + f2 * a
    for i in range(1, len(SHOTS)):           # dip-through-warm-light cuts
        c = SHOTS[i][1]
        if abs(t - c) < .25: fr = A.screen(fr, np.ones_like(fr) * np.array([1., .8, .55]) * (1 - abs(t - c) / .25) * .7)
    fr = grade(fr)
    for L, a, b in LOWS: fr = comp(fr, L, min(ss(seg(t, a, a + .4)), 1 - ss(seg(t, b - .4, b))))
    for L, a, b in SUBS: fr = comp(fr, L, min(ss(seg(t, a, a + .2)), 1 - ss(seg(t, b - .25, b))))
    fr = comp(fr, TITLE, ss(seg(t, 29.6, 30.4)))
    fr = fr * min(1, t / .5) * min(1, (TOTAL - t) / .6)
    return np.clip(fr, 0, 1)

# ---------------- audio ----------------
SR = 48000
def audio(path):
    N = int(TOTAL * SR); V = np.zeros(N + SR); S = np.zeros(N + SR)
    def put(b, s, t, v=1): i = int(t * SR); s = s[:len(b) - i]; b[i:i + len(s)] += s * v
    for k, t, _ in VO:
        x, sr = sf.read(f'{HERE}/voices/{k}.wav'); x = resample_poly(x, SR, sr); put(V, x / np.abs(x).max() * .85, t)
    tt = lambda d: np.arange(int(d * SR)) / SR
    def boom(v): t = tt(3); return (np.sin(2 * np.pi * (42 + 40 * np.exp(-t * 8)) * t) * np.exp(-t * 1.4)) * .7 * v
    def wind(d): x = rng.standard_normal(int(d * SR)); return sosfilt(butter(2, [200, 1200], 'band', fs=SR, output='sos'), x) * .05 * (1 + .5 * np.sin(np.arange(len(x)) / SR * .7))
    def trumpet(d=1.3):
        t = tt(d); f = 420 + 260 * np.sin(np.pi * t / d); ph = 2 * np.pi * np.cumsum(f) / SR; s = sum(np.sin(ph * k) / k for k in range(1, 9))
        return sosfilt(butter(2, [300, 4000], 'band', fs=SR, output='sos'), s) * np.sin(np.pi * t / d) ** .5 * .12
    def hoof(): t = tt(.09); return (sosfilt(butter(2, 900, 'low', fs=SR, output='sos'), rng.standard_normal(len(t))) * 2 + np.sin(2 * np.pi * 160 * t)) * np.exp(-t * 60) * .25
    def paper(): t = tt(.5); return sosfilt(butter(2, [1500, 7000], 'band', fs=SR, output='sos'), rng.standard_normal(len(t))) * np.exp(-t * 8) * .06
    put(S, paper(), .3); put(S, paper(), 2.3, .6)
    put(S, wind(TOTAL - 8), 8, 1)
    for c in [8.0, 14.4, 18.3, 24.1]: put(S, boom(.8), c - .05)
    put(S, trumpet(), 15.2); put(S, trumpet(1.0), 16.6, .6)
    for k in range(26): put(S, hoof(), 18.6 + k * .2, .5 + .3 * (k % 2))
    subprocess.run([FF, '-v', 'error', '-y', '-ss', '2', '-t', str(TOTAL + 1), '-i', MUSIC, '-ar', str(SR), '-ac', '1', '/tmp/doc_music.wav'], check=True)
    m, _ = sf.read('/tmp/doc_music.wav'); m = m[:N]; m = np.pad(m, (0, N + SR - len(m)))
    env = np.convolve(np.abs(V), np.ones(int(.1 * SR)) / int(.1 * SR), 'same'); duck = 1 - .6 * np.clip(env * 5, 0, 1)
    mix = (m / (np.abs(m).max() + 1e-9) * .32 * duck + S + V)[:N]
    mix *= np.clip(np.arange(N) / SR / .5, 0, 1) * np.clip((TOTAL - np.arange(N) / SR) / 1.5, 0, 1)
    mix = np.tanh(mix * 1.1) * .9
    sf.write(path, np.stack([mix, mix], 1), SR)

if __name__ == '__main__':
    if '--still' in sys.argv:
        for t in [float(x) for x in sys.argv[sys.argv.index('--still') + 1].split(',')]:
            cv2.imwrite(f'/tmp/doc_{t}.jpg', cv2.cvtColor((frame(t) * 255).astype(np.uint8), cv2.COLOR_RGB2BGR))
        sys.exit()
    out = f'{HERE}/Sample6_Documentary.mp4'; audio('/tmp/doc_mix.wav')
    p = subprocess.Popen([FF, '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', '/tmp/doc_mix.wav',
                          '-c:v', 'libx264', '-crf', '20', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
    for i in range(int(TOTAL * FPS)):
        p.stdin.write((frame(i / FPS) * 255).astype(np.uint8).tobytes())
        if i % 120 == 0: print(i, flush=True)
    p.stdin.close(); p.wait(); print('done', out)
