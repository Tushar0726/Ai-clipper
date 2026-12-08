"""Animated Haldighati battle map (schematic, not to scale): terrain, unit blocks with icons, marches with dust,
charges, clash bursts, smoke, captions, camera moves. Output: maps/Haldighati_battle_map.mp4
usage: python3 battle_map.py [--still t1,t2,..]"""
import os, sys, math, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy.signal import butter, sosfilt
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__)); MPD = os.path.dirname(HERE)
FF = os.path.abspath(f'{MPD}/../../studio/bin/ffmpeg'); FONTS = os.path.abspath(f'{MPD}/../../bharat_itihaas/assets/fonts')
F = lambda n, s: ImageFont.truetype(f'{FONTS}/{n}', s)
W, H, FPS = 1920, 1080, 24
WW, WH = 3840, 2160                                     # world size
rng = np.random.default_rng(4)
def ss(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)
def seg(t, a, b): return min(1, max(0, (t - a) / (b - a)))
def lerp(a, b, u): return a + (b - a) * u
SAF, MUG, INK = (214, 112, 24), (40, 120, 70), (52, 36, 24)

# ---------------- terrain (world) ----------------
PASS = [(160, 1320), (420, 1250), (650, 1300), (900, 1210), (1150, 1240), (1400, 1150), (1650, 1170), (1900, 1100)]
RIVER = [(-50, 330), (600, 420), (1300, 360), (2000, 470), (2700, 400), (3400, 520), (3900, 470)]
def smooth_poly(pts, n=24):
    pts = np.array(pts, np.float32); out = []
    for i in range(len(pts) - 1):
        p0, p1, p2, p3 = pts[max(0, i - 1)], pts[i], pts[i + 1], pts[min(len(pts) - 1, i + 2)]
        for k in range(n):
            t = k / n; t2, t3 = t * t, t * t * t
            out.append(.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    out.append(pts[-1]); return np.array(out)
def terrain():
    r = np.random.default_rng(9)
    def noise(cell, seed):
        g = np.random.default_rng(seed).standard_normal((WH // cell + 2, WW // cell + 2)).astype(np.float32)
        return cv2.resize(g, (WW, WH), interpolation=cv2.INTER_CUBIC)
    yy, xx = np.mgrid[0:WH, 0:WW].astype(np.float32)
    h = .55 * noise(220, 1) + .3 * noise(90, 2) + .15 * noise(40, 3)
    hills = np.clip((2050 - xx) / 350, 0, 1)                                                       # Aravalli to the west
    hills = np.maximum(hills, np.clip((260 - yy) / 260, 0, 1) * .6)                            # northern ridge
    m = np.zeros((WH, WW), np.uint8); cv2.polylines(m, [smooth_poly(PASS).astype(np.int32)], False, 255, 150)
    passm = cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), 25)
    elev = np.clip(hills * (1.0 + .6 * h) - passm * 1.3, 0, 2)
    gx = cv2.Sobel(elev, cv2.CV_32F, 1, 0, ksize=5); gy = cv2.Sobel(elev, cv2.CV_32F, 0, 1, ksize=5)
    shade = np.clip(1 - .03 * (gx * .7 + gy * .7), .45, 1.35)
    paper = np.array([228, 210, 170], np.float32) * (1 + .03 * noise(60, 7) + .015 * r.standard_normal((WH, WW)).astype(np.float32))[..., None]
    hillc = np.array([150, 112, 66], np.float32); plain = np.array([222, 196, 140], np.float32)            # haldi-yellow plain
    k = np.clip(elev, 0, 1)[..., None]
    img = paper * .55 + (plain * (1 - k) + hillc * k) * .45
    img = img * shade[..., None]
    # pass floor: bright turmeric
    img = img * (1 - passm[..., None] * .5) + np.array([236, 190, 90], np.float32) * passm[..., None] * .5
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    # contour hatching on hills
    for _ in range(7000):
        x, y = r.uniform(0, 2100), r.uniform(0, WH)
        e = elev[int(y), int(x)]
        if e < .45 or passm[int(y), int(x)] > .2: continue
        s = 10 + 14 * min(1, e); d.line((x - s, y + s * .5, x, y - s * .5, x + s, y + s * .5), fill=(90, 62, 36), width=4); d.line((x, y - s * .5, x + s, y + s * .5), fill=(60, 40, 22), width=5)
    # cliff edges of the narrow pass
    sp = smooth_poly(PASS)
    for off in (-78, 78):
        edge = [(x, y + off) for x, y in sp]; d.line(edge, fill=(70, 45, 25), width=7)
        for i in range(0, len(edge), 3):
            x, y = edge[i]; d.line((x, y, x + r.uniform(-8, 8), y + (26 if off > 0 else -26)), fill=(80, 52, 30), width=4)
    # river Banas
    rv = smooth_poly(RIVER); d.line([tuple(p) for p in rv], fill=(90, 130, 150), width=22); d.line([tuple(p) for p in rv], fill=(140, 175, 190), width=10)
    # Rakt Talai pond, trees, fields, villages
    d.ellipse((2060, 1300, 2260, 1400), fill=(120, 150, 160), outline=(80, 100, 110), width=4)
    for _ in range(140):
        x, y = r.uniform(2100, 3800), r.uniform(600, 2100)
        if r.random() < .5: d.ellipse((x - 14, y - 14, x + 14, y + 14), fill=(110, 120, 70)); d.line((x, y + 14, x, y + 26), fill=(80, 60, 40), width=4)
    for _ in range(40):
        x, y = r.uniform(2300, 3700), r.uniform(1500, 2100); w = r.uniform(80, 180)
        d.rectangle((x, y, x + w, y + w * .6), outline=(170, 140, 90), width=2)
    for cx, cy in [(2720, 850), (3380, 640)]:
        for _ in range(12):
            x, y = cx + r.uniform(-70, 70), cy + r.uniform(-50, 50); d.rectangle((x, y, x + 22, y + 16), fill=(140, 90, 60)); d.polygon([(x - 4, y), (x + 11, y - 12), (x + 26, y)], fill=(110, 60, 40))
    im = im.filter(ImageFilter.GaussianBlur(.6))
    a = np.asarray(im).astype(np.float32) / 255
    vig = 1 - .35 * np.clip(np.hypot((xx - WW / 2) / (WW / 2), (yy - WH / 2) / (WH / 2)) - .6, 0, 1)
    return a * vig[..., None]

# ---------------- units ----------------
class U:
    def __init__(s, side, name, kind, keys, w=170, h=70):
        s.side, s.name, s.kind, s.keys, s.w, s.h = side, name, kind, keys, w, h   # keys: [(t, x, y, alpha)]
    def at(s, t):
        k = s.keys
        if t <= k[0][0]: return k[0][1:]
        for a, b in zip(k, k[1:]):
            if t <= b[0]:
                u = ss((t - a[0]) / max(1e-6, b[0] - a[0])); return tuple(lerp(p, q, u) for p, q in zip(a[1:], b[1:]))
        return k[-1][1:]
    def vel(s, t): a = s.at(t - .05); b = s.at(t + .05); return ((b[0] - a[0]) / .1, (b[1] - a[1]) / .1)

T = dict(reveal=0, march0=4.5, march1=12.5, mewar0=12.5, mewar1=17, charge0=18, clash=20.5, flee0=21.5, flee1=26, melee0=27, melee1=36, pratap0=36.5, pratap1=40, jhala0=44, withdraw0=45.5, withdraw1=52, end=56)
MOL = (3380, 640)
UNITS = [
    # Mughal army marches from Molela camp
    U('m', 'Mughal Harawal', 'cav', [(4.5, *MOL, 0), (5.2, *MOL, 1), (12, 2280, 1180, 1), (20.5, 2280, 1180, 1), (23, 2650, 1160, 1), (26, 3000, 1000, .55), (29, 2600, 1110, 1), (56, 2600, 1110, 1)]),
    U('m', 'Asaf Khan', 'cav', [(5.0, *MOL, 0), (5.7, *MOL, 1), (12.3, 2470, 1320, 1), (27, 2470, 1320, 1), (31, 2600, 1330, 1), (56, 2600, 1330, 1)]),
    U('m', 'Mughal baayan dasta', 'cav', [(5.4, *MOL, 0), (6.1, *MOL, 1), (12.5, 2420, 920, 1), (21.5, 2420, 920, 1), (25.5, 3400, 540, .5), (28, 3600, 480, 0), (56, 3600, 480, 0)]),
    U('m', 'Mughal daayan dasta', 'cav', [(5.8, *MOL, 0), (6.5, *MOL, 1), (12.8, 2500, 1540, 1), (27, 2500, 1540, 1), (31, 2600, 1530, 1), (56, 2600, 1530, 1)]),
    U('m', 'Raja Man Singh', 'ele', [(6.2, *MOL, 0), (6.9, *MOL, 1), (13.2, 2830, 1220, 1), (56, 2830, 1220, 1)], 190, 76),
    U('m', 'Reserve sena', 'inf', [(6.8, *MOL, 0), (7.5, *MOL, 1), (13.6, 3020, 1360, 1), (56, 3020, 1360, 1)]),
    # Mewar army in the pass and hills
    U('r', 'Hakim Khan Sur', 'cav', [(12.6, 1640, 1170, 0), (13.3, 1640, 1170, 1), (18, 1640, 1170, 1), (20.5, 2160, 1170, 1), (23, 2520, 1150, 1), (27, 2290, 1110, 1), (56, 2290, 1110, 1)]),
    U('r', 'Ram Shah Tanwar', 'cav', [(13.4, 1560, 900, 0), (14.1, 1560, 900, 1), (19, 1560, 900, 1), (22, 2040, 1010, 1), (27, 2290, 920, 1), (56, 2290, 920, 1)]),
    U('r', 'Maharana Pratap', 'cav', [(14.2, 1300, 1170, 0), (14.9, 1300, 1170, 1), (20, 1300, 1170, 1), (24, 1900, 1220, 1), (36.5, 2150, 1220, 1), (39.5, 2640, 1220, 1), (45.5, 2640, 1220, 1), (47.5, 2100, 1180, 1), (52, 1000, 1210, 1), (56, 600, 1260, 1)], 190, 76),
    U('r', 'Jhala Maan', 'cav', [(15.0, 1460, 1400, 0), (15.7, 1460, 1400, 1), (20, 1460, 1400, 1), (24, 2000, 1380, 1), (27, 2290, 1330, 1), (44, 2290, 1330, 1), (46.5, 2640, 1225, 1), (56, 2640, 1225, 1)]),
    U('r', 'Rana Punja (Bhil teer-andaaz)', 'arc', [(15.8, 1120, 820, 0), (16.5, 1120, 820, 1), (56, 1120, 820, 1)], 260, 80),
    U('r', 'Bhil teer-andaaz', 'arc', [(16.4, 1150, 1560, 0), (17.1, 1150, 1560, 1), (56, 1150, 1560, 1)], 200, 80),
]
BURSTS = [(20.6, 2300, 1170, 1.2), (21.2, 2400, 1120, .9), (22.6, 2560, 1150, 1.0), (27.6, 2445, 1110, 1.0), (28.6, 2445, 1330, .9), (29.6, 2445, 930, .8), (31, 2445, 1220, .9),
          (32.5, 2445, 1110, 1.1), (34, 2445, 1330, .8), (39.3, 2740, 1220, 1.4), (41.5, 2445, 1110, .8), (45, 2700, 1225, 1.1)]
ARROWS = [  # side, t0, t1, points, label
    ('m', 4.8, 11.5, [MOL, (3000, 900), (2500, 1150)], 'Molela se Mughal sena'),
    ('r', 18.0, 20.3, [(1700, 1170), (1950, 1160), (2200, 1170)], 'Harawal ka hamla'),
    ('m', 21.8, 25.5, [(2420, 930), (2900, 760), (3350, 560)], 'Mughal dasta toota, bhaaga'),
    ('r', 36.6, 39.4, [(2160, 1220), (2400, 1220), (2700, 1220)], 'Man Singh par hamla'),
    ('r', 46.0, 51.5, [(2480, 1200), (1900, 1180), (1300, 1170), (700, 1260)], 'Maharana Pratap ranbhoomi se nikle'),
]
CAPS = [(0.4, 4.4, 'HALDIGHATI', '18 June 1576 · yuddh ka naksha'), (4.6, 12.4, '1 · MUGHAL SENA KA AAGMAN', 'Raja Man Singh Molela ke padaav se nikle'),
        (12.6, 17.8, '2 · GHAATI MEIN MEWAR', 'Haldighati ki sankari ghaati mein Maharana Pratap ki sena'), (18, 26.5, '3 · PEHLA VAAR', 'Hakim Khan Sur ke harawal ne Mughal sena ka agla hissa toda'),
        (26.7, 36.2, '4 · RAKT TALAI', 'Khamnor ke paas maidaan mein ghamasaan yuddh'), (36.4, 43.8, '5 · CHETAK AUR MAN SINGH', 'Maharana Pratap ka Mughal senapati ke haathi par hamla'),
        (44, 55.5, '6 · JHALA MAAN KA BALIDAAN', 'Jhala Maan ne shahi chhatra liya, Maharana Pratap ranbhoomi se nikle')]
PLACES = [(3380, 560, 'MOLELA', 'Mughal padaav'), (2720, 760, 'KHAMNOR', ''), (2160, 1420, 'RAKT TALAI', ''), (900, 1110, 'HALDIGHATI GHAATI', ''), (600, 300, 'BANAS NADI', '')]
def cam(t):
    keys = [(0, 1900, 1080, .5), (4.5, 2700, 1000, .62), (12.5, 2300, 1150, .7), (17.5, 1800, 1170, .62), (26, 2450, 1200, .8), (36, 2500, 1220, .95), (43.5, 2550, 1220, 1.0), (47, 1900, 1200, .75), (56, 1800, 1150, .55)]
    for a, b in zip(keys, keys[1:]):
        if t <= b[0]: u = ss((t - a[0]) / (b[0] - a[0])); return tuple(lerp(p, q, u) for p, q in zip(a[1:], b[1:]))
    return keys[-1][1:]

# ---------------- drawing ----------------
BASE = None
SMOKE = []   # (t0, x, y, r)
for t0, x, y, s in BURSTS:
    for k in range(6): SMOKE.append((t0 + k * .08, x + rng.normal(0, 40), y + rng.normal(0, 30), 60 * s * rng.uniform(.7, 1.3)))
def unit_icon(d, x, y, kind, col, z, a):
    s = 26 * z; c = (255, 245, 225, a)
    if kind == 'cav':      # horse head chevron + lance
        d.line([(x - s, y + s * .5), (x - s * .2, y - s * .6), (x + s * .5, y - s * .3), (x + s * .9, y + s * .1)], fill=c, width=max(2, int(4 * z)))
        d.line([(x - s * .9, y - s * .9), (x + s, y + s * .9)], fill=c, width=max(1, int(3 * z)))
    elif kind == 'ele':    # elephant: body + trunk
        d.ellipse((x - s, y - s * .6, x + s * .6, y + s * .5), outline=c, width=max(2, int(4 * z)))
        d.arc((x - s * 1.5, y - s * .3, x - s * .5, y + s * .9), 90, 270, fill=c, width=max(2, int(4 * z)))
    elif kind == 'arc':    # bow
        d.arc((x - s * .6, y - s, x + s * .6, y + s), 270, 90, fill=c, width=max(2, int(4 * z))); d.line([(x, y - s), (x, y + s)], fill=c, width=max(1, int(2 * z)))
        d.line([(x - s * .9, y), (x + s * .7, y)], fill=c, width=max(1, int(2 * z)))
    else:
        for i in (-1, 0, 1): d.line([(x + i * s * .5, y - s * .7), (x + i * s * .5, y + s * .7)], fill=c, width=max(2, int(4 * z)))
# ---------------- warrior sprites ----------------
DARK, SKIN = (52, 34, 22, 255), (120, 80, 52, 255)
SIDE = {'r': ((222, 118, 20, 255), (170, 70, 10, 255)), 'm': ((46, 140, 80, 255), (25, 90, 50, 255))}
def spr_cav(side, fr):
    c1, c2 = SIDE[side]; im = Image.new('RGBA', (170, 150), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    legs = {0: [((50, 85), (28, 128)), ((60, 88), (48, 130)), ((105, 85), (135, 122)), ((112, 85), (128, 130))],
            1: [((50, 85), (52, 130)), ((60, 88), (66, 130)), ((105, 85), (100, 130)), ((112, 85), (116, 130))]}[fr]
    for a, b in legs: d.line([a, b], fill=DARK, width=9)
    d.polygon([(38, 70), (12, 100), (20, 104), (44, 80)], fill=DARK)                                  # tail
    d.ellipse((34, 60, 128, 100), fill=DARK)                                                          # body
    d.polygon([(110, 68), (132, 30), (148, 32), (130, 78)], fill=DARK)                                # neck
    d.polygon([(132, 28), (162, 44), (158, 56), (136, 46)], fill=DARK); d.polygon([(136, 30), (140, 18), (145, 31)], fill=DARK)
    d.polygon([(60, 58), (104, 58), (100, 80), (64, 80)], fill=c2)                                    # saddle cloth
    d.polygon([(72, 62), (90, 62), (94, 26), (74, 26)], fill=c1)                                      # rider torso
    d.ellipse((74, 6, 92, 24), fill=SKIN); d.ellipse((72, 0, 94, 14), fill=c1)                        # head + turban
    d.line([(52, 48), (150, 0)], fill=(90, 60, 30, 255), width=4); d.polygon([(150, 0), (140, 2), (146, 9)], fill=(200, 200, 200, 255))   # spear
    d.line([(84, 34), (104, 30)], fill=c1, width=6)                                                   # arm
    return im
def spr_ele(side):
    c1, c2 = SIDE[side]; im = Image.new('RGBA', (230, 210), (0, 0, 0, 0)); d = ImageDraw.Draw(im); g = (88, 76, 66, 255)
    for x in (40, 70, 130, 160): d.rectangle((x, 140, x + 26, 205), fill=g)
    d.ellipse((20, 70, 200, 170), fill=g); d.ellipse((160, 70, 225, 140), fill=g)                     # body, head
    d.line([(210, 120), (222, 160), (212, 196), (200, 200)], fill=g, width=16, joint='curve')         # trunk
    d.polygon([(196, 128), (226, 150), (198, 140)], fill=(240, 232, 210, 255))                        # tusk
    d.polygon([(50, 80), (170, 80), (176, 140), (44, 140)], fill=c2)                                  # caparison
    d.rectangle((70, 40, 150, 82), fill=(200, 160, 60, 255)); d.rectangle((70, 40, 150, 82), outline=DARK, width=3)   # howdah
    d.pieslice((60, 0, 160, 70), 180, 360, fill=c1); d.line([(72, 35), (72, 42)], fill=DARK, width=4); d.line([(148, 35), (148, 42)], fill=DARK, width=4)
    d.ellipse((100, 22, 118, 40), fill=SKIN)
    return im
def spr_arc(side, fr):
    c1, c2 = SIDE[side]; im = Image.new('RGBA', (70, 120), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    st = 6 if fr else 0
    d.line([(30, 70), (22 - st, 118)], fill=DARK, width=7); d.line([(36, 70), (44 + st, 118)], fill=DARK, width=7)
    d.polygon([(22, 30), (44, 30), (42, 74), (24, 74)], fill=c1); d.ellipse((24, 8, 42, 28), fill=SKIN); d.ellipse((22, 2, 44, 16), fill=c1)
    d.arc((40, 10, 66, 80), 270, 90, fill=(90, 60, 30, 255), width=4); d.line([(53, 10), (53, 80)], fill=(150, 130, 100, 255), width=1)
    d.line([(40, 40), (56, 44)], fill=c1, width=5)
    return im
SPR = {}
def sprite(kind, side, fr, face, px_w):
    key = (kind, side, fr, face, int(px_w // 2) * 2)
    if key not in SPR:
        base = spr_cav(side, fr) if kind == 'cav' else spr_ele(side) if kind == 'ele' else spr_arc(side, fr)
        if face < 0: base = base.transpose(Image.FLIP_LEFT_RIGHT)
        w = max(6, key[4]); SPR[key] = base.resize((w, max(4, int(base.height * w / base.width))), Image.LANCZOS)
    return SPR[key]
def paste(ov, im, x, y, a):
    x, y = int(x), int(y)
    if x >= ov.width or y >= ov.height or x + im.width <= 0 or y + im.height <= 0: return
    if a < .99: im = im.copy(); im.putalpha(im.getchannel('A').point(lambda v: int(v * a)))
    cx0, cy0 = max(0, -x), max(0, -y); im = im.crop((cx0, cy0, min(im.width, ov.width - x), min(im.height, ov.height - y)))
    ov.alpha_composite(im, (x + cx0, y + cy0))
def formation(un):
    if un.kind == 'ele': return [('cav', -100, -22), ('cav', -100, 22), ('ele', 10, 8), ('cav', 115, -22), ('cav', 115, 22)]
    if un.kind == 'arc': return [('arc', -100 + 25 * i + (12 if r else 0), -18 + r * 30) for r in range(2) for i in range(8)]
    return [('cav', -55 + 55 * i + (25 if r % 2 else 0), -26 + r * 24) for r in range(3) for i in range(3)]
def draw_formation(ov, d, un, px, py, z, a, face, moving, t):
    col = SAF if un.side == 'r' else MUG
    d.ellipse((px - un.w * .62 * z, py - un.h * .2 * z, px + un.w * .62 * z, py + un.h * .75 * z), fill=(*col, int(55 * a)))   # coloured ground shadow
    items = sorted(formation(un), key=lambda s: s[2])
    for i, (kind, ox, oy) in enumerate(items):
        ww = {'cav': 62, 'ele': 150, 'arc': 24}[kind] * z
        fr = (int(t * 9 + i * .37) % 2) if moving else (1 if kind != 'arc' else 0)
        if kind == 'arc' and not moving: fr = 0
        sp = sprite(kind, un.side, fr, face, ww)
        bob = -abs(math.sin(t * 12 + i)) * 3 * z if moving else 0
        sx = px + ox * z * face - sp.width / 2; sy = py + oy * z - sp.height * .8 + bob
        paste(ov, sp, sx, sy, a)
    # banner
    fx, fy = px - 20 * z * face, py - un.h * .9 * z; ph = t * 6
    d.line([(fx, fy), (fx, fy - 70 * z)], fill=(60, 40, 20, int(255 * a)), width=max(2, int(4 * z)))
    pts = [(fx, fy - 70 * z)] + [(fx + face * k * 14 * z, fy - 70 * z + 4 * z * math.sin(ph + k) + k * 1.5 * z) for k in range(1, 5)] + \
          [(fx + face * k * 14 * z, fy - 44 * z + 4 * z * math.sin(ph + k) - k * 1.5 * z) for k in range(4, 0, -1)] + [(fx, fy - 44 * z)]
    d.polygon(pts, fill=(*col, int(255 * a)), outline=(40, 25, 15, int(200 * a)))

def frame(t):
    global BASE
    if BASE is None: BASE = terrain()
    cx, cy, z = cam(t)
    M = np.float32([[z, 0, W / 2 - cx * z], [0, z, H / 2 - cy * z]])
    bg = cv2.warpAffine(BASE, M, (W, H), flags=cv2.INTER_AREA if z < 1 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    S = lambda x, y: (x * z + W / 2 - cx * z, y * z + H / 2 - cy * z)
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov, 'RGBA')
    fl, fs = F('Cinzel.ttf', max(18, int(34 * z / .7))), F('Cormorant.ttf', max(16, int(28 * z / .7)))
    rev = ss(seg(t, .3, 2.5))
    for x, y, n, sub in PLACES:
        px, py = S(x, y); a = int(230 * rev); d.text((px - d.textlength(n, font=fl) / 2, py), n, font=fl, fill=(*INK, a))
        if sub: d.text((px - d.textlength(sub, font=fs) / 2, py + 40 * z / .7), sub, font=fs, fill=(110, 80, 50, a))
    # arrows
    for side, t0, t1, pts, lab in ARROWS:
        if t < t0: continue
        u = ss(seg(t, t0, t1)); fade = 1 - ss(seg(t, t1 + 4, t1 + 6))
        if fade <= 0: continue
        sp = smooth_poly(pts, 30); n = max(2, int(len(sp) * u)); pp = [S(*p) for p in sp[:n]]
        col = SAF if side == 'r' else (170, 40, 30); a = int(220 * fade)
        d.line(pp, fill=(*col, a), width=max(6, int(22 * z)), joint='curve')
        if n >= 2:
            (x0, y0), (x1, y1) = pp[-2], pp[-1]; ang = math.atan2(y1 - y0, x1 - x0); s = 46 * z / .7
            d.polygon([(x1 + math.cos(ang) * s, y1 + math.sin(ang) * s), (x1 + math.cos(ang + 2.3) * s, y1 + math.sin(ang + 2.3) * s), (x1 + math.cos(ang - 2.3) * s, y1 + math.sin(ang - 2.3) * s)], fill=(*col, a))
        if u > .5:
            mx, my = S(*sp[len(sp) // 2]); al = int(255 * fade * ss(seg(t, t0 + (t1 - t0) * .5, t0 + (t1 - t0) * .5 + .5)))
            tw = d.textlength(lab, font=fs); d.rounded_rectangle((mx - tw / 2 - 12, my - 58 * z, mx + tw / 2 + 12, my - 58 * z + 40 * z / .7), 6, fill=(240, 228, 200, int(al * .85)))
            d.text((mx - tw / 2, my - 56 * z), lab, font=fs, fill=(*col, al))
    # dust trails behind moving units
    for un in UNITS:
        for k in range(10):
            tt = t - k * .12; x, y, a = un.at(tt); vx, vy = un.vel(tt)
            if a <= 0 or math.hypot(vx, vy) < 40: continue
            px, py = S(x + rng.normal(0, 30), y + rng.normal(0, 20)); r = (20 + k * 6) * z
            d.ellipse((px - r, py - r, px + r, py + r), fill=(150, 120, 80, int(26 * (1 - k / 10) * a)))
    # smoke from bursts
    for t0, x, y, r in SMOKE:
        u = t - t0
        if 0 < u < 7:
            px, py = S(x + u * 15, y - u * 22); rr = r * (1 + u * .5) * z; d.ellipse((px - rr, py - rr, px + rr, py + rr), fill=(90, 80, 70, int(60 * (1 - u / 7))))
    # units
    for un in UNITS:
        x, y, a = un.at(t)
        if a <= .01: continue
        px, py = S(x, y); w, h = un.w * z, un.h * z; col = SAF if un.side == 'r' else MUG
        jit = 0
        if T['melee0'] < t < T['melee1'] and un.name not in ('Reserve sena', 'Rana Punja (Bhil teer-andaaz)', 'Bhil teer-andaaz'): jit = 4 * z * math.sin(t * 17 + x)
        px += jit
        al = int(235 * a)
        vx, vy = un.vel(t); moving = math.hypot(vx, vy) > 40
        face = (1 if vx > 0 else -1) if abs(vx) > 30 else (1 if un.side == 'r' else -1)
        draw_formation(ov, d, un, px, py, z, a, face, moving, t)
        if un.name == 'Maharana Pratap' or (un.name == 'Jhala Maan' and t > T['jhala0']):    # royal umbrella marker
            up = ss(seg(t, T['jhala0'], T['jhala0'] + 1)) if un.name == 'Jhala Maan' else 1 - ss(seg(t, T['jhala0'], T['jhala0'] + 1))
            if up > 0:
                ux, uy = px + w * .32, py - h * .9; r = 26 * z / .7
                d.pieslice((ux - r, uy - r, ux + r, uy + r), 180, 360, fill=(200, 30, 30, int(255 * up * a))); d.line([(ux, uy), (ux, uy + r * 1.3)], fill=(60, 30, 10, int(255 * up * a)), width=max(2, int(4 * z)))
        lf = F('Cormorant.ttf', max(16, int(30 * z / .7))); tw = d.textlength(un.name, font=lf)
        d.text((px - tw / 2, py + h / 2 + 6 * z), un.name, font=lf, fill=(30, 20, 12, al), stroke_width=2, stroke_fill=(240, 228, 200, int(al * .8)))
    # bursts
    for t0, x, y, s in BURSTS:
        u = t - t0
        if 0 <= u < .9:
            px, py = S(x, y); R = (45 + 80 * u) * s * z; a = int(255 * (1 - u / .9))
            pts = [(px + math.cos(k * math.pi / 8) * R * (1 if k % 2 else .45), py + math.sin(k * math.pi / 8) * R * (1 if k % 2 else .45)) for k in range(16)]
            d.polygon(pts, fill=(230, 70, 40, a), outline=(120, 20, 10, a)); r2 = R * .3; d.ellipse((px - r2, py - r2, px + r2, py + r2), fill=(255, 220, 150, a))
    # focus ring on Pratap / Man Singh
    if T['pratap0'] < t < 44:
        for nm in ('Maharana Pratap', 'Raja Man Singh'):
            un = [u for u in UNITS if u.name == nm][0]; x, y, _ = un.at(t); px, py = S(x, y); ph = (t * 1.3) % 1; R = (150 + 120 * ph) * z
            d.ellipse((px - R, py - R * .6, px + R, py + R * .6), outline=(255, 240, 200, int(200 * (1 - ph))), width=max(2, int(6 * z)))
    # captions (top-left plate)
    for a0, a1, title, sub in CAPS:
        al = min(ss(seg(t, a0, a0 + .5)), 1 - ss(seg(t, a1 - .4, a1)))
        if al <= 0: continue
        ft, fsb = F('Cinzel.ttf', 50), F('Cormorant.ttf', 34); tw = max(d.textlength(title, font=ft), d.textlength(sub, font=fsb))
        d.rectangle((60, 60, 60 + tw + 60, 200), fill=(30, 20, 14, int(200 * al))); d.rectangle((60, 60, 68, 200), fill=(*SAF, int(255 * al)))
        d.text((92, 76), title, font=ft, fill=(250, 236, 205, int(255 * al))); d.text((94, 144), sub, font=fsb, fill=(225, 205, 170, int(255 * al)))
    # legend
    lg = ss(seg(t, 13, 14)) * (1 - ss(seg(t, 54, 55.5)))
    if lg > 0:
        fsl = F('Cormorant.ttf', 30); x0, y0 = W - 470, H - 170
        d.rectangle((x0, y0, x0 + 410, y0 + 120), fill=(240, 228, 200, int(215 * lg)), outline=(*INK, int(255 * lg)), width=2)
        d.rounded_rectangle((x0 + 20, y0 + 20, x0 + 70, y0 + 48), 5, fill=(*SAF, int(255 * lg))); d.text((x0 + 85, y0 + 16), 'Mewar (Maharana Pratap)', font=fsl, fill=(*INK, int(255 * lg)))
        d.rounded_rectangle((x0 + 20, y0 + 70, x0 + 70, y0 + 98), 5, fill=(*MUG, int(255 * lg))); d.text((x0 + 85, y0 + 66), 'Mughal (Raja Man Singh)', font=fsl, fill=(*INK, int(255 * lg)))
    o = np.asarray(ov).astype(np.float32) / 255
    fr = bg * (1 - o[..., 3:]) + o[..., :3] * o[..., 3:]
    g = cv2.resize(rng.normal(0, .015, (H // 2, W // 2)).astype(np.float32), (W, H))
    fr = np.clip(fr + g[..., None], 0, 1) * min(1, t / .6) * min(1, (T['end'] - t) / .8)
    return fr

# ---------------- sound ----------------
SR = 48000
def audio(path):
    N = int(T['end'] * SR); out = np.zeros(N + SR)
    tt = lambda d: np.arange(int(d * SR)) / SR
    def put(s, t, v=1): i = int(t * SR); s = s[:len(out) - i]; out[i:i + len(s)] += s * v
    bp = lambda x, a, b: sosfilt(butter(2, [a, b], 'band', fs=SR, output='sos'), x)
    def drum(v=1): t = tt(.6); f = 60 + 70 * np.exp(-t * 25); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 6) * v
    def boom(v=1): t = tt(2.5); return (np.sin(2 * np.pi * (40 + 40 * np.exp(-t * 8)) * t) * np.exp(-t * 1.5) + bp(rng.standard_normal(len(t)), 60, 400) * np.exp(-t * 3) * .4) * v
    def clash(v=1): t = tt(.5); return (bp(rng.standard_normal(len(t)), 2500, 9000) * np.exp(-t * 14) + .3 * np.sin(2 * np.pi * 3100 * t) * np.exp(-t * 20)) * .5 * v
    def whoosh(v=1, d=.8): t = tt(d); return bp(rng.standard_normal(len(t)), 300, 2500) * np.sin(np.pi * t / d) ** 2 * .35 * v
    def hoofs(d, v=1):
        s = np.zeros(int(d * SR)); k = 0
        while k / 7 < d - .1:
            t = tt(.08); h = (bp(rng.standard_normal(len(t)), 100, 900) * 2) * np.exp(-t * 60) * .3; i = int(k / 7 * SR); s[i:i + len(h)] += h[:len(s) - i]; k += 1 + rng.random() * .5
        return s * v
    t = tt(T['end'] + 1); drone = sum(np.sin(2 * np.pi * f * t + i) * a for i, (f, a) in enumerate([(55, 1), (82.4, .5), (110, .35)])) * .08 * (1 + .3 * np.sin(t * .5))
    out[:len(drone)] += drone[:len(out)]
    beat = .5
    for k in range(int(T['end'] / beat)):
        tb = k * beat; intense = 1 if 18 < tb < 45 else (.5 if tb > 4.5 else .25)
        if k % 2 == 0 or intense == 1: put(drum(.5 * intense), tb)
    put(hoofs(8, .8), 4.6); put(hoofs(3, 1), 18); put(hoofs(3, .9), 36.5); put(hoofs(6, .7), 46)
    for _, _, t1, _, _ in ARROWS: pass
    for _, t0, *_ in ARROWS: put(whoosh(.8), t0)
    for t0, x, y, s in BURSTS: put(clash(s), t0); put(boom(.25 * s), t0)
    for a0, *_ in CAPS: put(boom(.35), a0)
    out = out[:N]; out *= np.clip(np.arange(N) / SR / .5, 0, 1) * np.clip((T['end'] - np.arange(N) / SR) / 1.5, 0, 1)
    out = np.tanh(out / (np.abs(out).max() + 1e-9) * 1.4) * .89
    sf.write(path, np.stack([out, out], 1), SR)

if __name__ == '__main__':
    if '--still' in sys.argv:
        for t in [float(x) for x in sys.argv[sys.argv.index('--still') + 1].split(',')]:
            cv2.imwrite(f'/tmp/bm_{t}.jpg', cv2.cvtColor((frame(t) * 255).astype(np.uint8), cv2.COLOR_RGB2BGR))
        sys.exit()
    out = f'{HERE}/Haldighati_battle_map.mp4'; audio('/tmp/bm.wav')
    p = subprocess.Popen([FF, '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', '/tmp/bm.wav',
                          '-c:v', 'libx264', '-crf', '20', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
    for i in range(int(T['end'] * FPS)):
        p.stdin.write((frame(i / FPS) * 255).astype(np.uint8).tobytes())
        if i % 240 == 0: print(i, flush=True)
    p.stdin.close(); p.wait(); print('done', out)
