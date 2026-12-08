"""Style samples for the Maharana Pratap documentary (same story beats, different looks).
usage: python3 make_styles.py double|silent|woodcut|gilded
Plates: ../assets/plates (local SD). Voices: Kokoro hm_omega lines from the chetak-shadow film.
"""
import sys, os, subprocess, numpy as np, cv2, soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy.signal import resample_poly, butter, sosfilt

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
PL = f'{ROOT}/assets/plates'; LIB = os.path.abspath(f'{ROOT}/../../studio/vendor/lemo-opuscar')
FONT = f'{LIB}/films/chetak-shadow/fonts'; VOX = f'{LIB}/films/chetak-shadow/voices'
FF = os.path.abspath(f'{ROOT}/../../studio/bin/ffmpeg')
W, H, FPS, DUR = 1920, 1080, 24, 22.0
BW, BH = 2304, 1296
STYLE = sys.argv[1]
rng = np.random.default_rng(3)
def font(name, size): return ImageFont.truetype(f'{FONT}/{name}', size)
def ss(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
def seg(t, a, b): return min(1, max(0, (t - a) / (b - a)))

def load(k, size=(BW, BH)):
    im = cv2.cvtColor(cv2.imread(f'{PL}/{k}.png'), cv2.COLOR_BGR2RGB)
    return cv2.resize(im, size, interpolation=cv2.INTER_CUBIC)

# ---------------- stylizers (return float RGB 0..1 at BW x BH) ----------------
PAPER = np.array([.94, .90, .82])
def paper_tex(w, h, k=.05, seed=1):
    r = np.random.default_rng(seed); n = r.standard_normal((h // 4, w // 4)).astype(np.float32)
    n = cv2.resize(cv2.GaussianBlur(n, (0, 0), 1.2), (w, h)); f = r.standard_normal((h, w)).astype(np.float32) * .3
    return 1 + k * (n + f)

def woodcut(im):
    g = cv2.cvtColor(im, cv2.COLOR_RGB2GRAY)
    g = cv2.createCLAHE(2.0, (8, 8)).apply(g).astype(np.float32) / 255
    g = cv2.GaussianBlur(g, (0, 0), 2.2)
    yy, xx = np.mgrid[0:BH, 0:BW]
    # gouge strokes follow a gentle wave, like a carved block
    wav = np.sin(xx / 140.0) * 9 + np.sin(yy / 90.0) * 5
    h1 = ((xx + yy + wav) % 13) < 4.5            # dense hatching
    h2 = ((xx - yy * .6 + wav) % 17) < 2.5       # sparse cross strokes
    ink = (g < .22) | ((g < .42) & h1) | ((g < .6) & h2 & h1)
    e = cv2.Canny((cv2.GaussianBlur(g, (0, 0), 3) * 255).astype(np.uint8), 30, 70)
    ink |= cv2.dilate(e, np.ones((3, 3), np.uint8)) > 0
    hsv = cv2.cvtColor(im, cv2.COLOR_RGB2HSV).astype(np.float32)
    red = ((hsv[..., 0] < 22) | (hsv[..., 0] > 165)) & (hsv[..., 1] > 120) & (hsv[..., 2] > 120)
    red = cv2.GaussianBlur(red.astype(np.float32), (0, 0), 3) > .5
    out = np.ones((BH, BW, 3), np.float32) * PAPER
    out[red] = [.78, .22, .12]
    out[ink] = [.10, .08, .07]
    return np.clip(out * paper_tex(BW, BH, .04)[..., None], 0, 1)

def miniature(im):
    small = cv2.resize(im, (912, 512), interpolation=cv2.INTER_AREA)
    for _ in range(3): small = cv2.bilateralFilter(small, 9, 40, 7)
    Z = small.reshape(-1, 3).astype(np.float32)
    _, lab, cen = cv2.kmeans(Z, 12, None, (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 20, 1), 2, cv2.KMEANS_PP_CENTERS)
    q = cen[lab.flatten()].reshape(small.shape).astype(np.uint8)
    hsv = cv2.cvtColor(q, cv2.COLOR_RGB2HSV).astype(np.float32); hsv[..., 1] = np.clip(hsv[..., 1] * 1.45, 0, 255); hsv[..., 2] = np.clip(hsv[..., 2] * 1.08 + 10, 0, 255)
    q = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2RGB)
    up = cv2.resize(q, (BW, BH), interpolation=cv2.INTER_CUBIC).astype(np.float32) / 255
    e = cv2.Canny(cv2.resize(cv2.cvtColor(q, cv2.COLOR_RGB2GRAY), (BW, BH)), 40, 100)
    e = cv2.GaussianBlur(cv2.dilate(e, np.ones((2, 2), np.uint8)).astype(np.float32) / 255, (0, 0), .8)[..., None]
    up = up * (1 - .75 * e) + np.array([.25, .12, .05]) * .75 * e
    return np.clip(up * paper_tex(BW, BH, .035, 5)[..., None], 0, 1)

def mono(im):
    g = cv2.cvtColor(im, cv2.COLOR_RGB2GRAY).astype(np.float32) / 255
    g = np.clip((g - .06) * 1.25, 0, 1) ** 1.1
    return np.repeat(g[..., None], 3, 2)

def plain(im): return im.astype(np.float32) / 255

# ---------------- camera ----------------
def kb(img, u, z0, z1, c0, c1):
    z = z0 + (z1 - z0) * u; cx = c0[0] + (c1[0] - c0[0]) * u; cy = c0[1] + (c1[1] - c0[1]) * u
    s = z * W / BW * (BW / W) ; scale = z * (W / BW) * (BW / W)
    # map: output pixel -> source; source viewport width = W / (z * W/BW) ... keep simple: z=1 shows whole plate
    k = W / BW * z
    M = np.float32([[k, 0, W / 2 - cx * BW * k], [0, k, H / 2 - cy * BH * k]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

# ---------------- text ----------------
def text_layer(lines, box=(W, H), y0=None, spacing=18):
    """lines: [(text, fontfile, size, rgba)] centered."""
    L = Image.new('RGBA', box, (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    hs = []
    for t, f, s, c in lines:
        fo = font(f, s); bb = d.textbbox((0, 0), t, font=fo); hs.append((bb, fo))
    tot = sum(b[3] - b[1] for b, _ in hs) + spacing * (len(lines) - 1)
    y = (box[1] - tot) / 2 if y0 is None else y0
    for (t, f, s, c), (bb, fo) in zip(lines, hs):
        d.text(((box[0] - (bb[2] - bb[0])) / 2 - bb[0], y - bb[1]), t, font=fo, fill=c); y += bb[3] - bb[1] + spacing
    return np.asarray(L).astype(np.float32) / 255

def over(img, L, a=1.):
    if a <= 0: return img
    al = L[..., 3:4] * a; return img * (1 - al) + L[..., :3] * al

def sub_layer(text, fg, bg=None, size=46, y=968, f='CormorantGaramond-SemiBold.ttf'):
    L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L); fo = font(f, size)
    bb = d.textbbox((0, 0), text, font=fo); w = bb[2] - bb[0]
    if bg: d.rounded_rectangle((W / 2 - w / 2 - 28, y - 14, W / 2 + w / 2 + 28, y + (bb[3] - bb[1]) + 22), 6, fill=bg)
    d.text((W / 2 - w / 2 - bb[0], y - bb[1]), text, font=fo, fill=fg)
    return np.asarray(L).astype(np.float32) / 255

# ---------------- shots ----------------
SHOTS = [  # plate, t0, t1, z0, z1, c0, c1
    ('p12_a', 0.0, 4.9, 1.00, 1.10, (.5, .5), (.55, .55)),
    ('p13_a', 4.5, 9.1, 1.08, 1.22, (.45, .45), (.52, .42)),
    ('p13_c', 8.7, 13.3, 1.05, 1.25, (.42, .5), (.36, .45)),
    ('p28_a', 12.9, 18.1, 1.18, 1.04, (.4, .55), (.45, .5)),
    ('p27_a', 17.7, 22.0, 1.02, 1.12, (.5, .5), (.5, .45)),
]
SUB1, SUB2 = 'Haldighati  ·  18 June 1576', 'Kehte hain, Chetak apne swami ke liye aakhri saans tak dauda.'
VO = [('L1', 1.0), ('L2', 13.6)]

def shots_frame(t, P):
    acc = None; wsum = 0
    for k, t0, t1, z0, z1, c0, c1 in SHOTS:
        if t < t0 or t > t1: continue
        w = min(seg(t, t0, t0 + .4) if t0 > 0 else 1, 1 - seg(t, t1 - .4, t1) if t1 < DUR else 1)
        fr = kb(P[k], ss(seg(t, t0, t1)), z0, z1, c0, c1)
        acc = fr * w if acc is None else acc + fr * w; wsum += w
    return acc / max(wsum, 1e-6)

# ================= STYLE RENDERERS =================
def build_double():
    P = {k: plain(load(k)) for k in ['p12_a', 'p13_a', 'p13_c', 'p28_a', 'p08_a', 'p27_a']}
    sil = load('p27_a'); g = cv2.cvtColor(sil, cv2.COLOR_RGB2GRAY)
    m = (g < 70).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    # keep the components that touch the horse-and-rider (the biggest ones above the horizon line)
    keep = np.zeros_like(m)
    for i in range(1, n):
        x, y, w, h, a = st[i]
        if a > 20000 and y < BH * .55: keep[lab == i] = 1
    keep = cv2.morphologyEx(keep, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    yy = np.mgrid[0:BH, 0:BW][0]; keep[yy > BH * .9] = 0
    mask = cv2.GaussianBlur(keep.astype(np.float32), (0, 0), 2.5)
    inner = [('p12_a', 0, 6.5), ('p13_c', 6.0, 11.0), ('p08_a', 10.5, 15.5), ('p13_a', 15.0, 22)]
    paper = np.ones((H, W, 3), np.float32) * np.array([.93, .91, .87])
    T1 = text_layer([('HALDIGHATI', 'CormorantGaramond-Bold.ttf', 92, (40, 30, 24, 255)), ('18 JUNE 1576', 'CormorantGaramond-Medium.ttf', 40, (120, 70, 40, 255))], y0=420); T1 = np.roll(T1, 560, 1)
    T2 = text_layer([('MAHARANA PRATAP', 'CormorantGaramond-Bold.ttf', 88, (40, 30, 24, 255)), ('Chetak · the horse who ran till his last breath', 'CormorantGaramond-SemiBoldItalic.ttf', 34, (120, 70, 40, 255))], y0=420); T2 = np.roll(T2, 540, 1)
    S1, S2 = sub_layer(SUB1, (50, 36, 28, 255)), sub_layer(SUB2, (50, 36, 28, 255))
    def frame(t):
        u = t / DUR; z = 1.0 + .12 * u
        mk = kb(np.repeat(mask[..., None], 3, 2), 0, z * 1.35, z * 1.35, (.47, .56), (.47, .56))[..., :1]
        acc = 0; ws = 0
        for k, a, b in inner:
            if t < a or t > b: continue
            w = min(seg(t, a, a + .8) if a > 0 else 1, 1 - seg(t, b - .8, b) if b < DUR else 1)
            acc = acc + kb(P[k], seg(t, a, b), 1.25, 1.1, (.5, .5), (.5, .45)) * w; ws += w
        fill = acc / max(ws, 1e-6)
        fill = 1 - (1 - np.clip(fill * 1.15, 0, 1)) * (1 - .22)   # lifted, airy
        yy = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
        edge = np.clip((yy - .78) / .2, 0, 1)                   # silhouette dissolves into paper at its base
        mk = mk * (1 - edge)
        bg = paper
        out = bg * (1 - mk) + fill * mk
        out = over(out, T1, ss(seg(t, .6, 1.6)) * (1 - ss(seg(t, 5.2, 6))))
        out = over(out, T2, ss(seg(t, 18.2, 19.2)))
        out = over(out, S1, min(ss(seg(t, 1, 1.3)), 1 - ss(seg(t, 5.0, 5.3))))
        out = over(out, S2, min(ss(seg(t, 13.6, 13.9)), 1 - ss(seg(t, 18.8, 19.1))))
        return out * (1 - ss(seg(t, DUR - 1.0, DUR)) * .0)
    return frame

def build_woodcut():
    P = {s[0]: woodcut(load(s[0])) for s in SHOTS}
    T1 = sub_layer('HALDIGHATI  ·  1576', (26, 20, 18, 255), (238, 228, 205, 245), 96, 70, 'CormorantGaramond-Bold.ttf')
    T2 = sub_layer('MAHARANA PRATAP', (26, 20, 18, 255), (238, 228, 205, 245), 96, 70, 'CormorantGaramond-Bold.ttf')
    S1, S2 = sub_layer(SUB1, (240, 230, 210, 255), (26, 20, 18, 235)), sub_layer(SUB2, (240, 230, 210, 255), (26, 20, 18, 235))
    band = np.ones((H, W, 1), np.float32); band[:150] = 0
    def frame(t):
        tq = np.floor(t * 12) / 12                                 # 12 fps "printed" stepping
        out = shots_frame(tq, P)
        # print registration jitter on each step
        j = int((tq * 12) % 3) - 1; out = np.roll(out, j, 1)
        out = over(out, T1, min(ss(seg(t, .6, 1.2)), 1 - ss(seg(t, 4.4, 4.9))))
        out = over(out, T2, ss(seg(t, 18.4, 19.0)))
        out = over(out, S1, min(ss(seg(t, 1, 1.3)), 1 - ss(seg(t, 5.0, 5.3))))
        out = over(out, S2, min(ss(seg(t, 13.6, 13.9)), 1 - ss(seg(t, 18.8, 19.1))))
        return out
    return frame

def build_gilded():
    PW, PH = 1560, 878
    P = {s[0]: miniature(load(s[0])) for s in SHOTS}
    # page: deep maroon with gold borders and floral dots
    page = Image.new('RGB', (W, H), (92, 20, 18)); d = ImageDraw.Draw(page)
    x0, y0 = (W - PW) // 2, 120
    gold = (212, 168, 76); gold2 = (160, 116, 44)
    for k, c in [(46, gold2), (40, gold), (30, (120, 26, 20)), (24, gold), (14, (30, 70, 52)), (8, gold)]:
        d.rectangle((x0 - k, y0 - k, x0 + PW + k, y0 + PH + k), outline=c, width=3 if k in (40, 24, 8) else 6)
    for x in range(x0 - 30, x0 + PW + 31, 30):
        for yy in (y0 - 19, y0 + PH + 19): d.ellipse((x - 5, yy - 5, x + 5, yy + 5), fill=gold); d.ellipse((x - 2, yy - 2, x + 2, yy + 2), fill=(170, 30, 30))
    for y in range(y0 - 30, y0 + PH + 31, 30):
        for xx in (x0 - 19, x0 + PW + 19): d.ellipse((xx - 5, y - 5, xx + 5, y + 5), fill=gold); d.ellipse((xx - 2, y - 2, xx + 2, y + 2), fill=(30, 110, 70))
    for cx, cy in [(x0 - 19, y0 - 19), (x0 + PW + 19, y0 - 19), (x0 - 19, y0 + PH + 19), (x0 + PW + 19, y0 + PH + 19)]:
        for r, c in [(26, gold), (18, (170, 30, 30)), (9, gold)]: d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=c)
    page = np.asarray(page).astype(np.float32) / 255 * paper_tex(W, H, .05, 9)[..., None]
    gm = np.zeros((H, W), np.float32); a = np.asarray(Image.fromarray((page * 255).astype(np.uint8))).astype(np.float32)
    gm = ((a[..., 0] > 150) & (a[..., 1] > 110) & (a[..., 2] < 120)).astype(np.float32)[..., None]
    TT = text_layer([('हल्दीघाटी  ·  18 जून 1576', 'YatraOne-Regular.ttf', 52, (232, 190, 96, 255))], box=(W, 110), y0=24)
    TE = text_layer([('महाराणा प्रताप', 'YatraOne-Regular.ttf', 54, (232, 190, 96, 255))], box=(W, 110), y0=24)
    S1 = sub_layer(SUB1, (240, 214, 150, 255), None, 40, 1022); S2 = sub_layer(SUB2, (240, 214, 150, 255), None, 40, 1022)
    xx = np.arange(W)[None, :, None]; yy = np.arange(H)[:, None, None]
    def frame(t):
        inner = shots_frame(t, P)
        pic = cv2.resize(inner, (PW, PH), interpolation=cv2.INTER_AREA)
        out = page.copy(); out[y0:y0 + PH, x0:x0 + PW] = pic
        sweep = np.exp(-(((xx + yy * .5) - (t % 6) / 6 * (W + H)) / 120.0) ** 2)
        out = out + gm * sweep * .45
        top = TT if t < 12 else TE
        a1 = min(ss(seg(t, .5, 1.3)), 1 - ss(seg(t, 11.3, 11.9))) if t < 12 else ss(seg(t, 12.2, 13))
        o2 = out[:110].copy(); out[:110] = over(o2, top, a1)
        out = over(out, S1, min(ss(seg(t, 1, 1.3)), 1 - ss(seg(t, 5.0, 5.3))))
        out = over(out, S2, min(ss(seg(t, 13.6, 13.9)), 1 - ss(seg(t, 18.8, 19.1))))
        return np.clip(out, 0, 1)
    return frame

SIL_SHOTS = [('IT1', 0, 3.4), ('p12_a', 3.4, 6.6, 1.0, 1.1, (.5, .5), (.55, .55)), ('p13_a', 6.6, 9.6, 1.1, 1.2, (.45, .45), (.5, .42)),
             ('p13_c', 9.6, 12.6, 1.1, 1.25, (.42, .5), (.36, .45)), ('IT2', 12.6, 16.8), ('p28_a', 16.8, 19.6, 1.15, 1.05, (.4, .55), (.45, .5)), ('IT3', 19.6, 22.0)]
def build_silent():
    P = {s[0]: mono(load(s[0])) for s in SIL_SHOTS if s[0].startswith('p')}
    def card(lines):
        L = Image.new('RGB', (W, H), (14, 12, 10)); d = ImageDraw.Draw(L); c = (225, 215, 195)
        d.rectangle((150, 110, W - 150, H - 110), outline=c, width=4); d.rectangle((170, 130, W - 170, H - 130), outline=c, width=1)
        for cx, cy in [(150, 110), (W - 150, 110), (150, H - 110), (W - 150, H - 110)]: d.ellipse((cx - 16, cy - 16, cx + 16, cy + 16), outline=c, width=3)
        lay = text_layer([(t, f, s, c + (255,)) for t, f, s in lines], spacing=30)
        im = np.asarray(L).astype(np.float32) / 255
        return over(im, lay)
    C1 = card([('हल्दीघाटी', 'YatraOne-Regular.ttf', 120), ('18 जून, 1576', 'YatraOne-Regular.ttf', 60), ('Haldighati  ·  18 June 1576', 'CormorantGaramond-SemiBoldItalic.ttf', 44)])
    C2 = card([('“कहते हैं, चेतक अपने स्वामी के लिए', 'YatraOne-Regular.ttf', 64), ('आखिरी साँस तक दौड़ा।”', 'YatraOne-Regular.ttf', 64), ('They say Chetak ran for his master till his last breath.', 'CormorantGaramond-SemiBoldItalic.ttf', 42)])
    C3 = card([('महाराणा प्रताप', 'YatraOne-Regular.ttf', 130), ('MAHARANA PRATAP', 'CormorantGaramond-Bold.ttf', 56), ('TY Chronicles', 'CormorantGaramond-SemiBoldItalic.ttf', 38)])
    cards = {'IT1': C1, 'IT2': C2, 'IT3': C3}
    yy, xx = np.mgrid[0:H, 0:W]; r = np.hypot((xx - W / 2) / (W / 2), (yy - H / 2) / (H / 2))
    vig = (1 - .55 * np.clip(r - .35, 0, 1) ** 1.4)[..., None].astype(np.float32)
    sepia = np.array([1.0, .93, .78], np.float32)
    def frame(t):
        tq = np.floor(t * 16) / 16
        for s in SIL_SHOTS:
            if s[1] <= tq < s[2]: break
        u = (tq - s[1]) / (s[2] - s[1])
        if s[0] in cards: img = cards[s[0]].copy()
        else:
            img = kb(P[s[0]], ss(u), *s[3:])
            iris = np.clip((np.hypot(xx - W / 2, yy - H / 2) - 1300 * min(1, (tq - s[1]) / .35)) / 20, 0, 1)[..., None]
            img = img * (1 - iris)
            if s[2] - tq < .35: img = img * (1 - np.clip((np.hypot(xx - W / 2, yy - H / 2) - 1300 * (s[2] - tq) / .35) / 20, 0, 1)[..., None])
        fl = 1 + .06 * np.sin(tq * 37) + .04 * rng.standard_normal()
        g = rng.standard_normal((H // 2, W // 2)).astype(np.float32); g = cv2.resize(g, (W, H))[..., None] * .06
        img = (img * fl + g) * vig * sepia
        for _ in range(rng.integers(0, 3)):            # scratches + dust
            x = int(rng.integers(0, W)); img[:, x:x + 2] = img[:, x:x + 2] * .5 + .45
        for _ in range(rng.integers(0, 6)):
            x, y = int(rng.integers(0, W)), int(rng.integers(0, H)); cv2.circle(img, (x, y), int(rng.integers(2, 6)), (0.05, .04, .03), -1)
        dy = int(round(2 * np.sin(tq * 9.0) + rng.standard_normal() * .6))
        img = np.roll(img, dy, 0)
        return np.clip(img, 0, 1)
    return frame

# ================= AUDIO =================
SR = 48000; N = int(DUR * SR)
def tt(d): return np.arange(int(d * SR)) / SR
def bp(x, a, b): return sosfilt(butter(2, [a, b], 'band', fs=SR, output='sos'), x)
def lp(x, f): return sosfilt(butter(2, f, 'low', fs=SR, output='sos'), x)
def hp(x, f): return sosfilt(butter(2, f, 'high', fs=SR, output='sos'), x)
noise = lambda d: rng.standard_normal(int(d * SR))
def put(buf, s, t, v=1.):
    i = int(t * SR); s = s[:max(0, len(buf) - i)]; buf[i:i + len(s)] += s * v
def pluck(f, d=1.5, b=.996):        # Karplus-Strong (santoor / piano-ish)
    n = int(SR / f); buf = rng.uniform(-1, 1, n); out = np.zeros(int(d * SR))
    for i in range(len(out)):
        out[i] = buf[i % n]; buf[i % n] = b * .5 * (buf[i % n] + buf[(i + 1) % n])
    return out
def piano(f, d=1.4):
    t = tt(d); s = sum(np.sin(2 * np.pi * f * k * t) * np.exp(-t * (2 + k * 1.2)) / k for k in range(1, 7)); return s * np.minimum(1, t * 200) * .25
def drone(d):
    t = tt(d); s = sum(np.sin(2 * np.pi * f * t + i) * a for i, (f, a) in enumerate([(73.4, 1), (110, .6), (146.8, .5), (220, .25)]))
    return lp(s * (1 + .2 * np.sin(2 * np.pi * .7 * t)), 1200) * .06
def reed(f0, d):
    t = tt(d); ph = 2 * np.pi * np.cumsum(f0 * (1 + .006 * np.sin(2 * np.pi * 5.2 * t) * np.minimum(1, t * 2))) / SR
    s = sum(np.sin(ph * k) * (.8 ** k) for k in range(1, 10)); return bp(s, 250, 5000) * np.minimum(1, t * 6) * np.minimum(1, (d - t) * 4) * .06
def boom(v=1):
    t = tt(2.5); return (np.sin(2 * np.pi * (45 + 40 * np.exp(-t * 8)) * t) * np.exp(-t * 1.6) + lp(noise(2.5), 200) * np.exp(-t * 3) * .5) * .6 * v
def dhol(v=1):
    t = tt(.5); f = 70 + 60 * np.exp(-t * 30); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7) * v
def tik(v=1): t = tt(.12); return hp(noise(.12), 1800) * np.exp(-t * 45) * .5 * v
def whoosh(v=1, d=.6): t = tt(d); return bp(noise(d), 400, 3000) * np.sin(np.pi * t / d) ** 2 * .25 * v
def hoof(v=1): t = tt(.09); return (lp(noise(.09), 900) * 2 + np.sin(2 * np.pi * 160 * t)) * np.exp(-t * 60) * .35 * v
def gong(v=1, d=4.):
    t = tt(d); s = sum(np.sin(2 * np.pi * f * t) * np.exp(-t * (.6 + i * .25)) / (i + 1) ** .5 for i, f in enumerate([110, 162, 231, 297, 383])); return s * .3 * v

def audio(style):
    M = np.zeros(N + SR); V = np.zeros(N + SR)
    if style != 'silent':
        for k, t in VO:
            x, sr = sf.read(f'{VOX}/{k}.wav'); x = resample_poly(x, SR, sr); put(V, x / np.abs(x).max() * .8, t)
    cuts = [s[1] for s in SHOTS[1:]]
    if style == 'double':
        put(M, drone(DUR), 0)
        for c in [0.2] + cuts: put(M, boom(.7), c)
        for st, f, d in [(2, 293.6, 2), (4.5, 311.1, 1.2), (6, 293.6, 2), (9, 261.6, 1.5), (11, 233.1, 2.5), (14.5, 220, 2), (17, 293.6, 3), (20, 220, 2)]: put(M, reed(f, d), st)
    elif style == 'woodcut':
        put(M, drone(DUR) * .7, 0)
        t = 4.5
        while t < 13.2:
            k = int(round((t - 4.5) / .3)) % 8
            if k in (0, 3, 6): put(M, dhol(.8), t)
            if k in (2, 4, 7): put(M, tik(.8), t)
            if k % 2: put(M, hoof(.5), t + .08)
            t += .3
        for c in cuts: put(M, whoosh(.9), c - .3)
        put(M, gong(1.2, 5), 8.7); put(M, gong(.6, 4), 17.7)
        for st, f, d in [(13.2, 293.6, 1.2), (14.4, 311.1, .6), (15, 293.6, .8), (15.8, 261.6, .6), (16.4, 233.1, 1.4), (18, 220, 1.0), (19.2, 293.6, 2.5)]: put(M, reed(f, d), st)
    elif style == 'gilded':
        put(M, drone(DUR), 0)
        scale = [293.6, 311.1, 370, 392, 440, 466.2, 554.4, 587.3]   # bhairav-like flavour
        seq = [0, 2, 3, 4, 3, 2, 1, 0, 4, 5, 4, 3, 2, 3, 1, 0]
        t = .5; i = 0
        while t < DUR - 1.5:
            f = scale[seq[i % len(seq)]] * (1 if (i // 16) % 2 == 0 else .5)
            put(M, pluck(f, 1.2) * .22, t); put(M, pluck(f * 2, .6) * .06, t + .12); t += .36 if 4 < t < 13 else .52; i += 1
        for c in cuts: put(M, gong(.35, 3), c)
    elif style == 'silent':
        mel = [(0.3, 'D4'), (1.0, 'F4'), (1.7, 'A4'), (2.4, 'D5'), (3.4, 'C5'), (3.9, 'A4'), (4.4, 'F4'), (5.0, 'G4'), (5.5, 'A4'), (6.6, 'A4'), (6.9, 'C5'), (7.2, 'D5'), (7.5, 'F5'), (7.8, 'E5'), (8.1, 'D5'), (8.4, 'C5'),
               (9.6, 'D5'), (9.75, 'D5'), (9.9, 'D5'), (10.2, 'F5'), (10.5, 'E5'), (10.8, 'D5'), (11.1, 'A4'), (11.7, 'D5'), (12.6, 'D4'), (13.4, 'F4'), (14.2, 'E4'), (15.0, 'D4'), (16.8, 'A3'), (17.6, 'D4'), (18.4, 'F4'), (19.6, 'D4'), (20.2, 'A3'), (20.8, 'D3')]
        nf = {'A3': 220, 'D3': 146.8, 'D4': 293.7, 'E4': 329.6, 'F4': 349.2, 'G4': 392, 'A4': 440, 'C5': 523.3, 'D5': 587.3, 'E5': 659.3, 'F5': 698.5}
        for t, n in mel: put(M, piano(nf[n]), t); put(M, piano(nf[n] / 2) * .6, t)
        for t in np.arange(0, DUR, 1.2): put(M, piano(73.4, 1.0) * .5, t)
        t = tt(DUR); proj = hp(noise(DUR), 1500) * .02 * (1 + np.sign(np.sin(2 * np.pi * 16 * t))) ; M[:len(proj)] += proj
    env = np.convolve(np.abs(V), np.ones(int(.08 * SR)) / int(.08 * SR), 'same'); M *= 1 - .45 * np.clip(env * 6, 0, 1)
    out = (M + V)[:N]; fade = np.clip((DUR - np.arange(N) / SR) / 1.2, 0, 1); out *= fade
    out = np.tanh(out / (np.abs(out).max() + 1e-9) * 1.5) * .89
    return np.stack([out, out], 1)

# ================= main =================
if __name__ == '__main__':
    NAME = {'double': 'Sample2_Double_Exposure', 'silent': 'Sample3_Silent_Film_1920s', 'woodcut': 'Sample5_Woodcut_Print', 'gilded': 'Sample4_Gilded_Miniature'}[STYLE]
    frame = {'double': build_double, 'silent': build_silent, 'woodcut': build_woodcut, 'gilded': build_gilded}[STYLE]()
    tmp = f'/tmp/{NAME}'; os.makedirs(tmp, exist_ok=True)
    if '--still' in sys.argv:
        for t in [float(x) for x in sys.argv[sys.argv.index('--still') + 1].split(',')]:
            cv2.imwrite(f'{tmp}/s_{t}.jpg', cv2.cvtColor((frame(t) * 255).astype(np.uint8), cv2.COLOR_RGB2BGR))
        print(tmp); sys.exit()
    sf.write(f'{tmp}/a.wav', audio(STYLE), SR)
    p = subprocess.Popen([FF, '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', f'{tmp}/a.wav',
                          '-c:v', 'libx264', '-crf', '19', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', f'{HERE}/{NAME}.mp4'], stdin=subprocess.PIPE)
    for i in range(int(DUR * FPS)):
        p.stdin.write((np.clip(frame(i / FPS), 0, 1) * 255).astype(np.uint8).tobytes())
        if i % 96 == 0: print(NAME, i, flush=True)
    p.stdin.close(); p.wait(); print('done', f'{HERE}/{NAME}.mp4')
