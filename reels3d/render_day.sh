#!/bin/sh
# sh render_day.sh <topic> <outname> : every frame (4 at a time, resumable), then captions, music and effects
cd "$(dirname "$0")"; T=$1
for try in 1 2 3; do seq 0 13 | xargs -P4 -I{} sh -c "node render2.cjs $T {} 14 60 >> $T/r{}.log 2>&1"; done
ls $T/frames/*.jpg | wc -l; cat $T/r*.log | sort | uniq -c | head -5
python3 finish3.py $T $2
