# python3 retime.py NN slug heard.json voice.mp3 [en] : makes dNN-hi/ (or dNN-en/) (scenes of dNN-3d on the clock of the recorded voice) and words.json for the subtitles
import json,re,sys,os,shutil,subprocess
from align import align
n,slug,hf,vo=sys.argv[1:5]; A=f'd{n}-3d'; LG=sys.argv[5] if len(sys.argv)>5 else 'hi'; T=f'd{n}-{LG}'; os.makedirs(T,exist_ok=True)
L=[re.sub(r'\[\w+\] ','',x) for x in open(f'voice_scripts/{n}-{slug}{"-en" if LG=="en" else ""}.txt').read().split('\n') if x]
src=open('voice_scripts/build.py').read(); b=src.split(f"D['{n}',")[1].split("'''")[1]; K=[x.split('|')[0].strip('*') for x in b.split('\n') if x.split('|')[2]]
W,g=align(L,json.load(open(hf))); assert g>.9,g
# [moment in the voice, moment of the opening action] : the action lands on its word
HK={'03en':[[1.9,1.30],[3.2,3.0],[4.25,4.40]],'03hi':[[1.6,1.30],[3.1,3.30],[4.4,4.40]],'04hi':[[3.0,2.83],[4.5,4.60]],'05hi':[[2.5,2.05],[3.75,3.75]],'06hi':[[1.25,.84],[2.75,2.90]],'07hi':[[1.05,1.10],[2.05,2.06],[3.05,3.05]],'08hi':[[.95,1.15],[1.95,2.30],[3.4,3.45],[4.75,4.10]],'09hi':[[.2,.37],[.62,1.10],[1.1,1.80]],'10hi':[[3.5,3.70]]}.get(n+LG)
if HK:  # half a second of breath after the opening line
    c=(max(w[3] for w in W if w[0]==0)+min(w[2] for w in W if w[0]==1))/2; P=.5; import numpy as np
    y=np.abs(np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',vo,'-ac','1','-ar','16000','-f','s16le','-'],capture_output=True).stdout,np.int16).astype(float)); m=min(range(int((c-.35)*16000),int((c+.35)*16000),80),key=lambda i:y[i:i+1600].mean()); c=round(m/16000+.05,3); print('  pause at',c,'level',round(y[m:m+1600].mean())); v2=f'{T}/voice_p.mp3'
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',vo,'-filter_complex',f'[0]atrim=0:{c},afade=t=out:st={c-.03}:d=0.03,apad=pad_dur={P}[a];[0]atrim={c},asetpts=PTS-STARTPTS,afade=t=in:d=0.02[b];[a][b]concat=n=2:v=0:a=1','-b:a','192k',v2],check=True); vo=v2
    for w in W:
        if w[0]: w[2]=round(w[2]+P,2); w[3]=round(w[3]+P,2)
V=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',vo])); tl=json.load(open(f'{A}/timeline.json'))['all']; tl=[x for x in tl if x[0]!='city' or 'city' in K]; O=dict(tl)
at={}
for i,k in enumerate(K): at.setdefault(k,min(w[2] for w in W if w[0]==i))
ks=[k for k,_ in tl]; END=round(max(V,W[-1][3])+(1.0 if ks[-1] in at else 3.5),2); st=[]
for k in ks: st.append(0 if not st else round(at[k]-.08,2) if k in at else round(V+.1,2))
if HK: st[1]=round(st[1]+.9,2)  # the opening action plays on under the first words of the next line
for i in range(2,len(st)):  # no scene flashes by: at least 1.3 s when the next one can spare it
    if st[i]-st[i-1]<1.3 and (st[i+1] if i+1<len(st) else END)-st[i-1]>=2.6: st[i]=round(st[i-1]+1.3,2)
al=[];wp={}
for i,k in enumerate(ks):
    d=round((st[i+1] if i+1<len(ks) else END)-st[i],2); assert d>.5,(k,d); q=1.78 if (n,k)==('01','hook') else min(O[k],1.5*d); al.append([k,d]); wp[k]=[[0,0],[d,round(q,3)]]
    if k=='hook' and HK: a,b=HK[-1]; wp[k]=[[0,0]]+HK+[[d,round(min(O[k],b+1.2*(d-a)),3)]]
    if O[k]/d>1.6 or O[k]/d<.6: print('  speed',k,round(O[k]/d,2),d)
json.dump(dict(all=al,old=tl,warp=wp),open(f'{T}/timeline.json','w')); json.dump(W,open(f'{T}/words.json','w'),ensure_ascii=False)
for f in ('scenes.js','overlay.json'): shutil.copy(f'{A}/{f}',T)

if LG=='en':  # same scenes, English labels and disclaimer
    o=json.load(open(f'{T}/overlay.json')); o['lang']='en'; o['disclaimer']=open('voice_scripts/disclaimers-en.txt').read().split('\n')[int(n)-1]; json.dump(o,open(f'{T}/overlay.json','w'),ensure_ascii=False,indent=1)
shutil.copy(vo,f'{T}/voice.mp3'); print(T,round(g,2),'voice',V,'video',round(sum(d for _,d in al),2))
