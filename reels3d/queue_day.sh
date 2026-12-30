#!/bin/sh
# sh queue_day.sh <topic> <outname> : freeze a copy for rendering and add it to the queue (models can then be edited freely)
cd "$(dirname "$0")"; B=$PWD; T=$1; QD=${QDIR:-/tmp/reelq}; Q=$QD/$T; mkdir -p $Q/$T
cp *.js *.cjs *.html *.sh finish3.py $Q/; for d in node_modules fonts 01-tooth-worm-3d; do ln -sfn $B/$d $Q/$d; done; cp $T/scenes.js $T/*.json $Q/$T/
grep -qs "^$T " $QD/list || echo "$T $2" >> $QD/list; cat $QD/list
