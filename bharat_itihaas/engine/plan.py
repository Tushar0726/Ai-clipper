"""Scene timing plan: tightened durations (from narration length) + animation clock mapping."""
import json
import os

from .cine import Scene

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def planned(part):
    p = os.path.join(ROOT, "out", f"durations_{part}.json")
    if os.path.exists(p):
        return {int(k): float(v) for k, v in json.load(open(p)).items()}
    return {}


def make(part, SCENES, VOICED, TEMPO=0.9):
    """Return (build, scene_dur) for a part module.

    - narration-synced scenes (VOICED): keep their 0.9x clock, only the tail is trimmed;
    - other scenes: the animation clock is sped up so the original choreography fits the new length.
    """
    def scene_dur(i):
        return planned(part).get(i + 1, SCENES[i]()[0])

    def build(i, prev_year=None):
        dur, year, layers, label = SCENES[i]()
        new = scene_dur(i)
        pk = plate_kwargs(part, i, layers)
        layers = pk.pop("layers")
        if (i + 1) in VOICED:
            return Scene(new, year, layers, prev_year=prev_year, year_label=label, speed=TEMPO, pivot=VOICED[i + 1],
                         **pk)
        speed = max(1.0, dur / new) if new < dur else 1.0
        return Scene(new, year, layers, prev_year=prev_year, year_label=label, speed=speed, pivot=0.0, **pk)
    return build, scene_dur


# icon layer classes that look 'clip-art' once a real illustration is behind the scene
_ICON_CLASSES = {"Icon", "CityPlan", "RockArt", "Wheel", "ZeroDigits", "BrickBuilding", "QutubMinar", "Coin", "Hampi",
                 "HillFort", "CoinChest", "Train", "WallGate", "ThreeBusts", "March", "OpenBook", "Wheat", "Laptop",
                 "RocketLaunch", "Converge", "ScreenArrow", "Watermark"}


def plate_kwargs(part, i, layers):
    path = os.path.join(ROOT, "out", "plates", f"{part}_s{i + 1:02d}.png")
    if not os.path.exists(path):
        return {"layers": layers}
    names = {type(l).__name__ for l in layers}
    if "MapLayer" in names:
        return {"layers": layers, "plate": path, "plate_mode": "intro", "plate_dark": 0.25, "seed": i}
    keep = [l for l in layers if type(l).__name__ not in _ICON_CLASSES]
    heavy = names & {"Timeline", "Compare", "Quote", "Number", "Title"}
    return {"layers": keep, "plate": path, "plate_mode": "full", "plate_dark": 0.5 if heavy else 0.32, "seed": i}
