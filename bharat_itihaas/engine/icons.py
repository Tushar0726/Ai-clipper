"""Geometric icons as stroke lists in unit space (~[-1,1]); place with cine.xform(strokes, cx, cy, scale)."""
import math

import cairo

from .cine import (BODY_FONT, CREAM, GOLD_HI, HEAD_FONT, RED, SAFFRON, TEAL_HI, Icon, circle_pts, draw_strokes, rect_pts,
                   rgb, xform)
from .core import clamp, ease, ease_back, ease_out, ep, prog, txt


def arc(cx, cy, r, a0, a1, n=24, ry=None):
    return circle_pts(cx, cy, r, math.radians(a0), math.radians(a1), n, ry)


def bez(p0, p1, p2, p3, n=20):
    out = []
    for i in range(n + 1):
        u = i / n
        out.append(tuple((1 - u) ** 3 * p0[j] + 3 * (1 - u) ** 2 * u * p1[j] + 3 * (1 - u) * u * u * p2[j] + u ** 3 * p3[j]
                         for j in (0, 1)))
    return out


# ---------------------------------------------------------------- rock painting (Bhimbetka)
def stick_man(x, y, s=1.0, pose=0):
    """Rock-art stick figure, feet at (x,y)."""
    h = 0.5 * s
    head = circle_pts(x, y - h * 1.05, 0.07 * s, n=16)
    body = [(x, y - h * 0.95), (x, y - h * 0.4)]
    if pose == 0:   # archer
        arms = [(x - 0.22 * s, y - h * 0.72), (x, y - h * 0.8), (x + 0.2 * s, y - h * 0.82)]
        bow = arc(x + 0.2 * s, y - h * 0.82, 0.16 * s, -80, 80, 12)
        legs = [(x - 0.13 * s, y), (x, y - h * 0.4), (x + 0.15 * s, y)]
        return [head, body, arms, bow, legs]
    if pose == 1:   # dancer arms up
        arms = [(x - 0.17 * s, y - h * 1.15), (x - 0.1 * s, y - h * 0.8), (x, y - h * 0.8), (x + 0.1 * s, y - h * 0.8),
                (x + 0.17 * s, y - h * 1.15)]
        legs = [(x - 0.16 * s, y - 0.02), (x, y - h * 0.4), (x + 0.12 * s, y)]
        return [head, body, arms, legs]
    arms = [(x - 0.15 * s, y - h * 0.55), (x, y - h * 0.82), (x + 0.2 * s, y - h * 0.95)]  # spear runner
    spear = [(x - 0.1 * s, y - h * 0.5), (x + 0.38 * s, y - h * 1.2)]
    legs = [(x - 0.2 * s, y - 0.04), (x, y - h * 0.4), (x + 0.2 * s, y - 0.06)]
    return [head, body, arms, spear, legs]


def deer(x, y, s=1.0):
    body = circle_pts(x, y, 0.24 * s, n=28, ry=0.1 * s)
    neck = [(x + 0.2 * s, y - 0.04 * s), (x + 0.32 * s, y - 0.22 * s)]
    head = [(x + 0.32 * s, y - 0.22 * s), (x + 0.42 * s, y - 0.2 * s)]
    ant = [(x + 0.31 * s, y - 0.23 * s), (x + 0.27 * s, y - 0.38 * s), (x + 0.22 * s, y - 0.45 * s)]
    ant2 = [(x + 0.28 * s, y - 0.33 * s), (x + 0.36 * s, y - 0.43 * s)]
    legs = [[(x - 0.15 * s, y + 0.07 * s), (x - 0.2 * s, y + 0.3 * s)], [(x - 0.07 * s, y + 0.09 * s), (x - 0.04 * s, y + 0.3 * s)],
            [(x + 0.09 * s, y + 0.09 * s), (x + 0.07 * s, y + 0.3 * s)], [(x + 0.16 * s, y + 0.07 * s), (x + 0.22 * s, y + 0.29 * s)]]
    # rock-art hatching inside body
    hatch = [[(x - 0.16 * s + i * 0.08 * s, y - 0.07 * s), (x - 0.12 * s + i * 0.08 * s, y + 0.07 * s)] for i in range(4)]
    return [body, neck, head, ant, ant2] + legs + hatch


def rock_painting():
    st = []
    st += stick_man(-0.62, 0.42, 0.9, 0)
    st += deer(0.05, 0.12, 1.1)
    st += stick_man(0.62, 0.45, 0.85, 2)
    st += stick_man(-0.35, 0.92, 0.6, 1)
    st += stick_man(-0.05, 0.92, 0.6, 1)
    st += stick_man(0.25, 0.92, 0.6, 1)
    return st


def rock_panel(cx, cy, w, h, seed=3):
    import random
    rnd = random.Random(seed)
    pts = []
    n = 26
    for i in range(n):
        a = 2 * math.pi * i / n
        r = 1 + rnd.uniform(-0.06, 0.06)
        pts.append((cx + w / 2 * r * math.cos(a) * 1.02, cy + h / 2 * r * math.sin(a)))
    return pts


class RockArt:
    """Rock panel with ochre stick figures drawing line by line."""

    def __init__(self, cx, cy, w, h, t0, t1, t_out=None):
        self.cx, self.cy, self.w, self.h, self.t0, self.t1, self.t_out = cx, cy, w, h, t0, t1, t_out
        self.panel = rock_panel(cx, cy, w, h)
        self.strokes = xform(rock_painting(), cx, cy - h * 0.12, h * 0.48)

    def draw(self, ctx, t, glow):
        a = ep(t, self.t0 - 1.0, self.t0) * (1 - ep(t, self.t_out, self.t_out + 0.8) if self.t_out else 1)
        if a <= 0:
            return
        if not glow:
            ctx.move_to(*self.panel[0])
            for q in self.panel[1:]:
                ctx.line_to(*q)
            ctx.close_path()
            g = cairo.RadialGradient(self.cx - self.w * 0.2, self.cy - self.h * 0.2, 10, self.cx, self.cy, self.w * 0.6)
            g.add_color_stop_rgba(0, 0.42, 0.30, 0.20, 0.95 * a)
            g.add_color_stop_rgba(1, 0.24, 0.16, 0.10, 0.95 * a)
            ctx.set_source(g)
            ctx.fill_preserve()
            ctx.set_source_rgba(*rgb(SAFFRON), 0.6 * a)
            ctx.set_line_width(2)
            ctx.stroke()
        p = ease(prog(t, self.t0, self.t1))
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.set_source_rgba(0.85, 0.36, 0.22, a * (0.6 if glow else 1))
        ctx.set_line_width(5 if glow else 4)
        draw_strokes(ctx, self.strokes, p)
        ctx.stroke()


# ---------------------------------------------------------------- grid city plan (Mohenjo-daro)
class CityPlan:
    """Top-down plan: streets (grid), blocks, drains (blue), Great Bath, dockyard. Each element has its own time."""

    def __init__(self, cx, cy, size, t_streets, t_drains, t_bath, t_dock):
        self.cx, self.cy, self.s = cx, cy, size
        self.ts = (t_streets, t_drains, t_bath, t_dock)
        s = size
        self.x0, self.y0 = cx - s / 2, cy - s / 2
        self.n = 5

    def draw(self, ctx, t, glow):
        ts, td, tb, tk = self.ts
        s, n = self.s, self.n
        cell = s / n
        x0, y0 = self.x0, self.y0
        # blocks fill first (under)
        if not glow:
            for i in range(n):
                for j in range(n):
                    if (i, j) in ((1, 1), (1, 2)):
                        continue  # bath area
                    k = (i + j) / (2 * n)
                    a = ep(t, ts + 0.8 + k * 1.5, ts + 1.6 + k * 1.5)
                    if a <= 0:
                        continue
                    pad = cell * 0.14
                    ctx.rectangle(x0 + i * cell + pad, y0 + j * cell + pad, cell - 2 * pad, cell - 2 * pad)
                    ctx.set_source_rgba(0.62, 0.33, 0.20, 0.55 * a)
                    ctx.fill()
                    # brick hatching
                    ctx.set_source_rgba(0.35, 0.18, 0.1, 0.5 * a)
                    ctx.set_line_width(1)
                    for r in range(1, 4):
                        yy = y0 + j * cell + pad + r * (cell - 2 * pad) / 4
                        ctx.move_to(x0 + i * cell + pad, yy); ctx.line_to(x0 + (i + 1) * cell - pad, yy)
                    ctx.stroke()
        # streets (gold grid)
        p = ease(prog(t, ts, ts + 2.0))
        ctx.set_source_rgba(*GOLD_HI, 0.9)
        ctx.set_line_width(4 if glow else 2.2)
        strokes = [rect_pts(x0, y0, s, s)]
        for i in range(1, n):
            strokes.append([(x0 + i * cell, y0), (x0 + i * cell, y0 + s)])
            strokes.append([(x0, y0 + i * cell), (x0 + s, y0 + i * cell)])
        draw_strokes(ctx, strokes, p)
        ctx.stroke()
        # drains (blue dashed along streets)
        p = ease(prog(t, td, td + 2.2))
        if p > 0:
            ctx.set_source_rgba(0.35, 0.72, 0.95, 0.95)
            ctx.set_line_width(5 if glow else 3)
            ctx.set_dash([10, 6])
            off = cell * 0.08
            dr = []
            for i in range(1, n):
                dr.append([(x0 + i * cell + off, y0), (x0 + i * cell + off, y0 + s)])
            for i in (2, 4):
                dr.append([(x0, y0 + i * cell + off), (x0 + s, y0 + i * cell + off)])
            draw_strokes(ctx, dr, p)
            ctx.stroke()
            ctx.set_dash([])
        # great bath
        p = ease(prog(t, tb, tb + 1.6))
        if p > 0:
            bx, by, bw, bh = x0 + cell * 1.15, y0 + cell * 1.12, cell * 0.7, cell * 1.76
            if not glow:
                a = ep(t, tb + 0.8, tb + 1.8)
                ctx.rectangle(bx + bw * 0.18, by + bh * 0.15, bw * 0.64, bh * 0.7)
                ctx.set_source_rgba(0.25, 0.62, 0.78, 0.65 * a); ctx.fill()
            ctx.set_source_rgba(*GOLD_HI, 1)
            ctx.set_line_width(4 if glow else 2.4)
            steps = [[(bx + bw * 0.5 - 10, by + bh * 0.15 - 4 * k), (bx + bw * 0.5 + 10, by + bh * 0.15 - 4 * k)] for k in range(3)]
            draw_strokes(ctx, [rect_pts(bx, by, bw, bh), rect_pts(bx + bw * 0.18, by + bh * 0.15, bw * 0.64, bh * 0.7)] + steps, p)
            ctx.stroke()
            if not glow:
                la = ep(t, tb + 1.0, tb + 2.0)
                txt("Great Bath", BODY_FONT, 22, CREAM, 600).draw(ctx, bx + bw / 2, by + bh + 6, la, anchor="c")
        # dockyard to the right with water
        p = ease(prog(t, tk, tk + 1.8))
        if p > 0:
            dx, dy, dw, dh = x0 + s + 40, y0 + cell * 0.6, cell * 0.9, s - cell * 1.2
            if not glow:
                a = ep(t, tk + 0.9, tk + 1.9)
                ctx.rectangle(dx + 6, dy + 6, dw - 12, dh - 12)
                ctx.set_source_rgba(0.25, 0.55, 0.75, 0.55 * a); ctx.fill()
                # little boat
                bx, by = dx + dw / 2, dy + dh * 0.45 + 30 * math.sin(t * 0.8) * a
                ctx.move_to(bx - 20, by); ctx.line_to(bx + 20, by); ctx.line_to(bx + 12, by + 12); ctx.line_to(bx - 12, by + 12)
                ctx.close_path(); ctx.set_source_rgba(*GOLD_HI, a); ctx.fill()
                ctx.move_to(bx, by); ctx.line_to(bx, by - 30); ctx.line_to(bx + 16, by - 8); ctx.close_path(); ctx.fill()
                txt("Dockyard (Lothal)", BODY_FONT, 22, CREAM, 600).draw(ctx, dx + dw / 2, dy + dh + 8, a, anchor="c")
            ctx.set_source_rgba(*GOLD_HI, 1)
            ctx.set_line_width(4 if glow else 2.4)
            draw_strokes(ctx, [rect_pts(dx, dy, dw, dh), [(dx + dw, dy + dh * 0.4), (dx + dw + 40, dy + dh * 0.4)]], p)
            ctx.stroke()


# ---------------------------------------------------------------- seal with bull
def seal_strokes():
    st = [rect_pts(-1, -1, 2, 2), rect_pts(-0.9, -0.9, 1.8, 1.8)]
    # script signs along top
    sx = -0.7
    signs = [
        [[(0, 0), (0, 0.22)], [(0.12, 0), (0.12, 0.22)]],                      # ||
        [circle_pts(0.08, 0.11, 0.09, n=14, ry=0.11)],                         # oval
        [[(0, 0.22), (0.08, 0), (0.16, 0.22)]],                               # ^
        [[(0, 0.11), (0.08, 0), (0.16, 0.11), (0.08, 0.22), (0, 0.11)]],       # diamond
        [[(0.08, 0), (0.08, 0.22)], [(0, 0.06), (0.16, 0.06)], [(0, 0.16), (0.16, 0.16)]],  # fish-like
        [[(0, 0), (0.16, 0.22)], [(0.16, 0), (0, 0.22)]],                      # x
    ]
    for g in signs:
        for s in g:
            st.append([(sx + x, -0.78 + y) for x, y in s])
        sx += 0.25
    # bull ('unicorn') facing right
    body = bez((-0.55, 0.05), (-0.6, -0.25), (0.25, -0.3), (0.35, -0.08), 18) + \
        bez((0.35, -0.08), (0.42, 0.1), (0.2, 0.25), (-0.1, 0.22), 14) + \
        bez((-0.1, 0.22), (-0.35, 0.22), (-0.55, 0.2), (-0.55, 0.05), 10)
    st.append(body)
    st.append(bez((0.3, -0.12), (0.4, -0.3), (0.5, -0.35), (0.6, -0.28), 10))   # neck
    st.append(bez((0.6, -0.28), (0.72, -0.22), (0.72, -0.1), (0.6, -0.08), 10))  # head
    st.append([(0.58, -0.3), (0.8, -0.55)])                                    # horn
    for x0, x1 in [(-0.45, -0.48), (-0.3, -0.28), (0.1, 0.08), (0.25, 0.28)]:   # legs
        st.append([(x0, 0.2), (x1, 0.55)])
    st.append(bez((-0.55, 0.0), (-0.7, 0.05), (-0.72, 0.25), (-0.68, 0.35), 8))  # tail
    # trough / manger below head
    st.append([(0.45, 0.35), (0.75, 0.35), (0.7, 0.55), (0.5, 0.55), (0.45, 0.35)])
    return st


# ---------------------------------------------------------------- palm-leaf manuscript
def manuscript_strokes():
    st = []
    for k, dy in enumerate((-0.5, 0.0, 0.5)):
        y = dy
        x0, x1, h = -1, 1, 0.34
        st.append(bez((x0 + 0.1, y - h / 2), (x0, y - h / 2), (x0, y + h / 2), (x0 + 0.1, y + h / 2), 6) +
                  [(x1 - 0.1, y + h / 2)] + bez((x1 - 0.1, y + h / 2), (x1, y + h / 2), (x1, y - h / 2), (x1 - 0.1, y - h / 2), 6) +
                  [(x0 + 0.1, y - h / 2)])
        st.append(circle_pts(-0.45, y, 0.035, n=10))
        st.append(circle_pts(0.45, y, 0.035, n=10))
        for r in (-0.07, 0.07):
            xs = -0.85
            while xs < 0.85:
                if abs(xs + 0.45) < 0.08 or abs(xs - 0.45) < 0.08:
                    xs += 0.1
                    continue
                L = 0.12 + 0.08 * math.sin(xs * 13 + k + r * 50)
                st.append([(xs, y + r), (min(xs + L, 0.86), y + r)])
                xs += L + 0.05
    st.append([(-0.45, -0.85), (-0.45, 0.85)])
    st.append([(0.45, -0.85), (0.45, 0.85)])
    return st


# ---------------------------------------------------------------- dharma wheel
class Wheel:
    def __init__(self, cx, cy, r, t0, t1, spokes=8, color=GOLD_HI, rotate=0.15):
        self.cx, self.cy, self.r, self.t0, self.t1, self.n, self.color, self.rot = cx, cy, r, t0, t1, spokes, color, rotate

    def draw(self, ctx, t, glow):
        p = ease(prog(t, self.t0, self.t1))
        if p <= 0:
            return
        r = self.r
        ang = self.rot * max(0, t - self.t0)
        st = [circle_pts(0, 0, r, n=90), circle_pts(0, 0, r * 0.86, n=90), circle_pts(0, 0, r * 0.16, n=30)]
        for i in range(self.n):
            a = ang + 2 * math.pi * i / self.n
            st.append([(r * 0.16 * math.cos(a), r * 0.16 * math.sin(a)), (r * 0.86 * math.cos(a), r * 0.86 * math.sin(a))])
        ctx.save(); ctx.translate(self.cx, self.cy)
        ctx.set_source_rgba(*self.color, 0.9 if glow else 1)
        ctx.set_line_width(6 if glow else 3.5)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        draw_strokes(ctx, st, p)
        ctx.stroke()
        k = ep(t, self.t1 - 0.4, self.t1 + 0.4)
        for i in range(self.n):
            a = ang + 2 * math.pi * (i + 0.5) / self.n
            ctx.arc(r * 1.07 * math.cos(a), r * 1.07 * math.sin(a), r * 0.05 * k, 0, 2 * math.pi)
            ctx.fill()
        ctx.restore()


# ---------------------------------------------------------------- meditating figure
def meditator():
    st = [circle_pts(0, -0.62, 0.17, n=30)]
    st.append(circle_pts(0, -0.8, 0.07, n=12))  # hair knot
    st.append(bez((-0.12, -0.45), (-0.3, -0.38), (-0.36, -0.1), (-0.3, 0.25), 12))  # left torso
    st.append(bez((0.12, -0.45), (0.3, -0.38), (0.36, -0.1), (0.3, 0.25), 12))
    st.append(bez((-0.3, -0.25), (-0.5, -0.05), (-0.42, 0.2), (-0.12, 0.28), 12))  # arms to lap
    st.append(bez((0.3, -0.25), (0.5, -0.05), (0.42, 0.2), (0.12, 0.28), 12))
    st.append(circle_pts(0, 0.3, 0.13, n=20, ry=0.06))  # hands
    st.append(bez((-0.75, 0.55), (-0.6, 0.25), (-0.2, 0.3), (0, 0.42), 14))  # crossed legs
    st.append(bez((0.75, 0.55), (0.6, 0.25), (0.2, 0.3), (0, 0.42), 14))
    st.append(bez((-0.75, 0.55), (-0.3, 0.7), (0.3, 0.7), (0.75, 0.55), 18))
    return st


# ---------------------------------------------------------------- lion capital (Sarnath)
def lion_capital():
    st = []
    # shaft
    st.append([(-0.12, 1.0), (-0.09, 0.15)])
    st.append([(0.12, 1.0), (0.09, 0.15)])
    # inverted lotus bell
    st.append(bez((-0.09, 0.15), (-0.35, 0.12), (-0.38, -0.05), (-0.3, -0.12), 14))
    st.append(bez((0.09, 0.15), (0.35, 0.12), (0.38, -0.05), (0.3, -0.12), 14))
    for x in (-0.2, -0.1, 0, 0.1, 0.2):
        st.append([(x * 0.6, 0.12), (x * 1.3, -0.1)])
    # abacus drum with wheel
    st.append(rect_pts(-0.42, -0.26, 0.84, 0.14))
    st.append(circle_pts(0, -0.19, 0.055, n=16))
    for a in range(8):
        aa = a * math.pi / 4
        st.append([(0, -0.19), (0.055 * math.cos(aa), -0.19 + 0.055 * math.sin(aa))])
    # three visible lions: centre front + two profiles (back-to-back)
    # left profile lion facing left
    st.append(bez((-0.05, -0.26), (-0.1, -0.45), (-0.2, -0.55), (-0.3, -0.58), 10))   # chest
    st.append(bez((-0.3, -0.58), (-0.42, -0.62), (-0.46, -0.72), (-0.38, -0.8), 10))   # muzzle
    st.append(bez((-0.38, -0.8), (-0.3, -0.92), (-0.12, -0.9), (-0.08, -0.75), 10))    # mane top
    st.append([(-0.36, -0.26), (-0.34, -0.48)])                                     # foreleg
    st.append([(-0.24, -0.26), (-0.22, -0.48)])
    # right profile lion facing right
    st.append(bez((0.05, -0.26), (0.1, -0.45), (0.2, -0.55), (0.3, -0.58), 10))
    st.append(bez((0.3, -0.58), (0.42, -0.62), (0.46, -0.72), (0.38, -0.8), 10))
    st.append(bez((0.38, -0.8), (0.3, -0.92), (0.12, -0.9), (0.08, -0.75), 10))
    st.append([(0.36, -0.26), (0.34, -0.48)])
    st.append([(0.24, -0.26), (0.22, -0.48)])
    # centre lion (front): mane circle + face
    st.append(circle_pts(0, -0.72, 0.14, n=30))
    st.append(circle_pts(0, -0.7, 0.07, n=16))
    st.append([(-0.06, -0.26), (-0.06, -0.5)])
    st.append([(0.06, -0.26), (0.06, -0.5)])
    # mane ruffs
    for k in range(10):
        a = math.pi * (0.9 + 1.2 * k / 9)
        st.append([(0.14 * math.cos(a), -0.72 + 0.14 * math.sin(a)), (0.2 * math.cos(a), -0.72 + 0.2 * math.sin(a))])
    return st


# ---------------------------------------------------------------- zero & digits
class ZeroDigits:
    def __init__(self, cx, cy, t_zero, t_row, r=180):
        self.cx, self.cy, self.t0, self.tr, self.r = cx, cy, t_zero, t_row, r

    def draw(self, ctx, t, glow):
        p = ease(prog(t, self.t0, self.t0 + 2.2))
        out = 1 - 0.55 * ep(t, self.tr - 0.5, self.tr + 0.5)
        if p > 0:
            ctx.save()
            ctx.translate(self.cx, self.cy - 80 * ep(t, self.tr - 0.5, self.tr + 0.5))
            sc = 1 - 0.35 * ep(t, self.tr - 0.5, self.tr + 0.5)
            ctx.scale(sc, sc)
            ctx.set_source_rgba(*GOLD_HI, out)
            ctx.set_line_width(26 if glow else 18)
            ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            pts = circle_pts(0, 0, self.r * 0.72, -math.pi / 2, 1.5 * math.pi, 120, ry=self.r)
            from .core import partial_polyline
            partial_polyline(ctx, pts, p)
            ctx.stroke()
            ctx.restore()
        if glow:
            return
        digits = "1 2 3 4 5 6 7 8 9 0".split()
        w = 66
        x0 = self.cx - w * (len(digits) - 1) / 2
        for i, d in enumerate(digits):
            a = ep(t, self.tr + 0.18 * i, self.tr + 0.18 * i + 0.6)
            col = SAFFRON if d == "0" else CREAM
            txt(d, HEAD_FONT, 64, col, 700).draw(ctx, x0 + i * w, self.cy + 150 + 20 * (1 - a), a, anchor="c")
        la = ep(t, self.tr + 2.2, self.tr + 3.0)
        txt("shunya + dashamlav pranali", BODY_FONT, 28, CREAM, 400).draw(ctx, self.cx, self.cy + 250, la * 0.8, anchor="c")


# ---------------------------------------------------------------- Nalanda brick building
class BrickBuilding:
    def __init__(self, cx, base_y, width, rows, t0, t1):
        self.cx, self.by, self.w, self.rows, self.t0, self.t1 = cx, base_y, width, rows, t0, t1

    def draw(self, ctx, t, glow):
        bh = 28
        bw = 70
        n_cols = int(self.w / bw)
        x0 = self.cx - n_cols * bw / 2
        total = self.rows
        for r in range(total):
            tr = self.t0 + (self.t1 - self.t0) * r / total
            a = ease_out(prog(t, tr, tr + 0.5))
            if a <= 0:
                continue
            y = self.by - (r + 1) * bh
            off = (bw / 2) if r % 2 else 0
            for c in range(n_cols + (1 if off else 0)):
                x = x0 + c * bw - off
                xa, xb = max(x, x0), min(x + bw, x0 + n_cols * bw)
                if xb - xa < 4:
                    continue
                # doorways (arches) cut out
                cell_c = (xa + xb) / 2 - x0
                door = r < 5 and any(abs(cell_c - dc) < bw * 0.75 for dc in (n_cols * bw * 0.2, n_cols * bw * 0.5, n_cols * bw * 0.8))
                if door:
                    continue
                dy = -30 * (1 - a)
                if not glow:
                    ctx.rectangle(xa + 2, y + 2 + dy, xb - xa - 4, bh - 4)
                    ctx.set_source_rgba(0.66 + 0.05 * ((r * 7 + c * 3) % 3), 0.34, 0.2, 0.9 * a)
                    ctx.fill()
                ctx.rectangle(xa + 2, y + 2 + dy, xb - xa - 4, bh - 4)
                ctx.set_source_rgba(*GOLD_HI, (0.5 if glow else 0.55) * a)
                ctx.set_line_width(1.2)
                ctx.stroke()
        # arches over doors
        ta = ep(t, self.t0 + (self.t1 - self.t0) * 5 / total, self.t0 + (self.t1 - self.t0) * 6 / total)
        if ta > 0:
            ctx.set_source_rgba(*GOLD_HI, ta)
            ctx.set_line_width(5 if glow else 3)
            for dc in (0.2, 0.5, 0.8):
                cx = x0 + n_cols * bw * dc
                ctx.arc(cx, self.by - 5 * bh, bw * 0.75, math.pi, 2 * math.pi)
                ctx.stroke()
        # small stupa domes on top
        tt = ep(t, self.t1, self.t1 + 1.2)
        if tt > 0:
            top = self.by - total * bh
            for dc in (0.25, 0.75):
                cx = x0 + n_cols * bw * dc
                ctx.arc(cx, top, 55 * tt, math.pi, 2 * math.pi)
                ctx.set_source_rgba(0.66, 0.36, 0.22, 0.9 * tt) if not glow else ctx.set_source_rgba(*GOLD_HI, 0.4 * tt)
                ctx.fill_preserve()
                ctx.set_source_rgba(*GOLD_HI, tt); ctx.set_line_width(2); ctx.stroke()
                ctx.move_to(cx, top - 55 * tt); ctx.line_to(cx, top - 85 * tt); ctx.stroke()


# ---------------------------------------------------------------- helpers
def red_flash(t0, dur=1.6, strength=0.45):
    def f(ctx, t, glow):
        if glow:
            return
        a = strength * math.exp(-max(0, t - t0) * 2.2) * (1 if t >= t0 else 0) * min(1, (t - t0) * 8 if t >= t0 else 0)
        if t > t0 + dur * 2:
            a *= 0
        if a > 0.003:
            ctx.set_source_rgba(0.75, 0.08, 0.06, a)
            ctx.paint()
    return f


def caption(s, x, y, t0, size=30, color=CREAM, anchor="c", wght=500):
    def f(ctx, t, glow):
        if glow:
            return
        a = ep(t, t0, t0 + 0.9)
        txt(s, BODY_FONT, size, color, wght).draw(ctx, x, y + 14 * (1 - a), a, anchor=anchor)
    return f
