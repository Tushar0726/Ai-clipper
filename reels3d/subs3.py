# python3 subs3.py <topic-dir> <NN> <out.mp4> [from_sec to_sec] : frames + mix.wav + big keyword subtitles (subs/NN.txt, timed by words.json)
import json,sys,subprocess,os
from PIL import Image
R=os.path.dirname(os.path.abspath(__file__)); T,NN,OUT=sys.argv[1:4]; LG='en' if NN.endswith('-en') else 'hi'; FPS=int(os.environ.get('FPS',60)); H=520; BL="tmix=frames=2:weights='1 2'" if FPS==60 else 'null'  # blending two frames only looks smooth at 60 fps

SC=[];a=0
for k,d in json.load(open(f'{T}/timeline.json'))['all']: SC.append((k,a,d)); a+=d
D=a; t0,t1=(float(sys.argv[4]),float(sys.argv[5])) if len(sys.argv)>5 else (0,D)
W=json.load(open(f'{T}/words.json')); L=[l.split() for l in open(f'{R}/subs/{NN}.txt',encoding='utf8').read().strip().split('\n')]; flat=[(i,w) for i,l in enumerate(L) for w in l]
assert len(flat)==len(W),(len(flat),len(W))
G=[];c=[]
for i,(ln,w) in enumerate(flat):
    k=w[0] in '*!'; size=sum(len(flat[j][1]) for j in c)
    if c and (len(c)>=3 or W[c[-1]][0]!=W[i][0] or W[c[-1]][1][-1] in '.,?!।…' or flat[c[-1]][0]!=ln or size+len(w)>17 or (k and sum(flat[j][1][0] in '*!' for j in c)>=2)): G.append(c);c=[]
    c.append(i)
G.append(c)
# a lone little word joins the group before it
M=[]
for g in G:
    if M and len(g)==1 and flat[g[0]][1][0] not in '*!' and len(M[-1])<4 and W[M[-1][-1]][0]==W[g[0]][0] and W[M[-1][-1]][1][-1] not in '.?!।': M[-1]+=g
    else: M.append(list(g))
G=M; J=[];E=[]
for q,g in enumerate(G):
    s=W[g[0]][2]-.03; nx=W[G[q+1][0]][2]-.03 if q+1<len(G) else D; e=min(W[g[-1]][3]+.45,nx); e=nx if nx-e<.25 else e
    J.append(dict(id=f'g{q}',st='r',w=[flat[i][1] for i in g],on=-1)); E.append((s,e,f'g{q}'))
os.makedirs(f'{T}/spr',exist_ok=True); json.dump(J,open(f'{T}/spr/jobs.json','w')); subprocess.run(['node',f'{R}/sprites.cjs',f'{T}/spr/jobs.json',f'{T}/spr'],check=True)
im={j['id']:Image.open(f"{T}/spr/{j['id']}.png").convert('RGBA') for j in J}; HH=800; blank=bytes(1080*HH*4); cache={}
SY={'check':520,**json.load(open(f'{T}/overlay.json')).get('subY',{})}; low=[(s,s+d,SY[k]) for k,s,d in SC if k in SY]  # scenes whose subtitles sit lower
dis=f"ass={T}/dis.ass:fontsdir={R}/fonts," if os.path.exists(f'{T}/{LG}.ass') else ''
if dis: open(f'{T}/dis.ass','w').write('\n'.join(l for l in open(f'{T}/{LG}.ass').read().split('\n') if not (l.startswith('Dialogue') and ',Cap,' in l)))
f0=int(t0*FPS); f1=int(round(t1*FPS))
if t0>0: dis=''
P=subprocess.Popen(['ffmpeg','-v','error','-y','-framerate',str(FPS),'-start_number',str(f0),'-i',f'{T}/frames/%05d.jpg','-f','rawvideo','-pix_fmt','rgba','-s',f'1080x{HH}','-r',str(FPS),'-i','-','-ss',str(t0),'-i',f'{T}/mix.wav' if LG=='hi' else f'{T}/mix_{LG}.wav','-filter_complex',f"[0]{BL}[b];[b][1]overlay=0:900:shortest=1,{dis}scale=out_range=tv,format=yuv420p[v]",'-map','[v]','-map','2:a','-frames:v',str(f1-f0),'-af','loudnorm=I=-14:TP=-1.5:LRA=11','-ar','48000','-c:v','libx264','-preset','medium','-crf','19','-maxrate','12M','-bufsize','24M','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',OUT],stdin=subprocess.PIPE)
for f in range(f0,f1):
    t=f/FPS; b=blank
    for s,e,id in E:
        if s<=t<e:
            z=min(1,(t-s)/.13); k=round((.7+.3*(1+1.9*(z-1)**3+.9*(z-1)**2)) if z<1 else 1,2); y=next((v for p,q,v in low if p<=t<q),400); key=(id,k,y)
            if key not in cache:
                if len(cache)>40: cache.clear()
                q=im[id]; q=q if k==1 else q.resize((int(1080*k),int(H*k)),Image.BILINEAR); I=Image.new('RGBA',(1080,HH)); I.paste(q,(540-q.width//2,y-q.height//2)); cache[key]=I.tobytes()
            b=cache[key]
    P.stdin.write(b)
P.stdin.close(); sys.exit(P.wait())
