"""PART 1 — PRACHEEN BHARAT. Scene data; each entry builds a Scene lazily (so workers can build in-process)."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from engine.cine import (Shift, CREAM, GOLD_HI, RED, SAFFRON, TEAL_HI, BODY_FONT, Border, Compare, Fn, Icon, LeftShade,  # noqa
                         MapLayer, Note, Scene, TextBlock, Timeline, Title, region, rgb, xform)
from engine.core import ep, txt, wrap, ease, prog  # noqa: E402
from engine import icons as ic  # noqa: E402

FULL = (1.0, 79.0, 21.5)
REDC = (0.92, 0.36, 0.28)
TEALC = (0.30, 0.72, 0.68)
CREAMC = (0.85, 0.78, 0.60)


def cam(*keys):
    return list(keys)


def city(name, lon, lat, t, **kw):
    d = dict(name=name, lon=lon, lat=lat, t=t)
    d.update(kw)
    return d


def map_text(items, dur, heading=None, times=None, start=0.8):
    return TextBlock(items, heading=heading, dur=dur, times=times, x=110, width=760, start=start)


def side_text(items, dur, heading=None, times=None, width=900, start=0.8, center_y=520):
    return TextBlock(items, heading=heading, dur=dur, times=times, x=110, width=width, start=start, center_y=center_y)


def centered_lines(lines, x, y, t0, size=40, width=700, color=CREAM, wght=400, gap=1.4):
    wl = []
    for s in lines:
        wl += wrap(s, BODY_FONT, size, wght, width)

    def f(ctx, t, glow):
        if glow:
            return
        a = ep(t, t0, t0 + 1.0)
        yy = y
        for l in wl:
            txt(l, BODY_FONT, size, color, wght).draw(ctx, x, yy + 20 * (1 - a), a, anchor="c")
            yy += size * gap
    return Fn(f, overlay=True)


# ------------------------------------------------------------------ S1
def s1():
    return 25, -3000, [Border(0.3, 9.5),
                       Shift(Title("BHARAT KA ITIHAAS", "Adhyay 1: Pracheen Bharat — Pashaan Yug se Harsha tak", label="ADHYAY 1",
                             y=390, size=96, dur=25), 10.3)], None


# ------------------------------------------------------------------ S2
def s2():
    d = 35
    def leader(ctx, t, glow):
        a = ep(t, 4.0, 5.0) * (1 - ep(t, 9.6, 10.2))
        if a <= 0 or glow:
            return
        # Bhimbetka at zoom 1.5, focus (76,24)
        ctx.set_source_rgba(*GOLD_HI, 0.5 * a)
        ctx.set_line_width(1.5)
        ctx.set_dash([6, 6])
        ctx.move_to(1365, 640)
        ctx.line_to(1500, 420)
        ctx.stroke()
        ctx.set_dash([])
    m = MapLayer(cam((0, 1.0, 79, 21.5), (3.0, 1.5, 76, 24), (9.5, 1.5, 76, 24), (12.0, 1.5, 71.5, 27)),
                 cities=[city("Bhimbetka", 77.61, 22.94, 3.0, big=True),
                         city("Mehrgarh", 67.62, 29.39, 11.0, big=True)],
                 river_t=(0.8, 3.0))
    return d, -7000, [m, Fn(leader), ic.RockArt(1580, 255, 560, 320, 4.0, 9.5, t_out=24.0), LeftShade(0.4),
                      map_text(["Bhimbetka ki gufaon mein hazaaron saal purani chitrakari milti hai",
                                "Mehrgarh (~7000 BCE): South Asia mein kheti ke sabse purane saboot mein se ek"],
                               d, times=[3.4, 11.5]),
                      Note()], "~7000 BCE"


# ------------------------------------------------------------------ S3
def s3():
    d = 40
    m = MapLayer(cam((0, 1.0, 79, 21.5), (1.5, 1.0, 79, 21.5), (6.0, 1.7, 71.5, 27)),
                 cities=[city("Harappa", 72.86, 30.63, 10.6, dy=-50),
                         city("Mohenjo-daro", 68.14, 27.32, 11.4, anchor="r", dx=-16),
                         city("Kalibangan", 74.13, 29.47, 13.4, anchor="r", dx=-14, dy=4),
                         city("Rakhigarhi", 76.11, 29.29, 14.2),
                         city("Dholavira", 70.21, 23.89, 12.8, anchor="r", dx=-16),
                         city("Lothal", 72.25, 22.52, 12.1)],
                 rivers=("Indus", "Sutlej", "Chenab", "Ganges", "Yamuna", "Narmada"), highlight=("Indus",),
                 river_t=(1.5, 5.5))
    return d, -3300, [m, LeftShade(0.4),
                      map_text(["Sabse vikasit daur: ~2600–1900 BCE",
                                "Duniya ki sabse puraani shehri sabhyataon mein se ek"],
                               d, heading="Sindhu Ghati Sabhyata (~3300–1300 BCE)", times=[17.0, 21.2], start=6.4),
                      Note()], None


# ------------------------------------------------------------------ S4
def s4():
    d = 40
    times = [3.2, 5.5, 10.8, 15.6]
    return d, -2600, [ic.CityPlan(1330, 470, 540, 2.8, 5.5, 10.8, 15.6),
                      side_text(["Grid jaisi seedhi sadkein", "Dhaki hui naaliyan (drainage)",
                                 "Mohenjo-daro ka 'Great Bath'", "Lothal mein dockyard"], d, times=times, width=760)], None


# ------------------------------------------------------------------ S5
def s5():
    d = 30
    st = ic.seal_strokes()
    sq = [[(-1, -1), (1, -1), (1, 1), (-1, 1)]]
    seal = Icon(xform(st, 1450, 450, 250), 1.0, 7.5, color=GOLD_HI, width=3.2,
                fills=xform(sq, 1450, 450, 250), fill_color=(0.55, 0.40, 0.26), fill_alpha=0.55, fill_t=0.8)
    return d, -2600, [seal,
                      Fn(ic.caption("Sindhu lipi — ab tak anpadhi", 1450, 740, 8.1, size=28, color=SAFFRON), overlay=True),
                      side_text(["Mitti ki muhrein (seals) aur ek lipi...", "...jo aaj tak padhi nahi ja saki",
                                 "Khoj: Harappa 1921 (Daya Ram Sahni), Mohenjo-daro 1922 (R.D. Banerji)"], d,
                                times=[1.2, 8.1, 10.5], width=900)], None


# ------------------------------------------------------------------ S6
def s6():
    d = 30
    return d, -1900, [Compare("Patan kyon hua? (~1900 BCE ke baad)",
                              "Prakriti", ["Mausam badla, baarish kam hui", "Nadiyon ne raasta badla (Ghaggar-Hakra)"],
                              "Samaj", ["Vyapaar ghata", "Itihaaskaar abhi bhi bahas karte hain"], d,
                              times=[5.4, 8.9, 12.3, 14.7])], None


# ------------------------------------------------------------------ S7
def s7():
    d = 40
    ms = Icon(xform(ic.manuscript_strokes(), 1480, 470, 300), 1.0, 9.0, color=GOLD_HI, width=2.4,
              fills=[[(x, y) for x, y in pts] for pts in [
                  [(1480 - 300, 470 + dy * 300 - 51), (1480 + 300, 470 + dy * 300 - 51),
                   (1480 + 300, 470 + dy * 300 + 51), (1480 - 300, 470 + dy * 300 + 51)] for dy in (-0.5, 0, 0.5)]],
              fill_color=(0.62, 0.46, 0.26), fill_alpha=0.35, fill_t=0.6)
    return d, -1500, [ms, side_text(["Rigveda: sabse puraana Ved", "Sabha aur Samiti: shuruaati sabhayein",
                                     "Baad mein Upanishad: atma, brahman par darshan"], d,
                                    heading="Vedic Kaal (~1500–500 BCE)", times=[6.3, 12.0, 16.2], width=860, start=1.0)], None


# ------------------------------------------------------------------ S8
MJ = [("Gandhara", 72.0, 33.8, 0, -36), ("Kamboja", 70.5, 34.8, -16, -36), ("Kuru", 77.0, 29.4, 0, -36),
      ("Panchala", 79.4, 27.9, 14, -34), ("Matsya", 76.2, 27.2, -16, -10), ("Surasena", 77.7, 27.5, 0, 8),
      ("Kosala", 82.2, 26.8, 0, -40), ("Malla", 83.9, 26.7, 12, -38), ("Vajji", 85.3, 26.0, 14, -30),
      ("Kashi", 83.0, 25.3, -6, 8), ("Vatsa", 81.8, 25.4, -16, 4), ("Anga", 87.0, 25.2, 14, -10),
      ("Chedi", 79.9, 24.5, 0, 8), ("Avanti", 75.8, 23.2, 0, 8), ("Assaka", 77.5, 19.0, 0, 8)]


def s8():
    d = 35
    cities = []
    for i, (n, lon, lat, dx, dy) in enumerate(MJ):
        anc = "r" if dx < 0 else ("c" if dx == 0 else "l")
        cities.append(city(n, lon, lat, 2.0 + 0.35 * i, dx=dx if dx else 0, dy=dy, anchor=anc, font=22,
                           pulse=False, size=5, color=(0.95, 0.82, 0.6)))
    import math as _m
    mag = region([(85.4 + 1.25 * _m.cos(a / 12 * 2 * _m.pi), 24.95 + 0.85 * _m.sin(a / 12 * 2 * _m.pi)) for a in range(12)],
                 smooth=0.2)
    cities.append(city("MAGADHA", 85.4, 24.95, 9.0, big=True, size=11, dx=0, dy=22, anchor="c", font=32))
    m = MapLayer(cam((0, 1.0, 79, 21.5), (3.5, 1.55, 79.5, 27.5), (d, 1.7, 81, 26.5)), cities=cities,
                 regions=[dict(geom=mag, origin=(85.4, 24.95), t0=9.2, t1=11.5, color=GOLD_HI, alpha=0.45)],
                 river_t=(0.5, 2.5))
    return d, -600, [m, LeftShade(0.4),
                     map_text(["Sabse taakatwar bana: Magadha", "Raja: Bimbisara, Ajatashatru → Nanda vansh"], d,
                              heading="16 Mahajanapada (~600 BCE)", times=[9.2, 12.2], start=1.0), Note()], None


# ------------------------------------------------------------------ S9
def s9():
    d = 40
    med = Icon(xform(ic.meditator(), 1360, 400, 210), 13.0, 18.0, color=GOLD_HI, width=3.0)

    def halo(ctx, t, glow):
        a = ep(t, 17, 19)
        if a <= 0:
            return
        import cairo
        g = cairo.RadialGradient(1360, 270, 10, 1360, 270, 160)
        g.add_color_stop_rgba(0, 1, 0.8, 0.45, 0.35 * a)
        g.add_color_stop_rgba(1, 1, 0.8, 0.45, 0)
        ctx.set_source(g); ctx.arc(1360, 270, 160, 0, 2 * math.pi); ctx.fill()

    def divider(ctx, t, glow):
        a = ep(t, 0.8, 2.0)
        ctx.set_source_rgba(*rgb(SAFFRON), 0.5 * a); ctx.set_line_width(2)
        ctx.move_to(960, 200); ctx.line_to(960, 200 + 560 * a); ctx.stroke()
    return d, -500, [Fn(divider), Fn(halo), ic.Wheel(560, 400, 170, 1.5, 7.0), med,
                     centered_lines(["Gautam Buddha: Bauddh dharm — dukh, ashtangik marg"], 560, 650, 5.7, width=720),
                     centered_lines(["Mahavira: Jain dharm ke 24ve Tirthankar — ahimsa"], 1360, 650, 14.8, width=720),
                     centered_lines(["Dono ~6th–5th sadi BCE"], 960, 900, 20.0, size=40, color=SAFFRON, wght=600)], None


# ------------------------------------------------------------------ S10
def s10():
    d = 30

    def clash(ctx, t, glow, mp, lw):
        t0 = 11.0
        a = ep(t, t0, t0 + 0.4) * (1 - ep(t, 16, 17))
        if a <= 0:
            return
        x, y = mp.proj(73.7, 32.9)
        k = ((t - t0) * 0.8) % 1
        ctx.set_source_rgba(1, 0.5, 0.3, a * (1 - k))
        ctx.set_line_width(3 * lw)
        ctx.arc(x, y, (14 + 50 * k) * lw, 0, 2 * math.pi); ctx.stroke()
        ctx.set_source_rgba(1, 0.75, 0.4, a)
        ctx.set_line_width(4 * lw)
        s = 16 * lw
        ctx.move_to(x - s, y - s); ctx.line_to(x + s, y + s); ctx.move_to(x + s, y - s); ctx.line_to(x - s, y + s); ctx.stroke()
    m = MapLayer(cam((0, 1.0, 79, 21.5), (3.0, 1.6, 70, 30.5)),
                 cities=[city("Jhelum (Hydaspes)", 73.7, 32.9, 6.6, big=True, dx=18, dy=8)],
                 arrows=[dict(pts=[(60.5, 36.8), (65.5, 35.2), (69.2, 34.6), (71.2, 34.0), (73.3, 33.1)], t0=1.4, t1=6.6,
                              color=(0.95, 0.4, 0.3)),
                         dict(pts=[(73.4, 32.5), (71.5, 30.2), (69.5, 27.5), (68.2, 25.2), (65, 25.6), (61.5, 26.6)],
                              t0=15.0, t1=22.0, color=(0.9, 0.6, 0.5), dashed=True)],
                 rivers=("Indus", "Sutlej", "Chenab", "Ganges", "Yamuna"), highlight=("Indus", "Chenab"), extra=clash)
    return d, -326, [m, LeftShade(0.4),
                     map_text(["326 BCE: Sikandar (Alexander) Bharat aaya", "Jhelum (Hydaspes) ki ladai: Raja Porus",
                               "Sena aage badhne se mana kar deti hai, Sikandar laut jaata hai"], d, times=[1.1, 7.5, 13.3]),
                     Note()], None


# ------------------------------------------------------------------ S11
MAURYA = [(62, 31), (64.5, 34.5), (69, 35.8), (73.5, 35.5), (76.5, 33.6), (79.5, 30.5), (84, 27.9), (88, 27.0),
          (90.2, 25.6), (91, 23.6), (88.6, 21.6), (86.6, 20.0), (84.2, 18.2), (82.2, 16.6), (80.3, 15.0), (78.2, 13.4),
          (76.2, 12.9), (74.6, 13.8), (73.6, 16.0), (72.8, 19.0), (72.4, 21.6), (70, 22.2), (68, 23.6), (66.6, 25.0),
          (63, 25.3), (61, 27)]


def s11():
    d = 40
    m = MapLayer(cam((0, 1.05, 79, 21.5), (d, 1.12, 80.5, 23.5)),
                 cities=[city("Pataliputra", 85.14, 25.61, 1.8, big=True, dx=18, dy=6)],
                 regions=[dict(geom=region(MAURYA, 1.2), origin=(85.14, 25.61), t0=3.0, t1=12.0, color=GOLD_HI,
                               alpha=0.30)])
    return d, -321, [m, LeftShade(0.4),
                     map_text(["Chandragupta Maurya + Chanakya (Arthashastra)", "Yunani doot Megasthenes ne 'Indica' likhi"],
                              d, heading="Maurya Samrajya (~321 BCE)", times=[8.4, 14.5], start=4.4), Note()], None


# ------------------------------------------------------------------ S12
def s12():
    d = 45
    lc = Icon(xform(ic.lion_capital(), 1480, 520, 400), 2.0, 12.0, color=GOLD_HI, width=3.0)
    tk = 6.2
    return d, -268, [lc, Fn(ic.red_flash(tk, strength=0.5), overlay=True),
                     side_text(["Kalinga yuddh (~261 BCE) ke khoon-kharabe ke baad yuddh chhoda",
                                "Dhamma: ahimsa, sahishnuta", "Sarnath ka Singh Stambh = aaj ka Rashtriya Chinh"], d,
                               heading="Samrat Ashoka (~268–232 BCE)", times=[tk, 13.0, 17.7], width=880)], None


# ------------------------------------------------------------------ S13
def s13():
    d = 35
    R = []
    def rg(poly, origin, t0, t1, col, label, at, t_out=None, sm=0.6, alpha=0.32):
        r = dict(geom=region(poly, sm), origin=origin, t0=t0, t1=t1, color=col, label=label, label_at=at, alpha=alpha,
                 label_size=26)
        if t_out:
            r["t_out"] = t_out
        R.append(r)
    rg([(76.5, 28), (81, 28.5), (86.5, 26.5), (87, 24), (82, 23), (77, 23.5)], (83, 25.5), 2.6, 5.2, GOLD_HI, "SHUNGA",
       (82.5, 25.4))
    rg([(72.8, 21), (77, 22), (81.5, 19.5), (82, 16), (77.5, 14.5), (73.6, 16.5)], (77, 18.5), 3.4, 6.0, TEALC,
       "SATAVAHANA", (77.2, 18.3))
    rg([(67, 32), (70, 35.5), (74.5, 34.5), (75, 31), (72, 29), (68, 29.5)], (71, 32), 4.2, 6.0, CREAMC, "INDO-GREEK",
       (71.3, 32.0), t_out=6.4)
    rg([(64, 33), (67, 37), (73, 37), (78, 33), (81, 28.5), (83, 26), (79, 25.5), (75, 27), (70, 27.5), (65, 29.5)],
       (71, 32), 6.6, 9.5, REDC, "KUSHAN", (72.5, 31.0))
    rg([(75.2, 12.6), (76.8, 12.4), (77.2, 9.2), (76.2, 8.6)], (76.2, 10.6), 11.8, 13.4, TEALC, "CHERA", (76.0, 11.2),
       sm=0.2, alpha=0.4)
    rg([(78.6, 13.2), (80.3, 13.2), (80.0, 10.2), (78.6, 10.4)], (79.4, 11.6), 12.4, 14.0, GOLD_HI, "CHOLA",
       (79.4, 11.9), sm=0.2, alpha=0.4)
    rg([(77.4, 10.2), (79.4, 10.2), (79.0, 8.2), (77.6, 8.2)], (78.3, 9.3), 13.0, 14.6, REDC, "PANDYA", (78.4, 9.1),
       sm=0.2, alpha=0.4)
    m = MapLayer(cam((0, 1.0, 79, 21.5), (10.0, 1.0, 79, 21.5), (13.5, 1.15, 79.5, 19.5)), regions=R,
                 cities=[city("Mathura", 77.67, 27.49, 7.0, size=5, font=22, dx=-14, anchor="r", dy=-30),
                         city("Gandhara", 71.5, 34.0, 7.3, size=5, font=22, dy=-40)])
    return d, -185, [m, LeftShade(0.4),
                     map_text(["Maurya ke baad: Shunga, Satavahana, Indo-Greek, Kushan",
                               "Kanishka: Gandhara aur Mathura kala", "Dakshin: Sangam yug — Chera, Chola, Pandya"], d,
                              times=[1.0, 6.8, 11.4]), Note()], "~185 BCE"


# ------------------------------------------------------------------ S14
def s14():
    d = 45
    return d, 320, [ic.ZeroDigits(1450, 420, 17.5, 20.5, r=170),
                    side_text(["Samudragupta, Chandragupta II (Vikramaditya)", "Kalidasa ka sahitya, Ajanta ki chitrakari",
                               "Aryabhata (499 CE) aur shunya + dashamlav pranali ka vikas"], d,
                              heading="Gupta Samrajya (~320–550 CE): 'Swarn Yug'", times=[9.0, 13.9, 17.2], width=880)], None


# ------------------------------------------------------------------ S15
def s15():
    d = 30
    return d, 450, [ic.BrickBuilding(1450, 780, 600, 15, 1.0, 9.0),
                    side_text(["Duniya ke sabse purane awasiya vishwavidyalayon mein se ek",
                               "Door-door ke deshon se vidyarthi aate the"], d, heading="Nalanda Mahavihara",
                              times=[2.5, 6.4], width=820)], "~5th sadi CE"


# ------------------------------------------------------------------ S16
def s16():
    d = 35
    harsha = region([(74, 31), (78, 31.5), (84, 28), (88.5, 26.5), (88, 23.5), (83, 23.5), (78, 24), (74.5, 26.5)], 0.8)
    pallava = region([(77.5, 14.5), (80.3, 15.5), (80.3, 10.5), (78.5, 10.8)], 0.4)
    chalukya = region([(73.2, 18.5), (77.5, 19.5), (80.5, 17), (79, 14.5), (74.5, 14.2), (73.6, 16)], 0.6)
    m = MapLayer(cam((0, 1.0, 79, 21.5), (9.5, 1.0, 79, 21.5), (12.5, 1.1, 79, 19)),
                 cities=[city("Kannauj", 79.92, 27.05, 1.5, big=True, anchor="r", dx=-18, dy=4),
                         city("Mahabalipuram", 80.19, 12.62, 11.3, dx=16, dy=-8),
                         city("Badami", 75.68, 15.92, 14.3, anchor="r", dx=-16, dy=-30)],
                 regions=[dict(geom=harsha, origin=(79.92, 27.05), t0=2.0, t1=7.0, color=GOLD_HI, label="HARSHA",
                               label_at=(83.6, 25.2), label_size=28),
                          dict(geom=pallava, origin=(79.7, 12.8), t0=10.8, t1=13.5, color=TEALC, label="PALLAVA",
                               label_at=(78.7, 14.3), label_size=24),
                          dict(geom=chalukya, origin=(75.68, 15.92), t0=13.3, t1=15.8, color=REDC, label="CHALUKYA",
                               label_at=(77.6, 18.0), label_size=24)])
    return d, 606, [m, LeftShade(0.4),
                    map_text(["Harshavardhana (606–647 CE), rajdhani Kannauj", "Chini yatri Hiuen Tsang aaya",
                              "Dakshin: Pallava (Mahabalipuram) aur Chalukya (Pulakeshin II)"], d,
                             times=[1.0, 7.7, 10.8]), Note()], None


# ------------------------------------------------------------------ S17
def s17():
    d = 35
    ev = [(-3300, "3300 BCE", "Sindhu Ghati"), (-1500, "1500 BCE", "Vedic Kaal"), (-600, "600 BCE", "Mahajanapada"),
          (-321, "321 BCE", "Maurya"), (320, "320 CE", "Gupta"), (606, "606 CE", "Harsha")]
    tl = Timeline(ev, t0=1.0, t1=18.0, y=520, x0=180, x1=1740, y_range=(-3400, 700), dur=d,
                  footer="Aage: Madhyakaleen Bharat", footer_t=21.5, times=[3.1, 5.5, 7.9, 10.6, 13.5, 16.1])
    return d, 606, [tl], None


SCENES = [s1, s2, s3, s4, s5, s6, s7, s8, s9, s10, s11, s12, s13, s14, s15, s16, s17]


# narration-synced scenes play 10% slower (voice is slowed to 0.9x to match); pivot = narration start
TEMPO = 0.9
VOICED = {1: 1.5, **{k: 1.0 for k in range(2, 18)}}


def build(i, prev_year=None):
    dur, year, layers, label = SCENES[i]()
    if (i + 1) in VOICED:
        return Scene(dur, year, layers, prev_year=prev_year, year_label=label, speed=TEMPO, pivot=VOICED[i + 1])
    return Scene(dur, year, layers, prev_year=prev_year, year_label=label)


_years = None


def years():
    global _years
    if _years is None:
        _years = [SCENES[i]()[1] for i in range(len(SCENES))]
    return _years
