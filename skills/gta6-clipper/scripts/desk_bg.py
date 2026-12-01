# Build the static layers for a "real desk" layout from a photo.
# usage: desk_bg.py photo crop_x crop_y crop_w  TLx TLy TRx TRy BRx BRy BLx BLy  sign_x sign_y sign_w  outdir [cover_x0 cover_y0 cover_x1 cover_y1]
import sys, json, os, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops
a=sys.argv[1:]
photo=Image.open(a[0]).convert("RGB"); cx,cy,cw=map(int,a[1:4]); q=list(map(float,a[4:12])); sx,sy,sw=map(int,a[12:15]); od=a[15]
os.makedirs(od,exist_ok=True)
W,H=2160,3840; ch=int(cw*H/W); s=W/cw
if len(a)>16:   # darken a region of the photo (e.g. an existing wall sign the neon replaces)
    x0,y0,x1,y1=map(int,a[16:20]); reg=photo.crop((x0,y0,x1,y1))
    m=Image.new("L",reg.size,0); ImageDraw.Draw(m).rounded_rectangle((0,0,reg.width,reg.height),radius=30,fill=255)
    m=m.filter(ImageFilter.GaussianBlur(25))
    dark=Image.blend(reg, reg.filter(ImageFilter.GaussianBlur(40)), 1.0).point(lambda v:int(v*0.35))
    reg=Image.composite(dark,reg,m); photo.paste(reg,(x0,y0))
bg=photo.crop((cx,cy,cx+cw,cy+ch)).resize((W,H),Image.LANCZOS)
Q=[((q[2*i]-cx)*s,(q[2*i+1]-cy)*s) for i in range(4)]
mask=Image.new("L",(W,H),0); ImageDraw.Draw(mask).polygon(Q,fill=255); mask=mask.filter(ImageFilter.GaussianBlur(1.2))
gm=mask.resize((W//16,H//16)).filter(ImageFilter.GaussianBlur(10)).resize((W,H),Image.BICUBIC)
gm=ImageChops.subtract(gm,mask).point(lambda v:int(v*0.55))
# neon
fs=int(sw*s/5.2); f=ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf",fs)
lay=Image.new("L",(W,H),0); d=ImageDraw.Draw(lay); txt="AVYUKTX"
tw=d.textlength(txt,font=f); X=(sx-cx)*s; Y=(sy-cy)*s
d.text((X+(sw*s-tw)/2,Y),txt,font=f,fill=0,stroke_width=max(3,fs//22),stroke_fill=255)
col=(255,40,200)
def tint(m,k,c_): return Image.merge("RGB",[m.point(lambda v,c=c:int(min(255,v*k*c/255))) for c in c_])
neon=Image.new("RGB",(W,H),0)
neon=ImageChops.add(neon,tint(lay.filter(ImageFilter.GaussianBlur(fs//3)),1.6,col))
neon=ImageChops.add(neon,tint(lay.filter(ImageFilter.GaussianBlur(fs//10)),2.2,col))
neon=ImageChops.add(neon,tint(lay.filter(ImageFilter.GaussianBlur(1)),1.0,(255,200,245)))
ImageChops.add(bg,neon).save(f"{od}/bg.png")
mask.save(f"{od}/quad.png"); Image.merge("RGB",[gm]*3).save(f"{od}/spill.png")
json.dump({"quad":Q},open(f"{od}/desk.json","w"))
print("ok",od,[tuple(map(int,p)) for p in Q])
