"""15s vertical reel sample: 3 anime plates + depth parallax + VFX (embers, dust, fire glow, slash, flash, shake) + subtitles + music/SFX."""
import math, os, subprocess, sys
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
BI = os.path.join(HERE, "..", "..", "..", "bharat_itihaas")
W, H, FPS = 1080, 1920, 30
FONT = os.path.join(BI, "assets/fonts/Mukta-ExtraBold.ttf")
TITLE = os.path.join(BI, "assets/fonts/Cinzel.ttf")
SHOTS = [  # img, dur, cam, subtitle
    (sys.argv[1], 5.0, "push", "Haldighati, 1576. Saamne Akbar ki vishaal Mughal sena thi..."),
    (sys.argv[2], 5.0, "charge", "...aur Maharana Pratap ke paas usse kahin kam yoddha."),
    (sys.argv[3], 5.0, "strike", "Aur Chetak... jo apne swami ke liye aakhri saans tak dauda."),
]
rng = np.random.default_rng(7)


def depth(path):
    out = path[:-4] + "_depth.npy"
    if os.path.exists(out):
        return np.load(out)
    from transformers import pipeline
    p = pipeline("depth-estimation", model="depth-anything/Depth-Anything-V2-Small-hf", device="cpu")
    d = np.asarray(p(Image.open(path).convert("RGB"))["predicted_depth"].squeeze(), np.float32)
    d = (d - d.min()) / (d.max() - d.min() + 1e-6); np.save(out, d); return d


class Plate:
    def __init__(self, path, over=1.15):
        im = Image.open(path).convert("RGB")
        self.w, self.h = int(W * over), int(H * over)
        im = im.resize((self.w, self.h), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 80, 2))
        self.img = np.asarray(im, np.float32) / 255
        self.d = cv2.GaussianBlur(cv2.resize(depth(path), (W, H), interpolation=cv2.INTER_CUBIC), (0, 0), 8)
        self.yy, self.xx = np.mgrid[0:H, 0:W].astype(np.float32)

    def render(self, zoom, pan, dolly, sway):
        s = zoom * (1 + dolly * (self.d - 0.35))
        mx = (self.xx - W / 2) / s + self.w / 2 + pan[0] + sway[0] * (self.d - 0.5)
        my = (self.yy - H / 2) / s + self.h / 2 + pan[1] + sway[1] * (self.d - 0.5)
        return cv2.remap(self.img, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


class Particles:
    """Embers (rise, glow) or dust (drift sideways)."""
    def __init__(self, n, kind):
        self.kind = kind
        self.p = rng.random((n, 2)) * [W, H]
        self.v = (rng.normal(0, 40, (n, 2)) + ([0, -160] if kind == "ember" else [-420, -30]))
        self.r = rng.uniform(1.5, 5 if kind == "ember" else 60, n)
        self.ph = rng.random(n) * 6.28

    def draw(self, t, dt, boost=1.0):
        self.p += self.v * dt * boost
        self.p[:, 0] %= W; self.p[:, 1] %= H
        lay = np.zeros((H, W, 3), np.float32)
        for (x, y), r, ph in zip(self.p, self.r, self.ph):
            if self.kind == "ember":
                a = 0.6 + 0.4 * math.sin(t * 9 + ph)
                cv2.circle(lay, (int(x), int(y)), int(r), (1.0 * a, 0.55 * a, 0.15 * a), -1, cv2.LINE_AA)
            else:
                cv2.circle(lay, (int(x), int(y)), int(r), (0.10, 0.08, 0.05), -1, cv2.LINE_AA)
        if self.kind == "ember":
            return lay + cv2.GaussianBlur(lay, (0, 0), 9) * 2.5
        return cv2.GaussianBlur(lay, (0, 0), 25)


def screen(a, b):
    return 1 - (1 - a) * (1 - np.clip(b, 0, 1))


def grade(f, t):
    f = np.clip(f, 0, 1)
    f = f * np.array([1.06, 1.0, 0.92]) ** 1  # warm
    f = np.clip((f - 0.5) * 1.12 + 0.5, 0, 1)  # contrast
    yy, xx = np.mgrid[0:H, 0:W]
    return f


VIG = None


def vignette(f):
    global VIG
    if VIG is None:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        r = np.sqrt(((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H / 2) / (H * 0.62)) ** 2)
        VIG = np.clip(1 - 0.55 * r ** 2.2, 0.25, 1)[..., None]
    return f * VIG


def text_layer(txt, size, font, y, prog, color=(255, 255, 255), stroke=6):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    f = ImageFont.truetype(font, size)
    words = txt.split(); lines, cur = [], ""
    for w in words:
        if d.textlength(cur + " " + w, font=f) > 920 and cur:
            lines.append(cur); cur = w
        else:
            cur = (cur + " " + w).strip()
    lines.append(cur)
    # word-by-word reveal (karaoke style)
    shown = max(1, int(len(words) * prog + 0.999))
    k = 0
    for i, ln in enumerate(lines):
        lw = ln.split(); vis = " ".join(lw[:max(0, min(len(lw), shown - k))]); k += len(lw)
        tw = d.textlength(ln, font=f)
        d.text(((W - tw) / 2, y + i * size * 1.25), vis, font=f, fill=color + (255,), stroke_width=stroke, stroke_fill=(0, 0, 0, 255))
    a = np.asarray(img, np.float32) / 255
    return a[..., :3], a[..., 3:4]


def slash_layer(p):
    """Diagonal glowing blade streak sweeping across."""
    lay = np.zeros((H, W, 3), np.float32)
    if not 0 < p < 1:
        return lay
    x0, y0, x1, y1 = -200, 300, W + 200, 1500
    e = 1 - (1 - p) ** 3
    xe, ye = x0 + (x1 - x0) * e, y0 + (y1 - y0) * e
    xs, ys = x0 + (x1 - x0) * max(0, e - 0.45), y0 + (y1 - y0) * max(0, e - 0.45)
    fade = 1 - max(0, p - 0.6) / 0.4
    cv2.line(lay, (int(xs), int(ys)), (int(xe), int(ye)), (1, 0.9, 0.6), 14, cv2.LINE_AA)
    lay = lay + cv2.GaussianBlur(lay, (0, 0), 18) * 3 * np.array([1, 0.5, 0.1])
    return lay * fade


def main():
    out = os.path.join(HERE, "Maharana_Pratap_sample_15s.mp4")
    sil = os.path.join(HERE, "silent.mp4")
    plates = [Plate(s[0]) for s in SHOTS]
    emb, dust, emb2 = Particles(90, "ember"), Particles(28, "dust"), Particles(160, "ember")
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                            "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", sil], stdin=subprocess.PIPE)
    total = sum(s[1] for s in SHOTS); T0 = 0.0; dt = 1 / FPS
    for si, (path, dur, cam, sub) in enumerate(SHOTS):
        pl = plates[si]
        for fi in range(int(dur * FPS)):
            t = fi / FPS; p = t / dur; gt = T0 + t
            shake = (0, 0)
            if cam == "push":
                fr = pl.render(1.0 + 0.10 * p, (0, 30 - 60 * p), 0.10 * p, (30 * math.sin(p * 2), 0))
            elif cam == "charge":
                sh = 7 * (math.sin(gt * 41) + math.sin(gt * 27))
                fr = pl.render(1.04 + 0.16 * p ** 1.3, (sh, sh * 0.6 - 40 * p), 0.18 * p, (0, 0))
            else:
                hit = 1.6
                k = max(0, 1 - abs(t - hit) / 0.5) if t > hit else 0
                sh = 26 * k * math.sin(gt * 70)
                z = 1.0 + 0.05 * p + (0.09 * math.exp(-(t - hit) * 4) if t > hit else 0)
                fr = pl.render(z, (sh, sh * 0.7), 0.12, (20 * math.sin(p * 3), 0))
            # fire glow pulse from below
            glow = (0.10 + 0.06 * math.sin(gt * 5.3) + 0.03 * math.sin(gt * 13)) * (1.6 if cam == "strike" else 1)
            fr = screen(fr, np.linspace(0, 1, H, dtype=np.float32)[:, None, None] ** 3 * glow * np.array([1, 0.45, 0.1]))
            if cam == "charge":
                fr = fr * (1 - 0.35 * np.clip(dust.draw(gt, dt, 1.4), 0, 1) * 6) + dust.draw(gt, 0, 0) * 2.2
            fr = screen(fr, emb.draw(gt, dt, 1.0 if cam != "charge" else 1.8))
            if cam == "strike":
                if t > 1.6:
                    fr = screen(fr, emb2.draw(gt, dt, 2.5) * min(1, (t - 1.6) * 3))
                fr = screen(fr, slash_layer((t - 1.35) / 0.55))
                fl = max(0, 1 - abs(t - 1.62) / 0.18)
                fr = fr + (1 - fr) * fl * 0.85
            fr = vignette(grade(fr, gt))
            # letterbox-ish bars fade
            # subtitle
            sp = min(1, t / (dur * 0.55))
            rgb, a = text_layer(sub, 66, FONT, 1430, sp, (255, 255, 255))
            fr = fr * (1 - a) + rgb * a
            if cam == "strike" and t > 1.9:
                tp = min(1, (t - 1.9) / 0.6)
                rgb, a = text_layer("MAHARANA PRATAP", 76, TITLE, 300, 1.0, (255, 196, 90), 4)
                rgb2, a2 = text_layer("Mewar ka Sher", 58, FONT, 410, 1.0, (255, 255, 255), 4)
                fr = fr * (1 - a * tp) + rgb * a * tp
                fr = fr * (1 - a2 * tp) + rgb2 * a2 * tp
            # cut transition: white flash + quick zoom between shots
            if si > 0 and t < 0.15:
                fr = fr + (1 - fr) * (1 - t / 0.15) * 0.8
            if gt > total - 0.6:
                fr = fr * max(0, (total - gt) / 0.6)
            g = rng.normal(0, 0.025, (H // 2, W // 2, 1)).astype(np.float32)
            fr = np.clip(fr + cv2.resize(g, (W, H))[..., None], 0, 1)
            enc.stdin.write((fr * 255).astype(np.uint8).tobytes())
        T0 += dur
        print("shot", si, "done", flush=True)
    enc.stdin.close(); enc.wait()
    # audio: epic music + boom on strike + whoosh at cuts
    mus = os.path.join(BI, "assets/music/Heroic_Age.mp3")
    sfx = os.path.join(HERE, "sfx.wav"); make_sfx(sfx, total)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", sil, "-ss", "8", "-i", mus, "-i", sfx, "-filter_complex",
                    f"[1]atrim=0:{total},afade=t=in:d=0.5,afade=t=out:st={total-1.2}:d=1.2,volume=0.8[m];[m][2]amix=inputs=2:normalize=0,"
                    "loudnorm=I=-14:TP=-1.5[a]", "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", out], check=True)
    print(out)


def make_sfx(path, total):
    import wave
    SR = 44100; n = int(total * SR); y = np.zeros(n)
    r = np.random.default_rng(3)
    def add(at, sig):
        i = int(at * SR); y[i:i + len(sig)] += sig[:n - i]
    def whoosh(d=0.7):
        m = int(d * SR); x = r.normal(0, 1, m)
        x = np.convolve(x, np.ones(30) / 30, "same"); env = np.sin(np.pi * np.linspace(0, 1, m)) ** 2
        return x * env * 0.5
    def boom(d=2.2):
        m = int(d * SR); tt = np.arange(m) / SR
        s = np.sin(2 * np.pi * (55 * tt - 18 * tt ** 2)) * np.exp(-tt * 2.2)
        s += r.normal(0, 1, m) * np.exp(-tt * 9) * 0.5
        return s * 0.9
    def gallop(d=5):
        m = int(d * SR); s = np.zeros(m)
        for k in np.arange(0, d, 0.36):
            for off in (0, 0.07, 0.15):
                i = int((k + off) * SR); L = int(0.06 * SR)
                if i + L < m:
                    tt = np.arange(L) / SR; s[i:i + L] += np.sin(2 * np.pi * 90 * tt) * np.exp(-tt * 60) * 0.5
        return s
    add(4.65, whoosh()); add(9.65, whoosh()); add(5.0, gallop() * 0.8); add(11.2, whoosh(0.5)); add(11.6, boom())
    y = np.clip(y, -1, 1)
    with wave.open(path, "w") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y * 32000).astype(np.int16).tobytes())


if __name__ == "__main__":
    main()
