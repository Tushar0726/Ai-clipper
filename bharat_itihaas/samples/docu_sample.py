"""Documentary-style sample: Adhyay 1 scenes 2-5 (terrain 3D map, parallax photo, blueprint, museum) with narration."""
import json
import os
import sys

import cairo
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))
from engine.core import FPS, VideoWriter, ep, prog  # noqa: E402
from engine.cine import timeline_bar  # noqa: E402
from engine import docu  # noqa: E402
from engine.audio import SR, boom, mix_and_mux, place  # noqa: E402
from add_voice import scene_voice, load_track  # noqa: E402

PL = os.path.join(ROOT, "out", "plates")
D = json.load(open(os.path.join(ROOT, "out", "durations_part1.json")))
d2, d3, d4, d5 = (float(D[k]) for k in ("2", "3", "4", "5"))
T2, T3, T4, T5 = 0.0, d2, d2 + d3, d2 + d3 + d4
TOTAL = T5 + d5
LEAD = 1.0  # synced scenes start narration 1.0 s in (0.9x tempo)

# --- shots
t2 = docu.TerrainShot([(0.0, 0.55, 80, 23, 0.0), (3.0, 0.9, 78, 23.5, 0.55), (5.5, 1.9, 77.6, 23.2, 0.6),
                       (14.0, 1.9, 77.6, 23.2, 0.6), (17.5, 1.7, 68.5, 28.8, 0.5), (d2, 1.8, 68.2, 29.0, 0.5)],
                      pins=[("Bhimbetka", 77.61, 22.94, 3.6), ("Mehrgarh", 67.62, 29.39, 16.8)])
cave = docu.PlateShot(os.path.join(PL, "part1_s02.png"))
t3 = docu.TerrainShot([(0.0, 1.0, 73, 27, 0.35), (4.0, 1.9, 71.0, 27.0, 0.6), (d3, 2.1, 71.5, 26.5, 0.62)],
                      pins=[("Harappa", 72.86, 30.63, 9.8), ("Mohenjo-daro", 68.14, 27.32, 10.4), ("Kalibangan", 74.13, 29.47, 11.0),
                            ("Rakhigarhi", 76.11, 29.29, 11.6), ("Dholavira", 70.21, 23.89, 12.2), ("Lothal", 72.25, 22.52, 12.8)],
                      rivers=("Indus", "Sutlej", "Chenab", "Ravi"), river_t=(1.0, 5.0))
city_path = os.path.join(PL, "part1_s03.png")
city = docu.PlateShot(city_path) if os.path.exists(city_path) else None
bath_path = os.path.join(PL, "part1_s03.png")
bp = docu.BlueprintShot(bath_path if os.path.exists(bath_path) else None)
seal_path = os.path.join(PL, "part1_s05_seal.png")
mus = docu.MuseumShot(seal_path if os.path.exists(seal_path) else os.path.join(PL, "part1_s02.png"),
                      "सिंधु घाटी की मुहर", "~2600–1900 BCE · Mohenjo-daro (punarnirman)")

# (scene start, voice-relative event offsets at 0.9x) — captions / subtitles
SUBS = [(T2 + 3.4, T2 + 10.5, "Bhimbetka ki gufaon mein hazaaron saal purani chitrakari"),
        (T2 + 11.5, T2 + d2 - 0.6, "Mehrgarh (~7000 BCE): kheti ke sabse purane saboot mein se ek"),
        (T3 + 1.0, T3 + 9.5, "Sindhu Ghati Sabhyata (~3300–1300 BCE)"),
        (T3 + 17.0, T3 + d3 - 0.6, "Sabse vikasit daur: ~2600–1900 BCE"),
        (T4 + 3.2, T4 + 10.5, "Grid jaisi seedhi sadkein · dhaki hui naaliyan"),
        (T4 + 10.8, T4 + d4 - 0.6, "Mohenjo-daro ka 'Great Bath' · Lothal mein dockyard"),
        (T5 + 1.2, T5 + 8.0, "Mitti ki muhrein aur ek lipi..."),
        (T5 + 8.1, T5 + d5 - 0.6, "...jo aaj tak padhi nahi ja saki")]
CAPS = [("भीमबेटका", T2 + 5.0, T2 + 10.6), ("मेहरगढ़", T2 + 17.2, T2 + d2 - 0.4), ("सिंधु घाटी सभ्यता", T3 + 1.2, T3 + 9.0),
        ("नगर योजना", T4 + 0.6, T4 + 2.8), ("रहस्यमयी लिपि", T5 + 8.2, T5 + d5 - 0.5)]
CUTS = [T3, T4, T5]


def base(t):
    if t < T3:
        lt = t - T2
        if 6.6 <= lt < 15.0:                                  # cave paintings photo
            a = t2.render(lt) if lt < 7.4 else None
            ph = cave.render(lt, 6.6, 15.0)
            if a is not None:
                k = ep(lt, 6.6, 7.4)
                ph = (a.astype(np.float32) * (1 - k) + ph.astype(np.float32) * k).astype(np.uint8)
            if lt > 14.2:
                k = ep(lt, 14.2, 15.0)
                ph = (ph.astype(np.float32) * (1 - k) + t2.render(lt).astype(np.float32) * k).astype(np.uint8)
            return ph
        return t2.render(lt)
    if t < T4:
        lt = t - T3
        if city and lt > 15.0:
            ph = city.render(lt, 15.0, d3)
            if lt < 16.0:
                k = ep(lt, 15.0, 16.0)
                ph = (t3.render(lt).astype(np.float32) * (1 - k) + ph.astype(np.float32) * k).astype(np.uint8)
            return ph
        return t3.render(lt)
    if t < T5:
        lt = t - T4
        return bp.render(lt, (2.8, 5.5, 10.8, 3.5))
    lt = t - T5
    return mus.render(lt, 0.0, marks=[(0.42, 0.55, 120, 4.0, "bail (bull)"), (0.5, 0.15, 160, 8.6, "anpadhi lipi")])


def frame(t):
    a = base(t)
    # transitions around cuts: light leak + zoom blur
    for c in CUTS:
        if c - 0.45 <= t <= c + 0.45:
            u = (t - (c - 0.45)) / 0.9
            a = docu.zoom_blur(a, 1 - abs(u - 0.5) * 2)
            a = docu.light_leak(a, u)
    a = docu.film_grain(a.copy(), t)
    s = docu.from_bgra(a)
    ctx = cairo.Context(s)
    for txt_, t0, t1 in CAPS:
        if t0 <= t <= t1 + 0.6:
            docu.draw_caption(ctx, txt_, 960, 150, t, t0, size=104, t_out=t1)
    for t0, t1, line in SUBS:
        if t0 <= t <= t1:
            docu.subtitle(ctx, line, t, t0, t1, y=930)
    yr = -7000 if t < T3 else (-3300 if t < T4 else -2600)
    timeline_bar(ctx, yr, yr, 2.0)
    fa = 1 - min(prog(t, 0, 0.6), 1 - prog(t, TOTAL - 0.8, TOTAL))
    if fa > 0:
        ctx.set_source_rgba(0, 0, 0, fa); ctx.paint()
    return s


if __name__ == "__main__":
    out_v = os.path.join(ROOT, "out", "docu_sample_video.mp4")
    if "--stills" in sys.argv:
        for tt in [float(x) for x in sys.argv[sys.argv.index("--stills") + 1].split(",")]:
            frame(tt).write_to_png(os.path.join(ROOT, "out", "stills", f"docu_{tt:.1f}.png"))
        sys.exit(0)
    vw = VideoWriter(out_v)
    for f in range(int(TOTAL * FPS)):
        vw.write(frame(f / FPS))
    vw.close()
    voice = np.zeros(int(TOTAL * SR) + SR)
    for sc, t0 in ((2, T2), (3, T3), (4, T4), (5, T5)):
        v = scene_voice("part1", sc)
        place(voice, v, t0 + LEAD)
    music = load_track("Dhaka", 0, TOTAL)
    music = music / (np.max(np.abs(music)) + 1e-9)
    from samples_sfx import whoosh  # noqa: E402
    sfx = np.zeros(len(voice))
    for c in CUTS:
        place(sfx, whoosh() * 0.6, c - 0.4)
    music = music[: len(voice)] + sfx[: len(music)] * 2.5
    mix_and_mux(out_v, os.path.join(ROOT, "out", "DOCU_SAMPLE.mp4"), TOTAL, voice[: len(music)], music, music_db=-16,
                voice_db=-1, duck_depth=0.8)
    print("done", TOTAL)
