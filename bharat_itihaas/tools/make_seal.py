"""Procedural 'carved steatite' Indus seal image (unicorn-bull + script signs), embossed with lighting."""
import os, sys
import cv2
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from engine.icons import seal_strokes

W, H = 912, 512
rng = np.random.default_rng(3)
n = cv2.GaussianBlur(rng.random((H, W)).astype(np.float32), (0, 0), 1.5) * 0.6 + \
    cv2.GaussianBlur(rng.random((H, W)).astype(np.float32), (0, 0), 8) * 0.4
# height map: raised square seal block
hmap = np.zeros((H, W), np.float32)
cx, cy, s = W // 2, H // 2 + 6, 205
cv2.rectangle(hmap, (cx - s, cy - s), (cx + s, cy + s), 1.0, -1)
hmap = cv2.GaussianBlur(hmap, (0, 0), 6)
carve = np.zeros((H, W), np.float32)
for st in seal_strokes()[2:]:          # skip outer frame lines
    pts = np.array([[cx + x * s * 0.92, cy + y * s * 0.92] for x, y in st], np.int32)
    cv2.polylines(carve, [pts], False, 1.0, 9, cv2.LINE_AA)
carve = cv2.GaussianBlur(carve, (0, 0), 2.2)
height = hmap * 1.0 - carve * 0.55 + n * 0.08
gy, gx = np.gradient(height)
light = np.array([-0.6, -0.7, 0.4]); light /= np.linalg.norm(light)
nz = np.ones_like(height) * 0.08
norm = np.sqrt(gx ** 2 + gy ** 2 + nz ** 2)
shade = np.clip((-gx * light[0] - gy * light[1] + nz * light[2]) / norm, 0, 1)
base = np.array([150, 132, 112], np.float32) * (0.75 + 0.35 * n[..., None])
img = base * (0.35 + 1.1 * shade[..., None])
img = img * (0.55 + 0.45 * hmap[..., None])                       # background darker
yy, xx = np.mgrid[0:H, 0:W]
spot = np.exp(-(((xx - cx) / 420) ** 2 + ((yy - cy + 40) / 300) ** 2))[..., None]
img = img * (0.35 + 0.75 * spot)
out = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "out", "plates", "part1_s05_seal.png")
cv2.imwrite(out, np.clip(img[..., ::-1], 0, 255).astype(np.uint8))
print(out)
