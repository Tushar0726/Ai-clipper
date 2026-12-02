"""Professional YouTube thumbnails: cinematic painted hero image + strong text hierarchy."""
import os
import sys

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONTS = os.path.join(ROOT, "assets", "fonts")
IMG = os.path.join(ROOT, "out", "ukiyo")
OUT = os.path.join(ROOT, "out", "thumbnails")
W, H = 1920, 1080


def font(name, size, wght):
    f = ImageFont.truetype(os.path.join(FONTS, name + ".ttf"), size)
    f.set_variation_by_axes([wght])
    return f


def grade(im):
    """Cinematic teal-orange grade + contrast + vignette."""
    a = np.asarray(im, np.float32) / 255
    lum = a.mean(axis=2, keepdims=True)
    teal = np.array([0.02, 0.10, 0.14]); orange = np.array([0.16, 0.07, -0.04])
    a = a + (1 - lum) * teal * 0.6 + lum * orange * 0.6
    a = (a - 0.5) * 1.12 + 0.5
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    v = 1 - 0.6 * np.clip(np.sqrt(((xx - W * 0.62) / (W * 0.62)) ** 2 + ((yy - H * 0.5) / (H * 0.62)) ** 2), 0, 1) ** 2
    a = a * v[..., None]
    return Image.fromarray(np.clip(a * 255, 0, 255).astype(np.uint8))


def hero(path, focus_x=0.62, shift=380):
    im = Image.open(path).convert("RGB")
    s = max(W / im.width, H / im.height) * 1.08
    im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
    im = im.filter(ImageFilter.UnsharpMask(radius=3, percent=90, threshold=2))
    x = int(im.width * focus_x - W * 0.5 - shift / 2)
    x = max(0, min(im.width - W, x))
    y = (im.height - H) // 2
    im = im.crop((x, y, x + W, y + H))
    im = ImageEnhance.Color(im).enhance(1.25)
    im = grade(im)
    # left dark gradient for text
    g = np.clip(1 - np.linspace(0, 1, W) / 0.62, 0, 1) ** 1.4
    shade = Image.fromarray((np.tile(g, (H, 1)) * 215).astype(np.uint8))
    black = Image.new("RGB", (W, H), (8, 6, 10))
    return Image.composite(black, im, shade).convert("RGBA")


def gradient_text(img, xy, s, fnt, top=(255, 236, 150), bot=(232, 140, 20), stroke=10, glow=(255, 170, 40)):
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).text(xy, s, font=fnt, fill=255)
    bbox = mask.getbbox()
    # outer glow
    gl = Image.new("RGBA", (W, H), glow + (0,))
    gl.putalpha(mask.filter(ImageFilter.GaussianBlur(28)).point(lambda v: min(255, int(v * 1.6))))
    img.alpha_composite(gl)
    # dark stroke + drop shadow
    st = Image.new("L", (W, H), 0)
    ImageDraw.Draw(st).text(xy, s, font=fnt, fill=255, stroke_width=stroke, stroke_fill=255)
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sh.putalpha(st.filter(ImageFilter.GaussianBlur(10)))
    img.alpha_composite(sh, (8, 12))
    dark = Image.new("RGBA", (W, H), (25, 10, 0, 0)); dark.putalpha(st)
    img.alpha_composite(dark)
    # vertical gradient fill
    y0, y1 = bbox[1], bbox[3]
    col = np.zeros((H, W, 3), np.float32)
    t = np.clip((np.arange(H) - y0) / max(1, y1 - y0), 0, 1)[:, None]
    col[:] = (np.array(top) * (1 - t) + np.array(bot) * t)[:, None, :] if False else (np.array(top)[None, :] * (1 - t) + np.array(bot)[None, :] * t)[:, None, :]
    fill = Image.fromarray(col.astype(np.uint8)).convert("RGBA")
    fill.putalpha(mask)
    img.alpha_composite(fill)
    # specular line
    hl = Image.new("RGBA", (W, H), (255, 255, 255, 0))
    band = Image.new("L", (W, H), 0)
    ImageDraw.Draw(band).rectangle((0, y0, W, y0 + (y1 - y0) * 0.38), fill=70)
    hl.putalpha(ImageChops.multiply(band, mask))
    img.alpha_composite(hl)
    return bbox


def plain_text(img, xy, s, fnt, fill=(255, 255, 255), stroke=7):
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((xy[0] + 5, xy[1] + 7), s, font=fnt, fill=(0, 0, 0, 220), stroke_width=stroke,
                            stroke_fill=(0, 0, 0, 220))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(5)))
    ImageDraw.Draw(img).text(xy, s, font=fnt, fill=fill, stroke_width=stroke, stroke_fill=(10, 6, 4))


def tag(img, x, y, s, fnt, bg=(214, 32, 28)):
    w = int(fnt.getlength(s) + 56); h = int(fnt.size * 1.45)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((x + 6, y + 8, x + w + 6, y + h + 8), radius=14, fill=(0, 0, 0, 160))
    d.rounded_rectangle((x, y, x + w, y + h), radius=14, fill=bg)
    d.text((x + w / 2, y + h / 2 + 2), s, font=fnt, fill=(255, 255, 255), anchor="mm")


def make(name, image, line2, line3, focus=0.62):
    img = hero(os.path.join(IMG, image + ".png"), focus_x=focus)
    gradient_text(img, (70, 70), "BHARAT", font("Cinzel", 270, 900), stroke=14)
    plain_text(img, (82, 400), line2, font("Montserrat", 112, 900))
    plain_text(img, (86, 540), line3, font("Montserrat", 68, 700), fill=(255, 214, 120), stroke=6)
    tag(img, 86, 870, "25 MIN", font("Montserrat", 84, 900))
    os.makedirs(OUT, exist_ok=True)
    p = os.path.join(OUT, name + ".jpg")
    img.convert("RGB").resize((1280, 720), Image.LANCZOS).save(p, quality=93)
    return p


if __name__ == "__main__":
    jobs = [("v2_A_emperor", "th_emperor", "5000 SAAL KI", "KAHAANI — EK VIDEO MEIN"),
            ("v2_B_battle", "th_battle", "5000 SAAL KA", "ITIHAAS — SINDHU SE CHANDRAYAAN"),
            ("v2_C_taj", "th_taj", "5000 SAAL KI", "POORI KAHAANI")]
    for n, im, l2, l3 in jobs:
        if os.path.exists(os.path.join(IMG, im + ".png")):
            print(make(n, im, l2, l3))
