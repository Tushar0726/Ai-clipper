#!/bin/bash
# v3 fixes (resumable): head-safe framing, bottom subtitles, top-left name tags, accurate voice timing, smooth music,
# film starts on the narration, Shorts open with a voice teaser.
cd "$(dirname "$0")/.."
FF=../../studio/bin/ffmpeg
while pgrep -f "retx.py|WhisperModel" >/dev/null; do sleep 20; done
for c in 2 3 4 5 6 7 8; do
  if [ ! -f final/v3_ch$c.ok ]; then
    python3 final/chapters.py $c 3 > final/v3_ch$c.log 2>&1; grep -E "^chapter|^done|Error" final/v3_ch$c.log
    grep -q "^done" final/v3_ch$c.log && touch final/v3_ch$c.ok || { echo "CH$c FAILED"; tail -5 final/v3_ch$c.log; exit 1; }
  fi
  echo "CH$c OK"
done
if [ ! -f final/v3_ch1.ok ]; then
  python3 final/ch1.py 3 > final/render1b.log 2>&1 && touch final/v3_ch1.ok || { echo "CH1 FAILED"; exit 1; }
fi
echo "CH1 OK"
# film opens straight on the narration (silent 9 s montage removed)
$FF -y -loglevel error -ss 8.6 -i final/Ch1_Hook_Mewar_PannaDai.mp4 -af afade=t=in:d=0.25 -c:v libx264 -crf 19 -preset medium -pix_fmt yuv420p \
    -c:a aac -b:a 192k -ar 48000 -ac 1 final/Ch1_trim.mp4 || { echo "TRIM FAILED"; exit 1; }
: > final/film.txt; echo "file 'Ch1_trim.mp4'" >> final/film.txt
for c in 2 3 4 5 6 7 8; do echo "file 'Ch$c.mp4'" >> final/film.txt; done
$FF -y -loglevel error -f concat -safe 0 -i final/film.txt -c copy final/Maharana_Pratap_FULL.mp4 && echo "FULL FILM DONE"
mkdir -p final/release
$FF -y -loglevel error -i final/Maharana_Pratap_FULL.mp4 -vf scale=1280:720 -c:v libx264 -crf 24 -preset faster -c:a aac -b:a 128k final/release/Maharana_Pratap_FULL_720p.mp4
rm -f final/release/Short_*.mp4
python3 tools/release.py 2>&1 | grep -E "short|RELEASE|Error|Traceback"
echo "ALL DONE"
