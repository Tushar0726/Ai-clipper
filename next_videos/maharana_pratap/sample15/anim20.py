"""20s 16:9 cinemagraph demo: localized motion (fire turbulence, drifting clouds/fog, water shimmer, dust, embers)
+ depth parallax camera + light/flash transitions + subtitles + music/SFX."""
import math, os, subprocess, sys, wave
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
MP = os.path.join(HERE, "..")
BI = os.path.join(MP, "..", "..", "bharat_itihaas")
PL = os.path.join(MP, "assets", "plates")
W, H, FPS = 1920, 1080, 30
FONT = os.path.join(BI, "assets/fonts/Mukta-ExtraBold.ttf")
TITLE = os.path.join(BI, "assets/fonts/Cinzel.ttf")
rng = np.random.default_rng(11)

# img, dur, fx, camera, subtitle
SHOTS = [
    ("p08_a", 5.0, "fire", "push", "Chittor jal raha tha... aur Mewar ka dil toot chuka tha."),
    ("p12_a", 5.0, "dust", "pan", "Phir aaya Haldighati. Peeli mitti... aur saamne Raja Man Singh ki Mughal sena."),
    ("p15_a", 5.0, "water", "track", "Zakhmi Chetak ne aakhri baar chhalaang lagayi..."),
    ("p28_a", 5.0, "sun", "rise", "Ek raja... jo kabhi nahi jhuka."),
]


def depth(path):
    out = path[:-4] + "_depth.npy"
    if os.path.exists(out):
        return np.load(out)
    from transformers import pipeline
    p = pipeline("depth-estimation", model="depth-anything/Depth-Anything-V2-Small-hf", device="cpu")
    d = np.asarray(p(Image.open(path).convert("RGB"))["predicted_depth"].squeeze(), np.float32)
    d = (d - d.min()) / (d.max() - d.min() + 1e-6); np.save(out, d); return d


def noise_field(h, w, cell, t, seed):
    """Smooth animated 2D noise in [-1,1] (scrolling blend of two random grids)."""
    r = np.random.default_rng(seed)
    gh, gw = h // cell + 3, w // cell + 3
    a, b = r.normal(0, 1, (gh, gw)).astype(np.float32), r.normal(0, 1, (gh, gw)).astype(np.float32)
    k = 0.5 - 0.5 * math.cos(math.pi * (t % 1.0)); g = a * (1 - k) + b * k if int(t) % 2 == 0 else b * (1 - k) + a * k
    return cv2.resize(g, (w, h), interpolation=cv2.INTER_CUBIC)


class Shot:
    def __init__(self, key, fx):
        path = os.path.join(PL, key + ".png")
        self.fx = fx
        over = 1.14
        self.w, self.h = int(W * over), int(H * over)
        im = Image.open(path).convert("RGB").resize((self.w, self.h), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 90, 2))
        self.img = np.asarray(im, np.float32) / 255
        d = cv2.resize(depth(path), (self.w, self.h), interpolation=cv2.INTER_CUBIC)
        self.d = cv2.GaussianBlur(d, (0, 0), 10)
        self.yy, self.xx = np.mgrid[0:self.h, 0:self.w].astype(np.float32)
        hsv = cv2.cvtColor((self.img * 255).astype(np.uint8), cv2.COLOR_RGB2HSV).astype(np.float32)
        hue, sat, val = hsv[..., 0], hsv[..., 1] / 255, hsv[..., 2] / 255
        far = np.clip((0.35 - self.d) / 0.25, 0, 1)                      # sky / far background
        top = np.clip(1.2 - self.yy / (self.h * 0.55), 0, 1)
        self.sky = cv2.GaussianBlur(far * top, (0, 0), 15)
        self.fire = cv2.GaussianBlur(((hue < 25) & (sat > 0.45) & (val > 0.55)).astype(np.float32), (0, 0), 6)
        self.fire = np.clip(self.fire * 1.6, 0, 1)
        bright = np.clip((val - 0.55) / 0.3, 0, 1) * np.clip((self.yy - self.h * 0.7) / (self.h * 0.1), 0, 1)
        self.water = cv2.GaussianBlur(bright, (0, 0), 8)

    def source(self, t):
        """Animated source image (cinemagraph) at plate resolution."""
        img = self.img; dx = np.zeros_like(self.xx); dy = np.zeros_like(self.yy)
        dx += self.sky * (t * 9.0)                                                 # clouds drift
        dx += self.sky * 3 * noise_field(self.h, self.w, 160, t * 0.3, 1)
        if self.fx == "fire":
            n1 = noise_field(self.h, self.w, 26, t * 2.2, 2); n2 = noise_field(self.h, self.w, 26, t * 2.2 + 0.5, 3)
            dx += self.fire * 5 * n1; dy += self.fire * (6 * n2 + 4 * math.sin(t * 7))
        if self.fx == "water":
            dx += self.water * 7 * np.sin(self.yy * 0.12 + t * 6) + self.water * 3 * noise_field(self.h, self.w, 40, t * 1.5, 4)
        out = cv2.remap(img, self.xx - dx, self.yy - dy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        if self.fx == "fire":                                                      # flicker
            fl = 0.85 + 0.25 * (noise_field(self.h, self.w, 90, t * 3, 5) * 0.5 + 0.5)
            out = out * (1 + self.fire[..., None] * (fl[..., None] - 1) * np.array([1.0, 0.8, 0.5]))
        if self.fx == "water":
            sp = np.clip(noise_field(self.h, self.w, 12, t * 4, 6) - 0.9, 0, 1) * 4
            out = out + (self.water * sp)[..., None] * 0.6
        return np.clip(out, 0, 1)

    def render(self, t, zoom, pan, dolly, sway):
        src = self.source(t)
        dd = cv2.resize(self.d, (W, H))
        Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
        s = zoom * (1 + dolly * (dd - 0.35))
        mx = (X - W / 2) / s + self.w / 2 + pan[0] + sway[0] * (dd - 0.5)
        my = (Y - H / 2) / s + self.h / 2 + pan[1] + sway[1] * (dd - 0.5)
        return cv2.remap(src, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


class Particles:
    def __init__(self, n, kind):
        self.kind = kind; self.p = rng.random((n, 2)) * [W, H]
        base = {"ember": [10, -110], "dust": [-260, -10], "spray": [-60, -40]}[kind]
        self.v = rng.normal(0, 30, (n, 2)) + base
        self.r = rng.uniform(1.5, 4.5, n) if kind != "dust" else rng.uniform(140, 280, n)
        self.ph = rng.random(n) * 6.28

    def draw(self, t, dt):
        self.p += self.v * dt; self.p[:, 0] %= W; self.p[:, 1] %= H
        lay = np.zeros((H // 2, W // 2, 3), np.float32)
        for (x, y), r, ph in zip(self.p / 2, self.r / 2, self.ph):
            if self.kind == "ember":
                a = 0.6 + 0.4 * math.sin(t * 8 + ph); c = (1.0 * a, 0.5 * a, 0.12 * a)
            elif self.kind == "spray":
                a = 0.5 + 0.5 * math.sin(t * 5 + ph); c = (0.8 * a, 0.85 * a, 0.9 * a)
            else:
                c = (0.16, 0.12, 0.06)
            cv2.circle(lay, (int(x), int(y)), max(1, int(r)), c, -1, cv2.LINE_AA)
        lay = cv2.resize(lay, (W, H))
        if self.kind == "dust":
            return cv2.GaussianBlur(lay, (0, 0), 60) * 0.6
        return lay + cv2.GaussianBlur(lay, (0, 0), 7) * 2.2


def screen(a, b):
    return 1 - (1 - a) * (1 - np.clip(b, 0, 1))


_V = None


def finish(f):
    global _V
    if _V is None:
        Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
        r = np.sqrt(((X - W / 2) / (W * 0.65)) ** 2 + ((Y - H / 2) / (H * 0.65)) ** 2)
        _V = np.clip(1 - 0.5 * r ** 2.4, 0.3, 1)[..., None]
    f = np.clip((f - 0.5) * 1.1 + 0.5, 0, 1) * np.array([1.04, 1.0, 0.94]) * _V
    bars = int(H * 0.06); f[:bars] *= 0; f[-bars:] *= 0                             # cinematic bars
    return f


def text_layer(txt, size, font, y, prog, color=(255, 255, 255), stroke=5, maxw=1500):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(img); f = ImageFont.truetype(font, size)
    words = txt.split(); lines, cur = [], ""
    for w in words:
        if d.textlength(cur + " " + w, font=f) > maxw and cur:
            lines.append(cur); cur = w
        else:
            cur = (cur + " " + w).strip()
    lines.append(cur); shown = max(1, int(len(words) * prog + 0.999)); k = 0
    for i, ln in enumerate(lines):
        lw = ln.split(); vis = " ".join(lw[:max(0, min(len(lw), shown - k))]); k += len(lw)
        x = (W - d.textlength(ln, font=f)) / 2
        d.text((x, y + i * size * 1.22), vis, font=f, fill=color + (255,), stroke_width=stroke, stroke_fill=(0, 0, 0, 255))
    a = np.asarray(img, np.float32) / 255
    return a[..., :3], a[..., 3:4]


def sun_rays(t, cx, cy):
    Y, X = np.mgrid[0:H // 4, 0:W // 4].astype(np.float32)
    ang = np.arctan2(Y - cy / 4, X - cx / 4); r = np.hypot(X - cx / 4, Y - cy / 4)
    rays = (0.5 + 0.5 * np.sin(ang * 22 + t * 0.6)) ** 6 * np.exp(-r / 45)
    rays = cv2.resize(cv2.GaussianBlur(rays, (0, 0), 2), (W, H))
    return rays[..., None] * np.array([1.0, 0.7, 0.35]) * 0.3


def main():
    out = os.path.join(HERE, "Maharana_Pratap_cinemagraph_20s.mp4"); sil = os.path.join(HERE, "anim_silent.mp4")
    shots = [Shot(k, fx) for k, _, fx, _, _ in SHOTS]
    emb, dust, spray = Particles(110, "ember"), Particles(26, "dust"), Particles(140, "spray")
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                            "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", sil], stdin=subprocess.PIPE)
    total = sum(s[1] for s in SHOTS); T0 = 0.0; dt = 1 / FPS
    for si, (key, dur, fx, cam, sub) in enumerate(SHOTS):
        sh = shots[si]
        for fi in range(int(dur * FPS)):
            t = fi / FPS; p = t / dur; gt = T0 + t; e = p * p * (3 - 2 * p)
            if cam == "push":
                fr = sh.render(gt, 1.0 + 0.09 * e, (60 - 120 * e, 0), 0.10, (25, 0))
            elif cam == "pan":
                fr = sh.render(gt, 1.02 + 0.04 * e, (-110 + 220 * e, 10), 0.08, (40 * e, 0))
            elif cam == "track":
                k = 4 * math.sin(gt * 30)
                fr = sh.render(gt, 1.03 + 0.07 * e, (80 - 160 * e + k, k * 0.5), 0.16 * e, (0, 0))
            else:
                fr = sh.render(gt, 1.08 - 0.06 * e, (0, 60 - 90 * e), 0.10, (0, 0))
            if fx == "fire":
                fr = screen(fr, emb.draw(gt, dt))
            if fx == "dust":
                dl = dust.draw(gt, dt); fr = fr * (1 - np.clip(dl * 5, 0, 0.45)) + dl * 2.6
            if fx == "water":
                fr = screen(fr, spray.draw(gt, dt) * 0.7)
            if fx == "sun":
                fr = screen(fr, sun_rays(gt, W * 0.56, H * 0.33) * min(1, t / 1.5))
            fr = finish(fr)
            rgb, a = text_layer(sub, 54, FONT, H - 230, min(1, t / (dur * 0.6)))
            fr = fr * (1 - a) + rgb * a
            if fx == "sun" and t > 2.2:
                tp = min(1, (t - 2.2) / 0.8)
                rgb, a = text_layer("MAHARANA PRATAP", 96, TITLE, 95, 1.0, (255, 200, 100), 4)
                rgb2, a2 = text_layer("Mewar Ka Sher  |  TY Chronicles", 40, FONT, 215, 1.0, (240, 240, 240), 3)
                fr = fr * (1 - a * tp) + rgb * a * tp; fr = fr * (1 - a2 * tp) + rgb2 * a2 * tp
            if si > 0 and t < 0.35:                                               # light-leak cut
                k = 1 - t / 0.35; fr = screen(fr, np.ones_like(fr) * np.array([1.0, 0.75, 0.45]) * k * 0.9)
            if gt < 0.6:
                fr = fr * (gt / 0.6)
            if gt > total - 0.8:
                fr = fr * max(0, (total - gt) / 0.8)
            g = cv2.resize(rng.normal(0, 0.022, (H // 2, W // 2)).astype(np.float32), (W, H))
            fr = np.clip(fr + g[..., None], 0, 1)
            enc.stdin.write((fr * 255).astype(np.uint8).tobytes())
        T0 += dur; print("shot", si, flush=True)
    enc.stdin.close(); enc.wait()
    sfx = os.path.join(HERE, "anim_sfx.wav"); make_sfx(sfx, total)
    mus = os.path.join(BI, "assets/music/Heroic_Age.mp3")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", sil, "-ss", "4", "-i", mus, "-i", sfx, "-filter_complex",
                    f"[1]atrim=0:{total},afade=t=in:d=1,afade=t=out:st={total-1.5}:d=1.5,volume=0.75[m];[m][2]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", out], check=True)
    print(out)


def make_sfx(path, total):
    SR = 44100; n = int(total * SR); y = np.zeros(n); r = np.random.default_rng(3)
    def add(at, sig):
        i = int(at * SR); m = min(len(sig), n - i); y[i:i + m] += sig[:m]
    def lp(x, k):
        return np.convolve(x, np.ones(k) / k, "same")
    # fire crackle bed (0-5s)
    m = 5 * SR; cr = lp(r.normal(0, 1, m), 8) * 0.12
    for c in r.integers(0, m - 400, 140):
        cr[c:c + 300] += r.normal(0, 1, 300) * np.exp(-np.arange(300) / 40) * r.uniform(0.2, 0.7)
    add(0, cr * np.minimum(1, np.arange(m) / SR))
    # wind/dust (5-10s)
    m = 5 * SR; wd = lp(r.normal(0, 1, m), 120); wd = wd / np.abs(wd).max() * 0.35
    add(5, wd * np.sin(np.pi * np.arange(m) / m))
    # gallop + splash (10-15s)
    for k in np.arange(10.2, 13.6, 0.36):
        for off in (0, 0.07, 0.15):
            L = int(0.06 * SR); tt = np.arange(L) / SR; add(k + off, np.sin(2 * np.pi * 90 * tt) * np.exp(-tt * 60) * 0.5)
    sp = lp(r.normal(0, 1, int(1.2 * SR)), 4) * np.exp(-np.arange(int(1.2 * SR)) / SR * 3) * 0.6; add(12.4, sp)
    # whooshes at cuts + low boom at title
    for c in (4.75, 9.75, 14.75):
        m = int(0.7 * SR); add(c, lp(r.normal(0, 1, m), 30) * np.sin(np.pi * np.arange(m) / m) ** 2 * 0.9)
    m = int(2.5 * SR); tt = np.arange(m) / SR; add(17.2, np.sin(2 * np.pi * (50 * tt - 14 * tt ** 2)) * np.exp(-tt * 1.8) * 0.9)
    y = np.clip(y, -1, 1)
    with wave.open(path, "w") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y * 32000).astype(np.int16).tobytes())


if __name__ == "__main__":
    main()
