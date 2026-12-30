# python3 finish3.py <topic> [check] : captions + music + effects over frames/ (60 fps) for the 82 s script. No narration.
import json,sys,subprocess,os,wave
import numpy as np
T=sys.argv[1]; L='hi'; VO=sys.argv[3] if len(sys.argv)>3 else None; O=json.load(open(f'{T}/overlay.json')); L=O.get('lang','hi'); SR=48000; SC=[];a=0
for k,d in json.load(open(f'{T}/timeline.json'))['all']: SC.append((k,a,d));a+=d
D=a; at={k:(s,d) for k,s,d in SC}
ts=lambda t:f'{int(t//3600)}:{int(t//60)%60:02d}:{max(0,t)%60:05.2f}'
ev=[];hits=[];script=[]
for k,s,d in SC:
    q=O['scenes'][k][:-1]+[O['captions'][k]]; line=q[-2].split(); n=len(line); sp=d-.75; w0=[s+.2+sp*i/n for i in range(n)]  # estimated moment of each spoken word
    script.append(f'[{s} - {s+d} sec]\n'+'\n'.join(q[:-1])); end=s+d-.06 if k!='cta' else D
    toks=[]
    for x in q[-1].split():
        if x=='|': toks.append(None); continue
        w,i=x.rsplit(':',1); st=w[0] if w[0] in '*#' else ''; toks.append((w[len(st):],st,float(i)))
    seen=[]; 
    for j,x in enumerate(toks):  # words that share a moment follow each other closely
        if x: t=max(x[2],seen[-1]+.13 if seen else 0); seen.append(t); toks[j]=(x[0],x[1],t)
    if 0: hits.append([x[2] for x in toks if x and x[1]][0])
    tx=[]
    for x in toks:
        if x is None: tx.append('\\N'); continue
        w,st,t=x; ms=int((t-s-.05)*1000); fs={'':120,'*':160,'#':225}[st]
        if '@' in w: fs=100
        tx.append(f'{{\\fs{fs}\\alpha&HFF&\\fscx60\\fscy60\\t({ms},{ms+1},\\alpha&H00&)\\t({ms},{ms+90},\\fscx112\\fscy112)\\t({ms+90},{ms+160},\\fscx100\\fscy100)}}{w} ')
    ev.append(f'Dialogue: 1,{ts(s+.05)},{ts(end)},Cap,,0,0,0,,'+''.join(tx).replace(' \\N','\\N').rstrip())
ev.append(f"Dialogue: 0,{ts(D-5)},{ts(D)},Dis,,0,0,0,,{O['disclaimer']}")
open(f'{T}/{L}.ass','w').write('''[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: Cap,Anton,104,&HFFFFFF,&HFFFFFF,&H1E0C06,&H80000000,0,0,0,0,100,100,2,0,1,9,5,2,50,50,470,1
Style: Dis,Inter,32,&H10FFFFFF,&HFFFFFF,&H281208,&H80000000,0,0,0,0,100,100,0,0,1,3,0,2,60,60,385,1
[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
'''+'\n'.join(ev)+'\n'); open(f'{T}/voice_script_{L}.txt','w').write('\n\n'.join(script)+'\n')
# ---- sound ----
N=int(D*SR); rng=np.random.default_rng(5); mu=np.zeros(N); fx=np.zeros(N); z_=lambda d:np.arange(int(d*SR))/SR
def add(b,s,x,g=1):
    s=int(s*SR)
    if s<0: x=x[-s:]; s=0
    if s<N: x=x[:N-s]; b[s:s+len(x)]+=x*g
def noise(d,lo,wd):
    n=int(d*SR); S=np.fft.rfft(rng.standard_normal(n)); f=np.fft.rfftfreq(n,1/SR); S*=np.exp(-((np.log2(f+1)-lo)/wd)**2); x=np.fft.irfft(S,n); return x/np.abs(x).max()
b=60/112; RT=[55,43.65,65.41,49]
for k in range(int(D/(4*b))+1):
    r=RT[k%4]; q=z_(4*b+.3); e=np.minimum(1,q/.25)*np.minimum(1,(4*b+.3-q)/.3)
    add(mu,k*4*b,sum(np.sin(2*np.pi*r*m*q*(1+c)+m*3) for m in(2,3,4.757 if r!=43.65 else 5.04) for c in(-.002,.0025))*.022*e)
    for j in range(8): q=z_(b*.46); add(mu,(k*4+j/2)*b,np.tanh(1.8*np.sin(2*np.pi*r*q))*np.exp(-8*q)*.10)
    for j,m in enumerate([4,6,8,6,9.51,8,6,4]): q=z_(.35); add(mu,(k*4+j/2)*b,np.sin(2*np.pi*r*m*q+.6*np.sin(2*np.pi*r*m*2*q))*np.exp(-13*q)*.03)
for k in range(int(D/b)): q=z_(.28); add(mu,k*b,np.sin(2*np.pi*(46*q+4*(1-np.exp(-28*q))))*np.exp(-12*q),.24); add(mu,(k+.5)*b,noise(.05,13,.7)*np.exp(-z_(.05)*80),.035)
wh=lambda d=.5:noise(d,10.3,1.1)*np.sin(np.pi*np.linspace(0,1,int(d*SR)))**2
boom=lambda:np.sin(2*np.pi*(38*z_(.9)+5*(1-np.exp(-16*z_(.9)))))*np.exp(-4.5*z_(.9))
ping=lambda f:np.sin(2*np.pi*f*z_(.5))*np.exp(-9*z_(.5))+.4*np.sin(2*np.pi*f*2.76*z_(.5))*np.exp(-14*z_(.5))
plop=lambda f=420:np.sin(2*np.pi*(f*z_(.14)+1300*z_(.14)**2))*np.exp(-24*z_(.14))
if O.get('cuts',True):  # swish on every scene change; "cuts": false in overlay.json turns it off
    if O.get('cuts',True):  # swish on every scene change; "cuts": false in overlay.json turns it off
    if O.get('cuts',True):  # swish on every scene change; "cuts": false in overlay.json turns it off
    if O.get('cuts',True):  # swish on every scene change; "cuts": false in overlay.json turns it off
    if O.get('cuts',True):  # swish on every scene change; "cuts": false in overlay.json turns it off
    for k,s,d in SC[1:]: add(fx,s-.27,wh(),.26)
for h in hits: add(fx,h,boom(),.38); add(fx,h,plop(),.12)
J=json.load(open(f'{T}/timeline.json')); OA={}; a=0
for k,d in J['old']:
    OA[k]=a; a+=d; J['warp'].setdefault(k,[[0,0],[at[k][1],d]])
A=lambda k:OA[k]
_x=[OA[k]+u for k in OA for q,u in J['warp'][k]]; _y=[at[k][0]+q for k in OA for q,u in J['warp'][k]]
for q in range(1,len(_x)): _x[q]=max(_x[q],_x[q-1]+1e-4)
now=lambda s:float(np.interp(s,_x,_y))   # original scene time -> voice time
def cue(b,s,x,g=1): add(b,now(s),x,g)
def fizz(s,d,g):
    d=now(s+d)-now(s); d=max(d,1)
    x=noise(d,12.6,.6)*.35
    for _ in range(int(d*70)): i=rng.integers(0,len(x)-900); x[i:i+900]+=noise(900/SR,12.3,.5)[:900]*np.exp(-np.arange(900)/130)*rng.uniform(.2,1)
    e=np.minimum(1,np.minimum(np.linspace(0,d/.5,len(x)),np.linspace(d/.4,0,len(x)))); cue(fx,s,x*e,g)
def heart(a,c,step,g):
    t=now(a); c=now(c)
    while t<c: add(fx,t,boom(),g); add(fx,t+.19,boom(),g*.65); t+=step
crack=lambda s,g=.22:cue(fx,s,noise(.1,11,.8)*np.exp(-z_(.1)*42),g)
slash=lambda s:(cue(fx,s,noise(.2,11.6,.8)*np.sin(np.pi*np.linspace(0,1,int(.2*SR))),.34),cue(fx,s+.12,boom(),.3))
tick=lambda s,g=.04,f=1700:cue(fx,s,ping(f)[:int(.06*SR)],g)
def chord(s,F,g=.07,st=.09):
    for i,f in enumerate(F): cue(fx,s+i*st,ping(f),g)
if 'sfx' in O:  # day reels: overlay.json lists [scene second, kind, gain] per scene
    sw=lambda d,lo,wd:noise(d,lo,wd)*np.sin(np.pi*np.linspace(0,1,int(d*SR)))
    K={'boom':lambda s,g:cue(fx,s,boom(),.7*g),'pop':lambda s,g:(cue(fx,s,plop(330),.34*g),cue(fx,s+.02,ping(720),.10*g)),'whoosh':lambda s,g:cue(fx,s-.12,wh(.45),.24*g),'crack':lambda s,g:crack(s,.25*g),'slash':lambda s,g:slash(s),
       'tick':lambda s,g:tick(s,.05*g,1700),'ticks':lambda s,g:[tick(s+i*.08,.05*g,1500 if i%2 else 1900) for i in range(12)],'chord':lambda s,g:chord(s,(523,659,784),.10*g),'ding':lambda s,g:cue(fx,s,ping(1046),.13*g),'paper':lambda s,g:cue(fx,s,sw(.4,12.4,.8),.17*g),
       'fizz':lambda s,g:fizz(s,2,.15*g),'alarm':lambda s,g:[cue(fx,s+i*.7,ping(300)-.4*ping(250),.13*g) for i in range(2)],'heart':lambda s,g:heart(s,s+1.9,.9,.38*g),'scan':lambda s,g:cue(fx,s,np.sin(2*np.pi*(260*z_(1.1)+330*z_(1.1)**2))*np.sin(np.pi*np.linspace(0,1,len(z_(1.1)))),.05*g),
       'horn':lambda s,g:cue(fx,s,(np.sign(np.sin(2*np.pi*415*z_(.28)))+np.sign(np.sin(2*np.pi*523*z_(.28))))*np.minimum(1,np.minimum(z_(.28)/.02,(.28-z_(.28))/.04)),.035*g),'coin':lambda s,g:[cue(fx,s+i*.07,ping(1500+180*i),.06*g) for i in range(4)]}
    for k in OA:
        for c in O['sfx'].get(k,[]): K[c[1]](OA[k]+c[0],c[2] if len(c)>2 else 1)
else:
    s=A('hook'); cue(fx,s,wh(.6),.25); cue(fx,s+.55,plop(260),.5); cue(fx,s+.57,boom(),.7); slash(s+2.35); slash(s+2.47); fizz(s+3,2,.16)
    s=A('shock'); [crack(s+.3+i*.2+rng.uniform(0,.08)) for i in range(16)]; cue(fx,s+1.0,ping(880),.1); cue(fx,s+3.55,boom(),.75); heart(s+3.9,s+5,.6,.35)
    s=A('city')
    for i,c in enumerate((.35,1.15,2.15,2.95,3.85)): cue(fx,s+c-.12,wh(.22),.16); cue(fx,s+c,plop(330+40*i),.3); cue(fx,s+c+.02,ping(620+90*i),.13)
    cue(fx,s+4.7,boom(),.6)
    s=A('paper'); cue(fx,s+.2,noise(.5,12.4,.8)*np.sin(np.pi*np.linspace(0,1,int(.5*SR))),.16); cue(fx,s+1.25,noise(1.1,12.9,.5)*np.sin(np.pi*np.linspace(0,1,int(1.1*SR)))**.5,.12); cue(fx,s+2.72,boom(),.8); chord(s+2.75,(523,784),.12)
    for i in range(9): cue(fx,s+3.25+.11*i,plop(230+18*i),.2)
    s=A('villain'); slash(s+.75); cue(fx,s+2.2,boom(),.6); [tick(s+2.35+i*.077,.05,2400) for i in range(20)]
    s=A('sugar'); cue(fx,s+.6,ping(1480)+.5*ping(2210),.16); cue(fx,s+.6,boom(),.3); cue(fx,s+1.47,plop(150),.4); crack(s+1.5,.25)
    for i in range(60): tick(s+1.9+i*.055+rng.uniform(0,.04),.018,rng.uniform(2600,4600))
    [tick(s+2.8+i*.14,.05,1500 if i%2 else 1900) for i in range(20)]; chord(s+5.6,(1046,1318),.14); fizz(s+3.6,4.3,.15)
    s=A('attack'); fizz(s,7.9,.16); [tick(s+.5+i*.1,.04,1500 if i%2 else 1900) for i in range(60)]; [crack(s+1+i*.42,.2) for i in range(13)]; cue(fx,s+6.4,boom(),.6); cue(fx,s+5.3,ping(300)-.4*ping(250),.14)
    s=A('pain'); heart(s+.1,s+1,.8,.28); cue(fx,s+1.15,boom(),.85); heart(s+1.5,s+8,.898,.42); [tick(s+3.3+i*.5,.05,1200) for i in range(9)]
    s=A('clove'); [cue(fx,s+c,plop(300+60*i),.35) for i,c in enumerate((.95,1.37,1.79))]; chord(s+1.2,(440,554,659),.06,.05); cue(fx,s+2.3,noise(.4,12.2,.8)*np.sin(np.pi*np.linspace(0,1,int(.4*SR))),.24); slash(s+4.0); slash(s+4.22)
    s=A('truth'); [crack(s+.35+i*.15,.25) for i in range(10)]; cue(fx,s+2.13,boom(),1.0); cue(fx,s+2.13,noise(.2,9.5,1.2)*np.exp(-z_(.2)*30),.5); chord(s+5.25,(660,880),.1)
    s=A('cta')
    for c in (.85,2.6,4.4): chord(s+c,(784,1046),.13,.07)
    for i in range(22): cue(fx,s+.1+i*.31,noise(.26,12.7,.6)*np.sin(np.pi*np.linspace(0,1,int(.26*SR))),.05)
    cue(fx,s+7.15,plop(300),.4); cue(fx,s+7.17,boom(),.4); tick(s+8.55,.3,900); chord(s+8.6,(523,659,784,1046),.12,.08)
if VO: # voice on top, music and effects step back while it speaks
    v=np.frombuffer(subprocess.run(['ffmpeg','-loglevel','error','-i',VO,'-af','highpass=f=75,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120:makeup=1.5','-ar',str(SR),'-ac','1','-f','f32le','-'],capture_output=True,check=True).stdout,np.float32)[:N].astype(float); V_=np.zeros(N); V_[:len(v)]=v
    k=int(.18*SR); e=np.sqrt(np.convolve(V_**2,np.ones(k)/k,'same')); g=1-.55*np.clip(e/.05,0,1); mu*=.62*g; fx*=.62*(1-.25*np.clip(e/.05,0,1)); m=np.tanh((mu*.62+fx)*1.05)*.8+V_/max(1e-6,np.abs(V_).max())*.95
else: m=np.tanh((mu*.62+fx)*1.05); m[-int(.5*SR):]*=np.linspace(1,0,int(.5*SR)); m/=max(1,np.abs(m).max()/.95)
with wave.open(f'{T}/mix.wav' if L=='hi' else f'{T}/mix_{L}.wav','wb') as w: w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((m*32767).astype('<i2').tobytes())
W=f'{T}/mix.wav' if L=='hi' else f'{T}/mix_{L}.wav'
if 'check' in sys.argv: print('\n'.join(script)); sys.exit()
FPS=round(len([f for f in os.listdir(f'{T}/frames') if f.endswith('.jpg')])/D); _n=round(D*FPS); _m=[i for i in range(_n) if not os.path.exists(f'{T}/frames/{i:05d}.jpg')]; assert not _m,f'{len(_m)} frames missing from {_m[0]}'; MB="tmix=frames=2:weights='1 2'," if FPS>=50 else ''; print('fps',FPS)
def enc(name,sub):
    out=f'{T}/{name}.mp4'
    subprocess.run(['ffmpeg','-y','-loglevel','error','-framerate',str(FPS),'-i',f'{T}/frames/%05d.jpg','-i',W,'-filter_complex',f"[0]{MB}{sub}scale=out_range=tv,format=yuv420p[v]",'-map','[v]','-map','1:a','-af','loudnorm=I='+('-14' if VO else '-20')+':TP=-1.5','-ar','48000','-c:v','libx264','-crf','20','-maxrate','5200k','-bufsize','10M','-preset','fast','-c:a','aac','-b:a','160k','-t',str(D),'-movflags','+faststart',out],check=True); print(out,os.path.getsize(out)//1000,'KB')
enc(sys.argv[2] if len(sys.argv)>2 else 'final',f'ass={T}/{L}.ass:fontsdir=fonts,')
