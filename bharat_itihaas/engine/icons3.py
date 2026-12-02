"""Icons for Adhyay 3-4 (layers drawn in screen space)."""
import math
import random

import cairo

from .cine import BODY_FONT, CREAM, GOLD_HI, HEAD_FONT, SAFFRON, circle_pts, draw_strokes, rect_pts, rgb
from .core import clamp, ease, ease_back, ease_out, ep, prog, txt
from .icons import arc, bez

TRI = [(1.0, 0.6, 0.2), (0.97, 0.95, 0.9), (0.07, 0.53, 0.03)]


def poly(ctx, pts):
    ctx.move_to(*pts[0])
    for q in pts[1:]:
        ctx.line_to(*q)
    ctx.close_path()


# ---------------------------------------------------------------- treasure chest with pouring coins
class CoinChest:
    def __init__(self, cx, cy, s, t0, t_pour, t_end=None):
        self.cx, self.cy, self.s, self.t0, self.tp = cx, cy, s, t0, t_pour
        self.te = t_end or t_pour + 8
        rnd = random.Random(3)
        self.coins = [(rnd.uniform(-0.25, 0.25), rnd.uniform(0, 1), rnd.uniform(0.6, 1.4), rnd.uniform(0, 6.28))
                      for _ in range(60)]
        self.pile = []

    def draw(self, ctx, t, glow):
        s, cx, cy = self.s, self.cx, self.cy
        a = ep(t, self.t0, self.t0 + 1.0)
        if a <= 0:
            return
        # pile grows
        pf = ease(prog(t, self.tp + 0.5, self.te))
        if pf > 0:
            ctx.move_to(cx - 1.4 * s, cy + 0.9 * s)
            ctx.curve_to(cx - 0.8 * s, cy + (0.9 - 0.35 * pf) * s, cx + 0.8 * s, cy + (0.9 - 0.35 * pf) * s, cx + 1.4 * s,
                         cy + 0.9 * s)
            ctx.close_path()
            ctx.set_source_rgba(1.0, 0.78, 0.3, (0.5 if glow else 0.85) * a)
            ctx.fill()
        # chest body
        body = rect_pts(cx - 0.6 * s, cy - 0.1 * s, 1.2 * s, 0.6 * s)
        if not glow:
            poly(ctx, body[:-1]); ctx.set_source_rgba(0.45, 0.26, 0.12, a); ctx.fill()
        ctx.set_source_rgba(*GOLD_HI, a); ctx.set_line_width(4 if glow else 2.5)
        poly(ctx, body[:-1]); ctx.stroke()
        for x in (-0.35, 0.35):
            ctx.move_to(cx + x * s, cy - 0.1 * s); ctx.line_to(cx + x * s, cy + 0.5 * s); ctx.stroke()
        # lid opens (tilted)
        lo = ease(prog(t, self.t0 + 1.0, self.tp))
        ctx.save()
        ctx.translate(cx + 0.6 * s, cy - 0.1 * s)
        ctx.rotate(-1.1 * lo)
        lid = [(-1.2 * s, 0), (0, 0), (0, -0.22 * s), (-1.2 * s, -0.22 * s)]
        if not glow:
            poly(ctx, lid); ctx.set_source_rgba(0.5, 0.3, 0.14, a); ctx.fill()
        poly(ctx, lid); ctx.set_source_rgba(*GOLD_HI, a); ctx.stroke()
        ctx.restore()
        # glow from inside
        if lo > 0.3 and not glow:
            g = cairo.RadialGradient(cx, cy - 0.1 * s, 5, cx, cy - 0.1 * s, 0.9 * s)
            g.add_color_stop_rgba(0, 1, 0.85, 0.4, 0.5 * lo * a)
            g.add_color_stop_rgba(1, 1, 0.85, 0.4, 0)
            ctx.set_source(g); ctx.arc(cx, cy - 0.1 * s, 0.9 * s, 0, 2 * math.pi); ctx.fill()
        # coins pour out (fountain then fall)
        if t > self.tp:
            for (dx, ph, sp, rot) in self.coins:
                u = ((t - self.tp) * 0.55 * sp + ph) % 1.0
                if t - self.tp < ph / (0.55 * sp):
                    continue
                if t > self.te:
                    continue
                x = cx + dx * s + (dx * 4) * s * u
                y = cy - 0.2 * s - 0.9 * s * math.sin(math.pi * u) * 0.7 + 1.0 * s * u * u
                w = 0.09 * s * abs(math.cos(rot + t * 6))
                ctx.save(); ctx.translate(x, y); ctx.scale(max(w, 0.02 * s), 0.09 * s)
                ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore()
                ctx.set_source_rgba(1, 0.82, 0.35, a)
                ctx.fill()


# ---------------------------------------------------------------- steam train moving across
class Train:
    def __init__(self, y, t0, t1, x0=900, x1=1900, s=1.0, label=None):
        self.y, self.t0, self.t1, self.x0, self.x1, self.s, self.label = y, t0, t1, x0, x1, s, label

    def draw(self, ctx, t, glow):
        a = ep(t, self.t0 - 0.5, self.t0 + 0.5)
        if a <= 0:
            return
        p = ease_out(prog(t, self.t0, self.t1))
        x = self.x0 + (self.x1 - self.x0) * p
        s = self.s
        y = self.y
        # rails
        ctx.set_source_rgba(*GOLD_HI, 0.5 * a)
        ctx.set_line_width(2)
        ctx.move_to(self.x0 - 300, y + 26 * s); ctx.line_to(self.x1 + 100, y + 26 * s); ctx.stroke()
        for k in range(int((self.x1 - self.x0 + 400) / 30)):
            xx = self.x0 - 300 + k * 30
            ctx.move_to(xx, y + 22 * s); ctx.line_to(xx + 10, y + 32 * s)
        ctx.stroke()
        ctx.set_source_rgba(*GOLD_HI, a)
        # engine
        parts = [rect_pts(x - 90 * s, y - 40 * s, 90 * s, 50 * s), rect_pts(x - 40 * s, y - 75 * s, 40 * s, 35 * s),
                 rect_pts(x - 80 * s, y - 70 * s, 14 * s, 30 * s)]
        for c in range(2):
            cx0 = x - 110 * s - c * 100 * s
            parts.append(rect_pts(cx0 - 85 * s, y - 45 * s, 85 * s, 55 * s))
        for pp in parts:
            poly(ctx, pp[:-1])
            if not glow:
                ctx.set_source_rgba(0.35, 0.22, 0.12, a); ctx.fill_preserve()
            ctx.set_source_rgba(*GOLD_HI, a); ctx.set_line_width(2.4 if not glow else 4); ctx.stroke()
        for wx in [x - 70 * s, x - 25 * s] + [x - 110 * s - c * 100 * s - k * 55 * s for c in range(2) for k in (0.25, 1.2)]:
            ctx.arc(wx, y + 14 * s, 11 * s, 0, 2 * math.pi)
            ctx.set_source_rgba(*GOLD_HI, a); ctx.stroke()
        # smoke puffs
        if not glow:
            for k in range(6):
                ph = (t * 0.8 + k / 6) % 1
                ctx.arc(x - 73 * s - 60 * ph * s * 3, y - 80 * s - 70 * ph * s, (8 + 26 * ph) * s, 0, 2 * math.pi)
                ctx.set_source_rgba(0.85, 0.8, 0.7, 0.35 * (1 - ph) * a * (p < 1 or 1)); ctx.fill()
            if self.label:
                la = ep(t, self.t0 + 0.8, self.t0 + 1.8)
                txt(self.label, BODY_FONT, 28, SAFFRON, 600).draw(ctx, (self.x0 + self.x1) / 2 - 100, y + 50 * s, la,
                                                                  anchor="c")


# ---------------------------------------------------------------- Jallianwala: plain wall with one narrow gate (no gore)
class WallGate:
    def __init__(self, x0, x1, y, h, t0, t1):
        self.x0, self.x1, self.y, self.h, self.t0, self.t1 = x0, x1, y, h, t0, t1

    def draw(self, ctx, t, glow):
        p = ease(prog(t, self.t0, self.t1))
        if p <= 0:
            return
        gx = self.x0 + (self.x1 - self.x0) * 0.62
        gw = 46
        rows = 9
        bh = self.h / rows
        for r in range(rows):
            if r / rows > p:
                break
            yy = self.y - (r + 1) * bh
            off = 0 if r % 2 == 0 else 40
            x = self.x0 - off
            while x < self.x1:
                xa, xb = max(x, self.x0), min(x + 80, self.x1)
                if not (xb > gx and xa < gx + gw) or r >= rows - 1:
                    if xb - xa > 4:
                        ctx.rectangle(xa + 2, yy + 2, xb - xa - 4, bh - 4)
                        if not glow:
                            ctx.set_source_rgba(0.42, 0.18, 0.13, 0.9); ctx.fill_preserve()
                        ctx.set_source_rgba(0.95, 0.5, 0.4, 0.5); ctx.set_line_width(1.2); ctx.stroke()
                else:
                    # pieces left/right of the gate
                    for (ua, ub) in ((xa, min(xb, gx)), (max(xa, gx + gw), xb)):
                        if ub - ua > 4:
                            ctx.rectangle(ua + 2, yy + 2, ub - ua - 4, bh - 4)
                            if not glow:
                                ctx.set_source_rgba(0.42, 0.18, 0.13, 0.9); ctx.fill_preserve()
                            ctx.set_source_rgba(0.95, 0.5, 0.4, 0.5); ctx.stroke()
                x += 80
        ga = ep(t, self.t1 - 0.5, self.t1 + 1.0)
        if ga > 0:
            ctx.set_source_rgba(0.95, 0.55, 0.4, ga)
            ctx.set_line_width(3 if not glow else 5)
            ctx.rectangle(gx, self.y - self.h + bh, gw, self.h - bh); ctx.stroke()


def red_tint(strength=0.28, t0=0.0):
    def f(ctx, t, glow):
        if glow:
            return
        a = ep(t, t0, t0 + 2.0) * strength
        ctx.set_source_rgba(0.45, 0.04, 0.03, a); ctx.paint()
    return f


# ---------------------------------------------------------------- three silhouettes (busts) + date
class ThreeBusts:
    def __init__(self, cx, cy, s, t0, date=None, t_date=None):
        self.cx, self.cy, self.s, self.t0, self.date, self.td = cx, cy, s, t0, date, t_date

    def draw(self, ctx, t, glow):
        s = self.s
        for i, dx in enumerate((-1.1, 0, 1.1)):
            a = ep(t, self.t0 + 0.5 * i, self.t0 + 0.5 * i + 1.2)
            if a <= 0:
                continue
            x = self.cx + dx * s
            y = self.cy + (0.08 * s if i != 1 else 0)
            ctx.arc(x, y - 0.55 * s, 0.28 * s, 0, 2 * math.pi)
            ctx.new_sub_path()
            ctx.move_to(x - 0.5 * s, y + 0.45 * s)
            ctx.curve_to(x - 0.5 * s, y - 0.1 * s, x - 0.25 * s, y - 0.22 * s, x, y - 0.22 * s)
            ctx.curve_to(x + 0.25 * s, y - 0.22 * s, x + 0.5 * s, y - 0.1 * s, x + 0.5 * s, y + 0.45 * s)
            ctx.close_path()
            if not glow:
                ctx.set_source_rgba(0.12, 0.08, 0.05, a); ctx.fill_preserve()
            ctx.set_source_rgba(*GOLD_HI, a); ctx.set_line_width(3 if not glow else 6); ctx.stroke()
            if i == 1 and not glow:
                # hat brim of the centre figure
                ctx.save(); ctx.translate(x, y - 0.75 * s); ctx.scale(0.42 * s, 0.07 * s)
                ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore()
                ctx.set_source_rgba(*GOLD_HI, a); ctx.fill()
        if self.date and not glow:
            da = ep(t, self.td, self.td + 1.0)
            txt(self.date, HEAD_FONT, 54, SAFFRON, 700).draw(ctx, self.cx, self.cy + 0.65 * s, da, anchor="c")


# ---------------------------------------------------------------- marching formation + flag
class March:
    def __init__(self, cx, base_y, t0, rows=3, cols=7, flag=True):
        self.cx, self.by, self.t0, self.rows, self.cols, self.flag = cx, base_y, t0, rows, cols, flag

    def draw(self, ctx, t, glow):
        a = ep(t, self.t0, self.t0 + 1.2)
        if a <= 0:
            return
        step = (t * 2.2) % 2
        for r in range(self.rows):
            sc = 0.75 + 0.15 * r
            yy = self.by - (self.rows - 1 - r) * 55 + 0
            for c in range(self.cols):
                x = self.cx + (c - self.cols / 2) * 70 * sc + 20 * math.sin(t * 0.5) + r * 18
                h = 70 * sc
                leg = 10 * sc * math.sin(math.pi * step + c)
                ctx.set_source_rgba(*GOLD_HI, a * (0.55 + 0.15 * r) * (0.7 if glow else 1))
                ctx.arc(x, yy - h, 8 * sc, 0, 2 * math.pi); ctx.fill()
                ctx.set_line_width(5 * sc); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
                ctx.move_to(x, yy - h + 8 * sc); ctx.line_to(x, yy - h * 0.45)
                ctx.move_to(x, yy - h * 0.45); ctx.line_to(x - leg, yy)
                ctx.move_to(x, yy - h * 0.45); ctx.line_to(x + leg, yy)
                ctx.move_to(x, yy - h * 0.8); ctx.line_to(x + 12 * sc, yy - h * 0.5)
                ctx.move_to(x + 4 * sc, yy - h * 0.85); ctx.line_to(x + 4 * sc, yy - h * 1.35)  # rifle
                ctx.stroke()
        if self.flag:
            fx, fy = self.cx - 40, self.by - 380
            ctx.set_source_rgba(*GOLD_HI, a); ctx.set_line_width(4)
            ctx.move_to(fx, self.by - 120); ctx.line_to(fx, fy); ctx.stroke()
            for i, col in enumerate(TRI):
                ctx.move_to(fx, fy + i * 34)
                for k in range(21):
                    u = k / 20
                    ctx.line_to(fx + 200 * u, fy + i * 34 + 6 * math.sin(u * 6 - t * 4) * u)
                for k in range(20, -1, -1):
                    u = k / 20
                    ctx.line_to(fx + 200 * u, fy + (i + 1) * 34 + 6 * math.sin(u * 6 - t * 4) * u)
                ctx.close_path()
                ctx.set_source_rgba(*col, a * (0.5 if glow else 0.95)); ctx.fill()


# ---------------------------------------------------------------- fireworks burst in tricolour
def tricolour_burst(ctx, t, glow, x, y, t0):
    if t < t0:
        return
    u = t - t0
    rnd = random.Random(11)
    for k in range(90):
        ang = rnd.uniform(0, 2 * math.pi)
        sp = rnd.uniform(120, 420)
        col = TRI[k % 3]
        r = sp * (1 - math.exp(-u * 2.2))
        px, py = x + r * math.cos(ang), y + r * math.sin(ang) + 40 * u * u
        al = max(0, 1 - u / 3.5)
        ctx.arc(px, py, 4 if not glow else 7, 0, 2 * math.pi)
        ctx.set_source_rgba(*col, al)
        ctx.fill()


class TricolourSweep:
    """Three diagonal bands sweep across the screen and settle as a thin strip."""

    def __init__(self, t0=0.3, t1=2.5):
        self.t0, self.t1 = t0, t1

    def draw(self, ctx, t, glow):
        p = ease(prog(t, self.t0, self.t1))
        if p <= 0:
            return
        out = 1 - 0.75 * ep(t, self.t1, self.t1 + 1.5)
        for i, col in enumerate(TRI):
            off = (p * 2600) - 700 - i * 160
            ctx.save()
            ctx.translate(off, 0)
            ctx.rotate(-0.35)
            ctx.rectangle(-150, -400, 150, 2200)
            ctx.restore()
            ctx.set_source_rgba(*col, 0.32 * out * (0.6 if glow else 1))
            ctx.fill()


# ---------------------------------------------------------------- open book with turning pages
class OpenBook:
    def __init__(self, cx, cy, s, t0, flips=4, t_flip=None):
        self.cx, self.cy, self.s, self.t0, self.flips = cx, cy, s, t0, flips
        self.tf = t_flip or t0 + 1.5

    def draw(self, ctx, t, glow):
        a = ep(t, self.t0, self.t0 + 1.0)
        if a <= 0:
            return
        s, cx, cy = self.s, self.cx, self.cy

        def page(side, lift=0.0):
            # side -1 left, +1 right ; lift 0..1 rotates page around spine (perspective squash)
            w = s * math.cos(lift * math.pi)
            yb = cy + 0.6 * s
            yt = cy - 0.6 * s
            pts = [(cx, yt + 0.05 * s), (cx + side * w, yt - 0.05 * s * (1 - abs(math.cos(lift * math.pi)))),
                   (cx + side * w, yb), (cx, yb + 0.06 * s)]
            return pts
        for side in (-1, 1):
            pts = page(side)
            poly(ctx, pts)
            if not glow:
                ctx.set_source_rgba(0.93, 0.86, 0.7, 0.92 * a); ctx.fill_preserve()
            ctx.set_source_rgba(*GOLD_HI, a); ctx.set_line_width(2.5 if not glow else 4); ctx.stroke()
            if not glow:
                ctx.set_source_rgba(0.35, 0.25, 0.15, 0.55 * a); ctx.set_line_width(2)
                for k in range(9):
                    yy = cy - 0.45 * s + k * 0.11 * s
                    ctx.move_to(cx + side * 0.12 * s, yy); ctx.line_to(cx + side * (0.85 - 0.1 * (k % 3 == 2)) * s, yy)
                ctx.stroke()
        # flipping page
        for k in range(self.flips):
            ts = self.tf + k * 2.2
            f = ease(prog(t, ts, ts + 1.2))
            if 0 < f < 1:
                side = 1 if f < 0.5 else -1
                lift = f if f < 0.5 else 1 - f
                pts = page(side, lift)
                poly(ctx, pts)
                if not glow:
                    ctx.set_source_rgba(0.98, 0.92, 0.78, a); ctx.fill_preserve()
                ctx.set_source_rgba(*GOLD_HI, a); ctx.stroke()


# ---------------------------------------------------------------- wheat stalks growing
class Wheat:
    def __init__(self, cx, base_y, n, t0, t1, spread=520, height=420):
        rnd = random.Random(8)
        self.stalks = [(cx + (i - n / 2) * spread / n + rnd.uniform(-10, 10), rnd.uniform(0.75, 1.0) * height,
                        rnd.uniform(-0.15, 0.15), rnd.uniform(0, 0.8)) for i in range(n)]
        self.by, self.t0, self.t1 = base_y, t0, t1

    def draw(self, ctx, t, glow):
        for (x, h, lean, dl) in self.stalks:
            p = ease_out(prog(t, self.t0 + dl, self.t1 + dl))
            if p <= 0:
                continue
            sway = 0.03 * math.sin(t * 1.5 + x * 0.01)
            tx = x + (lean + sway) * h * p
            ty = self.by - h * p
            ctx.set_source_rgba(*GOLD_HI, 0.9)
            ctx.set_line_width(3 if not glow else 5)
            ctx.move_to(x, self.by); ctx.curve_to(x, self.by - h * p * 0.5, tx, ty + h * 0.2 * p, tx, ty); ctx.stroke()
            g = ep(t, self.t1 + dl - 0.6, self.t1 + dl + 0.6)
            if g > 0:
                for k in range(7):
                    gy = ty + k * 16
                    for sd in (-1, 1):
                        ctx.save(); ctx.translate(tx + sd * 7, gy); ctx.rotate(sd * 0.5); ctx.scale(6 * g, 11 * g)
                        ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore()
                        ctx.set_source_rgba(1.0, 0.8, 0.35, 0.95 if not glow else 0.6); ctx.fill()
                ctx.move_to(tx, ty); ctx.line_to(tx + 4, ty - 40 * g); ctx.set_line_width(1.5); ctx.stroke()


# ---------------------------------------------------------------- laptop + rocket
class Laptop:
    def __init__(self, cx, cy, s, t0):
        self.cx, self.cy, self.s, self.t0 = cx, cy, s, t0

    def draw(self, ctx, t, glow):
        a = ep(t, self.t0, self.t0 + 1.0)
        if a <= 0:
            return
        s, cx, cy = self.s, self.cx, self.cy
        op = ease_back(prog(t, self.t0, self.t0 + 1.2))
        scr = [(cx - 0.8 * s, cy), (cx + 0.8 * s, cy), (cx + 0.8 * s, cy - 1.0 * s * op), (cx - 0.8 * s, cy - 1.0 * s * op)]
        poly(ctx, scr)
        if not glow:
            g = cairo.LinearGradient(0, cy - s, 0, cy)
            g.add_color_stop_rgba(0, 0.12, 0.3, 0.35, a); g.add_color_stop_rgba(1, 0.05, 0.12, 0.15, a)
            ctx.set_source(g); ctx.fill_preserve()
        ctx.set_source_rgba(*GOLD_HI, a); ctx.set_line_width(3 if not glow else 5); ctx.stroke()
        base = [(cx - 0.95 * s, cy), (cx + 0.95 * s, cy), (cx + 1.05 * s, cy + 0.12 * s), (cx - 1.05 * s, cy + 0.12 * s)]
        poly(ctx, base); ctx.stroke()
        if not glow and op > 0.9:
            ctx.set_source_rgba(0.4, 0.9, 0.85, 0.8 * a); ctx.set_line_width(2)
            for k in range(6):
                L = (0.3 + 0.9 * ((k * 37) % 10) / 10) * s * min(1, max(0, (t - self.t0 - 1.2 - k * 0.3)))
                ctx.move_to(cx - 0.65 * s, cy - 0.85 * s + k * 0.13 * s); ctx.line_to(cx - 0.65 * s + L, cy - 0.85 * s + k * 0.13 * s)
            ctx.stroke()


def draw_rocket(ctx, x, y, s, ang=0.0, flame=1.0, t=0.0, glow=False, alpha=1.0):
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang); ctx.scale(s, s)
    body = bez((0, -1.0), (0.35, -0.7), (0.3, 0.2), (0.25, 0.6), 12) + [(-0.25, 0.6)] + \
        bez((-0.25, 0.6), (-0.3, 0.2), (-0.35, -0.7), (0, -1.0), 12)
    poly(ctx, body)
    if not glow:
        ctx.set_source_rgba(0.95, 0.92, 0.85, alpha); ctx.fill_preserve()
    ctx.set_source_rgba(*GOLD_HI, alpha); ctx.set_line_width(0.05); ctx.stroke()
    for sd in (-1, 1):
        poly(ctx, [(sd * 0.25, 0.25), (sd * 0.55, 0.75), (sd * 0.25, 0.6)])
        ctx.set_source_rgba(1.0, 0.6, 0.2, alpha); ctx.fill()
    ctx.arc(0, -0.35, 0.12, 0, 2 * math.pi); ctx.set_source_rgba(0.2, 0.5, 0.6, alpha); ctx.fill()
    if flame > 0:
        fl = flame * (0.8 + 0.2 * math.sin(t * 40))
        poly(ctx, [(-0.18, 0.62), (0, 0.62 + 1.1 * fl), (0.18, 0.62)])
        ctx.set_source_rgba(1.0, 0.75, 0.25, 0.95 * alpha); ctx.fill()
    ctx.restore()


class RocketLaunch:
    """Rocket lifts off from bottom, then a Moon and a Mars orbit appear."""

    def __init__(self, cx, base_y, t0, t_moon, t_mars, t_land=None):
        self.cx, self.by, self.t0, self.tm, self.tr, self.tl = cx, base_y, t0, t_moon, t_mars, t_land

    def draw(self, ctx, t, glow):
        p = ease(prog(t, self.t0, self.t0 + 4.0))
        a = ep(t, self.t0 - 0.8, self.t0)
        if a > 0 and p < 1:
            y = self.by - 700 * p * p
            draw_rocket(ctx, self.cx, y, 70, flame=min(1, p * 5 + 0.2), t=t, glow=glow, alpha=a * (1 - prog(t, self.t0 + 3, self.t0 + 4)))
            if not glow:
                for k in range(10):
                    ph = (t * 1.3 + k / 10) % 1
                    ctx.arc(self.cx + 40 * math.sin(k * 2.1) * ph, y + 60 + 140 * ph, 10 + 30 * ph, 0, 2 * math.pi)
                    ctx.set_source_rgba(0.9, 0.85, 0.8, 0.3 * (1 - ph) * a); ctx.fill()
        # moon
        ma = ep(t, self.tm, self.tm + 1.0)
        mx, my = self.cx - 170, 360
        if ma > 0:
            ctx.arc(mx, my, 120, 0, 2 * math.pi)
            if not glow:
                g = cairo.RadialGradient(mx - 40, my - 40, 10, mx, my, 120)
                g.add_color_stop_rgba(0, 0.95, 0.93, 0.88, ma); g.add_color_stop_rgba(1, 0.55, 0.53, 0.5, ma)
                ctx.set_source(g); ctx.fill()
                for (cxr, cyr, rr) in [(-30, -20, 18), (35, 30, 14), (20, -50, 10), (-50, 45, 12)]:
                    ctx.arc(mx + cxr, my + cyr, rr, 0, 2 * math.pi); ctx.set_source_rgba(0.5, 0.48, 0.45, 0.6 * ma); ctx.fill()
            else:
                ctx.set_source_rgba(0.9, 0.9, 0.85, 0.12 * ma); ctx.fill()
            # orbiting craft
            ang = (t - self.tm) * 1.4
            ctx.save(); ctx.translate(mx, my); ctx.scale(1, 0.35)
            ctx.arc(0, 0, 175, 0, 2 * math.pi); ctx.restore()
            ctx.set_source_rgba(*GOLD_HI, 0.5 * ma); ctx.set_line_width(1.5); ctx.stroke()
            ctx.arc(mx + 175 * math.cos(ang), my + 61 * math.sin(ang), 6, 0, 2 * math.pi)
            ctx.set_source_rgba(*GOLD_HI, ma); ctx.fill()
            if self.tl and t > self.tl:
                la = ep(t, self.tl, self.tl + 0.8)
                sx, sy = mx + 10, my + 108
                ctx.arc(sx, sy, 7 + 20 * ((t * 0.8) % 1), 0, 2 * math.pi)
                ctx.set_source_rgba(1.0, 0.6, 0.2, la * (1 - (t * 0.8) % 1)); ctx.set_line_width(2); ctx.stroke()
                ctx.arc(sx, sy, 6, 0, 2 * math.pi); ctx.set_source_rgba(1.0, 0.6, 0.2, la); ctx.fill()
        # mars
        ra = ep(t, self.tr, self.tr + 1.0)
        rx, ry = self.cx + 230, 560
        if ra > 0:
            ctx.arc(rx, ry, 80, 0, 2 * math.pi)
            if not glow:
                g = cairo.RadialGradient(rx - 25, ry - 25, 5, rx, ry, 80)
                g.add_color_stop_rgba(0, 0.95, 0.5, 0.3, ra); g.add_color_stop_rgba(1, 0.55, 0.2, 0.1, ra)
                ctx.set_source(g); ctx.fill()
            else:
                ctx.set_source_rgba(0.9, 0.4, 0.2, 0.4 * ra); ctx.fill()
            ang = (t - self.tr) * 1.1
            ctx.save(); ctx.translate(rx, ry); ctx.rotate(-0.3); ctx.scale(1, 0.45)
            ctx.arc(0, 0, 130, 0, 2 * math.pi); ctx.restore()
            ctx.set_source_rgba(*GOLD_HI, 0.5 * ra); ctx.set_line_width(1.5); ctx.stroke()
            ox, oy = 130 * math.cos(ang), 58 * math.sin(ang)
            c, s_ = math.cos(-0.3), math.sin(-0.3)
            ctx.arc(rx + ox * c - oy * s_, ry + ox * s_ + oy * c, 6, 0, 2 * math.pi)
            ctx.set_source_rgba(*GOLD_HI, ra); ctx.fill()


# ---------------------------------------------------------------- converging dots (princely states merging)
class Converge:
    def __init__(self, targets, t0, t1, seed=4, spread=900, color=GOLD_HI):
        rnd = random.Random(seed)
        self.items = [((rnd.uniform(-1, 1) * spread + 960, rnd.uniform(-1, 1) * spread * 0.6 + 540), tg,
                       rnd.uniform(0, 0.35)) for tg in targets]
        self.t0, self.t1, self.col = t0, t1, color

    def draw(self, ctx, t, glow):
        for (sx, sy), (tx, ty), dl in self.items:
            p = ease(prog(t, self.t0 + dl * (self.t1 - self.t0), self.t1))
            a = ep(t, self.t0 - 0.6, self.t0)
            if a <= 0:
                continue
            x, y = sx + (tx - sx) * p, sy + (ty - sy) * p
            ctx.arc(x, y, 4.5 if not glow else 6, 0, 2 * math.pi)
            ctx.set_source_rgba(*self.col, a * (1 - 0.6 * ep(t, self.t1 + 0.5, self.t1 + 2.0)))
            ctx.fill()
