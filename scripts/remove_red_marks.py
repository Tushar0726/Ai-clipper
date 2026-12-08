import cv2, numpy as np, time, sys
im=cv2.imread(sys.argv[1])
hsv=cv2.cvtColor(im,cv2.COLOR_BGR2HSV)
b,g,r=[im[...,i].astype(int) for i in range(3)]
m=((r-g>55)&(r-b>45)&(r>110)&(hsv[...,1]>120)&((hsv[...,0]<8)|(hsv[...,0]>170)))
m=m.astype(np.uint8)*255
m=cv2.dilate(m,np.ones((3,3),np.uint8),iterations=1)
w=(im.min(axis=2)>235).astype(np.uint8)*255
w=cv2.dilate(w,np.ones((3,3),np.uint8),iterations=2)
m=cv2.bitwise_or(m,w)
cv2.imwrite('mask.png',m)
t=time.time()
dst=np.zeros_like(im)
cv2.xphoto.inpaint(im,255-m,dst,cv2.xphoto.INPAINT_FSR_BEST)
print(time.time()-t)
cv2.imwrite(sys.argv[2],dst)
