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
        if (i + 1) in VOICED:
            return Scene(new, year, layers, prev_year=prev_year, year_label=label, speed=TEMPO, pivot=VOICED[i + 1])
        speed = max(1.0, dur / new) if new < dur else 1.0
        return Scene(new, year, layers, prev_year=prev_year, year_label=label, speed=speed, pivot=0.0)
    return build, scene_dur
