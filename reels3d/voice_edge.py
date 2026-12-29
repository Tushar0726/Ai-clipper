# python3 voice_edge.py <topic dir> <hi|en> : free neural voice, one mp3 per line + word timings -> timeline.json
import asyncio,json,re,sys,os
import certifi
if os.path.exists("/root/.ccr/ca-bundle.crt"): certifi.where=lambda:"/root/.ccr/ca-bundle.crt"  # trust the sandbox proxy CA
import edge_tts
T,L=sys.argv[1:3]; S=json.load(open(f'{T}/script.json'))
HV=sys.argv[3] if len(sys.argv)>3 else 'hi-IN-MadhurNeural'
VO={'hi':(HV,'+14%','+0Hz'),'en':('en-IN-PrabhatNeural','+10%','-2Hz')}[L]
strip=lambda s:re.sub(r'\[[^\]]*\]\s*','',s)
SEM=asyncio.Semaphore(3)
async def one(i,l):  # finished lines are kept in NN.json, so a rerun only does what is missing
    c=f'{T}/audio/{L}/{i:02d}.json'; key=[VO,strip(l[L])]
    if os.path.exists(c):
        d=json.load(open(c))
        if d['key']==json.loads(json.dumps(key)): return d['ws']
    async with SEM:
        for k in range(8):
            try: ws=await asyncio.wait_for(one_(i,l),20); json.dump(dict(key=key,ws=ws),open(c,'w'),ensure_ascii=False); return ws
            except Exception as e:
                if k==7: raise SystemExit(f'line {i}: {type(e).__name__}')
                await asyncio.sleep(1.5)
async def one_(i,l):
    c=edge_tts.Communicate(strip(l[L]),VO[0],rate=VO[1],pitch=VO[2],boundary='WordBoundary'); au=b'';ws=[]
    async for ch in c.stream():
        if ch['type']=='audio': au+=ch['data']
        elif ch['type']=='WordBoundary': ws.append((ch['text'],ch['offset']/1e7,(ch['offset']+ch['duration'])/1e7))
    open(f'{T}/audio/{L}/{i:02d}.mp3','wb').write(au); return ws
async def main():
    os.makedirs(f'{T}/audio/{L}',exist_ok=True)
    R=await asyncio.gather(*[one(i,l) for i,l in enumerate(S['lines'])]); t=.12; out=[]
    for l,ws in zip(S['lines'],R):
        show=strip(l['ro'] if L=='hi' else l['en']).split(); a0=max(0,ws[0][1]-.03); dur=ws[-1][2]-a0+.1
        if len(show)!=len(ws):
            print(l['k'],len(show),len(ws),[w[0] for w in ws]); n=len(show); g=lambda x:ws[min(len(ws)-1,int(x))]
            pos=lambda f:g(f)[1]+(g(f)[2]-g(f)[1])*(min(f,len(ws)-1e-6)%1)
            ws=[(w,pos(k*len(ws)/n),pos((k+1)*len(ws)/n-1e-6)) for k,w in enumerate(show)]
        gap=.34 if l['k'] in('myth','tunnel','heal') else .18
        out.append(dict(k=l['k'],start=round(t,3),end=round(t+dur+gap,3),at=round(t,3),trim=round(a0,3),dur=round(dur,3),words=[[w,round(t+s-a0,3),round(t+e-a0,3)] for w,(_,s,e) in zip(show,ws)])); t+=dur+gap
    out[0]['start']=0; out[-1]['end']=round(t+1.5,3); p=f'{T}/timeline.json'; D=json.load(open(p)) if os.path.exists(p) else {}; D[L]=out
    json.dump(D,open(p,'w'),ensure_ascii=False,indent=0); print(L,out[-1]['end'],[(o['k'],round(o['end']-o['start'],1)) for o in out])
asyncio.run(main())
