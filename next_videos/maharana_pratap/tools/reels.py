"""Full-screen 9:16 Reels (Instagram/Shorts) from the final film.
Instead of a letterboxed 16:9 strip, each scene is smart-cropped to 9:16 (crop follows the busiest/most detailed region of
the scene), big Reels-style captions (3-4 words at a time) sit in the safe zone, hook title on top, end card at the end.
Audio = music-free voice track (music added in the app).  usage: python3 tools/reels.py [i ...]   -> final/release/Reel_XX.mp4"""
import json, os, subprocess, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
MP = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); FF = f'{MP}/../../studio/bin/ffmpeg'
FO = f'{MP}/../../bharat_itihaas/assets/fonts'; REL = f'{MP}/final/release'
SRC = f'{MP}/final/Maharana_Pratap_FULL.mp4'; AUD = f'{MP}/final/film_nomusic.wav'
W, H, FPS, SW, SH = 1080, 1920, 30, 1920, 1080
CW = int(SH * W / H) // 2 * 2                     # 606: source crop width for 9:16 at full height
F = lambda n: ImageFont.truetype(f'{FO}/Mukta-ExtraBold.ttf', n)

def layer(draw_fn, h):
    """Render an RGBA strip of full width; returns (premultiplied fg uint16, alpha uint16) for fast blending."""
    im = Image.new('RGBA', (W, h), (0, 0, 0, 0)); draw_fn(ImageDraw.Draw(im), im); a = np.array(im)
    al = a[..., 3:4].astype(np.uint16); return (a[..., 2::-1].astype(np.uint16) * al), al   # RGB->BGR
def blend(fr, lay, y, k=1.0):
    fg, al = lay; h = fg.shape[0]
    if k < 1: fg, al = (fg * k).astype(np.uint16), (al * k).astype(np.uint16)
    reg = fr[y:y + h].astype(np.uint16); fr[y:y + h] = ((fg + reg * (255 - al)) // 255).astype(np.uint8)
def wrap(d, text, font, maxw):
    lines, cur = [], ''
    for w in text.split():
        t = (cur + ' ' + w).strip()
        if cur and d.textlength(t, font=font) > maxw: lines.append(cur); cur = w
        else: cur = t
    return lines + [cur]
def grad(im, top):
    g = np.linspace(0.62, 0, im.size[1]) if top else np.linspace(0, 0.62, im.size[1])
    a = np.zeros((im.size[1], W, 4), np.uint8); a[..., 3] = (g[:, None] * 255).astype(np.uint8)
    im.alpha_composite(Image.fromarray(a, 'RGBA'))
def title_layer(title):
    def fn(d, im):
        grad(im, True); f = F(70)
        for i, l in enumerate(wrap(d, title, f, 860)):
            tw = d.textlength(l, font=f)
            d.text(((W - tw) / 2, 250 + i * 86), l, font=f, fill=(255, 214, 110) if i == 0 else (255, 255, 255), stroke_width=6, stroke_fill=(0, 0, 0))
    return layer(fn, 560)
def cap_layer(text):
    def fn(d, im):
        f = F(84)
        for i, l in enumerate(wrap(d, text, f, 790)):
            tw = d.textlength(l, font=f); d.text(((W - tw) / 2, 10 + i * 100), l, font=f, fill=(255, 255, 255), stroke_width=9, stroke_fill=(0, 0, 0))
    return layer(fn, 230)
def end_layer():
    def fn(d, im):
        f1, f2 = F(62), ImageFont.truetype(f'{FO}/Cinzel.ttf', 64)
        s = 'Poori kahani YouTube par'; tw = d.textlength(s, font=f1)
        d.rounded_rectangle([(W - tw) / 2 - 36, 40, (W + tw) / 2 + 36, 150], 26, fill=(180, 30, 25, 240))
        d.text(((W - tw) / 2, 52), s, font=f1, fill=(255, 255, 255))
        s = 'TY CHRONICLES'; tw = d.textlength(s, font=f2)
        d.text(((W - tw) / 2, 190), s, font=f2, fill=(236, 190, 105), stroke_width=4, stroke_fill=(0, 0, 0))
    return layer(fn, 300)
BOT = layer(lambda d, im: grad(im, False), 520)

def captions(segs, lines):
    """Reels chunks: each subtitle line split into ~3-4 word pieces, timed proportionally to characters. Short-time seconds."""
    out, off = [], 0.0
    for st, du in segs:
        for L in lines:
            if L['e'] <= st or L['s'] >= st + du: continue
            words = L['hi'].split(); chunks, cur = [], []
            for w in words:
                cur.append(w)
                if len(' '.join(cur)) >= 16 or w[-1] in '.,?!:;': chunks.append(' '.join(cur)); cur = []
            if cur: chunks.append(' '.join(cur))
            tot = sum(len(c) + 2 for c in chunks); t = L['s']
            for c in chunks:
                e = t + (L['e'] - L['s']) * (len(c) + 2) / tot
                a, b = max(t, st), min(e, st + du)
                if b - a > 0.12: out.append((a - st + off, b - st + off, c))
                t = e
        off += du
    return out

def analyse(st, du):
    """Per-frame crop centre (source px) at FPS: scene cuts by frame difference, one centre per scene from detail energy."""
    n = int(round(du * FPS)); w, h = 384, 216
    p = subprocess.run([FF, '-v', 'error', '-ss', f'{st:.3f}', '-t', f'{du:.3f}', '-i', SRC, '-vf', f'fps={FPS},scale={w}:{h}',
                        '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], capture_output=True, check=True).stdout
    fr = np.frombuffer(p, np.uint8)[:n * w * h].reshape(-1, h, w).astype(np.float32); n = len(fr)
    cuts = [0] + [k for k in range(1, n) if np.abs(fr[k] - fr[k - 1]).mean() > 18] + [n]
    def bars(g):                                        # letterbox rows (median dark) top/bottom, in analysis px
        m = np.median(g, 1); t = 0; b = h
        while t < h * .3 and m[t] < 16: t += 1
        while b > h * .7 and m[b - 1] < 16: b -= 1
        return t, b
    xs = np.arange(w); prior = np.exp(-((xs - w / 2) / (w * 0.32)) ** 2)
    cen = np.zeros(n); ys = np.zeros((n, 2))
    for a, b in zip(cuts[:-1], cuts[1:]):
        if b <= a: continue
        cs = []; bb = np.median([bars(fr[k]) for k in range(a, b, 3)], 0); bb[1] = min(bb[1], h * .85); ys[a:b] = (bb + [2, -2]) * SH / h
        for k in range(a, b, 3):
            g = fr[k][int(bb[0]) + 6:int(bb[1]) - 6]
            e = np.abs(cv2.Sobel(g, cv2.CV_32F, 1, 0)) + np.abs(cv2.Sobel(g, cv2.CV_32F, 0, 1))
            col = np.convolve(e.sum(0), np.ones(int(w * CW / SW)) / 1, 'same') * prior
            cs.append(np.argmax(col))
        cen[a:b] = np.median(cs) * SW / w
    return cen, ys, n

def make(i, s, lines):
    out = f'{REL}/Reel_{i:02d}.mp4'; segs = s['segs']; dur = sum(d for _, d in segs)
    T = title_layer(s['title']); E = end_layer(); caps = captions(segs, lines); cache = {}
    ain = []; [ain.extend(['-ss', f'{a:.3f}', '-t', f'{d:.3f}', '-i', AUD]) for a, d in segs]; na = len(segs)
    af = ''.join(f'[{k + 1}:a]' for k in range(na)) + f'concat=n={na}:v=0:a=1,afade=t=in:d=0.05,afade=t=out:st={dur - 1:.2f}:d=1[au]'
    enc = subprocess.Popen([FF, '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-'] + ain +
                           ['-filter_complex', af, '-map', '0:v', '-map', '[au]', '-t', f'{dur:.3f}', '-c:v', 'libx264', '-crf', '18', '-preset', 'medium',
                            '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
    t0 = 0.0; total = int(round(dur * FPS)); k = 0
    for st, du in segs:
        cen, ys, n = analyse(st, du)
        dec = subprocess.Popen([FF, '-v', 'error', '-ss', f'{st:.3f}', '-t', f'{du:.3f}', '-i', SRC, '-vf', f'fps={FPS}', '-f', 'rawvideo',
                                '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
        for j in range(n):
            buf = dec.stdout.read(SW * SH * 3)
            if len(buf) < SW * SH * 3: break
            src = np.frombuffer(buf, np.uint8).reshape(SH, SW, 3)
            z = 1 + 0.04 * (j / max(n, 1))                        # slow push-in for motion
            ya, yb = ys[j]; chh = int((yb - ya) / z); cw = int(chh * W / H)
            x1 = int(np.clip(cen[j] - cw / 2, 0, SW - cw)); y1 = int(ya + (yb - ya - chh) / 2)
            fr = cv2.resize(src[y1:y1 + chh, x1:x1 + cw], (W, H), interpolation=cv2.INTER_CUBIC)
            t = k / FPS
            blend(fr, T, 0); blend(fr, BOT, H - 520)
            for a, b, c in caps:
                if a <= t < b:
                    if c not in cache: cache[c] = cap_layer(c)
                    blend(fr, cache[c], 1180); break
            if t > dur - 3.2: blend(fr, E, 640, min(1, (t - dur + 3.2) / 0.5))
            if t > dur - 0.8: fr = (fr * max(0, (dur - t) / 0.8)).astype(np.uint8)
            enc.stdin.write(fr.tobytes()); k += 1
        dec.kill(); dec.wait()
    enc.stdin.close(); enc.wait(); print('reel', out, round(dur, 1), k, flush=True)

if __name__ == '__main__':
    spec = json.load(open(f'{REL}/shorts.json')); lines = json.load(open(f'{REL}/subs_lines.json'))
    ids = [int(a) for a in sys.argv[1:]] or range(1, len(spec) + 1)
    for i in ids: make(i, spec[i - 1], lines)
