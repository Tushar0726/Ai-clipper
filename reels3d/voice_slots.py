# python3 voice_slots.py <topic> <hi|en> : free neural voice, each line fitted into its slot of the finished video -> <topic>/audio/voice_<lang>.wav + words_<lang>.json
# reads <topic>/lines_<lang>.json : [[start, end, text, base rate %, pitch Hz], ...]
import asyncio,hashlib,json,os,pickle,subprocess,sys
import certifi
if os.path.exists("/root/.ccr/ca-bundle.crt"): certifi.where=lambda:"/root/.ccr/ca-bundle.crt"  # trust the sandbox proxy CA
import edge_tts, numpy as np
T,L=sys.argv[1:3]; X=json.load(open(f'{T}/lines_{L}.json')); VO=sys.argv[3] if len(sys.argv)>3 else {'hi':'hi-IN-MadhurNeural','en':'en-IN-PrabhatNeural'}[L]; SR=48000; SEM=asyncio.Semaphore(1); os.makedirs(f'{T}/audio',exist_ok=True)
async def say(t,r,p):  # finished lines are cached, so a rerun only does what is missing
    c=f'{T}/audio/'+hashlib.md5(repr((VO,t,r,p)).encode()).hexdigest()[:12]+'.pkl'
    if os.path.exists(c): return pickle.load(open(c,'rb'))
    for k in range(8):
        try:
            au=b'';ws=[]
            async for ch in edge_tts.Communicate(t,VO,rate=f'{r:+d}%',pitch=f'{p:+d}Hz',boundary='WordBoundary').stream():
                if ch['type']=='audio': au+=ch['data']
                elif ch['type']=='WordBoundary': ws.append((ch['text'],ch['offset']/1e7,(ch['offset']+ch['duration'])/1e7))
            assert ws; pickle.dump((au,ws),open(c,'wb')); return au,ws
        except Exception as e:
            if k==7: raise SystemExit(f'{t[:20]}: {type(e).__name__}')
            await asyncio.sleep(3)
async def one(l):
    a,b,t,r,p=l; room=b-a-.16
    async with SEM:
        for _ in range(5):
            au,ws=await say(t,r,p); d=ws[-1][2]-ws[0][1]+.08
            if d<=room: break
            r=int((1+r/100)*d/room*100-100)+2
    return au,ws,r,d
async def main():
    R=await asyncio.gather(*[one(l) for l in X]); D=max(l[1] for l in X)+2; V=np.zeros(int(D*SR)); W=[]
    for l,(au,ws,r,d) in zip(X,R):
        x=np.frombuffer(subprocess.run(['ffmpeg','-loglevel','error','-i','-','-ar',str(SR),'-ac','1','-f','f32le','-'],input=au,capture_output=True,check=True).stdout,np.float32); o=max(0,ws[0][1]-.04); x=x[int(o*SR):int((ws[-1][2]+.10)*SR)].astype(float); n=int(.012*SR); x[:n]*=np.linspace(0,1,n); x[-n:]*=np.linspace(1,0,n)
        x*=.14/max(1e-6,np.sqrt((x[np.abs(x)>.01]**2).mean())); s=l[0]+.08; i=int(s*SR); V[i:i+len(x)]+=x[:len(V)-i]; W.append([[w,round(s+a-o,2),round(s+b-o,2)] for w,a,b in ws]); print(f'{l[0]:5.1f} room {l[1]-l[0]:.1f} voice {d:.2f} rate {r:+d}%')
    V/=max(1,np.abs(V).max()/.97); subprocess.run(['ffmpeg','-y','-loglevel','error','-f','f64le','-ar',str(SR),'-ac','1','-i','-',f'{T}/audio/voice_{L}.wav'],input=V.tobytes(),check=True); json.dump(W,open(f'{T}/audio/words_{L}.json','w'),ensure_ascii=False)
asyncio.run(main())
