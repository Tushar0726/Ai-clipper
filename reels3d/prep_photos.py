# python3 prep_photos.py <workdir with depth/ and mdl/> <topic> <scene numbers> : split photos into plate, background, depth, sprites, "before" plates
import cv2,numpy as np,json,sys,os,onnxruntime as o
Wk,T=sys.argv[1:3]; S=json.load(open(f'{T}/cut.json')); K=2.4; OUT=f'{T}/asset'; os.makedirs(OUT,exist_ok=True); H,W=2048,1152
so=o.SessionOptions(); so.intra_op_num_threads=2; L=o.InferenceSession(f'{Wk}/mdl/lama.onnx',so)
def lama(im,m): # 512 crop, any size in
    h,w=im.shape[:2]; a=cv2.resize(im,(512,512),interpolation=3)[:,:,::-1].astype(np.float32)/255; b=(cv2.resize(m,(512,512))>20).astype(np.float32)
    r=L.run(None,{'image':a.transpose(2,0,1)[None],'mask':b[None,None]})[0][0].transpose(1,2,0); r=r*(255 if r.max()<=2 else 1); return cv2.resize(np.clip(r,0,255).astype(np.uint8)[:,:,::-1],(w,h),interpolation=2)
def fill(im,m,pad=1.1):
    ys,xs=np.where(m>20); cx,cy=(xs.min()+xs.max())//2,(ys.min()+ys.max())//2; r=int(max(np.ptp(xs),np.ptp(ys))*(.5+.5*pad))+40; r=min(r,W//2); cx=int(np.clip(cx,r,W-r)); cy=int(np.clip(cy,r,H-r)); s=np.s_[cy-r:cy+r,cx-r:cx+r]
    f=lama(im[s],m[s]); a=cv2.GaussianBlur(m[s],(0,0),4)[...,None]/255.; a=np.clip(a*1.3,0,1); im=im.copy(); im[s]=(im[s]*(1-a)+f*a).astype(np.uint8); return im
def ell(c,g=1): m=np.zeros((H,W),np.uint8); cv2.ellipse(m,(int(c[0]*K),int(c[1]*K)),(int(c[2]*K*g),int((c[3] if len(c)>3 else c[2])*K*g)),0,0,360,255,-1); return m
def poly(p): m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[(np.array(p)*K).astype(np.int32)],255); return m
def tube(p,r0,r1):
    m=np.zeros((H,W),np.uint8); q=np.array(p,float)*K; n=len(q)-1
    for i in range(n*30): t=i/30; k=int(t); f=t-k; c=q[k]*(1-f)+q[k+1]*f; cv2.circle(m,(int(c[0]),int(c[1])),int((r0+(r1-r0)*t/n)*K),255,-1)
    return m
def cut(im,m): # refine a rough region to the object inside it
    ys,xs=np.where(m>0); y0,y1,x0,x1=max(ys.min()-30,0),min(ys.max()+30,H),max(xs.min()-30,0),min(xs.max()+30,W); c=im[y0:y1,x0:x1]; mm=m[y0:y1,x0:x1]; g=np.where(mm>0,3,0).astype(np.uint8); core=cv2.erode(mm,np.ones((3,3)),iterations=int(min(np.ptp(xs),np.ptp(ys))*.28)); g[core>0]=1
    cv2.grabCut(c,g,None,np.zeros((1,65)),np.zeros((1,65)),6,cv2.GC_INIT_WITH_MASK); r=((g==1)|(g==3)).astype(np.uint8)*255; r=cv2.morphologyEx(r,cv2.MORPH_OPEN,np.ones((3,3))); r=cv2.erode(r,np.ones((3,3))); out=np.zeros((H,W),np.uint8); out[y0:y1,x0:x1]=r; return out
for n in sys.argv[3:]:
    im=cv2.imread(f'{T}/photos/scene-{n}.jpg'); D=cv2.resize(cv2.imread(f'{Wk}/depth3/{n}.png',-1).astype(np.float32)/65535,(W,H),interpolation=2); c=S[n]; pl=im.copy(); er=np.zeros((H,W),np.uint8); meta=[]
    for i,(nm,kind,*a) in enumerate(c.get('sprites',[])):
        if kind=='ball': a=a[0]; m=cv2.GaussianBlur(ell(a),(0,0),5); e=ell(a,1.12)
        elif kind=='cut': a=a[0]; m=cv2.GaussianBlur(cut(im,ell(a)),(0,0),1.1); e=cv2.dilate(m,np.ones((3,3)),iterations=9)
        elif kind=='poly': a=a[0]; m=cv2.GaussianBlur(cut(im,poly(a)),(0,0),1.3); e=cv2.dilate(m,np.ones((3,3)),iterations=10)
        elif kind=='mask': a=a[0]; m=cv2.GaussianBlur(cv2.erode(poly(a),np.ones((3,3))),(0,0),1.6); e=cv2.dilate(poly(a),np.ones((3,3)),iterations=10)
        elif kind=='tube': t=tube(*a); m=cv2.GaussianBlur(t,(0,0),2.2); e=cv2.dilate(t,np.ones((3,3)),iterations=9)
        if (m>40).sum()<150: print(n,nm,'EMPTY'); continue
        ys,xs=np.where(m>4); y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1; cv2.imwrite(f'{OUT}/{n}_{nm}.png',np.dstack([im[y0:y1,x0:x1],m[y0:y1,x0:x1]])); meta.append(dict(n=nm,x=int(x0),y=int(y0),w=int(x1-x0),h=int(y1-y0),d=round(float(np.median(D[m>128])),3)))
        pl=fill(pl,e); er=np.maximum(er,e)
    for p in c.get('erase',[]): e=cv2.dilate(tube(*p[1:]) if p[0]=='tube' else poly(p[1]) if p[0]=='poly' else ell(p[1]),np.ones((3,3))); pl=fill(pl,e); er=np.maximum(er,e)
    if 'page' in c: # printed sheet [4 corners], [first row to rebuild, source rows]: flatten, repeat clean text rows where the hand was, put back
        cr,(v0,s0,s1)=c['page']; pw,ph=1000,1600; A=cv2.getPerspectiveTransform(np.float32(cr)*K,np.float32([[0,0],[pw,0],[pw,ph],[0,ph]])); F=cv2.warpPerspective(pl,A,(pw,ph),flags=cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REPLICATE); G=F.copy(); y=int(v0*ph); a,b=int(s0*ph),int(s1*ph)
        while y<int(.955*ph): n_=min(b-a,int(.955*ph)-y); G[y:y+n_]=F[a:a+n_]; y+=n_
        pap=np.median(F[int(.24*ph):int(.26*ph),20:60].reshape(-1,3),0); G[int(.955*ph):]=pap; m=np.zeros((ph,pw),np.uint8); m[int(v0*ph):,125:]=255; m=cv2.GaussianBlur(m,(0,0),3)
        B=np.linalg.inv(A); Q=cv2.warpPerspective(G,B,(W,H),flags=cv2.INTER_AREA,borderMode=cv2.BORDER_REPLICATE); a=cv2.GaussianBlur(cv2.warpPerspective(m,B,(W,H)),(0,0),1.2)[...,None]/255.; pl=(pl*(1-a)+Q*a).astype(np.uint8)
    if er.any(): q=cv2.inpaint((cv2.resize(D,(288,512))*255).astype(np.uint8),(cv2.resize(cv2.dilate(er,np.ones((9,9))),(288,512))>10).astype(np.uint8),4,cv2.INPAINT_TELEA); a=cv2.GaussianBlur(cv2.dilate(er,np.ones((15,15))),(0,0),4)/255.; D=D*(1-a)+cv2.resize(q.astype(np.float32)/255,(W,H))*a
    cv2.imwrite(f'{OUT}/{n}_plate.jpg',pl,[1,95])
    if 'before' in c: b=c['before']; e=poly(b[1]) if b[0]=='poly' else ell(b[1]); cv2.imwrite(f'{OUT}/{n}_mask.png',cv2.GaussianBlur(cv2.dilate(e,np.ones((15,15))),(0,0),6)); q=pl; q=fill(q,e,b[2] if len(b)>2 else .8); cv2.imwrite(f'{OUT}/{n}_before.jpg',q,[1,95])
    th=c.get('fg',.2); fg=np.clip((cv2.GaussianBlur(D,(0,0),1.5)-th)/.05+.5,0,1); dm=(cv2.dilate((fg>.02).astype(np.uint8)*255,np.ones((5,5)),iterations=12)); bg=lama(pl,dm); a=cv2.GaussianBlur(dm,(0,0),5)[...,None]/255.; bg=(pl*(1-a)+bg*a).astype(np.uint8); cv2.imwrite(f'{OUT}/{n}_bg.jpg',bg,[1,92])
    q=cv2.inpaint((cv2.resize(D,(288,512))*255).astype(np.uint8),(cv2.resize(dm,(288,512))>10).astype(np.uint8),4,cv2.INPAINT_TELEA); a=cv2.GaussianBlur(dm,(0,0),5)/255.; bd=np.minimum(D*(1-a)+cv2.resize(q.astype(np.float32)/255,(W,H))*a,th)
    # foreground depth is carried outwards from the inside of the object, so silhouettes stay clean
    fd=cv2.resize(D,(288,512)); k=(cv2.erode(cv2.resize((fg>.98).astype(np.uint8),(288,512)),np.ones((3,3)))>0).astype(np.uint8)
    _,lb=cv2.distanceTransformWithLabels(1-k,cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL); v=np.zeros(lb.max()+1,np.float32); v[lb[k>0]]=fd[k>0]; ex=cv2.GaussianBlur(np.where(k>0,fd,v[lb]).astype(np.float32),(0,0),1.6)
    cv2.imwrite(f'{OUT}/{n}_d.png',np.dstack([(cv2.GaussianBlur(bd,(0,0),3)*255),(cv2.resize(ex,(W,H),interpolation=2)*255),(fg*255)]).clip(0,255).astype(np.uint8))
    # surface normals from the float depth (the 8-bit map would show contour lines)
    q=cv2.GaussianBlur(cv2.resize(D,(576,1024),interpolation=3).astype(np.float32),(0,0),3.2); gx=cv2.Sobel(q,cv2.CV_32F,1,0,ksize=3)/8; gy=cv2.Sobel(q,cv2.CV_32F,0,1,ksize=3)/8; N=np.dstack([-gx,gy,np.full_like(q,.014)]); N/=np.linalg.norm(N,axis=2,keepdims=True); cv2.imwrite(f'{OUT}/{n}_n.png',((N[:,:,::-1]*.5+.5)*255+np.random.default_rng(1).uniform(-.5,.5,N.shape)).round().clip(0,255).astype(np.uint8))
    json.dump(meta,open(f'{OUT}/{n}.json','w')); print(n,len(meta),end=' ',flush=True); import subprocess; subprocess.run([sys.executable,"solid.py",T,n],check=True)
