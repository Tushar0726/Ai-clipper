#!/bin/bash
# After full_film.sh: re-render Ch1 with clean transitions + real photos, then rebuild the full film.
cd "$(dirname "$0")/.."
FF=../../studio/bin/ffmpeg
until grep -q "FILM DONE" final/full_film.log 2>/dev/null; do sleep 60; done
echo "CH1 RERENDER START"
python3 final/ch1.py 3 > final/render1b.log 2>&1 || echo "CH1 FAILED"
$FF -y -loglevel error -f concat -safe 0 -i final/film.txt -c copy final/Maharana_Pratap_FULL.mp4
$FF -y -loglevel error -i final/Maharana_Pratap_FULL.mp4 -vf scale=1280:720 -c:v libx264 -crf 26 -preset faster -c:a aac -b:a 128k final/Maharana_Pratap_FULL_720p.mp4
echo "FINAL READY"
