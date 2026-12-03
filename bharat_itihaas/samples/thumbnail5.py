"""Thumbnail v5: one dramatic image, 3-4 huge words, high contrast (YouTube-style)."""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import thumbnail3 as T  # noqa: E402

W, H = T.W, T.H
src = os.path.join(T.ROOT, "out", "plates", sys.argv[1] if len(sys.argv) > 1 else "part2_s13.png")
im = T.fit(src, int(W * 1.22), int(H * 1.22), fx=0.5).crop((0, int(H * 0.12), W, int(H * 0.12) + H))
im = ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.35)).enhance(1.25)
a = np.asarray(im, np.float32) / 255
xx = np.linspace(0, 1, W, dtype=np.float32)[None, :, None]
yy = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
dark = np.clip(1 - (xx - 0.15) / 0.5, 0, 1) ** 1.2 * 0.88        # dark left side for text
a = a * (1 - dark) + np.array([0.06, 0.02, 0.01]) * dark
a = a * (1 - 0.35 * np.clip(yy - 0.7, 0, 1) / 0.3)
img = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).convert("RGBA")
T.title3d(img, 500, 110, "5000 साल", T.F("RozhaOne-Regular.ttf", 215), depth=14)
d = ImageDraw.Draw(img)
d.text((500, 470), "भारत का इतिहास", font=T.F("Mukta-ExtraBold.ttf", 120), fill=(255, 255, 255), anchor="ma",
       stroke_width=10, stroke_fill=(0, 0, 0))
# red tag
f = T.F("Mukta-ExtraBold.ttf", 78); s = "सिर्फ़ 25 मिनट में"
tw = f.getlength(s); x0, y0 = 500 - tw / 2 - 40, 720
d.rounded_rectangle((x0 + 8, y0 + 10, x0 + tw + 88, y0 + 130), 18, fill=(0, 0, 0, 170))
d.rounded_rectangle((x0, y0, x0 + tw + 80, y0 + 120), 18, fill=(215, 20, 20))
d.text((500, y0 + 60), s, font=f, fill=(255, 255, 255), anchor="mm")
os.makedirs(T.OUT, exist_ok=True)
out = os.path.join(T.OUT, "Bharat_Ka_Itihaas_thumbnail_v5.jpg")
img.convert("RGB").resize((1280, 720), Image.LANCZOS).save(out, quality=94)
print(out)
