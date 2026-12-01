import json,sys,glob,os
a,b=float(sys.argv[1]),float(sys.argv[2])
for i in range(26):
    base=i*600
    if base+600<a or base>b: continue
    d=json.load(open(f"p{i:02d}.json"))
    for s in d["transcription"]:
        t=base+s["offsets"]["from"]/1000
        if a<=t<=b: print(f"{int(t//3600):02d}:{int(t%3600//60):02d}:{int(t%60):02d} {t:.0f} {s['text'].strip()}")
