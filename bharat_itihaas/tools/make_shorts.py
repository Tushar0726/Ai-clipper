"""Vertical Shorts (1080x1920) from the documentary's voiced part videos: blurred fill + framed clip + hook text."""
import json
import os
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "samples"))
import channel_brand as cb  # noqa: E402

OUT = os.path.join(os.path.dirname(ROOT), "TY_Chronicles_Shorts")
SHORTS = [  # (file name, part, scene, hook line 1, hook line 2)
    ("01_Indus_Script_Mystery", "part1", 5, "5000 SAAL PURANI LIPI", "jo aaj tak koi padh nahi paya"),
    ("02_Ashoka_Kalinga", "part1", 12, "EK YUDDH NE", "samrat ko hi badal diya"),
    ("03_Haldighati_1576", "part2", 13, "HALDIGHATI 1576", "Maharana Pratap vs Mughal sena"),
    ("04_Jallianwala_Bagh_1919", "part3", 11, "13 APRIL 1919", "Jallianwala Bagh ka sach"),
    ("05_Chandrayaan_3", "part4", 14, "CHAND KE SOUTH POLE PAR", "sabse pehle pahuncha Bharat"),
]
VY, VH = 640, 608   # where the 16:9 clip sits


def overlay(path, l1, l2):
    W, H = 1080, 1920
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    # dark gradient panels top/bottom for readability
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(sh)
    d.rectangle((0, 0, W, VY - 10), fill=(0, 0, 0, 120)); d.rectangle((0, VY + VH + 10, W, H), fill=(0, 0, 0, 120))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(30)))
    size = 100   # shrink until the hook fits inside 900 px (safe from phone edges and UI)
    while cb.F("Montserrat.ttf", size, 900).getlength(l1) > 900:
        size -= 2
    cb.gold_text(img, (W / 2, 380), l1, cb.F("Montserrat.ttf", size, 900), depth=5, glow=20)
    d = ImageDraw.Draw(img)
    s2 = 54
    while cb.F("Montserrat.ttf", s2, 700).getlength(l2) > 900:
        s2 -= 2
    d.text((W / 2, 500), l2, font=cb.F("Montserrat.ttf", s2, 700), fill=(255, 255, 255), anchor="mm",
           stroke_width=4, stroke_fill=(0, 0, 0))
    # gold frame around the clip
    d.rectangle((0, VY - 6, W, VY), fill=(232, 170, 60)); d.rectangle((0, VY + VH, W, VY + VH + 6), fill=(232, 170, 60))
    # bottom branding
    logo = Image.open(os.path.join(os.path.dirname(ROOT), "TY_Chronicles_Channel", "TY_Chronicles_logo_800.png")).convert("RGBA").resize((170, 170))
    m = Image.new("L", (170, 170), 0); ImageDraw.Draw(m).ellipse((0, 0, 169, 169), fill=255)
    img.paste(logo, (W // 2 - 85, 1450), m)
    d.text((W / 2, 1680), "Full documentary on the channel", font=cb.F("Montserrat.ttf", 44, 600), fill=(245, 235, 215), anchor="mm")
    d.text((W / 2, 1745), "TY CHRONICLES", font=cb.F("Cinzel.ttf", 52, 800), fill=(232, 170, 60), anchor="mm")
    img.save(path)


def main():
    os.makedirs(OUT, exist_ok=True)
    for name, part, sc, l1, l2 in SHORTS:
        d = json.load(open(os.path.join(ROOT, "out", f"durations_{part}.json")))
        st = sum(float(d[str(i)]) for i in range(1, sc)); du = float(d[str(sc)])
        ov = os.path.join(OUT, f".{name}_ov.png"); overlay(ov, l1, l2)
        src = os.path.join(ROOT, "out", f"{part}_voice.mp4")
        fc = (f"[0:v]split[a][b];[a]scale=-2:1920,crop=1080:1920,boxblur=30:3,eq=brightness=-0.15[bg];"
              f"[b]scale=1080:{VH}[fg];[bg][fg]overlay=0:{VY}[v1];[v1][1:v]overlay=0:0,"
              f"fade=t=in:st=0:d=0.3,fade=t=out:st={du - 0.5:.2f}:d=0.5[v]")
        out = os.path.join(OUT, name + ".mp4")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{st:.2f}", "-t", f"{du:.2f}", "-i", src, "-i", ov,
                        "-filter_complex", fc, "-map", "[v]", "-map", "0:a", "-af", f"afade=t=out:st={du - 0.6:.2f}:d=0.6",
                        "-c:v", "libx264", "-crf", "19", "-preset", "medium", "-pix_fmt", "yuv420p", "-r", "30",
                        "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out], check=True)
        os.remove(ov)
        print(out, round(du, 1))


if __name__ == "__main__":
    main()
