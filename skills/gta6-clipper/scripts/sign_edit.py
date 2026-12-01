import cv2, numpy as np, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
im=cv2.cvtColor(np.array(Image.open('/root/desk/assets/sign_ref.webp').convert('RGB')),cv2.COLOR_RGB2BGR)
H,W=im.shape[:2]
hsv=cv2.cvtColor(im,cv2.COLOR_BGR2HSV)
# --- 1) remove ALEX'S (black letters on the blue-lit wall band)
poly=np.array([(300,300),(330,215),(380,160),(470,128),(560,118),(660,122),(760,140),(850,180),(905,235),(935,300),(940,350),(880,345),(820,300),(740,272),(640,262),(540,265),(450,280),(380,320),(340,345)],np.int32)
reg=np.zeros((H,W),np.uint8); cv2.fillPoly(reg,[poly],255)
dark=(hsv[...,2]<95).astype(np.uint8)*255
m=cv2.bitwise_and(reg,dark); m=cv2.dilate(m,np.ones((7,7),np.uint8))
im=cv2.inpaint(im,m,21,cv2.INPAINT_TELEA)
im=cv2.inpaint(im,cv2.erode(m,np.ones((3,3),np.uint8)),9,cv2.INPAINT_NS)
# soften the inpainted area so it reads as smooth backlight on the wall
bl=cv2.GaussianBlur(im,(0,0),9); mm=cv2.GaussianBlur(m,(0,0),6).astype(np.float32)[...,None]/255
im=(im*(1-mm)+bl*mm).astype(np.uint8)
# --- 2) remove GAME ROOM (blue cut-out letters on the black banner)
cv2.rectangle(im,(392,815),(912,918),(14,10,9),-1)
pil=Image.fromarray(cv2.cvtColor(im,cv2.COLOR_BGR2RGB))
# --- 3) arched AVYUKTX in a heavy serif, black cut metal like the original
f=ImageFont.truetype('/root/desk/fonts/Rye-Regular.ttf',132)
lay=Image.new('L',(W,H),0); d=ImageDraw.Draw(lay)
txt='AVYUKTX'; cx,cy=622,614; rad=414
ws=[d.textlength(ch,font=f)+6 for ch in txt]; sp=2; tot=sum(ws)+sp*(len(txt)-1)
ang=-tot/rad/2
for ch,w in zip(txt,ws):
    a=ang+(w/2)/rad
    t=Image.new('L',(300,300),0); ImageDraw.Draw(t).text((150-w/2,55),ch,font=f,fill=255,stroke_width=5,stroke_fill=255)
    t=t.rotate(-math.degrees(a),resample=Image.BICUBIC)
    x=cx+rad*math.sin(a)-150; y=cy-rad*math.cos(a)-150
    lay.paste(255,(int(x),int(y)),t); ang+=(w+sp)/rad
metal=Image.new('RGB',(W,H),(10,10,14))
edge=lay.filter(ImageFilter.FIND_EDGES).filter(ImageFilter.GaussianBlur(1))
metal=Image.composite(Image.new('RGB',(W,H),(40,45,60)),metal,edge.point(lambda q:int(q*0.6)))
shadow=lay.filter(ImageFilter.GaussianBlur(6)).point(lambda q:int(q*0.5))
pil=Image.composite(Image.new('RGB',(W,H),(0,0,20)),pil,shadow)
pil=Image.composite(metal,pil,lay)
# --- 4) CLIPS: lit cut-out letters in the banner
fb=ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Black.otf',112)
cl=Image.new('L',(W,H),0); dc=ImageDraw.Draw(cl); t='CLIPS'; sp=26
tw=sum(dc.textlength(ch,font=fb) for ch in t)+sp*(len(t)-1); x=652-tw/2
for ch in t: dc.text((x,800),ch,font=fb,fill=255); x+=dc.textlength(ch,font=fb)+sp
glow=cl.filter(ImageFilter.GaussianBlur(10))
pil=Image.composite(Image.new('RGB',(W,H),(20,90,255)),pil,glow.point(lambda q:int(q*0.8)))
grad=Image.new('RGB',(W,H),(95,185,255))
pil=Image.composite(grad,pil,cl)
pil.save('/root/desk/assets/sign_avyuktx.png')
pil.resize((600,600)).save('/root/work/sign_new.jpg')
