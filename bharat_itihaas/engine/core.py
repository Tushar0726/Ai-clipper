"""Core rendering helpers: easing, text, backgrounds, glow, geo, ffmpeg writer."""
import json
import math
import os
import subprocess

import cairo
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1920, 1080, 30
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONTS = os.path.join(ROOT, "assets", "fonts")
GEO = os.path.join(ROOT, "assets", "geo")


# ---------------------------------------------------------------- easing
def clamp(x, a=0.0, b=1.0):
    return a if x < a else b if x > b else x


def prog(t, a, b):
    """Linear progress of t through [a,b], clamped."""
    return clamp((t - a) / (b - a)) if b > a else float(t >= a)


def ease(x):
    """ease-in-out cubic"""
    x = clamp(x)
    return 4 * x * x * x if x < 0.5 else 1 - (-2 * x + 2) ** 3 / 2


def ease_out(x):
    x = clamp(x)
    return 1 - (1 - x) ** 3


def ease_back(x, s=1.6):
    x = clamp(x)
    return 1 + (s + 1) * (x - 1) ** 3 + s * (x - 1) ** 2


def ep(t, a, b):
    return ease(prog(t, a, b))


def hexc(h, a=1.0):
    h = h.lstrip("#")
    return (int(h[0:2], 16) / 255, int(h[2:4], 16) / 255, int(h[4:6], 16) / 255, a)


# ---------------------------------------------------------------- numpy <-> cairo
def surface_from_rgba(arr):
    """arr: HxWx4 uint8 straight RGBA -> premultiplied cairo surface."""
    h, w = arr.shape[:2]
    a = arr[..., 3:4].astype(np.uint16)
    out = np.empty((h, w, 4), np.uint8)
    out[..., 0] = (arr[..., 2] * a[..., 0] // 255)
    out[..., 1] = (arr[..., 1] * a[..., 0] // 255)
    out[..., 2] = (arr[..., 0] * a[..., 0] // 255)
    out[..., 3] = arr[..., 3]
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
    surf.flush()
    stride = surf.get_stride()
    dst = np.ndarray((h, stride // 4, 4), np.uint8, buffer=surf.get_data())
    dst[:, :w] = out
    surf.mark_dirty()
    return surf


def surf_array(surf):
    surf.flush()
    return np.ndarray((surf.get_height(), surf.get_width(), 4), np.uint8, buffer=surf.get_data())


def _box(a, r, axis):
    if r < 1:
        return a
    pad = [(0, 0)] * a.ndim
    pad[axis] = (r + 1, r)
    p = np.pad(a, pad, mode="edge")
    c = np.cumsum(p, axis=axis, dtype=np.float32)
    n = a.shape[axis]
    hi = np.take(c, np.arange(2 * r + 1, 2 * r + 1 + n), axis=axis)
    lo = np.take(c, np.arange(0, n), axis=axis)
    return (hi - lo) / (2 * r + 1)


def blur_array(a, r, passes=2):
    f = a.astype(np.float32)
    for _ in range(passes):
        f = _box(_box(f, r, 0), r, 1)
    return f


# ---------------------------------------------------------------- text
_font_cache = {}
_text_cache = {}


def font(name, size, wght=None):
    key = (name, size, wght)
    if key not in _font_cache:
        f = ImageFont.truetype(os.path.join(FONTS, name + ".ttf"), size)
        if wght is not None:
            try:
                f.set_variation_by_axes([wght])
            except Exception:
                pass
        _font_cache[key] = f
    return _font_cache[key]


_cmaps = {}


def has_glyph(name, ch):
    if name not in _cmaps:
        from fontTools.ttLib import TTFont
        _cmaps[name] = set(TTFont(os.path.join(FONTS, name + ".ttf")).getBestCmap().keys())
    return ord(ch) in _cmaps[name] or ch in " \n"


def _fallback(size, wght):
    path = "/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf" % ("-Bold" if (wght or 400) >= 600 else "")
    key = ("__dv", size, path)
    if key not in _font_cache:
        _font_cache[key] = ImageFont.truetype(path, size)
    return _font_cache[key]


def runs(s, fname, size, wght):
    """Split s into (text, font) runs, using DejaVu for glyphs the primary font lacks."""
    prim, fb = font(fname, size, wght), _fallback(size, wght)
    out = []
    for ch in s:
        f = prim if has_glyph(fname, ch) else fb
        if out and out[-1][1] is f:
            out[-1][0] += ch
        else:
            out.append([ch, f])
    return out


def text_width(s, fname, size, wght=None, tracking=0):
    w = sum(f.getlength(r) for r, f in runs(s, fname, size, wght))
    return w + tracking * max(0, len(s) - 1)


class Txt:
    """Pre-rendered text sprite. (x,y) passed to draw() is the top-left of the line box."""

    def __init__(self, s, fname, size, color, wght=None, tracking=0):
        f = font(fname, size, wght)
        asc, desc = f.getmetrics()
        self.size = size
        self.asc, self.desc = asc, desc
        pad = int(size * 0.35)
        rs = runs(s, fname, size, wght)
        if tracking:
            items = [(ch, fo, fo.getlength(ch)) for r, fo in rs for ch in r]
            self.w = sum(i[2] for i in items) + tracking * (len(items) - 1)
        else:
            items = [(r, fo, fo.getlength(r)) for r, fo in rs]
            self.w = sum(i[2] for i in items)
        self.h = asc + desc
        img = Image.new("L", (int(self.w) + 2 * pad + 2, self.h + 2 * pad), 0)
        d = ImageDraw.Draw(img)
        x = pad
        for r, fo, cw in items:
            # align fallback glyph baselines with the primary font
            dy = asc - fo.getmetrics()[0]
            d.text((x, pad + dy), r, font=fo, fill=255)
            x += cw + tracking
        m = np.array(img)
        rgba = np.zeros(m.shape + (4,), np.uint8)
        c = hexc(color) if isinstance(color, str) else color
        rgba[..., 0] = int(c[0] * 255)
        rgba[..., 1] = int(c[1] * 255)
        rgba[..., 2] = int(c[2] * 255)
        rgba[..., 3] = m
        self.pad = pad
        self.surf = surface_from_rgba(rgba)

    def draw(self, ctx, x, y, alpha=1.0, scale=1.0, anchor="l"):
        if alpha <= 0.003:
            return
        ctx.save()
        ox = {"l": 0, "c": self.w / 2, "r": self.w}[anchor]
        ctx.translate(x, y)
        if scale != 1.0:
            ctx.translate(ox, self.h / 2)
            ctx.scale(scale, scale)
            ctx.translate(-ox, -self.h / 2)
        ctx.set_source_surface(self.surf, -ox - self.pad, -self.pad)
        ctx.get_source().set_filter(cairo.FILTER_GOOD)
        ctx.paint_with_alpha(alpha)
        ctx.restore()


def txt(s, fname, size, color, wght=None, tracking=0):
    key = (s, fname, size, str(color), wght, tracking)
    if key not in _text_cache:
        _text_cache[key] = Txt(s, fname, size, color, wght, tracking)
    return _text_cache[key]


def wrap(s, fname, size, wght, max_w):
    words, lines, cur = s.split(), [], ""
    for wd in words:
        t = (cur + " " + wd).strip()
        if text_width(t, fname, size, wght) <= max_w or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- noise / backgrounds
def fractal_noise(w, h, seed=1, octaves=(4, 16, 64, 256), weights=(0.45, 0.25, 0.18, 0.12)):
    rng = np.random.default_rng(seed)
    acc = np.zeros((h, w), np.float32)
    for o, wt in zip(octaves, weights):
        gw, gh = max(2, w // o), max(2, h // o)
        g = (rng.random((gh, gw)) * 255).astype(np.uint8)
        im = Image.fromarray(g).resize((w, h), Image.BICUBIC)
        acc += np.asarray(im, np.float32) / 255 * wt
    return acc / sum(weights)


def vignette(w, h, strength=0.6, power=2.2):
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    dx = (x - w / 2) / (w / 2)
    dy = (y - h / 2) / (h / 2)
    d = np.sqrt(dx * dx * 0.8 + dy * dy)
    return 1 - strength * np.clip(d / 1.25, 0, 1) ** power


# ---------------------------------------------------------------- geo
class Proj:
    def __init__(self, cx=1260, cy=520, lon0=79.0, lat0=21.5, s=30.0):
        self.cx, self.cy, self.lon0, self.lat0, self.s = cx, cy, lon0, lat0, s
        self.k = math.cos(math.radians(lat0))

    def __call__(self, lon, lat):
        return (self.cx + (lon - self.lon0) * self.s * self.k, self.cy - (lat - self.lat0) * self.s)


_geo_cache = {}


def load_geo():
    if "g" in _geo_cache:
        return _geo_cache["g"]
    from shapely.geometry import box, shape
    from shapely.ops import unary_union

    bb = box(40, -15, 125, 55)
    land = json.load(open(os.path.join(GEO, "ne_50m_land.geojson")))
    polys = []
    for f in land["features"]:
        g = shape(f["geometry"])
        if g.intersects(bb):
            polys.append(g.intersection(bb))
    land_geom = unary_union(polys).simplify(0.02)
    rivers = {}
    rv = json.load(open(os.path.join(GEO, "ne_50m_rivers_lake_centerlines.geojson")))
    for f in rv["features"]:
        n = (f["properties"].get("name") or "").strip()
        g = f["geometry"]
        lines = [g["coordinates"]] if g["type"] == "LineString" else g["coordinates"]
        lines = [l for l in lines if any(60 < x < 98 and 5 < y < 38 for x, y in l)]
        if lines:
            rivers.setdefault(n, []).extend(lines)
    _geo_cache["g"] = (land_geom, rivers)
    return _geo_cache["g"]


def geom_rings(geom):
    """Exterior + interior rings of (Multi)Polygon as lists of (lon,lat)."""
    out = []
    gs = getattr(geom, "geoms", [geom])
    for g in gs:
        if g.geom_type != "Polygon" or g.area < 0.02:
            continue
        out.append(list(g.exterior.coords))
        for i in g.interiors:
            out.append(list(i.coords))
    return out


def path_rings(ctx, rings, proj):
    for r in rings:
        for i, (lo, la) in enumerate(r):
            x, y = proj(lo, la)
            (ctx.move_to if i == 0 else ctx.line_to)(x, y)
        ctx.close_path()


def partial_polyline(ctx, pts, frac):
    """Draw first frac (0-1) of a screen-space polyline as a path."""
    if frac <= 0 or len(pts) < 2:
        return
    seg = [math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
    total = sum(seg)
    target = total * frac
    ctx.move_to(*pts[0])
    acc = 0
    for i, L in enumerate(seg):
        if acc + L >= target:
            f = (target - acc) / L if L else 0
            x = pts[i][0] + (pts[i + 1][0] - pts[i][0]) * f
            y = pts[i][1] + (pts[i + 1][1] - pts[i][1]) * f
            ctx.line_to(x, y)
            return
        ctx.line_to(*pts[i + 1])
        acc += L


# ---------------------------------------------------------------- writer
class VideoWriter:
    def __init__(self, path, fps=FPS):
        self.path = path
        self.tmp = path[:-4] + ".tmp.mp4"
        self.p = subprocess.Popen(
            ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra",
             "-s", f"{W}x{H}", "-r", str(fps), "-i", "-", "-c:v", "libx264", "-crf", "18",
             "-preset", "veryfast", "-pix_fmt", "yuv420p", "-movflags", "+faststart", self.tmp],
            stdin=subprocess.PIPE)

    def write(self, surf):
        surf.flush()
        self.p.stdin.write(surf.get_data())

    def close(self):
        self.p.stdin.close()
        if self.p.wait() != 0:
            raise RuntimeError("ffmpeg failed for " + self.path)
        os.replace(self.tmp, self.path)
