"""Makes assets/nobracket.jpg for Reel 10: the pink-ring plate with the right front tooth's bracket painted out. Run after plates.py."""
import cv2, numpy as np
im = cv2.imread('assets/chain.jpg').astype(np.float32); x0, y0 = 1270, 2200; c = im[y0:y0+420, x0:x0+420]
m = np.zeros((420, 420), np.uint8); cv2.ellipse(m, (208, 205), (146, 78), -7, 0, 360, 255, -1); cv2.fillPoly(m, [np.array([[122, 122], [262, 96], [290, 286], [142, 316]])], 255)
o = c.copy()
for x in range(420): # carry the enamel across from above and below
    ys = np.where(m[:, x])[0]
    if len(ys): a, b = ys[0], ys[-1]; A = c[max(0, a-9):a-1, x].mean(0); B = c[b+1:b+9, x].mean(0); t = ((np.arange(a, b+1)-a)/(b-a+1))[:, None]; t = t*t*(3-2*t); o[a:b+1, x] = A*(1-t)+B*t
sm = cv2.GaussianBlur(o, (31, 31), 9); f = cv2.GaussianBlur((cv2.erode(m, np.ones((9, 9)))/255.).astype(np.float32), (15, 15), 4)[..., None]; edge = np.clip(np.abs(np.arange(420)-326)/14., 0, 1)[None, :, None]
g = np.random.default_rng(1).normal(0, 1.6, (420, 420, 1)); o = o*(1-f*edge)+(sm+cv2.GaussianBlur(g, (3, 3), 1)[..., None]*2)*f*edge
im[y0:y0+420, x0:x0+420] = o; cv2.imwrite('assets/nobracket.jpg', np.clip(im, 0, 255).astype(np.uint8), [1, 95])
