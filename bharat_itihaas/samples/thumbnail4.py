"""Thumbnail v4: real documentary plates collage + 3D Devanagari title (reuses v3 helpers)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import thumbnail3 as T  # noqa: E402

PL = os.path.join(T.ROOT, "out", "plates")


def P(n):
    return os.path.join(PL, n + ".png")


img = T.collage([P("part1_s03"), P("part2_s14"), P("part4_s14")])
T.badge(img, 170, 165, 120, "25", "MIN")
T.title3d(img, T.W / 2, 95, "भारत का", T.F("RozhaOne-Regular.ttf", 170))
T.title3d(img, T.W / 2, 285, "सम्पूर्ण इतिहास", T.F("RozhaOne-Regular.ttf", 205))
T.ribbon(img, T.W / 2, 640, "5000 साल  |  सिंधु घाटी से चंद्रयान तक", T.F("Mukta-ExtraBold.ttf", 56))
T.era_strip(img, [
    (P("part1_s04"), (150, 0, 662, 512), "सिंधु"),
    (P("part1_s12"), (200, 0, 712, 512), "मौर्य"),
    (P("part1_s14"), (150, 0, 662, 512), "गुप्त"),
    (P("part2_s14"), (200, 0, 712, 512), "मुग़ल"),
    (P("part2_s16"), (300, 0, 812, 512), "मराठा"),
    (P("part3_s18"), (300, 0, 812, 512), "आज़ादी"),
    (P("part4_s14"), (200, 0, 712, 512), "चंद्रयान"),
])
os.makedirs(T.OUT, exist_ok=True)
out = os.path.join(T.OUT, "Bharat_Ka_Itihaas_thumbnail.jpg")
img.convert("RGB").resize((1280, 720), T.Image.LANCZOS).save(out, quality=94)
print(out)
