import cv2, numpy as np, subprocess, sys
from scipy.interpolate import CubicSpline
from scipy.ndimage import gaussian_filter1d

SRC = sys.argv[1]; OUT = sys.argv[2]
W, H, FPS, DUR = 1280, 720, 30, 10.0
N = int(FPS * DUR)

clean = cv2.imread(SRC)
# upscale working canvas
S = 8
big = cv2.resize(clean, (320 * S, 180 * S), interpolation=cv2.INTER_LANCZOS4)
big = cv2.bilateralFilter(big, 9, 30, 9)
blur = cv2.GaussianBlur(big, (0, 0), 3)
big = cv2.addWeighted(big, 1.6, blur, -0.6, 0)
BH, BW = big.shape[:2]

# 2. pseudo depth (0 far .. 1 near)
yy, xx = np.mgrid[0:BH, 0:BW].astype(np.float32)
yn, xn = yy / BH, xx / BW
depth = np.clip((yn - 0.35) / 0.65, 0, 1) ** 0.8 * 0.85
def blob(cx, cy, rx, ry, d):
    e = ((xn - cx) / rx) ** 2 + ((yn - cy) / ry) ** 2
    return np.where(e < 1, d, 0)
depth = np.maximum(depth, blob(0.60, 0.60, 0.07, 0.36, 0.72))   # standing archer
depth = np.maximum(depth, blob(0.30, 0.52, 0.17, 0.25, 0.62))   # ten-headed figure
depth = np.maximum(depth, blob(0.22, 0.38, 0.09, 0.14, 0.50))   # chariot canopy
depth = cv2.GaussianBlur(depth.astype(np.float32), (0, 0), 45)

# 3. camera route along the red path (normalised image coords)
pts = np.array([
    (0.76, 0.56), (0.70, 0.58), (0.66, 0.52), (0.65, 0.46), (0.62, 0.42),
    (0.56, 0.42), (0.47, 0.46), (0.38, 0.50), (0.30, 0.54), (0.22, 0.56),
    (0.17, 0.50), (0.18, 0.44), (0.22, 0.40)])
zooms = np.array([1.5, 1.75, 2.0, 2.25, 2.4, 2.1, 1.8, 2.0, 2.3, 2.2, 2.0, 1.8, 1.65])
rolls = np.array([0, -1, -2.5, -3, -2, 0, 1, 2, 3, 2.5, 1.5, 0.5, 0])
# keyframe times following the requested timeline
kt = np.array([0, 1.0, 1.9, 2.7, 3.6, 4.6, 5.6, 6.5, 7.3, 8.1, 8.8, 9.4, 10.0])
t = np.linspace(0, DUR, N)
# ease in / out on time
te = DUR * (0.5 - 0.5 * np.cos(np.pi * t / DUR)) * 0.25 + t * 0.75
cx = CubicSpline(kt, pts[:, 0], bc_type='clamped')(te)
cy = CubicSpline(kt, pts[:, 1], bc_type='clamped')(te)
zm = CubicSpline(kt, zooms, bc_type='clamped')(te)
rl = CubicSpline(kt, rolls, bc_type='clamped')(te)
# soft settle in last 0.6s
for a in (cx, cy, zm, rl):
    a[:] = gaussian_filter1d(a, 3, mode='nearest')
for i in range(N):
    hz = 0.5 / zm[i] + 0.01
    cx[i] = np.clip(cx[i], hz, 1 - hz); cy[i] = np.clip(cy[i], hz, 1 - hz)
refx = gaussian_filter1d(cx, 40, mode='nearest')
refy = gaussian_filter1d(cy, 40, mode='nearest')

# dust particles (x, y, depth)
rng = np.random.default_rng(3)
P = 140
px, py, pd = rng.random(P), rng.random(P), rng.random(P)
psz = 1 + pd * 1.5

# canvas texture
tex = rng.normal(0, 1, (H, W)).astype(np.float32)
tex = cv2.GaussianBlur(tex, (0, 0), 0.8) * 4
vy, vx = np.mgrid[0:H, 0:W].astype(np.float32)
vig = 1 - 0.35 * (((vx / W - 0.5) * 1.6) ** 2 + ((vy / H - 0.5) * 1.6) ** 2)
vig = vig[..., None]

ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24',
                       '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'slow',
                       '-crf', '17', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
ox, oy = vx - W / 2, vy - H / 2
PAR = 0.55   # parallax strength
for i in range(N):
    z = zm[i]; a = np.deg2rad(rl[i])
    scale = (BW / z) / W
    rx = (ox * np.cos(a) - oy * np.sin(a)) * scale
    ry = (ox * np.sin(a) + oy * np.cos(a)) * scale
    sx = (cx[i] * BW + rx).astype(np.float32); sy = (cy[i] * BH + ry).astype(np.float32)
    d = cv2.remap(depth, sx, sy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    dfx = (cx[i] - refx[i]) * BW; dfy = (cy[i] - refy[i]) * BH
    k = PAR * (d - 0.45)
    mx = (sx + k * dfx).astype(np.float32); my = (sy + k * dfy).astype(np.float32)
    fr = cv2.remap(big, mx, my, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    # dust
    tt = t[i]
    dust = np.zeros((H, W), np.float32)
    for j in range(P):
        wx = (px[j] + 0.012 * tt + 0.003 * np.sin(tt + j)) % 1.0
        wy = (py[j] - 0.006 * tt * (0.5 + pd[j])) % 1.0
        # dust parallax: nearer specks move with camera faster
        u = (wx - 0.5 - (cx[i] - 0.5) * (0.5 + pd[j] * 1.5)) % 1.0 * W
        v = (wy - 0.5 - (cy[i] - 0.5) * (0.5 + pd[j] * 1.5)) % 1.0 * H
        cv2.circle(dust, (int(u), int(v)), int(psz[j]), 0.15 + 0.3 * pd[j], -1, cv2.LINE_AA)
    dust = cv2.GaussianBlur(dust, (0, 0), 1.2)[..., None]
    fr = fr + dust * np.array([90, 170, 230], np.float32)
    # warm haze
    fr = fr * vig + tex[..., None]
    fr = fr * np.array([0.93, 1.0, 1.06]) + np.array([0, 3, 8])
    ff.stdin.write(np.clip(fr, 0, 255).astype(np.uint8).tobytes())
ff.stdin.close(); ff.wait()
print('done', OUT)
