"""Vertical 1080x1920 Shorts/Reels (50-60 s) cut from the final film.
Layout: blurred, zoomed film as background; the 16:9 film (with its top subtitles) centred; big hook title on top;
'Poori kahani channel par' strip at the bottom. usage: python3 tools/shorts.py   (reads final/release/shorts.json)"""
import json, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
MP = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); FF = f'{MP}/../../studio/bin/ffmpeg'
FO = f'{MP}/../../bharat_itihaas/assets/fonts'; REL = f'{MP}/final/release'
def overlay_png(path, title, sub):
    im = Image.new('RGBA', (1080, 1920), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    f = ImageFont.truetype(f'{FO}/Mukta-ExtraBold.ttf', 92); y = 250
    words, lines, cur = title.split(), [], ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if d.textlength(t, font=f) > 980: lines.append(cur); cur = w
        else: cur = t
    lines.append(cur)
    for i, l in enumerate(lines):
        tw = d.textlength(l, font=f); d.text(((1080 - tw) / 2, y + i * 112), l, font=f, fill=(255, 214, 110) if i == 0 else (255, 255, 255),
                                             stroke_width=7, stroke_fill=(0, 0, 0))
    fs = ImageFont.truetype(f'{FO}/Mukta-ExtraBold.ttf', 50); tw = d.textlength(sub, font=fs)
    d.rounded_rectangle([(1080 - tw) / 2 - 30, 1500, (1080 + tw) / 2 + 30, 1590], 20, fill=(180, 30, 25, 235))
    d.text(((1080 - tw) / 2, 1510), sub, font=fs, fill=(255, 255, 255))
    fc = ImageFont.truetype(f'{FO}/Cinzel.ttf', 44); c = 'TY CHRONICLES'; tw = d.textlength(c, font=fc)
    d.text(((1080 - tw) / 2, 1650), c, font=fc, fill=(236, 190, 105), stroke_width=3, stroke_fill=(0, 0, 0))
    im.save(path)
def make(i, src, segs, title, sub='Poori kahani channel par', aud=None):
    """segs = [(start, dur), ...] in film seconds: first a 3-5 s voice teaser from the climax, then the story (voice from frame 1)."""
    png = f'{REL}/.short{i}.png'; overlay_png(png, title, sub); out = f'{REL}/Short_{i:02d}.mp4'
    dur = sum(d for _, d in segs); n = len(segs); args = []
    for st, d in segs: args += ['-ss', f'{st:.2f}', '-t', f'{d:.2f}', '-i', src]
    A = n if aud else 0                                   # separate audio source (music-free voice track)
    if aud:
        for st, d in segs: args += ['-ss', f'{st:.2f}', '-t', f'{d:.2f}', '-i', aud]
    args += ['-loop', '1', '-i', png]
    cat = ''.join(f'[{k}:v][{A + k}:a]' for k in range(n)) + f'concat=n={n}:v=1:a=1[cv][ca];'
    fc = (cat + '[cv]split[a][b];[a]scale=-2:1920,crop=1080:1920,boxblur=30:2,eq=brightness=-0.18[bg];'
          f'[b]scale=1080:-2[fg];[bg][fg]overlay=0:(H-h)/2+40[v0];[v0][{n + A}:v]overlay=0:0,'
          f'fade=t=out:st={dur - 0.8}:d=0.8[v];'
          f'[ca]afade=t=in:d=0.05,afade=t=out:st={dur - 1.0}:d=1.0[au]')
    subprocess.run([FF, '-y', '-loglevel', 'error'] + args + ['-filter_complex', fc, '-map', '[v]', '-map', '[au]', '-t', f'{dur:.2f}',
                    '-c:v', 'libx264', '-crf', '20', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', '-r', '30', out], check=True)
    os.remove(png); print('short', out, round(dur, 1), flush=True)
if __name__ == '__main__':
    spec = json.load(open(f'{REL}/shorts.json'))
    for i, s in enumerate(spec, 1): make(i, f"{MP}/final/{s['src']}", s['segs'], s['title'])
