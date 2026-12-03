"""Thumbnail v6: dense era collage (ancient left -> modern right) + huge Hinglish gold title."""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import thumbnail3 as T  # noqa: E402

W, H = T.W, T.H
PL = os.path.join(T.ROOT, "out", "plates")
UK = os.path.join(T.ROOT, "out", "ukiyo")


def P(n):
    for d in (PL, UK):
        p = os.path.join(d, n + ".png")
        if os.path.exists(p):
            return p
    return None


canvas = np.zeros((H, W, 3), np.float32)
weight = np.zeros((H, W, 1), np.float32)


def place(name, box, fx=0.5, fy=0.5, feather=60, gain=1.0, over=False):
    p = P(name)
    if not p:
        return
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    im = Image.open(p).convert("RGB")
    s = max(w / im.width, h / im.height)
    im = im.resize((int(im.width * s) + 1, int(im.height * s) + 1), Image.LANCZOS)
    cx, cy = int((im.width - w) * fx), int((im.height - h) * fy)
    im = ImageEnhance.Contrast(ImageEnhance.Color(im.crop((cx, cy, cx + w, cy + h))).enhance(1.3)).enhance(1.15)
    a = np.asarray(im, np.float32) * gain
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle((feather, feather, w - feather, h - feather), feather, fill=255)
    m = np.asarray(m.filter(ImageFilter.GaussianBlur(feather * 0.6)), np.float32)[..., None] / 255
    xs, ys = max(0, x0), max(0, y0)
    xe, ye = min(W, x1), min(H, y1)
    sub_a = a[ys - y0:ye - y0, xs - x0:xe - x0]
    sub_m = m[ys - y0:ye - y0, xs - x0:xe - x0]
    if over:   # paint on top (portraits)
        cur = canvas[ys:ye, xs:xe] / np.maximum(weight[ys:ye, xs:xe], 1e-6)
        canvas[ys:ye, xs:xe] = (cur * (1 - sub_m) + sub_a * sub_m) * np.maximum(weight[ys:ye, xs:xe], 1e-6)
    else:
        canvas[ys:ye, xs:xe] += sub_a * sub_m
        weight[ys:ye, xs:xe] += sub_m


# background tiles: ancient (left) -> modern (right)
place("part1_s03", (-60, -40, 900, 520), feather=90)          # Indus city
place("part2_s04", (520, -60, 1420, 430), feather=90)         # temple
place("part3_s09", (1180, -40, 1980, 520), feather=90)        # freedom crowd
place("part2_s14", (-60, 600, 820, 1120), fy=0.6, feather=90)  # Taj
place("part3_s18", (380, 700, 980, 1120), feather=80)         # Red Fort
place("part4_s01", (700, 640, 1300, 1120), feather=90)        # flag silhouette
place("part4_s15", (1150, 620, 1980, 1120), feather=90)       # modern skyline
place("part4_s14", (1220, 300, 1640, 860), feather=70)        # rocket
img_a = canvas / np.maximum(weight, 1e-6)
canvas[...] = img_a; weight[...] = 1
# hero figures on top
place("t_king1", (-20, 130, 560, 680), fx=0.0, feather=60, over=True)
place("t_king2", (110, 470, 640, 960), fx=0.28, feather=60, over=True)
place("t_lion", (1560, 300, 1960, 640), fx=0.5, feather=55, over=True)
place("t_astro", (1560, 600, 1960, 1100), fx=0.55, feather=60, over=True)
a = np.clip(canvas / 255, 0, 1)
# centre darkening for the title
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
c = np.exp(-(((xx - W / 2) / 470) ** 2 + ((yy - H * 0.48) / 360) ** 2))[..., None]
a = a * (1 - 0.72 * c)
v = 1 - 0.4 * np.clip(np.sqrt(((xx - W / 2) / (W * 0.6)) ** 2 + ((yy - H / 2) / (H * 0.62)) ** 2), 0, 1) ** 2
a = a * v[..., None]
img = Image.fromarray((a * 255).astype(np.uint8)).convert("RGBA")

FT = T.F("Khand-Bold.ttf", 235)
T.title3d(img, W / 2, 150, "BHARAT", FT, depth=16)
d = ImageDraw.Draw(img)
d.text((W / 2, 505), "KA POORA", font=T.F("Khand-Bold.ttf", 100), fill=(255, 255, 255), anchor="mm",
       stroke_width=8, stroke_fill=(0, 0, 0))
for sx in (-1, 1):
    x_in, x_out = W / 2 + sx * 250, W / 2 + sx * 430
    d.line((x_in, 505, x_out, 505), fill=(240, 185, 60), width=6)
    d.ellipse((x_in - 10 if sx > 0 else x_in - 10, 495, x_in + 10, 515), fill=(240, 185, 60))
T.title3d(img, W / 2, 560, "ITIHAAS", FT, depth=16)
# red banner
f = T.F("Mukta-ExtraBold.ttf", 60); s = "Sindhu Ghati se Chandrayaan tak"
tw = f.getlength(s); x0, y0 = W / 2 - tw / 2 - 60, 935
d.polygon([(x0 - 30, y0), (x0 + tw + 150, y0), (x0 + tw + 120, y0 + 100), (x0, y0 + 100)], fill=(200, 18, 18))
d.text((W / 2, y0 + 50), s, font=f, fill=(255, 255, 255), anchor="mm", stroke_width=2, stroke_fill=(80, 0, 0))
out = os.path.join(T.OUT, "Bharat_Ka_Itihaas_thumbnail_v6.jpg")
img.convert("RGB").resize((1280, 720), Image.LANCZOS).save(out, quality=94)
print(out)
