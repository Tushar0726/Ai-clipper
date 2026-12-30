# python3 mkday.py <topic> : builds timeline.json + overlay.json from <topic>/plan.json {tl:[[scene,sec]], cap:{scene:"WORD WORD | *BIG"}, sfx:{scene:[[t,kind,gain]]}, dis, lang}
import json,sys
T=sys.argv[1]; P=json.load(open(f'{T}/plan.json')); TL=P['tl']; a=0; cap={}; assert abs(sum(d for _,d in TL)-84)<1e-6,sum(d for _,d in TL)
N=dict(b='boom',p='pop',c='crack',h='heart',a='alarm',t='ticks',d='ding',f='fizz',s='scan',u='paper',o='chord',k='tick',n='coin',r='horn')
for k,d in TL:
    w=P['cap'][k].split(); n=sum(x!='|' for x in w); sp=min(d-1.1,2.2); i=0; o=[]
    for x in w:
        if x=='|': o.append(x)
        else: o.append(f'{x}:{a+.35+sp*i/n:.2f}'); i+=1
    cap[k]=' '.join(o); a+=d
sfx={k:[[x[0],N[x[1]],*x[2:]] for x in v] for k,v in P['sfx'].items()}; assert set(sfx)<=set(cap)
json.dump(dict(all=TL,old=TL,warp={}),open(f'{T}/timeline.json','w'))
json.dump(dict(lang=P.get('lang','hi'),disclaimer=P['dis'],scenes={k:['',''] for k,_ in TL},captions=cap,sfx=sfx,cuts=False),open(f'{T}/overlay.json','w'),ensure_ascii=False,indent=1)
