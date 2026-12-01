# Front-view curved monitor layout from the straightened photo: bg + remap maps for the curved screen.
import json, numpy as np, colorsys, os, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops
od=sys.argv[1]; os.makedirs(od,exist_ok=True)
im=Image.open('/root/desk/straight.jpg').convert('RGB'); W0,H0=im.size
E=json.load(open('/root/desk/straight_edges.json'))
tx=np.array([p[0] for p in E['top']]); ty=np.array([p[1] for p in E['top']])
bx=np.array([p[0] for p in E['bot']]); by=np.array([p[1] for p in E['bot']])
ftop=np.polyfit(tx,ty,2); fbot=np.polyfit(bx,by,2)
# ---- keyboard: pull its blue key lights out into a mask (re-lit later as animated RGB)
a=np.asarray(im).astype(np.float32)
y0,y1=4250,5600
lum=a[y0:y1].max(axis=2)
km=np.zeros((H0,W0),np.float32); km[y0:y1]=np.clip((lum-14)/70,0,1)
a[y0:y1]*= (1-0.85*km[y0:y1])[...,None]
im=Image.fromarray(np.clip(a,0,255).astype(np.uint8))
kmask=Image.fromarray((km*255).astype(np.uint8))
# ---- crop 9:16 and scale to 4K
cw=3570; cx=(W0-cw)//2; ch=H0; cy=0
OW,OH=2160,3840; s=OW/cw
bg=im.crop((cx,cy,cx+cw,cy+ch)).resize((OW,int(ch*s)),Image.LANCZOS)
canvas=Image.new('RGB',(OW,OH),(0,0,0)); oy=(OH-bg.height)//2 + 120
canvas.paste(bg,(0,oy))
km_o=Image.new('L',(OW,OH),0); km_o.paste(kmask.crop((cx,cy,cx+cw,cy+ch)).resize((OW,int(ch*s)),Image.LANCZOS),(0,oy))
# ---- remap maps: output pixel -> gameplay pixel (1920x1080)
X=np.arange(OW)[None,:].repeat(OH,0).astype(np.float64); Y=np.arange(OH)[:,None].repeat(OW,1).astype(np.float64)
px=X/s+cx; py=(Y-oy)/s+cy
top=np.polyval(ftop,px); bot=np.polyval(fbot,px)
u=(px+150)/(W0+300); v=(py-top)/(bot-top)
inside=(v>=0)&(v<=1)
xm=np.clip(u*3839,0,3839); ym=np.clip(v*2159,0,2159)   # maps address a 2x (3840x2160) upscaled stream
def pgm(arr,path):
    arr=arr.astype('>u2'); h,w=arr.shape
    with open(path,'wb') as f: f.write(f"P5\n{w} {h}\n65535\n".encode()); f.write(arr.tobytes())
pgm(np.where(inside,xm,0),f'{od}/xmap.pgm'); pgm(np.where(inside,ym,0),f'{od}/ymap.pgm')
mask=Image.fromarray((inside*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.5)); mask.save(f'{od}/quad.png')
gm=mask.resize((OW//16,OH//16)).filter(ImageFilter.GaussianBlur(12)).resize((OW,OH),Image.BICUBIC)
gm=ImageChops.subtract(gm,mask).point(lambda q:int(q*0.7))
Image.merge('RGB',[gm]*3).save(f'{od}/spill.png')
# ---- AVYUKTX neon at the very top (black wall above the monitor)
d=ImageDraw.Draw(canvas)
fs=150; f=ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-SemiBold.otf',fs)
lay=Image.new('L',(OW,OH),0); dl=ImageDraw.Draw(lay); t='AVYUKTX'
tw=dl.textlength(t,font=f); dl.text(((OW-tw)/2,150),t,font=f,fill=0,stroke_width=7,stroke_fill=255)
col=(255,40,200)
def tint(m,k,c_): return Image.merge('RGB',[m.point(lambda q,c=c:int(min(255,q*k*c/255))) for c in c_])
for blur,k,c_ in [(50,1.5,col),(14,2.2,col),(1,1.0,(255,205,245))]:
    canvas=ImageChops.add(canvas,tint(lay.filter(ImageFilter.GaussianBlur(blur)),k,c_))
canvas.save(f'{od}/bg.png')
# ---- RGB lights layer (black = no light), hue-animated in the renderer
ys_=np.where(inside.any(1))[0]; stop,sbot=int(ys_.min()),int(ys_.max())
xx=np.arange(OW)
rain=np.array([colorsys.hsv_to_rgb((x/OW*0.85)%1.0,1,1) for x in xx],np.float32)   # full rainbow across
def band(y_c, h, k):
    yy=np.arange(OH)[:,None]; w=np.exp(-((yy-y_c)/h)**2)
    return (w[...,None]*rain[None,:,:]*255*k)
L=np.zeros((OH,OW,3),np.float32)
# bias light on the wall right above the monitor (behind it), strongest at the edge
yy=np.arange(OH)[:,None]
w=np.where(yy<stop-115, np.exp(-np.clip(stop-115-yy,0,None)/190.0),0)
L+=w[...,None]*rain[None,:,:]*255*0.75
# ceiling LED strip: a row of small bright dots with bloom
dots=Image.new('RGB',(OW,OH),0); dd=ImageDraw.Draw(dots)
for i,x in enumerate(range(-40,OW+40,46)):
    yc=70+0.00003*(x-OW/2)**2
    c=tuple(int(v*255) for v in colorsys.hsv_to_rgb((x/OW*0.85)%1.0,0.85,1))
    dd.ellipse((x-9,yc-9,x+9,yc+9),fill=c)
dots_np=np.asarray(dots).astype(np.float32)
bloom=np.asarray(dots.filter(ImageFilter.GaussianBlur(40))).astype(np.float32)*6+np.asarray(dots.filter(ImageFilter.GaussianBlur(10))).astype(np.float32)*2
L+=dots_np+bloom
# light under the monitor onto the desk + desk front LED line
L+=band(sbot+70,80,0.2)
L+=band(OH-330,10,1.0)+band(OH-330,70,0.45)
# keyboard key lights
km_np=np.asarray(km_o).astype(np.float32)[...,None]/255
kb=np.clip(km_np*rain[None,:,:]*255*1.9,0,255)
L+=kb+np.asarray(Image.fromarray(np.clip(kb,0,255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(45))).astype(np.float32)*1.2
L[stop+40:sbot-10]*=np.asarray(mask.point(lambda q:255-q)).astype(np.float32)[stop+40:sbot-10,:,None]/255   # never over the screen
Image.fromarray(np.clip(L,0,255).astype(np.uint8)).save(f'{od}/rgb.png')
# screen box in output coords (for info)
ys=np.where(inside.any(1))[0]; print('screen y',ys.min(),ys.max(),'photo top in out', oy)
json.dump({"remap":True,"rgb":True},open(f'{od}/desk.json','w'))
