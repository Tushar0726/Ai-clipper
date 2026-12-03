"""HOOK — cold open before the main title (timed to ElevenLabs hook narration at 0.9x)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from engine.cine import (CREAM, GOLD_HI, SAFFRON, HEAD_FONT, Fn, Icon, Scene, Window, xform)  # noqa: E402
from engine.core import ep, txt  # noqa: E402
from engine import icons as ic  # noqa: E402


def big_caption(lines, t0, y=150, size=54, color=SAFFRON):
    def f(ctx, t, glow):
        if glow:
            return
        yy = y
        for i, l in enumerate(lines):
            a = ep(t, t0 + 0.25 * i, t0 + 0.25 * i + 0.8)
            txt(l, HEAD_FONT, size, color, 700).draw(ctx, 960, yy + 18 * (1 - a), a, anchor="c")
            yy += size * 1.3
    return Fn(f, overlay=False)


def hook():
    d = 23
    city = ic.CityPlan(900, 500, 560, -1.6, 5.9, 3.0, 99)          # local times (window starts at 0)
    seal = Icon(xform(ic.seal_strokes(), 960, 520, 230), 0.0, 3.0, color=GOLD_HI, width=3.2,
                fills=xform([[(-1, -1), (1, -1), (1, 1), (-1, 1)]], 960, 520, 230), fill_color=(0.55, 0.40, 0.26),
                fill_alpha=0.55, fill_t=0.0)
    lion = Icon(xform(ic.lion_capital(), 960, 560, 360), 0.0, 3.2, color=GOLD_HI, width=3.0)

    def final(ctx, t, glow):
        a = ep(t, 0.4, 1.6)
        s = txt("Ye kahaani hai... hamari.", HEAD_FONT, 84, CREAM if not glow else SAFFRON, 700)
        s.draw(ctx, 960, 470 + 20 * (1 - a), a, anchor="c", scale=1.06 - 0.06 * a)
    layers = [
        Window(city, 0.0, 8.0, zoom_from=1.25),
        Window(big_caption(["~4000 SAAL PEHLE"], 0.6, y=70), 0.0, 8.0, zoom_from=1.0, drift=0),
        Window(seal, 8.0, 12.6, zoom_from=1.35),
        Window(big_caption(["EK LIPI... JO AAJ TAK", "KOI PADH NAHI PAAYA"], 0.2, y=90, size=46), 8.0, 12.6,
               zoom_from=1.0, drift=0),
        Window(lion, 12.6, 17.9, zoom_from=1.35),
        Window(big_caption(["EK SAMRAT... JISNE YUDDH JEET KAR", "TALWAR CHHOD DI"], 0.2, y=90, size=46), 12.6, 17.9,
               zoom_from=1.0, drift=0),
        Fn(ic.red_flash(15.9, strength=0.55), overlay=True),
        Window(Fn(final), 17.9, d, zoom_from=1.12, drift=0.03),
    ]
    return d, -3000, layers, "5000+ saal ka safar"


SCENES = [hook]


def build(i, prev_year=None):
    dur, year, layers, label = SCENES[i]()
    return Scene(dur, year, layers, prev_year=prev_year, year_label=label, start_black=(i == 0))


def years():
    return [-3000]


def scene_dur(i):
    return SCENES[i]()[0]
