# usage: carry_add.py PAGE_DIR RANK MP4 "title" "description" "hashtags" thumb_id part_ids...
import json, sys, os, re, subprocess
d, n, f, title, desc, tags = sys.argv[1:7]; ids = sys.argv[7:]; n = int(n)
dur = float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f]))
slug = re.sub(r"[^A-Za-z0-9]+","_",re.sub(r"[^\x00-\x7f]","",title)).strip("_")[:50]
p = os.path.join(d,"clips.json"); L = [c for c in json.load(open(p)) if c["rank"] != n]
L.append({"rank":n,"title":title,"description":desc,"hashtags":tags,"length":f"{round(dur)} sec","sizeMB":os.path.getsize(f)//1000000,
"filename":f"{n:02d}_{slug}_4K.mp4","thumb":"/_blob/"+ids[0],"parts":["/_blob/"+i for i in ids[1:]]})
L.sort(key=lambda c:c["rank"]); json.dump(L,open(p,"w"),ensure_ascii=False); print(len(L),"clips")
