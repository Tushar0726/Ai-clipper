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
kimg=Image.fromarray((km*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(31)).filter(ImageFilter.GaussianBlur(6))
km_full=np.asarray(kimg).astype(np.float32)/255
a[y0:y1]*= (1-0.85*km[y0:y1])[...,None]
im=Image.fromarray(np.clip(a,0,255).astype(np.uint8))
kmask=Image.fromarray((np.clip(0.55*km_full+0.8*km,0,1)*255).astype(np.uint8))
# ---- crop 9:16 and scale to 4K
cw=W0; cx=0; ch=H0; cy=0
OW,OH=2160,3840; s=OW/cw
bg=im.crop((cx,cy,cx+cw,cy+ch)).resize((OW,int(ch*s)),Image.LANCZOS)
canvas=Image.new('RGB',(OW,OH),(0,0,0)); oy=(OH-bg.height)//2 + 140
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
# ---- neon sign: AVYUKTX / GAMING CLIPS on the dark wall above the monitor
ys0=np.where(inside.any(1))[0].min()
def neon(text,size,y,col,stroke):
    global canvas
    f=ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-SemiBold.otf',size)
    lay=Image.new('L',(OW,OH),0); dl=ImageDraw.Draw(lay)
    tw=dl.textlength(text,font=f); dl.text(((OW-tw)/2,y),text,font=f,fill=0,stroke_width=stroke,stroke_fill=255)
    def tint(m,k,c_): return Image.merge('RGB',[m.point(lambda q,c=c:int(min(255,q*k*c/255))) for c in c_])
    for blur,k,c_ in [(size//3,1.1,col),(size//11,1.8,col),(1,1.0,tuple(min(255,c+150) for c in col))]:
        canvas=ImageChops.add(canvas,tint(lay.filter(ImageFilter.GaussianBlur(blur)),k,c_))
fB=ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Black.otf',96)
dB=ImageDraw.Draw(canvas); t='AVYUKTX CLIPS'
tw=dB.textlength(t,font=fB)+12*(len(t)-1); x=(OW-tw)/2; yb=ys0-560
glowL=Image.new('L',(OW,OH),0); gd=ImageDraw.Draw(glowL)
xx_=x
for ch_ in t:
    gd.text((xx_,yb),ch_,font=fB,fill=255); xx_+=gd.textlength(ch_,font=fB)+12
canvas=ImageChops.add(canvas,Image.merge('RGB',[glowL.filter(ImageFilter.GaussianBlur(28)).point(lambda q,c=c:int(q*c/255*0.8)) for c in (255,60,200)]))
dB=ImageDraw.Draw(canvas); xx_=x
for ch_ in t:
    dB.text((xx_,yb),ch_,font=fB,fill=(255,255,255),stroke_width=3,stroke_fill=(20,0,30)); xx_+=dB.textlength(ch_,font=fB)+12
# gentle vignette: the room falls off into darkness toward the edges
vy=np.linspace(-1,1,OH)[:,None]; vx=np.linspace(-1,1,OW)[None,:]
vig=np.clip(1-0.55*(vx**2)**1.2-0.25*(vy**2)**2,0.25,1)
canvas=Image.fromarray((np.asarray(canvas).astype(np.float32)*vig[...,None]).astype(np.uint8))
canvas.save(f'{od}/bg.png')
# ---- RGB lights layer (black = no light), hue-animated in the renderer
ys_=np.where(inside.any(1))[0]; stop,sbot=int(ys_.min()),int(ys_.max())
xx=np.arange(OW)
rain=np.array([colorsys.hsv_to_rgb((x/OW*0.85)%1.0,1,1) for x in xx],np.float32)   # full rainbow across
def band(y_c, h, k):
    yy=np.arange(OH)[:,None]; w=np.exp(-((yy-y_c)/h)**2)
    return (w[...,None]*rain[None,:,:]*255*k)
L=np.zeros((OH,OW,3),np.float32)
# keyboard key lights
km_np=np.asarray(km_o).astype(np.float32)[...,None]/255
_kx=np.where(np.asarray(km_o)>40)[1]; _k0,_k1=_kx.min(),_kx.max()
kbr=np.array([colorsys.hsv_to_rgb((0.33-0.70*np.clip((x-_k0)/(_k1-_k0),0,1))%1.0,1,1) for x in xx],np.float32)   # green -> yellow -> red -> magenta -> blue (like the reference)
kb=np.clip(km_np*kbr[None,:,:]*255*2.4,0,255)
L+=kb+np.asarray(Image.fromarray(np.clip(kb,0,255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(60))).astype(np.float32)*1.8
# RGB gaming mouse right of the keyboard (dark shell, glowing rim + logo, in perspective)
kys=np.where(np.asarray(km_o)>40)
mx=int(min(OW-170, kys[1].max()+230)); my=int(np.median(kys[0]))+30
mw,mh=165,185
shell=Image.new('L',(OW,OH),0); ImageDraw.Draw(shell).ellipse((mx-mw/2,my-mh/2,mx+mw/2,my+mh/2),fill=255)
shell=shell.filter(ImageFilter.GaussianBlur(3))
cv=np.asarray(canvas).astype(np.float32); sm=np.asarray(shell).astype(np.float32)[...,None]/255
cv=cv*(1-sm)+np.array([14,14,18],np.float32)*sm
hl=Image.new('L',(OW,OH),0); ImageDraw.Draw(hl).ellipse((mx-mw*0.32,my-mh*0.42,mx+mw*0.05,my-mh*0.05),fill=255)
cv+=np.asarray(hl.filter(ImageFilter.GaussianBlur(25))).astype(np.float32)[...,None]/255*np.array([40,40,50],np.float32)
canvas=Image.fromarray(np.clip(cv,0,255).astype(np.uint8))
rimL=Image.new('L',(OW,OH),0); rd=ImageDraw.Draw(rimL)
rd.ellipse((mx-mw/2,my-mh/2,mx+mw/2,my+mh/2),outline=255,width=7)
rd.line((mx,my-mh/2+10,mx,my-mh*0.12),fill=255,width=6)          # scroll / split line
rd.ellipse((mx-18,my+mh*0.12,mx+18,my+mh*0.12+36),outline=255,width=6)  # logo
mcol=np.array(colorsys.hsv_to_rgb(0.72,1,1),np.float32)*255
rim=np.asarray(rimL).astype(np.float32)[...,None]/255
L+=rim*mcol*1.3+np.asarray(rimL.filter(ImageFilter.GaussianBlur(35))).astype(np.float32)[...,None]/255*mcol*2.2
L[stop+40:sbot-10]*=np.asarray(mask.point(lambda q:255-q)).astype(np.float32)[stop+40:sbot-10,:,None]/255   # never over the screen
Image.fromarray(np.clip(L,0,255).astype(np.uint8)).save(f'{od}/rgb.png')
# screen box in output coords (for info)
ys=np.where(inside.any(1))[0]; print('screen y',ys.min(),ys.max(),'photo top in out', oy)
json.dump({"remap":True,"rgb":True},open(f'{od}/desk.json','w'))
