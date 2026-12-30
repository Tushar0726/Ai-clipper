# python3 check_cut.py <topic> : finds places where foreground over background no longer looks like the photo (lost hands, holes)
import cv2,numpy as np,sys,os
T=sys.argv[1]; A=f'{T}/asset'
for i in range(1,12):
    n=f'{i:02d}'
    if not os.path.exists(f'{A}/{n}_plate.jpg'): continue
    p=cv2.resize(cv2.imread(f'{A}/{n}_plate.jpg'),(576,1024),interpolation=cv2.INTER_AREA).astype(np.float32); b=cv2.resize(cv2.imread(f'{A}/{n}_bg.jpg'),(576,1024),interpolation=cv2.INTER_AREA).astype(np.float32)
    a=cv2.resize(cv2.imread(f'{A}/{n}_d.png'),(576,1024),interpolation=cv2.INTER_AREA)[...,2:].astype(np.float32)/255
    d=np.abs(p-(p*a+b*(1-a))).max(2); m=(cv2.GaussianBlur(d,(0,0),2)>22).astype(np.uint8); k,_,st,ce=cv2.connectedComponentsWithStats(m)
    for q in range(1,k):
        if st[q,4]>180: print(f'{T} {n}: area {st[q,4]} at x={ce[q][0]/1.2:.0f} y={ce[q][1]/1.2:.0f} size {st[q,2]/1.2:.0f}x{st[q,3]/1.2:.0f}')
