#!/bin/sh
# sh queue_day.sh <topic> <outname> [mp4 to wait for] : renders from a frozen copy, so models can be edited meanwhile; the reel lands in <topic>/<outname>.mp4
cd "$(dirname "$0")"; B=$PWD; T=$1; Q=${QDIR:-/tmp/reelq}/$T; mkdir -p $Q
cp *.js *.cjs *.html *.sh finish3.py $Q/; for d in node_modules fonts 01-tooth-worm-3d; do ln -sfn $B/$d $Q/$d; done; mkdir -p $Q/$T; cp $T/scenes.js $T/*.json $Q/$T/
if [ -n "$3" ]; then until [ -f "$3" ] && ! pgrep -f "finish3.py" >/dev/null; do sleep 10; done; fi
sh $Q/render_day.sh $T $2 && cp $Q/$T/$2.mp4 $T/$2.mp4 && ls -la $T/$2.mp4
