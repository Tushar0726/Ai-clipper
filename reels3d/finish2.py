# python3 finish2.py <topic> <hi|en> [check] : word-timed captions + music + effects over frames/ (60 fps). No narration.
import json,sys,subprocess,os,wave
import numpy as np
T,L=sys.argv[1:3]; O=json.load(open(f'{T}/overlay.json')); SR=48000; SC=[];a=0
for k,d in json.load(open(f'{T}/timeline.json'))['all']: SC.append((k,a,d));a+=d
D=a; at={k:(s,d) for k,s,d in SC}
ts=lambda t:f'{int(t//3600)}:{int(t//60)%60:02d}:{max(0,t)%60:05.2f}'
ev=[];hits=[];script=[]
for k,s,d in SC:
    q=O['scenes'][k][L]; line=q[-2].split(); n=len(line); sp=min(d-.55,n/2.75); w0=[s+.2+sp*i/n for i in range(n)]  # estimated moment of each spoken word
    script.append(f'[{s} - {s+d} sec]\n'+'\n'.join(q[:-1])); end=s+d-.06 if k!='end' else D
    toks=[]
    for x in q[-1].split():
        if x=='|': toks.append(None); continue
        w,i=x.rsplit(':',1); st=w[0] if w[0] in '*#' else ''; toks.append((w[len(st):],st,w0[int(i)]))
    seen=[]; 
    for j,x in enumerate(toks):  # words that share a moment follow each other closely
        if x: t=max(x[2],seen[-1]+.13 if seen else 0); seen.append(t); toks[j]=(x[0],x[1],t)
    if any(x and x[1]=='#' for x in toks) or k=='hook': hits.append([x[2] for x in toks if x and x[1]][0])
    tx=[]
    for x in toks:
        if x is None: tx.append('\\N'); continue
        w,st,t=x; ms=int((t-s-.05)*1000); fs={'':120,'*':160,'#':225}[st]
        if '@' in w: fs=100
        tx.append(f'{{\\fs{fs}\\alpha&HFF&\\fscx60\\fscy60\\t({ms},{ms+1},\\alpha&H00&)\\t({ms},{ms+90},\\fscx112\\fscy112)\\t({ms+90},{ms+160},\\fscx100\\fscy100)}}{w} ')
    ev.append(f'Dialogue: 1,{ts(s+.05)},{ts(end)},Cap,,0,0,0,,'+''.join(tx).replace(' \\N','\\N').rstrip())
ev.append(f"Dialogue: 0,{ts(D-5)},{ts(D)},Dis,,0,0,0,,{O['disclaimer'][L]}")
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
for k,s,d in SC[1:]: add(fx,s-.27,wh(),.26)
for h in hits: add(fx,h,boom(),.38); add(fx,h,plop(),.12)
s=at['hook'][0]; add(fx,s,wh(.9),.2); add(fx,s+1.13,boom(),.6); add(fx,s+1.13,noise(1.4,12,.9)*np.exp(-2.6*z_(1.4)),.16)
s=at['food'][0]
for i in range(9): add(fx,s+.45+i*.13,plop(170+30*(i%4)),.16)
for i in range(26): add(fx,s+1.7+i*.05,ping(2300+rng.uniform(0,2200)),.022)
for i in range(14): add(fx,s+3.4+i*.1,plop(300+40*(i%5)),.05)
def fizz(s,d,g): # crackling bubbles
    x=noise(d,12.6,.6)*.35; 
    for _ in range(int(d*70)): i=rng.integers(0,len(x)-900); x[i:i+900]+=noise(900/SR,12.3,.5)[:900]*np.exp(-np.arange(900)/130)*rng.uniform(.2,1)
    e=np.minimum(1,np.minimum(np.linspace(0,d/.5,len(x)),np.linspace(d/.4,0,len(x)))); add(fx,s,x*e,g)
fizz(at['acid3'][0]+1.2,at['acid3'][1]-1.1,.13); fizz(at['attack'][0]+.1,at['attack'][1]-.1,.16)
for i in range(18): add(fx,at['acid3'][0]+.2+i*.19,ping(1500 if i%2 else 1900),.03)
for i in range(30): add(fx,at['attack'][0]+i*.2,noise(.02,12.2,.4)*np.exp(-z_(.02)*250),.10)
for i in range(9): add(fx,at['attack'][0]+[1.0,1.35,2.2,2.6,3.1,3.6,4.1,4.7,5.2][i],noise(.12,10.9,.8)*np.exp(-z_(.12)*38),.24)
def heart(a,c,step,g):
    t=a
    while t<c: add(fx,t,boom(),g); add(fx,t+.19,boom(),g*.65); t+=step
s,d=at['tunnel']; heart(s+.6,s+4.1,1.05,.26); add(fx,s+4.25,boom(),.6); heart(s+4.5,s+d,.7,.42); s,d=at['human']; heart(s,s+d,.898,.40); s,d=at['clove']; heart(s,s+1.9,.85,.3); add(fx,s+1.13,plop(300),.4); add(fx,s+1.9,sum(ping(f) for f in(440,554,659)),.05)
s,d=at['enamel']; add(fx,s+1.0,ping(880),.10)
for i,f in enumerate((660,830,990)): add(fx,s+3.65+i*.08,ping(f),.09)
add(fx,s+3.3,ping(310)+.6*boom()[:len(ping(1))],.2); add(fx,s+4.3,ping(196),.18)
s,d=at['stat']
for i in range(9): add(fx,s+.6+.22*i,plop(210),.17)
add(fx,s+2.9,ping(1046),.12)
s,d=at['end']
for i in range(17): add(fx,s+.2+i*.4,ping(700+60*(i%5)),.045)
for i,f in enumerate((262,330,392,523)): add(fx,s+.3+i*.25,ping(f),.07)
m=np.tanh((mu*.62+fx)*1.05); m[-int(.5*SR):]*=np.linspace(1,0,int(.5*SR)); m/=max(1,np.abs(m).max()/.95)
with wave.open(f'{T}/mix.wav' if L=='hi' else f'{T}/mix_{L}.wav','wb') as w: w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((m*32767).astype('<i2').tobytes())
W=f'{T}/mix.wav' if L=='hi' else f'{T}/mix_{L}.wav'
if 'check' in sys.argv: print('\n'.join(script)); sys.exit()
def enc(name,sub):
    out=f'{T}/{name}.mp4'
    subprocess.run(['ffmpeg','-y','-loglevel','error','-framerate','60','-i',f'{T}/frames/%05d.jpg','-i',W,'-filter_complex',f"[0]tmix=frames=2:weights='1 2',{sub}scale=out_range=tv,format=yuv420p[v]",'-map','[v]','-map','1:a','-af','loudnorm=I=-20:TP=-1.5','-ar','48000','-c:v','libx264','-crf','20','-maxrate','5200k','-bufsize','10M','-preset','fast','-c:a','aac','-b:a','160k','-t',str(D),'-movflags','+faststart',out],check=True); print(out,os.path.getsize(out)//1000,'KB')
enc(f'tooth_worm_{L}',f'ass={T}/{L}.ass:fontsdir=fonts,')
if L=='hi': enc('tooth_worm_clean','')
