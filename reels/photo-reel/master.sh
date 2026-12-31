#!/bin/sh
# Brings the mix to -14 LUFS with a true-peak limit.
s=$1; python3 audio.py $s || exit 1
I=$(ffmpeg -hide_banner -i out/$s/raw.wav -af ebur128 -f null - 2>&1 | awk '/^ *I:/{v=$2} END{print v}')
G=$(python3 -c "print(-13.6-($I))"); ffmpeg -y -loglevel error -i out/$s/raw.wav -af "volume=${G}dB,aresample=192000,alimiter=limit=0.8:level=false:attack=2:release=60,aresample=48000" out/$s/audio.wav
ffmpeg -hide_banner -i out/$s/audio.wav -af ebur128=peak=true -f null - 2>&1 | grep -E '^ *(I|Peak):' | tail -2
