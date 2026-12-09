#!/bin/bash
# Full film pipeline: wait for images -> depth maps -> chapters 2-8 -> concat with Chapter 1 -> 1080p + 720p.
cd "$(dirname "$0")/.."
FF=../../studio/bin/ffmpeg
while pgrep -f "final/ch1.py" >/dev/null || ! grep -q SAMPLE_DONE final/render1.log 2>/dev/null; do sleep 20; done
sleep 60; pgrep -f "gen_xl.py" >/dev/null || python3 tools/gen_xl.py all > xl_all.log 2>&1
while pgrep -f "gen_xl.py" >/dev/null; do sleep 20; done
echo "IMAGES DONE $(ls assets/xl/x*_?.png | wc -l)"
python3 - <<'PY'
import re, sys; sys.path.insert(0, 'sample15'); import anim20
keys = sorted(set(re.findall(r"P\('(x\w+)'", open('final/chapters.py').read())))
for k in keys: anim20.depth(f'assets/xl/{k}.png')
print('depth', len(keys), flush=True)
PY
for c in 2 3 4 5 6 7 8; do
  [ -f final/Ch${c}.mp4 ] || [ -f final/Ch${c}_preview.mp4 ] || python3 final/chapters.py $c 3 2>&1 | grep -E "chapter|done|Error|Traceback"
done
ls final/Ch1_Hook_Mewar_PannaDai.mp4 > /dev/null && : > final/film.txt
echo "file 'Ch1_Hook_Mewar_PannaDai.mp4'" >> final/film.txt
for c in 2 3 4 5 6 7 8; do f=final/Ch${c}.mp4; [ -f $f ] || f=final/Ch${c}_preview.mp4; echo "file '$(basename $f)'" >> final/film.txt; done
$FF -y -loglevel error -f concat -safe 0 -i final/film.txt -c copy final/Maharana_Pratap_FULL.mp4
$FF -y -loglevel error -i final/Maharana_Pratap_FULL.mp4 -vf scale=1280:720 -c:v libx264 -crf 26 -preset faster -c:a aac -b:a 128k final/Maharana_Pratap_FULL_720p.mp4
echo "FILM DONE"
