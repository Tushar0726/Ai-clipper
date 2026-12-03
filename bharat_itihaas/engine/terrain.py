"""Realistic terrain texture (Natural Earth shaded relief + ocean bottom, public domain) in the map's world projection."""
import os

import cairo
import cv2
import numpy as np
from PIL import Image

from .core import surf_array

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "assets", "relief", "india_gray_hr.png")
CACHE = os.path.join(ROOT, "assets", "relief", "terrain_world.png")
RAW_BOX = (40.0, 55.0, 125.0, -15.0)   # lon0, lat0(top), lon1, lat1(bottom)
F = 2.0                               # texture px per world px

_tex = {}


def _land_mask(proj, xmin, ymin, w, h):
    from .cine import geo
    m = np.zeros((h, w), np.uint8)
    for r in geo()["rings"]:
        pts = np.array([[(proj(lo, la)[0] - xmin) * F, (proj(lo, la)[1] - ymin) * F] for lo, la in r], np.int32)
        cv2.fillPoly(m, [pts], 255)
    return m


def build(proj):
    """Return (surface, xmin, ymin) of the colourised terrain in world coords (scaled by F)."""
    if "s" in _tex:
        return _tex["s"]
    lon0, lat0, lon1, lat1 = RAW_BOX
    x0, y0 = proj(lon0 + 0.5, lat0 - 0.5)
    x1, y1 = proj(lon1 - 0.5, lat1 + 0.5)
    xmin, ymin = min(x0, x1), min(y0, y1)
    w, h = int((max(x0, x1) - xmin) * F), int((max(y0, y1) - ymin) * F)
    if os.path.exists(CACHE):
        rgb = np.asarray(Image.open(CACHE).convert("RGB"))
    else:
        raw = np.asarray(Image.open(RAW).convert("L"), np.float32) / 255.0
        rh, rw = raw.shape
        X, Y = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
        wx, wy = X / F + xmin, Y / F + ymin
        lon = proj.lon0 + (wx - proj.cx) / (proj.s * proj.k)
        lat = proj.lat0 - (wy - proj.cy) / proj.s
        mx = ((lon - lon0) / (lon1 - lon0) * rw).astype(np.float32)
        my = ((lat0 - lat) / (lat0 - lat1) * rh).astype(np.float32)
        g = cv2.remap(raw, mx, my, cv2.INTER_CUBIC)
        land = _land_mask(proj, xmin, ymin, w, h).astype(np.float32) / 255.0
        land = cv2.GaussianBlur(land, (0, 0), 1.2)[..., None]
        # land: terracotta -> ochre -> pale gold highlights (hillshade drives brightness)
        gl = np.clip((g - 0.25) / 0.7, 0, 1)[..., None]
        dark = np.array([70, 28, 14]); midc = np.array([168, 84, 38]); hi = np.array([238, 196, 120])
        landc = np.where(gl < 0.55, dark + (midc - dark) * (gl / 0.55), midc + (hi - midc) * ((gl - 0.55) / 0.45))
        # ocean: deep navy -> teal by bathymetry shading
        go = np.clip((g - 0.15) / 0.75, 0, 1)[..., None]
        deep = np.array([6, 18, 38]); shelf = np.array([30, 92, 112])
        seac = deep + (shelf - deep) * go ** 1.6
        rgb = landc * land + seac * (1 - land)
        # fine grain
        rgb = rgb * (0.96 + 0.08 * np.random.default_rng(3).random((h, w, 1)))
        rgb = np.clip(rgb, 0, 255).astype(np.uint8)
        Image.fromarray(rgb).save(CACHE)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
    a = surf_array(surf)
    a[..., 0], a[..., 1], a[..., 2], a[..., 3] = rgb[..., 2], rgb[..., 1], rgb[..., 0], 255
    surf.mark_dirty()
    _tex["s"] = (surf, xmin, ymin)
    return _tex["s"]


def paint(ctx, proj, alpha=1.0):
    surf, xmin, ymin = build(proj)
    ctx.save()
    ctx.translate(xmin, ymin)
    ctx.scale(1 / F, 1 / F)
    ctx.set_source_surface(surf, 0, 0)
    ctx.get_source().set_filter(cairo.FILTER_GOOD)
    ctx.paint_with_alpha(alpha)
    ctx.restore()
