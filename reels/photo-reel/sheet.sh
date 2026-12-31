#!/bin/sh
# Contact sheet of stills: sh sheet.sh <story> name.jpg t1 t2 ...
s=$1; o=out/$s/$2; shift 2; node render.js $s "$@" || exit 1; n=0; for t in "$@"; do cp out/$s/still-$t.jpg out/$s/seq_$(printf %02d $n).jpg; n=$((n+1)); done
ffmpeg -y -loglevel error -i out/$s/seq_%02d.jpg -vf "scale=300:-1,tile=6x$(((n+5)/6))" -frames:v 1 "$o"; rm -f out/$s/seq_*.jpg
