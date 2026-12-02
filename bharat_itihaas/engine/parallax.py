"""2.5D parallax from a single illustration: depth estimation + per-frame remap camera moves."""
import math
import os

import cairo
import cv2
import numpy as np
from PIL import Image, ImageFilter

from .core import H, W, ease, fractal_noise, prog, surf_array

_depth_pipe = None


def depth_of(img_path, cache=True):
    out = img_path[:-4] + "_depth.npy"
    if cache and os.path.exists(out):
        return np.load(out)
    global _depth_pipe
    if _depth_pipe is None:
        from transformers import pipeline
        _depth_pipe = pipeline("depth-estimation", model="depth-anything/Depth-Anything-V2-Small-hf", device="cpu")
    d = np.asarray(_depth_pipe(Image.open(img_path).convert("RGB"))["predicted_depth"].squeeze(), np.float32)
    d = (d - d.min()) / (d.max() - d.min() + 1e-6)          # 1 = near
    np.save(out, d)
    return d


class Plate:
    """An illustration prepared for parallax: upscaled BGRA image + smoothed depth at render size."""

    def __init__(self, img_path, over=1.18, tint=False):
        im = Image.open(img_path).convert("RGB")
        if tint:
            im = Image.fromarray(gradient_map(np.asarray(im)))
        self.w, self.h = int(W * over), int(H * over)
        im = im.resize((self.w, self.h), Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=2, percent=70, threshold=2))
        rgb = np.asarray(im, np.uint8)
        self.bgra = np.dstack([rgb[..., 2], rgb[..., 1], rgb[..., 0], np.full(rgb.shape[:2], 255, np.uint8)])
        d = depth_of(img_path)
        d = cv2.resize(d, (W, H), interpolation=cv2.INTER_CUBIC)
        self.depth = cv2.GaussianBlur(d, (0, 0), 6).astype(np.float32)
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        self.xx, self.yy = xx, yy

    def render(self, zoom=1.0, pan=(0.0, 0.0), dolly=0.0, sway=(0.0, 0.0)):
        """zoom: global scale; pan: px offset; dolly: extra scale for near pixels; sway: px shift scaled by depth."""
        d = self.depth
        s = zoom * (1.0 + dolly * (d - 0.35))
        cx, cy = W / 2, H / 2
        mx = (self.xx - cx) / s + self.w / 2 + pan[0] + sway[0] * (d - 0.5)
        my = (self.yy - cy) / s + self.h / 2 + pan[1] + sway[1] * (d - 0.5)
        return cv2.remap(self.bgra, mx, my, interpolation=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


UKIYO_RAMP = [(0.0, (22, 26, 52)), (0.3, (45, 62, 110)), (0.52, (150, 70, 48)), (0.72, (205, 150, 90)),
              (0.88, (232, 205, 160)), (1.0, (244, 234, 212))]


def gradient_map(rgb, ramp=UKIYO_RAMP):
    """Map luminance to an ukiyo-e palette (indigo -> vermilion -> ochre -> cream)."""
    l = (rgb[..., 0] * 0.3 + rgb[..., 1] * 0.59 + rgb[..., 2] * 0.11) / 255.0
    xs = np.array([r[0] for r in ramp])
    out = np.zeros(rgb.shape, np.float32)
    for c in range(3):
        out[..., c] = np.interp(l, xs, np.array([r[1][c] for r in ramp], np.float32))
    return out.astype(np.uint8)


_paper = None


def paper_overlay():
    """Washi-paper grain multiplier (H,W,1) float."""
    global _paper
    if _paper is None:
        n = fractal_noise(W, H, seed=31, octaves=(1, 3, 8, 40), weights=(0.3, 0.3, 0.2, 0.2))
        fib = cv2.resize(np.random.default_rng(2).random((H // 3, W // 40)).astype(np.float32), (W, H))
        y, x = np.mgrid[0:H, 0:W].astype(np.float32)
        vig = 1 - 0.45 * np.clip(np.sqrt(((x - W / 2) / (W / 2)) ** 2 * 0.8 + ((y - H / 2) / (H / 2)) ** 2) / 1.25, 0, 1) ** 2.2
        _paper = ((0.9 + 0.1 * n + 0.04 * (fib - 0.5)) * vig)[..., None].astype(np.float32)
    return _paper


def ink_wipe_mask(p, seed=4, soft=0.08):
    """0..1 mask, 1 where the NEW plate shows. Organic ink edge moving left->right."""
    n = _wipe_noise(seed)
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    field = x / W * 0.75 + n * 0.25
    edge = p * (1 + soft * 2) - soft
    return np.clip((edge - field) / soft, 0, 1)


_wn = {}


def _wipe_noise(seed):
    if seed not in _wn:
        _wn[seed] = fractal_noise(W, H, seed=seed, octaves=(2, 6, 20), weights=(0.5, 0.3, 0.2)).astype(np.float32)
    return _wn[seed]


def to_surface(bgra):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    surf_array(surf)[...] = bgra
    surf.mark_dirty()
    return surf
