"""ADHYAY 2 — MADHYAKALEEN BHARAT. Scene data."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from engine.cine import (BODY_FONT, CREAM, GOLD_HI, HEAD_FONT, RED, SAFFRON, TEAL_HI, Border, Fn, Icon, LeftShade,  # noqa
                         MapLayer, Note, Scene, TextBlock, Timeline, Title, Watermark, point_at, region, rgb,
                         smooth_poly, xform)
from engine.core import ease, ease_back, ep, prog, txt, wrap  # noqa: E402
from engine import icons as ic  # noqa: E402
from engine import icons2 as ic2  # noqa: E402
from script.part1 import CREAMC, REDC, TEALC, cam, centered_lines, city, map_text, side_text  # noqa: E402

SAFF_RGB = (1.0, 0.62, 0.2)


def heading_center(s, t0=0.6, y=140, size=64):
    def f(ctx, t, glow):
        if glow:
            return
        a = ep(t, t0, t0 + 1.0)
        txt(s, HEAD_FONT, size, SAFFRON, 700).draw(ctx, 960, y + 20 * (1 - a), a, anchor="c")
    return Fn(f, overlay=True)


# ------------------------------------------------------------------ S1
def s1():
    return 25, 700, [Border(0.3, 6.0),
                     Title("MADHYAKALEEN BHARAT", "Rajput, Sultan, Vijayanagara, Mughal aur Maratha", label="ADHYAY 2",
                           y=390, size=92, dur=25)], "8th sadi CE"


# ------------------------------------------------------------------ S2
def s2():
    d = 35
    kan = (79.92, 27.05)
    pala = region([(84.5, 27), (88.8, 27), (90, 24.5), (88.5, 21.8), (85.5, 22.5), (84, 24.5)], 0.6)
    prat = region([(70, 29), (76, 29.5), (79, 27.2), (78, 24), (74, 22.5), (70, 23.5), (69, 26)], 0.6)
    rash = region([(73, 21.5), (78, 22), (80.5, 19.5), (79.5, 15.5), (75, 14.5), (73.5, 16.5)], 0.6)
    m = MapLayer(cam((0, 1.0, 79, 21.5), (4, 1.25, 80, 22.5)),
                 cities=[city("Kannauj", *kan, 1.5, big=True, color=(1, 0.95, 0.7), dy=-48, anchor="c", dx=0)],
                 regions=[dict(geom=pala, origin=(87.5, 24.5), t0=5.0, t1=7.5, color=TEALC, label="PALA",
                               label_at=(87.6, 23.8), label_size=28),
                          dict(geom=prat, origin=(73.5, 26), t0=6.8, t1=9.0, color=REDC, label="PRATIHARA",
                               label_at=(73.5, 25.6), label_size=28),
                          dict(geom=rash, origin=(76.5, 18.5), t0=8.5, t1=10.5, color=GOLD_HI, label="RASHTRAKUTA",
                               label_at=(76.8, 18.3), label_size=28)],
                 arrows=[dict(pts=[(87.0, 24.8), (84, 26.3), (80.7, 27.0)], t0=9.8, t1=12.0, color=TEALC),
                         dict(pts=[(74.5, 26.2), (77, 27.2), (79.2, 27.1)], t0=10.1, t1=12.3, color=REDC),
                         dict(pts=[(77.0, 19.5), (78.8, 23.5), (79.8, 26.3)], t0=10.4, t1=12.6, color=GOLD_HI)])
    return d, 800, [m, LeftShade(0.4),
                    map_text(["Pala (Bengal), Pratihara (NW), Rashtrakuta (Deccan)", "Inaam: Kannauj par kabza",
                              "Rashtrakuta ne Ellora ka Kailasa mandir banwaya — ek hi chattan se kaat kar"], d,
                             heading="Trikoniya sangharsh (8th–10th sadi)", times=[5.0, 9.8, 12.1]), Note()], "8th–10th sadi"


# ------------------------------------------------------------------ S3
SEA = [(80.3, 10.8), (84, 8.0), (90, 6.2), (95.5, 5.6), (98.8, 3.6), (101.5, 1.0), (104.5, -2.6)]


def s3():
    d = 40

    def ships(ctx, t, glow, mp, lw):
        p = ease(prog(t, 9.0, 19.0))
        if p <= 0:
            return
        pts = smooth_poly([mp.proj(*q) for q in SEA])
        for k in range(3):
            f = p - 0.06 * k
            if f <= 0.01:
                continue
            x, y = point_at(pts, f)
            x2, y2 = point_at(pts, min(1, f + 0.01))
            draw = ic2.draw_ship
            draw(ctx, x, y - 6 * lw, math.atan2(y2 - y, x2 - x) * 0.25, 16 * lw, 0.95)
    chola = region([(78.2, 13.3), (80.4, 13.4), (80.0, 9.8), (78.6, 9.9)], 0.3)
    m = MapLayer(cam((0, 1.0, 82, 18), (3.0, 1.0, 91, 9)),
                 cities=[city("Thanjavur", 79.13, 10.79, 3.0, dx=-16, anchor="r", dy=-6),
                         city("Srivijaya", 104.75, -2.99, 18.5, big=True, dx=-16, anchor="r", dy=-8)],
                 regions=[dict(geom=chola, origin=(79.4, 11.6), t0=2.0, t1=5.0, color=GOLD_HI, label="CHOLA",
                               label_at=(79.4, 12.3), label_size=26)],
                 arrows=[dict(pts=SEA, t0=8.8, t1=19.0, color=TEALC, dashed=True, head=True)], extra=ships)
    tower = Icon(xform(ic2.temple_tower(), 330, 330, 210), 3.6, 10.0, color=GOLD_HI, width=2.6)

    def panel(ctx, t, glow):
        if glow:
            return
        a = ep(t, 0.4, 1.4)
        ctx.set_source_surface(__import__("engine.cine", fromlist=["Theme"]).Theme.get().leftpanel)
        ctx.paint_with_alpha(a)
    return d, 1010, [m, Fn(panel, overlay=False), tower,
                     TextBlock(["Rajaraja I: Thanjavur ka Brihadeeswarar mandir (~1010 CE)",
                                "Rajendra I: samudri abhiyan, Srivijaya (~1025 CE)"], heading="Chola Samrajya", dur=d,
                               x=110, width=760, y=600, max_lines=4, times=[3.6, 8.9]), Note()], "~1010 CE"


# ------------------------------------------------------------------ S4
def s4():
    d = 35
    ev = [(712, "712", ["Muhammad bin Qasim", "Sindh"]), (1000, "1000–1027", ["Mahmud Ghazni", "ke 17 hamle"]),
          (1025, "1025", ["Somnath mandir", "loota"])]
    tl = Timeline(ev, t0=2.0, t1=16.0, y=560, x0=260, x1=1660, dur=d, even=True, header="Uttar-Paschim se hamle shuru",
                  times=[3.8, 7.7, 11.8])
    return d, 1025, [tl], None


# ------------------------------------------------------------------ S5
def s5():
    d = 35
    sw = Icon(xform(ic2.crossed_swords(), 960, 400, 200), 0.5, 4.0, color=GOLD_HI, width=3.4)

    def years(ctx, t, glow):
        for i, (yr, x, t0, col) in enumerate([("1191", 440, 1.4, TEAL_HI), ("1192", 1480, 6.4, (0.95, 0.45, 0.35))]):
            a = ep(t, t0, t0 + 0.8)
            s = txt(yr, HEAD_FONT, 130, "#%02x%02x%02x" % tuple(int(c * 255) for c in col), 800)
            s.draw(ctx, x, 300 + 20 * (1 - a), a, anchor="c", scale=1.15 - 0.15 * ep(t, t0, t0 + 1.0))
    return d, 1191, [Fn(ic2.soft_glow(960, 420, 600, (1.0, 0.5, 0.3), 0.15)), sw, Fn(years),
                     centered_lines(["Tarain ki pehli ladai (1191): Prithviraj Chauhan jeete"], 440, 520, 2.0, width=560),
                     centered_lines(["Tarain ki doosri ladai (1192): Muhammad Ghori jeeta"], 1480, 520, 7.0, width=560),
                     centered_lines(["Uttar Bharat mein Turki shasan ka raasta khula"], 960, 820, 10.5, size=42,
                                    color=SAFFRON, wght=600, width=1500)], None


# ------------------------------------------------------------------ S6
def s6():
    d = 40
    return d, 1206, [ic2.QutubMinar(1480, 900, 720, 3.0, 12.0),
                     side_text(["Qutb-ud-din Aibak: Gulam vansh, Qutub Minar shuru",
                                "Iltutmish, phir Razia Sultan (1236–40): Delhi ki pehli mahila shasak"], d,
                               heading="Delhi Sultanate (1206–1526)", width=900)], None


# ------------------------------------------------------------------ S7
def s7():
    d = 35
    return d, 1296, [Watermark("1296", x=1500, y=330, size=280),
                     side_text(["Bazaar mein keematein tay ki", "Mongol hamle roke", "Malik Kafur ke abhiyan Dakshin tak"],
                               d, heading="Khalji vansh: Alauddin Khalji (1296–1316)", width=1100)], None


# ------------------------------------------------------------------ S8
def s8():
    d = 35
    delhi, dbad = (1500, 260), (1330, 640)

    def dots(ctx, t, glow):
        for (x, y), name, t0 in [(delhi, "Delhi", 2.5), (dbad, "Daulatabad", 3.0)]:
            a = ease_back(prog(t, t0, t0 + 0.6))
            if a <= 0:
                continue
            ctx.set_source_rgba(*GOLD_HI, 1)
            ctx.arc(x, y, 10 * a, 0, 2 * math.pi); ctx.fill()
            if not glow:
                txt(name, BODY_FONT, 30, CREAM, 600).draw(ctx, x + 22, y - 18, min(1, a))
    return d, 1327, [Fn(dots), ic2.ScreenArrow(delhi, dbad, 4.0, 6.5, bend=0.3),
                     ic2.ScreenArrow(dbad, delhi, 8.0, 10.5, bend=0.3, dashed=True, col=(0.9, 0.7, 0.5)),
                     ic2.Coin(1600, 860, 80, 13.0, label="TOKEN"),
                     side_text(["Rajdhani Delhi se Daulatabad (1327) — phir wapas",
                                "Taambe ke 'token' sikke: nakli sikke ban gaye, yojana fail", "1398: Timur ne Delhi loota"],
                               d, heading="Muhammad bin Tughlaq", width=860, times=[4.0, 12.5, 21.0])], None


# ------------------------------------------------------------------ S9
def s9():
    d = 40
    vij = region([(74, 16.5), (78.5, 16.8), (80.5, 14.5), (80.3, 10), (77.5, 8.2), (76.3, 9.5), (74.5, 13.5)], 0.6)
    bah = region([(73, 20.5), (77.5, 20.8), (80, 19), (79, 16.9), (76, 16.7), (73.6, 17.3)], 0.5)
    m = MapLayer(cam((0, 1.0, 79, 21.5), (3, 1.45, 79.5, 16.0)),
                 cities=[city("Hampi", 76.46, 15.33, 2.0, big=True, dx=-18, anchor="r", dy=-4),
                         city("Talikota", 76.32, 16.47, 16.0, dx=16, dy=-30, color=(1, 0.5, 0.4)),
                         city("Gulbarga", 76.83, 17.33, 24.0, dx=16, dy=-8)],
                 regions=[dict(geom=vij, origin=(76.46, 15.33), t0=2.5, t1=7.0, color=GOLD_HI, label="VIJAYANAGARA",
                               label_at=(78.0, 12.8), label_size=28),
                          dict(geom=bah, origin=(76.83, 17.33), t0=24.0, t1=27.0, color=TEALC, label="BAHMANI",
                               label_at=(76.5, 19.2), label_size=28)])
    hampi = ic2.Hampi(1660, 890, 120, 5.0, 11.0)
    return d, 1336, [m, hampi, LeftShade(0.4),
                     map_text(["Vijayanagara Samrajya (1336), Harihara aur Bukka", "Krishnadevaraya (1509–29): sunehra daur",
                               "1565 Talikota ki ladai ke baad patan", "Bahmani Sultanate (1347) Deccan mein"], d,
                              times=[2.0, 9.0, 16.0, 24.0]), Note()], None


# ------------------------------------------------------------------ S10
def s10():
    d = 35
    return d, 1469, [Fn(ic2.soft_glow(1300, 450, 900, (1.0, 0.78, 0.45), 0.28)),
                     Watermark("ॐ  ☬  ✦", x=1420, y=300, size=200, alpha=0.06),
                     side_text(["Kabir, Guru Nanak (1469–1539), Mirabai, Chaitanya", "Nizamuddin Auliya, Amir Khusrau",
                                "Sandesh: prem, bhakti, jaat-paat se upar"], d, heading="Bhakti aur Sufi andolan",
                               width=1100)], "15th–16th sadi"


# ------------------------------------------------------------------ S11
def s11():
    d = 40
    ev = [(1526, "1526", ["Panipat I: Babur ne Ibrahim", "Lodi ko haraya → Mughal shuru"]),
          (1527, "1527", ["Khanwa:", "Rana Sanga"]),
          (1540, "1540", ["Sher Shah Suri ne", "Humayun ko haraya"]),
          (1555, "1555", ["Humayun", "wapas"])]
    tl = Timeline(ev, t0=1.5, t1=20.0, y=480, x0=220, x1=1700, dur=d, even=True,
                  footer="Sher Shah: Grand Trunk Road ka vistaar, chaandi ka 'rupiya'", footer_t=24.0)
    return d, 1526, [tl], None


# ------------------------------------------------------------------ S12
AKBAR = [(64.5, 34.5), (70, 36.5), (75, 35), (77, 32.5), (80.5, 29.5), (84, 27.5), (88.5, 27), (92, 25.5), (90.5, 22),
         (87, 21), (85, 21.5), (82, 22.5), (79, 21), (77, 21.5), (74.5, 20.5), (72.5, 20.5), (70, 21), (68, 23.5),
         (66.5, 25.5), (63, 28.5)]
AURANG = [(64.5, 34.5), (70, 36.5), (75, 35), (77, 32.5), (80.5, 29.5), (84, 27.5), (88.5, 27), (92, 25.5), (90.5, 22),
          (87, 21), (85.5, 19.5), (82.5, 16.8), (80.3, 15.0), (80.2, 12.5), (78.5, 11.5), (76.5, 12.0), (74.6, 13.8),
          (73.4, 16.5), (72.7, 19.5), (72.5, 21.0), (70, 21), (68, 23.5), (66.5, 25.5), (63, 28.5)]


def s12():
    d = 45
    m = MapLayer(cam((0, 1.0, 79, 21.5), (d, 1.1, 79.5, 25)),
                 cities=[city("Agra", 78.01, 27.18, 1.5, big=True, dx=16, dy=-2),
                         city("Fatehpur Sikri", 77.66, 27.09, 32.0, dx=-16, anchor="r", dy=-36, font=22),
                         city("Panipat", 76.97, 29.39, 6.0, dx=-16, anchor="r", dy=-14, color=(1, 0.5, 0.4))],
                 regions=[dict(geom=region(AKBAR, 1.0), origin=(78.01, 27.18), t0=3.0, t1=20.0, color=GOLD_HI,
                               label="MUGHAL", label_at=(76.0, 24.5), label_size=30)])
    return d, 1556, [m, LeftShade(0.4),
                     map_text(["Panipat II (1556): Hemu ki haar", "Mansabdari, Todar Mal ki lagaan vyavastha",
                               "Sulh-i-kul: sab dharmon ke saath sahishnuta; Fatehpur Sikri"], d,
                              heading="Akbar (1556–1605)", times=[6.0, 18.0, 30.0]), Note()], None


# ------------------------------------------------------------------ S13
def s13():
    d = 30
    polys = ic2.horse_rider_poly()

    def rider(ctx, t, glow):
        a = ep(t, 1.0, 2.5)
        if a <= 0:
            return
        bob = 8 * math.sin(t * 7)
        x = 1420 + 30 * math.sin(t * 0.4)
        ctx.save()
        ctx.translate(x, 520 + bob)
        ctx.scale(330, 330)
        for poly in polys:
            ctx.move_to(*poly[0])
            for q in poly[1:]:
                ctx.line_to(*q)
            ctx.close_path()
        ctx.restore()
        ctx.set_source_rgba(0.92, 0.66, 0.3, a * (0.6 if glow else 0.95))
        ctx.fill()
        # dust
        if not glow:
            for k in range(14):
                ph = (t * 0.9 + k / 14) % 1
                dx = 1420 - 250 - 260 * ph
                dy = 720 - 40 * math.sin(k * 1.7) - 50 * ph
                ctx.arc(dx, dy, 6 + 22 * ph, 0, 2 * math.pi)
                ctx.set_source_rgba(0.6, 0.45, 0.3, a * 0.25 * (1 - ph))
                ctx.fill()
    return d, 1576, [Fn(rider), side_text(["Maharana Pratap ne Akbar ki sena ka saamna kiya",
                                           "Jeevan bhar Mewar ke liye sangharsh kiya"], d, heading="Haldighati (1576)",
                                          width=860)], None


# ------------------------------------------------------------------ S14
def s14():
    d = 40
    taj = Icon(xform(ic2.taj_mahal(), 1440, 520, 380), 2.0, 16.0, color=GOLD_HI, width=2.4)

    def reflection(ctx, t, glow):
        if glow:
            return
        a = ep(t, 15, 18) * 0.25
        if a > 0:
            import cairo
            g = cairo.LinearGradient(0, 800, 0, 1000)
            g.add_color_stop_rgba(0, 0.4, 0.75, 0.85, a)
            g.add_color_stop_rgba(1, 0.4, 0.75, 0.85, 0)
            ctx.rectangle(1440 - 300, 800, 600, 200); ctx.set_source(g); ctx.fill()
    return d, 1615, [taj,
                     side_text(["Jahangir: Nur Jahan; Angrez doot Thomas Roe (1615)",
                                "Shah Jahan: Taj Mahal, Lal Qila, Jama Masjid", "Mughal sthapatya ka shikhar"], d,
                               width=860, times=[2.0, 12.0, 24.0])], None


# ------------------------------------------------------------------ S15
def s15():
    d = 40
    m = MapLayer(cam((0, 1.0, 79, 21.5), (d, 1.05, 79, 21)),
                 cities=[city("Delhi", 77.21, 28.61, 1.0, big=True, dx=16, dy=-2)],
                 regions=[dict(geom=region(AURANG, 1.0), origin=(77.21, 28.61), t0=2.0, t1=12.0, color=GOLD_HI,
                               label="MUGHAL (ADHIKTAM)", label_at=(78.0, 21.5), label_size=28)])
    return d, 1658, [m, LeftShade(0.4),
                     map_text(["1679: jizya dobara laagu", "1675: Guru Tegh Bahadur ki shahadat",
                               "1699: Guru Gobind Singh ne Khalsa banaya"], d,
                              heading="Aurangzeb (1658–1707): sabse bada Mughal vistaar"), Note()], None


# ------------------------------------------------------------------ S16
def s16():
    d = 45
    return d, 1674, [ic2.HillFort(1450, 900, 260, 1.0, 30.0),
                     side_text(["Guerrilla yuddh, mazboot nausena, Ashtapradhan mantrimandal", "1666: Agra se bach nikle",
                                "1674: Raigad mein rajyabhishek"], d,
                               heading="Chhatrapati Shivaji Maharaj (1630–1680)", width=880, times=[8.0, 18.0, 29.5])], None


# ------------------------------------------------------------------ S17
def s17():
    d = 35
    ev = [(1707, "1707", ["Aurangzeb ki maut", "→ Mughal kamzor"]), (1739, "1739", ["Nadir Shah ne", "Delhi loota"]),
          (1750, "Peshwa daur", ["Peshwaon ke under", "Maratha phaile"]),
          (1761, "1761", ["Panipat III: Abdali se", "Maratha haare"])]
    tl = Timeline(ev, t0=1.0, t1=16.0, y=460, x0=220, x1=1700, dur=d, even=True,
                  footer=["Aur samundar ke raste aa chuke the... Europe ke vyapari.", "Aage: British Raj"], footer_t=20.0)
    return d, 1761, [tl], None


SCENES = [s1, s2, s3, s4, s5, s6, s7, s8, s9, s10, s11, s12, s13, s14, s15, s16, s17]
PREV_PART_LAST_YEAR = 606

# scenes with narration placed (pivot = narration start); filled as voice arrives
TEMPO = 0.9
VOICED = {1: 1.0, 2: 1.0, 3: 1.0, 4: 1.0, 5: 1.0}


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
