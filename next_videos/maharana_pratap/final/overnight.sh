#!/bin/bash
# Overnight, resumable: voice transcripts -> per-part voice -> chapters 2-8 with voice -> Ch1 v2 -> full film -> release pack.
cd "$(dirname "$0")/.."
FF=../../studio/bin/ffmpeg; PY=../../studio/vendor/lemo-opuscar/.venv/bin/python
while pgrep -f "WhisperModel" >/dev/null; do sleep 30; done
for i in 1 2 3 4 5 6 7; do
  [ -f audio/up${i}_words.json ] || $PY -c "
from faster_whisper import WhisperModel; import json
m = WhisperModel('small', device='cpu', compute_type='int8', cpu_threads=4)
segs,_ = m.transcribe('audio/up${i}.mp3', language='hi', vad_filter=True)
json.dump([dict(s=s.start,e=s.end,t=s.text) for s in segs], open('audio/up${i}_words.json','w'), ensure_ascii=False)" 2>/dev/null
  echo "TRANSCRIBED up$i"
done
[ -f audio/part28.mp3 ] || python3 tools/voice_align.py cut 2>&1 | grep -v -i warn
echo "VOICE SPLIT DONE"
rm -f final/Ch2_preview.mp4 final/Ch3_preview.mp4 final/Ch4_preview.mp4 final/Ch5_preview.mp4 final/Ch6_preview.mp4 final/Ch7_preview.mp4 final/Ch8_preview.mp4
for c in 2 3 4 5 6 7 8; do
  [ -f final/Ch${c}.mp4 ] || python3 final/chapters.py $c 3 2>&1 | grep -E "chapter|done|Error|Traceback"
done
while pgrep -f "final/ch1.py" >/dev/null; do sleep 30; done
if [ ! -f final/ch1_v2.ok ]; then
  echo "CH1 RERENDER START"; python3 final/ch1.py 3 > final/render1b.log 2>&1 && touch final/ch1_v2.ok || echo "CH1 FAILED"
fi
: > final/film.txt; echo "file 'Ch1_Hook_Mewar_PannaDai.mp4'" >> final/film.txt
for c in 2 3 4 5 6 7 8; do f=final/Ch${c}.mp4; [ -f $f ] || f=final/Ch${c}_preview.mp4; echo "file '$(basename $f)'" >> final/film.txt; done
$FF -y -loglevel error -f concat -safe 0 -i final/film.txt -c copy final/Maharana_Pratap_FULL.mp4 && echo "FULL FILM DONE"
mkdir -p final/release
$FF -y -loglevel error -i final/Maharana_Pratap_FULL.mp4 -vf scale=1280:720 -c:v libx264 -crf 26 -preset faster -c:a aac -b:a 128k final/release/Maharana_Pratap_FULL_720p.mp4
python3 tools/thumbnail.py
python3 tools/release.py 2>&1 | grep -E "short|RELEASE|Error|Traceback"
echo "ALL DONE"
