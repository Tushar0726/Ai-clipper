"""Brain Test reel: renders a 9:16 edit of a classroom clip with 3D card motion,
3D flip transitions, animated captions, speed ramps, confetti and a music bed.

Usage: python3 brain_test_reel.py <rules video> <activity video> <output.mp4>
The rules video (teacher explaining, with her voice) plays first, then the
activity video (students solving) with speed ramps and the SOLVED moment.
"""
import math
import subprocess
import sys
import wave

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
FONT_BLACK = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
FONT_BOLD = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
FONT_SEMI = "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"
EMOJI = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"

ACCENT = (255, 196, 0)      # yellow
ACCENT2 = (0, 200, 255)     # cyan
RNG = np.random.default_rng(7)


# ---------------------------------------------------------------- easing
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ease_out_cubic(x):
    x = clamp(x)
    return 1 - (1 - x) ** 3


def ease_in_cubic(x):
    x = clamp(x)
    return x ** 3


def ease_out_back(x, s=1.9):
    x = clamp(x)
    return 1 + (s + 1) * (x - 1) ** 3 + s * (x - 1) ** 2


def ease_in_out(x):
    x = clamp(x)
    return 3 * x * x - 2 * x * x * x


# ---------------------------------------------------------------- source
def load_frames(path):
    cap = cv2.VideoCapture(path)
    frames = []
    while True:
        ok, f = cap.read()
        if not ok:
            break
        frames.append(f)
    src_fps = cap.get(cv2.CAP_PROP_FPS) or 30
    return frames, src_fps


def grade(img):
    """Colour grade: lift contrast, warm, add saturation, sharpen."""
    f = img.astype(np.float32) / 255.0
    f = np.clip((f - 0.5) * 1.12 + 0.5 + 0.02, 0, 1)            # contrast
    hsv = cv2.cvtColor(f, cv2.COLOR_BGR2HSV)
    hsv[..., 1] = np.clip(hsv[..., 1] * 1.22, 0, 1)             # saturation
    f = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)
    f[..., 2] *= 1.03                                            # warm
    f[..., 0] *= 0.97
    out = np.clip(f * 255, 0, 255).astype(np.uint8)
    return out


class Source:
    def __init__(self, path):
        self.frames, self.fps = load_frames(path)
        self.n = len(self.frames)
        self.cache = {}

    def get(self, t):
        i = int(round(t * self.fps))
        i = max(0, min(self.n - 1, i))
        if i not in self.cache:
            if len(self.cache) > 90:
                self.cache.pop(next(iter(self.cache)))
            self.cache[i] = grade(self.frames[i])
        return self.cache[i]


# ---------------------------------------------------------------- text
_emoji_font = None


def emoji_img(ch, size):
    global _emoji_font
    if _emoji_font is None:
        _emoji_font = ImageFont.truetype(EMOJI, 109)
    im = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((8, 8), ch, font=_emoji_font, embedded_color=True)
    im = im.crop(im.getbbox())
    r = size / im.height
    return im.resize((max(1, int(im.width * r)), size), Image.LANCZOS)


def is_emoji(ch):
    return ord(ch) > 0x2600


_text_cache = {}


def text_sprite(text, size, font=FONT_BLACK, fill=(255, 255, 255), stroke=0,
                stroke_fill=(0, 0, 0), pill=None, pad=(34, 18), tracking=0,
                radius=None, shadow=True):
    """Render a one-line text sprite (with emoji support) as an RGBA image."""
    key = (text, size, font, fill, stroke, stroke_fill, pill, pad, tracking, radius, shadow)
    if key in _text_cache:
        return _text_cache[key]
    fnt = ImageFont.truetype(font, size)
    parts = []
    for ch in text:
        if is_emoji(ch):
            parts.append(("e", emoji_img(ch, int(size * 0.95))))
        else:
            parts.append(("c", ch))
    # measure
    widths = []
    for kind, v in parts:
        if kind == "e":
            widths.append(v.width + 6)
        else:
            widths.append(fnt.getlength(v) + tracking)
    tw = int(sum(widths)) + stroke * 2
    asc, desc = fnt.getmetrics()
    th = asc + desc + stroke * 2
    px, py = pad if pill else (0, 0)
    sh = 14 if shadow else 0
    im = Image.new("RGBA", (tw + px * 2 + sh * 2, th + py * 2 + sh * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    ox, oy = sh, sh
    if pill:
        r = radius if radius is not None else (th + py * 2) // 2
        if shadow:
            shadow_im = Image.new("RGBA", im.size, (0, 0, 0, 0))
            ImageDraw.Draw(shadow_im).rounded_rectangle(
                [ox + 4, oy + 10, ox + tw + px * 2 + 4, oy + th + py * 2 + 10], r, fill=(0, 0, 0, 120))
            shadow_im = Image.fromarray(cv2.GaussianBlur(np.array(shadow_im), (0, 0), 8))
            im = Image.alpha_composite(im, shadow_im)
            d = ImageDraw.Draw(im)
        d.rounded_rectangle([ox, oy, ox + tw + px * 2, oy + th + py * 2], r, fill=pill)
    elif shadow:
        sim = Image.new("RGBA", im.size, (0, 0, 0, 0))
        sd = ImageDraw.Draw(sim)
        x = ox + px
        for (kind, v), w in zip(parts, widths):
            if kind == "c":
                sd.text((x + 3, oy + py + 7), v, font=fnt, fill=(0, 0, 0, 170),
                        stroke_width=stroke, stroke_fill=(0, 0, 0, 170))
            x += w
        sim = Image.fromarray(cv2.GaussianBlur(np.array(sim), (0, 0), 6))
        im = Image.alpha_composite(im, sim)
        d = ImageDraw.Draw(im)
    x = ox + px + stroke
    for (kind, v), w in zip(parts, widths):
        if kind == "e":
            im.alpha_composite(v, (int(x + 3), int(oy + py + stroke + (th - v.height) // 2 - 2)))
        else:
            d.text((x, oy + py + stroke), v, font=fnt, fill=fill,
                   stroke_width=stroke, stroke_fill=stroke_fill)
        x += w
    arr = np.array(im)
    _text_cache[key] = arr
    return arr


def paste_rgba(canvas, sprite, cx, cy, scale=1.0, alpha=1.0, rot=0.0):
    """Alpha-composite an RGBA sprite (RGB order) onto a BGR float canvas, centred."""
    if alpha <= 0.003 or scale <= 0.01:
        return
    spr = sprite
    if abs(scale - 1) > 1e-3 or abs(rot) > 1e-3:
        h, w = spr.shape[:2]
        M = cv2.getRotationMatrix2D((w / 2, h / 2), rot, scale)
        nw, nh = int(w * scale * 1.5) + 4, int(h * scale * 1.5) + 4
        M[0, 2] += nw / 2 - w / 2
        M[1, 2] += nh / 2 - h / 2
        spr = cv2.warpAffine(spr, M, (nw, nh), flags=cv2.INTER_LINEAR,
                             borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
    h, w = spr.shape[:2]
    x0, y0 = int(cx - w / 2), int(cy - h / 2)
    x1, y1 = x0 + w, y0 + h
    sx0, sy0 = max(0, -x0), max(0, -y0)
    x0c, y0c, x1c, y1c = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
    if x1c <= x0c or y1c <= y0c:
        return
    s = spr[sy0:sy0 + (y1c - y0c), sx0:sx0 + (x1c - x0c)].astype(np.float32)
    a = s[..., 3:4] / 255.0 * alpha
    rgb = s[..., 2::-1]  # RGB -> BGR
    region = canvas[y0c:y1c, x0c:x1c]
    region[:] = region * (1 - a) + rgb * a


# ---------------------------------------------------------------- 3D card
def rot_matrix(rx, ry, rz):
    rx, ry, rz = map(math.radians, (rx, ry, rz))
    Rx = np.array([[1, 0, 0], [0, math.cos(rx), -math.sin(rx)], [0, math.sin(rx), math.cos(rx)]])
    Ry = np.array([[math.cos(ry), 0, math.sin(ry)], [0, 1, 0], [-math.sin(ry), 0, math.cos(ry)]])
    Rz = np.array([[math.cos(rz), -math.sin(rz), 0], [math.sin(rz), math.cos(rz), 0], [0, 0, 1]])
    return Rz @ Ry @ Rx


def project_quad(w, h, cx, cy, scale, rx, ry, rz, z=0.0, focal=1900.0):
    pts = np.array([[-w / 2, -h / 2, 0], [w / 2, -h / 2, 0], [w / 2, h / 2, 0], [-w / 2, h / 2, 0]],
                   dtype=np.float64) * scale
    R = rot_matrix(rx, ry, rz)
    p = pts @ R.T
    p[:, 2] += focal + z
    out = np.stack([cx + p[:, 0] * focal / p[:, 2], cy + p[:, 1] * focal / p[:, 2]], 1)
    return out.astype(np.float32)


CARD = 1040
_mask = None


def card_mask():
    global _mask
    if _mask is None:
        m = Image.new("L", (CARD, CARD), 0)
        ImageDraw.Draw(m).rounded_rectangle([0, 0, CARD - 1, CARD - 1], 46, fill=255)
        _mask = np.array(m).astype(np.float32) / 255.0
    return _mask


def draw_card(canvas, img, cx, cy, scale, rx, ry, rz, z=0.0, alpha=1.0, glow=0.0):
    """Warp a square image as a rounded 3D card (with shadow + border) onto canvas."""
    if alpha <= 0.01:
        return
    src = np.array([[0, 0], [CARD, 0], [CARD, CARD], [0, CARD]], dtype=np.float32)
    dst = project_quad(CARD, CARD, cx, cy, scale, rx, ry, rz, z)
    # skip if edge-on
    area = cv2.contourArea(dst)
    if area < 2000:
        return
    M = cv2.getPerspectiveTransform(src, dst)
    mask = card_mask()
    # shadow
    sdst = dst + np.array([[18, 40]], dtype=np.float32)
    Ms = cv2.getPerspectiveTransform(src, sdst)
    small = cv2.resize(mask, (CARD // 4, CARD // 4))
    Ms_small = cv2.getPerspectiveTransform(src / 4, sdst / 4)
    sh = cv2.warpPerspective(small, Ms_small, (W // 4, H // 4))
    sh = cv2.GaussianBlur(sh, (0, 0), 9)
    sh = cv2.resize(sh, (W, H))[..., None] * 0.55 * alpha
    canvas *= (1 - sh)
    # border (white rim) = slightly larger mask
    rim = cv2.warpPerspective(mask, M, (W, H), flags=cv2.INTER_LINEAR)
    border_src = np.array([[-8, -8], [CARD + 8, -8], [CARD + 8, CARD + 8], [-8, CARD + 8]], dtype=np.float32)
    Mb = cv2.getPerspectiveTransform(border_src, dst)
    rimb = cv2.warpPerspective(mask, Mb, (W, H), flags=cv2.INTER_LINEAR)[..., None]
    col = np.array([255, 255, 255], dtype=np.float32)
    if glow > 0:
        col = col * (1 - glow) + np.array(ACCENT[::-1], dtype=np.float32) * glow
        g = cv2.GaussianBlur(cv2.resize(rimb[..., 0], (W // 4, H // 4)), (0, 0), 10)
        g = cv2.resize(g, (W, H))[..., None] * glow * 0.9 * alpha
        canvas[:] = canvas * (1 - g) + np.array(ACCENT[::-1], dtype=np.float32) * g
    # white rim, slightly bigger than the picture
    big = cv2.warpPerspective(mask, cv2.getPerspectiveTransform(
        src, project_quad(CARD + 16, CARD + 16, cx, cy, scale, rx, ry, rz, z)), (W, H))[..., None] * alpha
    canvas[:] = canvas * (1 - big) + col * big
    warped = cv2.warpPerspective(img, M, (W, H), flags=cv2.INTER_LINEAR).astype(np.float32)
    # shading: darken when turned away from camera
    R = rot_matrix(rx, ry, rz)
    facing = abs(R[2, 2])
    shade = 0.55 + 0.45 * facing
    a = rim[..., None] * alpha
    canvas[:] = canvas * (1 - a) + warped * shade * a
    return dst


def crop_zoom(img, zoom, fx, fy, out=CARD):
    h, w = img.shape[:2]
    cw, ch = w / zoom, h / zoom
    x0 = clamp(fx * w - cw / 2, 0, w - cw)
    y0 = clamp(fy * h - ch / 2, 0, h - ch)
    M = np.array([[out / cw, 0, -x0 * out / cw], [0, out / ch, -y0 * out / ch]], dtype=np.float32)
    r = cv2.warpAffine(img, M, (out, out), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    blur = cv2.GaussianBlur(r, (0, 0), 1.6)
    return cv2.addWeighted(r, 1.6, blur, -0.6, 0)


# ---------------------------------------------------------------- background
def background(frame, t, blur_extra=0.0):
    small = cv2.resize(frame, (108, 108), interpolation=cv2.INTER_AREA)
    small = cv2.GaussianBlur(small, (0, 0), 4 + blur_extra)
    # cover 1080x1920 with slow drift
    s = 1920 / 108 * (1.08 + 0.03 * math.sin(t * 0.4))
    big = cv2.resize(small, (int(108 * s), int(108 * s)), interpolation=cv2.INTER_CUBIC)
    bh, bw = big.shape[:2]
    ox = int((bw - W) / 2 + 30 * math.sin(t * 0.3))
    oy = int((bh - H) / 2)
    bg = big[oy:oy + H, ox:ox + W].astype(np.float32)
    bg *= 0.55
    # colour tint gradient (deep blue top -> warm bottom)
    return bg


_vig = None


def vignette(canvas):
    global _vig
    if _vig is None:
        y, x = np.mgrid[0:H, 0:W].astype(np.float32)
        d = np.sqrt(((x - W / 2) / (W * 0.75)) ** 2 + ((y - H / 2) / (H * 0.7)) ** 2)
        _vig = (1 - 0.55 * np.clip(d - 0.35, 0, 1) ** 1.4)[..., None]
        grad = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
        tint = (1 - grad) * np.array([90, 30, 20], np.float32) + grad * np.array([20, 40, 90], np.float32)
        globals()["_tint"] = np.broadcast_to(tint, (H, W, 3)).astype(np.float32) * 0.5
    canvas += globals()["_tint"]
    canvas *= _vig


# ---------------------------------------------------------------- confetti
class Confetti:
    def __init__(self, n=170, t0=0.0):
        self.t0 = t0
        self.p = []
        cols = [(255, 196, 0), (0, 200, 255), (255, 80, 120), (120, 255, 120), (255, 255, 255), (180, 100, 255)]
        for _ in range(n):
            side = RNG.choice([-1, 1])
            self.p.append(dict(
                x=W / 2 + side * RNG.uniform(380, 560), y=H * 0.62,
                vx=-side * RNG.uniform(250, 900), vy=-RNG.uniform(1300, 2300),
                w=RNG.uniform(14, 26), h=RNG.uniform(8, 14), rot=RNG.uniform(0, 360),
                vr=RNG.uniform(-720, 720), c=cols[RNG.integers(len(cols))][::-1],
            ))

    def draw(self, canvas, t):
        dt = t - self.t0
        if dt < 0 or dt > 4:
            return
        for q in self.p:
            x = q["x"] + q["vx"] * dt * math.exp(-dt * 0.6)
            y = q["y"] + q["vy"] * dt + 0.5 * 2200 * dt * dt
            y = q["y"] + (q["vy"] * (1 - math.exp(-dt * 2.2)) / 2.2) + 420 * dt * dt
            if y > H + 50:
                continue
            ang = math.radians(q["rot"] + q["vr"] * dt)
            flip = abs(math.cos(dt * 9 + q["rot"]))
            w, h = q["w"], q["h"] * (0.3 + 0.7 * flip)
            c, s = math.cos(ang), math.sin(ang)
            pts = np.array([[-w, -h], [w, -h], [w, h], [-w, h]]) / 2
            pts = pts @ np.array([[c, s], [-s, c]]) + [x, y]
            a = clamp(1.0 - (dt - 3.0))
            col = tuple(float(v) * a for v in q["c"])
            cv2.fillConvexPoly(canvas, pts.astype(np.int32), col, lineType=cv2.LINE_AA)


# ---------------------------------------------------------------- timeline
# (out_start, out_end, source, src_start, speed, zoom_from, zoom_to, focus_x, focus_y)
# source 0 = rules video (teacher explains, original voice), 1 = activity video
INTRO_END = 1.5   # short punchy intro
RULES_END = 16.9  # teacher clip is 15.07 s: keep every word, hold last frame briefly
# zoom kept at ~1.0 so nobody at the frame edges gets cropped
SEGMENTS = [
    (INTRO_END, RULES_END, 0, 0.0, 1.0, 1.00, 1.00, 0.50, 0.50),
    (16.9, 21.5, 1, 0.0, 1.5, 1.00, 1.00, 0.50, 0.50),
    (21.5, 32.5, 1, 7.5, 2.0, 1.00, 1.00, 0.50, 0.50),
    (32.5, 38.0, 1, 30.0, 2.0, 1.00, 1.00, 0.50, 0.50),
    (38.0, 48.0, 1, 43.0, 1.25, 1.00, 1.06, 0.50, 0.50),
    (48.0, 51.9, 1, 55.6, 0.6, 1.06, 1.00, 0.50, 0.50),
]
SOLVED = 48.0
OUTRO_START = 51.9
TOTAL = 55.5
TRANS = 0.36  # half-length of a 3D transition
# transition kind at each boundary between segments
TRANSITIONS = {16.9: "flip", 21.5: "tilt", 32.5: "spin", 38.0: "flip", 48.0: "punch"}

# captions: (start, end, text, style, y)
CAPTIONS = [
    (17.2, 19.1, "Attempt #1 🤔", "white", 1630),
    (19.1, 21.3, "Let's see…", "white", 1630),
    (21.8, 27.0, "Thinking hard…", "white", 1630),
    (27.0, 32.3, "Hmm… 🧐", "white", 1630),
    (32.8, 37.8, "Not so easy, right? 😅", "yellow", 1630),
    (38.3, 42.5, "New challenger! 💪", "cyan", 1630),
    (42.5, 47.8, "Almost there…", "white", 1630),
]
# teacher's own words (rules video), shown as subtitles: (start, end, text, highlight)
SUBTITLES = [
    (1.5, 2.9, "Pata hai kya karna hai?", False),
    (3.0, 4.9, "A ko A se milana hai,", True),
    (4.9, 6.1, "B ko B se,", True),
    (6.1, 7.8, "aur C ko C se!", True),
    (7.9, 9.4, "Lekin shart ye hai…", False),
    (9.4, 11.1, "Line cross nahi honi chahiye!", True),
    (11.6, 14.3, "Touch bhi nahi honi chahiye!", True),
    (14.4, 16.7, "Start karein? 🚀", False),
]
SPEED_BADGES = [(16.9, 21.5, "1.5X"), (21.5, 38.0, "2X"), (38.0, 48.0, "1.25X"), (48.0, 51.9, "SLOW-MO")]
RULES_BADGE = (3.3, 16.7)


def seg_at(t):
    for s in SEGMENTS:
        if s[0] <= t < s[1]:
            return s
    return None


def seg_frame(srcs, s, t):
    o0, o1, si, s0, spd, z0, z1, fx, fy = s
    lt = t - o0
    st = s0 + lt * spd
    u = ease_in_out(lt / (o1 - o0))
    zoom = z0 + (z1 - z0) * u
    return srcs[si].get(st), zoom, fx, fy


def transition_mod(t):
    """3D modifiers (rx, ry, rz, scale_mul, z, blur, flash) around segment boundaries."""
    for b, kind in TRANSITIONS.items():
        d = t - b
        if -TRANS <= d < TRANS:
            if d < 0:
                u = ease_in_cubic((d + TRANS) / TRANS)          # 0 -> 1 going out
                sign = -1
            else:
                u = 1 - ease_out_cubic(d / TRANS)                # 1 -> 0 coming in
                sign = 1
            if kind == "flip":
                return dict(ry=sign * 88 * u, z=500 * u, blur=u)
            if kind == "tilt":
                return dict(rx=-sign * 85 * u, z=400 * u, blur=u)
            if kind == "spin":
                return dict(rz=sign * 160 * u, ry=sign * 40 * u, smul=1 - 0.75 * u, blur=u)
            if kind == "punch":
                return dict(smul=1 + 0.6 * u, z=-300 * u, blur=u, flash=u if d >= 0 else 0)
    return {}


def render_frame(src, t, confetti, sprites):
    # which source frame feeds the background
    s = seg_at(t)
    if t < INTRO_END:
        bg_src = src[0].get(0.0)
    elif s is None:
        bg_src = src[1].get(57.7)
    else:
        bg_src = seg_frame(src, s, t)[0]
    mod = transition_mod(t)
    canvas = background(bg_src, t, blur_extra=6 * mod.get("blur", 0))
    vignette(canvas)

    # ---------------- floating 3D card
    float_rx = 2.5 * math.sin(t * 1.1)
    float_ry = 3.5 * math.sin(t * 0.7 + 0.5)
    float_rz = 0.5 * math.sin(t * 0.5)
    cy = 880 + 8 * math.sin(t * 1.3)
    if INTRO_END - 0.42 <= t < OUTRO_START:
        if s is not None:
            img, zoom, fx, fy = seg_frame(src, s, t)
        else:
            img, zoom, fx, fy = src[0].get(0), 1.0, 0.5, 0.5
        card_img = crop_zoom(img, zoom, fx, fy)
        if mod.get("blur", 0) > 0.05:
            k = int(1 + 30 * mod["blur"]) | 1
            card_img = cv2.blur(card_img, (k, 1)) if "ry" in mod or "rz" in mod else cv2.blur(card_img, (1, k))
        rx = float_rx + mod.get("rx", 0)
        ry = float_ry + mod.get("ry", 0)
        rz = float_rz + mod.get("rz", 0)
        scale = 1.0 * mod.get("smul", 1.0)
        z = mod.get("z", 0)
        alpha = 1.0
        if t < INTRO_END:  # fly-in from deep space with a big 3D swing
            u = ease_out_cubic((t - (INTRO_END - 0.42)) / 0.42)
            z += 4000 * (1 - u)
            ry += -75 * (1 - u)
            rx += 25 * (1 - u)
            alpha = clamp(u * 2.5)
        glow = 0.0
        if SOLVED <= t < OUTRO_START:
            glow = 0.6 + 0.4 * math.sin((t - SOLVED) * 8)
        draw_card(canvas, card_img, W / 2, cy, scale, rx, ry, rz, z, alpha, glow)
    elif t >= OUTRO_START:
        u = ease_in_out((t - OUTRO_START) / 1.0)
        card_img = crop_zoom(src[1].get(57.7), 1.0, 0.5, 0.5)
        draw_card(canvas, card_img, W / 2, cy - 140 * u, 1.0 - 0.36 * u,
                  float_rx + 18 * u, float_ry - 22 * u, float_rz, 0, 1.0, 0.3 * u)

    # ---------------- header bar (persistent after intro)
    if t >= INTRO_END - 0.25:
        u = ease_out_back((t - (INTRO_END - 0.25)) / 0.45)
        hy = -120 + (215 + 120) * u
        paste_rgba(canvas, sprites["hdr_small"], W / 2, hy - 62)
        paste_rgba(canvas, sprites["hdr_big"], W / 2, hy + 18)

    # ---------------- intro title (fast: ~1.5 s)
    if t < INTRO_END:
        a_out = 1 - clamp((t - 0.95) / 0.2)
        u1 = ease_out_cubic(t / 0.2)
        paste_rgba(canvas, sprites["intro_small"], W / 2, 700 - 80 * (1 - u1), alpha=u1 * a_out)
        u2 = t / 0.35
        sc = ease_out_back(u2, 2.4)
        paste_rgba(canvas, sprites["intro_big"], W / 2, 860, scale=max(sc, 0.02),
                   alpha=clamp(u2 * 3 + 0.2) * a_out, rot=(1 - ease_out_cubic(u2)) * -18)
        u3 = (t - 0.25) / 0.3
        if u3 > 0:
            paste_rgba(canvas, sprites["intro_brain"], W / 2, 1080,
                       scale=ease_out_back(u3, 3.0), alpha=clamp(u3 * 3) * a_out,
                       rot=10 * math.sin(t * 8))
        u4 = (t - 0.4) / 0.3
        if u4 > 0:
            paste_rgba(canvas, sprites["intro_sub"], W / 2 + 300 * (1 - ease_out_cubic(u4)), 1250,
                       alpha=clamp(u4 * 2) * a_out)

    # ---------------- lower third: teacher name
    if 3.1 <= t < 8.5:
        lt = t - 3.1
        u = ease_out_back(lt / 0.5)
        uo = ease_in_cubic((t - 7.9) / 0.6)
        x = -500 + (500 + 330) * u - 900 * uo
        paste_rgba(canvas, sprites["name_bar"], x, 1480)
        paste_rgba(canvas, sprites["name_sub"], x - 32, 1550, alpha=clamp(lt * 2))

    # ---------------- teacher subtitles (word pop) + "RULES" badge
    for (a, b, txt, hi) in SUBTITLES:
        if a <= t < b:
            lt = t - a
            sc = ease_out_back(lt / 0.25, 2.2)
            fade = 1 - clamp((t - (b - 0.12)) / 0.12)
            paste_rgba(canvas, sprites[("sub", txt)], W / 2, 1640, scale=sc, alpha=fade)
    if RULES_BADGE[0] <= t < RULES_BADGE[1]:
        u = ease_out_back((t - RULES_BADGE[0]) / 0.35)
        uo = ease_in_cubic((t - (RULES_BADGE[1] - 0.3)) / 0.3)
        paste_rgba(canvas, sprites["rules_badge"], W - 150 - (1 - u) * 320 + uo * 340, 425,
                   alpha=clamp(u), scale=1 + 0.04 * math.sin(t * 8))

    # ---------------- captions (pop in, slight bounce)
    for (a, b, txt, style, y) in CAPTIONS:
        if a <= t < b:
            lt = t - a
            sc = ease_out_back(lt / 0.32, 2.6)
            fade = 1 - clamp((t - (b - 0.18)) / 0.18)
            paste_rgba(canvas, sprites[("cap", txt)], W / 2, y + 6 * math.sin(lt * 5),
                       scale=sc * (1 - 0.15 * (1 - fade)), alpha=fade)

    # ---------------- speed badge
    for (a, b, lab) in SPEED_BADGES:
        if a + 0.2 <= t < b - 0.2:
            u = ease_out_back((t - a - 0.2) / 0.35)
            paste_rgba(canvas, sprites[("badge", lab)], W - 130 - (1 - u) * 300, 425,
                       alpha=clamp(u), scale=1 + 0.04 * math.sin(t * 8))

    # ---------------- SOLVED moment
    if SOLVED <= t < OUTRO_START:
        lt = t - SOLVED
        sc = ease_out_back(lt / 0.45, 3.0)
        paste_rgba(canvas, sprites["solved"], W / 2, 1600, scale=sc * (1 + 0.04 * math.sin(lt * 10)),
                   rot=(1 - ease_out_cubic(lt / 0.5)) * 25, alpha=clamp(lt * 4) * (1 - clamp((t - (OUTRO_START - 0.4)) / 0.4)))
    confetti.draw(canvas, t)

    # ---------------- outro
    if t >= OUTRO_START:
        lt = t - OUTRO_START
        u = ease_out_back((lt - 0.3) / 0.5, 2.2)
        if lt > 0.3:
            paste_rgba(canvas, sprites["out1"], W / 2, 1330, scale=u, alpha=clamp((lt - 0.3) * 3))
        if lt > 0.8:
            u2 = ease_out_cubic((lt - 0.8) / 0.5)
            paste_rgba(canvas, sprites["out2"], W / 2, 1480 + 60 * (1 - u2), alpha=u2,
                       scale=1 + 0.03 * math.sin(lt * 6))
        if lt > 1.3:
            u3 = ease_out_cubic((lt - 1.3) / 0.6)
            paste_rgba(canvas, sprites["out3"], W / 2, 1650, alpha=u3)

    # ---------------- flash / white punch
    fl = mod.get("flash", 0)
    if fl > 0:
        canvas[:] = canvas * (1 - fl * 0.85) + 255 * fl * 0.85
    if t > TOTAL - 0.5:
        canvas *= clamp((TOTAL - t) / 0.5)

    # film grain
    grain = RNG.normal(0, 4.0, (H // 2, W // 2, 1)).astype(np.float32)
    canvas += cv2.resize(grain, (W, H))[..., None]
    return np.clip(canvas, 0, 255).astype(np.uint8)


def build_sprites():
    sp = {}
    sp["hdr_small"] = text_sprite("LAST PERIOD ACTIVITY", 34, FONT_BOLD, (255, 255, 255), tracking=7)
    sp["hdr_big"] = text_sprite("BRAIN TEST 🧠", 76, FONT_BLACK, (20, 20, 20), pill=ACCENT, pad=(40, 10))
    sp["intro_small"] = text_sprite("LAST PERIOD ACTIVITY", 46, FONT_BOLD, (255, 255, 255), tracking=10)
    sp["intro_big"] = text_sprite("BRAIN TEST", 150, FONT_BLACK, ACCENT, stroke=6, stroke_fill=(20, 20, 20))
    sp["intro_brain"] = np.array(emoji_img("🧠", 150))
    sp["intro_sub"] = text_sprite("Can they solve it?", 52, FONT_SEMI, (255, 255, 255),
                                  pill=(0, 0, 0, 150), pad=(36, 16))
    sp["name_bar"] = text_sprite("Neena Yadav Ma'am", 50, FONT_BLACK, (20, 20, 20), pill=(255, 255, 255),
                                 pad=(40, 16), radius=14)
    sp["name_sub"] = text_sprite("Class Teacher", 34, FONT_BOLD, (20, 20, 20), pill=ACCENT,
                                 pad=(24, 8), radius=10)
    styles = {"white": ((20, 20, 20), (255, 255, 255)), "yellow": ((20, 20, 20), ACCENT),
              "cyan": ((20, 20, 20), ACCENT2)}
    for (_, _, txt, style, _) in CAPTIONS:
        fg, bgc = styles[style]
        sp[("cap", txt)] = text_sprite(txt, 58, FONT_BLACK, fg, pill=bgc, pad=(40, 20))
    for (_, _, lab) in SPEED_BADGES:
        sp[("badge", lab)] = text_sprite(lab + " SPEED" if "X" in lab and lab != "SLOW-MO" else lab, 38,
                                         FONT_BLACK, (255, 255, 255), pill=(230, 40, 80), pad=(24, 10))
    for (_, _, txt, hi) in SUBTITLES:
        sp[("sub", txt)] = text_sprite(txt, 62, FONT_BLACK, ACCENT if hi else (255, 255, 255),
                                       stroke=6, stroke_fill=(15, 15, 15))
    sp["rules_badge"] = text_sprite("RULES 📢", 38, FONT_BLACK, (255, 255, 255), pill=(230, 40, 80), pad=(24, 10))
    sp["hook"] = text_sprite("CAN YOU SOLVE THIS? 🤯", 72, FONT_BLACK, (20, 20, 20), pill=ACCENT,
                             pad=(44, 24), radius=26)
    sp["solved"] = text_sprite("SOLVED! 👏", 120, FONT_BLACK, ACCENT, stroke=7, stroke_fill=(20, 20, 20))
    sp["out1"] = text_sprite("Can YOU solve it?", 88, FONT_BLACK, (255, 255, 255), stroke=5,
                             stroke_fill=(20, 20, 20))
    sp["out2"] = text_sprite("Comment your answer 👇", 56, FONT_BLACK, (20, 20, 20), pill=ACCENT, pad=(40, 20))
    sp["out3"] = text_sprite("Neena Yadav Ma'am's Class 💛", 40, FONT_BOLD, (255, 255, 255),
                             pill=(0, 0, 0, 140), pad=(30, 14))
    return sp


# ---------------------------------------------------------------- audio
SR = 44100


def synth_music(total):
    n = int(total * SR)
    t = np.arange(n) / SR
    out = np.zeros(n, np.float32)
    bpm = 112
    beat = 60 / bpm
    # chord progression C G Am F (2 bars each = 8 beats)
    chords = [[261.63, 329.63, 392.0], [246.94, 293.66, 392.0], [220.0, 261.63, 329.63], [174.61, 220.0, 261.63]]
    bass = [65.41, 49.0, 55.0, 43.65]
    bar = beat * 4
    for i in range(int(total / beat) + 1):
        bt = i * beat
        ci = (i // 8) % 4
        s0 = int(bt * SR)
        # kick on every beat
        L = int(0.35 * SR)
        if s0 < n:
            tt = np.arange(min(L, n - s0)) / SR
            f = 50 + 90 * np.exp(-tt * 30)
            out[s0:s0 + len(tt)] += 0.55 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 9)
        # clap on 2 and 4
        if i % 2 == 1 and s0 < n:
            L = int(0.2 * SR)
            tt = np.arange(min(L, n - s0)) / SR
            nz = RNG.normal(0, 1, len(tt)).astype(np.float32)
            nz = np.convolve(nz, [1, -0.9], "same")
            out[s0:s0 + len(tt)] += 0.22 * nz * np.exp(-tt * 22)
        # hats on off-beats
        for off in (0.5,):
            h0 = int((bt + off * beat) * SR)
            if h0 < n:
                L = int(0.06 * SR)
                tt = np.arange(min(L, n - h0)) / SR
                nz = np.diff(RNG.normal(0, 1, len(tt) + 1)).astype(np.float32)
                out[h0:h0 + len(tt)] += 0.10 * nz * np.exp(-tt * 70)
        # pluck arpeggio on 8ths
        for k in range(2):
            p0 = int((bt + k * beat / 2) * SR)
            if p0 >= n:
                continue
            note = chords[ci][(i * 2 + k) % 3] * (2 if (i * 2 + k) % 4 == 3 else 1)
            L = int(0.4 * SR)
            tt = np.arange(min(L, n - p0)) / SR
            tone = np.sin(2 * np.pi * note * tt) + 0.4 * np.sin(2 * np.pi * note * 2 * tt) + 0.15 * np.sin(2 * np.pi * note * 3 * tt)
            out[p0:p0 + len(tt)] += 0.09 * tone * np.exp(-tt * 9)
        # bass on beats
        L = int(beat * 0.9 * SR)
        if s0 < n:
            tt = np.arange(min(L, n - s0)) / SR
            out[s0:s0 + len(tt)] += 0.20 * np.sin(2 * np.pi * bass[ci] * 2 * tt) * np.exp(-tt * 3) * np.minimum(1, tt * 200)
    # warm pad
    for ci in range(int(total / (bar * 2)) + 1):
        a0 = ci * bar * 2
        s0 = int(a0 * SR)
        L = int(bar * 2 * SR)
        if s0 >= n:
            break
        tt = np.arange(min(L, n - s0)) / SR
        env = np.minimum(1, tt / 0.4) * np.minimum(1, (bar * 2 - tt) / 0.4)
        pad = sum(np.sin(2 * np.pi * f * tt) + 0.5 * np.sin(2 * np.pi * f * 1.003 * tt) for f in chords[ci % 4])
        out[s0:s0 + len(tt)] += 0.035 * pad * env
    return out


def add_sfx(out, total):
    n = len(out)

    def whoosh(at, dur=0.6, gain=0.35):
        s0 = int((at - dur * 0.6) * SR)
        L = int(dur * SR)
        s0 = max(0, s0)
        tt = np.arange(min(L, n - s0)) / SR
        nz = RNG.normal(0, 1, len(tt)).astype(np.float32)
        # sweeping band-pass via moving average of varying length (cheap)
        env = np.sin(np.pi * tt / dur) ** 2
        lp = np.convolve(nz, np.ones(12) / 12, "same")
        out[s0:s0 + len(tt)] += gain * (lp * 2.5) * env

    def pop(at, f=900, gain=0.25):
        s0 = int(at * SR)
        if s0 >= n:
            return
        tt = np.arange(min(int(0.12 * SR), n - s0)) / SR
        fr = f * (1 + 1.5 * np.exp(-tt * 40))
        out[s0:s0 + len(tt)] += gain * np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-tt * 35)

    def ding(at, gain=0.3):
        s0 = int(at * SR)
        tt = np.arange(min(int(1.6 * SR), n - s0)) / SR
        sig = sum(np.sin(2 * np.pi * f * tt) * a for f, a in ((1568, 1), (2093, 0.6), (3136, 0.3)))
        out[s0:s0 + len(tt)] += gain * sig * np.exp(-tt * 3)

    def applause(at, dur=3.5, gain=0.18):
        s0 = int(at * SR)
        L = min(int(dur * SR), n - s0)
        sig = np.zeros(L, np.float32)
        for _ in range(int(dur * 60)):
            c = int(RNG.uniform(0, L - 2000))
            tt = np.arange(1500) / SR
            sig[c:c + 1500] += RNG.normal(0, 1, 1500) * np.exp(-tt * 120) * RNG.uniform(0.3, 1)
        env = np.minimum(1, np.arange(L) / (0.2 * SR)) * np.minimum(1, (L - np.arange(L)) / (1.0 * SR))
        out[s0:s0 + L] += gain * sig * env

    whoosh(INTRO_END - 0.3, 1.0, 0.4)
    for b in TRANSITIONS:
        whoosh(b, 0.6)
    for (a, _, _, _, _) in CAPTIONS:
        pop(a)
    pop(0.05, 500, 0.35)
    pop(3.1, 700)
    ding(SOLVED)
    applause(SOLVED)
    pop(OUTRO_START + 0.3, 600, 0.3)
    return out


def write_audio(path, total):
    music = synth_music(total) * 0.5
    # duck music under the teacher's voice
    tt = np.arange(len(music)) / SR
    duck = 1 - 0.88 * np.clip(np.minimum((tt - (INTRO_END - 0.2)) / 0.4, (RULES_END - tt) / 0.4), 0, 1)
    music *= duck.astype(np.float32)
    music = add_sfx(music, total)
    # fade in/out
    n = len(music)
    fade = np.ones(n, np.float32)
    fi, fo = int(0.3 * SR), int(1.2 * SR)
    fade[:fi] = np.linspace(0, 1, fi)
    fade[-fo:] = np.linspace(1, 0, fo)
    music *= fade
    music = np.tanh(music * 1.1) * 0.85
    pcm = (music * 32767).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())


# ---------------------------------------------------------------- main
def main():
    rules, inp, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    preview = len(sys.argv) > 4 and sys.argv[4] == "--stills"
    src = [Source(rules), Source(inp)]
    sprites = build_sprites()
    confetti = Confetti(t0=SOLVED)
    if preview:
        for ts in map(float, sys.argv[5].split(",")):
            fr = render_frame(src, ts, confetti, sprites)
            cv2.imwrite(f"{outp}_{ts:05.2f}.jpg", fr, [cv2.IMWRITE_JPEG_QUALITY, 85])
        return
    wav = outp + ".wav"
    write_audio(wav, TOTAL)
    # teacher's voice: cleaned, normalised, placed at the start of the rules segment
    voice = outp + ".voice.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", rules, "-t", "15.07", "-vn",
                    "-af", f"highpass=f=90,afftdn=nf=-25,loudnorm=I=-15:TP=-1.5,"
                           f"afade=t=out:st=14.97:d=0.1,adelay={int(INTRO_END * 1000)}:all=1",
                    "-ac", "1", "-ar", str(SR), voice], check=True)
    mixed = outp + ".mix.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", wav, "-i", voice, "-filter_complex",
                    "[0][1]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95", mixed], check=True)
    wav = mixed
    nframes = int(TOTAL * FPS)
    ff = subprocess.Popen([
        "ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}",
        "-r", str(FPS), "-i", "-", "-i", wav, "-c:v", "libx264", "-preset", "medium", "-crf", "18",
        "-pix_fmt", "yuv420p", "-profile:v", "high", "-c:a", "aac", "-b:a", "192k",
        "-movflags", "+faststart", "-shortest", outp], stdin=subprocess.PIPE)
    for i in range(nframes):
        ff.stdin.write(render_frame(src, i / FPS, confetti, sprites).tobytes())
        if i % 150 == 0:
            print(f"frame {i}/{nframes}", flush=True)
    ff.stdin.close()
    ff.wait()
    print("done", outp)


if __name__ == "__main__":
    main()
