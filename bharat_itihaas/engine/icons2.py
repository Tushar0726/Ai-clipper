"""Icons for Adhyay 2-4 (stroke lists in unit space unless noted)."""
import math

import cairo

from .cine import (BODY_FONT, CREAM, GOLD_HI, HEAD_FONT, SAFFRON, TEAL_HI, circle_pts, draw_strokes, rect_pts, rgb,
                   xform)
from .core import clamp, ease, ease_back, ease_out, ep, prog, txt
from .icons import arc, bez


# ---------------------------------------------------------------- stepped temple tower (Brihadeeswarar-like vimana)
def temple_tower(tiers=9):
    st = []
    st.append(rect_pts(-0.75, 0.55, 1.5, 0.45))           # base
    st.append(rect_pts(-0.55, 0.35, 1.1, 0.2))            # plinth
    w, y = 1.0, 0.35
    h = 0.09
    for i in range(tiers):
        st.append(rect_pts(-w / 2, y - h, w, h))
        w *= 0.86
        y -= h
    st.append(arc(0, y - 0.02, w * 0.75, 180, 360, 20, ry=0.16))  # dome
    st.append([(0, y - 0.18), (0, y - 0.32)])                    # kalasha
    st.append(circle_pts(0, y - 0.34, 0.03, n=10))
    for x in (-0.5, -0.25, 0, 0.25, 0.5):                         # pilasters on base
        st.append([(x, 0.6), (x, 0.95)])
    return st


# ---------------------------------------------------------------- ship glyph (drawn at a point, facing angle)
def draw_ship(ctx, x, y, ang, s, alpha=1.0, col=GOLD_HI):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(ang)
    ctx.scale(s, s)
    ctx.set_source_rgba(*col, alpha)
    ctx.move_to(-1.0, 0); ctx.line_to(1.0, 0); ctx.line_to(0.7, 0.35); ctx.line_to(-0.7, 0.35); ctx.close_path()
    ctx.fill()
    ctx.set_line_width(0.08)
    ctx.move_to(0, 0); ctx.line_to(0, -1.1); ctx.stroke()
    ctx.move_to(0.05, -1.05); ctx.line_to(0.75, -0.15); ctx.line_to(0.05, -0.15); ctx.close_path()
    ctx.set_source_rgba(*col, 0.75 * alpha); ctx.fill()
    ctx.restore()


# ---------------------------------------------------------------- crossed swords
def sword(angle):
    c, s = math.cos(angle), math.sin(angle)

    def R(x, y):
        return (x * c - y * s, x * s + y * c)
    blade = [R(0, -0.95), R(0.06, -0.85), R(0.06, 0.35), R(-0.06, 0.35), R(-0.06, -0.85), R(0, -0.95)]
    guard = [R(-0.25, 0.38), R(0.25, 0.38)]
    hilt = [R(0, 0.4), R(0, 0.7)]
    pommel = [R(px, py) for px, py in circle_pts(0, 0.76, 0.06, n=12)]
    fuller = [R(0, -0.78), R(0, 0.3)]
    return [blade, guard, hilt, pommel, fuller]


def crossed_swords():
    return sword(math.radians(35)) + sword(math.radians(-35))


# ---------------------------------------------------------------- Qutub Minar (stacked tapered storeys rising)
class QutubMinar:
    def __init__(self, cx, base_y, height, t0, t1, storeys=5):
        self.cx, self.by, self.h, self.t0, self.t1, self.n = cx, base_y, height, t0, t1, storeys

    def draw(self, ctx, t, glow):
        hs = [0.3, 0.22, 0.18, 0.15, 0.12][: self.n]
        tot = sum(hs)
        y = self.by
        w0 = self.h * 0.16
        for i, hh in enumerate(hs):
            p = ease_out(prog(t, self.t0 + (self.t1 - self.t0) * i / self.n, self.t0 + (self.t1 - self.t0) * (i + 1) / self.n))
            if p <= 0:
                break
            H = self.h * hh / tot * p
            wb = w0 * (1 - 0.13 * i)
            wt = w0 * (1 - 0.13 * (i + 1)) * 1.02
            pts = [(self.cx - wb / 2, y), (self.cx + wb / 2, y), (self.cx + wt / 2, y - H), (self.cx - wt / 2, y - H)]
            if not glow:
                ctx.move_to(*pts[0])
                for q in pts[1:]:
                    ctx.line_to(*q)
                ctx.close_path()
                ctx.set_source_rgba(0.62, 0.30, 0.20, 0.85 * p)
                ctx.fill()
                # flutes
                ctx.set_source_rgba(0.35, 0.16, 0.1, 0.6 * p)
                ctx.set_line_width(1.2)
                for k in range(1, 6):
                    f = k / 6
                    ctx.move_to(self.cx - wb / 2 + wb * f, y)
                    ctx.line_to(self.cx - wt / 2 + wt * f, y - H)
                ctx.stroke()
            ctx.set_source_rgba(*GOLD_HI, p)
            ctx.set_line_width(4 if glow else 2)
            ctx.move_to(*pts[0])
            for q in pts[1:]:
                ctx.line_to(*q)
            ctx.close_path(); ctx.stroke()
            y -= H
            # balcony
            if p >= 0.98:
                bw = wt * 1.35
                ctx.rectangle(self.cx - bw / 2, y - 6, bw, 8)
                ctx.set_source_rgba(*GOLD_HI, 1); ctx.fill() if not glow else ctx.stroke()
        tt = ep(t, self.t1, self.t1 + 0.6)
        if tt > 0:
            ctx.set_source_rgba(*GOLD_HI, tt)
            ctx.arc(self.cx, y - 12, w0 * 0.25, math.pi, 2 * math.pi); ctx.fill()


# ---------------------------------------------------------------- coin flip
class Coin:
    def __init__(self, cx, cy, r, t0, label="TOKEN", flips=2.0, t1=None):
        self.cx, self.cy, self.r, self.t0, self.label, self.flips = cx, cy, r, t0, label, flips
        self.t1 = t1 or t0 + 2.4

    def draw(self, ctx, t, glow):
        a = ep(t, self.t0 - 0.4, self.t0 + 0.2)
        if a <= 0:
            return
        p = ease_out(prog(t, self.t0, self.t1))
        ang = p * self.flips * 2 * math.pi
        sx = abs(math.cos(ang)) * 0.94 + 0.06
        hop = -math.sin(p * math.pi) * 120
        ctx.save()
        ctx.translate(self.cx, self.cy + hop)
        ctx.scale(sx, 1)
        ctx.arc(0, 0, self.r, 0, 2 * math.pi)
        if not glow:
            g = cairo.RadialGradient(-self.r * 0.3, -self.r * 0.3, 5, 0, 0, self.r)
            g.add_color_stop_rgba(0, 0.95, 0.62, 0.38, a)
            g.add_color_stop_rgba(1, 0.55, 0.30, 0.15, a)
            ctx.set_source(g)
            ctx.fill_preserve()
        ctx.set_source_rgba(*GOLD_HI, a)
        ctx.set_line_width(6 if glow else 3)
        ctx.stroke()
        ctx.arc(0, 0, self.r * 0.82, 0, 2 * math.pi)
        ctx.set_line_width(2); ctx.stroke()
        if not glow and math.cos(ang) > 0.3:
            txt(self.label, HEAD_FONT, int(self.r * 0.38), "#3a1f10", 800).draw(ctx, 0, -self.r * 0.25, a, anchor="c")
        ctx.restore()


# ---------------------------------------------------------------- Hampi boulders + gopuram
def gopuram(cx, base, w, h, tiers=6):
    st = []
    y = base
    th = h / (tiers + 1)
    ww = w
    st.append(rect_pts(cx - ww / 2, y - th * 1.3, ww, th * 1.3))
    y -= th * 1.3
    for i in range(tiers):
        nw = ww * 0.86
        st.append([(cx - ww / 2, y), (cx - nw / 2, y - th), (cx + nw / 2, y - th), (cx + ww / 2, y)])
        ww = nw
        y -= th
    st.append(arc(cx, y, ww / 2, 180, 360, 14, ry=th * 0.6))
    st.append(rect_pts(cx - w * 0.12, base - th * 1.0, w * 0.24, th * 1.0))  # doorway
    return st


class Hampi:
    def __init__(self, cx, base_y, s, t0, t1):
        self.cx, self.by, self.s, self.t0, self.t1 = cx, base_y, s, t0, t1
        import random
        rnd = random.Random(5)
        self.rocks = [(cx + rnd.uniform(-1.6, 1.6) * s, base_y - rnd.uniform(0, 0.25) * s, rnd.uniform(0.18, 0.42) * s,
                       rnd.uniform(0.12, 0.3) * s) for _ in range(9)]
        self.rocks.sort(key=lambda r: r[1])
        self.g = gopuram(cx + 0.25 * s, base_y - 0.05 * s, 0.9 * s, 1.5 * s)

    def draw(self, ctx, t, glow):
        for i, (x, y, rx, ry) in enumerate(self.rocks):
            a = ease_out(prog(t, self.t0 + 0.15 * i, self.t0 + 0.15 * i + 0.6))
            if a <= 0:
                continue
            ctx.save(); ctx.translate(x, y - ry * (1 - a) * 0.6); ctx.scale(rx, ry)
            ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore()
            if not glow:
                ctx.set_source_rgba(0.55, 0.40, 0.28, 0.85 * a); ctx.fill_preserve()
            ctx.set_source_rgba(*GOLD_HI, 0.6 * a); ctx.set_line_width(2 if not glow else 3); ctx.stroke()
        p = ease(prog(t, self.t0 + 1.2, self.t1))
        ctx.set_source_rgba(*GOLD_HI, 1)
        ctx.set_line_width(4 if glow else 2.4)
        draw_strokes(ctx, self.g, p)
        ctx.stroke()


# ---------------------------------------------------------------- horse & rider silhouette
def horse_rider_poly():
    """Filled silhouette (unit space, facing right), list of polygons."""
    body = bez((-0.6, 0.0), (-0.55, -0.2), (0.35, -0.22), (0.45, -0.06), 14) + \
        bez((0.45, -0.06), (0.5, 0.14), (-0.5, 0.18), (-0.6, 0.0), 14)
    neck = [(0.28, -0.18), (0.40, -0.40), (0.52, -0.55), (0.60, -0.60), (0.66, -0.66), (0.70, -0.60),
            (0.84, -0.40), (0.84, -0.33), (0.76, -0.32), (0.62, -0.42), (0.52, -0.30), (0.46, -0.04)]
    legs = []
    for x0, x1, k in [(-0.45, -0.65, 0), (-0.3, -0.2, 1), (0.25, 0.5, 0), (0.38, 0.45, 1)]:
        legs.append([(x0 - 0.04, 0.08), (x0 + 0.04, 0.08), (x1 + 0.04, 0.55), (x1 - 0.04, 0.55)])
    tail = bez((-0.58, -0.08), (-0.8, -0.05), (-0.85, 0.25), (-0.78, 0.4), 10) + [(-0.74, 0.38), (-0.66, 0.0)]
    rider = [(-0.05, -0.22), (0.12, -0.22), (0.1, -0.6), (0.02, -0.62), (-0.08, -0.55)]
    head = circle_pts(0.06, -0.7, 0.08, n=16)
    turban = circle_pts(0.06, -0.76, 0.09, n=16, ry=0.05)
    spear = [(-0.35, -0.2), (0.95, -0.95), (0.97, -0.92), (-0.33, -0.17)]
    return [body, neck, tail, rider, head, turban, spear] + legs


# ---------------------------------------------------------------- Taj Mahal outline
def taj_mahal():
    st = []
    st.append(rect_pts(-1.0, 0.62, 2.0, 0.12))             # plinth
    st.append(rect_pts(-0.5, 0.05, 1.0, 0.57))             # main hall
    # central iwan arch
    st.append([(-0.16, 0.62)] + arc(0, 0.32, 0.16, 180, 360, 16) + [(0.16, 0.62)])
    st.append(rect_pts(-0.22, 0.12, 0.44, 0.5))
    # side arches
    for x in (-0.36, 0.36):
        st.append([(x - 0.07, 0.62)] + arc(x, 0.47, 0.07, 180, 360, 10) + [(x + 0.07, 0.62)])
        st.append([(x - 0.07, 0.33)] + arc(x, 0.2, 0.07, 180, 360, 10) + [(x + 0.07, 0.33)])
    # drum + onion dome + finial
    st.append(rect_pts(-0.2, -0.05, 0.4, 0.1))
    st.append(bez((-0.2, -0.05), (-0.42, -0.25), (-0.18, -0.5), (0, -0.62), 18) +
              bez((0, -0.62), (0.18, -0.5), (0.42, -0.25), (0.2, -0.05), 18))
    st.append([(0, -0.62), (0, -0.78)])
    st.append(circle_pts(0, -0.68, 0.025, n=8))
    # chhatris
    for x in (-0.38, 0.38):
        st.append(rect_pts(x - 0.06, -0.02, 0.12, 0.07))
        st.append(arc(x, -0.02, 0.07, 180, 360, 10, ry=0.09))
    # four minarets
    for x in (-0.9, -0.72, 0.72, 0.9):
        h = 0.95 if abs(x) > 0.8 else 0.85
        st.append([(x - 0.025, 0.62), (x - 0.02, 0.62 - h), (x + 0.02, 0.62 - h), (x + 0.025, 0.62)])
        st.append(arc(x, 0.62 - h, 0.045, 180, 360, 8, ry=0.06))
        for k in (0.3, 0.6):
            yy = 0.62 - h * k
            st.append([(x - 0.045, yy), (x + 0.045, yy)])
    return st


# ---------------------------------------------------------------- fort on a hill with rising saffron flag
class HillFort:
    def __init__(self, cx, base_y, s, t0, t_flag):
        self.cx, self.by, self.s, self.t0, self.tf = cx, base_y, s, t0, t_flag

    def draw(self, ctx, t, glow):
        s, cx, by = self.s, self.cx, self.by
        a = ep(t, self.t0, self.t0 + 1.5)
        if a <= 0:
            return
        # hill
        ctx.move_to(cx - 1.8 * s, by)
        ctx.curve_to(cx - 1.0 * s, by - 0.2 * s, cx - 0.7 * s, by - 0.75 * s, cx, by - 0.8 * s)
        ctx.curve_to(cx + 0.7 * s, by - 0.75 * s, cx + 1.0 * s, by - 0.2 * s, cx + 1.8 * s, by)
        ctx.close_path()
        if not glow:
            g = cairo.LinearGradient(0, by - 0.8 * s, 0, by)
            g.add_color_stop_rgba(0, 0.32, 0.24, 0.16, a)
            g.add_color_stop_rgba(1, 0.16, 0.12, 0.08, a)
            ctx.set_source(g); ctx.fill_preserve()
        ctx.set_source_rgba(*GOLD_HI, 0.5 * a); ctx.set_line_width(2); ctx.stroke()
        # walls with crenellations, drawn progressively
        p = ease(prog(t, self.t0 + 0.8, self.t0 + 3.5))
        top = by - 0.8 * s
        wall = []
        x0, x1 = cx - 0.7 * s, cx + 0.7 * s
        y0 = top - 0.05 * s
        h = 0.3 * s
        wall.append([(x0, y0 + 0.08 * s), (x0, y0 - h)])
        cr = []
        n = 12
        for i in range(n):
            xa = x0 + (x1 - x0) * i / n
            xb = x0 + (x1 - x0) * (i + 0.5) / n
            xc = x0 + (x1 - x0) * (i + 1) / n
            cr += [(xa, y0 - h), (xa, y0 - h - 0.05 * s), (xb, y0 - h - 0.05 * s), (xb, y0 - h), (xc, y0 - h)]
        wall.append(cr)
        wall.append([(x1, y0 - h), (x1, y0 + 0.08 * s)])
        for tx in (x0, x1):  # bastions
            wall.append(rect_pts(tx - 0.08 * s, y0 - h - 0.12 * s, 0.16 * s, h + 0.2 * s))
        wall.append([(cx - 0.1 * s, y0 + 0.08 * s)] + arc(cx, y0 - 0.1 * s, 0.1 * s, 180, 360, 10) + [(cx + 0.1 * s, y0 + 0.08 * s)])
        ctx.set_source_rgba(*GOLD_HI, a)
        ctx.set_line_width(4 if glow else 2.4)
        draw_strokes(ctx, wall, p)
        ctx.stroke()
        # flag pole + flag rising
        f = ease(prog(t, self.tf, self.tf + 2.0))
        if f > 0:
            px = cx
            ptop = y0 - h - 0.75 * s
            pbot = y0 - h - 0.05 * s
            ctx.set_source_rgba(*GOLD_HI, 1)
            ctx.set_line_width(3)
            ctx.move_to(px, pbot); ctx.line_to(px, ptop); ctx.stroke()
            fy = pbot - (pbot - ptop - 0.02 * s) * f
            fw, fh = 0.42 * s, 0.24 * s
            ctx.move_to(px, fy)
            for k in range(21):
                u = k / 20
                ctx.line_to(px + fw * u, fy + 0.03 * s * math.sin(u * 6 + t * 5) * u)
            for k in range(20, -1, -1):
                u = k / 20
                ctx.line_to(px + fw * u * (0.85 if k == 20 else 1), fy + fh * (1 - 0.5 * u) + 0.03 * s * math.sin(u * 6 + t * 5) * u)
            ctx.close_path()
            ctx.set_source_rgba(1.0, 0.55, 0.12, 0.95)
            ctx.fill()


# ---------------------------------------------------------------- arrow between two screen points (curved), progressive
class ScreenArrow:
    def __init__(self, p0, p1, t0, t1, col=(0.95, 0.45, 0.3), bend=0.25, width=5, dashed=False, t_out=None):
        self.p0, self.p1, self.t0, self.t1, self.col, self.bend, self.w, self.dashed, self.t_out = \
            p0, p1, t0, t1, col, bend, width, dashed, t_out

    def pts(self):
        (x0, y0), (x1, y1) = self.p0, self.p1
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        nx, ny = -(y1 - y0), (x1 - x0)
        cx, cy = mx + nx * self.bend, my + ny * self.bend
        return [((1 - u) ** 2 * x0 + 2 * (1 - u) * u * cx + u * u * x1, (1 - u) ** 2 * y0 + 2 * (1 - u) * u * cy + u * u * y1)
                for u in [i / 40 for i in range(41)]]

    def draw(self, ctx, t, glow):
        from .core import partial_polyline
        from .cine import point_at
        p = ease(prog(t, self.t0, self.t1))
        out = 1 - ep(t, self.t_out, self.t_out + 0.8) if self.t_out else 1
        if p <= 0 or out <= 0:
            return
        P = self.pts()
        ctx.set_source_rgba(*self.col, out)
        ctx.set_line_width(self.w * (1.8 if glow else 1))
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        if self.dashed:
            ctx.set_dash([14, 10])
        partial_polyline(ctx, P, p)
        ctx.stroke()
        ctx.set_dash([])
        tip, back = point_at(P, p), point_at(P, max(0, p - 0.03))
        ang = math.atan2(tip[1] - back[1], tip[0] - back[0])
        s = 22
        ctx.move_to(tip[0] + math.cos(ang) * s * 0.6, tip[1] + math.sin(ang) * s * 0.6)
        ctx.line_to(tip[0] + math.cos(ang + 2.5) * s, tip[1] + math.sin(ang + 2.5) * s)
        ctx.line_to(tip[0] + math.cos(ang - 2.5) * s, tip[1] + math.sin(ang - 2.5) * s)
        ctx.close_path(); ctx.fill()


# ---------------------------------------------------------------- soft glowing background (for spiritual scenes)
def soft_glow(cx=960, cy=480, r=700, col=(1.0, 0.75, 0.4), strength=0.22, t0=0.0):
    def f(ctx, t, glow):
        if glow:
            return
        a = ep(t, t0, t0 + 2.0) * strength * (0.85 + 0.15 * math.sin(t * 0.8))
        g = cairo.RadialGradient(cx, cy, 10, cx, cy, r)
        g.add_color_stop_rgba(0, *col, a)
        g.add_color_stop_rgba(1, *col, 0)
        ctx.set_source(g); ctx.paint()
    return f
