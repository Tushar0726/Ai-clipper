#!/bin/sh
# QDIR=... sh run_queue.sh : render the next unfinished day in the queue, then exit (run again for the next one; resumable)
cd "$(dirname "$0")"; B=$PWD; QD=${QDIR:-/tmp/reelq}
while pgrep -f "render_day.sh" >/dev/null; do sleep 5; done
while read T N; do [ -f $T/$N.mp4 ] && continue; sh $QD/$T/render_day.sh $T $N && cp $QD/$T/$T/$N.mp4 $T/$N.mp4 && rm -rf $QD/$T/$T/frames && ls -la $B/$T/$N.mp4; exit; done < $QD/list; echo EMPTY
