"""Three 13-second style samples (Title -> Maurya empire map) for the user to choose from.

usage: python3 samples/style_samples.py [cinematic|manuscript|modern|all] [--frames 2.5,9.5]
"""
import math
import os
import sys
from multiprocessing import Process

import cairo
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from engine.core import (FPS, H, W, Proj, VideoWriter, blur_array, clamp, ease, ease_back, ease_out, ep,
                         fractal_noise, geom_rings, hexc, load_geo, partial_polyline, path_rings, prog,
                         surf_array, surface_from_rgba, txt, vignette)

DUR = float(os.environ.get("SAMPLE_DUR", 13.0))
SAFFRON, RED, TEAL, CREAM, DARK = "#E8A33D", "#B23A2E", "#2E7D7A", "#F3E9D2", "#1a1410"
PATALIPUTRA = (85.14, 25.61)

# ------------------------------------------------------------------ shared geometry
proj = Proj(cx=1300)
land, rivers = load_geo()
LAND_RINGS = geom_rings(land)
LAND_RINGS_PX = [[proj(*p) for p in r] for r in LAND_RINGS]
RIVER_NAMES = ["Indus", "Ganges", "Yamuna", "Sutlej", "Chenab", "Brahmaputra", "Narmada", "Godävari", "Krishna"]
RIVERS_PX = []
for n in RIVER_NAMES:
    for line in rivers.get(n, []):
        RIVERS_PX.append([proj(*p) for p in line])

from shapely.geometry import Polygon  # noqa: E402

MAURYA = Polygon([(62, 31), (64.5, 34.5), (69, 35.8), (73.5, 35.5), (76.5, 33.6), (79.5, 30.5), (84, 27.9),
                  (88, 27.0), (90.2, 25.6), (91, 23.6), (88.6, 21.6), (86.6, 20.0), (84.2, 18.2), (82.2, 16.6),
                  (80.3, 15.0), (78.2, 13.4), (76.2, 12.9), (74.6, 13.8), (73.6, 16.0), (72.8, 19.0),
                  (72.4, 21.6), (70, 22.2), (68, 23.6), (66.6, 25.0), (63, 25.3), (61, 27)]).buffer(1.2).buffer(-1.6).intersection(land)
MAURYA_RINGS = geom_rings(MAURYA)
PX, PY = proj(*PATALIPUTRA)


def blob_path(ctx, cx, cy, R, seed=0.0):
    n = 90
    for i in range(n + 1):
        a = 2 * math.pi * i / n
        r = R * (1 + 0.09 * math.sin(3 * a + seed) + 0.05 * math.sin(7 * a + 1.3 + seed) + 0.025 * math.sin(13 * a + 2.1))
        x, y = cx + r * math.cos(a), cy + r * math.sin(a)
        (ctx.move_to if i == 0 else ctx.line_to)(x, y)
    ctx.close_path()


def empire_R(t):
    return 1150 * ease(prog(t, 7.0, 11.6))


def camera(t):
    """zoom, focus for the map phase."""
    z = 1.06 - 0.06 * ep(t, 5.0, 6.4) + 0.09 * ease(prog(t, 6.4, DUR))
    fx = 1260 + (PX - 1260) * 0.5 * ease(prog(t, 6.4, DUR))
    fy = 540 + (PY - 540) * 0.5 * ease(prog(t, 6.4, DUR))
    return z, fx, fy


def apply_cam(ctx, t):
    z, fx, fy = camera(t)
    ctx.translate(1260, 540)
    ctx.scale(z, z)
    ctx.translate(-fx, -fy)


def coast_frac(t):
    return ease(prog(t, 5.0, 7.2))


def year_x(year):
    return 160 + (year + 3000) / 5024 * 1600


def marker_year(t):
    return -3000 + (3000 - 321) * ease(prog(t, 5.6, 8.0))


def fmt_year(y):
    y = int(round(y))
    return f"{-y} BCE" if y < 0 else f"{y} CE"


TEXT_LINES = [("h", "Maurya Samrajya"), ("d", "~321 BCE"),
              ("b", "Chandragupta Maurya + Chanakya"), ("b", "Megasthenes ne 'Indica' likhi")]
TEXT_T = [6.6, 7.3, 8.1, 8.9]


def glow_composite(target_ctx, gsurf, radius, strength=1.0):
    a = surf_array(gsurf)
    b = blur_array(a, radius)
    b = np.clip(b * strength, 0, 255).astype(np.uint8)
    a[...] = b
    gsurf.mark_dirty()
    target_ctx.save()
    target_ctx.scale(4, 4)
    target_ctx.set_source_surface(gsurf, 0, 0)
    target_ctx.get_source().set_filter(cairo.FILTER_BILINEAR)
    target_ctx.set_operator(cairo.OPERATOR_ADD)
    target_ctx.paint()
    target_ctx.restore()


def global_fade(ctx, t, color=(0, 0, 0)):
    a = 1 - min(prog(t, 0, 0.5), 1 - prog(t, DUR - 0.5, DUR))
    if a > 0.002:
        ctx.set_source_rgba(*color, a)
        ctx.paint()


# ================================================================== STYLE 1: CINEMATIC GOLD
class Cinematic:
    name = "cinematic"

    def __init__(self):
        n = fractal_noise(W, H, seed=3)
        grain = fractal_noise(W, H, seed=9, octaves=(1, 2), weights=(0.5, 0.5))
        base = np.array([0x1a, 0x14, 0x10], np.float32)
        y, x = np.mgrid[0:H, 0:W].astype(np.float32)
        warm = np.exp(-(((x - 1150) / 900) ** 2 + ((y - 480) / 600) ** 2))[..., None]
        img = base * (0.82 + 0.38 * n[..., None]) + warm * np.array([38, 24, 10]) + (grain[..., None] - 0.5) * 14
        img *= vignette(W, H, 0.75)[..., None]
        rgba = np.dstack([np.clip(img, 0, 255).astype(np.uint8), np.full((H, W), 255, np.uint8)])
        self.bg = surface_from_rgba(rgba)
        rng = np.random.default_rng(7)
        self.parts = rng.random((110, 6))
        # light beam
        beam = np.zeros((H, W), np.float32)
        d = (x * 0.6 - y * 1.0 - 200) / 300
        beam = np.exp(-d * d) * np.clip(1 - y / H, 0, 1) * 0.10
        self.beam = surface_from_rgba(np.dstack([np.full((H, W), 255, np.uint8), np.full((H, W), 210, np.uint8),
                                                 np.full((H, W), 150, np.uint8), (beam * 255).astype(np.uint8)]))

    def particles(self, ctx, t):
        for (px, py, sp, sz, ph, br) in self.parts:
            x = (px * W + t * (8 + 14 * sp) + 30 * math.sin(t * 0.4 + ph * 6)) % W
            y = (py * H - t * (10 + 18 * sp)) % H
            r = 1.2 + 3.2 * sz
            a = (0.25 + 0.45 * br) * (0.6 + 0.4 * math.sin(t * 1.3 + ph * 10))
            g = cairo.RadialGradient(x, y, 0, x, y, r * 3)
            g.add_color_stop_rgba(0, 1, 0.82, 0.5, a)
            g.add_color_stop_rgba(1, 1, 0.82, 0.5, 0)
            ctx.set_source(g)
            ctx.arc(x, y, r * 3, 0, 2 * math.pi)
            ctx.fill()

    # ---- title
    def title(self, ctx, t, glow=False):
        out = 1 - ep(t, 4.6, 5.4)
        if out <= 0:
            return
        sc_out = 1 + 0.08 * ep(t, 4.6, 5.4)
        ctx.save()
        ctx.translate(960, 500)
        ctx.scale(sc_out, sc_out)
        ctx.translate(-960, -500)
        # small label
        a = ep(t, 0.4, 1.6) * out
        lab = txt("PART 1", "Montserrat", 30, SAFFRON, 600, tracking=14)
        lab.draw(ctx, 960, 330 - 20 * (1 - ep(t, 0.4, 1.6)), a, anchor="c")
        # title with tracking
        p = ep(t, 0.5, 2.6)
        trk = 46 - 32 * p
        s = "BHARAT KA ITIHAAS"
        chars = [txt(ch, "Cinzel", 96, CREAM if not glow else SAFFRON, 700) for ch in s]
        total = sum(c.w for c in chars) + trk * (len(s) - 1)
        x = 960 - total / 2
        sc = 1.12 - 0.12 * p
        for i, c in enumerate(chars):
            ca = clamp(p * 1.6 - i * 0.035) * out
            c.draw(ctx, 960 + (x - 960) * sc, 380, ca * (0.9 if glow else 1), scale=sc)
            x += c.w + trk
        # ornament
        q = ep(t, 1.0, 3.0)
        y = 535
        L = 470 * q
        ctx.set_source_rgba(*hexc(SAFFRON, out)[:3], out * (1 if not glow else 1.5))
        ctx.set_line_width(2 if not glow else 4)
        ctx.move_to(960 - L, y); ctx.line_to(960 - 22, y)
        ctx.move_to(960 + 22, y); ctx.line_to(960 + L, y)
        ctx.stroke()
        if q > 0.05:
            d = 14 * ease_back(prog(t, 1.0, 1.8))
            ctx.move_to(960, y - d); ctx.line_to(960 + d, y); ctx.line_to(960, y + d); ctx.line_to(960 - d, y)
            ctx.close_path(); ctx.fill()
            for sx in (-1, 1):
                ctx.arc(960 + sx * (L + 8), y, 4 * q, 0, 2 * math.pi); ctx.fill()
        if not glow:
            sa = ep(t, 1.6, 2.8) * out
            sub = txt("Part 1: Pracheen Bharat — Pashaan Yug se Harsha tak", "Montserrat", 40, CREAM, 400)
            sub.draw(ctx, 960, 575 + 30 * (1 - ep(t, 1.6, 2.8)), sa * 0.9, anchor="c")
        ctx.restore()

    # ---- map
    def map(self, ctx, t, glow=False):
        a = ep(t, 4.9, 6.0)
        if a <= 0:
            return
        ctx.save()
        apply_cam(ctx, t)
        cf = coast_frac(t)
        if not glow:
            path_rings(ctx, LAND_RINGS, proj)
            ctx.set_source_rgba(0.20, 0.155, 0.11, 0.85 * a * cf)
            ctx.fill()
        ctx.set_source_rgba(*hexc(SAFFRON)[:3], (0.55 if not glow else 0.5) * a)
        ctx.set_line_width(1.4 if not glow else 2.5)
        for r in LAND_RINGS_PX:
            partial_polyline(ctx, r, cf)
        ctx.stroke()
        # rivers
        rf = ease(prog(t, 5.8, 8.0))
        ctx.set_source_rgba(0.35, 0.75, 0.72, (0.85 if not glow else 0.9) * a)
        ctx.set_line_width(2.2 if not glow else 4)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        for r in RIVERS_PX:
            partial_polyline(ctx, r, rf)
        ctx.stroke()
        # empire
        R = empire_R(t)
        if R > 1:
            ctx.save()
            path_rings(ctx, MAURYA_RINGS, proj)
            ctx.clip()
            if not glow:
                blob_path(ctx, PX, PY, R)
                ctx.set_source_rgba(*hexc(SAFFRON)[:3], 0.30)
                ctx.fill()
            blob_path(ctx, PX, PY, R)
            fr = 1 - prog(t, 11.0, 11.8)
            ctx.set_source_rgba(1, 0.75, 0.35, (0.9 if not glow else 1.0) * fr)
            ctx.set_line_width(3 if not glow else 7)
            ctx.stroke()
            ctx.restore()
            ea = ep(t, 10.6, 11.8)
            if ea > 0:
                path_rings(ctx, MAURYA_RINGS, proj)
                ctx.set_source_rgba(1, 0.72, 0.32, ea * (0.9 if not glow else 0.7))
                ctx.set_line_width(2.2 if not glow else 5)
                ctx.stroke()
        # pataliputra
        d = ease_back(prog(t, 6.6, 7.2))
        if d > 0:
            for k in range(2):
                ph = ((t - 6.6) * 0.7 + k * 0.5) % 1
                ctx.arc(PX, PY, 8 + 40 * ph, 0, 2 * math.pi)
                ctx.set_source_rgba(1, 0.8, 0.45, 0.7 * (1 - ph) * d)
                ctx.set_line_width(2)
                ctx.stroke()
            ctx.arc(PX, PY, 8 * d, 0, 2 * math.pi)
            ctx.set_source_rgba(1, 0.86, 0.55, 1)
            ctx.fill()
            if not glow:
                txt("Pataliputra", "Montserrat", 30, CREAM, 600).draw(ctx, PX + 18, PY + 4, d)
        ctx.restore()

    def textpanel(self, ctx, t):
        a = ep(t, 5.6, 6.6)
        if a <= 0:
            return
        g = cairo.LinearGradient(0, 0, 900, 0)
        g.add_color_stop_rgba(0, 0.07, 0.05, 0.04, 0.85 * a)
        g.add_color_stop_rgba(0.7, 0.07, 0.05, 0.04, 0.55 * a)
        g.add_color_stop_rgba(1, 0.07, 0.05, 0.04, 0)
        ctx.set_source(g)
        ctx.rectangle(0, 0, 900, H)
        ctx.fill()
        y = 330
        for (kind, s), t0 in zip(TEXT_LINES, TEXT_T):
            p = ep(t, t0, t0 + 0.9)
            dy = 26 * (1 - p)
            if kind == "h":
                txt(s, "Cinzel", 72, SAFFRON, 700).draw(ctx, 110, y + dy, p)
                y += 100
            elif kind == "d":
                ctx.set_source_rgba(*hexc(SAFFRON)[:3], p)
                ctx.rectangle(112, y + 22, 50 * p, 2); ctx.fill()
                txt(s, "Montserrat", 34, CREAM, 500, tracking=3).draw(ctx, 180, y + dy, p * 0.85)
                y += 86
            else:
                ctx.set_source_rgba(*hexc(SAFFRON)[:3], p)
                cx, cy, r = 122, y + 30, 7
                ctx.move_to(cx, cy - r); ctx.line_to(cx + r, cy); ctx.line_to(cx, cy + r); ctx.line_to(cx - r, cy)
                ctx.close_path(); ctx.fill()
                txt(s, "Montserrat", 40, CREAM, 400).draw(ctx, 150, y + dy, p)
                y += 72

    def chrome(self, ctx, t):
        timeline_bar(ctx, t, (0.95, 0.91, 0.82), hexc(SAFFRON)[:3], "Montserrat")
        a = ep(t, 6.0, 7.0)
        txt("Map approximate hai", "Montserrat", 22, CREAM, 400).draw(ctx, 112, 975, a * 0.55)

    def frame(self, t):
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        ctx = cairo.Context(surf)
        ctx.set_source_surface(self.bg); ctx.paint()
        ctx.set_source_surface(self.beam); ctx.paint_with_alpha(0.7 + 0.3 * math.sin(t * 0.5))
        self.map(ctx, t)
        self.title(ctx, t)
        gs = cairo.ImageSurface(cairo.FORMAT_ARGB32, W // 4, H // 4)
        g = cairo.Context(gs); g.scale(0.25, 0.25)
        self.map(g, t, glow=True)
        self.title(g, t, glow=True)
        glow_composite(ctx, gs, 5, 1.25)
        self.particles(ctx, t)
        self.textpanel(ctx, t)
        self.chrome(ctx, t)
        global_fade(ctx, t)
        return surf


def timeline_bar(ctx, t, col, acc, fname, y=1040, alpha=0.75):
    a = alpha * ep(t, 0.3, 1.3)
    ctx.set_source_rgba(*col, a * 0.35)
    ctx.set_line_width(2)
    ctx.move_to(160, y); ctx.line_to(1760, y); ctx.stroke()
    for yr, lab in [(-3000, "3000 BCE"), (-1500, "1500 BCE"), (0, "0"), (1000, "1000 CE"), (2024, "2024")]:
        x = year_x(yr)
        ctx.set_source_rgba(*col, a * 0.6)
        ctx.rectangle(x - 1, y - 6, 2, 12); ctx.fill()
        txt(lab, fname, 21 if fname == "Cormorant" else 19, "#%02x%02x%02x" % tuple(int(c * 255) for c in col), 500).draw(
            ctx, x, y + 9, a * 0.7, anchor="c")
    my = marker_year(t)
    mx = year_x(my)
    ctx.set_source_rgba(*acc, a / alpha)
    ctx.set_line_width(4)
    ctx.move_to(160, y); ctx.line_to(mx, y); ctx.stroke()
    ctx.arc(mx, y, 8, 0, 2 * math.pi); ctx.fill()
    if t > 5.6:
        la = ep(t, 5.6, 6.2)
        txt(fmt_year(my), fname, 22, "#%02x%02x%02x" % tuple(int(c * 255) for c in acc), 700).draw(
            ctx, mx, y - 40, la, anchor="c")


# ================================================================== STYLE 2: ROYAL MANUSCRIPT
INK = "#2b1d12"


class Manuscript:
    name = "manuscript"

    def __init__(self):
        n = fractal_noise(W, H, seed=11)
        stains = fractal_noise(W, H, seed=21, octaves=(2, 5, 12), weights=(0.5, 0.3, 0.2))
        rng = np.random.default_rng(4)
        fib = rng.random((H // 2, W // 16)).astype(np.float32)
        from PIL import Image
        fib = np.asarray(Image.fromarray((fib * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC), np.float32) / 255
        base = np.array([0xEC, 0xDD, 0xBC], np.float32)
        img = base * (0.9 + 0.12 * n[..., None]) - np.clip(stains - 0.55, 0, 1)[..., None] * np.array([70, 80, 90]) \
            + (fib[..., None] - 0.5) * 10
        v = vignette(W, H, 0.55, 2.6)[..., None]
        img = img * v + (1 - v) * np.array([90, 50, 20]) * 0.6
        rgba = np.dstack([np.clip(img, 0, 255).astype(np.uint8), np.full((H, W), 255, np.uint8)])
        self.bg = surface_from_rgba(rgba)

    def border(self, ctx, t):
        p = ep(t, 0.2, 2.6)
        if p <= 0:
            return
        for inset, col, lw in [(40, RED, 5), (54, TEAL, 2), (64, RED, 1.2)]:
            pts = [(inset, inset), (W - inset, inset), (W - inset, H - inset), (inset, H - inset), (inset, inset)]
            ctx.set_source_rgba(*hexc(col)[:3], 0.9)
            ctx.set_line_width(lw)
            partial_polyline(ctx, pts, p)
            ctx.stroke()
        q = ease_back(prog(t, 2.0, 2.8))
        if q > 0:
            for cx, cy in [(52, 52), (W - 52, 52), (W - 52, H - 52), (52, H - 52)]:
                self.rosette(ctx, cx, cy, 22 * q, RED)

    def rosette(self, ctx, cx, cy, r, col, alpha=1.0):
        ctx.save()
        ctx.translate(cx, cy)
        ctx.set_source_rgba(*hexc(EC := "#EFE1C2")[:3], alpha)
        ctx.arc(0, 0, r, 0, 2 * math.pi); ctx.fill()
        ctx.set_source_rgba(*hexc(col)[:3], alpha)
        for i in range(8):
            ctx.save(); ctx.rotate(i * math.pi / 4)
            ctx.move_to(0, 0)
            ctx.curve_to(r * 0.35, -r * 0.3, r * 0.75, -r * 0.2, r * 0.95, 0)
            ctx.curve_to(r * 0.75, r * 0.2, r * 0.35, r * 0.3, 0, 0)
            ctx.fill(); ctx.restore()
        ctx.set_source_rgba(*hexc(TEAL)[:3], alpha)
        ctx.arc(0, 0, r * 0.25, 0, 2 * math.pi); ctx.fill()
        ctx.restore()

    def wipe_text(self, ctx, sprite, x, y, p, anchor="c", soft=120):
        """Ink-wipe reveal left->right with soft edge."""
        if p <= 0:
            return
        ox = {"l": 0, "c": sprite.w / 2, "r": sprite.w}[anchor]
        x0 = x - ox
        edge = x0 - soft + (sprite.w + 2 * soft) * p
        g = cairo.LinearGradient(edge - soft, 0, edge, 0)
        g.add_color_stop_rgba(0, 0, 0, 0, 1)
        g.add_color_stop_rgba(1, 0, 0, 0, 0)
        ctx.save()
        ctx.set_source_surface(sprite.surf, x0 - sprite.pad, y - sprite.pad)
        ctx.mask(g)
        ctx.restore()

    def title(self, ctx, t):
        out = 1 - ep(t, 4.6, 5.4)
        if out <= 0:
            return
        ctx.push_group()
        lab = txt("~ PART 1 ~", "Cormorant", 36, RED, 700, tracking=10)
        lab.draw(ctx, 960, 318, ep(t, 0.6, 1.6), anchor="c")
        self.wipe_text(ctx, txt("BHARAT KA ITIHAAS", "Cinzel", 96, RED, 800), 960, 375, ep(t, 0.6, 2.8))
        q = ep(t, 1.4, 3.0)
        y = 532
        L = 430 * q
        ctx.set_source_rgba(*hexc(INK)[:3], 0.85)
        ctx.set_line_width(2)
        for sx in (-1, 1):
            ctx.move_to(960 + sx * 34, y); ctx.line_to(960 + sx * (34 + L), y)
            ctx.move_to(960 + sx * 50, y + 8); ctx.line_to(960 + sx * (50 + L * 0.8), y + 8)
        ctx.stroke()
        if q > 0:
            self.rosette(ctx, 960, y + 4, 24 * ease_back(prog(t, 1.4, 2.2)), RED)
        self.wipe_text(ctx, txt("Part 1: Pracheen Bharat — Pashaan Yug se Harsha tak", "Cormorant", 46, INK, 600),
                       960, 572, ep(t, 1.9, 3.4))
        ctx.pop_group_to_source()
        ctx.paint_with_alpha(out)

    def map(self, ctx, t):
        a = ep(t, 4.9, 6.0)
        if a <= 0:
            return
        ctx.save()
        ctx.rectangle(66, 66, W - 132, H - 132)
        ctx.clip()
        apply_cam(ctx, t)
        cf = coast_frac(t)
        path_rings(ctx, LAND_RINGS, proj)
        ctx.set_source_rgba(0.55, 0.38, 0.18, 0.13 * a * cf)
        ctx.fill()
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.set_source_rgba(0.17, 0.11, 0.07, 0.12 * a)
        ctx.set_line_width(9)
        for r in LAND_RINGS_PX:
            partial_polyline(ctx, r, cf)
        ctx.stroke()
        ctx.set_source_rgba(0.17, 0.11, 0.07, 0.85 * a)
        ctx.set_line_width(1.8)
        for r in LAND_RINGS_PX:
            partial_polyline(ctx, r, cf)
        ctx.stroke()
        rf = ease(prog(t, 5.8, 8.0))
        ctx.set_source_rgba(*hexc(TEAL)[:3], 0.9 * a)
        ctx.set_line_width(2.2)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        for r in RIVERS_PX:
            partial_polyline(ctx, r, rf)
        ctx.stroke()
        R = empire_R(t)
        if R > 1:
            ctx.save()
            path_rings(ctx, MAURYA_RINGS, proj)
            ctx.clip()
            for k, (rr, al) in enumerate([(1.0, 0.16), (0.94, 0.08), (0.82, 0.07), (0.6, 0.06)]):
                blob_path(ctx, PX, PY, R * rr, seed=k * 1.7)
                ctx.set_source_rgba(*hexc(RED)[:3], al)
                ctx.fill()
            blob_path(ctx, PX, PY, R, seed=0)
            ctx.set_source_rgba(*hexc(RED)[:3], 0.35)
            ctx.set_line_width(5)
            ctx.stroke()
            ctx.restore()
            ea = ep(t, 10.6, 11.8)
            if ea > 0:
                path_rings(ctx, MAURYA_RINGS, proj)
                ctx.set_source_rgba(*hexc(RED)[:3], 0.8 * ea)
                ctx.set_line_width(2.4)
                ctx.set_dash([10, 6])
                ctx.stroke()
                ctx.set_dash([])
        d = ease_back(prog(t, 6.6, 7.2))
        if d > 0:
            ph = ((t - 6.6) * 0.6) % 1
            ctx.arc(PX, PY, 10 + 30 * ph, 0, 2 * math.pi)
            ctx.set_source_rgba(*hexc(RED)[:3], 0.6 * (1 - ph) * d)
            ctx.set_line_width(2); ctx.stroke()
            self.rosette(ctx, PX, PY, 14 * d, RED)
            txt("Pataliputra", "Cormorant", 36, INK, 700).draw(ctx, PX + 20, PY - 2, d)
        ctx.restore()

    def textpanel(self, ctx, t):
        a = ep(t, 5.6, 6.6)
        if a <= 0:
            return
        x0, y0, w, h = 90, 290, 760, 420
        ctx.save()
        ctx.translate(0, 20 * (1 - a))
        ctx.rectangle(x0, y0, w, h)
        ctx.set_source_rgba(0.93, 0.86, 0.71, 0.92 * a); ctx.fill_preserve()
        ctx.set_source_rgba(*hexc(RED)[:3], 0.8 * a); ctx.set_line_width(3); ctx.stroke()
        ctx.rectangle(x0 + 10, y0 + 10, w - 20, h - 20)
        ctx.set_source_rgba(*hexc(TEAL)[:3], 0.7 * a); ctx.set_line_width(1.2); ctx.stroke()
        for cx, cy in [(x0, y0), (x0 + w, y0), (x0 + w, y0 + h), (x0, y0 + h)]:
            self.rosette(ctx, cx, cy, 14, RED, a)
        y = 325
        for (kind, s), t0 in zip(TEXT_LINES, TEXT_T):
            p = ep(t, t0, t0 + 1.0)
            if kind == "h":
                self.wipe_text(ctx, txt(s, "Cinzel", 66, RED, 800), 130, y, p, anchor="l")
                y += 96
            elif kind == "d":
                txt(s, "Cormorant", 40, INK, 700, tracking=2).draw(ctx, 132, y, p)
                y += 84
            else:
                if p > 0:
                    self.rosette(ctx, 140, y + 30, 11 * ease_back(prog(t, t0, t0 + 0.6)), RED)
                self.wipe_text(ctx, txt(s, "Cormorant", 46, INK, 600), 168, y, p, anchor="l")
                y += 76
        ctx.restore()

    def chrome(self, ctx, t):
        timeline_bar(ctx, t, (0.17, 0.11, 0.07), hexc(RED)[:3], "Cormorant", y=982, alpha=0.9)
        txt("Map approximate hai", "Cormorant", 28, INK, 600).draw(ctx, 1830, 905, ep(t, 6.0, 7.0) * 0.75, anchor="r")

    def frame(self, t):
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        ctx = cairo.Context(surf)
        ctx.set_source_surface(self.bg); ctx.paint()
        self.map(ctx, t)
        self.title(ctx, t)
        self.textpanel(ctx, t)
        self.border(ctx, t)
        self.chrome(ctx, t)
        global_fade(ctx, t)
        return surf


# ================================================================== STYLE 3: MODERN DATA
WHITE = "#F4F6FA"
SOFT = "#B9C4D6"


class Modern:
    name = "modern"

    def __init__(self):
        y, x = np.mgrid[0:H, 0:W].astype(np.float32)
        top, bot = np.array([10, 15, 28], np.float32), np.array([18, 26, 44], np.float32)
        img = top + (bot - top) * (y / H)[..., None]
        glow = np.exp(-(((x - 1250) / 800) ** 2 + ((y - 500) / 500) ** 2))[..., None]
        img += glow * np.array([10, 22, 30])
        grid = ((x % 64 < 1) | (y % 64 < 1)).astype(np.float32)[..., None] * 7
        img += grid
        img += (fractal_noise(W, H, seed=5, octaves=(1, 2), weights=(0.5, 0.5))[..., None] - 0.5) * 8
        img *= vignette(W, H, 0.5)[..., None]
        rgba = np.dstack([np.clip(img, 0, 255).astype(np.uint8), np.full((H, W), 255, np.uint8)])
        self.bg = surface_from_rgba(rgba)
        # dot matrix
        import shapely
        sp = 13
        gx, gy = np.meshgrid(np.arange(300, 2150, sp, dtype=np.float32), np.arange(-120, 1200, sp, dtype=np.float32))
        gx, gy = gx.ravel(), gy.ravel()
        lon = proj.lon0 + (gx - proj.cx) / (proj.s * proj.k)
        lat = proj.lat0 - (gy - proj.cy) / proj.s
        inside = shapely.contains_xy(land, lon, lat)
        self.dx, self.dy = gx[inside], gy[inside]
        lon, lat = lon[inside], lat[inside]
        self.emp = shapely.contains_xy(MAURYA, lon, lat)
        ang = np.arctan2(self.dy - PY, self.dx - PX)
        noise = 1 + 0.09 * np.sin(3 * ang) + 0.05 * np.sin(7 * ang + 1.3) + 0.025 * np.sin(13 * ang + 2.1)
        self.dist = np.hypot(self.dx - PX, self.dy - PY) / noise
        self.dcen = np.hypot(self.dx - 1260, self.dy - 540)

    def title(self, ctx, t, glow=False):
        out = 1 - ep(t, 4.6, 5.3)
        if out <= 0:
            return
        ctx.save()
        ctx.translate(-80 * ep(t, 4.6, 5.3), 0)
        x0 = 200
        bar = ep(t, 0.3, 1.2)
        ctx.set_source_rgba(*hexc(SAFFRON)[:3], out)
        ctx.rectangle(x0, 330, 90 * bar, 8); ctx.fill()
        if not glow:
            txt("PART 01  ·  PRACHEEN BHARAT", "Montserrat", 28, SAFFRON, 600, tracking=6).draw(
                ctx, x0 + 110 * bar, 318, ep(t, 0.6, 1.4) * out)
        words = ["BHARAT", "KA", "ITIHAAS"]
        x = x0
        for i, wd in enumerate(words):
            s = txt(wd, "Montserrat", 110, WHITE, 800)
            p = ease_out(prog(t, 0.7 + i * 0.18, 1.6 + i * 0.18))
            ctx.save()
            ctx.rectangle(x - 10, 370, s.w + 20, 150); ctx.clip()
            s.draw(ctx, x, 380 + 140 * (1 - p), out * (0.6 if glow else 1))
            ctx.restore()
            x += s.w + 34
        if not glow:
            sa = ep(t, 1.8, 2.8) * out
            txt("Pashaan Yug se Harsha tak", "Montserrat", 44, SOFT, 300).draw(ctx, x0, 545 + 20 * (1 - sa), sa)
            ln = ep(t, 2.2, 3.4)
            ctx.set_source_rgba(1, 1, 1, 0.18 * out)
            ctx.rectangle(x0, 640, 1100 * ln, 1); ctx.fill()
        ctx.restore()

    def map(self, ctx, t, glow=False):
        a = ep(t, 4.9, 6.0)
        if a <= 0:
            return
        ctx.save()
        apply_cam(ctx, t)
        if not glow:
            reveal = (5.0 + self.dcen / 1100 * 1.8) <= t + 0.6
            ra = np.clip((t + 0.6 - (5.0 + self.dcen / 1100 * 1.8)) / 0.6, 0, 1)
            R = empire_R(t)
            on = self.emp & (self.dist < R)
            # base dots in 4 alpha buckets
            for lo, hi in [(0, .33), (.33, .66), (.66, .999), (.999, 1.01)]:
                m = reveal & (ra >= lo) & (ra < hi) & ~on
                if not m.any():
                    continue
                al = (lo + hi) / 2 if hi < 1.01 else 1
                for x, y in zip(self.dx[m], self.dy[m]):
                    ctx.rectangle(x - 2.2, y - 2.2, 4.4, 4.4)
                ctx.set_source_rgba(0.55, 0.64, 0.78, 0.55 * al * a)
                ctx.fill()
            if on.any():
                front = np.clip(1 - (R - self.dist[on]) / 120, 0, 1)
                for lo, hi in [(0, .5), (.5, 1.01)]:
                    m = (front >= lo) & (front < hi)
                    ctx.set_source_rgba(*(hexc("#FFD58A")[:3] if lo else hexc(SAFFRON)[:3]), 1)
                    for x, y in zip(self.dx[on][m], self.dy[on][m]):
                        ctx.arc(x, y, 3.3 if lo else 3.0, 0, 2 * math.pi); ctx.new_sub_path()
                    ctx.fill()
        else:
            R = empire_R(t)
            on = self.emp & (self.dist < R)
            if on.any():
                ctx.set_source_rgba(*hexc(SAFFRON)[:3], 0.45)
                for x, y in zip(self.dx[on], self.dy[on]):
                    ctx.rectangle(x - 3, y - 3, 6, 6)
                ctx.fill()
        rf = ease(prog(t, 5.8, 8.0))
        ctx.set_source_rgba(0.30, 0.85, 0.85, 0.95 * a)
        ctx.set_line_width(2.0 if not glow else 4)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        for r in RIVERS_PX:
            partial_polyline(ctx, r, rf)
        ctx.stroke()
        d = ease_back(prog(t, 6.6, 7.2))
        if d > 0:
            for k in range(3):
                ph = ((t - 6.6) * 0.8 + k / 3) % 1
                ctx.arc(PX, PY, 8 + 55 * ph, 0, 2 * math.pi)
                ctx.set_source_rgba(1, 1, 1, 0.6 * (1 - ph) * d)
                ctx.set_line_width(1.5); ctx.stroke()
            ctx.arc(PX, PY, 9 * d, 0, 2 * math.pi)
            ctx.set_source_rgba(1, 1, 1, 1); ctx.fill()
            if not glow:
                s = txt("PATALIPUTRA", "Montserrat", 22, "#0B1220", 700, tracking=3)
                bx, by = PX + 22, PY - 18
                w = (s.w + 28) * d
                ctx.rectangle(bx, by, w, 36)
                ctx.set_source_rgba(1, 1, 1, 0.95); ctx.fill()
                ctx.save(); ctx.rectangle(bx, by, w, 36); ctx.clip()
                s.draw(ctx, bx + 14, by + 5, 1)
                ctx.restore()
        ctx.restore()

    def textpanel(self, ctx, t):
        a = ep(t, 5.6, 6.6)
        if a <= 0:
            return
        x0, y0, w, h = 100, 300, 800, 400
        ctx.save()
        ctx.translate(-40 * (1 - a), 0)
        r = 18
        ctx.new_sub_path()
        ctx.arc(x0 + w - r, y0 + r, r, -math.pi / 2, 0)
        ctx.arc(x0 + w - r, y0 + h - r, r, 0, math.pi / 2)
        ctx.arc(x0 + r, y0 + h - r, r, math.pi / 2, math.pi)
        ctx.arc(x0 + r, y0 + r, r, math.pi, 3 * math.pi / 2)
        ctx.close_path()
        ctx.set_source_rgba(0.08, 0.11, 0.19, 0.78 * a); ctx.fill_preserve()
        ctx.set_source_rgba(1, 1, 1, 0.10 * a); ctx.set_line_width(1.5); ctx.stroke()
        ctx.set_source_rgba(*hexc(SAFFRON)[:3], a)
        ctx.rectangle(x0, y0 + 40, 6, (h - 80) * ep(t, 5.8, 7.0)); ctx.fill()
        y = 340
        for (kind, s), t0 in zip(TEXT_LINES, TEXT_T):
            p = ep(t, t0, t0 + 0.7)
            dx = 30 * (1 - p)
            if kind == "h":
                txt(s, "Montserrat", 64, WHITE, 800).draw(ctx, 150 + dx, y, p)
                y += 98
            elif kind == "d":
                sp = txt(s, "Montserrat", 28, "#0B1220", 700, tracking=2)
                ctx.set_source_rgba(*hexc(SAFFRON)[:3], p)
                ctx.rectangle(150 + dx, y, sp.w + 32, 46); ctx.fill()
                sp.draw(ctx, 166 + dx, y + 6, p)
                y += 82
            else:
                ctx.set_source_rgba(*hexc(SAFFRON)[:3], p)
                ctx.arc(160 + dx, y + 29, 5, 0, 2 * math.pi); ctx.fill()
                txt(s, "Montserrat", 38, SOFT, 400).draw(ctx, 182 + dx, y, p)
                y += 70
        ctx.restore()

    def chrome(self, ctx, t):
        timeline_bar(ctx, t, (0.75, 0.80, 0.88), hexc(SAFFRON)[:3], "Montserrat")
        txt("MAP APPROXIMATE HAI", "Montserrat", 18, SOFT, 600, tracking=3).draw(
            ctx, 112, 980, ep(t, 6.0, 7.0) * 0.6)

    def frame(self, t):
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        ctx = cairo.Context(surf)
        ctx.set_source_surface(self.bg); ctx.paint()
        self.map(ctx, t)
        self.title(ctx, t)
        gs = cairo.ImageSurface(cairo.FORMAT_ARGB32, W // 4, H // 4)
        g = cairo.Context(gs); g.scale(0.25, 0.25)
        self.map(g, t, glow=True)
        self.title(g, t, glow=True)
        glow_composite(ctx, gs, 4, 1.1)
        self.textpanel(ctx, t)
        self.chrome(ctx, t)
        global_fade(ctx, t)
        return surf


STYLES = {"cinematic": Cinematic, "manuscript": Manuscript, "modern": Modern}
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "out", "samples")


def render(name):
    st = STYLES[name]()
    vw = VideoWriter(os.path.join(OUT, f"sample_{name}.mp4"))
    for i in range(int(DUR * FPS)):
        vw.write(st.frame(i / FPS))
    vw.close()
    print("done", name, flush=True)


def stills(name, times):
    st = STYLES[name]()
    for tt in times:
        st.frame(tt).write_to_png(os.path.join(OUT, f"still_{name}_{tt:.1f}.png"))


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    which = sys.argv[1] if len(sys.argv) > 1 else "all"
    names = list(STYLES) if which == "all" else [which]
    if "--frames" in sys.argv:
        times = [float(x) for x in sys.argv[sys.argv.index("--frames") + 1].split(",")]
        for n in names:
            stills(n, times)
    else:
        ps = [Process(target=render, args=(n,)) for n in names]
        [p.start() for p in ps]
        [p.join() for p in ps]
