# python3 finish.py <topic> <lang> [voice] : (no narration unless 'voice' is given; also writes a caption-free copy)
# captions, big numbers, music, effects -> <topic>/out_<lang>.mp4
import json,sys,subprocess,re,os,wave
import numpy as np
T,L=sys.argv[1:3]; VOICE='voice' in sys.argv[3:]; TL=json.load(open(f'{T}/timeline.json'))[L]; X=json.load(open(f'{T}/overlay.json')); D=TL[-1]['end']; SR=48000
# ---- captions ----
def ts(t): t=max(0,t); return f'{int(t//3600)}:{int(t//60)%60:02d}:{t%60:05.2f}'
ev=[]
def E(a,b,st,tx,lay=1): ev.append(f'Dialogue: {lay},{ts(a)},{ts(b)},{st},,0,0,0,,{tx}')
for l in TL:
    ch=[];cur=[]
    for w in l['words']:
        cur.append(w)
        if len(cur)>=4 or re.search(r'[,.!?]$',w[0]) and len(cur)>=2 or sum(len(q[0])+1 for q in cur)>19: ch.append(cur);cur=[]
    if cur:
        if len(cur)==1 and ch and len(ch[-1])<4: ch[-1]+=cur
        else: ch.append(cur)
    for ci,c in enumerate(ch):
        end=ch[ci+1][0][1] if ci+1<len(ch) else min(l['end'],c[-1][2]+.25)
        for i,w in enumerate(c):
            a=w[1]; b=c[i+1][1] if i+1<len(c) else end
            pop='{\\fscx88\\fscy88\\t(0,90,\\fscx100\\fscy100)}' if i==0 else ''
            E(a,b,'Cap',pop+' '.join(('{\\c&H1EE6FF&\\fscx108\\fscy108}'+re.sub(r'[,.]$','',q[0]).upper()+'{\\c&HFFFFFF&\\fscx100\\fscy100}') if j==i else re.sub(r'[,.]$','',q[0]).upper() for j,q in enumerate(c)))
hits=[]
for l in TL:
    for o in X.get(l['k'],[]):
        i=o.get('w'); idx=i[L] if isinstance(i,dict) else i
        a=l['words'][idx][1] if idx is not None else l['start']+.1; b=min(l['end']-.05,a+o.get('d',2.2)); tx=o[L] if L in o else o['t']; hits.append(a)
        E(a,b,o.get('s','Big'),'{\\fad(0,140)\\fscx40\\fscy40\\t(0,110,\\fscx112\\fscy112)\\t(110,190,\\fscx100\\fscy100)}'+tx,2)
E(0,D,'Tag',X['handle'][L],0); E(max(0,D-3.2),D,'Dis',X['disclaimer'][L],0)
hd='''[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0
[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: Cap,Anton,92,&HFFFFFF,&HFFFFFF,&H100808,&H90000000,0,0,0,0,100,100,1,0,1,7,4,2,90,90,500,1
Style: Big,Anton,210,&H2AF0FF,&HFFFFFF,&H100808,&H90000000,0,0,0,0,100,100,2,0,1,10,6,8,50,50,215,1
Style: Bad,Anton,170,&H3A3AFF,&HFFFFFF,&HFFFFFF,&H90000000,0,0,0,0,100,100,2,0,1,8,6,8,50,50,215,1
Style: Lab,Anton,96,&HFFFFFF,&HFFFFFF,&H100808,&H90000000,0,0,0,0,100,100,2,0,1,6,4,8,60,60,225,1
Style: Tag,Inter,34,&H50FFFFFF,&HFFFFFF,&H60000000,&H90000000,1,0,0,0,100,100,0,0,1,2,0,8,40,40,130,1
Style: Dis,Inter,32,&H20FFFFFF,&HFFFFFF,&H40000000,&H90000000,0,0,0,0,100,100,0,0,1,2,0,2,80,80,380,1
[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
'''
open(f'{T}/{L}.ass','w').write(hd+'\n'.join(ev))
# ---- sound ----
N=int(D*SR); t=np.arange(N)/SR; rng=np.random.default_rng(3); vo=np.zeros(N)
def dec(p): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32)
for i,l in enumerate(TL if VOICE else []):
    a=dec(f'{T}/audio/{L}/{i:02d}.mp3')[int(l['trim']*SR):int((l['trim']+l['dur']+.12)*SR)].copy(); f=min(600,len(a)); a[-f:]*=np.linspace(1,0,f); s=int(l['at']*SR); a=a[:N-s]; vo[s:s+len(a)]+=a
if VOICE: vo*=.19/np.sqrt(np.mean(vo[np.abs(vo)>.01]**2))
vo=np.tanh(vo*1.25)/1.1
mu=np.zeros(N); bpm=100; b=60/bpm
def add(buf,s,x,g=1):
    s=int(s*SR); 
    if 0<=s<N: x=x[:N-s]; buf[s:s+len(x)]+=x*g
for k in range(int(D/(4*b))+1): # dark pulsing pad + bass
    root=[55,55,43.65,49][k%4]; n=int(4*b*SR); q=np.arange(n)/SR; e=np.minimum(1,q/.3)*np.minimum(1,(4*b-q)/.3)
    pad=sum(np.sin(2*np.pi*root*m*q*(1+dd)+m) for m in(2,3,4.756,6) for dd in(-.002,.002))*.02*e; add(mu,k*4*b,pad)
    for j in range(8): z=np.arange(int(b*.48*SR))/SR; add(mu,k*4*b+j*b/2,np.tanh(2*np.sin(2*np.pi*root*z))*np.exp(-7*z)*.11)
for k in range(int(D/b)):
    z=np.arange(int(.3*SR))/SR; add(mu,k*b,np.sin(2*np.pi*(45*z+38*(1-np.exp(-28*z))/28*3))*np.exp(-11*z),.26)
    h=rng.standard_normal(int(.05*SR)); h=np.diff(h,prepend=0); add(mu,(k+.5)*b,h*np.exp(-np.arange(len(h))/SR*90),.035)
env=np.convolve(np.abs(vo)[::480],np.ones(18)/18,'same'); duck=1-.62*np.clip(np.interp(t,np.arange(len(env))*480/SR,env)*12,0,1); mu*=duck*.62
fx=np.zeros(N)
def whoosh(d=.42):
    n=int(d*SR); x=rng.standard_normal(n); S=np.fft.rfft(x); f=np.fft.rfftfreq(n,1/SR); S*=np.exp(-((np.log2(f+1)-10.2)/1.1)**2); x=np.fft.irfft(S,n); return x/np.abs(x).max()*np.sin(np.pi*np.linspace(0,1,n))**2
def boom(): z=np.arange(int(.9*SR))/SR; return np.sin(2*np.pi*(38*z+5*(1-np.exp(-16*z))))*np.exp(-4.5*z)
def pop(f=520): z=np.arange(int(.13*SR))/SR; return np.sin(2*np.pi*(f*z+900*z*z))*np.exp(-26*z)
for l in TL[1:]: add(fx,l['start']-.24,whoosh(),.20)
for h in hits: add(fx,h,pop(),.16); add(fx,h,boom(),.34)
add(fx,0,boom(),.5)
for a in X.get('booms',[]):
    l=next(l for l in TL if l['k']==a[0]); add(fx,l['start']+(l['end']-l['start'])*a[1],boom(),.6)
m=vo+mu+fx; m[-int(.8*SR):]*=np.linspace(1,0,int(.8*SR)); m=np.tanh(m*1.05); m/=max(1,np.abs(m).max()/.95)
with wave.open(f'{T}/{L}.wav','wb') as w: w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((m*32767).astype('<i2').tobytes())
z='+'.join(f"gte(t,{l['start']:.3f})*exp(-8*(t-{l['start']:.3f}))" for l in TL)
for name,sub in (('out',f'ass={T}/{L}.ass:fontsdir=fonts,'),('clean','')):
    vf=f"[0]scale=w='trunc(1080*(1+0.06*({z}))/2)*2':h=-2:eval=frame,crop=1080:1920,unsharp=5:5:0.4,{sub}scale=out_range=tv,format=yuv420p[v]"
    out=f'{T}/{name}_{L}.mp4'
    subprocess.run(['ffmpeg','-y','-loglevel','error','-framerate','24','-i',f'{T}/frames/{L}/%05d.jpg','-i',f'{T}/{L}.wav','-filter_complex',vf,'-map','[v]','-map','1:a','-af',f'loudnorm=I={-14 if VOICE else -20}:TP=-1.5','-ar','48000','-c:v','libx264','-crf','20','-maxrate','5M','-bufsize','10M','-preset','fast','-c:a','aac','-b:a','192k','-t',str(D),'-movflags','+faststart',out],check=True)
    print(name,D,os.path.getsize(out)//1000,'KB')
