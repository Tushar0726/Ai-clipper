#!/bin/sh
# Contact sheet of stills: sh sheet.sh out.jpg t1 t2 ...
o=$1; shift; node render.js "$@" || exit 1
set -- $(for t in "$@"; do echo "-i out/still-$t.jpg"; done); n=$(($#/2))
ffmpeg -y -loglevel error "$@" -filter_complex "$(i=0; while [ $i -lt $n ]; do printf '[%d]scale=360:-1[s%d];' $i $i; i=$((i+1)); done; i=0; while [ $i -lt $n ]; do printf '[s%d]' $i; i=$((i+1)); done)hstack=$n" "$o"
