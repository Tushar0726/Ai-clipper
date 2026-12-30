# python3 solid.py <topic> [NN ...] : foreground stays opaque wherever the inpainted background differs from the photo, so no part of the photo fades
import cv2,numpy as np,sys,os
A=f'{sys.argv[1]}/asset'
for n in sys.argv[2:] or [f'{i:02d}' for i in range(1,12)]:
    f=f'{A}/{n}_d.png'
    if not os.path.exists(f): continue
    p=cv2.imread(f'{A}/{n}_plate.jpg').astype(np.float32); b=cv2.imread(f'{A}/{n}_bg.jpg').astype(np.float32); d=cv2.imread(f); H,W=p.shape[:2]
    q=cv2.GaussianBlur(np.abs(p-b).max(2),(0,0),3); k=np.clip((q-7)/9,0,1); k=cv2.morphologyEx(k,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(25,25))); k=cv2.GaussianBlur(cv2.dilate(k,np.ones((5,5))),(0,0),2)
    k=cv2.resize(k,(d.shape[1],d.shape[0]),interpolation=cv2.INTER_AREA); d[...,2]=np.maximum(d[...,2],(k*255).clip(0,255)).astype(np.uint8); cv2.imwrite(f,d)
