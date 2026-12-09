"""Still-image art styles for the documentary (applied once per image, cached in assets/styl/<key>@<style>.png).
Categories mixed through the film: painting, sketch/board, crafts, print, graphic, line diagram, cartoon, game,
film, screen, light, miniature. Each fn: uint8 RGB -> uint8 RGB (same size)."""
import os, cv2, numpy as np
MP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def _f(a): return np.clip(a, 0, 1)
def _u(a): return (np.clip(a, 0, 1) * 255).astype(np.uint8)
def paper(h, w, k=.05, seed=1, col=(.94, .90, .82)):
    r = np.random.default_rng(seed); n = r.standard_normal((h // 4, w // 4)).astype(np.float32)
    n = cv2.resize(cv2.GaussianBlur(n, (0, 0), 1.2), (w, h)); f = r.standard_normal((h, w)).astype(np.float32) * .3
    return np.ones((h, w, 3), np.float32) * col * (1 + k * (n + f))[..., None]
def gray(im): return cv2.cvtColor(im, cv2.COLOR_RGB2GRAY)
def edges(im, a=40, b=110, blur=1.5):
    g = cv2.GaussianBlur(gray(im), (0, 0), blur); return cv2.Canny(g, a, b)
def kq(im, k=10, small=640):
    h, w = im.shape[:2]; s = cv2.resize(im, (small, int(small * h / w)), interpolation=cv2.INTER_AREA)
    for _ in range(2): s = cv2.bilateralFilter(s, 9, 50, 7)
    Z = s.reshape(-1, 3).astype(np.float32)
    _, lab, cen = cv2.kmeans(Z, k, None, (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 15, 1), 2, cv2.KMEANS_PP_CENTERS)
    return cv2.resize(cen[lab.flatten()].reshape(s.shape).astype(np.uint8), (w, h), interpolation=cv2.INTER_NEAREST)

def watercolor(im):
    h, w = im.shape[:2]; s = cv2.stylization(im, sigma_s=60, sigma_r=0.45).astype(np.float32) / 255
    s = s ** 0.85; bleed = cv2.GaussianBlur(s, (0, 0), 3); s = s * 0.6 + bleed * 0.4
    e = cv2.GaussianBlur(edges(im, 60, 140).astype(np.float32) / 255, (0, 0), 1)[..., None]
    out = paper(h, w, .06, 3, (.97, .95, .90)) * (0.25 + 0.75 * s) - e * 0.25
    return _u(out)
def oil(im):
    s = kq(im, 14, 760); s = cv2.edgePreservingFilter(s, flags=1, sigma_s=40, sigma_r=0.4).astype(np.float32) / 255
    g = cv2.GaussianBlur(gray(im).astype(np.float32) / 255, (0, 0), 1.5)
    emb = cv2.filter2D(g, -1, np.array([[-2, -1, 0], [-1, 1, 1], [0, 1, 2]], np.float32)) * 0.35
    hsv = cv2.cvtColor(_u(s), cv2.COLOR_RGB2HSV).astype(np.float32); hsv[..., 1] = np.clip(hsv[..., 1] * 1.3, 0, 255)
    s = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2RGB).astype(np.float32) / 255
    return _u(s + emb[..., None] * 0.6)
def pencil(im):
    g, _ = cv2.pencilSketch(im, sigma_s=50, sigma_r=0.07, shade_factor=0.04)
    h, w = g.shape; return _u(paper(h, w, .05, 4) * (g.astype(np.float32) / 255)[..., None] ** 1.3)
def chalk(im):
    h, w = im.shape[:2]; e = edges(im, 30, 90, 1.2).astype(np.float32) / 255
    e = cv2.GaussianBlur(cv2.dilate(e, np.ones((2, 2), np.uint8)), (0, 0), .7)
    r = np.random.default_rng(2).random((h, w)).astype(np.float32); e = e * (0.55 + 0.45 * r)
    shade = (1 - gray(im).astype(np.float32) / 255) * 0.0 + (gray(im).astype(np.float32) / 255) * 0.18
    board = np.ones((h, w, 3), np.float32) * [.12, .20, .16] * (1 + .08 * cv2.GaussianBlur(r, (0, 0), 30)[..., None])
    return _u(board + (e[..., None] * 0.9 + shade[..., None]) * [.95, .95, .9])
def whiteboard(im):
    h, w = im.shape[:2]; e = cv2.GaussianBlur(cv2.dilate(edges(im, 40, 110), np.ones((2, 2), np.uint8)).astype(np.float32) / 255, (0, 0), .8)
    wash = cv2.GaussianBlur(kq(im, 6, 400).astype(np.float32) / 255, (0, 0), 4)
    base = np.ones((h, w, 3), np.float32) * .97; base = base * 0.75 + wash * 0.25 + 0.05
    return _u(base * (1 - e[..., None] * 0.85) + e[..., None] * [.08, .10, .25] * 0.85)
def shadow(im):                                     # shadow puppetry: dark shapes against a lamp-lit cloth screen
    h, w = im.shape[:2]; g = cv2.GaussianBlur(gray(im), (0, 0), 2).astype(np.float32) / 255
    m = cv2.GaussianBlur((g < np.percentile(g, 45)).astype(np.float32), (0, 0), 1.2)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); lamp = np.exp(-(((xx - w * .5) / (w * .55)) ** 2 + ((yy - h * .45) / (h * .6)) ** 2))
    screen = paper(h, w, .07, 6, (1.0, .78, .42)) * (0.35 + 0.75 * lamp)[..., None]
    return _u(screen * (1 - m[..., None] * 0.93))
def stained(im):
    q = kq(im, 9, 300); h, w = im.shape[:2]
    e = cv2.dilate(cv2.Canny(cv2.GaussianBlur(q, (0, 0), 1), 20, 60), np.ones((5, 5), np.uint8)).astype(np.float32) / 255
    hsv = cv2.cvtColor(q, cv2.COLOR_RGB2HSV).astype(np.float32); hsv[..., 1] = np.clip(hsv[..., 1] * 1.8 + 30, 0, 255); hsv[..., 2] = np.clip(hsv[..., 2] * 1.15 + 15, 0, 255)
    c = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2RGB).astype(np.float32) / 255
    glow = 1 + .15 * cv2.GaussianBlur(np.random.default_rng(3).random((h // 20, w // 20)).astype(np.float32), (0, 0), 1)
    glow = cv2.resize(glow, (w, h))[..., None]
    return _u(c * glow * (1 - e[..., None]) + e[..., None] * .04)
def woodcut(im):
    h, w = im.shape[:2]; g = cv2.createCLAHE(2.0, (8, 8)).apply(gray(im)).astype(np.float32) / 255; g = cv2.GaussianBlur(g, (0, 0), 1.8)
    yy, xx = np.mgrid[0:h, 0:w]; wav = np.sin(xx / 110.0) * 7 + np.sin(yy / 70.0) * 4
    h1 = ((xx + yy + wav) % 10) < 3.5; h2 = ((xx - yy * .6 + wav) % 13) < 2
    ink = (g < .22) | ((g < .42) & h1) | ((g < .6) & h2 & h1)
    ink |= cv2.dilate(cv2.Canny((cv2.GaussianBlur(g, (0, 0), 2.5) * 255).astype(np.uint8), 30, 70), np.ones((2, 2), np.uint8)) > 0
    hsv = cv2.cvtColor(im, cv2.COLOR_RGB2HSV); red = ((hsv[..., 0] < 14) | (hsv[..., 0] > 165)) & (hsv[..., 1] > 120) & (hsv[..., 2] > 110)
    out = paper(h, w, .04, 1); out[red] = [.78, .22, .12]; out[ink] = [.10, .08, .07]; return _u(out)
def engraving(im):
    h, w = im.shape[:2]; g = cv2.GaussianBlur(cv2.createCLAHE(2.0, (8, 8)).apply(gray(im)), (0, 0), 1.2).astype(np.float32) / 255
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); ph = yy + 6 * np.sin(xx / 60 + yy / 200)
    line = 0.5 + 0.5 * np.sin(ph * 2 * np.pi / 5.0)         # banknote-style parallel lines; thickness follows darkness
    ink = line < (1 - g) * 1.05; out = paper(h, w, .03, 7, (.93, .91, .84)); out[ink] = [.16, .12, .10]
    return _u(out)
def popart(im):
    h, w = im.shape[:2]; q = kq(im, 5, 320).astype(np.float32) / 255
    L = q @ np.array([.3, .59, .11]); pal = np.array([[.98, .85, .1], [.95, .3, .25], [.1, .55, .85], [.08, .06, .1]])
    idx = np.digitize(L, [.25, .5, .72]); c = pal[3 - idx]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); cell = 11
    d = np.hypot((xx % cell) - cell / 2, (yy % cell) - cell / 2); dots = d < (1 - L) * cell * 0.55
    c[dots & (idx >= 1)] *= 0.55
    e = cv2.dilate(edges(im, 50, 130, 2), np.ones((3, 3), np.uint8)) > 0; c[e] = [.05, .05, .05]
    return _u(c)
def silhouette(im):                                    # graphic silhouette rhythm: black shapes on a sunset gradient
    h, w = im.shape[:2]; g = cv2.GaussianBlur(gray(im), (0, 0), 1.5).astype(np.float32) / 255
    m = g < np.percentile(g, 40); yy = np.linspace(0, 1, h)[:, None, None]
    sky = (1 - yy) * np.array([.98, .55, .18]) + yy * np.array([.55, .08, .12]); out = np.broadcast_to(sky, (h, w, 3)).copy()
    out[m] = [.05, .03, .04]; return _u(out)
def blueprint(im):
    h, w = im.shape[:2]; e = cv2.GaussianBlur(cv2.dilate(edges(im, 40, 100, 1.4), np.ones((2, 2), np.uint8)).astype(np.float32) / 255, (0, 0), .6)
    yy, xx = np.mgrid[0:h, 0:w]; grid = (((xx % 40) == 0) | ((yy % 40) == 0)).astype(np.float32) * 0.18
    base = np.ones((h, w, 3), np.float32) * [.06, .22, .48]
    return _u(base + (e + grid)[..., None] * [.85, .92, 1.0])
def comic(im):
    q = kq(im, 12, 700).astype(np.float32) / 255
    hsv = cv2.cvtColor(_u(q), cv2.COLOR_RGB2HSV).astype(np.float32); hsv[..., 1] = np.clip(hsv[..., 1] * 1.35, 0, 255)
    q = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2RGB).astype(np.float32) / 255
    e = cv2.dilate(edges(im, 60, 150, 2), np.ones((3, 3), np.uint8)).astype(np.float32) / 255
    return _u(q * (1 - e[..., None]) + e[..., None] * .03)
def pixel(im):
    h, w = im.shape[:2]; s = cv2.resize(im, (240, int(240 * h / w)), interpolation=cv2.INTER_AREA)
    q = kq(s, 16, 240); return cv2.resize(q, (w, h), interpolation=cv2.INTER_NEAREST)
def silent(im):                                        # 1920s orthochromatic print; flicker/scratches added per frame
    g = gray(im).astype(np.float32) / 255; g = np.clip((g - .05) * 1.35, 0, 1) ** 1.15
    g = cv2.GaussianBlur(g, (0, 0), .8); return _u(np.repeat(g[..., None], 3, 2) * [1.0, .97, .9])
def hologram(im):
    h, w = im.shape[:2]; g = gray(im).astype(np.float32) / 255; e = cv2.GaussianBlur(edges(im, 40, 100).astype(np.float32) / 255, (0, 0), 1)
    yy = np.arange(h)[:, None]; scan = 0.75 + 0.25 * ((yy % 4) < 2)
    out = (g[..., None] * 0.45 + e[..., None] * 1.2) * [.25, .95, 1.0] * scan[..., None]
    return _u(out + cv2.GaussianBlur(out, (0, 0), 6) * 0.5)
def neon(im):
    h, w = im.shape[:2]; e = cv2.dilate(edges(im, 50, 130, 1.8), np.ones((2, 2), np.uint8)).astype(np.float32) / 255
    hue = np.linspace(0, 1, w)[None, :, None]; col = (1 - hue) * np.array([1.0, .2, .7]) + hue * np.array([.2, .9, 1.0])
    line = e[..., None] * col; glow = cv2.GaussianBlur(line, (0, 0), 7) * 2.2 + cv2.GaussianBlur(line, (0, 0), 20) * 1.5
    return _u(gray(im)[..., None].astype(np.float32) / 255 * .12 + line + glow)
def tiltshift(im):
    h, w = im.shape[:2]; b = cv2.GaussianBlur(im, (0, 0), 9).astype(np.float32); a = im.astype(np.float32)
    yy = np.linspace(0, 1, h)[:, None, None]; m = np.clip(np.abs(yy - 0.58) / 0.22 - 0.4, 0, 1)
    o = a * (1 - m) + b * m; hsv = cv2.cvtColor(o.astype(np.uint8), cv2.COLOR_RGB2HSV).astype(np.float32)
    hsv[..., 1] = np.clip(hsv[..., 1] * 1.55, 0, 255); hsv[..., 2] = np.clip(hsv[..., 2] * 1.1 + 8, 0, 255)
    return cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2RGB)
def miniature(im):                                     # gilded Mewar/Mughal miniature painting look
    q = kq(im, 12, 900); hsv = cv2.cvtColor(q, cv2.COLOR_RGB2HSV).astype(np.float32); hsv[..., 1] = np.clip(hsv[..., 1] * 1.45, 0, 255)
    q = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2RGB).astype(np.float32) / 255; h, w = q.shape[:2]
    e = cv2.GaussianBlur(cv2.Canny(gray(_u(q)), 40, 100).astype(np.float32) / 255, (0, 0), .8)[..., None]
    out = q * (1 - .75 * e) + np.array([.25, .12, .05]) * .75 * e
    return _u(out * paper(h, w, .035, 5, (1, 1, 1)))
STYLES = dict(watercolor=watercolor, oil=oil, pencil=pencil, chalk=chalk, whiteboard=whiteboard, shadow=shadow, stained=stained,
              woodcut=woodcut, engraving=engraving, popart=popart, silhouette=silhouette, blueprint=blueprint, comic=comic,
              pixel=pixel, silent=silent, hologram=hologram, neon=neon, tiltshift=tiltshift, miniature=miniature)
def styled_path(key, style, src):
    out = f'{MP}/assets/styl/{key}@{style}.png'
    if not os.path.exists(out):
        os.makedirs(os.path.dirname(out), exist_ok=True)
        im = cv2.cvtColor(cv2.imread(src), cv2.COLOR_BGR2RGB); res = STYLES[style](im)
        cv2.imwrite(out, cv2.cvtColor(res, cv2.COLOR_RGB2BGR))
    return out
if __name__ == '__main__':
    import sys, time
    key = sys.argv[1] if len(sys.argv) > 1 else 'x12_c'; tiles = []
    for s in STYLES:
        t = time.time(); p = styled_path(key, s, f'{MP}/assets/xl/{key}.png'); im = cv2.imread(p)
        im = cv2.resize(im, (384, 220)); cv2.putText(im, s, (8, 24), cv2.FONT_HERSHEY_SIMPLEX, .8, (0, 0, 255), 2); tiles.append(im)
        print(s, round(time.time() - t, 1), flush=True)
    while len(tiles) % 5: tiles.append(np.zeros_like(tiles[0]))
    cv2.imwrite(f'{MP}/final/stills/styles_{key}.jpg', np.vstack([np.hstack(tiles[i:i + 5]) for i in range(0, len(tiles), 5)]))
