# python3 voice.py <topic dir> : one mp3 per line + word timings, then timeline.json
import json,sys,base64,re,subprocess,os
from concurrent.futures import ThreadPoolExecutor
LANGS=sys.argv[2].split(',') if len(sys.argv)>2 else ['hi','en']; T=sys.argv[1]; S=json.load(open(f'{T}/script.json')); V=S['voice']
strip=lambda s:re.sub(r'\[[^\]]*\]\s*','',s)
def one(a):
    L,i,t=a; o=f'{T}/audio/{L}/{i:02d}'
    if not os.path.exists(o+'.json'):
        r=subprocess.run(['curl','-s','-m','90','-X','POST',f'https://api.elevenlabs.io/v1/text-to-speech/{V}/with-timestamps?output_format=mp3_44100_128','-H','content-type: application/json','-d',json.dumps({'text':t,'model_id':'eleven_v3','voice_settings':{'stability':.5,'similarity_boost':.8}})],capture_output=True,text=True).stdout
        d=json.loads(r)
        if 'audio_base64' not in d: raise SystemExit(r[:300])
        open(o+'.mp3','wb').write(base64.b64decode(d['audio_base64'])); json.dump(d['alignment'],open(o+'.json','w'),ensure_ascii=False)
    al=json.load(open(o+'.json')); C=al['characters']; ws=[]; cur='';st=0;depth=0
    for c,s,e in zip(C+[' '],al['character_start_times_seconds']+[0],al['character_end_times_seconds']+[0]):
        if c=='[': depth=1
        if depth:
            if c==']': depth=0
            continue
        if c.isspace():
            if cur: ws.append([cur,st,last]); cur=''
            continue
        if not cur: st=s
        cur+=c; last=e
    return L,i,ws
jobs=[(L,i,l[L]) for L in LANGS for i,l in enumerate(S['lines'])]
with ThreadPoolExecutor(3) as p: R=list(p.map(one,jobs))
TL={}
for L in LANGS:
    t=.12; out=[]
    for l,(_,i,ws) in zip(S['lines'],[r for r in R if r[0]==L]):
        show=strip(l['ro'] if L=='hi' else l['en']).split()
        a0=max(0,ws[0][1]-.04); dur=ws[-1][2]-a0+.1
        if len(show)!=len(ws): # spread caption words over the spoken span
            W=[len(w)+2 for w in show]; tot=sum(W); x=0; nw=[]
            for w,k in zip(show,W): nw.append([w,ws[0][1]+(ws[-1][2]-ws[0][1])*x/tot,ws[0][1]+(ws[-1][2]-ws[0][1])*(x+k)/tot]); x+=k
            print(L,i,'caption words',len(show),'voice words',len(ws)); ws=nw
        gap=.28 if l['k'] in('myth','tunnel','heal') else .14
        out.append(dict(k=l['k'],start=round(t,3),end=round(t+dur+gap,3),trim=round(a0,3),dur=round(dur,3),words=[[w,round(t+s-a0,3),round(t+e-a0,3)] for w,(_,s,e) in zip(show,ws)])); t+=dur+gap
    out[0]['start']=0; out[-1]['end']=round(t+1.6,3); TL[L]=out; print(L,round(t+1.6,1),[round(o['end']-o['start'],1) for o in out])
json.dump(TL,open(f'{T}/timeline.json','w'),ensure_ascii=False,indent=0)
