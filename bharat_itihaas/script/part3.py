"""ADHYAY 3 — BRITISH RAJ AUR AZAADI KI LADAI. Scene data."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from engine.cine import (BODY_FONT, CREAM, GOLD_HI, HEAD_FONT, SAFFRON, Border, Compare, Fn, LeftShade, MapLayer,  # noqa
                         Note, Number, Quote, Scene, TextBlock, Timeline, Title, Watermark, point_at, region,
                         smooth_poly)
from engine.core import ease, ep, prog, txt, partial_polyline  # noqa: E402
from engine import icons2 as ic2  # noqa: E402
from engine import icons3 as ic3  # noqa: E402
from script.part1 import CREAMC, REDC, TEALC, cam, centered_lines, city, map_text, side_text  # noqa: E402

BRIT = (0.85, 0.2, 0.18)


def top_line(s, t0, y=150, size=44, color=CREAM, wght=500):
    def f(ctx, t, glow):
        if glow:
            return
        a = ep(t, t0, t0 + 1.0)
        txt(s, BODY_FONT, size, color, wght).draw(ctx, 960, y + 16 * (1 - a), a, anchor="c")
    return Fn(f, overlay=True)


# ------------------------------------------------------------------ S1
def s1():
    return 25, 1498, [Border(0.3, 6.0),
                      Title("VYAPAARI SE SHAASAK TAK", "...aur Azaadi ka Sangharsh", label="ADHYAY 3", y=390, size=84,
                            dur=25)], "15th–20th sadi"


# ------------------------------------------------------------------ S2
def s2():
    d = 35
    ships = [((58, 12.5), (75.6, 11.3), 2.0, "Calicut"), ((58, 18), (73.7, 15.5), 9.0, "Goa"),
             ((92, 5.5), (80.25, 13.4), 23.0, "Pulicat"), ((93, 9.5), (79.9, 11.95), 24.0, "Pondicherry")]

    def boats(ctx, t, glow, mp, lw):
        for (a, b, t0, _) in ships:
            p = ease(prog(t, t0, t0 + 4.0))
            if p <= 0:
                continue
            (x0, y0), (x1, y1) = mp.proj(*a), mp.proj(*b)
            x, y = x0 + (x1 - x0) * p, y0 + (y1 - y0) * p
            ic2.draw_ship(ctx, x, y - 8 * lw, 0, 16 * lw, 1 - 0.5 * ep(t, t0 + 4.5, t0 + 6))
    m = MapLayer(cam((0, 1.0, 79, 21.5), (4, 1.3, 77, 16)),
                 cities=[city("Calicut (1498)", 75.78, 11.25, 5.5, big=True, anchor="r", dx=-18, dy=-4),
                         city("Goa (1510)", 73.83, 15.49, 12.5, big=True, anchor="r", dx=-18, dy=-4),
                         city("Pulicat (Dutch)", 80.32, 13.42, 26.5, dx=18, dy=-30, font=22),
                         city("Pondicherry (French)", 79.83, 11.93, 27.5, dx=18, dy=-2, font=22)],
                 arrows=[dict(pts=[a, b], t0=t0, t1=t0 + 4.0, color=TEALC, dashed=True, head=False)
                         for (a, b, t0, _) in ships], extra=boats)
    return d, 1498, [m, LeftShade(0.4),
                     map_text(["1498: Vasco da Gama, Calicut", "1510: Portuguese ka Goa par kabza",
                               "1600: English East India Company bani", "Dutch, French bhi aaye"], d,
                              times=[2.0, 9.0, 16.0, 23.0]), Note()], None


# ------------------------------------------------------------------ S3
def s3():
    d = 40
    return d, 1757, [ic3.CoinChest(1450, 520, 230, 1.0, 22.0, 34.0),
                     side_text(["Plassey (1757): Robert Clive vs Siraj-ud-Daulah", "Mir Jafar ka dhokha",
                                "Buxar (1764) → 1765 mein Bengal ki Diwani (tax ka haq)"], d, width=860,
                               times=[2.0, 11.0, 20.0])], None


# ------------------------------------------------------------------ S4
def s4():
    d = 40
    R = [dict(geom=region([(84, 27), (88.8, 27), (90, 24.5), (89, 21.8), (86.5, 21.5), (84, 23.5)], 0.5),
              origin=(88.36, 22.57), t0=1.0, t1=4.0, color=BRIT, alpha=0.38),
         dict(geom=region([(76, 15), (80.3, 16), (80.3, 10), (78, 8), (76.5, 9.5), (75.6, 12.5)], 0.5),
              origin=(80.27, 13.08), t0=3.0, t1=7.0, color=BRIT, alpha=0.38),
         dict(geom=region([(72.6, 21.5), (78, 23.5), (82, 22.5), (83, 19), (79, 16), (74, 15.5), (72.8, 18)], 0.6),
              origin=(73.86, 18.52), t0=11.0, t1=15.0, color=BRIT, alpha=0.38),
         dict(geom=region([(77, 30.5), (80.5, 29), (84, 27), (84, 24), (80, 24), (77, 26)], 0.5),
              origin=(80.9, 26.8), t0=12.0, t1=16.0, color=BRIT, alpha=0.38),
         dict(geom=region([(71, 30), (73.5, 34.5), (76.5, 33), (76.5, 30.5), (74, 29), (71.5, 28.8)], 0.5),
              origin=(74.34, 31.55), t0=28.0, t1=31.0, color=BRIT, alpha=0.38)]
    m = MapLayer(cam((0, 1.0, 79, 21.5), (d, 1.08, 79, 22)), regions=R,
                 cities=[city("Seringapatam", 76.69, 12.42, 2.5, anchor="r", dx=-16, dy=-4, color=(1, 0.5, 0.4)),
                         city("Lahore", 74.34, 31.55, 28.0, anchor="r", dx=-16, dy=-4)])
    return d, 1799, [m, LeftShade(0.4),
                     map_text(["Tipu Sultan ki maut, Seringapatam (1799)", "Maratha 1818 tak haare",
                               "Subsidiary Alliance (Wellesley), Doctrine of Lapse (Dalhousie)", "1849: Punjab bhi kabze mein"],
                              d, times=[2.0, 11.0, 19.0, 28.0]), Note()], "1765–1849"


# ------------------------------------------------------------------ S5
def s5():
    d = 35
    return d, 1770, [Compare("Arthik nuksaan", "Nuksaan", ["Bengal akaal (1770)", "Bharatiya kapda udyog tabaah"],
                             "Siddhant", ["Dadabhai Naoroji: 'Drain of Wealth' siddhant — dhan Britain ja raha tha"], d,
                             times=[2.5, 8.0, 15.0])], None


# ------------------------------------------------------------------ S6
def s6():
    d = 40
    return d, 1829, [ic3.Train(900, 25.0, 33.0, x0=1050, x1=1820, s=1.1, label="1853: pehli train, Bombay–Thane"),
                     side_text(["Raja Ram Mohan Roy → Sati pratha band (1829)",
                                "Vidyasagar → Vidhwa punarvivah kanoon (1856)",
                                "Savitribai & Jyotiba Phule: ladkiyon ka school (1848)"], d, heading="Samaj sudhar",
                               width=1150, times=[3.0, 10.0, 17.0])], "19th sadi"


# ------------------------------------------------------------------ S7
def s7():
    d = 45
    red = (1.0, 0.35, 0.3)
    m = MapLayer(cam((0, 1.0, 79, 21.5), (4, 1.8, 79.5, 27)),
                 cities=[city("Meerut", 77.71, 28.98, 5.0, big=True, color=red, dx=16, dy=-40),
                         city("Delhi", 77.21, 28.61, 7.0, big=True, color=red, anchor="r", dx=-16, dy=-4),
                         city("Lucknow", 80.95, 26.85, 9.0, big=True, color=red, dx=16, dy=-36),
                         city("Kanpur", 80.33, 26.45, 10.0, big=True, color=red, anchor="r", dx=-16, dy=4),
                         city("Jhansi", 78.57, 25.45, 11.0, big=True, color=red, anchor="r", dx=-16, dy=-4)])
    return d, 1857, [m, LeftShade(0.4),
                     map_text(["Mangal Pandey, phir 10 May Meerut se vidroh",
                               "Bahadur Shah Zafar, Rani Lakshmibai, Tantia Tope, Nana Saheb, Begum Hazrat Mahal, Kunwar Singh",
                               "1858: Company khatam, ab seedha British Crown ka raaj"], d, heading="1857 ki Kranti",
                              times=[3.0, 12.0, 26.0]), Note()], None


# ------------------------------------------------------------------ S8
def s8():
    d = 35
    return d, 1885, [Watermark("1885", x=1500, y=330, size=280),
                     side_text(["1885: Indian National Congress bani (pehle adhyaksh W.C. Bonnerjee)",
                                "Naram dal: Gokhale, Naoroji", "Garam dal: Lal-Bal-Pal"], d, width=1150)], None


# ------------------------------------------------------------------ S9
def s9():
    return 25, 1908, [Quote("Swaraj mera janmsiddh adhikar hai, aur main ise lekar rahunga", "Bal Gangadhar Tilak",
                            t0=1.0, size=64, width=1500)], "~1900s"


# ------------------------------------------------------------------ S10
def s10():
    d = 35
    ev = [(1905, "1905", ["Bengal vibhajan (Curzon)", "→ Swadeshi andolan"]), (1906, "1906", ["Muslim League"]),
          (1911, "1911", ["Vibhajan radd, rajdhani", "Calcutta se Delhi"]),
          (1915, "1915", ["Gandhi South Africa", "se wapas"]), (1917, "1917", ["Champaran", "satyagraha"])]
    return d, 1917, [Timeline(ev, t0=1.5, t1=22.0, y=520, x0=200, x1=1720, dur=d, even=True)], None


# ------------------------------------------------------------------ S11
def s11():
    d = 40
    return d, 1919, [Fn(ic3.red_tint(0.3, 0.0)), ic3.WallGate(1080, 1820, 900, 420, 1.0, 6.0),
                     side_text(["13 April 1919: Jallianwala Bagh, Amritsar",
                                "General Dyer ke hukm par nihathe logon par goliyan", "Rowlatt Act ke virodh ke beech",
                                "Poore desh mein gussa"], d, width=900, center_y=330)], None


# ------------------------------------------------------------------ S12
def s12():
    d = 35

    def flames(ctx, t, glow):
        a = ep(t, 8.0, 9.5)
        if a <= 0:
            return
        import random
        rnd = random.Random(2)
        for k in range(26):
            x = 1300 + rnd.uniform(-220, 220)
            ph = (t * 0.9 + rnd.random()) % 1
            y = 880 - 300 * ph
            r = 30 * (1 - ph) + 6
            ctx.arc(x + 20 * math.sin(t * 3 + k), y, r, 0, 2 * math.pi)
            ctx.set_source_rgba(1.0, 0.45 + 0.4 * ph, 0.15, a * 0.6 * (1 - ph))
            ctx.fill()
    return d, 1920, [Watermark("1920", x=1500, y=300, size=260), Fn(flames),
                     side_text(["Videshi kapde jale, school-court ka bahishkar",
                                "Chauri Chaura (1922) ki hinsa ke baad Gandhi ne andolan roka"], d,
                               heading="Asahyog Andolan (1920–22) + Khilafat", width=900)], None


# ------------------------------------------------------------------ S13
def s13():
    d = 40
    return d, 1931, [ic3.ThreeBusts(1450, 480, 150, 14.0, date="23 March 1931", t_date=16.0),
                     side_text(["Krantikari: Kakori (1925), HSRA", "Simon Commission ka virodh (1928), Lala Lajpat Rai ki maut",
                                "Bhagat Singh, Sukhdev, Rajguru: faansi 23 March 1931", "Chandrashekhar Azad (1931)"], d,
                               width=860, times=[2.0, 8.0, 14.0, 24.0])], None


# ------------------------------------------------------------------ S14
DANDI = [(72.58, 23.06), (72.95, 22.55), (73.0, 21.7), (72.83, 21.17), (72.80, 20.89)]


def s14():
    d = 45

    def walk(ctx, t, glow, mp, lw):
        p = ease(prog(t, 14.0, 28.0))
        pts = smooth_poly([mp.proj(*q) for q in DANDI])
        if p > 0:
            ctx.set_source_rgba(*GOLD_HI, 0.9)
            ctx.set_line_width(4 * lw)
            ctx.set_dash([4 * lw, 10 * lw])
            partial_polyline(ctx, pts, p)
            ctx.stroke()
            ctx.set_dash([])
            x, y = point_at(pts, p)
            ctx.arc(x, y, 9 * lw, 0, 2 * math.pi); ctx.set_source_rgba(1, 1, 1, 1); ctx.fill()
        h = ease(prog(t, 28.5, 33.0))
        if h > 0:
            x, y = mp.proj(*DANDI[-1])
            y += 40 * lw
            y += 30 * lw
            ctx.move_to(x - 38 * lw * h, y); ctx.line_to(x, y - 32 * lw * h); ctx.line_to(x + 38 * lw * h, y)
            ctx.close_path()
            ctx.set_source_rgba(0.97, 0.97, 0.95, 0.95 if not glow else 0.6); ctx.fill()
            if not glow:
                txt("NAMAK", HEAD_FONT, int(22 * lw), SAFFRON, 700).draw(ctx, x, y + 4 * lw, h, anchor="c")
    m = MapLayer(cam((0, 1.0, 79, 21.5), (12, 1.0, 79, 21.5), (15, 3.4, 73.6, 22.0)),
                 cities=[city("Lahore", 74.34, 31.55, 2.0, big=True, dx=16, dy=-4, t_out=12.0),
                         city("Sabarmati", 72.58, 23.06, 14.0, dx=16, dy=-30, size=5),
                         city("Dandi", 72.80, 20.89, 27.0, anchor="r", dx=-16, dy=-10, size=5)], extra=walk)
    return d, 1930, [m, LeftShade(0.4),
                     map_text(["1929 Lahore: Purna Swaraj ka sankalp", "Dandi March: 12 March – 6 April 1930",
                               "Namak kanoon toda → Savinay Avagya Andolan"], d, times=[2.0, 14.0, 28.5]), Note()], None


# ------------------------------------------------------------------ S15
def s15():
    d = 30
    return d, 1932, [Watermark("1932", x=1500, y=300, size=260),
                     side_text(["Poona Pact (1932): Gandhi aur Dr. B.R. Ambedkar", "Government of India Act 1935, chunav 1937"],
                               d, heading="Gol Mez Sammelan (London)", width=1100)], "1930s"


# ------------------------------------------------------------------ S16
def s16():
    d = 40
    return d, 1942, [top_line("8 August 1942: Bharat Chhodo Andolan", 1.0, y=170, size=48, color=SAFFRON, wght=700),
                     Quote("Karo ya Maro", "Gandhi", t0=8.0, size=110, width=1400, y=440),
                     top_line("Lagbhag saare bade neta jail mein", 20.0, y=820, size=44)], None


# ------------------------------------------------------------------ S17
def s17():
    d = 40
    return d, 1943, [ic3.March(1420, 900, 1.0),
                     side_text(["Subhas Chandra Bose: Azad Hind Fauj (INA)", "Azad Hind sarkar (1943)",
                                "INA trials (1945), Nausena vidroh (1946): British pakad kamzor"], d, width=800,
                               center_y=420)], None


# ------------------------------------------------------------------ S18
def s18():
    d = 40
    ev = [(1946.0, "1946", ["Cabinet Mission"]), (1946.6, "16 Aug 1946", ["Direct Action Day,", "dange"]),
          (1947.4, "3 June 1947", ["Mountbatten Plan"]), (1947.6, "15 Aug 1947", ["AZAADI"])]
    tl = Timeline(ev, t0=1.5, t1=22.0, y=520, x0=200, x1=1720, dur=d, even=True,
                  finale=lambda ctx, t, glow, x, y, tr: ic3.tricolour_burst(ctx, t, glow, x, y, tr + 0.3))
    return d, 1947, [tl], None


# ------------------------------------------------------------------ S19
PUNJAB = [(74.7, 32.6), (74.55, 31.6), (74.4, 31.1), (73.95, 30.4), (73.3, 29.9)]
BENGAL = [(88.2, 26.4), (88.5, 25.4), (88.2, 24.8), (88.7, 24.2), (88.9, 23.3), (89.0, 22.0)]


def s19():
    d = 40

    def lines(ctx, t, glow, mp, lw):
        for pts, t0 in ((PUNJAB, 3.0), (BENGAL, 5.0)):
            p = ease(prog(t, t0, t0 + 3.0))
            if p <= 0:
                continue
            P = [mp.proj(*q) for q in pts]
            ctx.set_source_rgba(1.0, 0.35, 0.3, 0.95)
            ctx.set_line_width((6 if glow else 3.5) * lw)
            ctx.set_dash([12 * lw, 8 * lw])
            partial_polyline(ctx, P, p)
            ctx.stroke()
            ctx.set_dash([])
    m = MapLayer(cam((0, 1.0, 79, 21.5), (3, 1.25, 81, 25)),
                 cities=[city("Punjab", 74.5, 31.2, 3.5, size=4, pulse=False, dx=16, dy=-40),
                         city("Bengal", 88.6, 23.8, 5.5, size=4, pulse=False, dx=16, dy=-10)], extra=lines)
    return d, 1947, [m, LeftShade(0.3),
                     Number(1, " crore+", "log beghar hue (anumaan 1–2 crore)", t0=8.0, t1=11.0, y=150, size=130,
                            x=440, cap_size=34, cap_width=680),
                     TextBlock(["Laakhon ki jaan gayi", "Itihaas ka sabse dardnaak adhyay"], heading="Azaadi ke saath Vibhajan",
                               dur=d, x=110, width=760, y=560, times=[16.0, 24.0], start=1.0), Note()], None


# ------------------------------------------------------------------ S20
def s20():
    return 25, 1947, [Border(0.3, 5.0),
                      Fn(lambda ctx, t, glow: ic3.tricolour_burst(ctx, t, glow, 960, 300, 2.0)),
                      Title("15 AUGUST 1947", "Aage: Aazad Bharat ka safar", y=390, size=96, dur=25)], None


SCENES = [s1, s2, s3, s4, s5, s6, s7, s8, s9, s10, s11, s12, s13, s14, s15, s16, s17, s18, s19, s20]
PREV_PART_LAST_YEAR = 1761
TEMPO = 0.9
VOICED = {}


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
