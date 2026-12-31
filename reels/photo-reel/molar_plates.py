"""Finishes the Blender molar renders into plates: navy backdrop, colour grade, dentine on the cut roots. molar_plates.py <render dir>"""
import cv2, numpy as np, sys, os
R = sys.argv[1]; W, H = 2304, 4096
def back():
    y, x = np.mgrid[0:H, 0:W].astype(np.float32); d = np.hypot((x/W-.5)*.9, y/H-.3); g = np.clip(1-d/.8, 0, 1)[..., None]
    return (np.array([20, 10, 6])*(1-g)+np.array([54, 32, 20])*g+np.random.default_rng(1).normal(0, 1.1, (H, W, 1))).astype(np.float32)
for v in ('whole', 'cut', 'top', 'side'):
    p = f'{R}/{v}.png'
    if not os.path.exists(p): continue
    im = cv2.resize(cv2.imread(p, -1), (W, H), interpolation=cv2.INTER_LANCZOS4).astype(np.float32); im = np.clip(im, 0, 255); a = im[..., 3:]/255; c = im[..., :3]
    lo, hi = c.min(2), c.max(2); sat = (hi-lo)/(hi+1); tooth = np.clip((lo-70)/50, 0, 1)*np.clip((.42-sat)/.12, 0, 1)
    if v == 'cut':
        m = cv2.resize(cv2.imread(f'{R}/cutmap.png'), (W, H), interpolation=cv2.INTER_CUBIC)[..., 0].astype(np.float32); m = cv2.GaussianBlur(m, (0, 0), 3)/255; m = np.clip((m-.4)/.2, 0, 1); d = cv2.distanceTransform((m > .5).astype(np.uint8), cv2.DIST_L2, 5)
        x = cv2.GaussianBlur(np.random.default_rng(2).normal(0, 1, (H//8, W)).astype(np.float32), (0, 0), 2.); st = cv2.resize(x, (W, H)); st /= st.std()
        k = np.clip(d/60, 0, 1)[..., None]; col = np.array([120, 178, 222])*(1-k)+np.array([150, 208, 243])*k; col = col*(1+.018*st[..., None]); rim = np.clip(1-np.abs(d-7)/7, 0, 1)[..., None]; col = col*(1-.0*rim)+np.array([190, 226, 246])*.0; col = np.where(d[..., None] < 13, np.array([176, 218, 242.])*(.80+.2*np.clip(d/13, 0, 1)[..., None]), col)
        light = cv2.GaussianBlur(c.mean(2), (0, 0), 25)[..., None]; light = np.clip(light/np.median(light[m > .5]), .8, 1.12); mm = m[..., None]; edge = np.clip(cv2.GaussianBlur(m, (0, 0), 14)-m, 0, 1)[..., None]
        bone = (np.abs(mm) < .5)&(np.arange(H)[:, None, None] > H*.5); warm = np.clip((np.arange(H)[:, None]-H*.52)/(H*.02), 0, 1)[..., None]*np.clip((np.array(sat < .36, np.float32)), 0, 1)[..., None]
        c = c*(1-warm)+(c*np.array([.74, .88, 1.0]))*warm; c = c*(1-.75*edge*1.6); c = c*(1-mm)+col*light*mm
    t = (tooth*(1-(m if v == 'cut' else 0)))[..., None]; c = c*(1-t)+np.clip(c*np.array([1.02, 1.02, 1.09])*1.07, 0, 255)*t
    red = (np.clip((sat-.36)/.12, 0, 1)*(c[..., 2] > c[..., 0]*1.25)*(1-tooth)*((np.arange(H)[:, None] < H*.53) if v == 'cut' else 1))[..., None]; red = cv2.GaussianBlur(red.astype(np.float32), (0, 0), 5)[..., None]; c = c*(1-red)+np.clip(c*np.array([.97, .93, 1.10])*1.08, 0, 255)*red
    c = 255*np.clip(c/255, 0, 1)**.94; c = c*a+back()*(1-a); b = cv2.GaussianBlur(c, (0, 0), 2.2); c = c+.45*(c-b); cv2.imwrite(f'assets/molar-{v}.jpg', np.clip(c, 0, 255).astype(np.uint8), [1, 94]); print(v)
