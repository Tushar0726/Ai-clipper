"""ADHYAY 4 — AAZAD BHARAT (1947 se aaj tak). Scene data."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from engine.cine import (BODY_FONT, CREAM, GOLD_HI, HEAD_FONT, SAFFRON, Border, Compare, Fn, LeftShade, MapLayer,  # noqa
                         Note, Number, Quote, Scene, TextBlock, Timeline, Title, Watermark, Window, geo, region)
from engine.core import ease, ep, prog, txt  # noqa: E402
from engine import icons3 as ic3  # noqa: E402
from script.part1 import REDC, TEALC, cam, city, map_text, side_text  # noqa: E402
from script.part3 import top_line  # noqa: E402

INDIA = [(68.2, 23.6), (70.5, 20.7), (72.8, 19.0), (73.6, 16.0), (74.6, 13.8), (76.2, 9.0), (77.5, 8.1), (78.3, 9.2),
         (79.9, 10.3), (80.3, 13.4), (81.5, 16.3), (84.2, 18.2), (86.6, 20.0), (87.5, 21.6), (88.7, 22.0), (89.0, 26.2),
         (92.0, 26.8), (95.5, 28.0), (96.0, 27.2), (93.0, 24.0), (91.5, 23.0), (88.5, 24.5), (88.0, 27.2), (84.5, 27.5),
         (80.6, 29.6), (78.8, 31.0), (77.8, 35.5), (74.5, 37.0), (73.7, 34.5), (74.5, 32.5), (74.7, 31.2), (73.9, 30.4),
         (71.2, 27.9), (69.6, 26.6), (70.2, 25.4)]


# ------------------------------------------------------------------ S1
def s1():
    return 25, 1947, [ic3.TricolourSweep(0.3, 2.8), Border(1.0, 6.0),
                      Title("AAZAD BHARAT", "1947 se aaj tak", label="ADHYAY 4", y=390, size=96, dur=25)], None


# ------------------------------------------------------------------ S2
def s2():
    d = 30

    def gandhi(ctx, t, glow):
        if glow:
            return
        a = ep(t, 19.0, 20.5)
        if a <= 0:
            return
        ctx.set_source_rgba(0, 0, 0, 0.35 * a); ctx.paint()
        txt("30 Jan 1948: Mahatma Gandhi ki hatya", HEAD_FONT, 60, CREAM, 700).draw(ctx, 960, 480 + 18 * (1 - a), a,
                                                                                   anchor="c")
    return d, 1947, [Quote("Tryst with Destiny", "Jawaharlal Nehru, 14-15 Aug 1947 ki aadhi raat", t0=1.0, size=96,
                           width=1500, t_out=17.0), Fn(gandhi, overlay=True)], None


# ------------------------------------------------------------------ S3
def india_points(n, seed=2):
    from shapely.geometry import Point, Polygon
    poly = Polygon(INDIA).buffer(0).intersection(geo()["land"])
    minx, miny, maxx, maxy = poly.bounds
    rnd = random.Random(seed)
    pts = []
    while len(pts) < n:
        x, y = rnd.uniform(minx, maxx), rnd.uniform(miny, maxy)
        if poly.contains(Point(x, y)):
            pts.append((x, y))
    return pts


def s3():
    d = 40
    pr = geo()["proj"]
    pts = india_points(140)
    targets = [pr(x, y) for x, y in pts]
    m = MapLayer(cam((0, 1.0, 79, 21.5)),
                 cities=[city("Hyderabad", 78.48, 17.39, 14.0, big=True, dx=16, dy=-4),
                         city("Junagadh", 70.46, 21.52, 15.0, anchor="r", dx=-16, dy=-4),
                         city("Kashmir", 74.8, 34.08, 24.0, dx=16, dy=-4)],
                 regions=[dict(geom=region(INDIA, 0.3), origin=(78.5, 22.5), t0=6.5, t1=10.0, color=(1.0, 0.62, 0.2),
                               alpha=0.25, edge=0.8)])
    return d, 1947, [m, ic3.Converge(targets, 1.0, 7.0), LeftShade(0.3),
                     Number(560, "+", "riyasatein Bharat mein mili", t0=1.0, t1=6.0, y=140, size=150, x=440, cap_size=36,
                            cap_width=700),
                     TextBlock(["Sardar Patel aur V.P. Menon", "Hyderabad (Operation Polo, 1948), Junagadh",
                                "Kashmir: Oct 1947 vilay patra, 1947–48 yuddh"], dur=d, x=110, width=760, y=520,
                               times=[8.0, 14.0, 24.0]), Note()], None


# ------------------------------------------------------------------ S4
def s4():
    d = 40
    return d, 1950, [ic3.OpenBook(1450, 470, 300, 1.0, flips=5, t_flip=3.0),
                     side_text(["Samvidhan: Drafting Committee adhyaksh Dr. B.R. Ambedkar",
                                "Apnaya: 26 Nov 1949 (Samvidhan Diwas)", "Laagu: 26 Jan 1950 (Ganatantra Diwas)",
                                "Pehla aam chunav 1951–52"], d, width=860, times=[2.0, 10.0, 17.0, 25.0])], None


# ------------------------------------------------------------------ S5
def s5():
    d = 40
    return d, 1951, [Watermark("1951", x=1620, y=300, size=260),
                     side_text(["IIT, bade baandh (Bhakra Nangal)", "1956: bhasha ke aadhaar par rajyon ka punargathan",
                                "Gutnirpeksh Andolan (NAM); 1961 Goa aazad"], d,
                               heading="Nehru yug: Panchvarshiya Yojanayein (1951 se)", width=1100)], "1950s"


# ------------------------------------------------------------------ S6
def s6():
    d = 35
    ev = [(1962, "1962", ["China yuddh"]), (1964, "1964", ["Nehru ki maut"]),
          (1965, "1965", ["Pakistan yuddh; Shastri:", "\"Jai Jawan Jai Kisan\""]), (1966, "1966", ["Tashkent"])]
    return d, 1966, [Timeline(ev, t0=1.5, t1=20.0, y=520, x0=220, x1=1700, dur=d, even=True)], "1960s"


# ------------------------------------------------------------------ S7
def s7():
    d = 40
    return d, 1969, [ic3.Wheat(1450, 860, 16, 1.5, 6.0),
                     side_text(["Hari Kranti (1960s ke ant se): M.S. Swaminathan", "Anaaj mein aatmanirbharta ki or",
                                "1969: Bank rashtriyakaran; ISRO ki sthapna (Vikram Sarabhai)"], d, width=860)], "1960s–70s"


# ------------------------------------------------------------------ S8
def s8():
    d = 35
    return d, 1971, [Watermark("1971", x=1620, y=300, size=260),
                     side_text(["1971 yuddh → Bangladesh bana", "~93,000 Pakistani sainikon ne aatmasamarpan kiya",
                                "1974: Pokhran-I parmanu pareekshan"], d, width=1100)], None


# ------------------------------------------------------------------ S9
def s9():
    d = 35
    return d, 1975, [Fn(ic3.red_tint(0.18, 0.5)), Watermark("1975", x=1620, y=300, size=260),
                     side_text(["Aapatkal (Emergency): 25 June 1975 – 21 March 1977",
                                "Nagrik adhikar nilambit, press par sensorship", "1977: Janata Party sarkar, Morarji Desai PM"],
                               d, width=1100)], None


# ------------------------------------------------------------------ S10
def s10():
    d = 40
    ev = [(1983, "1983", ["Cricket World", "Cup jeet"]), (1984.4, "June 1984", ["Operation", "Blue Star"]),
          (1984.8, "31 Oct 1984", ["Indira Gandhi ki hatya,", "phir Sikh-virodhi dange"]),
          (1984.9, "Dec 1984", ["Bhopal gas", "trasadi"]), (1985, "Rajiv Gandhi", ["computer & telecom", "par zor"]),
          (1991, "1991", ["Rajiv Gandhi", "ki hatya"])]
    return d, 1991, [Timeline(ev, t0=1.5, t1=26.0, y=520, x0=200, x1=1720, dur=d, even=True)], "1980s"


# ------------------------------------------------------------------ S11
def s11():
    d = 40
    return d, 1991, [Compare("1991: Arthik sankat → Sudhar", "Pehle",
                             ["Videshi mudra sirf kuch hafton ke aayat ke liye", "License Raj"], "Baad mein",
                             ["Udarikaran, Nijikaran, Vaishvikaran (LPG)", "PM P.V. Narasimha Rao, Vitt Mantri Manmohan Singh"],
                             d, times=[3.0, 9.0, 16.0, 23.0])], None


# ------------------------------------------------------------------ S12
def s12():
    d = 35
    ev = [(1990, "1990", ["Mandal Commission", "laagu"]), (1992, "1992", ["Babri Masjid", "vidhwans"]),
          (1998, "May 1998", ["Pokhran-II", "(PM Vajpayee)"]), (1999, "1999", ["Kargil yuddh"])]
    return d, 1999, [Timeline(ev, t0=1.5, t1=20.0, y=520, x0=220, x1=1700, dur=d, even=True)], "1990s"


# ------------------------------------------------------------------ S13
def s13():
    d = 40

    def rocket(ctx, t, glow):
        a = ep(t, 3.0, 4.0)
        if a <= 0:
            return
        y = 330 - 20 * math.sin(t * 1.2)
        ic3.draw_rocket(ctx, 1720, y, 55, ang=0.35, flame=0.8, t=t, glow=glow, alpha=a)
    return d, 2004, [ic3.Laptop(1400, 620, 230, 1.0), Fn(rocket),
                     side_text(["2000s: IT boom, Bengaluru 'Silicon Valley'", "2004–14: PM Manmohan Singh",
                                "RTI (2005), MGNREGA (2005), Indo-US parmanu samjhauta (2008)",
                                "26/11 Mumbai aatanki hamla (2008)"], d, width=900, times=[2.0, 9.0, 16.0, 25.0])], "2000s"


# ------------------------------------------------------------------ S14
def s14():
    d = 35
    return d, 2023, [ic3.RocketLaunch(1450, 980, 1.0, 5.0, 13.0, t_land=22.0),
                     side_text(["Chandrayaan-1 (2008): chaand par paani ke saboot",
                               "Mangalyaan (2014): pehli koshish mein Mangal ki kaksha",
                               "Chandrayaan-3 (23 Aug 2023): chaand ke dakshini dhruv ke paas utarne wala pehla desh"], d,
                               width=860, times=[5.0, 13.0, 21.0])], "2008–2023"


# ------------------------------------------------------------------ S15
def s15():
    d = 40
    ev = [(2014, "2014", ["Narendra Modi PM"]), (2016, "Nov 2016", ["Notebandi"]), (2017, "July 2017", ["GST laagu"]),
          (2019, "Aug 2019", ["Article 370", "hataya"]), (2020, "2020", ["COVID-19", "mahamari"]),
          (2023, "2023", ["G20 adhyakshata;", "UN anumaan: duniya ka", "sabse adhik jansankhya", "wala desh"]),
          (2024, "2024", ["Aam chunav: Modi", "teesri baar PM", "(gathbandhan sarkar)"])]
    return d, 2024, [Timeline(ev, t0=1.5, t1=28.0, y=530, x0=180, x1=1740, dur=d, even=True)], "2014–2024"


# ------------------------------------------------------------------ S16
SCRIPTS = [("अ", 77.5, 27.0), ("অ", 88.0, 23.0), ("ਅ", 75.5, 31.0), ("અ", 71.5, 22.6), ("ଅ", 85.0, 20.5),
           ("அ", 78.5, 11.0), ("ಅ", 76.0, 14.5), ("അ", 76.4, 9.6), ("ک", 74.8, 34.0), ("ا", 70.5, 27.0)]


def s16():
    d = 35

    def glyphs(ctx, t, glow, mp, lw):
        for i, (g, lon, lat) in enumerate(SCRIPTS):
            a = ep(t, 1.5 + 0.5 * i, 2.3 + 0.5 * i)
            if a <= 0:
                continue
            x, y = mp.proj(lon, lat)
            y += 6 * math.sin(t * 0.9 + i)
            txt(g, "FreeSerif", 54, SAFFRON if not glow else "#FFD58A", 700).draw(ctx, x, y - 30, a * (0.95 if not glow else 0.5),
                                                                                  anchor="c")
    m = MapLayer(cam((0, 1.0, 79, 21.5), (d, 1.08, 79, 21.5)), extra=glyphs,
                 regions=[dict(geom=region(INDIA, 0.3), origin=(78.5, 22.5), t0=0.5, t1=4.0, color=(1.0, 0.62, 0.2),
                               alpha=0.18, edge=0.6)])
    return d, 2024, [m, LeftShade(0.3),
                     map_text(["22 anusuchit bhashayein, anek dharm aur sanskritiyan", "Duniya ka sabse bada loktantra",
                               "Anekta mein Ekta"], d, times=[2.0, 11.0, 20.0]), Note()], None


# ------------------------------------------------------------------ S17
def s17():
    d = 35
    ev = [(-3300, "3300 BCE", ["Sindhu Ghati"]), (-321, "321 BCE", ["Maurya"]), (320, "320 CE", ["Gupta"]),
          (1206, "1206", ["Delhi Sultanate"]), (1526, "1526", ["Mughal"]), (1857, "1857", ["Kranti"]),
          (1947, "1947", ["Azaadi"]), (2024, "2024", ["Aaj"])]
    tl = Timeline(ev, t0=1.0, t1=14.0, y=470, x0=180, x1=1740, dur=d, even=True,
                  footer=["5000+ saal ka safar... aur kahani jaari hai", "BHARAT KA ITIHAAS — Samaapt"], footer_t=18.0)
    return d, 2024, [Window(tl, 0.0, d + 1, zoom_from=1.5, zoom_to=1.0, cy=520, fade=0.01, drift=-0.04)], "3300 BCE → 2024"


# ------------------------------------------------------------------ S18 (Outro)
def s18():
    d = 24
    import cairo

    def button(ctx, x, y, w, h, label, t0, t, fill, fg):
        from engine.core import ease_back
        a = ease_back(prog(t, t0, t0 + 0.6))
        if a <= 0:
            return
        ctx.save(); ctx.translate(x, y); ctx.scale(a, a)
        r = h / 2
        ctx.new_sub_path()
        ctx.arc(-w / 2 + r, 0, r, math.pi / 2, 3 * math.pi / 2); ctx.arc(w / 2 - r, 0, r, -math.pi / 2, math.pi / 2)
        ctx.close_path()
        ctx.set_source_rgba(*fill, 1); ctx.fill()
        txt(label, "Montserrat", 40, fg, 800, tracking=2).draw(ctx, 0, -27, 1, anchor="c")
        ctx.restore()

    def outro(ctx, t, glow):
        if glow:
            return
        # pulse on the follow button after it appears
        button(ctx, 700, 330, 300, 90, "LIKE", 3.2, t, (0.95, 0.91, 0.82), "#1a1410")
        pulse = 1 + 0.04 * math.sin(max(0, t - 5) * 6) * (t > 5)
        ctx.save(); ctx.translate(1180, 330); ctx.scale(pulse, pulse); ctx.translate(-1180, -330)
        button(ctx, 1180, 330, 460, 90, "FOLLOW  +", 4.4, t, (0.80, 0.12, 0.10), "#FFFFFF")
        ctx.restore()
        a = ep(t, 8.9, 9.9)
        txt("Aap kis kahaani ke baare mein jaanna chahte ho?", "Cinzel", 52, SAFFRON, 700).draw(
            ctx, 960, 470 + 16 * (1 - a), a, anchor="c")
        txt("Neeche comment karke batao  ↓", "Montserrat", 40, CREAM, 500).draw(ctx, 960, 555 + 16 * (1 - a), a, anchor="c")
        b = ep(t, 17.2, 18.2)
        txt("JAI HIND", "Cinzel", 96, CREAM, 800).draw(ctx, 960, 650, b, anchor="c", scale=1.1 - 0.1 * b)
        c = ep(t, 11.0, 12.0) * 0.75
        txt("Music: Kevin MacLeod (incompetech.com) — CC BY 4.0   ·   Maps approximate hain   ·   Visuals: code + AI",
            "Montserrat", 22, CREAM, 400).draw(ctx, 960, 980, c, anchor="c")
    m = MapLayer(cam((0, 1.25, 79, 21.5), (d, 1.0, 79, 21.5)),
                 regions=[dict(geom=region(INDIA, 0.3), origin=(78.5, 22.5), t0=0.3, t1=3.0, color=(1.0, 0.62, 0.2),
                               alpha=0.12, edge=0.4)])
    return d, 2024, [m, Fn(lambda ctx, t, glow: (ctx.set_source_rgba(0.06, 0.04, 0.03, 0.55), ctx.paint()) if not glow
                         else None, overlay=True), Fn(outro, overlay=True)], "Aage ki kahaani..."


SCENES = [s1, s2, s3, s4, s5, s6, s7, s8, s9, s10, s11, s12, s13, s14, s15, s16, s17, s18]
PREV_PART_LAST_YEAR = 1947
TEMPO = 0.9
VOICED = {18: 1.0}


def _plan():
    from engine.plan import make
    return make("part4", SCENES, VOICED, TEMPO)


def build(i, prev_year=None):
    return _plan()[0](i, prev_year)


def scene_dur(i):
    return _plan()[1](i)


_years = None


def years():
    global _years
    if _years is None:
        _years = [SCENES[i]()[1] for i in range(len(SCENES))]
    return _years
