"""FINAL VIDEO · Chapter 1 (Hook + Mewar + Panna Dai), voice = user's ElevenLabs take (audio/test_upload.mp3).
Every scene has its own look (grade), camera move, effect and incoming transition. All on-screen text Hinglish.
usage: python3 final/ch1.py [workers]   -> final/Ch1_Hook_Mewar_PannaDai.mp4"""
import math, os, subprocess, sys, wave
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__)); MP = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(MP, 'sample15')); import anim20
ROOT = os.path.abspath(os.path.join(MP, '..', '..'))
FF = f'{ROOT}/studio/bin/ffmpeg'; FONTS = f'{ROOT}/bharat_itihaas/assets/fonts'; MUS = f'{ROOT}/bharat_itihaas/assets/music'
XL, PLATES = f'{MP}/assets/xl', f'{MP}/assets/plates'
W, H, FPS, SR = 1920, 1080, 24, 44100
anim20.FPS = FPS
cv2.setNumThreads(1)

# ---------------- voice cut map (remove spoken headings / character counts) ----------------
SEGS = [(0.0, 54.3), (62.4, 138.0), (146.1, 235.5)]; GAP = 2.6; TAIL = 4.0
PRE = 9.0                                  # cold-open montage before the narration
OFF = []; o = PRE
for i, (a, b) in enumerate(SEGS):
    OFF.append(o - a); o += b - a + (GAP if i < len(SEGS) - 1 else 0)
TOTAL = o + TAIL
def N(t):
    for (a, b), off in zip(SEGS, OFF):
        if t <= b + 1e-6: return max(t, a) + off
    return SEGS[-1][1] + OFF[-1]
GAP1, GAP2 = N(54.3), N(138.0)            # chapter-card gaps start here

# ---------------- helpers ----------------
F = lambda n, s: ImageFont.truetype(f'{FONTS}/{n}', s)
ss = lambda x: np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1))
def ease(x): x = min(max(x, 0.0), 1.0); return x * x * (3 - 2 * x)
_IMG = {}
def img(key):
    """Source image as float32 at 2x upscale (xl preferred, plate fallback)."""
    if key not in _IMG:
        base, _, sty = key.partition('@')
        p = f'{XL}/{base}.png' if os.path.exists(f'{XL}/{base}.png') else f'{PLATES}/p{base[1:]}.png'
        if sty:
            sys.path.insert(0, f'{MP}/tools'); import styles; p = styles.styled_path(base, sty, p)
        im = Image.open(p).convert('RGB'); s = max(W * 1.35 / im.width, H * 1.35 / im.height)
        im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 80, 2))
        _IMG[key] = np.asarray(im, np.float32) / 255
    return _IMG[key]
def cam(src, z, cx, cy, rot=0.0):
    """Crop a W x H view: zoom z (1 = fill), centre (cx,cy) in 0..1 of source, rotation deg."""
    h, w = src.shape[:2]; base = max(W / w, H / h); s = base * z
    M = cv2.getRotationMatrix2D((cx * w, cy * h), rot, s); M[0, 2] += W / 2 - cx * w; M[1, 2] += H / 2 - cy * h
    return cv2.warpAffine(src, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
LUMW = np.array([0.299, 0.587, 0.114], np.float32)
def grade(f, g):
    L = (f @ LUMW)[..., None]
    if g == 'bleach': f = L * 0.55 + f * 0.45; f = (f - 0.5) * 1.25 + 0.5; f *= [0.97, 1.0, 1.04]
    elif g == 'teal': f = f + (L - 0.5) * np.array([0.10, 0.02, -0.10]) + (0.5 - L).clip(0) * np.array([-0.05, 0.03, 0.08])
    elif g == 'warm': f = f * [1.08, 1.0, 0.84]
    elif g == 'gold': f = (f * [1.12, 1.0, 0.78]) ** 0.95
    elif g == 'moon': f = (L * 0.6 + f * 0.4) * [0.70, 0.85, 1.15] * 0.85
    elif g == 'bw': f = np.repeat((L - 0.5) * 1.3 + 0.5, 3, 2)
    elif g == 'sepia': f = np.repeat((L - 0.5) * 1.1 + 0.5, 3, 2) * [1.08, 0.92, 0.70]
    elif g == 'red': f = (L * 0.5 + f * 0.5) * [1.2, 0.8, 0.72]
    elif g == 'night': f = f * [0.95, 0.88, 1.0] * 0.9
    return np.clip(f, 0, 1)
def bloom(f, k=0.35):
    sm = cv2.resize(f, (W // 4, H // 4)); hi = np.clip(sm - 0.6, 0, 1); hi = cv2.GaussianBlur(hi, (0, 0), 8)
    return anim20.screen(f, cv2.resize(hi, (W, H)) * k * 2.5)
Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = np.clip(1 - 0.55 * (np.hypot((X - W / 2) / (W * 0.62), (Y - H / 2) / (H * 0.62))) ** 2.4, 0.2, 1)[..., None]
_r = np.random.default_rng(5); GRAIN = [cv2.resize(_r.normal(0, 1, (H // 2, W // 2)).astype(np.float32), (W, H))[..., None] for _ in range(6)]
def letterbox(f, a=1.0):
    b = int(H * 0.12 * a)
    if b > 0: f[:b] = 0; f[-b:] = 0
    return f
def shake(t, amp, sp=9.0):
    return amp * (math.sin(t * sp * 1.3) + 0.6 * math.sin(t * sp * 2.7 + 1)), amp * (math.sin(t * sp * 1.1 + 2) + 0.5 * math.sin(t * sp * 3.1))
def mblur(f, k, vertical=False):
    k = int(k)
    if k < 3: return f
    return cv2.blur(f, (1, k) if vertical else (k, 1))
def leak(t, strength, phase=0.0):
    cx = W * (0.5 + 0.6 * math.sin(t * 0.35 + phase)); cy = H * (0.3 + 0.2 * math.cos(t * 0.5 + phase))
    g = np.exp(-(((X[::4, ::4] * 4 - cx) / (W * 0.45)) ** 2 + ((Y[::4, ::4] * 4 - cy) / (H * 0.6)) ** 2))
    return cv2.resize(g, (W, H))[..., None] * np.array([1.0, 0.45, 0.12], np.float32) * strength
class Motes:
    """Sunlit dust specks / embers / ash drifting."""
    def __init__(self, n, kind, seed=1):
        r = np.random.default_rng(seed); self.kind = kind
        self.p0 = r.random((n, 2)) * [W, H]; self.ph = r.random(n) * 6.28; self.sz = r.uniform(1, 3.2, n)
        self.v = {'dust': [25, -8], 'ember': [20, -95], 'ash': [-15, 35]}[kind] + r.normal(0, 14, (n, 2))
    def draw(self, t):
        p = (self.p0 + self.v * t + 18 * np.stack([np.sin(t * 0.7 + self.ph), np.cos(t * 0.5 + self.ph)], 1)) % [W, H]
        lay = np.zeros((H // 2, W // 2, 3), np.float32)
        col = {'dust': (1.0, 0.9, 0.7), 'ember': (1.0, 0.5, 0.12), 'ash': (0.8, 0.8, 0.8)}[self.kind]
        for (x, y), s, ph in zip(p / 2, self.sz, self.ph):
            a = 0.35 + 0.35 * math.sin(t * 3 + ph)
            cv2.circle(lay, (int(x), int(y)), max(1, int(s)), tuple(c * a for c in col), -1, cv2.LINE_AA)
        lay = cv2.resize(lay, (W, H)); return lay + cv2.GaussianBlur(lay, (0, 0), 5) * 1.5

# ---------------- text ----------------
_T = {}
def tsprite(txt, font, size, color=(255, 255, 255), stroke=0, sc=(0, 0, 0), track=0, shadow=True):
    k = (txt, font, size, color, stroke, track, shadow)
    if k not in _T:
        f = F(font, size); d0 = ImageDraw.Draw(Image.new('L', (1, 1)))
        widths = [d0.textlength(c, font=f) for c in txt]; tw = int(sum(widths) + track * max(0, len(txt) - 1)) + 4 * stroke + 40
        th = int(size * 1.5) + 4 * stroke
        im = Image.new('RGBA', (tw, th), (0, 0, 0, 0)); d = ImageDraw.Draw(im); x = 20 + 2 * stroke
        for c, wd in zip(txt, widths):
            d.text((x, size * 0.15), c, font=f, fill=color + (255,), stroke_width=stroke, stroke_fill=sc + (255,)); x += wd + track
        a = np.asarray(im, np.float32) / 255
        if shadow:
            sh = cv2.GaussianBlur(a[..., 3], (0, 0), max(3, size / 14)) * 0.85
            rgb = a[..., :3] * a[..., 3:4]; al = np.maximum(a[..., 3], sh)
            a = np.dstack([rgb / np.maximum(al[..., None], 1e-4), al])
        _T[k] = a
    return _T[k]
def put(f, spr, cx, cy, alpha=1.0, scale=1.0, anchor='c'):
    if alpha <= 0.003: return f
    if abs(scale - 1) > 1e-3: spr = cv2.resize(spr, (max(1, int(spr.shape[1] * scale)), max(1, int(spr.shape[0] * scale))))
    h, w = spr.shape[:2]; x0 = int(cx - w / 2) if anchor == 'c' else int(cx); y0 = int(cy - h / 2)
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    if xa >= xb or ya >= yb: return f
    s = spr[ya - y0:yb - y0, xa - x0:xb - x0]; a = s[..., 3:4] * alpha
    f[ya:yb, xa:xb] = f[ya:yb, xa:xb] * (1 - a) + s[..., :3] * a
    return f
def fade_win(t, a, b, fi=0.5, fo=0.5):
    return ease((t - a) / fi) * (1 - ease((t - (b - fo)) / fo))
GOLD, CREAM, RED = (236, 190, 105), (245, 232, 205), (220, 60, 45)
_LTG = None
def lower_third(f, t, a, b, name, sub):
    """Name tag, top-left: big gold name + white line, outlined and on a soft dark corner so it reads on any picture."""
    global _LTG
    if not (a - 0.1 < t < b + 0.1): return f
    p = ease((t - a) / 0.7); q = 1 - ease((t - (b - 0.6)) / 0.6); al = p * q
    if _LTG is None:
        yy, xx = np.mgrid[0:420, 0:1100].astype(np.float32); _LTG = np.clip(1 - np.hypot(xx / 1100, yy / 420), 0, 1)[..., None] ** 1.3
    f[:420, :1100] *= 1 - 0.75 * al * _LTG
    x = 90 - 50 * (1 - p); y = 215
    bar = np.zeros((6, int(520 * p) + 1, 4), np.float32); bar[..., :3] = np.array(GOLD) / 255; bar[..., 3] = 1
    put(f, bar, x + 6, y + 52, al, anchor='l')
    put(f, tsprite(name, 'Cinzel.ttf', 80, GOLD, 4, (0, 0, 0), track=5), x, y, al, anchor='l')
    put(f, tsprite(sub, 'Mukta-ExtraBold.ttf', 40, (255, 255, 255), 3, (0, 0, 0)), x + 4, y + 100, al, anchor='l')
    return f
def caption(f, t, a, b, txt, font='Cormorant.ttf', size=58, y=None, color=CREAM, mode='fade', track=0):
    if not (a - 0.1 < t < b + 0.1): return f
    y = H - 170 if y is None else y; al = fade_win(t, a, b, 0.5, 0.5); sc = 1.0
    if mode == 'type':
        n = max(1, int(len(txt) * min(1, (t - a) / max(0.6, (b - a) * 0.5)))); spr = tsprite(txt[:n], font, size, color, track=track)
        return put(f, spr, W / 2 - tsprite(txt, font, size, color, track=track).shape[1] / 2, y, al, anchor='l')
    if mode == 'pop': sc = 1.25 - 0.25 * ease((t - a) / 0.35); al = min(al, ease((t - a) / 0.2))
    if mode == 'slow': sc = 1.0 + 0.04 * (t - a) / (b - a)
    return put(f, tsprite(txt, font, size, color, track=track), W / 2, y, al, sc)
_TOPG = np.clip(1 - np.arange(260, dtype=np.float32) / 260, 0, 1)[:, None, None] ** 1.6
def topcap(f, t, a, b, txt, font='Cormorant.ttf', size=58, y=None, color=CREAM, mode='fade', track=0):
    """Subtitle/caption pinned at the top on a soft dark band: always readable, never covers the centre of the frame."""
    if not (a - 0.1 < t < b + 0.1): return f
    al = fade_win(t, a, b, 0.3, 0.3); f[H - 260:] *= 1 - 0.85 * al * _TOPG[::-1]   # subtitles live at the BOTTOM: heads stay free
    font, size, track = 'Mukta-ExtraBold.ttf', 64, 1                       # bold, outlined: readable on any picture
    color = (255, 214, 110) if color == GOLD else (255, 255, 255)
    spr = tsprite(txt, font, size, color, 5, (0, 0, 0), track); sc = min(1.0, 1760 / spr.shape[1])
    if mode == 'type':
        n = max(1, int(len(txt) * min(1, (t - a) / max(0.6, (b - a) * 0.5)))); part = tsprite(txt[:n], font, size, color, 5, (0, 0, 0), track)
        return put(f, part, W / 2 - spr.shape[1] * sc / 2, H - 105, al, sc, anchor='l')
    if mode == 'pop': sc *= 1.12 - 0.12 * ease((t - a) / 0.3)
    return put(f, spr, W / 2, H - 105, al, sc)
def chapter(f, t, a, b, num, title, sub):
    if not (a < t < b): return f
    al = fade_win(t, a, b, 0.6, 0.7); f *= (1 - 0.45 * al)
    tr = 30 - 18 * ease((t - a) / 2.5)
    spr = tsprite(title, 'Cinzel.ttf', 120, CREAM, track=int(tr)); two = spr.shape[1] > 1700
    put(f, tsprite(num, 'Cormorant.ttf', 44, GOLD, track=14), W / 2, H / 2 - (225 if two else 120), al)
    if not two: put(f, spr, W / 2, H / 2, al)
    else:                                                    # long title -> two balanced lines, fitted to the frame
        wd = title.split(); k = min(range(1, len(wd)), key=lambda i: abs(len(' '.join(wd[:i])) - len(' '.join(wd[i:]))))
        l1, l2 = tsprite(' '.join(wd[:k]), 'Cinzel.ttf', 96, CREAM, track=int(tr * 0.6)), tsprite(' '.join(wd[k:]), 'Cinzel.ttf', 96, CREAM, track=int(tr * 0.6))
        sc = min(1.0, 1700 / max(l1.shape[1], l2.shape[1]))
        put(f, l1, W / 2, H / 2 - 110, al, sc); put(f, l2, W / 2, H / 2 - 5, al, sc)
    ln = np.zeros((3, int(700 * ease((t - a) / 1.0)) + 1, 4), np.float32); ln[..., :3] = np.array(GOLD) / 255; ln[..., 3] = 1
    put(f, ln, W / 2, H / 2 + 85, al)
    put(f, tsprite(sub, 'Cormorant.ttf', 50, CREAM), W / 2, H / 2 + 150, al * ease((t - a - 0.5) / 0.6))
    return f

# ---------------- shot types ----------------
_SHOT = {}
def para(key, fx):
    if key not in _SHOT:
        anim20.PL = XL if os.path.exists(f'{XL}/{key}.png') else PLATES
        k = key if anim20.PL == XL else 'p' + key[1:]
        _SHOT[key] = anim20.Shot(k, fx)
        if fx != 'sky': _SHOT[key].sky *= 0                         # no sky warping over people
    return _SHOT[key]
MOTES = {k: Motes(n, k, i) for i, (k, n) in enumerate([('dust', 90), ('ember', 70), ('ash', 60)])}

def S_para(key, fx, z0, z1, pan0, pan1, dolly, sway, g, extra=()):
    def r(t, d):
        p = ease(t / d); sh = para(key, fx)
        z = z0 + (z1 - z0) * p
        pan = (pan0[0] + (pan1[0] - pan0[0]) * p, min(pan0[1] + (pan1[1] - pan0[1]) * p, -(sh.h / 2 - H / (2 * z)) + 3))   # head-safe: keep top edge
        f = sh.render(t, z, pan, 0.3 * dolly * p, (0.0, 0.0))
        f = grade(f, g)
        for e in extra: f = e(f, t, d)
        return f
    return r
def S_kb(key, z0, z1, c0, c1, g, rot=0.0, shk=0.0, blur=0, vblur=0, extra=()):
    z0, z1 = min(z0, 1.16), min(z1, 1.16); shk = 0; blur = vblur = 0; rot = 0.0   # clean, steady camera
    def r(t, d):
        p = ease(t / d); sx, sy = shake(t, shk); src = img(key); z = z0 + (z1 - z0) * p
        cy = c0[1] + (c1[1] - c0[1]) * p + sy / 1200
        hv = H / (src.shape[0] * max(W / src.shape[1], H / src.shape[0]) * z)          # visible height as fraction of source
        cy = min(cy, hv / 2 + 0.005)                                                    # head-safe: never crop the top of the picture
        f = cam(src, z, c0[0] + (c1[0] - c0[0]) * p + sx / 2000, cy, rot * (p - 0.5))
        f = mblur(f, blur); f = mblur(f, vblur, True); f = grade(f, g)
        for e in extra: f = e(f, t, d)
        return f
    return r
# extras
E_dust = lambda f, t, d: anim20.screen(f, MOTES['dust'].draw(t) * 0.7)
E_ember = lambda f, t, d: anim20.screen(f, MOTES['ember'].draw(t))
E_ash = lambda f, t, d: anim20.screen(f, MOTES['ash'].draw(t) * 0.5)
E_bloom = lambda f, t, d: bloom(f)
E_lb = lambda f, t, d: letterbox(f)
E_leak = lambda f, t, d: anim20.screen(f, leak(t, 0.35))
E_rays = lambda f, t, d: anim20.screen(f, anim20.sun_rays(t, W * 0.7, H * 0.25) * 1.4)
E_torch = lambda f, t, d: f * (0.9 + 0.1 * math.sin(t * 13) * math.sin(t * 7.3))
E_vigd = lambda f, t, d: f * VIG * VIG
def E_heart(f, t, d):                                   # heartbeat pulse of darkness at the edges
    ph = (t % 0.9) / 0.9; k = math.exp(-ph * 9) + 0.6 * math.exp(-max(0, ph - 0.18) * 9) * (ph > 0.18)
    return f * (1 - (1 - VIG) * 0.8 * k) * (1 + 0.04 * k)
def E_redpulse(f, t, d):
    k = max(0, math.sin(t * 2.2)) ** 6; return np.clip(f * (1 - 0.25 * k) + np.array([0.35, 0, 0]) * k * (1 - VIG), 0, 1)
def E_frame(f, t, d):                                   # gilded miniature frame + paper texture
    if 'frame' not in _T:
        fr = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dr = ImageDraw.Draw(fr)
        for i, (m, c, w) in enumerate([(30, (150, 95, 35), 26), (62, (232, 186, 96), 6), (78, (120, 30, 25), 10), (96, (232, 186, 96), 3)]):
            dr.rectangle([m, m, W - m, H - m], outline=c + (255,), width=w)
        for cx, cy in [(64, 64), (W - 64, 64), (64, H - 64), (W - 64, H - 64)]:
            dr.ellipse([cx - 22, cy - 22, cx + 22, cy + 22], fill=(232, 186, 96, 255), outline=(120, 30, 25, 255), width=4)
        _T['frame'] = np.asarray(fr, np.float32) / 255
        pr = np.random.default_rng(9).normal(0, 1, (H // 8, W // 8)).astype(np.float32); _T['paper'] = cv2.resize(cv2.GaussianBlur(pr, (0, 0), 2), (W, H))[..., None]
    f = np.clip(f * (1 + _T['paper'] * 0.06), 0, 1)
    return put(f, _T['frame'], W / 2, H / 2)

REAL = f'{MP}/assets/real_wm'
_RB = {}
def _real_plate(name, kind):
    """Photo -> oversize cover plate (+ smoothed depth for places). Cached."""
    if name not in _RB:
        path = f'{REAL}/{name}.jpg'; im = Image.open(path).convert('RGB'); w, h = im.size
        ow, oh = int(W * 1.12), int(H * 1.12)
        if kind == 'painting':                                   # fill the frame width; camera glides down the painting
            s_ = ow / w; im = im.resize((ow, max(oh, int(h * s_))), Image.LANCZOS)
        else:
            s_ = max(ow / w, oh / h); im = im.resize((int(w * s_) + 1, int(h * s_) + 1), Image.LANCZOS)
            x0, y0 = (im.width - ow) // 2, (im.height - oh) // 2; im = im.crop((x0, y0, x0 + ow, y0 + oh))
        im = im.filter(ImageFilter.UnsharpMask(2, 70, 2)); a = np.asarray(im, np.float32) / 255
        d = None
        if kind != 'painting':
            d = cv2.resize(anim20.depth(path), (a.shape[1], a.shape[0]), interpolation=cv2.INTER_CUBIC)
            d = cv2.GaussianBlur(d, (0, 0), 12)
        _RB[name] = (a, d)
    return _RB[name]
_GRID = {}
def S_real(name, label, kind='place', fb=None, g='warm', move='push'):
    """Real photo (Wikimedia Commons) made cinematic: 2.5D depth parallax dolly for places, slow glide over period
    paintings, same colour grade/vignette/dust as the AI shots so both blend. Tiny source credit only."""
    def r(t, d):
        if not os.path.exists(f'{REAL}/{name}.jpg'):
            return grade(cam(img(fb or 'x02_a'), 1.02 + 0.08 * ease(t / max(d, 1)), .5, .5), g)
        a, dep = _real_plate(name, kind); p = ease(t / max(d, 1)); ph, pw = a.shape[:2]
        if 'g' not in _GRID: _GRID['g'] = np.mgrid[0:H, 0:W].astype(np.float32)
        Y, X = _GRID['g']
        if kind == 'painting':
            z = 1.0 + 0.10 * p; cy = H / 2 * 1.0 / z + (ph - H / z) * (0.15 + 0.7 * p)
            mx = (X - W / 2) / z + pw / 2; my = (Y - H / 2) / z + cy
            f = cv2.remap(a, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        else:
            dd = cv2.resize(dep, (W, H)); zoom = 1.0 + (0.07 * p if move == 'push' else 0.07 * (1 - p))
            s = zoom * (1 + 0.10 * p * (dd - 0.35)) if move == 'push' else zoom * (1 + 0.10 * (1 - p) * (dd - 0.35))
            px = {'push': 0, 'left': -40 + 80 * p, 'right': 40 - 80 * p}.get(move, 0)
            mx = (X - W / 2) / s + pw / 2 + px * (1.2 - dd); my = (Y - H / 2) / s + ph / 2
            f = cv2.remap(a, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        f = grade(f, g); f = f * VIG; f = anim20.screen(f, MOTES['dust'].draw(t) * 0.5)
        al = fade_win(t, 0.6, d - 0.2, 0.6, 0.4) * 0.9
        l1 = tsprite(label, 'Mukta-ExtraBold.ttf', 34, (255, 214, 110), 4, (0, 0, 0), 1)       # top-right, clear of subtitles
        l2 = tsprite('asli photo · Wikimedia Commons' if kind == 'place' else 'asli purani painting · Wikimedia Commons', 'Mukta-ExtraBold.ttf', 22, (225, 225, 225), 3, (0, 0, 0), 0)
        put(f, l1, W - 64 - l1.shape[1], 70, al, anchor='l'); put(f, l2, W - 64 - l2.shape[1], 108, al * 0.8, anchor='l')
        return f
    return r

def S_black(lines):
    def r(t, d):
        f = np.zeros((H, W, 3), np.float32)
        for (a, b, txt, font, size, y, col, mode) in lines: caption(f, t, a, b, txt, font, size, y, col, mode)
        return f
    return r
def S_shout():
    """'Tabhi peeche se ek awaaz...' then the shout with echo rings."""
    def r(t, d):
        f = cam(img('x01_c'), 1.25 + 0.05 * t / d, 0.5, 0.5); f = grade(f, 'bw') * 0.22 * VIG
        caption(f, t, 0.2, 4.0, 'Tabhi peeche se ek awaaz goonjti hai...', 'Cormorant.ttf', 60, H / 2, CREAM, 'type')
        ts = 4.2
        if t > ts:
            k = t - ts
            for i in range(4):
                e = k - i * 0.22
                if e > 0: put(f, tsprite('"HO... NEELA GHODA RA ASVAAR!"', 'RozhaOne-Regular.ttf', 96, GOLD), W / 2, H / 2 - 20, max(0, 0.5 - e * 0.35) / (i + 1), 1 + e * 0.25)
            sx, sy = 0.0, 0.0
            put(f, tsprite('"HO... NEELA GHODA RA ASVAAR!"', 'RozhaOne-Regular.ttf', 96, GOLD), W / 2 + sx, H / 2 - 20 + sy, ease(k / 0.15), 1.15 - 0.15 * ease(k / 0.3))
            caption(f, t, ts + 0.6, d + 1, '(Rajasthani: "O neele ghode ke sawaar!")', 'Cormorant.ttf', 44, H / 2 + 100, CREAM)
        return f
    return r
def S_split():
    def r(t, d):
        a = grade(cam(img('x01_c'), 1.3, 0.5 - 0.03 * t, 0.5), 'red'); b = grade(cam(img('x01_d'), 1.3, 0.45 + 0.03 * t, 0.5), 'gold')
        k = ease(t / 0.6); edge = W / 2 + 40 * math.sin(t * 2)
        m = np.clip((X[:1] - edge) / 3 + 0.5, 0, 1)[..., None] if k >= 1 else np.clip((X[:1] - (W * (1 - k) + edge * k)) / 3 + 0.5, 0, 1)[..., None]
        f = a * (1 - m) + b * m; f[:, int(edge) - 3:int(edge) + 3] = np.array(GOLD) / 255
        f = f * VIG
        put(f, tsprite('MAARNE?', 'Cinzel.ttf', 110, (255, 120, 100), track=10), W * 0.25, H * 0.5, ease((t - 0.4) / 0.3), 1.2 - 0.2 * ease((t - 0.4) / 0.3))
        put(f, tsprite('YA BACHANE?', 'Cinzel.ttf', 110, GOLD, track=10), W * 0.75, H * 0.5, ease((t - 1.3) / 0.3), 1.2 - 0.2 * ease((t - 1.3) / 0.3))
        return f
    return r
def S_title():
    def r(t, d):
        f = grade(cam(img('x01_d'), 1.1 + 0.03 * t, 0.5, 0.45), 'gold') * 0.35 * VIG
        f = anim20.screen(f, MOTES['ember'].draw(t + 5) * 1.3)
        tb = 1.9; k = t - tb
        caption(f, t, 0.1, 2.2, 'Yeh kahani hai...', 'Cormorant.ttf', 64, H / 2, CREAM, 'slow')
        if k > 0:
            tr = int(26 - 18 * ease(k / 2.5))
            put(f, tsprite('MAHARANA PRATAP', 'Cinzel.ttf', 128, GOLD, track=tr), W / 2, H / 2 - 20, ease(k / 0.4), 1.06 - 0.06 * ease(k / 3))
            put(f, tsprite('MEWAR KA SHER · 1540 – 1597', 'Cormorant.ttf', 48, CREAM, track=8), W / 2, H / 2 + 110, ease((k - 0.8) / 0.6))
            f = anim20.screen(f, np.exp(-k * 3) * 0.6 * np.ones_like(f))
        return bloom(f, 0.5)
    return r
def S_counter():
    items = [(111.8, '1 AANKH', 'yuddh mein chali gayi'), (113.4, '1 HAATH', 'kat gaya'), (114.9, '1 PAIR', 'zakhmi'), (116.7, '80+ GHAAV', 'shareer par (kehte hain)')]
    t0 = N(109.0)
    def r(t, d):
        f = grade(cam(img('x02_d'), 1.05 + 0.08 * t / d, 0.5, 0.45), 'red') * 0.55 * VIG
        f = E_ash(f, t, d)
        for i, (ta, big, small) in enumerate(items):
            a = N(ta) - t0
            if t > a - 0.05:
                k = t - a; y = 250 + i * 160
                put(f, tsprite(big, 'Khand-Bold.ttf', 104, (255, 235, 220) if i < 3 else (255, 90, 70)), W * 0.70, y, ease(k / 0.2), 1.3 - 0.3 * ease(k / 0.25), anchor='l')
                put(f, tsprite(small, 'Cormorant.ttf', 40, CREAM), W * 0.70, y + 66, ease((k - 0.2) / 0.4), anchor='l')
                if k < 0.25: f = np.clip(f + (0.25 - k) * np.array([0.9, 0.1, 0.05]), 0, 1)
        return letterbox(f, 0.6)
    return r
def S_tree():
    def r(t, d):
        bg = np.ones((H, W, 3), np.float32) * np.array([0.86, 0.78, 0.62])
        if 'paper' not in _T: E_frame(np.zeros((H, W, 3), np.float32), 0, 1)
        f = np.clip(bg * (1 + _T['paper'] * 0.15) * VIG ** 0.6, 0, 1)
        ink = (60, 35, 20)
        nodes = [(0.3, 'RANA SANGA', 'dada'), (1.5, 'UDAI SINGH', 'pita'), (2.7, 'MAHARANA PRATAP', '')]
        for i, (ta, nm, rel) in enumerate(nodes):
            y = 230 + i * 300; k = t - ta
            if k > 0:
                put(f, tsprite(nm, 'Cinzel.ttf', 84 if i == 2 else 68, (130, 30, 20) if i == 2 else ink, track=6, shadow=False), W / 2, y, ease(k / 0.5), 1.1 - 0.1 * ease(k / 0.5))
                if rel: put(f, tsprite(rel, 'Cormorant.ttf', 40, (110, 80, 50), shadow=False), W / 2, y + 62, ease((k - 0.3) / 0.5))
            if i < 2 and k > 0.5:
                L = int(150 * ease((k - 0.5) / 0.6)); cv2.line(f, (W // 2, y + 95), (W // 2, y + 95 + L), (0.35, 0.2, 0.1), 4, cv2.LINE_AA)
        f = cam(f, 1.0 + 0.04 * t / d, 0.5, 0.5)
        return f
    return r

MONTAGE = [(0.0, 'x12_c', 'gold', '18 JUNE 1576'), (1.2, 'x13_c', 'red', None), (2.3, 'x12_e', 'teal', None),
           (3.3, 'x12_f', 'gold', None), (4.3, 'x13_a', 'gold', 'HALDIGHATI')]
def S_montage():
    words = [(5.5, 'EK RAJA.', CREAM, 110), (6.4, 'JO 25 SAAL TAK', CREAM, 96), (7.3, 'NAHI JHUKA.', GOLD, 150)]
    def r(t, d):
        if t < 5.35:
            k = max(j for j, m in enumerate(MONTAGE) if m[0] <= t); at, key, g, tx = MONTAGE[k]; u = t - at
            f = grade(cam(img(key), 1.03 + 0.08 * ease(u / 1.1), 0.5, 0.48), g); f = letterbox(f * VIG, 0.8)
            if tx: put(f, tsprite(tx, 'Cinzel.ttf', 92, GOLD, track=12), W / 2, H - 190, ease(u / 0.2), 1.15 - 0.15 * ease(u / 0.3))
            if u < 0.1: f = np.clip(f + (0.1 - u) * 9, 0, 1)
            return f
        f = np.zeros((H, W, 3), np.float32); f = anim20.screen(f, MOTES['ember'].draw(t) * 0.6)
        y = H / 2 - 150
        for i, (at, w, col, sz) in enumerate(words):
            if t > at: u = t - at; put(f, tsprite(w, 'Cinzel.ttf', sz, col, track=8), W / 2, y + i * 150, ease(u / 0.25), 1.2 - 0.2 * ease(u / 0.35))
        return f * (1 - ease((t - 8.4) / 0.6))
    return r

# ---------------- scene list: (start in ORIGINAL voice time or ('new', t)), renderer, transition-in, trans dur ----------------
def at(x): return x[1] if isinstance(x, tuple) else N(x)
SCENES = [
 (('new', 0.0), S_montage(), 'cut', 0.1),
 (0.0,   S_para('x01_a', 'dust', 1.02, 1.14, (0, 10), (30, -10), 0.25, 8, 'bleach', (E_dust, E_lb)), 'dip', 1.0),
 (4.5,   S_kb('x01_b', 1.15, 1.22, (0.38, 0.5), (0.62, 0.5), 'teal', shk=6, blur=9, extra=(E_dust, E_lb)), 'whip', 0.5),
 (9.6,   S_kb('x01_c', 1.05, 1.35, (0.5, 0.5), (0.5, 0.45), 'red', shk=10, extra=(E_lb, E_vigd)), 'flash', 0.4),
 (15.0,  S_shout(), 'dip', 0.6),
 (21.2,  S_para('x01_d', 'none', 1.16, 1.02, (-20, 0), (20, 0), 0.3, 10, 'gold', (E_rays, E_bloom, E_lb)), 'burn', 1.0),
 (33.3,  S_split(), 'glitch', 0.4),
 (36.0,  S_kb('x01_a', 1.25, 1.1, (0.55, 0.55), (0.45, 0.5), 'bw', extra=(E_ash, E_vigd, E_lb)), 'ink', 1.2),
 (50.4,  S_title(), 'flash', 0.5),
 (('new', GAP1), S_para('x02_a', 'none', 1.0, 1.22, (40, 20), (-40, -10), 0.35, 0, 'warm', (E_leak,)), 'dip', 1.2),
 (77.8,  S_para('x02_b', 'fire', 1.12, 1.0, (0, 0), (0, 10), 0.3, 6, 'warm', (E_bloom,)), 'fade', 1.2),
 (91.8,  S_kb('x02_a', 1.3, 1.15, (0.6, 0.45), (0.4, 0.5), 'sepia', extra=(E_frame,)), 'ink', 1.0),
 (99.1,  S_kb('x02_c', 1.35, 1.1, (0.5, 0.75), (0.5, 0.35), 'gold', extra=(E_bloom, E_lb)), 'zoom', 0.6),
 (109.0, S_counter(), 'flash', 0.4),
 (105.3, S_real('vijay_stambh_1', 'Vijay Stambh, Chittorgarh', fb='x02_c'), 'fade', 0.8),
 (120.2, S_kb('x02_e', 1.1, 1.3, (0.45, 0.5), (0.55, 0.5), 'teal', shk=9, extra=(E_ash, E_lb)), 'whip', 0.5),
 (127.0, S_kb('x02_d', 1.2, 1.05, (0.5, 0.5), (0.5, 0.45), 'sepia', extra=(E_vigd,)), 'burn', 1.0),
 (133.3, S_tree(), 'dip', 0.8),
 (('new', GAP2), S_para('x03_a', 'fire', 1.0, 1.2, (0, 0), (0, -10), 0.45, 0, 'night', (E_torch, E_vigd, E_lb)), 'dip', 1.2),
 (157.3, S_kb('x03_b', 1.2, 1.05, (0.5, 0.5), (0.48, 0.5), 'warm', extra=(E_bloom, E_torch)), 'fade', 1.2),
 (171.2, S_para('x03_d', 'none', 1.0, 1.18, (0, 0), (15, 0), 0.4, 0, 'moon', (E_heart, E_lb)), 'dip', 0.8),
 (184.1, S_kb('x03_c', 1.12, 1.22, (0.45, 0.5), (0.58, 0.5), 'night', shk=7, blur=5, extra=(E_torch, E_lb)), 'whip', 0.5),
 (194.0, S_black([(0.3, 4.4, 'Aur phir usne woh kiya...', 'Cormorant.ttf', 66, H / 2 - 40, CREAM, 'type'),
                  (1.8, 4.4, 'jo sochne se bhi dil kaanp jaata hai.', 'Cormorant.ttf', 54, H / 2 + 50, (200, 180, 160), 'fade')]), 'dip', 0.8),
 (198.6, S_kb('x03_b', 1.35, 1.2, (0.5, 0.6), (0.5, 0.5), 'moon', extra=(E_vigd, E_lb)), 'fade', 0.9),
 (203.9, S_kb('x03_d', 1.15, 1.4, (0.5, 0.5), (0.52, 0.45), 'red', shk=3, extra=(E_redpulse, E_lb)), 'glitch', 0.4),
 (212.0, S_kb('x03_e', 1.08, 1.2, (0.5, 0.5), (0.5, 0.48), 'bw', extra=(E_ash, E_vigd, E_lb)), 'dip', 1.4),
 (222.5, S_para('x04_a', 'none', 1.18, 1.0, (0, 20), (0, -20), 0.4, 8, 'gold', (E_rays, E_bloom, E_dust)), 'burn', 1.6),
]
SC = [(at(s), r, tr, td) for s, r, tr, td in SCENES]
OVER = [  # overlays on the global (new) timeline
 lambda f, t: topcap(f, t, N(0.6), N(4.2), 'JUN 1576  ·  ARAVALLI KI EK GHAATI', 'Cormorant.ttf', 44, H - 200, CREAM, 'type', 6),
 lambda f, t: topcap(f, t, N(26.5), N(32.9), 'Woh uska apna bhai tha...', 'Cormorant.ttf', 62, H - 200, CREAM, 'fade'),
 lambda f, t: topcap(f, t, N(44.5), N(50.2), '25 SAAL  ·  SIR NAHI JHUKA', 'Khand-Bold.ttf', 96, H / 2, GOLD, 'pop', 4),
 lambda f, t: chapter(f, t, GAP1 + 0.2, N(64.4), 'ADHYAY  1', 'MEWAR', 'Jhukna jiske khoon mein nahi tha'),
 lambda f, t: lower_third(f, t, N(68.5), N(75.0), 'MEWAR', 'Dakshin Rajasthan · Aravalli ke pahad'),
 lambda f, t: topcap(f, t, N(83.0), N(91.0), '"Raja nahi, Ekling ji ke DIWAN"', 'Playfair.ttf', 64, H - 200, GOLD, 'fade'),
 lambda f, t: lower_third(f, t, N(92.0), N(98.8), 'BAPPA RAWAL', 'Mewar vansh ke mahaan purvaj'),
 lambda f, t: lower_third(f, t, N(99.4), N(105.0), 'RANA KUMBHA', '32 kile · Vijay Stambh, Chittor'),
 lambda f, t: lower_third(f, t, N(109.2), N(111.6), 'RANA SANGA', 'Mewar ke Maharana'),
 lambda f, t: topcap(f, t, N(122.5), N(126.8), 'KHANWA  ·  1527  ·  RANA SANGA vs BABUR', 'Khand-Bold.ttf', 72, H - 210, CREAM, 'pop', 3),
 lambda f, t: chapter(f, t, GAP2 + 0.2, N(149.0), 'ADHYAY  2', 'PANNA DAI', 'Ek maa ki sabse badi qurbani'),
 lambda f, t: lower_third(f, t, N(160.7), N(164.0), 'UDAI SINGH', 'Maharana Pratap ke hone wale pita'),
 lambda f, t: lower_third(f, t, N(164.3), N(170.8), 'PANNA DAI', 'Udai Singh ki daai maa'),
 lambda f, t: lower_third(f, t, N(171.8), N(178.5), 'BANVEER', 'Gaddi hadapne aaya'),
 lambda f, t: topcap(f, t, N(198.8), N(203.4), 'Apne khud ke bete CHANDAN ko lita diya', 'Cormorant.ttf', 58, H - 200, CREAM, 'fade'),
 lambda f, t: topcap(f, t, N(204.6), N(207.0), '"Udai Singh kahan hai?"', 'RozhaOne-Regular.ttf', 80, H / 2, (255, 210, 200), 'type'),
 lambda f, t: topcap(f, t, N(217.1), N(222.0), 'Bina ek aansu bahaye.', 'Playfair.ttf', 66, H - 200, CREAM, 'slow'),
 lambda f, t: topcap(f, t, N(227.2), N(230.2), '...aur janm liya MAHARANA PRATAP ne', 'Cinzel.ttf', 60, H - 200, GOLD, 'fade', 2),
 lambda f, t: topcap(f, t, N(230.6), TOTAL - 3.2, 'Ek qurbani se shuru hui kahani', 'Playfair.ttf', 76, H / 2, CREAM, 'slow'),
 lambda f, t: topcap(f, t, TOTAL - 3.0, TOTAL - 0.2, 'Jaari hai...  ·  ADHYAY 3: KIKA', 'Cormorant.ttf', 44, H - 140, GOLD, 'fade', 4),
]

# ---------------- transitions ----------------
TRMAP = dict(ink='fade', burn='fade', glitch='cut', whip='cut', zoom='cut')   # clean, classy cuts/fades only
def trans(a, b, p, kind, t):
    kind = TRMAP.get(kind, kind)
    if kind == 'fade': return a * (1 - p) + b * p
    if kind in ('dip', 'black'): return a * max(0, 1 - 2 * p) if p < 0.5 else b * (2 * p - 1)
    if kind == 'flash':
        m = a * (1 - ss(p * 1.6 - 0.3)) + b * ss(p * 1.6 - 0.3); return np.clip(m + 1.6 * (4 * p * (1 - p)) ** 2, 0, 1)
    if kind == 'whip':
        e = ease(p); sh = int(W * e); blur = int(70 * math.sin(math.pi * p)) + 1
        out = np.empty_like(a); out[:, :W - sh] = a[:, sh:]; out[:, W - sh:] = b[:, :sh]
        return mblur(out, blur)
    if kind == 'zoom':
        za = cv2.resize(a, None, fx=1 + p * 0.8, fy=1 + p * 0.8); h, w = za.shape[:2]; za = za[(h - H) // 2:(h - H) // 2 + H, (w - W) // 2:(w - W) // 2 + W]
        k = int(40 * math.sin(math.pi * p)) * 2 + 1; m = za * (1 - ss(p * 2 - 0.5)) + b * ss(p * 2 - 0.5)
        return cv2.GaussianBlur(m, (k, k), 0) if k > 1 else m
    if kind == 'burn':
        m = a * (1 - ease(p)) + b * ease(p); return anim20.screen(m, leak(t * 3, 1.6 * math.sin(math.pi * p), 1.0))
    if kind == 'ink':
        if 'inkn' not in _T:
            n = np.random.default_rng(4).random((H // 24, W // 24)).astype(np.float32); n = cv2.resize(n, (W, H), interpolation=cv2.INTER_CUBIC)
            n = n * 0.7 + 0.3 * np.random.default_rng(6).random((H, W)).astype(np.float32); _T['inkn'] = cv2.GaussianBlur(n, (0, 0), 3)[..., None]
        m = np.clip((p * 1.3 - _T['inkn']) / 0.08 + 0.5, 0, 1); edge = np.exp(-((p * 1.3 - _T['inkn']) / 0.03) ** 2) * 0.6
        return np.clip(a * (1 - m) + b * m - edge * 0.5, 0, 1)
    if kind == 'glitch':
        base = a if p < 0.5 else b; out = base.copy(); r = np.random.default_rng(int(t * 100))
        for _ in range(9):
            y0 = r.integers(0, H - 40); hh = r.integers(10, 90); out[y0:y0 + hh] = np.roll(out[y0:y0 + hh], r.integers(-160, 160), 1)
        o = int(22 * math.sin(math.pi * p)); out[..., 0] = np.roll(out[..., 0], o, 1); out[..., 2] = np.roll(out[..., 2], -o, 1)
        return out
    return b

def frame(i):
    t = i / FPS; k = max(j for j, s in enumerate(SC) if s[0] <= t + 1e-9)
    s0, r0, _, _ = SC[k]; d0 = (SC[k + 1][0] if k + 1 < len(SC) else TOTAL) - s0
    f = r0(t - s0, d0)
    # incoming transition of next scene (starts td/2 before its cut)
    if k + 1 < len(SC):
        s1, r1, tr, td = SC[k + 1]
        if t > s1 - td / 2: d1 = (SC[k + 2][0] if k + 2 < len(SC) else TOTAL) - s1; f = trans(f, r1(t - s1, d1), (t - (s1 - td / 2)) / td, tr, t)
    if k > 0:
        tr, td = SC[k][2], SC[k][3]
        if t < s0 + td / 2:
            sp, rp, _, _ = SC[k - 1]; f = trans(rp(t - sp, s0 - sp), f, (t - (s0 - td / 2)) / td, tr, t)
    if t < 0.12: f = f * ease(t / 0.12)
    f = np.ascontiguousarray(f, dtype=np.float32)
    for o in OVER: f = o(f, t)
    f = f + GRAIN[i % 6] * 0.022
    if t > TOTAL - 1.5: f = f * ease((TOTAL - t) / 1.5)
    return (np.clip(f, 0, 1) * 255).astype(np.uint8)

def render_chunk(args):
    a, b, path = args
    p = subprocess.Popen([FF, '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p', path], stdin=subprocess.PIPE)
    for i in range(a, b):
        p.stdin.write(frame(i).tobytes())
        if (i - a) % 240 == 0: print(path[-12:], i, b, flush=True)
    p.stdin.close(); p.wait()

# ---------------- audio ----------------
def load(path, sr=SR):
    raw = subprocess.run([FF, '-loglevel', 'error', '-i', path, '-ac', '1', '-ar', str(sr), '-f', 'f32le', '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).copy()
def audio(path):
    n = int(TOTAL * SR); v = np.zeros(n, np.float32); src = load(f'{MP}/audio/test_upload.mp3')
    for (a, b), off in zip(SEGS, OFF):
        x = src[int(a * SR):int(b * SR)].copy(); fl = int(0.03 * SR); x[:fl] *= np.linspace(0, 1, fl); x[-fl:] *= np.linspace(1, 0, fl)
        i = int((a + off) * SR); v[i:i + len(x)] += x
    e0, e1 = int(N(19.1) * SR), int(N(21.3) * SR)                      # echo on the shout
    sh = v[e0:e1].copy()
    for dl, g in ((0.18, 0.45), (0.37, 0.28), (0.6, 0.16)):
        i = e0 + int(dl * SR); v[i:i + len(sh)] += sh[:max(0, min(len(sh), n - i))] * g
    v = v / (np.abs(v).max() + 1e-6) * 0.9
    env = np.convolve(np.abs(v), np.ones(int(0.4 * SR)) / int(0.4 * SR), 'same'); env = np.clip(env / (np.percentile(env, 95) + 1e-6), 0, 1)
    duck = 1 - 0.55 * np.clip(np.convolve(env, np.ones(int(2.0 * SR)) / int(2.0 * SR), 'same') * 1.6, 0, 1)   # slow, even ducking: no music swell in pauses
    m = np.zeros(n, np.float32)
    beds = [('Lightless_Dawn.mp3', 0, N(50.0), 0, 0.30), ('Heroic_Age.mp3', N(49.0), N(66.0), 0, 0.42), ('Teller_of_the_Tales.mp3', N(63.0), N(139.0), 0, 0.28),
            ('Meditation_Impromptu_02.mp3', GAP2 - 1.0, N(222.0), 0, 0.30), ('Heroic_Age.mp3', N(221.0), TOTAL, 20, 0.36)]
    for name, a, b, ofs, g in beds:
        x = load(f'{MUS}/{name}')[int(ofs * SR):]; L = int((b - a) * SR); x = np.resize(x, L) if len(x) < L else x[:L]
        fd = int(3.0 * SR); x[:fd] *= np.sin(np.linspace(0, np.pi / 2, fd)); x[-fd:] *= np.cos(np.linspace(0, np.pi / 2, fd))   # long equal-power crossfade
        i = int(a * SR); m[i:i + L] += x[:n - i] * g
    m *= duck
    if os.environ.get('NOMUSIC'): m[:] = 0                    # voice + sfx only (Shorts: music added in the app)
    s = np.zeros(n, np.float32); r = np.random.default_rng(3)
    def add(at, sig, g=1.0):
        i = int(at * SR); k = min(len(sig), n - i); s[i:i + k] += sig[:k] * g
    lp = lambda x, k: np.convolve(x, np.ones(k) / k, 'same')
    def whoosh(d=0.7): m_ = int(d * SR); return lp(r.normal(0, 1, m_), 25) * np.sin(np.pi * np.arange(m_) / m_) ** 2
    def boom(d=2.5, f0=52): tt = np.arange(int(d * SR)) / SR; return np.sin(2 * np.pi * (f0 * tt - 10 * tt ** 2)) * np.exp(-tt * 1.8) + lp(r.normal(0, 1, len(tt)), 60) * np.exp(-tt * 4) * 0.5
    def thump(f0=60, d=0.18): tt = np.arange(int(d * SR)) / SR; return np.sin(2 * np.pi * f0 * tt) * np.exp(-tt * 28)
    def wind(d): m_ = int(d * SR); w = lp(r.normal(0, 1, m_), 140); w /= np.abs(w).max() + 1e-6; return w * np.sin(np.pi * np.arange(m_) / m_)
    def clang(): tt = np.arange(int(1.2 * SR)) / SR; return sum(np.sin(2 * np.pi * f * tt) for f in (1250, 2730, 4110)) * np.exp(-tt * 6) / 3
    add(N(0), wind(15), 0.25)
    for at, _k, _g, _tx in MONTAGE: add(at, boom(1.6, 58), 0.5)
    for at in (1.2, 2.3, 3.3): add(at + 0.15, clang(), 0.3)
    for k in np.arange(0.0, 5.3, 0.55): add(k, thump(48, 0.3), 0.6)
    for at in (5.5, 6.4): add(at, thump(40, 0.5), 0.9)
    add(7.3, boom(3.0, 40), 0.9)
    for k in np.arange(N(4.6), N(14.8), 0.38):
        for off in (0, 0.08, 0.17): add(k + off, thump(85, 0.07), 0.35)
    add(N(9.6), clang(), 0.25); add(N(19.2), boom(2.0, 60), 0.5); add(N(52.3), boom(3.0), 0.8); add(N(111.8), boom(1.2, 70), 0.3)
    add(N(120.3), boom(2.0, 48), 0.5); add(N(122.8), boom(2.0, 44), 0.4)
    for k in np.arange(N(171.2), N(184.0), 0.9): add(k, thump(55), 0.5); add(k + 0.18, thump(50), 0.35)
    for k in np.arange(N(203.9), N(212.0), 0.75): add(k, thump(55), 0.6); add(k + 0.16, thump(50), 0.4)
    add(N(212.0), boom(3.5, 40), 0.35)
    mix = v + m * 0.55 + s * 0.5; mix = np.tanh(mix * 1.1) / np.tanh(1.1)
    with wave.open(path, 'w') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mix, -1, 1) * 32000).astype(np.int16).tobytes())

if __name__ == '__main__':
    nw = int(sys.argv[1]) if len(sys.argv) > 1 else 3; nf = int(TOTAL * FPS)
    only = sys.argv[2] if len(sys.argv) > 2 else None
    if only == 'stills':                                          # quick check frames
        for t in [2, 6, 12, 18, 20.5, 25, 34.5, 40, 47, 52.5, 56, 62, 80, 95, 102, 113, 121, 130, 136, 138, 152, 165, 175, 188, 192, 200, 208, 215, 225]:
            Image.fromarray(frame(int(t * FPS))).resize((640, 360)).save(f'{HERE}/stills/s_{t:05.1f}.jpg')
        sys.exit()
    print('total', TOTAL, 'frames', nf, flush=True)
    audio(f'{HERE}/ch1_audio.wav')
    import multiprocessing as mpc
    cuts = np.linspace(0, nf, nw + 1).astype(int); parts = [(cuts[i], cuts[i + 1], f'{HERE}/part_{i}.mp4') for i in range(nw)]
    with mpc.get_context('fork').Pool(nw) as pool: pool.map(render_chunk, parts)
    with open(f'{HERE}/parts.txt', 'w') as fh: fh.writelines(f"file '{p}'\n" for *_, p in parts)
    out = f'{HERE}/Ch1_Hook_Mewar_PannaDai.mp4'
    subprocess.run([FF, '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', f'{HERE}/parts.txt', '-i', f'{HERE}/ch1_audio.wav',
                    '-c:v', 'copy', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-shortest', out], check=True)
    print('done', out)
