"""Ukiyo-e + 2.5D parallax sample: Samrat Ashoka (narration-synced)."""
import math
import os
import random
import subprocess
import sys

import cairo
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))
from engine.core import FPS, H, W, VideoWriter, ease, ease_out, ep, prog, txt, wrap  # noqa: E402
from engine.cine import timeline_bar  # noqa: E402
from engine.parallax import Plate, ink_wipe_mask, paper_overlay, to_surface  # noqa: E402
from engine.audio import SR, boom, mix_and_mux, place  # noqa: E402
from add_voice import VO, load, load_track  # noqa: E402

UK = os.path.join(ROOT, "out", "ukiyo")
DUR = 25.5
INK = (0.13, 0.09, 0.07)
VERM = (0.78, 0.16, 0.10)

# shots: (plate, t0, t1, zoom0, zoom1, pan0, pan1, dolly, sway)
SHOTS = [("ashoka2", 0.0, 6.9, 1.00, 1.10, (-40, 10), (30, -10), 0.10, (60, 0)),
         ("kalinga", 6.5, 14.2, 1.12, 1.00, (60, 0), (-60, 20), 0.14, (-80, 10)),
         ("ashoka2", 13.8, DUR, 1.16, 1.02, (120, -20), (40, 10), 0.10, (-50, 0))]
WIPES = [6.5, 13.8]           # transition start times (0.7s each)
TEXTS = [(1.2, "h", "Samrat Ashoka (~268–232 BCE)"),
         (6.8, "b", "Kalinga yuddh (~261 BCE) ke khoon-kharabe ke baad yuddh chhoda"),
         (14.3, "b", "Dhamma: ahimsa, sahishnuta"),
         (19.5, "b", "Sarnath ka Singh Stambh = aaj ka Rashtriya Chinh")]
FLASH = 6.8
from engine.cine import Icon, xform  # noqa: E402
from engine import icons as _ic  # noqa: E402
LION = Icon(xform(_ic.lion_capital(), 1500, 470, 360), 19.5, 23.5, color=(1.0, 0.85, 0.45), width=4.0)


def shot_frame(plates, s, t):
    name, t0, t1, z0, z1, p0, p1, dl, sw = s
    u = ease(prog(t, t0, t1))
    z = z0 + (z1 - z0) * u
    pan = (p0[0] + (p1[0] - p0[0]) * u, p0[1] + (p1[1] - p0[1]) * u)
    sway = (sw[0] * (u - 0.5) * 2, sw[1] * (u - 0.5) * 2)
    return plates[name].render(zoom=z, pan=pan, dolly=dl * u, sway=sway).astype(np.float32)


def card(ctx, t):
    """Paper text card bottom-left, ukiyo-e style (cream, ink border, red seal)."""
    shown = [x for x in TEXTS if t >= x[0] - 0.01]
    if not shown:
        return
    head = [x for x in shown if x[1] == "h"]
    body = [x for x in shown if x[1] == "b"][-1:]
    lines = []
    if head:
        lines.append(("h", head[0][2], head[0][0]))
    for b in body:
        for i, l in enumerate(wrap(b[2], "Montserrat", 38, 500, 760)):
            lines.append(("b", l, b[0]))
    from engine.core import text_width
    w = 120 + max(text_width(l, "Cinzel" if k == "h" else "Montserrat", 50 if k == "h" else 38, 800 if k == "h" else 500)
                  for k, l, _ in lines)
    x0, y0 = 90, 690
    h = 40 + sum(70 if k == "h" else 52 for k, _, _ in lines)
    y0 = 980 - h
    a = ep(t, 0.9, 1.6)
    ctx.save()
    ctx.translate(0, 20 * (1 - a))
    ctx.rectangle(x0, y0, w, h)
    ctx.set_source_rgba(0.95, 0.90, 0.78, 0.92 * a); ctx.fill_preserve()
    ctx.set_source_rgba(*INK, a); ctx.set_line_width(4); ctx.stroke()
    ctx.rectangle(x0 + 8, y0 + 8, w - 16, h - 16); ctx.set_line_width(1.2); ctx.stroke()
    # red seal
    ctx.rectangle(x0 + w - 70, y0 + 18, 48, 48); ctx.set_source_rgba(*VERM, a); ctx.fill()
    txt("印", "FreeSerif", 34, "#F3E9D2", 700).draw(ctx, x0 + w - 46, y0 + 20, a, anchor="c") if False else None
    txt("A", "Cinzel", 30, "#F3E9D2", 800).draw(ctx, x0 + w - 46, y0 + 24, a, anchor="c")
    y = y0 + 22
    for k, l, t0 in lines:
        la = ep(t, t0, t0 + 0.7) * a
        if k == "h":
            txt(l, "Cinzel", 50, "#7A1E12", 800).draw(ctx, x0 + 32, y + 12 * (1 - la), la)
            y += 70
        else:
            txt(l, "Montserrat", 38, "#2B1D12", 500).draw(ctx, x0 + 32, y + 12 * (1 - la), la)
            y += 52
    ctx.restore()


def embers(ctx, t, rnd_state=[None]):
    if rnd_state[0] is None:
        r = random.Random(9)
        rnd_state[0] = [(r.random(), r.random(), r.uniform(0.5, 1.5), r.uniform(1.5, 4.5), r.random()) for _ in range(90)]
    hot = ep(t, 6.5, 7.5) * (1 - ep(t, 13.0, 14.0))
    for (px, py, sp, sz, ph) in rnd_state[0]:
        x = (px * W + 25 * t * sp + 40 * math.sin(t * 0.7 + ph * 9)) % W
        y = (py * H - (30 + 60 * hot) * t * sp) % H
        a = 0.35 + 0.35 * math.sin(t * 2 + ph * 7)
        if hot > 0.05:
            ctx.set_source_rgba(1.0, 0.45 + 0.3 * ph, 0.15, a * hot)
        else:
            ctx.set_source_rgba(1.0, 0.95, 0.85, a * 0.6)
        ctx.arc(x, y, sz * (1.4 if hot > 0.05 else 1), 0, 2 * math.pi); ctx.fill()


def frame(plates, t):
    # pick shots active at t (overlap during wipe)
    act = [s for s in SHOTS if s[1] - 0.01 <= t <= s[2] + 0.01]
    img = shot_frame(plates, act[0], t)
    for wi, tw in enumerate(WIPES):
        if tw <= t <= tw + 0.7 and len(act) > 1:
            m = ink_wipe_mask(ease(prog(t, tw, tw + 0.7)), seed=4 + wi)[..., None]
            img = img * (1 - m) + shot_frame(plates, act[1], t) * m
            # ink edge darkening
            edge = (m * (1 - m) * 4)
            img *= (1 - 0.6 * edge)
    # Kalinga: red grade + shake
    fl = math.exp(-max(0, t - FLASH) * 1.6) * (t >= FLASH)
    red = ep(t, 6.6, 7.4) * (1 - ep(t, 13.2, 14.0))
    if red > 0:
        img[..., 2] = img[..., 2] * (1 + 0.15 * red)
        img[..., 0:2] *= (1 - 0.18 * red)
    if fl > 0.01:
        img = img * (1 - 0.5 * fl) + np.array([30, 30, 230, 255], np.float32) * 0.5 * fl
        sh = int(14 * fl * math.sin(t * 90))
        img = np.roll(img, sh, axis=1)
    img *= paper_overlay()
    out = np.clip(img, 0, 255).astype(np.uint8)
    out[..., 3] = 255
    surf = to_surface(out)
    ctx = cairo.Context(surf)
    embers(ctx, t)
    # bottom band for timeline legibility
    g = cairo.LinearGradient(0, 960, 0, H)
    g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, 0.75)
    ctx.set_source(g); ctx.rectangle(0, 960, W, H - 960); ctx.fill()
    card(ctx, t)
    timeline_bar(ctx, -268, -321, t)
    fa = 1 - min(prog(t, 0, 0.5), 1 - prog(t, DUR - 0.6, DUR))
    if fa > 0:
        ctx.set_source_rgba(0, 0, 0, fa); ctx.paint()
    return surf


def whoosh(dur=0.9):
    n = int(dur * SR)
    rng = np.random.default_rng(5)
    x = rng.normal(0, 1, n)
    y = np.zeros(n)
    acc = 0.0
    for i in range(n):
        u = i / n
        a = 0.02 + 0.25 * math.sin(math.pi * u)
        acc += a * (x[i] - acc)
        y[i] = acc
    env = np.sin(np.pi * np.linspace(0, 1, n)) ** 2
    return y * env / (np.max(np.abs(y * env)) + 1e-9)


if __name__ == "__main__":
    plates = {s[0]: Plate(os.path.join(UK, s[0] + ".png"), tint=(s[0] != "kalinga")) for s in SHOTS}
    vid = os.path.join(UK, "ukiyo_ashoka_video.mp4")
    vw = VideoWriter(vid)
    for f in range(int(DUR * FPS)):
        vw.write(frame(plates, f / FPS))
    vw.close()
    voice = np.zeros(int(DUR * SR))
    v = load(os.path.join(VO, "el_03.mp3"), 30.68, 51.38)
    place(voice, v / (np.max(np.abs(v)) + 1e-9) * 0.9, 1.0)
    music = load_track("Lightless_Dawn", 0, DUR)
    music = music / (np.max(np.abs(music)) + 1e-9)
    sfx = np.zeros(len(voice))
    for tw in WIPES:
        place(sfx, whoosh() * 0.5, tw - 0.15)
    place(sfx, boom() * 0.8, FLASH)
    music = music[: len(voice)] + sfx * 3.0
    mix_and_mux(vid, os.path.join(UK, "SAMPLE_ukiyo_ashoka.mp4"), DUR, voice, music, music_db=-15, voice_db=-1,
                duck_depth=0.75)
    print("done")
