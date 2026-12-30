# python3 retime.py NN slug heard.json voice.mp3 [en] : makes dNN-hi/ (or dNN-en/) (scenes of dNN-3d on the clock of the recorded voice) and words.json for the subtitles
import json,re,sys,os,shutil,subprocess
from align import align
n,slug,hf,vo=sys.argv[1:5]; A=f'd{n}-3d'; LG=sys.argv[5] if len(sys.argv)>5 else 'hi'; T=f'd{n}-{LG}'; os.makedirs(T,exist_ok=True)
L=[re.sub(r'^\[\w+\] ','',x) for x in open(f'voice_scripts/{n}-{slug}{"-en" if LG=="en" else ""}.txt').read().split('\n') if x]
src=open('voice_scripts/build.py').read(); b=src.split(f"D['{n}',")[1].split("'''")[1]; K=[x.split('|')[0].strip('*') for x in b.split('\n') if x.split('|')[2]]
W,g=align(L,json.load(open(hf))); assert g>.9,g
V=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',vo])); tl=json.load(open(f'{A}/timeline.json'))['all']; tl=[x for x in tl if x[0]!='city' or 'city' in K]; O=dict(tl)
at={}
for i,k in enumerate(K): at.setdefault(k,min(w[2] for w in W if w[0]==i))
ks=[k for k,_ in tl]; END=round(max(V,W[-1][3])+(1.0 if ks[-1] in at else 3.5),2); st=[]
for k in ks: st.append(0 if not st else round(at[k]-.08,2) if k in at else round(V+.1,2))
al=[];wp={}
for i,k in enumerate(ks):
    d=round((st[i+1] if i+1<len(ks) else END)-st[i],2); assert d>.5,(k,d); q=1.78 if (n,k)==('01','hook') else min(O[k],1.9*d); al.append([k,d]); wp[k]=[[0,0],[d,round(q,3)]]
    if O[k]/d>1.6 or O[k]/d<.6: print('  speed',k,round(O[k]/d,2),d)
json.dump(dict(all=al,old=tl,warp=wp),open(f'{T}/timeline.json','w')); json.dump(W,open(f'{T}/words.json','w'),ensure_ascii=False)
for f in ('scenes.js','overlay.json'): shutil.copy(f'{A}/{f}',T)

if LG=='en':  # same scenes, English labels and disclaimer
    o=json.load(open(f'{T}/overlay.json')); o['lang']='en'; o['disclaimer']=open('voice_scripts/disclaimers-en.txt').read().split('\n')[int(n)-1]; json.dump(o,open(f'{T}/overlay.json','w'),ensure_ascii=False,indent=1)
shutil.copy(vo,f'{T}/voice.mp3'); print(T,round(g,2),'voice',V,'video',round(sum(d for _,d in al),2))
