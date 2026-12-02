"""YouTube thumbnails (1280x720 JPG): high-contrast, big outlined text, glowing India map."""
import math
import os
import sys

import cairo
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from engine.cine import geo, region  # noqa: E402
from engine.core import geom_rings  # noqa: E402
from engine import icons as ic  # noqa: E402
from engine import icons2 as ic2  # noqa: E402
from script.part4 import INDIA  # noqa: E402

FONTS = os.path.join(ROOT, "assets", "fonts")
OUT = os.path.join(ROOT, "out", "thumbnails")
W, H = 1920, 1080


def font(name, size, wght):
    f = ImageFont.truetype(os.path.join(FONTS, name + ".ttf"), size)
    f.set_variation_by_axes([wght])
    return f


def cover(path, dark=0.55):
    im = Image.open(path).convert("RGB")
    s = max(W / im.width, H / im.height)
    im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
    x, y = (im.width - W) // 2, (im.height - H) // 2
    im = im.crop((x, y, x + W, y + H))
    im = ImageEnhance.Color(im).enhance(1.35)
    im = ImageEnhance.Contrast(im).enhance(1.15)
    a = np.asarray(im, np.float32)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    v = 1 - 0.55 * np.clip(np.sqrt(((xx - W * 0.6) / (W * 0.6)) ** 2 + ((yy - H / 2) / (H * 0.6)) ** 2), 0, 1) ** 1.6
    a = a * v[..., None] * (1 - dark) + a * dark * 0.25
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def map_layer(cx, cy, scale, fill_top=(255, 200, 60), fill_bot=(230, 90, 20), glow=True):
    """Glowing India silhouette as RGBA PIL image."""
    G = geo()
    poly = region(INDIA, 0.3)
    rings = geom_rings(poly)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    proj = G["proj"]
    c0 = proj(79, 22)

    def P(lon, lat):
        x, y = proj(lon, lat)
        return cx + (x - c0[0]) * scale, cy + (y - c0[1]) * scale
    for r in rings:
        for i, (lo, la) in enumerate(r):
            (ctx.move_to if i == 0 else ctx.line_to)(*P(lo, la))
        ctx.close_path()
    g = cairo.LinearGradient(0, cy - 400 * scale, 0, cy + 450 * scale)
    g.add_color_stop_rgb(0, *[c / 255 for c in fill_top])
    g.add_color_stop_rgb(1, *[c / 255 for c in fill_bot])
    ctx.set_source(g)
    ctx.fill_preserve()
    ctx.set_source_rgb(1, 0.95, 0.7)
    ctx.set_line_width(5)
    ctx.stroke()
    buf = np.ndarray((H, W, 4), np.uint8, buffer=surf.get_data()).copy()
    rgba = Image.fromarray(np.dstack([buf[..., 2], buf[..., 1], buf[..., 0], buf[..., 3]]), "RGBA")
    if glow:
        gl = rgba.filter(ImageFilter.GaussianBlur(40))
        base = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        base.alpha_composite(gl)
        base.alpha_composite(gl)
        base.alpha_composite(rgba)
        return base
    return rgba


def outlined(img, xy, s, fnt, fill, stroke=12, stroke_fill=(0, 0, 0), anchor="la", shadow=True):
    d = ImageDraw.Draw(img)
    if shadow:
        sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).text((xy[0] + 10, xy[1] + 12), s, font=fnt, fill=(0, 0, 0, 200), stroke_width=stroke,
                                stroke_fill=(0, 0, 0, 200), anchor=anchor)
        img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)))
    d.text(xy, s, font=fnt, fill=fill, stroke_width=stroke, stroke_fill=stroke_fill, anchor=anchor)


def badge(img, cx, cy, s, fnt, bg=(210, 25, 20), fg=(255, 255, 255), angle=-6):
    tw = fnt.getlength(s)
    w, h = int(tw + 80), int(fnt.size * 1.5)
    b = Image.new("RGBA", (w + 40, h + 40), (0, 0, 0, 0))
    d = ImageDraw.Draw(b)
    d.rounded_rectangle((20, 20, 20 + w, 20 + h), radius=24, fill=bg, outline=(255, 255, 255), width=6)
    d.text((20 + w / 2, 20 + h / 2), s, font=fnt, fill=fg, anchor="mm")
    b = b.rotate(angle, expand=True, resample=Image.BICUBIC)
    img.alpha_composite(b, (int(cx - b.width / 2), int(cy - b.height / 2)))


def strokes_layer(strokes, cx, cy, s, color=(255, 214, 120), width=10):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    ctx.set_source_rgb(*[c / 255 for c in color])
    ctx.set_line_width(width)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    for st in strokes:
        ctx.move_to(cx + st[0][0] * s, cy + st[0][1] * s)
        for x, y in st[1:]:
            ctx.line_to(cx + x * s, cy + y * s)
        ctx.stroke()
    buf = np.ndarray((H, W, 4), np.uint8, buffer=surf.get_data()).copy()
    rgba = Image.fromarray(np.dstack([buf[..., 2], buf[..., 1], buf[..., 0], buf[..., 3]]), "RGBA")
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    out.alpha_composite(rgba.filter(ImageFilter.GaussianBlur(14)))
    out.alpha_composite(rgba)
    return out


def save(img, name):
    os.makedirs(OUT, exist_ok=True)
    p = os.path.join(OUT, name + ".jpg")
    img.convert("RGB").resize((1280, 720), Image.LANCZOS).save(p, quality=92)
    return p


def thumb_a():
    """5000 SAAL / 25 MINUTE MEIN — war painting bg + glowing map."""
    img = cover(os.path.join(ROOT, "out", "ukiyo", "kalinga.png"), dark=0.35).convert("RGBA")
    img.alpha_composite(strokes_layer(ic.lion_capital(), 1620, 600, 380, width=14))
    outlined(img, (80, 120), "5000 SAAL", font("Montserrat", 230, 900), (255, 214, 40), stroke=14)
    outlined(img, (90, 390), "KA ITIHAAS", font("Montserrat", 150, 900), (255, 255, 255), stroke=12)
    badge(img, 470, 720, "SIRF 25 MINUTE MEIN!", font("Montserrat", 72, 900), angle=-4)
    outlined(img, (90, 880), "Sindhu Ghati → Chandrayaan", font("Montserrat", 60, 800), (255, 255, 255), stroke=8)
    return save(img, "thumb_A_5000_saal")


def thumb_b():
    """BHARAT KA ITIHAAS with era icons strip."""
    base = Image.new("RGB", (W, H), (20, 14, 10))
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    rad = np.exp(-(((xx - W / 2) / 900) ** 2 + ((yy - 430) / 520) ** 2))
    arr = np.dstack([20 + 120 * rad, 14 + 60 * rad, 10 + 15 * rad])
    img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).convert("RGBA")
    outlined(img, (960, 70), "BHARAT KA", font("Cinzel", 150, 900), (255, 255, 255), stroke=12, anchor="ma")
    outlined(img, (960, 220), "ITIHAAS", font("Cinzel", 250, 900), (255, 200, 40), stroke=16, anchor="ma")
    icons = [(ic.seal_strokes(), 0.9), (ic.lion_capital(), 1.0), (ic2.taj_mahal(), 1.0), (ic2.temple_tower(), 0.9)]
    xs = [300, 720, 1200, 1620]
    for (st, sc), x in zip(icons, xs):
        img.alpha_composite(strokes_layer(st, x, 760, 150 * sc, width=8))
    badge(img, 960, 975, "5000 SAAL • 25 MINUTE", font("Montserrat", 64, 900), angle=0)
    return save(img, "thumb_B_icons")


def thumb_c():
    """Curiosity: '5000 SAAL, EK VIDEO' with Taj Mahal + rocket glowing."""
    img = cover(os.path.join(ROOT, "out", "ukiyo", "kalinga.png"), dark=0.7).convert("RGBA")
    shade = Image.new("RGBA", (W, H), (10, 8, 20, 150))
    img.alpha_composite(shade)
    img.alpha_composite(strokes_layer(ic2.taj_mahal(), 1380, 600, 330, width=10))
    surf_r = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    import cairo as _c
    from engine import icons3 as ic3
    sf = _c.ImageSurface(_c.FORMAT_ARGB32, W, H); cx = _c.Context(sf)
    ic3.draw_rocket(cx, 1780, 260, 120, ang=0.4, flame=1.0, t=0.3)
    buf = np.ndarray((H, W, 4), np.uint8, buffer=sf.get_data()).copy()
    rk = Image.fromarray(np.dstack([buf[..., 2], buf[..., 1], buf[..., 0], buf[..., 3]]), "RGBA")
    surf_r.alpha_composite(rk.filter(ImageFilter.GaussianBlur(18))); surf_r.alpha_composite(rk)
    img.alpha_composite(surf_r)
    outlined(img, (80, 140), "5000 SAAL", font("Montserrat", 200, 900), (255, 255, 255), stroke=14)
    outlined(img, (80, 370), "EK VIDEO", font("Montserrat", 200, 900), (255, 214, 40), stroke=14)
    outlined(img, (90, 620), "Raja • Yuddh • Azaadi", font("Montserrat", 70, 800), (255, 255, 255), stroke=9)
    badge(img, 300, 860, "25 MIN", font("Montserrat", 90, 900), angle=-6)
    return save(img, "thumb_C_ek_video")


if __name__ == "__main__":
    for f in (thumb_a, thumb_b, thumb_c):
        print(f())
