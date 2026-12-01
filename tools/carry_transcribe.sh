#!/bin/bash
cd ~/GTA6-Clips/haunted; B=$(dirname $(cat src_url.txt) | xargs dirname)
[ -s proxy.mp4 ] || ffmpeg -nostdin -v error -y -i "$B/160p30/playlist.m3u8" -c copy proxy.mp4
[ -s audio.wav ] || ffmpeg -nostdin -v error -y -i proxy.mp4 -vn -ac 1 -ar 16000 audio.wav
echo "audio ready $(TZ=America/Toronto date +%H:%M)"
M=~/.claude/skills/gta6-clipper/models/ggml-small.bin
dur=$(ffprobe -v error -show_entries format=duration -of csv=p=0 audio.wav); n=$(python3 -c "import math;print(math.ceil($dur/600))")
echo "pieces=$n"
for i in $(seq 0 $((n-1))); do
  o=tx/p$(printf %02d $i); [ -s $o.json ] && continue
  ffmpeg -nostdin -v error -y -ss $((i*600)) -t 600 -i audio.wav tx/tmp.wav
  whisper-cli -m $M -f tx/tmp.wav -l hi -tr -t 4 -mc 0 -np -oj -of $o.tmp >/dev/null 2>&1 && mv $o.tmp.json $o.json
  echo "done $((i+1))/$n $(TZ=America/Toronto date +%H:%M)"
done
echo ALLDONE
