#!/bin/bash
# usage: tx2.sh name start end  -> word timings (6 s slices) appended to name_words.txt
n=$1; s=$2; e=$3
[ -s ${n}_f.wav ] || ffmpeg -nostdin -v error -y -i $n.wav -af "highpass=f=100,lowpass=f=7000" ${n}_f.wav
for a in $(seq $s 6 $((e-1))); do
  ffmpeg -nostdin -v error -y -ss $a -t 6.3 -i ${n}_f.wav ${n}_s.wav
  whisper-cli -m ${TURBO:-~/.claude/skills/gta6-clipper/models/ggml-large-v3-turbo.bin} -f ${n}_s.wav -l hi -t 4 -mc 0 -np -ml 1 -sow -oj -of ${n}_s >/dev/null 2>&1
  python3 -c "
import json;d=json.loads(open('${n}_s.json','rb').read().decode('utf-8','replace'))
w=[(s['text'].strip(),$a+s['offsets']['from']/1000) for s in d['transcription'] if s['text'].strip()]
o=[]
for x in w:
  if len(o)>=3 and all(y[0]==x[0] for y in o[-3:]): continue
  o.append(x)
print('$a: '+' '.join(f'{t}@{s:.1f}' for t,s in o))" >> ${n}_words.txt
done
echo "tx $n $s-$e"
