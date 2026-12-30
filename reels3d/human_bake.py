# python3 -I human_bake.py : builds human/<name>.{json,bin} + textures from MakeHuman's CC0 character data (own reader; see human/LICENSE-MakeHuman-CC0.txt)
import gzip,json,struct,sys,os
import numpy as np
from PIL import Image
A=os.environ.get('MHDATA','/tmp/claude-0/s/534218931639/scratchpad/hm/ara3d-data/assets')+'/'; OUT=os.path.dirname(os.path.abspath(__file__))+'/human/'
TY=dict(Uint32Array='<u4',Uint16Array='<u2',Uint8Array='u1',Int16Array='<i2',Int8Array='i1',Float32Array='<f4',Int32Array='<i4')
def load(f):
    b=gzip.decompress(open(A+f,'rb').read()); n=struct.unpack_from('<I',b,4)[0]; j=json.loads(b[8:8+n]); o=8+n; o+=(-o)%4
    return j['meta'],{a['name']:np.frombuffer(b,TY[a['type']],a['length'],o+a['offset']) for a in j['arrays']}
bm,ba=load('base.pack'); P0=ba['positions'].reshape(-1,3).astype(float); NV=len(P0)
packs={f:load(f) for f in ('targets.pack','web/targets/expression-units.pack')}
def target(name):
    for m,a in packs.values():
        if name in m['targets']:
            o,n,s=m['targets'][name]; q=slice(o,o+n); i=np.cumsum(a['idx'][q].astype(int)); D=np.zeros((NV,3))
            for c,k in enumerate('xyz'):
                v=(a[k+'lo'][q].astype(np.uint16)|(a[k+'hi'][q].astype(np.uint16)<<8)); D[i,c]=np.cumsum(v,dtype=np.uint16).astype(np.int16)*s
            return D
    raise KeyError(name)
CAT=json.load(open(A+'catalog.json'))
def item(kind,id): return next(x for x in CAT[kind] if x['id']==id)
EXPR=['mouth-open','mouth-corner-puller','mouth-depression','mouth-depression-retraction','mouth-retraction','mouth-upward-retraction','mouth-part-later','mouth-parling','mouth-elevation','mouth-pursing','eye-left-closure','eye-right-closure','eye-left-slit','eye-right-slit','eye-left-opened-up','eye-right-opened-up','eyebrows-left-down','eyebrows-right-down','eyebrows-left-inner-up','eyebrows-right-inner-up','eyebrows-left-up','eyebrows-right-up','nose-compression','nose-left-elevation','nose-right-elevation','neck-platysma']
def tri(sizes,fv,fu):
    T=[];U=[];o=0
    for n in sizes.tolist():
        for k in range(1,n-1): T+=[fv[o],fv[o+k],fv[o+k+1]]; U+=[fu[o],fu[o+k],fu[o+k+1]]
        o+=n
    return np.array(T),np.array(U)
def hairline(p,top): return top-np.interp(p[:,2],[-.3,0,.18,.26,.60,.64,.80,.86,1.08,1.2,1.4],[1.85,1.70,1.35,.95,.95,1.25,1.15,.80,.62,.50,.48])
def vnorm(pos,T):
    n=np.zeros_like(pos); a,b,c=pos[T[0::3]],pos[T[1::3]],pos[T[2::3]]; q=np.cross(b-a,c-a)
    for k in range(3): np.add.at(n,T[k::3],q)
    return n/(np.linalg.norm(n,axis=1)[:,None]+1e-9)
def tuck(pos,a):
    T,_=tri(a['faceSizes'],a['faceVerts'],a['faceUVs']); y=pos[:,1]; return pos-vnorm(pos,T)*(.10*np.clip((y-.6)/.3,0,1)*np.clip((5.6-y)/.8,0,1))[:,None]
def opn(y): f=lambda a,b:(lambda x:x*x*(3-2*x))(np.clip((y-a)/(b-a),0,1)); return .42+.40*f(1.2,5.0)+.35*f(4.6,6.0)
def lapels(jp,wt,put,parts,bi):
    # folded biker lapels running up into a standing collar, laid on the jacket surface
    V_=[];U_=[];I=[];W_=[]; F=jp[jp[:,2]>.1]; B=jp
    for sd in (1,-1):
        base=len(V_); nY,nX=40,9
        for a in range(nY):
            f=a/(nY-1); y=3.55+2.45*f; w=.78*np.sin(np.pi*min(1,f*1.02+.02))**.55*(.55+.45*f) if f<.5 else .78*(.55+.45*f)*(1-.12*(f-.5)/.5)
            for b in range(nX):
                g=b/(nX-1); x=sd*(float(opn(y))-.02+w*g); yy=y+.10*g*(f>.5); k=((F[:,0]-x)**2+(F[:,1]-yy)**2).argsort()[:6]; d=1/(((F[k,0]-x)**2+(F[k,1]-yy)**2)+.003); z=(F[k,2]*d).sum()/d.sum(); V_.append([x,yy,z+.05+.09*np.sin(np.pi*min(1,g*.9+.1))**.6]); U_.append([g,f]); i=((B-np.array([x,yy,z]))**2).sum(1).argmin(); W_.append(wt[i])
        for a in range(nY-1):
            for b in range(nX-1):
                q=base+a*nX+b; t=[q,q+1,q+nX,q+1,q+nX+1,q+nX]; I+=t if sd>0 else t[::-1]
    return np.array(V_),W_,np.array(I),np.array(U_)
def bake(name,sex,age,eth,muscle,weight,skins,eyes,brow,hair,outfit,shoes,extra={},style=None):
    P=P0.copy()
    for e,w in eth.items(): P+=w*target(f'macrodetails/{e}-{sex}-{age}')
    P+=target(f'macrodetails/universal-{sex}-{age}-{muscle}-{weight}')
    for t,w in extra.items(): P+=w*target(t)
    M={e:sum(w*target(f'expression/units/{k}/{e}') for k,w in eth.items()) for e in EXPR}
    jt={k:P[v].mean(0) for k,v in bm['joints'].items()}; bones=[dict(n=b['name'],p=b['parent'],h=jt[b['head']].round(4).tolist(),t=jt[b['tail']].round(4).tolist()) for b in bm['bones']]
    W=[dict(zip(ba['wBone'][a:b].tolist(),ba['wVal'][a:b].tolist())) for a,b in zip(ba['wOff'][:-1],ba['wOff'][1:])]
    buf=bytearray(); parts=[]; P0b=P[ba['regions']!=255].max(0)
    def put(x):
        x=np.ascontiguousarray(x); r=[len(buf),int(x.size)]; buf.extend(x.tobytes()); buf.extend(b'\0'*((-len(buf))%4)); return r
    def part(id,pos,wt,T,U,uv,mor,mat):
        key={};ix=[];src=[]
        for v,u in zip(T.tolist(),U.tolist()):
            k=(v,u)
            if k not in key: key[k]=len(src); src.append(k)
            ix.append(key[k])
        s=np.array(src); v,u=s[:,0],s[:,1]; sk=np.zeros((len(v),4),np.uint8); sw=np.zeros((len(v),4),np.float32)
        for q,i in enumerate(v):
            r=sorted(wt[i].items(),key=lambda z:-z[1])[:4]; t=sum(z[1] for z in r) or 1
            for c,(b,w) in enumerate(r): sk[q,c]=b; sw[q,c]=w/t
        fn=np.zeros_like(pos); a,b,c=pos[T[0::3]],pos[T[1::3]],pos[T[2::3]]; n=np.cross(b-a,c-a)
        for k in range(3): np.add.at(fn,T[k::3],n)
        fn/=np.linalg.norm(fn,axis=1)[:,None]+1e-9
        d=dict(id=id,mat=mat,pos=put(pos[v].astype('<f4')),nor=put(fn[v].astype('<f4')),uv=put(uv[u].astype('<f4')),idx=put(np.array(ix,'<u4')),ski=put(sk),skw=put(sw.astype('<f4')),mor={})
        for e,m in mor.items():
            if np.abs(m[v]).max()>1e-4: d['mor'][e]=put(m[v].astype('<f4'))
        if id=='body': top=P0b[1]; d['sc']=put(np.clip((pos[v][:,1]-hairline(pos[v],top)+.03)/.14,0,1).astype('<f4'))
        parts.append(d); print('  ',id,len(v),'verts',len(ix)//3,'tris',len(d['mor']),'shapes')
    hide=np.zeros(NV,bool); tt=im0=None
    def tex(im,fn,size=None,q=90):
        if size: im=im.resize((size,size),Image.LANCZOS)
        im.save(OUT+fn) if fn.endswith('png') else im.convert('RGB').save(OUT+fn,quality=q); return fn
    def proxy(kind,id,label,push=0):
        c=item(kind,id) if kind not in ('eyeMesh','tongue') else dict(file=CAT['eyeMesh']) if kind=='eyeMesh' else CAT['tongue']
        m,a=load(c['file']); r=a['refs'].reshape(-1,3); w=a['weights'].reshape(-1,3).astype(float); off=a['offsets'].reshape(-1,3)
        s=np.array([abs(P[i][k]-P[j][k])/d for k,(i,j,d) in enumerate(m['scale'])]); f=lambda X:(X[r]*w[...,None]).sum(1); pos=f(P)+off*s
        if label=='outfit' and id=='male_casualsuit06': pos=tuck(pos,a)
        wt=[]
        for q in range(len(r)):
            z={}
            for i,ww in zip(r[q],w[q]):
                for b,v in W[i].items(): z[b]=z.get(b,0)+v*max(0,ww)
            wt.append(z or {bm_i['head']:1})
        for k in a:
            if k.lower().startswith('del') or k=='hidden': hide[a[k]]=True
        T,U=tri(a['faceSizes'],a['faceVerts'],a['faceUVs']); mt=dict(c.get('material') or m.get('material') or {}); return label,pos,wt,T,U,a['uvs'].reshape(-1,2),{e:f(d) for e,d in M.items()},mt,sorted(a)
    bm_i={b['name']:i for i,b in enumerate(bm['bones'])}; Q=[proxy('eyeMesh',None,'eyes'),proxy('eyebrows',brow,'brows'),proxy('eyelashes','eyelashes01','lashes'),proxy('teeth','teeth_base','teeth'),proxy('tongue',None,'tongue')]+([proxy('hair',hair,'hair')] if hair else [])
    if outfit: Q+=[proxy('outfits',outfit,'outfit')]
    if shoes: Q+=[proxy('shoes',shoes,'shoes')]
    # body faces: one id per polygon, helpers dropped
    fv,fu=ba['faceVerts'].reshape(-1,4),ba['faceUVs'].reshape(-1,4); vis=(ba['regions'][fv]!=255).all(1); ok=~hide[fv].all(1)&vis; hv_,hu_=fv[hide[fv].all(1)&vis],fu[hide[fv].all(1)&vis]; fv,fu=fv[ok],fu[ok]
    T=fv[:,[0,1,2,0,2,3]].ravel(); U=fu[:,[0,1,2,0,2,3]].ravel()
    im=None; t=0
    for s,w in skins.items(): x=np.asarray(Image.open(A+'textures/'+f'skin_{s}'+('' if style else '_bare')+'.jpg').convert('RGB').resize((2048,2048),Image.LANCZOS)).astype(float); im=w*x if im is None else im+w*x; t+=w
    TX=(im/t); uvb=ba['uvs'].reshape(-1,2); cc=uvb[U.reshape(-1,3)].mean(1); px=TX[((1-cc[:,1])*2047).astype(int).clip(0,2047),(cc[:,0]*2047).astype(int).clip(0,2047)]
    topy=P[ba['regions']!=255][:,1].max(); tc=P[T.reshape(-1,3)].mean(1); inn=(px[:,0]-px[:,1]>85)&(tc[:,1]>topy-2.4)&~((cc[:,0]>.78)&(cc[:,1]>.35)&(cc[:,1]<.70))
    # inner cheeks and throat: own part, pulled inwards so they never cut through the skin
    TI,UI=T.reshape(-1,3)[inn].ravel(),U.reshape(-1,3)[inn].ravel(); T,U=T.reshape(-1,3)[~inn].ravel(),U.reshape(-1,3)[~inn].ravel(); PI_=P.copy(); print('   inner mouth',inn.sum(),P[TI].min(0).round(2),P[TI].max(0).round(2),px[inn].mean(0).round())
    edge=np.isin(np.arange(NV),np.intersect1d(T,TI)); PI_[:,0]*=np.where(edge,1,.70); part('inner',PI_,W,TI,UI,uvb,M,dict(kind='inner'))
    if len(hv_): part('under',P,W,hv_[:,[0,1,2,0,2,3]].ravel(),hu_[:,[0,1,2,0,2,3]].ravel(),uvb,{},dict(kind='under',map=name+'_skin.jpg'))
    part('body',P,W,T,U,uvb,M,dict(map=tex(Image.fromarray((im/t).clip(0,255).astype(np.uint8)),name+'_skin.jpg'),kind='skin'))
    for label,pos,wt,T,U,uv,mor,mt,names in Q:
        f=f'eyes_{eyes}.png' if label=='eyes' else mt['diffuse']; I=Image.open(A+'textures/'+f); 
        if 'casualsuit06' in f: I=I.convert('RGB').copy(); q=np.asarray(I).copy(); hh=q.shape[0]; z=q[:int(hh*.43)]; ref=np.median(z.reshape(-1,3),0); ld=(np.abs(z.astype(int)-ref).max(2)>16); z[ld]=ref; I=Image.fromarray(q)
        I=I.convert('RGBA') if I.mode=='P' or 'transparency' in I.info else I; o=f'{label}_{os.path.splitext(f)[0]}.'+('png' if 'A' in I.getbands() else 'jpg')
        d=dict(kind=label,map=tex(I if 'A' in I.getbands() else I.convert('RGB'),o),rough=mt.get('roughness',.6),alpha=mt.get('alpha'))
        if mt.get('normal'): d['normal']=tex(Image.open(A+'textures/'+mt['normal']).convert('RGB'),f"{label}_{mt['normal']}")
        part(label,pos,wt,T,U,uv,mor,d)
    if style:
        label,pos,wt,T,U,uv,mor,mt,_=proxy('outfits','male_casualsuit01','jacket'); y=pos[T.reshape(-1,3)][:,:,1].max(1)>.55; T,U=T.reshape(-1,3)[y].ravel(),U.reshape(-1,3)[y].ravel()
        n=np.zeros_like(pos); a,b,c=pos[T[0::3]],pos[T[1::3]],pos[T[2::3]]; q=np.cross(b-a,c-a)
        for k in range(3): np.add.at(n,T[k::3],q)
        n/=np.linalg.norm(n,axis=1)[:,None]+1e-9
        E=np.concatenate([T.reshape(-1,3)[:,[0,1]],T.reshape(-1,3)[:,[1,2]],T.reshape(-1,3)[:,[2,0]]])
        for _ in range(6):  # smooth out shirt creases, leather is stiffer
            s=np.zeros_like(pos); c=np.zeros(len(pos)); np.add.at(s,E[:,0],pos[E[:,1]]); np.add.at(s,E[:,1],pos[E[:,0]]); np.add.at(c,E[:,0],1); np.add.at(c,E[:,1],1); k=c>0; pos=pos.copy(); pos[k]=pos[k]*.6+.4*s[k]/c[k][:,None]
        hem=np.clip((2.4-pos[:,1])/1.8,0,1)*(np.abs(pos[:,0])<2.3); jp=pos+vnorm(pos,T)*(.17+.14*hem)[:,None]
        part('jacket',jp,wt,T,U,uv,{},dict(kind='jacket')); lp,lw,li,lu=lapels(jp,wt,put,parts,bm_i); part('lapels',lp,lw,li,li,lu,{},dict(kind='lapel')); grow(P,W,ba,buf,put,parts,fv,fu,skins,bm_i)
    json.dump(dict(bones=bones,parts=parts),open(OUT+name+'.json','w')); open(OUT+name+'.bin','wb').write(buf); print(name,len(buf)//1024,'KB','height',round(float(np.ptp(P[ba['regions']!=255][:,1])),2))
def grow(P,W,ba,buf,put,parts,fv,fu,skins,bi,N=13000,S=13):
    rng=np.random.default_rng(4)
    top=P[ba['regions']!=255][:,1].max(); F=fv[P[fv][:,:,1].mean(1)>top-2.0]
    HF=fv[P[fv][:,:,1].mean(1)>top-3.6]; hv=np.unique(HF); n=np.zeros_like(P)
    for a_,b_,c_ in ((0,1,2),(0,2,3)):
        q=np.cross(P[HF[:,b_]]-P[HF[:,a_]],P[HF[:,c_]]-P[HF[:,a_]])
        for k in (a_,b_,c_): np.add.at(n,HF[:,k],q)
    n/=np.linalg.norm(n,axis=1)[:,None]+1e-9; HP,HN=P[hv],n[hv]
    A4=P[F]; ar=np.linalg.norm(np.cross(A4[:,1]-A4[:,0],A4[:,2]-A4[:,0]),axis=1)+np.linalg.norm(np.cross(A4[:,2]-A4[:,0],A4[:,3]-A4[:,0]),axis=1)
    cen=np.array([0,top-.95,.52]); hi=[0,0,1.35]
    M=N*9; pick=rng.choice(len(F),M,p=ar/ar.sum()); u,v=rng.random((2,M,1)); Q=A4[pick]; p=(1-u)*(1-v)*Q[:,0]+u*(1-v)*Q[:,1]+u*v*Q[:,2]+(1-u)*v*Q[:,3]
    line=hairline(p,top)
    ok=p[:,1]>line+rng.exponential(.03,M); keep=ok&(rng.random(M)<np.where(p[:,1]>top-.95,1,.62)); p=p[keep][:N]; N=len(p)
    def near(p):
        HF32=HP.astype('f4'); i=np.concatenate([(-2*x@HF32.T+(HF32**2).sum(1)[None]).argmin(1) for x in np.array_split(p.astype('f4'),6)]); return HP[i],HN[i]
    _,nn=near(p); sd=np.where(p[:,0]>=0,1.,-1.); T=np.clip((p[:,1]-(top-.95))/.6,0,1); front=np.clip((p[:,2]-cen[2])/(hi[2]-cen[2]),0,1)
    T=np.clip((p[:,1]-(top-.72))/.42,0,1)**.8; L=(.15+T*(.62+.42*front))*rng.uniform(.72,1.12,N); vol=.015+T*(.17+.17*front)
    # clumps
    K=430; ci=rng.choice(N,K,replace=False); cl=(-2*p@p[ci].T+(p[ci]**2).sum(1)[None]).argmin(1); same=np.ones(N)*(.25+.75*T); wave=rng.uniform(0,6.28,K)[cl]; j=rng.normal(0,1,(N,3))
    pts=[p]; dr=nn*(.25+.75*T)[:,None]+np.c_[.25*T,.35*T-.6*(1-T),.35*T*front-.45*(1-T)]; dr/=np.linalg.norm(dr,axis=1)[:,None]; NR=[nn]; amp=(.55+.35*rng.random(K)[cl])*T
    for k in range(1,S):
        s=k/(S-1); q,qn=near(p); up=np.c_[.62+.25*s+0*T,.55-1.35*s+0*T,np.where(front>.45,.50-1.0*s,-.45)]; dn=np.c_[.05*sd,-.8+0*T,-.55+0*T]; tgt=up*T[:,None]+dn*(1-T)[:,None]+.12*j*s
        a=wave+s*(5.5+1.2*np.sin(wave*3)); tgt+=np.c_[np.cos(a),.75*np.sin(a),np.sin(a+1.1)]*(amp*min(1,s*2.2))[:,None]
        tgt/=np.linalg.norm(tgt,axis=1)[:,None]+1e-6; m=.45; dr=dr*(1-m)+tgt*m; dr/=np.linalg.norm(dr,axis=1)[:,None]; p=p+dr*(L/(S-1))[:,None]; q,qn=near(p); h=.012+vol*np.sin(np.pi*min(.62,.10+s*.75))*(.75+.35*np.sin(wave*2.3))+.010*np.abs(j[:,0]); e=((p-q)*qn).sum(1); p=p+qn*np.clip(h-e,-.05*T*(s>.5),.2)[:,None]; pts.append(p); NR.append(qn)
    X=np.stack(pts,1); cg=X[ci][cl]+(X[:,:1]-X[ci][cl][:,:1])*.55; w=np.linspace(0,1,S)[None,:,None]**.9*.66*same[:,None,None]; X=X*(1-w)+cg*w; NR=np.stack(NR,1)
    tg=np.gradient(X,axis=1); tg/=np.linalg.norm(tg,axis=2)[:,:,None]+1e-9; out=X-cen; out/=np.linalg.norm(out,axis=2)[:,:,None]; sn=out*.6+NR*.4+j[:,None]*.13; sn-=tg*(sn*tg).sum(2)[:,:,None]; sn/=np.linalg.norm(sn,axis=2)[:,:,None]+1e-9
    wd=np.cross(tg,sn); th=(.0115*rng.uniform(.7,1.3,N))[:,None]*np.sin(np.pi*np.clip(np.linspace(.22,.97,S),0,1))[None]; a_,b_=X-wd*th[:,:,None],X+wd*th[:,:,None]
    pos=np.stack([a_,b_],2).reshape(-1,3); nor=np.repeat(sn.reshape(-1,3),2,0); uvh=np.stack([np.repeat(rng.random(N),S),np.tile(np.linspace(0,1,S),N)],1).repeat(2,0)
    o=(np.arange(N)[:,None]*S+np.arange(S-1)[None]).ravel()*2; ix=np.stack([o,o+1,o+2,o+1,o+3,o+2],1).ravel(); sk=np.zeros((len(pos),4),np.uint8); sk[:,0]=bi['head']; sw=np.zeros((len(pos),4),'<f4'); sw[:,0]=1
    parts.append(dict(id='strands',mat=dict(kind='strands'),pos=put(pos.astype('<f4')),nor=put(nor.astype('<f4')),uv=put(uvh.astype('<f4')),idx=put(ix.astype('<u4')),ski=put(sk),skw=put(sw),mor={})); print('   strands',N,'tris',len(ix)//3)
if __name__=='__main__':
    av=('averagemuscle','averageweight'); FACE={'macrodetails/proportions/male-young-averagemuscle-averageweight-idealproportions':.7,'head/head-fat-decr':.35,'head/head-oval':.25,'chin/chin-prominent-incr':.25,'chin/chin-width-decr':.10,'chin/chin-bones-incr':.35,'nose/nose-scale-horiz-decr':.25,'nose/nose-width2-decr':.15,'nose/nose-hump-decr':.2,'mouth/mouth-lowerlip-volume-incr':.2,'eyebrows/eyebrows-trans-down':.15}
    for s in 'lr': FACE.update({f'cheek/{s}-cheek-bones-incr':.40,f'cheek/{s}-cheek-inner-decr':.2,f'eyes/{s}-eye-scale-incr':.18,f'eyes/{s}-eye-bag-decr':.4})
    J=[('man','male','young',dict(caucasian=.85,asian=.15),*av,{'young_caucasian_male':1},'brown','eyebrow004',None,'male_casualsuit06','shoes01',FACE,'jacket')]
    for j in J: bake(*j)
