"""YouTube thumbnail v3: painted Maharana Pratap portrait (right), huge Devanagari title (left), poster style."""
import os, sys, numpy as np
KEY = sys.argv[1] if len(sys.argv) > 1 else 'th_a'; CX = int(sys.argv[2]) if len(sys.argv) > 2 else 90; SH = int(sys.argv[3]) if len(sys.argv) > 3 else 40
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
MP = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); FO = f'{MP}/../../bharat_itihaas/assets/fonts'
W, H = 1280, 720
src = Image.open(f'{MP}/assets/xl/{KEY}.png').convert('RGB')
src = ImageEnhance.Contrast(src).enhance(1.15); src = ImageEnhance.Color(src).enhance(1.15)
# background: blurred, warm, darker version of the same painting
bg = src.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(18))
bg = Image.blend(bg, Image.new('RGB', (W, H), (40, 12, 0)), 0.45)
# portrait on the right
p = src.crop((CX, 0, 1344, 768)); s = H / 768; p = p.resize((int(p.width * s), H), Image.LANCZOS)
px = W - p.width + SH
m = np.ones((H, p.width), np.float32); ramp = np.clip(np.arange(p.width) / 260, 0, 1); m *= ramp
im = bg.copy(); im.paste(p, (px, 0), Image.fromarray((m * 255).astype(np.uint8)))
if CX < 0: im = src.resize((W, int(768 * W / 1344)), Image.LANCZOS).crop((0, 5, W, 5 + H))   # full frame: subject already on the right
a = np.asarray(im, np.float32) / 255
xx = np.arange(W)[None, :, None]; yy = np.arange(H)[:, None, None]
a *= 1 - 0.6 * np.clip(1 - xx / 600, 0, 1)                                    # darker left for text
a *= 1 - 0.35 * np.clip((np.abs(yy - H / 2) / (H / 2)) ** 3, 0, 1)             # top/bottom vignette
rng = np.random.default_rng(3)                                                 # embers
for _ in range(160):
    x, y = rng.integers(0, W), rng.integers(0, H); r = rng.uniform(0.6, 2.0)
    y0, y1, x0, x1 = max(0, int(y - 4 * r)), min(H, int(y + 4 * r) + 1), max(0, int(x - 4 * r)), min(W, int(x + 4 * r) + 1)
    g = np.exp(-(((np.arange(y0, y1) - y) ** 2)[:, None] + ((np.arange(x0, x1) - x) ** 2)[None, :]) / (2 * r * r))[..., None]
    a[y0:y1, x0:x1] = np.clip(a[y0:y1, x0:x1] + g * rng.uniform(.4, .9) * np.array([1, .6, .2]), 0, 1)
im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)); d = ImageDraw.Draw(im)
def F(n, s): return ImageFont.truetype(f'{FO}/{n}', s, layout_engine=ImageFont.Layout.RAQM)
TW = 540                                                                       # text column: never over the subject
def fit(n, s, txt):
    while ImageFont.truetype(f'{FO}/{n}', s).getbbox(txt)[2] > TW: s -= 4
    return F(n, s)
def T(xy, s, f, fill, st=6, sf=(0, 0, 0), anchor='la'):
    d.text((xy[0] + 6, xy[1] + 8), s, font=f, fill=(0, 0, 0), stroke_width=st, stroke_fill=(0, 0, 0), anchor=anchor)   # drop shadow
    d.text(xy, s, font=f, fill=fill, stroke_width=st, stroke_fill=sf, anchor=anchor)
# top tagline strip
d.rectangle([0, 22, TW + 40, 82], fill=(15, 8, 4)); d.rectangle([0, 82, TW + 40, 86], fill=(220, 160, 40))
T((40, 52), 'ADAMYA SAAHAS · ATOOT SWABHIMAAN', fit('Mukta-ExtraBold.ttf', 34, 'ADAMYA SAAHAS · ATOOT SWABHIMAAN'), (255, 230, 170), 2, anchor='lm')
T((36, 105), 'MAHARANA', fit('Khand-Bold.ttf', 170, 'MAHARANA'), (255, 255, 255), 7)
T((30, 250), 'PRATAP', fit('Khand-Bold.ttf', 260, 'PRATAP'), (255, 196, 30), 10, (60, 10, 0))
# red banner
d.polygon([(0, 560), (TW + 40, 560), (TW + 10, 640), (0, 640)], fill=(185, 20, 15))
T((40, 598), 'JO JHUKA NAHI...', fit('Mukta-ExtraBold.ttf', 56, 'JO JHUKA NAHI...'), (255, 255, 255), 3, anchor='lm')
T((W - 30, H - 30), 'HALDIGHATI 1576', F('Mukta-ExtraBold.ttf', 40), (255, 220, 120), 4, anchor='rb')
im.save(f'{MP}/final/release/thumbnail_{KEY}.jpg', quality=93); print('ok')
