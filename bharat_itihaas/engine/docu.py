"""Documentary style v2: tilted 3D terrain map, parallax photo plates, blueprint, museum exhibit,
Hindi glowing captions, light-leak / zoom-blur transitions."""
import math
import os
import random

import cairo
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from .cine import geo, partial_polyline, point_at, smooth_poly, timeline_bar
from .core import H, W, clamp, ease, ease_back, ease_out, ep, prog, surf_array, txt
from . import terrain

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONTS = os.path.join(ROOT, "assets", "fonts")


# ---------------------------------------------------------------- helpers
def new_surface():
    return cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)


def arr(surf):
    return surf_array(surf)


def from_bgra(a):
    s = new_surface()
    arr(s)[...] = a
    s.mark_dirty()
    return s


def grade(a, warm=0.06, vig=0.5):
    """a: HxWx4 uint8 BGRA -> graded copy (teal shadows, warm highlights, vignette)."""
    f = a[..., :3].astype(np.float32) / 255
    lum = f.mean(axis=2, keepdims=True)
    f = f + (1 - lum) * np.array([0.05, 0.03, 0.0]) * 0.8 + lum * np.array([-0.03, 0.02, warm]) * 1.0
    f = np.clip((f - 0.5) * 1.08 + 0.5, 0, 1)
    f *= _vignette(vig)[..., None]
    out = a.copy()
    out[..., :3] = (f * 255).astype(np.uint8)
    return out


_vig = {}


def _vignette(s):
    if s not in _vig:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        d = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 * 0.85 + ((yy - H / 2) / (H / 2)) ** 2)
        _vig[s] = 1 - s * np.clip(d / 1.3, 0, 1) ** 2.2
    return _vig[s]


_grain = None


def film_grain(a, t, amt=7.0):
    global _grain
    if _grain is None:
        _grain = (np.random.default_rng(5).random((8, H, W)) - 0.5).astype(np.float32)
    g = _grain[int(t * 24) % 8][..., None] * amt
    a[..., :3] = np.clip(a[..., :3].astype(np.float32) + g, 0, 255).astype(np.uint8)
    return a


# ---------------------------------------------------------------- Hindi captions (raqm via Pillow)
_cap_cache = {}


def caption_img(text, size=96, color=(255, 214, 64), font="Mukta-ExtraBold.ttf"):
    key = (text, size, color, font)
    if key in _cap_cache:
        return _cap_cache[key]
    f = ImageFont.truetype(os.path.join(FONTS, font), size, layout_engine=ImageFont.Layout.RAQM)
    bb = f.getbbox(text)
    pad = 60
    w, h = bb[2] - bb[0] + 2 * pad, bb[3] - bb[1] + 2 * pad
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).text((pad - bb[0], pad - bb[1]), text, font=f, fill=255)
    stroke = Image.new("L", (w, h), 0)
    ImageDraw.Draw(stroke).text((pad - bb[0], pad - bb[1]), text, font=f, fill=255, stroke_width=6, stroke_fill=255)
    glow = mask.filter(ImageFilter.GaussianBlur(18))
    out = np.zeros((h, w, 4), np.float32)
    g = np.asarray(glow, np.float32)[..., None] / 255
    out[..., :3] += np.array([255, 140, 20]) * g * 1.4
    out[..., 3:] += g * 200
    s = np.asarray(stroke, np.float32)[..., None] / 255
    out[..., :3] = out[..., :3] * (1 - s) + np.array([40, 16, 0]) * s
    out[..., 3:] = np.maximum(out[..., 3:], s * 255)
    m = np.asarray(mask, np.float32)[..., None] / 255
    out[..., :3] = out[..., :3] * (1 - m) + np.array(color) * m
    out[..., 3:] = np.maximum(out[..., 3:], m * 255)
    out = np.clip(out, 0, 255).astype(np.uint8)
    # to premultiplied BGRA cairo surface
    a = out[..., 3:4].astype(np.uint16)
    bgra = np.dstack([out[..., 2:3] * a // 255, out[..., 1:2] * a // 255, out[..., 0:1] * a // 255, out[..., 3:4]]).astype(np.uint8)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
    st = surf.get_stride() // 4
    arr_ = np.ndarray((h, st, 4), np.uint8, buffer=surf.get_data())
    arr_[:, :w] = bgra
    surf.mark_dirty()
    _cap_cache[key] = (surf, w, h)
    return _cap_cache[key]


def draw_caption(ctx, text, cx, cy, t, t0, size=96, color=(255, 214, 64), t_out=None):
    """Typed-in reveal (soft left->right wipe) with a gentle scale settle."""
    if t < t0:
        return
    surf, w, h = caption_img(text, size, color)
    p = ease_out(prog(t, t0, t0 + 0.9))
    out = 1 - ep(t, t_out, t_out + 0.5) if t_out else 1
    if out <= 0:
        return
    x0, y0 = cx - w / 2, cy - h / 2
    g = cairo.LinearGradient(x0, 0, x0 + w, 0)
    edge = clamp(p * 1.15)
    g.add_color_stop_rgba(0, 0, 0, 0, 1)
    g.add_color_stop_rgba(max(0.001, edge - 0.08), 0, 0, 0, 1)
    g.add_color_stop_rgba(min(0.999, edge + 0.0001), 0, 0, 0, 0)
    ctx.save()
    sc = 1.06 - 0.06 * p
    ctx.translate(cx, cy); ctx.scale(sc, sc); ctx.translate(-cx, -cy)
    ctx.push_group()
    ctx.set_source_surface(surf, x0, y0)
    ctx.mask(g)
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(out)
    ctx.restore()


def subtitle(ctx, text, t, t0, t1, y=1000):
    a = min(ep(t, t0, t0 + 0.4), 1 - ep(t, t1 - 0.4, t1))
    if a <= 0:
        return
    s = txt(text, "Montserrat", 40, "#FFFFFF", 600)
    pad = 22
    ctx.save()
    ctx.set_source_rgba(0, 0, 0, 0.55 * a)
    x0 = 960 - s.w / 2 - pad
    ctx.rectangle(x0, y - 8, s.w + 2 * pad, s.h + 16); ctx.fill()
    s.draw(ctx, 960, y, a, anchor="c")
    ctx.restore()


# ---------------------------------------------------------------- 3D terrain map
class TerrainShot:
    """keys: list of (t, zoom, lon, lat, tilt); pins: (name, lon, lat, t); river_t: (t0,t1) highlight Indus etc."""

    def __init__(self, keys, pins=(), rivers=(), river_t=(0, 2), arrows=()):
        self.keys, self.pins, self.river_t = keys, pins, river_t
        G = geo()
        self.proj = G["proj"]
        self.rivers = [[self.proj(*p) for p in line] for n in rivers for line in G["rivers"].get(n, [])]
        self.arrows = arrows

    def cam(self, t):
        ks = self.keys
        if t <= ks[0][0]:
            return ks[0][1:]
        for a, b in zip(ks, ks[1:]):
            if t <= b[0]:
                u = ease(prog(t, a[0], b[0]))
                return tuple(a[i] + (b[i] - a[i]) * u for i in range(1, 5))
        return ks[-1][1:]

    def render(self, t):
        z, lon, lat, tilt = self.cam(t)
        s = new_surface()
        ctx = cairo.Context(s)
        ctx.set_source_rgb(0.02, 0.05, 0.1); ctx.paint()
        fx, fy = self.proj(lon, lat)
        ctx.translate(960, 560); ctx.scale(z, z); ctx.translate(-fx, -fy)
        terrain.paint(ctx, self.proj)
        lw = 1 / z
        # coastline glow
        ctx.set_source_rgba(1.0, 0.92, 0.75, 0.55)
        ctx.set_line_width(1.6 * lw)
        for r in geo()["rings_px"]:
            ctx.move_to(*r[0])
            for q in r[1:]:
                ctx.line_to(*q)
        ctx.stroke()
        # rivers draw-in, glowing
        rf = ease(prog(t, *self.river_t))
        if rf > 0:
            for wdt, al in ((9, 0.25), (3.5, 0.95)):
                ctx.set_source_rgba(0.45, 0.9, 1.0, al)
                ctx.set_line_width(wdt * lw)
                ctx.set_line_cap(cairo.LINE_CAP_ROUND)
                for r in self.rivers:
                    partial_polyline(ctx, r, rf)
                ctx.stroke()
        # pins
        for name, plon, plat, pt in self.pins:
            d = ease_back(prog(t, pt, pt + 0.6))
            if d <= 0:
                continue
            x, y = self.proj(plon, plat)
            for k in range(2):
                ph = ((t - pt) * 0.7 + k * 0.5) % 1
                ctx.arc(x, y, (10 + 40 * ph) * lw, 0, 2 * math.pi)
                ctx.set_source_rgba(1, 0.85, 0.4, 0.8 * (1 - ph)); ctx.set_line_width(2.5 * lw); ctx.stroke()
            ctx.arc(x, y, 9 * d * lw, 0, 2 * math.pi); ctx.set_source_rgb(1, 0.95, 0.75); ctx.fill()
            # label plate
            lab = txt(name, "Montserrat", 30, "#FFFFFF", 700)
            ctx.save(); ctx.translate(x, y); ctx.scale(lw, lw)
            ctx.set_source_rgba(0.05, 0.03, 0.02, 0.7 * min(1, d))
            ctx.rectangle(18, -46, lab.w + 24, 44); ctx.fill()
            ctx.set_source_rgba(1, 0.8, 0.3, min(1, d)); ctx.rectangle(18, -46, 5, 44); ctx.fill()
            lab.draw(ctx, 32, -44, min(1, d))
            ctx.restore()
        a = arr(s).copy()
        # perspective tilt (3D): squeeze the top edge
        if tilt > 0.001:
            src = np.float32([[0, 0], [W, 0], [W, H], [0, H]])
            dx, dy = W * 0.16 * tilt, H * 0.08 * tilt
            dst = np.float32([[dx, dy], [W - dx, dy], [W + dx * 0.25, H], [-dx * 0.25, H]])
            M = cv2.getPerspectiveTransform(src, dst)
            a = cv2.warpPerspective(a, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT,
                                    borderValue=(20, 10, 4, 255))
            # atmospheric haze toward the horizon
            haze = np.clip(1 - np.arange(H, dtype=np.float32) / (H * 0.55), 0, 1)[:, None, None] * 0.55 * tilt
            a[..., :3] = (a[..., :3] * (1 - haze) + np.array([60, 40, 30]) * haze).astype(np.uint8)
        return grade(a, warm=0.03, vig=0.45)


# ---------------------------------------------------------------- photo plate (parallax)
class PlateShot:
    def __init__(self, path, z0=1.0, z1=1.14, pan=(-50, 50), sway=70, tint=False):
        from .parallax import Plate
        self.p = Plate(path, over=1.22, tint=tint)
        self.z0, self.z1, self.pan, self.sway = z0, z1, pan, sway
        self.dur = 1.0

    def render(self, t, t0=0.0, t1=10.0):
        u = ease(prog(t, t0, t1))
        z = self.z0 + (self.z1 - self.z0) * u
        a = self.p.render(zoom=z, pan=(self.pan[0] + (self.pan[1] - self.pan[0]) * u, 0), dolly=0.12 * u,
                          sway=(self.sway * (u - 0.5), 0))
        a[..., 3] = 255
        return grade(a, vig=0.55)


# ---------------------------------------------------------------- blueprint
class BlueprintShot:
    """Mohenjo-daro town plan drawn as a technical blueprint with dimension labels; photo inset."""

    def __init__(self, inset_path=None):
        self.inset = PlateShot(inset_path, 1.0, 1.08) if inset_path else None
        rng = np.random.default_rng(2)
        n = rng.random((H, W)).astype(np.float32)
        base = np.dstack([np.full((H, W), 74), np.full((H, W), 38), np.full((H, W), 10)]).astype(np.float32)
        base += (n[..., None] - 0.5) * 10
        self.bg = np.dstack([np.clip(base, 0, 255).astype(np.uint8), np.full((H, W), 255, np.uint8)])

    def render(self, t, marks):
        s = from_bgra(self.bg.copy())
        ctx = cairo.Context(s)
        # grid
        ctx.set_source_rgba(0.55, 0.75, 1.0, 0.12); ctx.set_line_width(1)
        for x in range(0, W, 40):
            ctx.move_to(x, 0); ctx.line_to(x, H)
        for y in range(0, H, 40):
            ctx.move_to(0, y); ctx.line_to(W, y)
        ctx.stroke()
        ctx.set_source_rgba(0.55, 0.75, 1.0, 0.25)
        for x in range(0, W, 200):
            ctx.move_to(x, 0); ctx.line_to(x, H)
        for y in range(0, H, 200):
            ctx.move_to(0, y); ctx.line_to(W, y)
        ctx.stroke()
        X0, Y0, S, N = 140, 170, 640, 5
        cell = S / N
        white = (0.92, 0.96, 1.0)
        # streets
        p = ease(prog(t, marks[0], marks[0] + 2.2))
        ctx.set_source_rgba(*white, 0.95); ctx.set_line_width(3)
        segs = [[(X0, Y0), (X0 + S, Y0), (X0 + S, Y0 + S), (X0, Y0 + S), (X0, Y0)]]
        for i in range(1, N):
            segs.append([(X0 + i * cell, Y0), (X0 + i * cell, Y0 + S)])
            segs.append([(X0, Y0 + i * cell), (X0 + S, Y0 + i * cell)])
        from .cine import draw_strokes
        draw_strokes(ctx, segs, p); ctx.stroke()
        # blocks hatch
        ha = ep(t, marks[0] + 1.5, marks[0] + 3)
        if ha > 0:
            ctx.set_source_rgba(*white, 0.22 * ha); ctx.set_line_width(1)
            for i in range(N):
                for j in range(N):
                    x, y = X0 + i * cell + 12, Y0 + j * cell + 12
                    for k in range(0, int(cell - 24), 14):
                        ctx.move_to(x + k, y); ctx.line_to(x, y + k)
            ctx.stroke()
        # drains
        pd = ease(prog(t, marks[1], marks[1] + 2.0))
        if pd > 0:
            ctx.set_source_rgba(0.4, 0.85, 1.0, 1); ctx.set_line_width(4); ctx.set_dash([12, 8])
            dr = [[(X0 + i * cell + 8, Y0), (X0 + i * cell + 8, Y0 + S)] for i in range(1, N)]
            draw_strokes(ctx, dr, pd); ctx.stroke(); ctx.set_dash([])
        # great bath + dimensions
        pb = ease(prog(t, marks[2], marks[2] + 1.6))
        if pb > 0:
            bx, by, bw, bh = X0 + cell * 1.2, Y0 + cell * 1.25, cell * 1.6, cell * 0.95
            ctx.set_source_rgba(1, 0.85, 0.4, 1); ctx.set_line_width(4)
            draw_strokes(ctx, [[(bx, by), (bx + bw, by), (bx + bw, by + bh), (bx, by + bh), (bx, by)]], pb); ctx.stroke()
            if pb > 0.95:
                ctx.set_source_rgba(0.4, 0.75, 1.0, 0.35); ctx.rectangle(bx + 6, by + 6, bw - 12, bh - 12); ctx.fill()
                da = ep(t, marks[2] + 1.4, marks[2] + 2.2)
                ctx.set_source_rgba(*white, da); ctx.set_line_width(1.5)
                ctx.move_to(bx, by - 26); ctx.line_to(bx + bw, by - 26)
                ctx.move_to(bx, by - 34); ctx.line_to(bx, by - 18); ctx.move_to(bx + bw, by - 34); ctx.line_to(bx + bw, by - 18)
                ctx.stroke()
                txt("~12 m", "Montserrat", 24, "#EAF4FF", 600).draw(ctx, bx + bw / 2, by - 62, da, anchor="c")
                txt("GREAT BATH", "Montserrat", 26, "#FFD98A", 700, tracking=3).draw(ctx, bx + bw / 2, by + bh / 2 - 16, da,
                                                                                    anchor="c")
        # labels (technical)
        for i, (lab, tt, yy) in enumerate([("GRID STREETS", marks[0] + 0.8, Y0 + S + 30),
                                            ("COVERED DRAINS", marks[1] + 0.5, Y0 + S + 72)]):
            a = ep(t, tt, tt + 0.6)
            if a > 0:
                txt(("— " if i == 0 else "- - ") + lab, "Montserrat", 26, "#9FDBFF" if i else "#EAF4FF", 700,
                    tracking=3).draw(ctx, X0, yy, a)
        # title block
        tb = ep(t, 0.3, 1.2)
        ctx.set_source_rgba(*white, 0.8 * tb); ctx.set_line_width(2)
        ctx.rectangle(X0, 60, 640, 70); ctx.stroke()
        txt("MOHENJO-DARO · TOWN PLAN (approx.)", "Montserrat", 28, "#EAF4FF", 700, tracking=2).draw(ctx, X0 + 20, 76, tb)
        out = arr(s).copy()
        # photo inset with frame
        if self.inset:
            ia = ep(t, marks[3], marks[3] + 0.8)
            if ia > 0:
                ph = self.inset.render(t, marks[3], marks[3] + 12)
                small = cv2.resize(ph, (880, 495), interpolation=cv2.INTER_AREA)
                x, y = 930, 300 + int(30 * (1 - ia))
                region = out[y:y + 495, x:x + 880].astype(np.float32)
                out[y:y + 495, x:x + 880] = (region * (1 - ia) + small.astype(np.float32) * ia).astype(np.uint8)
                s2 = from_bgra(out); c2 = cairo.Context(s2)
                c2.set_source_rgba(*white, ia); c2.set_line_width(4); c2.rectangle(x - 6, y - 6, 892, 507); c2.stroke()
                txt("Mohenjo-daro (kalpanik chitran)", "Montserrat", 22, "#EAF4FF", 500).draw(c2, x, y + 510, ia)
                out = arr(s2).copy()
        return grade(out, warm=0.0, vig=0.35)


# ---------------------------------------------------------------- museum exhibit
class MuseumShot:
    def __init__(self, path, title_hi, plaque):
        self.photo = PlateShot(path, 1.0, 1.06, pan=(-10, 10), sway=25)
        self.title_hi, self.plaque = title_hi, plaque
        rng = random.Random(4)
        self.dust = [(rng.random(), rng.random(), rng.uniform(0.3, 1), rng.random()) for _ in range(70)]
        n = np.random.default_rng(9).random((H, W)).astype(np.float32)
        n = cv2.GaussianBlur(n, (0, 0), 2)
        v = np.dstack([14 + 10 * n, 8 + 6 * n, 10 + 6 * n]).astype(np.float32)
        self.bg = np.dstack([np.clip(v, 0, 255).astype(np.uint8), np.full((H, W), 255, np.uint8)])

    def render(self, t, t0, marks=()):
        out = self.bg.copy()
        fw, fh = 900, 506
        x, y = (W - fw) // 2, 190
        ph = self.photo.render(t, t0, t0 + 14)
        small = cv2.resize(ph, (fw, fh), interpolation=cv2.INTER_AREA)
        a = ep(t, t0 + 0.2, t0 + 1.2)
        out[y:y + fh, x:x + fw] = (out[y:y + fh, x:x + fw].astype(np.float32) * (1 - a) + small * a).astype(np.uint8)
        s = from_bgra(out)
        ctx = cairo.Context(s)
        # gold frame (bevel)
        for k, (col, wdt) in enumerate([((0.55, 0.38, 0.12), 34), ((0.95, 0.78, 0.38), 6), ((0.35, 0.22, 0.06), 3)]):
            ctx.set_source_rgba(*col, a); ctx.set_line_width(wdt)
            o = [20, 36, 4][k]
            ctx.rectangle(x - o, y - o, fw + 2 * o, fh + 2 * o); ctx.stroke()
        # spotlight cone + pool
        g = cairo.RadialGradient(960, 100, 20, 960, 420, 900)
        g.add_color_stop_rgba(0, 1, 0.9, 0.7, 0.30 * a); g.add_color_stop_rgba(1, 1, 0.9, 0.7, 0)
        ctx.set_source(g); ctx.paint()
        ctx.move_to(860, -10); ctx.line_to(1060, -10); ctx.line_to(1500, 900); ctx.line_to(420, 900); ctx.close_path()
        lg = cairo.LinearGradient(0, 0, 0, 900)
        lg.add_color_stop_rgba(0, 1, 0.92, 0.75, 0.16 * a); lg.add_color_stop_rgba(1, 1, 0.92, 0.75, 0)
        ctx.set_source(lg); ctx.fill()
        for (px, py, sp, ph_) in self.dust:
            xx = 520 + px * 880 + 20 * math.sin(t * 0.6 + ph_ * 9)
            yy = (py * 900 - t * 18 * sp) % 900
            ctx.arc(xx, yy, 1.5 + 2 * sp, 0, 2 * math.pi)
            ctx.set_source_rgba(1, 0.92, 0.7, 0.35 * a * (0.5 + 0.5 * math.sin(t * 2 + ph_ * 7))); ctx.fill()
        # annotation rings
        for (mx, my, mr, mt, lab) in marks:
            ma = ep(t, mt, mt + 0.6)
            if ma > 0:
                ctx.set_source_rgba(1, 0.8, 0.3, ma); ctx.set_line_width(4)
                ctx.arc(x + mx * fw, y + my * fh, mr * ease_back(prog(t, mt, mt + 0.6)), 0, 2 * math.pi); ctx.stroke()
                txt(lab, "Montserrat", 28, "#FFD98A", 700).draw(ctx, x + mx * fw + mr + 14, y + my * fh - 18, ma)
        # brass plaque
        pa = ep(t, t0 + 1.0, t0 + 1.8)
        px0, py0, pw, phh = 960 - 360, y + fh + 50, 720, 140
        pg = cairo.LinearGradient(0, py0, 0, py0 + phh)
        pg.add_color_stop_rgba(0, 0.78, 0.6, 0.28, pa); pg.add_color_stop_rgba(1, 0.48, 0.34, 0.12, pa)
        ctx.set_source(pg); ctx.rectangle(px0, py0, pw, phh); ctx.fill()
        ctx.set_source_rgba(0.25, 0.15, 0.05, pa); ctx.set_line_width(3); ctx.rectangle(px0 + 6, py0 + 6, pw - 12, phh - 12); ctx.stroke()
        surf_t, w_, h_ = caption_img(self.title_hi, 52, (40, 20, 5), "Mukta-ExtraBold.ttf")
        ctx.save(); ctx.set_source_surface(surf_t, 960 - w_ / 2, py0 - 52); ctx.paint_with_alpha(pa * 0.0); ctx.restore()
        txt(self.title_hi_latin if hasattr(self, "title_hi_latin") else "", "Montserrat", 10, "#000000", 400)
        _plaque_text(ctx, self.title_hi, self.plaque, 960, py0 + 12, pa)
        out = arr(s).copy()
        return grade(out, warm=0.04, vig=0.6)


def _plaque_text(ctx, title, sub, cx, y, a):
    f = ImageFont.truetype(os.path.join(FONTS, "Mukta-ExtraBold.ttf"), 46, layout_engine=ImageFont.Layout.RAQM)
    key = ("plaque", title)
    if key not in _cap_cache:
        bb = f.getbbox(title)
        w, h = bb[2] - bb[0] + 20, bb[3] - bb[1] + 20
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((10 - bb[0], 10 - bb[1]), title, font=f, fill=(45, 24, 6, 255))
        a_ = np.asarray(im).astype(np.uint16)
        bgra = np.dstack([a_[..., 2] * a_[..., 3] // 255, a_[..., 1] * a_[..., 3] // 255, a_[..., 0] * a_[..., 3] // 255,
                          a_[..., 3]]).astype(np.uint8)
        s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
        st = s.get_stride() // 4
        np.ndarray((h, st, 4), np.uint8, buffer=s.get_data())[:, :w] = bgra
        s.mark_dirty()
        _cap_cache[key] = (s, w, h)
    s, w, h = _cap_cache[key]
    ctx.set_source_surface(s, cx - w / 2, y)
    ctx.paint_with_alpha(a)
    txt(sub, "Montserrat", 24, "#2D1806", 600).draw(ctx, cx, y + h + 2, a, anchor="c")


# ---------------------------------------------------------------- transitions
def light_leak(a, p):
    """Warm additive light sweep, p in 0..1 (peak at 0.5)."""
    k = math.sin(math.pi * clamp(p))
    if k <= 0.01:
        return a
    xs = np.linspace(-1, 1, W, dtype=np.float32)
    c = -1.2 + 2.4 * p
    band = np.exp(-((xs - c) / 0.35) ** 2)[None, :, None]
    add = band * np.array([60, 150, 255], np.float32) * k * 0.9 + k * 40
    out = a.astype(np.float32)
    out[..., :3] = np.clip(out[..., :3] + add, 0, 255)
    return out.astype(np.uint8)


def zoom_blur(a, amount):
    if amount <= 0.01:
        return a
    acc = a.astype(np.float32)
    n = 5
    for i in range(1, n):
        s = 1 + amount * 0.06 * i
        M = cv2.getRotationMatrix2D((W / 2, H / 2), 0, s)
        acc += cv2.warpAffine(a, M, (W, H), borderMode=cv2.BORDER_REFLECT).astype(np.float32)
    return (acc / n).astype(np.uint8)
