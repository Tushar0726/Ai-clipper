"""TY Chronicles channel branding: profile logo (800x800) + banner (2560x1440)."""
import math
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FD = os.path.join(ROOT, "assets", "fonts")
PL = os.path.join(ROOT, "out", "plates")
OUT = os.path.join(os.path.dirname(ROOT), "TY_Chronicles_Channel")
GOLD_T, GOLD_M, GOLD_B = np.array([255, 240, 170]), np.array([240, 180, 50]), np.array([170, 85, 10])


def F(n, s, wght=None):
    f = ImageFont.truetype(os.path.join(FD, n), s)
    if wght:
        try:
            f.set_variation_by_axes([wght])
        except Exception:
            pass
    return f


def gold_text(img, xy, s, font, anchor="mm", depth=8, glow=24, spacing=0):
    W, H = img.size
    m = Image.new("L", (W, H), 0)
    ImageDraw.Draw(m).text(xy, s, font=font, fill=255, anchor=anchor)
    bb = m.getbbox()
    g = Image.new("RGBA", (W, H), (255, 160, 40, 0)); g.putalpha(m.filter(ImageFilter.GaussianBlur(glow)).point(lambda v: min(255, int(v * 1.6))))
    img.alpha_composite(g)
    for k in range(depth, 0, -1):
        L = Image.new("RGBA", (W, H), (60 + 3 * k, 22 + k, 4, 0)); L.putalpha(m); img.alpha_composite(L, (k, k))
    t = np.clip((np.arange(H) - bb[1]) / max(1, bb[3] - bb[1]), 0, 1)[:, None]
    col = np.where(t < 0.5, GOLD_T * (1 - 2 * t) + GOLD_M * 2 * t, GOLD_M * (2 - 2 * t) + GOLD_B * (2 * t - 1))
    face = Image.fromarray(np.repeat(col[:, None, :], W, axis=1).astype(np.uint8)).convert("RGBA"); face.putalpha(m)
    img.alpha_composite(face)
    return bb


def bg_photo(path, w, h, dark=0.55):
    im = Image.open(path).convert("RGB")
    s = max(w / im.width, h / im.height)
    im = im.resize((int(im.width * s) + 1, int(im.height * s) + 1), Image.LANCZOS)
    im = im.crop(((im.width - w) // 2, (im.height - h) // 2, (im.width - w) // 2 + w, (im.height - h) // 2 + h))
    a = np.asarray(im, np.float32) * (1 - dark)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    v = 1 - 0.6 * np.clip(np.sqrt(((xx - w / 2) / (w * 0.55)) ** 2 + ((yy - h / 2) / (h * 0.6)) ** 2), 0, 1) ** 2
    return Image.fromarray(np.clip(a * v[..., None], 0, 255).astype(np.uint8)).convert("RGBA")


def logo():
    S = 800
    img = Image.new("RGBA", (S, S), (0, 0, 0, 255))
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)
    r = np.sqrt((xx - S / 2) ** 2 + (yy - S / 2) ** 2) / (S / 2)
    base = np.array([60, 14, 10]) * (1 - r[..., None] * 0.75) + np.array([8, 3, 2]) * r[..., None] * 0.75
    img = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).convert("RGBA")
    d = ImageDraw.Draw(img)
    c = S / 2
    for rad, wd in ((360, 10), (338, 3)):
        d.ellipse((c - rad, c - rad, c + rad, c + rad), outline=(232, 170, 60), width=wd)
    # ornamental ticks (like a chakra rim)
    for i in range(48):
        a = 2 * math.pi * i / 48
        r1, r2 = 312, 326 if i % 2 else 334
        d.line((c + r1 * math.cos(a), c + r1 * math.sin(a), c + r2 * math.cos(a), c + r2 * math.sin(a)), fill=(232, 170, 60), width=3)
    gold_text(img, (c, c - 30), "TY", F("Cinzel.ttf", 300, 900), depth=10, glow=30)
    gold_text(img, (c, c + 175), "CHRONICLES", F("Cinzel.ttf", 62, 700), depth=3, glow=12)
    d = ImageDraw.Draw(img)
    d.line((c - 150, c + 120, c + 150, c + 120), fill=(232, 170, 60), width=3)
    img.convert("RGB").save(os.path.join(OUT, "TY_Chronicles_logo_800.png"))


def banner():
    W, H = 2560, 1440
    img = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    # three-image blend across the width
    srcs = ["w_pyramids", "w_colosseum", "w_war"]
    acc = np.zeros((H, W, 3), np.float32); wsum = np.zeros((H, W, 1), np.float32)
    xs = np.arange(W, dtype=np.float32) / W
    for p, cx in zip(srcs, (0.15, 0.5, 0.85)):
        a = np.asarray(bg_photo(os.path.join(ROOT, "out", "ukiyo", p + ".png"), W, H, 0.45).convert("RGB"), np.float32)
        wgt = np.exp(-((xs - cx) / 0.2) ** 2)[None, :, None]
        acc += a * wgt; wsum += wgt
    img = Image.fromarray((acc / wsum).astype(np.uint8)).convert("RGBA")
    # darker band behind text (safe area = centre 1546x423)
    band = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    bd = ImageDraw.Draw(band)
    bd.rectangle((0, 520, W, 920), fill=(5, 3, 2, 150))
    img.alpha_composite(band.filter(ImageFilter.GaussianBlur(40)))
    gold_text(img, (W / 2, 668), "TY CHRONICLES", F("Cinzel.ttf", 170, 900), depth=9, glow=34)
    d = ImageDraw.Draw(img)
    d.line((W / 2 - 520, 770, W / 2 + 520, 770), fill=(232, 170, 60), width=4)
    d.text((W / 2, 828), "Real Stories From History  •  Wars  •  Empires  •  Mysteries", font=F("Montserrat.ttf", 54, 600),
           fill=(245, 235, 215), anchor="mm")
    img.convert("RGB").save(os.path.join(OUT, "TY_Chronicles_banner_2560x1440.jpg"), quality=93)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    logo(); banner()
    print("ok")
