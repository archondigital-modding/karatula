import cv2,numpy as np
b=cv2.imread('meshy/boy_big_nohand.png'); a=cv2.imread('meshy/boy_v2_raw.img').astype(np.float32); c=b[84:1456,120:2644].astype(np.float32)            # inside the painted wooden frame
s=1.05; c=cv2.resize(c,None,fx=s/2,fy=s*.48,interpolation=cv2.INTER_AREA); h,w=c.shape[:2]
base=np.median(np.concatenate([a[60:120,80:240].reshape(-1,3),a[60:120,1180:1300].reshape(-1,3)]),0)
r=np.random.default_rng(4); n=sum(cv2.resize(r.normal(size=(k,2*k)).astype(np.float32),(2048,1024),interpolation=cv2.INTER_CUBIC)*q for k,q in((5,2.2),(18,1.4),(256,1.2),(1024,1.5)))
o=np.zeros((1024,2048,3),np.float32)+base+n[...,None]
yy,xx=np.mgrid[0:h,0:w]; d=np.minimum.reduce([xx,w-1-xx,yy*4,h-1-yy]).astype(np.float32); m=np.clip((d-4)/70,0,1); m=(m*m*(3-2*m))[...,None]
X,Y=1010-round((670-60)*s),62-round((66-42)*s*.96); print(X,Y,w,h)
y0=max(0,Y); cy=y0-Y; o[y0:Y+h,X:X+w]=o[y0:Y+h,X:X+w]*(1-m[cy:])+c[cy:]*m[cy:]
cv2.imwrite('art/boy.png',o.clip(0,255).astype(np.uint8))
