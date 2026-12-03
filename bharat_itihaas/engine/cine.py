"""Cinematic Gold theme: scene base class, text blocks, timeline bar, map layer, timeline/title/compare/etc.

Every scene is a list of *layers*. A layer is any object with
    draw(ctx, t, glow)   -> world/screen drawing (glow=True is the quarter-res bloom pass)
and optionally `overlay = True` (drawn after particles, never glows, e.g. text).
"""
import math

import cairo
import numpy as np

from .core import (FPS, H, W, Proj, blur_array, clamp, ease, ease_back, ease_out, ep, fractal_noise, geom_rings,
                   hexc, load_geo, partial_polyline, path_rings, prog, surf_array, surface_from_rgba, text_width, txt,
                   vignette, wrap)

SAFFRON, RED, TEAL, CREAM, DARK = "#E8A33D", "#B23A2E", "#2E7D7A", "#F3E9D2", "#1a1410"
GOLD_HI = (1.0, 0.80, 0.45)
TEAL_HI = (0.35, 0.78, 0.74)
HEAD_FONT, BODY_FONT = "Cinzel", "Montserrat"
HEAD_SIZE, BODY_SIZE = 72, 42
FADE = 0.5


def rgb(h):
    return hexc(h)[:3]


# ================================================================== theme (shared, built once per process)
class Theme:
    _inst = None

    @classmethod
    def get(cls):
        if cls._inst is None:
            cls._inst = cls()
        return cls._inst

    def __init__(self):
        n = fractal_noise(W, H, seed=3)
        grain = fractal_noise(W, H, seed=9, octaves=(1, 2), weights=(0.5, 0.5))
        base = np.array([0x1a, 0x14, 0x10], np.float32)
        y, x = np.mgrid[0:H, 0:W].astype(np.float32)
        warm = np.exp(-(((x - 1150) / 900) ** 2 + ((y - 480) / 600) ** 2))[..., None]
        img = base * (0.82 + 0.38 * n[..., None]) + warm * np.array([38, 24, 10]) + (grain[..., None] - 0.5) * 14
        img *= vignette(W, H, 0.75)[..., None]
        self.bg = surface_from_rgba(np.dstack([np.clip(img, 0, 255).astype(np.uint8), np.full((H, W), 255, np.uint8)]))
        d = (x * 0.6 - y * 1.0 - 200) / 300
        beam = np.exp(-d * d) * np.clip(1 - y / H, 0, 1) * 0.10
        self.beam = surface_from_rgba(np.dstack([np.full((H, W), 255, np.uint8), np.full((H, W), 210, np.uint8),
                                                 np.full((H, W), 150, np.uint8), (beam * 255).astype(np.uint8)]))
        # left-side darkening panel for text legibility
        g = np.clip(1 - x / 980, 0, 1) ** 1.3 * 0.78
        self.leftpanel = surface_from_rgba(np.dstack([np.full((H, W), 18, np.uint8), np.full((H, W), 13, np.uint8),
                                                      np.full((H, W), 10, np.uint8), (g * 255).astype(np.uint8)]))
        self.parts = np.random.default_rng(7).random((110, 6))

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


# ================================================================== timeline bar
Y0, Y1 = -3000, 2024
BAR_Y = 1040


def year_x(y):
    return 160 + (clamp(y, Y0, Y1) - Y0) / (Y1 - Y0) * 1600


def fmt_year(y):
    y = int(round(y))
    if y < 0:
        return f"~{-y} BCE" if y < Y0 else f"{-y} BCE"
    return f"{y} CE" if y < 1000 else f"{y}"


def timeline_bar(ctx, year, prev_year, t, label=None):
    col = (0.95, 0.91, 0.82)
    a = 0.75
    ctx.set_source_rgba(*col, a * 0.35)
    ctx.set_line_width(2)
    ctx.move_to(160, BAR_Y); ctx.line_to(1760, BAR_Y); ctx.stroke()
    for yr, lab in [(-3000, "3000 BCE"), (-1500, "1500 BCE"), (0, "0"), (1000, "1000 CE"), (2024, "2024")]:
        x = year_x(yr)
        ctx.set_source_rgba(*col, a * 0.6)
        ctx.rectangle(x - 1, BAR_Y - 6, 2, 12); ctx.fill()
        txt(lab, BODY_FONT, 19, "#F3E9D2", 500).draw(ctx, x, BAR_Y + 9, a * 0.7, anchor="c")
    p = ep(t, 0.2, 1.6)
    yv = prev_year + (year - prev_year) * p
    mx = year_x(yv)
    ctx.set_source_rgba(*rgb(SAFFRON), 1)
    ctx.set_line_width(4)
    ctx.move_to(160, BAR_Y); ctx.line_to(mx, BAR_Y); ctx.stroke()
    ctx.arc(mx, BAR_Y, 8, 0, 2 * math.pi); ctx.fill()
    lab = label if (label and p >= 1) else fmt_year(yv)
    txt(lab, BODY_FONT, 22, SAFFRON, 700).draw(ctx, clamp(mx, 120, 1800), BAR_Y - 40, 1, anchor="c")


# ================================================================== scene
class Scene:
    def __init__(self, dur, year, layers, prev_year=None, year_label=None, beam=True, speed=1.0, pivot=1.0,
                 plate=None, plate_mode="full", plate_dark=0.35, seed=0, tilt=0.0, caption=None, end_black=False,
                 start_black=False):
        self.tilt, self.caption, self.end_black, self.start_black = tilt, caption, end_black, start_black
        self.speed, self.pivot = speed, pivot  # animation clock runs at `speed` after `pivot` seconds
        self.plate_path, self.plate_mode, self.plate_dark, self.seed = plate, plate_mode, plate_dark, seed
        self._plate = None
        self.dur = dur
        self.year = year
        self.prev_year = year if prev_year is None else prev_year
        self.year_label = year_label
        self.layers = layers
        self.beam = beam

    def plate_alpha(self, t):
        if self.plate_mode == "intro":
            sw = min(8.0, self.dur * 0.38)
            return 1 - ep(t, sw, sw + 1.2)
        return 1.0

    def draw_plate(self, ctx, t):
        if not self.plate_path:
            return
        a = self.plate_alpha(t)
        if a <= 0.002:
            return
        if self._plate is None:
            from .parallax import Plate
            self._plate = Plate(self.plate_path, over=1.2)
        u = ease(prog(t, 0, self.dur))
        sgn = 1 if self.seed % 2 == 0 else -1
        z = 1.02 + 0.12 * u if self.seed % 3 != 1 else 1.14 - 0.10 * u
        bgra = self._plate.render(zoom=z, pan=(sgn * (-40 + 80 * u), 10 - 20 * u), dolly=0.10 + 0.06 * u,
                                  sway=(sgn * 70 * (u - 0.5), 0))
        from .parallax import to_surface
        bgra[..., 3] = 255
        ps = to_surface(bgra)
        ctx.save()
        ctx.set_source_surface(ps, 0, 0)
        ctx.paint_with_alpha(a)
        # readability: darken overall + stronger on the left where text sits
        g = cairo.LinearGradient(0, 0, W, 0)
        d = self.plate_dark
        g.add_color_stop_rgba(0, 0.03, 0.02, 0.02, min(0.9, d + 0.42) * a)
        g.add_color_stop_rgba(0.55, 0.03, 0.02, 0.02, d * a)
        g.add_color_stop_rgba(1, 0.03, 0.02, 0.02, max(0.0, d - 0.15) * a)
        ctx.set_source(g); ctx.paint()
        gb = cairo.LinearGradient(0, H * 0.75, 0, H)
        gb.add_color_stop_rgba(0, 0, 0, 0, 0); gb.add_color_stop_rgba(1, 0, 0, 0, 0.55 * a)
        ctx.set_source(gb); ctx.paint()
        ctx.restore()

    def warp(self, t):
        return t if t <= self.pivot else self.pivot + (t - self.pivot) * self.speed

    def _glow(self, ctx, layers, t):
        gs = cairo.ImageSurface(cairo.FORMAT_ARGB32, W // 4, H // 4)
        g = cairo.Context(gs)
        g.scale(0.25, 0.25)
        for l in layers:
            l.draw(g, t, True)
        a = surf_array(gs)
        a[...] = np.clip(blur_array(a, 5) * 1.25, 0, 255).astype(np.uint8)
        gs.mark_dirty()
        ctx.save(); ctx.scale(4, 4)
        ctx.set_source_surface(gs, 0, 0); ctx.get_source().set_filter(cairo.FILTER_BILINEAR)
        ctx.set_operator(cairo.OPERATOR_ADD); ctx.paint(); ctx.restore()

    def _map_tilted(self, ctx, maps, t, t_real):
        """Render map layers on their own surface, then tilt them in perspective (3D table-top look)."""
        import cv2
        ms = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        m = cairo.Context(ms)
        m.set_source_rgb(0.024, 0.07, 0.15); m.paint()
        for l in maps:
            l.draw(m, t, False)
        self._glow(m, maps, t)
        ms.flush()
        a = surf_array(ms).copy()
        tilt = self.tilt * (0.75 + 0.25 * ease(prog(t_real, 0, self.dur)))
        src = np.float32([[0, 0], [W, 0], [W, H], [0, H]])
        dx, dy = W * 0.15 * tilt, H * 0.07 * tilt
        dst = np.float32([[-dx * 0.3, 0], [W + dx * 0.3, 0], [W + dx * 1.7, H + dy], [-dx * 1.7, H + dy]])
        M = cv2.getPerspectiveTransform(src, dst)
        a = cv2.warpPerspective(a, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        haze = np.clip(1 - np.arange(H, dtype=np.float32) / (H * 0.5), 0, 1)[:, None, None] * 0.6 * tilt
        a[..., :3] = (a[..., :3] * (1 - haze) + np.array([70, 45, 32], np.float32) * haze).astype(np.uint8)
        a[..., 3] = 255
        ms2 = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        surf_array(ms2)[...] = a
        ms2.mark_dirty()
        ctx.set_source_surface(ms2, 0, 0); ctx.paint()

    def frame(self, t_real):
        from . import docu
        th = Theme.get()
        t = self.warp(t_real)
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        ctx = cairo.Context(surf)
        ctx.set_source_surface(th.bg); ctx.paint()
        if self.beam:
            ctx.set_source_surface(th.beam); ctx.paint_with_alpha(0.7 + 0.3 * math.sin(t * 0.5))
        main = [l for l in self.layers if not getattr(l, "overlay", False)]
        over = [l for l in self.layers if getattr(l, "overlay", False)]
        maps = [l for l in main if isinstance(l, MapLayer)] if self.tilt > 0 else []
        if maps:
            self._map_tilted(ctx, maps, t, t_real)
            main = [l for l in main if l not in maps]
        self.draw_plate(ctx, t_real)
        for l in main:
            l.draw(ctx, t, False)
        if main:
            self._glow(ctx, main, t)
        th.particles(ctx, t)
        if self.caption:
            t0 = 0.5 if not maps else 0.9
            docu.draw_caption(ctx, self.caption, 1330, 118, t_real, t0, size=88, t_out=min(7.0, self.dur - 1.5))
        for l in over:
            l.draw(ctx, t, False)
        # cinematic finish: grade + grain + light-leak / zoom-blur at the cuts
        surf.flush()
        a = surf_array(surf)
        g = docu.grade(a, warm=0.04, vig=0.32)
        TR = 0.42
        if t_real < TR and not self.start_black:
            u = 0.5 + 0.5 * t_real / TR
            g = docu.light_leak(docu.zoom_blur(g, 1 - abs(u - 0.5) * 2), u)
        elif t_real > self.dur - TR and not self.end_black:
            u = 0.5 * (t_real - (self.dur - TR)) / TR
            g = docu.light_leak(docu.zoom_blur(g, 1 - abs(u - 0.5) * 2), u)
        g = docu.film_grain(g, t_real, 5.0)
        a[...] = g
        surf.mark_dirty()
        ctx = cairo.Context(surf)
        timeline_bar(ctx, self.year, self.prev_year, t, self.year_label)
        fa = 0.0
        if self.start_black:
            fa = max(fa, 1 - prog(t_real, 0, 0.8))
        if self.end_black:
            fa = max(fa, prog(t_real, self.dur - 1.2, self.dur))
        if fa > 0.002:
            ctx.set_source_rgba(0, 0, 0, fa); ctx.paint()
        return surf


# ================================================================== layers
class LeftShade:
    overlay = True

    def __init__(self, t0=0.0):
        self.t0 = t0

    def draw(self, ctx, t, glow):
        a = ep(t, self.t0, self.t0 + 1.0)
        if a > 0:
            ctx.set_source_surface(Theme.get().leftpanel); ctx.paint_with_alpha(a)


class Note:
    overlay = True

    def __init__(self, s="Map approximate hai", x=1840, y=34, t0=1.0):
        self.s, self.x, self.y, self.t0 = s, x, y, t0

    def draw(self, ctx, t, glow):
        txt(self.s, BODY_FONT, 22, CREAM, 400).draw(ctx, self.x, self.y, ep(t, self.t0, self.t0 + 1) * 0.6, anchor="r")


def head_wrap(heading, size, width):
    """Wrap a heading, preferring to break before a '(' date part."""
    lines = wrap(heading, HEAD_FONT, size, 700, width)
    if len(lines) > 1 and " (" in heading:
        a, b = heading.split(" (", 1)
        b = "(" + b
        la, lb = wrap(a, HEAD_FONT, size, 700, width), wrap(b, HEAD_FONT, size, 700, width)
        if len(la) + len(lb) <= len(lines):
            return la + lb
    return lines


class TextBlock:
    """Heading + items appearing one by one (fade-up), paged so at most `max_lines` lines show at once.

    items: list of strings. If `heading` is given it stays on every page.
    times: appearance time per item (auto if None).
    """
    overlay = True

    def __init__(self, items, heading=None, x=110, y=None, width=760, dur=30, times=None, max_lines=4,
                 head_size=HEAD_SIZE, body_size=BODY_SIZE, start=0.8, align="l", bullets=True, center_y=520):
        self.x, self.width, self.align, self.bullets = x, width, align, bullets
        self.head_size, self.body_size = head_size, body_size
        bw = width - (40 if bullets else 0)
        self.items = [wrap(s, BODY_FONT, body_size, 400, bw) for s in items]
        # heading: try 72px, step down (never below 60) until every item fits on a page
        for hs in (head_size, 66, 60):
            self.head = head_wrap(heading, hs, width) if heading else []
            cap = max_lines - len(self.head)
            if cap >= 1 and all(len(it) <= cap for it in self.items):
                break
        self.head_size = head_size = hs
        assert cap >= 1, f"heading too long: {heading}"
        # pages; an item too tall to share the screen with the heading gets its own page without heading
        pages, heads, cur, n = [], [], [], 0
        for i, it in enumerate(self.items):
            assert len(it) <= max_lines, f"item too long: {items[i]}"
            if len(it) > cap:
                if cur:
                    pages.append(cur); heads.append(True); cur, n = [], 0
                pages.append([i]); heads.append(False)
                continue
            if n + len(it) > cap and cur:
                pages.append(cur); heads.append(True); cur, n = [], 0
            cur.append(i); n += len(it)
        if cur:
            pages.append(cur); heads.append(True)
        self.pages, self.page_head = pages, heads
        k = len(items)
        if times is None:
            span = (dur - start - 3.0) if len(pages) > 1 else min(dur * 0.55, 3.2 * k)
            gap = span / max(k, 1)
            times = [start + 0.9 + i * gap for i in range(k)]
        self.times = times
        self.head_t = start
        self.dur = dur
        self.page_start = [times[p[0]] for p in pages]
        self.page_end = [self.page_start[j + 1] - 0.5 for j in range(len(pages) - 1)] + [dur + 1]
        # vertical layout per page
        lh_h, lh_b = int(head_size * 1.25), int(body_size * 1.45)
        self.lh_h, self.lh_b = lh_h, lh_b
        self.ys = []
        for p, hd in zip(pages, heads):
            hh = self.head if hd else []
            hgt = len(hh) * lh_h + (24 if hh else 0) + sum(len(self.items[i]) * lh_b + 14 for i in p)
            self.ys.append(y if y is not None else int(center_y - hgt / 2))

    def _x(self, w, indent=0):
        if self.align == "c":
            return self.x + self.width / 2 - w / 2
        return self.x + indent

    def draw(self, ctx, t, glow):
        for pi, p in enumerate(self.pages):
            pa = (1 - ep(t, self.page_end[pi], self.page_end[pi] + 0.45))
            if t < self.page_start[pi] - 0.01 and pi > 0:
                continue
            if pa <= 0:
                continue
            y = self.ys[pi]
            # heading (only fades with the whole block on page 0, otherwise stays)
            if self.head and self.page_head[pi]:
                ha = ep(t, self.head_t, self.head_t + 1.0)
                if pi > 0 and self.page_head[pi - 1]:
                    ha = 1.0 if t >= self.page_start[pi] - 0.5 else 0
                elif pi > 0:
                    ha = ep(t, self.page_start[pi] - 0.4, self.page_start[pi] + 0.6)
                if len(self.pages) > 1 and pi < len(self.pages) - 1:
                    nxt = self.page_head[pi + 1]
                    ha = ha if (t < self.page_end[pi] or not nxt) else 0  # next page redraws heading
                    if not nxt:
                        ha *= pa
                for li, line in enumerate(self.head):
                    s = txt(line, HEAD_FONT, self.head_size, SAFFRON, 700)
                    s.draw(ctx, self._x(s.w), y + 24 * (1 - ep(t, self.head_t, self.head_t + 1.0)), ha)
                    y += self.lh_h
                y += 24
            for i in p:
                t0 = self.times[i]
                a = ep(t, t0, t0 + 0.9) * pa
                dy = 26 * (1 - ep(t, t0, t0 + 0.9))
                if self.bullets and a > 0:
                    ctx.set_source_rgba(*rgb(SAFFRON), a)
                    cx, cy, r = self.x + 12, y + self.body_size * 0.72 + dy, 7
                    ctx.move_to(cx, cy - r); ctx.line_to(cx + r, cy); ctx.line_to(cx, cy + r); ctx.line_to(cx - r, cy)
                    ctx.close_path(); ctx.fill()
                for line in self.items[i]:
                    s = txt(line, BODY_FONT, self.body_size, CREAM, 400)
                    s.draw(ctx, self._x(s.w, 40 if self.bullets else 0), y + dy, a)
                    y += self.lh_b
                y += 14


# ---------------------------------------------------------------- strokes
def strokes_len(strokes):
    return sum(sum(math.dist(s[i], s[i + 1]) for i in range(len(s) - 1)) for s in strokes)


def draw_strokes(ctx, strokes, p):
    """Draw a list of polylines progressively (p in 0..1 over their total length)."""
    if p <= 0:
        return
    total = strokes_len(strokes)
    budget = total * clamp(p)
    for s in strokes:
        L = sum(math.dist(s[i], s[i + 1]) for i in range(len(s) - 1))
        if L <= 0:
            continue
        if budget >= L:
            ctx.move_to(*s[0])
            for q in s[1:]:
                ctx.line_to(*q)
            budget -= L
        else:
            partial_polyline(ctx, s, budget / L)
            break


def circle_pts(cx, cy, r, a0=0, a1=2 * math.pi, n=64, ry=None):
    ry = r if ry is None else ry
    return [(cx + r * math.cos(a0 + (a1 - a0) * i / n), cy + ry * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]


def rect_pts(x, y, w, h):
    return [(x, y), (x + w, y), (x + w, y + h), (x, y + h), (x, y)]


def xform(strokes, cx, cy, s):
    return [[(cx + x * s, cy + y * s) for x, y in st] for st in strokes]


class Icon:
    """Stroke icon drawn progressively between t0 and t1, optional fill polygons fading in after."""

    def __init__(self, strokes, t0, t1, color=GOLD_HI, width=3.0, fills=(), fill_color=None, fill_alpha=0.35,
                 fill_t=None, alpha=1.0, t_out=None):
        self.strokes, self.t0, self.t1 = strokes, t0, t1
        self.color, self.width = color, width
        self.fills, self.fill_color, self.fill_alpha = fills, fill_color or color, fill_alpha
        self.fill_t = fill_t if fill_t is not None else t1 - 0.3
        self.alpha, self.t_out = alpha, t_out

    def draw(self, ctx, t, glow):
        out = 1 - ep(t, self.t_out, self.t_out + 0.8) if self.t_out else 1
        if out <= 0:
            return
        fa = ep(t, self.fill_t, self.fill_t + 1.0) * out
        if fa > 0 and not glow:
            for poly in self.fills:
                ctx.move_to(*poly[0])
                for q in poly[1:]:
                    ctx.line_to(*q)
                ctx.close_path()
            ctx.set_source_rgba(*self.fill_color, self.fill_alpha * fa)
            ctx.fill()
        p = ease(prog(t, self.t0, self.t1))
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.set_source_rgba(*self.color, self.alpha * out * (0.8 if glow else 1))
        ctx.set_line_width(self.width * (1.8 if glow else 1))
        draw_strokes(ctx, self.strokes, p)
        ctx.stroke()


class Fn:
    """Wrap a plain function f(ctx, t, glow) as a layer."""

    def __init__(self, f, overlay=False):
        self.f, self.overlay = f, overlay

    def draw(self, ctx, t, glow):
        self.f(ctx, t, glow)


# ================================================================== title
class Ornament:
    def __init__(self, y, t0, half=470, center=960):
        self.y, self.t0, self.half, self.cx = y, t0, half, center

    def draw(self, ctx, t, glow, alpha=1.0):
        q = ep(t, self.t0, self.t0 + 2.0)
        if q <= 0:
            return
        L = self.half * q
        ctx.set_source_rgba(*rgb(SAFFRON), alpha)
        ctx.set_line_width(4 if glow else 2)
        ctx.move_to(self.cx - L, self.y); ctx.line_to(self.cx - 22, self.y)
        ctx.move_to(self.cx + 22, self.y); ctx.line_to(self.cx + L, self.y)
        ctx.stroke()
        d = 14 * ease_back(prog(t, self.t0, self.t0 + 0.8))
        ctx.move_to(self.cx, self.y - d); ctx.line_to(self.cx + d, self.y)
        ctx.line_to(self.cx, self.y + d); ctx.line_to(self.cx - d, self.y)
        ctx.close_path(); ctx.fill()
        for sx in (-1, 1):
            ctx.arc(self.cx + sx * (L + 8), self.y, 4 * q, 0, 2 * math.pi); ctx.fill()


class Border:
    """Ornamental gold frame that draws itself in."""

    def __init__(self, t0=0.2, t1=3.0, inset=46):
        self.t0, self.t1, self.inset = t0, t1, inset

    def draw(self, ctx, t, glow):
        p = ep(t, self.t0, self.t1)
        if p <= 0:
            return
        ctx.set_source_rgba(*rgb(SAFFRON), 0.85)
        for ins, lw in [(self.inset, 2.2), (self.inset + 12, 1.0)]:
            ctx.set_line_width(lw * (2 if glow else 1))
            # draw from top-centre both ways
            x0, y0, x1, y1 = ins, ins, W - ins, H - ins - 60
            right = [(W / 2, y0), (x1, y0), (x1, y1), (W / 2, y1)]
            left = [(W / 2, y0), (x0, y0), (x0, y1), (W / 2, y1)]
            partial_polyline(ctx, right, p); partial_polyline(ctx, left, p)
            ctx.stroke()
        q = ease_back(prog(t, self.t1 - 0.6, self.t1 + 0.4))
        if q > 0:
            for cx, cy in [(self.inset, self.inset), (W - self.inset, self.inset),
                           (W - self.inset, H - self.inset - 60), (self.inset, H - self.inset - 60)]:
                ctx.save(); ctx.translate(cx, cy); ctx.scale(q, q)
                for k in range(4):
                    ctx.save(); ctx.rotate(k * math.pi / 2)
                    ctx.move_to(0, 0); ctx.curve_to(10, -6, 22, -4, 28, 0); ctx.curve_to(22, 4, 10, 6, 0, 0)
                    ctx.fill(); ctx.restore()
                ctx.arc(0, 0, 5, 0, 2 * math.pi); ctx.fill()
                ctx.restore()


class Title:
    """Big title (tracking-in + scale), subtitle slides up, ornamental line draws."""

    def __init__(self, title, subtitle=None, label=None, y=380, size=96, dur=25, sub_size=42, title2=None):
        self.title, self.subtitle, self.label, self.y, self.size = title, subtitle, label, y, size
        self.dur, self.sub_size, self.title2 = dur, sub_size, title2
        self.orn = Ornament(y + size * 1.6, 1.0)
        self.sub_lines = wrap(subtitle, BODY_FONT, sub_size, 400, 1500) if subtitle else []

    def draw(self, ctx, t, glow):
        if self.label and not glow:
            a = ep(t, 0.4, 1.6)
            txt(self.label, BODY_FONT, 30, SAFFRON, 600, tracking=14).draw(ctx, 960, self.y - 55 - 20 * (1 - a), a,
                                                                          anchor="c")
        p = ep(t, 0.5, 2.6)
        trk = 46 - 32 * p
        s = self.title
        chars = [txt(ch, HEAD_FONT, self.size, CREAM if not glow else SAFFRON, 700) for ch in s]
        total = sum(c.w for c in chars) + trk * (len(s) - 1)
        x = 960 - total / 2
        sc = 1.12 - 0.12 * p
        for i, c in enumerate(chars):
            ca = clamp(p * 1.6 - i * 0.035)
            c.draw(ctx, 960 + (x - 960) * sc, self.y, ca * (0.9 if glow else 1), scale=sc)
            x += c.w + trk
        self.orn.draw(ctx, t, glow)
        if not glow:
            y = self.y + self.size * 1.6 + 40
            for i, line in enumerate(self.sub_lines):
                sa = ep(t, 1.6 + 0.3 * i, 2.8 + 0.3 * i)
                txt(line, BODY_FONT, self.sub_size, CREAM, 400).draw(ctx, 960, y + 30 * (1 - sa), sa * 0.92, anchor="c")
                y += int(self.sub_size * 1.4)


# ================================================================== map
_geo = {}


def geo():
    if not _geo:
        land, rivers = load_geo()
        proj = Proj(cx=1300)
        _geo.update(land=land, rivers=rivers, proj=proj, rings=geom_rings(land),
                    rings_px=[[proj(*p) for p in r] for r in geom_rings(land)])
    return _geo


def blob_path(ctx, cx, cy, R, seed=0.0):
    n = 90
    for i in range(n + 1):
        a = 2 * math.pi * i / n
        r = R * (1 + 0.09 * math.sin(3 * a + seed) + 0.05 * math.sin(7 * a + 1.3 + seed) + 0.025 * math.sin(13 * a + 2.1))
        x, y = cx + r * math.cos(a), cy + r * math.sin(a)
        (ctx.move_to if i == 0 else ctx.line_to)(x, y)
    ctx.close_path()


def region(poly_lonlat, smooth=0.8):
    from shapely.geometry import Polygon
    g = Polygon(poly_lonlat).buffer(0)
    if smooth:
        g = g.buffer(smooth, quad_segs=16).buffer(-2 * smooth, quad_segs=16).buffer(smooth, quad_segs=16)
    return g.intersection(geo()["land"])


class MapLayer:
    """Land + rivers + cities + growing regions + arrows, with eased camera keyframes.

    cam: list of (time, zoom, lon, lat) keyframes.
    cities: dicts(name, lon, lat, t, label_dx, label_dy, big, color, pulse, size)
    regions: dicts(geom, origin(lon,lat), t0, t1, color, alpha, label, label_at(lon,lat), edge, glow_mult)
    arrows: dicts(pts[(lon,lat)], t0, t1, color, dashed, head)
    rivers: list of names to draw, highlight: names drawn brighter (t0,t1 for draw-in)
    """

    def __init__(self, cam, cities=(), regions=(), arrows=(), rivers=("Indus", "Ganges", "Yamuna", "Sutlej", "Chenab",
                 "Brahmaputra", "Narmada", "Godävari", "Krishna"), river_t=(0.6, 2.6), highlight=(), land_t=(0.0, 1.8),
                 extra=None):
        self.cam = cam
        self.cities, self.regions, self.arrows = cities, regions, arrows
        G = geo()
        self.proj = G["proj"]
        self.river_px = []
        for n in rivers:
            for line in G["rivers"].get(n, []):
                self.river_px.append((n in highlight, [self.proj(*p) for p in line]))
        self.river_t, self.land_t = river_t, land_t
        self.highlight = highlight
        for r in self.regions:
            r["rings"] = geom_rings(r["geom"])
        self.extra = extra

    def camera(self, t):
        ks = self.cam
        if t <= ks[0][0]:
            k = ks[0]
            return k[1], k[2], k[3]
        for a, b in zip(ks, ks[1:]):
            if t <= b[0]:
                p = ease(prog(t, a[0], b[0]))
                return tuple(a[i] + (b[i] - a[i]) * p for i in (1, 2, 3))
        k = ks[-1]
        return k[1], k[2], k[3]

    def apply(self, ctx, t):
        z, lon, lat = self.camera(t)
        fx, fy = self.proj(lon, lat)
        ctx.translate(1300, 520)
        ctx.scale(z, z)
        ctx.translate(-fx, -fy)
        return z

    def draw(self, ctx, t, glow):
        G = geo()
        ctx.save()
        z = self.apply(ctx, t)
        lw = 1 / z ** 0.6
        cf = ease(prog(t, *self.land_t))
        if not glow:
            from . import terrain
            terrain.paint(ctx, self.proj, cf)
        ctx.set_source_rgba(*rgb(SAFFRON), 0.5 if glow else 0.55)
        ctx.set_line_width((2.5 if glow else 1.4) * lw)
        for r in G["rings_px"]:
            partial_polyline(ctx, r, cf)
        ctx.stroke()
        # rivers
        rf = ease(prog(t, *self.river_t))
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        for hi in (False, True):
            ctx.set_source_rgba(*TEAL_HI, (1.0 if hi else 0.55) * (0.9 if glow else 1))
            ctx.set_line_width(((5.5 if hi else 2.2) if glow else (3.6 if hi else 1.8)) * lw)
            for h, pts in self.river_px:
                if h == hi:
                    partial_polyline(ctx, pts, rf)
            ctx.stroke()
        # regions
        for r in self.regions:
            R = 1400 * ease(prog(t, r["t0"], r["t1"])) / z ** 0.2
            out = 1 - ep(t, r.get("t_out", 1e9), r.get("t_out", 1e9) + 1.0)
            if R <= 1 or out <= 0:
                continue
            ox, oy = self.proj(*r["origin"])
            col = r.get("color", GOLD_HI)
            ctx.save()
            path_rings(ctx, r["rings"], self.proj)
            ctx.clip()
            if not glow:
                blob_path(ctx, ox, oy, R)
                ctx.set_source_rgba(*col, r.get("alpha", 0.30) * out)
                ctx.fill()
            fr = 1 - prog(t, r["t1"] - 0.6, r["t1"] + 0.2)
            if fr > 0:
                blob_path(ctx, ox, oy, R)
                ctx.set_source_rgba(*col, 0.9 * fr * out)
                ctx.set_line_width((7 if glow else 3) * lw)
                ctx.stroke()
            ctx.restore()
            ea = ep(t, r["t1"] - 0.8, r["t1"] + 0.4) * out
            if ea > 0:
                path_rings(ctx, r["rings"], self.proj)
                ctx.set_source_rgba(*col, ea * (0.7 if glow else 0.9) * r.get("edge", 1.0))
                ctx.set_line_width((5 if glow else 2.2) * lw)
                ctx.stroke()
        # arrows
        for ar in self.arrows:
            p = ease(prog(t, ar["t0"], ar["t1"]))
            if p <= 0:
                continue
            out = 1 - ep(t, ar.get("t_out", 1e9), ar.get("t_out", 1e9) + 0.8)
            pts = [self.proj(*q) for q in ar["pts"]]
            pts = smooth_poly(pts)
            col = ar.get("color", (0.95, 0.35, 0.28))
            ctx.set_source_rgba(*col, out)
            ctx.set_line_width((9 if glow else 5) * lw)
            if ar.get("dashed"):
                ctx.set_dash([14 * lw, 10 * lw])
            partial_polyline(ctx, pts, p)
            ctx.stroke()
            ctx.set_dash([])
            if ar.get("head", True):
                tip = point_at(pts, p)
                back = point_at(pts, max(0, p - 0.02))
                ang = math.atan2(tip[1] - back[1], tip[0] - back[0])
                s = 22 * lw
                ctx.move_to(tip[0] + math.cos(ang) * s * 0.6, tip[1] + math.sin(ang) * s * 0.6)
                ctx.line_to(tip[0] + math.cos(ang + 2.5) * s, tip[1] + math.sin(ang + 2.5) * s)
                ctx.line_to(tip[0] + math.cos(ang - 2.5) * s, tip[1] + math.sin(ang - 2.5) * s)
                ctx.close_path(); ctx.fill()
        if self.extra:
            self.extra(ctx, t, glow, self, lw)
        # cities
        for c in self.cities:
            d = ease_back(prog(t, c["t"], c["t"] + 0.6))
            out = 1 - ep(t, c.get("t_out", 1e9), c.get("t_out", 1e9) + 0.8)
            d *= out
            if d <= 0:
                continue
            x, y = self.proj(c["lon"], c["lat"])
            big = c.get("big", False)
            col = c.get("color", (1, 0.86, 0.55))
            rr = (c.get("size", 9 if big else 6)) * lw
            if c.get("pulse", True):
                for k in range(2):
                    ph = ((t - c["t"]) * 0.7 + k * 0.5) % 1
                    ctx.arc(x, y, rr + (45 if big else 28) * lw * ph, 0, 2 * math.pi)
                    ctx.set_source_rgba(*col, 0.7 * (1 - ph) * d)
                    ctx.set_line_width(2 * lw)
                    ctx.stroke()
            ctx.arc(x, y, rr * d, 0, 2 * math.pi)
            ctx.set_source_rgba(*col, 1 * out)
            ctx.fill()
            if not glow and c.get("name"):
                fs = c.get("font", 30 if big else 24)
                s = txt(c["name"], BODY_FONT, fs, CREAM, 600 if big else 500)
                ctx.save()
                ctx.translate(x, y)
                ctx.scale(lw, lw)
                anc = c.get("anchor", "l")
                s.draw(ctx, c.get("dx", 16), c.get("dy", -fs * 0.62), min(1, d), anchor=anc)
                ctx.restore()
        # region labels
        if not glow:
            for r in self.regions:
                if r.get("label"):
                    la = ep(t, r["t1"] - 0.5, r["t1"] + 0.5) * (1 - ep(t, r.get("t_out", 1e9), r.get("t_out", 1e9) + 1))
                    x, y = self.proj(*r["label_at"])
                    s = txt(r["label"], HEAD_FONT, r.get("label_size", 30), r.get("label_color", CREAM), 700)
                    ctx.save(); ctx.translate(x, y); ctx.scale(lw, lw)
                    s.draw(ctx, 0, -s.h / 2, la, anchor="c")
                    ctx.restore()
        ctx.restore()


def smooth_poly(pts, n=8):
    """Catmull-Rom smoothing for arrow paths."""
    if len(pts) < 3:
        return pts
    out = []
    P = [pts[0]] + pts + [pts[-1]]
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for k in range(n):
            u = k / n
            out.append(tuple(0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * u + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * u * u
                                    + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * u ** 3) for j in (0, 1)))
    out.append(pts[-1])
    return out


def point_at(pts, f):
    seg = [math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
    target = sum(seg) * clamp(f)
    acc = 0
    for i, L in enumerate(seg):
        if acc + L >= target and L > 0:
            u = (target - acc) / L
            return (pts[i][0] + (pts[i + 1][0] - pts[i][0]) * u, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * u)
        acc += L
    return pts[-1]


# ================================================================== timeline scene layer
class Timeline:
    """Horizontal line draws L->R; event dots pop with year + label, alternating above/below."""

    def __init__(self, events, t0=0.8, t1=None, y=500, x0=170, x1=1750, y_range=None, dur=35, footer=None,
                 footer_t=None, finale=None, times=None, even=False, header=None):
        self.events = events
        self.times = times
        self.header = header
        ys = [e[0] for e in events]
        lo, hi = y_range or (min(ys), max(ys))
        pad = (hi - lo) * 0.06 or 1
        self.lo, self.hi = lo - pad, hi + pad
        self.t0 = t0
        self.t1 = t1 or min(dur * 0.7, t0 + 4 + 2.6 * len(events))
        self.y, self.x0, self.x1 = y, x0, x1
        self.dur, self.footer = dur, footer
        self.footer_t = footer_t or (self.t1 + 1.0)
        self.finale = finale
        # x positions (even=True spaces events evenly, for clustered dates)
        if even:
            n = len(events)
            xs = [x0 + (x1 - x0) * (0.08 + 0.84 * i / max(1, n - 1)) for i in range(n)]
        else:
            xs = [x0 + (e[0] - self.lo) / (self.hi - self.lo) * (x1 - x0) for e in events]
        self.xs = xs

    def ex_t(self, i):
        f = (self.xs[i] - self.x0) / (self.x1 - self.x0)
        return self.t0 + (self.t1 - self.t0) * f

    def progress(self, t):
        if not self.times:
            return ease(prog(t, self.t0, self.t1))
        fr = [(x - self.x0) / (self.x1 - self.x0) for x in self.xs]
        ks = [(self.t0, 0.0)] + list(zip(self.times, fr)) + [(max(self.t1, self.times[-1] + 1.5), 1.0)]
        if t <= ks[0][0]:
            return 0.0
        for (ta, fa), (tb, fb) in zip(ks, ks[1:]):
            if t <= tb:
                return fa + (fb - fa) * ease(prog(t, ta, tb))
        return 1.0

    def draw(self, ctx, t, glow):
        p = self.progress(t)
        ctx.set_source_rgba(*rgb(SAFFRON), 0.9)
        ctx.set_line_width(5 if glow else 3)
        ctx.move_to(self.x0, self.y); ctx.line_to(self.x0 + (self.x1 - self.x0) * p, self.y); ctx.stroke()
        for i, ev in enumerate(self.events):
            te = self.t0 + (self.t1 - self.t0) * ((self.xs[i] - self.x0) / (self.x1 - self.x0))
            # visible when the line reaches it (line is eased; invert approx by checking p)
            reached = p * (self.x1 - self.x0) + self.x0 >= self.xs[i] - 1
            if not reached:
                continue
            tr = self._reach_time(i, t)
            d = ease_back(prog(t, tr, tr + 0.6))
            x = self.xs[i]
            up = (i % 2 == 0)
            fin = self.finale and i == len(self.events) - 1
            col = GOLD_HI
            ctx.set_source_rgba(*col, 1)
            ctx.arc(x, self.y, 11 * d, 0, 2 * math.pi); ctx.fill()
            ph = ((t - tr) * 0.6) % 1
            ctx.arc(x, self.y, 11 + 30 * ph, 0, 2 * math.pi)
            ctx.set_source_rgba(*col, 0.5 * (1 - ph) * min(1, d)); ctx.set_line_width(2); ctx.stroke()
            stem = 70
            sy = self.y - stem * d if up else self.y + stem * d
            ctx.set_source_rgba(*rgb(SAFFRON), 0.6 * min(1, d)); ctx.set_line_width(1.5)
            ctx.move_to(x, self.y + (-14 if up else 14)); ctx.line_to(x, sy); ctx.stroke()
            if fin:
                self.finale(ctx, t, glow, x, self.y, tr)
            if glow:
                continue
            a = ep(t, tr + 0.1, tr + 0.8)
            yr = txt(ev[1], BODY_FONT, 34, SAFFRON, 700)
            lines = ev[2] if isinstance(ev[2], (list, tuple)) else [ev[2]]
            lab = [txt(l, BODY_FONT, 28, CREAM, 400) for l in lines]
            xc = clamp(x, 90 + max([yr.w] + [l.w for l in lab]) / 2, W - 90 - max([yr.w] + [l.w for l in lab]) / 2)
            if up:
                yy = sy - 12 - 38 * len(lab) - yr.h
                yr.draw(ctx, xc, yy, a, anchor="c")
                yy += yr.h + 2
                for l in lab:
                    l.draw(ctx, xc, yy, a * 0.9, anchor="c"); yy += 38
            else:
                yy = sy + 12
                yr.draw(ctx, xc, yy, a, anchor="c")
                yy += yr.h + 2
                for l in lab:
                    l.draw(ctx, xc, yy, a * 0.9, anchor="c"); yy += 38
        if self.header and not glow:
            ha = ep(t, 0.4, 1.4)
            txt(self.header, HEAD_FONT, 64, SAFFRON, 700).draw(ctx, 960, 150 + 20 * (1 - ha), ha, anchor="c")
        if self.footer and not glow:
            fa = ep(t, self.footer_t, self.footer_t + 1.2)
            lines = self.footer if isinstance(self.footer, (list, tuple)) else [self.footer]
            yy = 860
            for i, l in enumerate(lines):
                s = txt(l, HEAD_FONT if i == len(lines) - 1 else BODY_FONT, 46 if i == len(lines) - 1 else 38,
                        SAFFRON if i == len(lines) - 1 else CREAM, 700 if i == len(lines) - 1 else 400)
                s.draw(ctx, 960, yy + 20 * (1 - fa), fa, anchor="c")
                yy += 58

    def _reach_time(self, i, t):
        if self.times:
            return self.times[i]
        # solve ease(prog(t)) * span >= xs[i]-x0 by bisection over [t0, t1]
        target = (self.xs[i] - self.x0) / (self.x1 - self.x0)
        a, b = self.t0, self.t1
        for _ in range(30):
            m = (a + b) / 2
            if ease(prog(m, self.t0, self.t1)) < target:
                a = m
            else:
                b = m
        return b


# ================================================================== compare
class Compare:
    overlay = True

    def __init__(self, heading, left_title, left, right_title, right, dur, col_w=720, times=None, y=330,
                 left_x=150, right_x=1050, footer=None, footer_t=None):
        self.heading = heading
        self.cols = [(left_title, left, left_x), (right_title, right, right_x)]
        self.col_w, self.y, self.dur = col_w, y, dur
        n = len(left) + len(right)
        self.times = times or [2.0 + i * min(3.2, (dur * 0.6) / n) for i in range(n)]
        self.footer, self.footer_t = footer, footer_t
        self.wrapped = [[wrap(s, BODY_FONT, BODY_SIZE, 400, col_w - 40) for s in c[1]] for c in self.cols]

    def draw(self, ctx, t, glow):
        ha = ep(t, 0.6, 1.6)
        if self.heading:
            s = txt(self.heading, HEAD_FONT, 64, SAFFRON, 700)
            s.draw(ctx, 960, 150 + 20 * (1 - ha), ha, anchor="c")
        # divider
        dv = ep(t, 1.0, 2.2)
        ctx.set_source_rgba(*rgb(SAFFRON), 0.6)
        ctx.set_line_width(2)
        ctx.move_to(960, self.y); ctx.line_to(960, self.y + 480 * dv); ctx.stroke()
        k = 0
        for ci, (title, items, x) in enumerate(self.cols):
            ta = ep(t, 1.2 + ci * 0.3, 2.2 + ci * 0.3)
            if title:
                txt(title, HEAD_FONT, 46, CREAM, 700).draw(ctx, x, self.y - 10, ta)
                ctx.set_source_rgba(*rgb(SAFFRON), ta)
                ctx.rectangle(x, self.y + 52, 80 * ta, 3); ctx.fill()
            y = self.y + 90
            for ii, lines in enumerate(self.wrapped[ci]):
                t0 = self.times[k]; k += 1
                a = ep(t, t0, t0 + 0.9)
                dy = 24 * (1 - a)
                if a > 0:
                    ctx.set_source_rgba(*rgb(SAFFRON), a)
                    cx, cy, r = x + 12, y + BODY_SIZE * 0.72 + dy, 7
                    ctx.move_to(cx, cy - r); ctx.line_to(cx + r, cy); ctx.line_to(cx, cy + r); ctx.line_to(cx - r, cy)
                    ctx.close_path(); ctx.fill()
                for line in lines:
                    txt(line, BODY_FONT, BODY_SIZE, CREAM, 400).draw(ctx, x + 40, y + dy, a)
                    y += int(BODY_SIZE * 1.45)
                y += 22
        if self.footer:
            fa = ep(t, self.footer_t, self.footer_t + 1.0)
            txt(self.footer, BODY_FONT, 40, SAFFRON, 600).draw(ctx, 960, 900 + 20 * (1 - fa), fa, anchor="c")


# ================================================================== quote & number
class Quote:
    overlay = True

    def __init__(self, text, attribution, t0=0.8, size=64, width=1400, y=None, t_out=None):
        self.lines = wrap(text, HEAD_FONT, size, 600, width)
        self.attr, self.t0, self.size, self.t_out = attribution, t0, size, t_out
        h = len(self.lines) * size * 1.35
        self.y = y if y is not None else 470 - h / 2

    def draw(self, ctx, t, glow):
        if self.t_out is not None and t > self.t_out:
            ctx.push_group()
            self._draw(ctx, t)
            ctx.pop_group_to_source()
            ctx.paint_with_alpha(1 - ep(t, self.t_out, self.t_out + 0.8))
            return
        self._draw(ctx, t)

    def _draw(self, ctx, t):
        a = ep(t, self.t0 - 0.4, self.t0 + 0.6)
        txt("“", "Cinzel", 220, SAFFRON, 700).draw(ctx, 960, self.y - 210, a * 0.5, anchor="c")
        y = self.y
        for i, l in enumerate(self.lines):
            la = ep(t, self.t0 + 0.5 * i, self.t0 + 0.5 * i + 1.2)
            txt(l, HEAD_FONT, self.size, CREAM, 600).draw(ctx, 960, y + 20 * (1 - la), la, anchor="c")
            y += self.size * 1.35
        aa = ep(t, self.t0 + 0.5 * len(self.lines) + 0.6, self.t0 + 0.5 * len(self.lines) + 1.6)
        ctx.set_source_rgba(*rgb(SAFFRON), aa)
        ctx.rectangle(960 - 40 * aa, y + 20, 80 * aa, 2); ctx.fill()
        txt("— " + self.attr, BODY_FONT, 38, SAFFRON, 600).draw(ctx, 960, y + 40, aa, anchor="c")
        self.bottom = y + 100


class Number:
    overlay = True

    def __init__(self, value, suffix, caption, t0=0.8, t1=3.5, y=330, size=200, x=960, cap_size=46, cap_width=1500):
        self.value, self.suffix, self.caption, self.t0, self.t1, self.y, self.size = value, suffix, caption, t0, t1, y, size
        self.x = x
        self.cap_size = cap_size
        self.cap_lines = wrap(caption, BODY_FONT, cap_size, 400, cap_width)

    def draw(self, ctx, t, glow):
        p = ease_out(prog(t, self.t0, self.t1))
        a = ep(t, self.t0 - 0.3, self.t0 + 0.5)
        v = int(round(self.value * p))
        s = txt(f"{v}{self.suffix}", HEAD_FONT, self.size, SAFFRON, 800)
        s.draw(ctx, self.x, self.y, a, anchor="c", scale=0.9 + 0.1 * ease_out(prog(t, self.t0, self.t0 + 1)))
        ca = ep(t, self.t1 - 0.5, self.t1 + 0.6)
        yy = self.y + self.size * 1.25
        for l in self.cap_lines:
            txt(l, BODY_FONT, self.cap_size, CREAM, 400).draw(ctx, self.x, yy, ca, anchor="c")
            yy += self.cap_size * 1.35


class Shift:
    """Play a layer delayed by dt seconds."""

    def __init__(self, layer, dt):
        self.layer, self.dt = layer, dt
        self.overlay = getattr(layer, "overlay", False)

    def draw(self, ctx, t, glow):
        self.layer.draw(ctx, t - self.dt, glow)


class Window:
    """Show `layer` only during [a, b] (local time t-a), with a quick zoom-in/fade transition at both ends."""

    def __init__(self, layer, a, b, zoom_from=1.18, zoom_to=1.0, cx=960, cy=520, fade=0.35, drift=0.04):
        self.layer, self.a, self.b = layer, a, b
        self.z0, self.z1, self.cx, self.cy, self.fade, self.drift = zoom_from, zoom_to, cx, cy, fade, drift
        self.overlay = getattr(layer, "overlay", False)

    def draw(self, ctx, t, glow):
        if t < self.a or t > self.b:
            return
        a = min(ep(t, self.a, self.a + self.fade), 1 - ep(t, self.b - self.fade, self.b))
        if a <= 0:
            return
        z = self.z0 + (self.z1 - self.z0) * ease_out(prog(t, self.a, self.a + 0.8))
        z *= 1 + self.drift * prog(t, self.a, self.b)
        ctx.push_group()
        ctx.translate(self.cx, self.cy); ctx.scale(z, z); ctx.translate(-self.cx, -self.cy)
        self.layer.draw(ctx, t - self.a, glow)
        ctx.pop_group_to_source()
        ctx.paint_with_alpha(a)


class Watermark:
    """Huge faint text (e.g. a year) drifting slowly — adds depth to text-only scenes."""

    def __init__(self, s, x=1450, y=330, size=300, t0=0.3, alpha=0.08):
        self.s, self.x, self.y, self.size, self.t0, self.alpha = s, x, y, size, t0, alpha

    def draw(self, ctx, t, glow):
        if glow:
            return
        a = ep(t, self.t0, self.t0 + 2.0) * self.alpha
        txt(self.s, HEAD_FONT, self.size, SAFFRON, 800).draw(ctx, self.x - 6 * t, self.y, a, anchor="c")
