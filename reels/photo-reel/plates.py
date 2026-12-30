"""Splits the reference photo into plates the animation can move:
   assets/bare.jpg  - teeth without faces or elastic chain
   assets/chain.jpg - teeth without faces, elastics on
"""
import os, json
import cv2, numpy as np
from scipy.sparse import lil_matrix, csr_matrix
from scipy.sparse.linalg import spsolve
im = cv2.imread('ref.png').astype(np.float32); H, W = im.shape[:2]
# face boxes: cx, cy, half width, half height, tilt (degrees)
FACES = json.load(open('faces.json'))
def membrane(img, mask):
    """Smooth fill from the boundary: ideal for enamel, which has no texture to lose."""
    ys, xs = np.nonzero(mask); n = len(ys); idx = -np.ones(mask.shape, int); idx[ys, xs] = np.arange(n)
    r, c, v, b = [], [], [], np.zeros((n, 3))
    for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        yy, xx = np.clip(ys+dy, 0, H-1), np.clip(xs+dx, 0, W-1); j = idx[yy, xx]; ins = j >= 0
        r += list(np.nonzero(ins)[0]); c += list(j[ins]); v += [-1]*int(ins.sum()); b[~ins] += img[yy[~ins], xx[~ins]]
    A = csr_matrix((v+[4]*n, (r+list(range(n)), c+list(range(n)))), shape=(n, n))
    out = img.copy(); s = np.stack([spsolve(A.tocsc(), b[:, k]) for k in range(3)], 1)
    out[ys, xs] = s + np.random.default_rng(1).normal(0, 1.1, (n, 1)); return out
faces = im.copy()
for cx, cy, a, b, tilt in FACES:
    m = np.zeros((H, W), np.uint8); cv2.ellipse(m, ((cx, cy), (2*a, 2*b), tilt), 255, -1)
    # superellipse-ish: fatten the ellipse towards its corners
    box = cv2.boxPoints(((cx, cy), (2*a*.86, 2*b*.86), tilt)).astype(np.int32); cv2.fillPoly(m, [box], 255)
    faces = membrane(faces, m > 0)
for cx, cy, rad in json.load(open('spots.json')):  # leftover blush at the edge of the removed faces
    m = np.zeros((H, W), np.uint8); cv2.circle(m, (cx, cy), rad, 1, -1); faces = membrane(faces, m > 0)
hsv = cv2.cvtColor(np.clip(faces, 0, 255).astype(np.uint8), cv2.COLOR_BGR2HSV); h, s, v = [hsv[..., k].astype(int) for k in range(3)]
pink = ((h > 160) & (h < 176) & (s > 85) & (v > 150)).astype(np.uint8); pink[:1080] *= 1
band = np.zeros((H, W), np.uint8)
for x0, x1, y0, y1 in json.load(open('bands.json')): band[y0:y1, x0:x1] = 1
pink = pink & band
n, lab, st, _ = cv2.connectedComponentsWithStats(pink); keep = np.isin(lab, [i for i in range(1, n) if st[i, 4] > 60]).astype(np.uint8)
f8 = np.clip(faces, 0, 255).astype(np.uint8)
# Cut the strand that crosses between the front pair, then close each ring by turning its other half round.
soft = cv2.GaussianBlur(cv2.dilate(keep, np.ones((3, 3))).astype(np.float32), (0, 0), 1.0)
def close_ring(c, x0, x1, wipe, wire):
    global f8, soft
    src, ss_ = f8.astype(np.float32).copy(), soft.copy(); m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [np.array(wipe, np.int32)], 1)
    g = membrane(src, m > 0)
    (xa, ya), (xb, yb) = wire; yy, xx = np.mgrid[0:H, 0:W]; off = yy-(ya+(yb-ya)*(xx-xa)/(xb-xa))  # redraw the wire inside the ring
    tone = np.interp(off, [-6, -4, -2, 0, 3, 6], [60, 130, 205, 135, 85, 45]); cov = np.clip(6-np.abs(off), 0, 1)*(m > 0)
    g = g*(1-cov[..., None])+tone[..., None]*cov[..., None]
    a = np.where(m > 0, 0, ss_)
    for y in range(1170, 1290):
        for x in range(x0, x1):
            q = 1.0*ss_[2*c[1]-y, 2*c[0]-x]
            if q > .01: g[y, x] = g[y, x]*(1-q)+src[2*c[1]-y, 2*c[0]-x]*q; a[y, x] = max(a[y, x], q)
    f8 = np.clip(g, 0, 255).astype(np.uint8); soft = a
close_ring((568, 1231), 604, 640, [(604, 1196), (640, 1192), (638, 1262), (604, 1262)], ((600, 1231), (645, 1227)))
close_ring((738, 1206), 660, 703, [(652, 1190), (703, 1176), (706, 1248), (663, 1258)], ((650, 1221), (707, 1211)))
hv = cv2.cvtColor(f8, cv2.COLOR_BGR2HSV).astype(np.float32); pinkish = np.clip((hv[..., 1]-45)/40, 0, 1)*((hv[..., 0] > 150) | (hv[..., 0] < 3))
halo = cv2.GaussianBlur(cv2.dilate((soft > .3).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (11, 11))).astype(np.float32), (0, 0), 1.2)
soft = np.maximum(soft, halo*pinkish*band)
# Before the chain arrives the same rings are plain silver ties.
lum = f8.astype(np.float32) @ np.array([.2, .45, .35], np.float32); grey = np.stack([lum*1.02, lum*.98, lum*.96], -1)*.92
bare = f8*(1-soft[..., None])+grey*soft[..., None]; bare = np.clip(bare, 0, 255).astype(np.uint8)
os.makedirs('assets', exist_ok=True)
def save(name, x):
    u = cv2.resize(x, None, fx=2, fy=2, interpolation=cv2.INTER_LANCZOS4).astype(np.float32); u += .55*(u-cv2.GaussianBlur(u, (0, 0), 2.2))
    cv2.imwrite(f'assets/{name}.jpg', np.clip(u, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 94])
save('bare', bare); save('chain', f8)
cv2.imwrite('/tmp/claude-0/s/629680988869/scratchpad/ref/bare1x.png', bare); cv2.imwrite('/tmp/claude-0/s/629680988869/scratchpad/ref/chain1x.png', f8)
