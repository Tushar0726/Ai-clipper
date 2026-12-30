#!/bin/sh
# Contact sheet of stills: sh sheet.sh out/sheet.jpg t1 t2 ...
o=$1; shift; node render.js "$@" || exit 1; n=0; for t in "$@"; do cp out/still-$t.jpg out/seq_$(printf %02d $n).jpg; n=$((n+1)); done
ffmpeg -y -loglevel error -i out/seq_%02d.jpg -vf "scale=300:-1,tile=6x$(((n+5)/6))" -frames:v 1 "$o"; rm -f out/seq_*.jpg
