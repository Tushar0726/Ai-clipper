#!/bin/bash
cd "$(dirname "$0")/.."
while pgrep -f gen_xl.py >/dev/null; do sleep 10; done
echo "GEN DONE $(ls assets/xl/x0*.png | wc -l) images"
python3 -c "
import sys; sys.path.insert(0,'sample15'); import anim20
for k in ['x01_a','x01_d','x02_a','x02_b','x03_a','x03_d','x04_a']:
    anim20.depth(f'assets/xl/{k}.png'); print('depth',k,flush=True)
" 2>&1 | grep -E "depth|Error"
python3 final/ch1.py 1 stills 2>&1 | tail -3
echo "STILLS DONE"
