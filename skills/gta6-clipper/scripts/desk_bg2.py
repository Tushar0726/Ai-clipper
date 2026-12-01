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
a[y0:y1]*= (1-0.9*km[y0:y1])[...,None]
im=Image.fromarray(np.clip(a,0,255).astype(np.uint8))
kmask=Image.fromarray((km*255).astype(np.uint8))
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
v=(py-top)/(bot-top)
u=(px+150)/(W0+300)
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
# ---- real-screen look: curved-panel falloff (shade, multiplied) + glass sheen and keyboard reflection (glare, added)
uu=np.clip(u,0,1); vv=np.clip(v,0,1)
shade=(0.70+0.30*(1-np.abs(uu-0.5)*2)**0.55)*(0.93+0.07*(1-vv))           # edges of the curve darker, top a bit brighter
shade=np.where(inside,shade,1.0)
Image.fromarray(np.clip(shade*255,0,255).astype(np.uint8)).save(f'{od}/shade.png')
glare=np.zeros((OH,OW,3),np.float32)
diag=np.exp(-(((X*0.55+Y)-(OH*0.10+OW*0.42))/260.0)**2)*16                  # soft diagonal sheen on the glass
glare+=np.where(inside,diag,0)[...,None]
_kb=np.asarray(Image.open('/root/desk/assets/kb_ref.jpg').convert('RGB').resize((OW,260)).filter(ImageFilter.GaussianBlur(30))).astype(np.float32)
ys_=np.where(inside.any(1))[0]; sb=int(ys_.max())
for i in range(260):                                                        # keyboard glow reflected at the bottom of the panel
    yrow=sb-i
    if yrow<0: break
    glare[yrow]+=_kb[i]*0.10*(1-i/260)*inside[yrow][:,None]
Image.fromarray(np.clip(glare,0,255).astype(np.uint8)).save(f'{od}/glare.png')
# ---- neon sign: AVYUKTX / GAMING CLIPS on the dark wall above the monitor
ys0=np.where(inside.any(1))[0].min()
# ---- real RGB keyboard (user's reference), screen-blended onto the dark desk where the old keyboard was
kbi=Image.open('/root/desk/assets/kb_ref.jpg').convert('RGB')
kw0,kh0=kbi.size
km_=Image.new('L',(kw0,kh0),0); ImageDraw.Draw(km_).polygon([(0,175),(300,150),(560,140),(1320,170),(1320,500),(0,470)],fill=255)
km_=km_.filter(ImageFilter.GaussianBlur(25))
kbi=Image.composite(kbi,Image.new('RGB',(kw0,kh0),0),km_)
KW=int(OW*1.06); KH=int(kh0*KW/kw0)
kbi=kbi.resize((KW,KH),Image.LANCZOS)
ky=2560
# hide the photo's own keyboard under a dark desk patch
cvn=np.asarray(canvas).astype(np.float32)
yy_=np.arange(OH)[:,None]
fade=np.clip((yy_-(ky+60))/120,0,1)*np.clip((ky+KH+150-yy_)/120,0,1)
cvn*=(1-0.85*fade)[...,None]
canvas=Image.fromarray(cvn.astype(np.uint8))
layer=Image.new('RGB',(OW,OH),0); layer.paste(kbi,((OW-KW)//2,ky))
glw=layer.filter(ImageFilter.GaussianBlur(60)).point(lambda q:int(q*0.5))
kb_bot=ky+int(470*KH/kh0)            # front edge of the keyboard on the desk
# contact shadow right under the front lip
cvn=np.asarray(canvas).astype(np.float32)
sh=np.exp(-((yy_-(kb_bot+8))/22.0)**2)
cvn*=(1-0.6*sh)[...,None]
canvas=Image.fromarray(cvn.astype(np.uint8))
canvas=ImageChops.screen(canvas,layer)
# light from the keys spreading over the desk surface (flat, wide ellipse - not a round blur)
spread=layer.crop((0,ky,OW,kb_bot)).resize((OW,max(8,(kb_bot-ky)//3)),Image.BILINEAR).filter(ImageFilter.GaussianBlur(55))
desk=Image.new('RGB',(OW,OH),0); desk.paste(spread,(0,kb_bot-10))
desk=desk.filter(ImageFilter.GaussianBlur(30)).point(lambda q:int(q*0.55))
canvas=ImageChops.add(canvas,desk)
# glossy desk: faint, blurred mirror of the keyboard's front face
face=layer.crop((0,kb_bot-int(KH*0.35),OW,kb_bot)).transpose(Image.FLIP_TOP_BOTTOM)
face=face.resize((OW,int(face.height*0.6))).filter(ImageFilter.GaussianBlur(9))
fnp=np.asarray(face).astype(np.float32)*np.linspace(0.28,0,face.height)[:,None,None]
rf=Image.new('RGB',(OW,OH),0); rf.paste(Image.fromarray(fnp.astype(np.uint8)),(0,kb_bot+12))
canvas=ImageChops.add(canvas,rf)
# halo around the board (keys light the air / camera bloom)
canvas=ImageChops.add(canvas,glw.point(lambda q:int(q*0.6)))
# top rows a touch softer (phone depth of field)
top=canvas.crop((0,ky,OW,ky+int(KH*0.3))).filter(ImageFilter.GaussianBlur(1.6)); canvas.paste(top,(0,ky))
def neon(text,size,y,col,stroke):
    global canvas
    f=ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-SemiBold.otf',size)
    lay=Image.new('L',(OW,OH),0); dl=ImageDraw.Draw(lay)
    tw=dl.textlength(text,font=f); dl.text(((OW-tw)/2,y),text,font=f,fill=0,stroke_width=stroke,stroke_fill=255)
    def tint(m,k,c_): return Image.merge('RGB',[m.point(lambda q,c=c:int(min(255,q*k*c/255))) for c in c_])
    for blur,k,c_ in [(size//3,1.1,col),(size//11,1.8,col),(1,1.0,tuple(min(255,c+150) for c in col))]:
        canvas=ImageChops.add(canvas,tint(lay.filter(ImageFilter.GaussianBlur(blur)),k,c_))
# ---- user's backlit AVYUKTX CLIPS sign (edited photo), feathered into the dark wall, top-left
sp_=Image.open('/root/desk/assets/sign_avyuktx.png').convert('RGB').crop((82,30,1162,1110))   # 1080 sq around the sign
SD=620; sp_=sp_.resize((SD,SD),Image.LANCZOS); from PIL import ImageEnhance; sp_=ImageEnhance.Brightness(sp_).enhance(1.15)
yy2,xx2=np.mgrid[0:SD,0:SD]; rr=np.hypot(xx2-SD/2,yy2-SD/2)/(SD/2)
fm=np.clip((1.0-rr)/0.22,0,1)**1.2
sx_,sy_=40,115
cvn=np.asarray(canvas).astype(np.float32)
reg_=cvn[sy_:sy_+SD,sx_:sx_+SD]
cvn[sy_:sy_+SD,sx_:sx_+SD]=reg_*(1-fm[...,None])+np.asarray(sp_).astype(np.float32)*fm[...,None]
canvas=Image.fromarray(np.clip(cvn,0,255).astype(np.uint8))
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
L[stop+40:sbot-10]*=np.asarray(mask.point(lambda q:255-q)).astype(np.float32)[stop+40:sbot-10,:,None]/255   # never over the screen
Image.fromarray(np.clip(L,0,255).astype(np.uint8)).save(f'{od}/rgb.png')
# screen box in output coords (for info)
ys=np.where(inside.any(1))[0]; print('screen y',ys.min(),ys.max(),'photo top in out', oy)
json.dump({"remap":True,"rgb":True},open(f'{od}/desk.json','w'))
