#!/bin/bash
# Resumable: render missing chapters 2-8, re-render Ch1 (clean transitions + real photos), concat full film.
cd "$(dirname "$0")/.."
FF=../../studio/bin/ffmpeg
for c in 2 3 4 5 6 7 8; do
  [ -f final/Ch${c}.mp4 ] || [ -f final/Ch${c}_preview.mp4 ] || python3 final/chapters.py $c 3 2>&1 | grep -E "chapter|done|Error|Traceback"
done
if [ ! -f final/ch1_v2.ok ]; then
  echo "CH1 RERENDER START"; python3 final/ch1.py 3 > final/render1b.log 2>&1 && touch final/ch1_v2.ok || echo "CH1 FAILED"
fi
: > final/film.txt; echo "file 'Ch1_Hook_Mewar_PannaDai.mp4'" >> final/film.txt
for c in 2 3 4 5 6 7 8; do f=final/Ch${c}.mp4; [ -f $f ] || f=final/Ch${c}_preview.mp4; echo "file '$(basename $f)'" >> final/film.txt; done
$FF -y -loglevel error -f concat -safe 0 -i final/film.txt -c copy final/Maharana_Pratap_FULL.mp4
$FF -y -loglevel error -i final/Maharana_Pratap_FULL.mp4 -vf scale=1280:720 -c:v libx264 -crf 26 -preset faster -c:a aac -b:a 128k final/Maharana_Pratap_FULL_720p.mp4
echo "FINAL READY"
