"""Thumbnail v3: Devanagari 3D gold title, blended painted collage, ribbon, badge, era strip."""
import os

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONTS = os.path.join(ROOT, "assets", "fonts")
IMG = os.path.join(ROOT, "out", "ukiyo")
STILLS = os.path.join(ROOT, "out", "stills")
OUT = os.path.join(ROOT, "out", "thumbnails")
W, H = 1920, 1080


def F(name, size):
    return ImageFont.truetype(os.path.join(FONTS, name), size, layout_engine=ImageFont.Layout.RAQM)


def pick(*names):
    for n in names:
        p = os.path.join(IMG, n + ".png")
        if os.path.exists(p):
            return p
    raise FileNotFoundError(names)


def fit(path, w, h, fx=0.5):
    im = Image.open(path).convert("RGB")
    s = max(w / im.width, h / im.height)
    im = im.resize((int(im.width * s) + 1, int(im.height * s) + 1), Image.LANCZOS)
    x = int((im.width - w) * fx)
    return im.crop((x, (im.height - h) // 2, x + w, (im.height - h) // 2 + h))


def collage(paths):
    """Blend 3 images left→right with soft seams."""
    base = np.zeros((H, W, 3), np.float32)
    acc = np.zeros((H, W, 1), np.float32)
    centers = [0.18, 0.5, 0.82]
    xs = np.arange(W, dtype=np.float32) / W
    for p, c in zip(paths, centers):
        im = np.asarray(fit(p, W, H, fx=0.5), np.float32)
        wgt = np.exp(-((xs - c) / 0.2) ** 2)[None, :, None]
        base += im * wgt
        acc += wgt
    img = base / acc
    a = img / 255
    lum = a.mean(axis=2, keepdims=True)
    a = a + (1 - lum) * np.array([0.0, 0.05, 0.10]) * 0.6 + lum * np.array([0.18, 0.08, -0.05]) * 0.6
    a = np.clip((a - 0.5) * 1.15 + 0.52, 0, 1)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    v = 1 - 0.55 * np.clip(np.sqrt(((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H * 0.5) / (H * 0.6)) ** 2), 0, 1) ** 2
    # darker band behind the title
    band = 1 - 0.45 * np.exp(-((yy - 370) / 260) ** 2) * np.exp(-((xx - W / 2) / 900) ** 2)
    a = a * (v * band)[..., None]
    out = Image.fromarray((a * 255).astype(np.uint8))
    return ImageEnhance.Color(out).enhance(1.2).convert("RGBA")


def title3d(img, cx, y, s, fnt, top=(255, 240, 160), mid=(255, 190, 40), bot=(205, 95, 10), depth=14):
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).text((cx, y), s, font=fnt, fill=255, anchor="ma")
    bb = mask.getbbox()
    # glow
    g = Image.new("RGBA", (W, H), (255, 150, 30, 0)); g.putalpha(mask.filter(ImageFilter.GaussianBlur(30)).point(lambda v: min(255, v * 2)))
    img.alpha_composite(g)
    # outline mask
    ol = Image.new("L", (W, H), 0)
    ImageDraw.Draw(ol).text((cx, y), s, font=fnt, fill=255, anchor="ma", stroke_width=12, stroke_fill=255)
    # extrusion (3D)
    for k in range(depth, 0, -1):
        layer = Image.new("RGBA", (W, H), (int(70 + 3 * k), int(25 + k), 5, 0))
        layer.putalpha(ol)
        img.alpha_composite(layer, (k, k))
    dark = Image.new("RGBA", (W, H), (35, 12, 2, 0)); dark.putalpha(ol)
    img.alpha_composite(dark)
    # gradient face
    t = np.clip((np.arange(H) - bb[1]) / max(1, bb[3] - bb[1]), 0, 1)[:, None]
    top, mid, bot = np.array(top), np.array(mid), np.array(bot)
    col = np.where(t < 0.5, top * (1 - t * 2) + mid * (t * 2), mid * (1 - (t - 0.5) * 2) + bot * ((t - 0.5) * 2))
    face = Image.fromarray(np.repeat(col[:, None, :], W, axis=1).astype(np.uint8)).convert("RGBA")
    face.putalpha(mask)
    img.alpha_composite(face)
    # top highlight
    hl = Image.new("RGBA", (W, H), (255, 255, 230, 0))
    hm = Image.new("L", (W, H), 0)
    ImageDraw.Draw(hm).rectangle((0, bb[1], W, bb[1] + (bb[3] - bb[1]) * 0.33), fill=80)
    from PIL import ImageChops
    hl.putalpha(ImageChops.multiply(hm, mask))
    img.alpha_composite(hl)
    return bb


def ribbon(img, cx, cy, s, fnt):
    tw = fnt.getlength(s)
    w, h = int(tw + 140), int(fnt.size * 1.5)
    x0, y0 = int(cx - w / 2), int(cy - h / 2)
    d = ImageDraw.Draw(img)
    for dx, dy, col in [(8, 10, (0, 0, 0, 150))]:
        d.polygon([(x0 - 40 + dx, y0 + dy), (x0 + w + 40 + dx, y0 + dy), (x0 + w + dx, y0 + h / 2 + dy),
                   (x0 + w + 40 + dx, y0 + h + dy), (x0 - 40 + dx, y0 + h + dy), (x0 + dx, y0 + h / 2 + dy)], fill=col)
    d.polygon([(x0 - 40, y0), (x0 + w + 40, y0), (x0 + w, y0 + h / 2), (x0 + w + 40, y0 + h), (x0 - 40, y0 + h),
               (x0, y0 + h / 2)], fill=(190, 20, 18))
    d.line([(x0 - 30, y0 + 8), (x0 + w + 30, y0 + 8)], fill=(255, 200, 80), width=4)
    d.line([(x0 - 30, y0 + h - 8), (x0 + w + 30, y0 + h - 8)], fill=(255, 200, 80), width=4)
    d.text((cx, cy + 2), s, font=fnt, fill=(255, 255, 255), anchor="mm", stroke_width=3, stroke_fill=(90, 0, 0))


def badge(img, cx, cy, r, l1, l2):
    d = ImageDraw.Draw(img)
    d.ellipse((cx - r + 8, cy - r + 10, cx + r + 8, cy + r + 10), fill=(0, 0, 0, 150))
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(250, 200, 60), outline=(120, 50, 0), width=8)
    d.ellipse((cx - r + 16, cy - r + 16, cx + r - 16, cy + r - 16), outline=(160, 70, 0), width=4)
    d.text((cx, cy - r * 0.22), l1, font=F("Khand-Bold.ttf", int(r * 0.62)), fill=(110, 20, 0), anchor="mm")
    d.text((cx, cy + r * 0.34), l2, font=F("Khand-Bold.ttf", int(r * 0.42)), fill=(110, 20, 0), anchor="mm")


def era_strip(img, items, y=880, r=62):
    n = len(items)
    xs = [W / 2 + (i - (n - 1) / 2) * 238 for i in range(n)]
    d = ImageDraw.Draw(img)
    d.rectangle((0, y - 20, W, H), fill=(10, 6, 4, 150))
    d.line([(xs[0], y + r), (xs[-1], y + r)], fill=(250, 200, 80), width=5)
    lab_font = F("Mukta-ExtraBold.ttf", 34)
    for (src, box, label), x in zip(items, xs):
        try:
            im = Image.open(src).convert("RGB").crop(box).resize((2 * r, 2 * r), Image.LANCZOS)
        except Exception:
            continue
        m = Image.new("L", (2 * r, 2 * r), 0)
        ImageDraw.Draw(m).ellipse((0, 0, 2 * r - 1, 2 * r - 1), fill=255)
        d.ellipse((x - r - 7, y - 7, x + r + 7, y + 2 * r + 7), fill=(250, 200, 80))
        img.paste(im, (int(x - r), y), m)
        d.text((x, y + 2 * r + 34), label, font=lab_font, fill=(255, 255, 255), anchor="mm", stroke_width=4,
               stroke_fill=(0, 0, 0))


def S(name):
    return os.path.join(STILLS, name)


def make(name, imgs):
    img = collage(imgs)
    badge(img, 170, 165, 120, "ONE", "SHOT")
    title3d(img, W / 2, 95, "भारत का", F("RozhaOne-Regular.ttf", 170))
    title3d(img, W / 2, 285, "सम्पूर्ण इतिहास", F("RozhaOne-Regular.ttf", 205))
    ribbon(img, W / 2, 640, "3300 BCE – 2024  |  सिंधु घाटी से चंद्रयान तक", F("Mukta-ExtraBold.ttf", 52))
    era_strip(img, [
        (S("part1_s03_30.0.png"), (1150, 300, 1650, 800), "सिंधु"),
        (S("part1_s11_25.0.png"), (1150, 150, 1750, 750), "मौर्य"),
        (S("part1_s14_40.0.png"), (1200, 100, 1700, 600), "गुप्त"),
        (S("part2_s14_20.0.png"), (1180, 150, 1780, 750), "मुग़ल"),
        (S("part3_s07_30.0.png"), (1000, 250, 1600, 850), "1857"),
        (S("part3_s17_22.0.png"), (1180, 380, 1680, 880), "आज़ादी"),
        (S("part4_s14_25.0.png"), (1300, 100, 1900, 700), "चंद्रयान"),
    ])
    os.makedirs(OUT, exist_ok=True)
    p = os.path.join(OUT, name + ".jpg")
    img.convert("RGB").resize((1280, 720), Image.LANCZOS).save(p, quality=94)
    return p


if __name__ == "__main__":
    a = pick("th_battle", "kalinga")
    b = pick("th_emperor", "ashoka2", "kalinga")
    c = pick("th_taj", "kalinga")
    print(make("v3_sampurna_itihaas", [a, b, c]))
