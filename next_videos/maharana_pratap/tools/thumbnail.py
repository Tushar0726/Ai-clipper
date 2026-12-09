"""YouTube thumbnail 1280x720: silhouetted cavalry (no clear face), huge Hinglish hook text."""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
MP = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); FO = f'{MP}/../../bharat_itihaas/assets/fonts'
im = Image.open(f'{MP}/assets/xl/x14_a.png').convert('RGB').resize((1280, 720), Image.LANCZOS)
im = ImageEnhance.Contrast(im).enhance(1.25); im = ImageEnhance.Color(im).enhance(1.2)
sh = Image.new('L', (1280, 720), 0); d = ImageDraw.Draw(sh)
for x in range(1280): d.line([(x, 0), (x, 720)], fill=int(max(0, 215 - x * 0.33)))   # dark left side for text
im = Image.composite(Image.new('RGB', im.size, (0, 0, 0)), im, sh.filter(ImageFilter.GaussianBlur(30)))
d = ImageDraw.Draw(im)
def txt(xy, s, font, size, fill, stroke=8):
    f = ImageFont.truetype(f'{FO}/{font}', size); d.text(xy, s, font=f, fill=fill, stroke_width=stroke, stroke_fill=(0, 0, 0))
txt((48, 40), 'MAHARANA PRATAP', 'Cinzel.ttf', 62, (255, 214, 110), 5)
txt((40, 140), '25 SAAL', 'Mukta-ExtraBold.ttf', 190, (255, 196, 60), 10)
txt((44, 360), 'NAHI JHUKA', 'Mukta-ExtraBold.ttf', 150, (255, 255, 255), 10)
d.rectangle([48, 565, 560, 575], fill=(200, 40, 30))
txt((48, 590), 'Jise Akbar bhi jhuka na saka', 'Mukta-ExtraBold.ttf', 56, (255, 255, 255), 5)
im.save(f'{MP}/final/release/thumbnail.jpg', quality=92); print('ok')
