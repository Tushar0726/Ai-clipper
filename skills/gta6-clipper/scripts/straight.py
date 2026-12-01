import numpy as np, sys
from PIL import Image
im=Image.open('/root/stock/big16027817.jpg').convert('RGB'); W0,H0=im.size
top=np.polyfit([100,2100,3000,3600,4130],[795,740,705,680,645],2)
bot=np.polyfit([100,1000,2100,3000,3600,4130],[3239,3278,3375,3536,3662,3788],2)
xl,xr=0,W0
src=[(xl,np.polyval(top,xl)),(xr,np.polyval(top,xr)),(xr,np.polyval(bot,xr)),(xl,np.polyval(bot,xl))]
T,B=720,3520
dst=[(0,T),(W0,T),(W0,B),(0,B)]
def coeffs(dst,src):
    A=[];b=[]
    for (x,y),(X,Y) in zip(dst,src):
        A.append([x,y,1,0,0,0,-X*x,-X*y]);b.append(X)
        A.append([0,0,0,x,y,1,-Y*x,-Y*y]);b.append(Y)
    return np.linalg.solve(np.array(A,float),np.array(b,float))
c=coeffs(dst,src)
out=im.transform((W0,H0),Image.PERSPECTIVE,c.tolist(),Image.BICUBIC)
out.save('/root/desk/straight.jpg',quality=95)
np.save('/root/desk/straight_H.npy',c)
# transform the edge curves into the new image for later screen mapping
Hm=np.array([[c[0],c[1],c[2]],[c[3],c[4],c[5]],[c[6],c[7],1]])
inv=np.linalg.inv(Hm)
xs=np.linspace(0,W0,40)
def mapc(poly):
    pts=[]
    for x in xs:
        p=inv@np.array([x,np.polyval(poly,x),1]); pts.append((p[0]/p[2],p[1]/p[2]))
    return pts
import json; json.dump({"top":mapc(top),"bot":mapc(bot)},open('/root/desk/straight_edges.json','w'))
