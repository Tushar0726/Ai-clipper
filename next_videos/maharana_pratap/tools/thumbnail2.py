"""YouTube thumbnail v2: Chetak + rider as a backlit silhouette (no clear face) against a fiery Haldighati sky, bold hook."""
import os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
MP = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); FO = f'{MP}/../../bharat_itihaas/assets/fonts'
W, H = 1280, 720
src = Image.open(f'{MP}/assets/xl/x13_a.png').convert('RGB').transpose(Image.FLIP_LEFT_RIGHT)
dep = np.load(f'{MP}/assets/xl/x13_a_depth.npy')[:, ::-1]
# frame: horse+rider fill the right side
sc = 0.86; sw, sh = int(1344 * sc), int(768 * sc)             # whole rider visible, head well inside the frame
s2 = np.asarray(src.resize((sw, sh), Image.LANCZOS), np.float32) / 255
d2 = np.array(Image.fromarray((dep * 255).astype(np.uint8)).resize((sw, sh), Image.LANCZOS)) / 255.0
px, py = W - sw + 150, 95
src = np.zeros((H, W, 3), np.float32) + s2[:40].mean((0, 1)); dep = np.zeros((H, W), np.float32)
xs0, xs1 = max(0, px), min(W, px + sw); ys1 = min(H, py + sh)
src[py:ys1, xs0:xs1] = s2[:ys1 - py, xs0 - px:xs1 - px]; dep[py:ys1, xs0:xs1] = d2[:ys1 - py, xs0 - px:xs1 - px]
fill = s2[:40].mean((0, 1)); ramp = np.clip((np.arange(H) - py) / 90, 0, 1)[:, None, None]   # feather the top seam
src = fill + (src - fill) * ramp
fg = np.clip((dep - 0.36) / 0.10, 0, 1)                                   # near = horse and rider
fg = np.asarray(Image.fromarray((fg * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2)), np.float32)[..., None] / 255
# fiery sky: glow behind rider, deep red edges
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
r = np.sqrt(((xx - 930) / 760) ** 2 + ((yy - 230) / 560) ** 2)
glow = np.clip(1 - r, 0, 1) ** 1.1
sky = np.stack([0.45 + 0.6 * glow, 0.07 + 0.75 * glow ** 1.2, 0.02 + 0.35 * glow ** 2.2], -1)
lum = src.mean(-1, keepdims=True)
bg = np.clip(sky * (0.7 + 0.45 * lum), 0, 1)
sun = np.sqrt((xx - 1010) ** 2 + (yy - 175) ** 2)                      # blazing sun behind the rider
bg = np.clip(bg + (np.clip(1 - sun / 135, 0, 1) ** 0.6)[..., None] * np.array([1.0, 0.92, 0.6])
             + (np.exp(-sun / 210) * 0.55)[..., None] * np.array([1.0, 0.6, 0.15]), 0, 1)
# silhouette with warm rim light
sil = src * np.array([0.30, 0.17, 0.10]) * 0.55
edge = np.clip(np.asarray(Image.fromarray((fg[..., 0] * 255).astype(np.uint8)).filter(ImageFilter.FIND_EDGES).filter(ImageFilter.GaussianBlur(3)), np.float32) / 255 * 3, 0, 1)[..., None]
sil = sil + edge * np.array([1.0, 0.55, 0.15]) * 0.55
im = bg * (1 - fg) + sil * fg
# dust/embers
rng = np.random.default_rng(7)
for _ in range(260):
    x, y = rng.integers(0, W), rng.integers(0, H); s = rng.uniform(0.5, 2.2); a = rng.uniform(0.3, 0.9)
    y0, y1, x0, x1 = max(0, int(y - 3 * s)), min(H, int(y + 3 * s) + 1), max(0, int(x - 3 * s)), min(W, int(x + 3 * s) + 1)
    g = np.exp(-(((yy[y0:y1, x0:x1] - y) ** 2 + (xx[y0:y1, x0:x1] - x) ** 2) / (2 * s * s)))[..., None]
    im[y0:y1, x0:x1] = np.clip(im[y0:y1, x0:x1] + g * a * np.array([1.0, 0.6, 0.2]), 0, 1)
# left dark panel for text + vignette
im *= (1 - 0.72 * np.clip(1 - xx / 760, 0, 1) ** 1.3)[..., None]
im *= (1 - 0.45 * np.clip(r - 0.6, 0, 1))[..., None]
im = Image.fromarray((np.clip(im, 0, 1) * 255).astype(np.uint8))
d = ImageDraw.Draw(im)
def F(n, s): return ImageFont.truetype(f'{FO}/{n}', s)
def txt(xy, s, f, fill, st=8, sf=(0, 0, 0)): d.text(xy, s, font=f, fill=fill, stroke_width=st, stroke_fill=sf)
txt((52, 36), 'MAHARANA PRATAP', F('Cinzel.ttf', 64), (255, 220, 130), 5)
txt((46, 128), 'AKBAR KE', F('Mukta-ExtraBold.ttf', 120), (255, 255, 255), 9)
txt((46, 128 + 118), 'SAAMNE', F('Mukta-ExtraBold.ttf', 120), (255, 255, 255), 9)
f = F('Mukta-ExtraBold.ttf', 168)
txt((40, 362), 'NAHI', f, (255, 200, 40), 11); txt((40, 362 + 150), 'JHUKA!', f, (255, 200, 40), 11)
# red tag
tg = F('Mukta-ExtraBold.ttf', 40); t = 'HALDIGHATI 1576'
bx = d.textbbox((0, 0), t, font=tg); w = bx[2] - bx[0]
d.rounded_rectangle([W - w - 80, 34, W - 36, 98], 10, fill=(200, 25, 20)); d.text((W - w - 58, 36), t, font=tg, fill='white')
im.save(f'{MP}/final/release/thumbnail.jpg', quality=93); print('ok')
