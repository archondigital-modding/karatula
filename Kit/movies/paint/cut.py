import cv2,numpy as np
a=cv2.imread('meshy/sweldo.img'); h,w=a.shape[:2]; f=a.astype(int); b,g,r=f[...,0],f[...,1],f[...,2]
m=np.full((h,w),cv2.GC_PR_FGD,np.uint8); m[:int(.54*h)]=cv2.GC_BGD
hsv=cv2.cvtColor(a,cv2.COLOR_BGR2HSV); H,S,V=hsv[...,0].astype(int),hsv[...,1].astype(int),hsv[...,2].astype(int)
green=(H>62)&(H<92)&(S>120)&(V>60); blue=(H>98)&(H<116)&(S>130)
m[green]=cv2.GC_BGD; yy,xx=np.mgrid[0:h,0:w]
atm=(xx>815)&(xx<1180)&(yy<int(.86*h)); m[blue&atm]=cv2.GC_BGD
m[(H>15)&(H<62)&(V>150)&(S<150)&(yy<.62*h)&(xx>700)]=cv2.GC_PR_BGD
sk=(H<18)&(S>90)&(V>110)&(yy>.56*h); m[sk]=cv2.GC_FGD
m[(yy>.93*h)]=cv2.GC_FGD; m[(yy>.9*h)&green]=cv2.GC_PR_BGD
# banknotes, slot and machine front are not people
for x0,y0,x1,y1 in((640,270,745,415),(728,270,838,436),(1100,300,1232,449),(1232,300,1376,467),(895,440,1035,575)): m[y0:y1,x0:x1]=cv2.GC_BGD
m[428:468,628:672]=cv2.GC_FGD; m[blue&(yy>.55*h)&(((xx>880)&(xx<1012))|((xx>1140)&(xx<1190)))]=cv2.GC_BGD; m[430:560,826:842]=np.where(m[430:560,826:842]==1,1,cv2.GC_PR_BGD)
cv2.grabCut(a,m,None,np.zeros((1,65)),np.zeros((1,65)),4,cv2.GC_INIT_WITH_MASK)
k=((m==1)|(m==3)).astype(np.uint8); n,l,s,_=cv2.connectedComponentsWithStats(k); k=np.isin(l,[i for i in range(1,n) if s[i,4]>2500]).astype(np.uint8)
n,l,s,_=cv2.connectedComponentsWithStats(1-k); k[np.isin(l,[i for i in range(1,n) if s[i,4]<420])]=1; k=cv2.morphologyEx(k,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
cv2.imwrite('meshy/crowd_mask.png',k*255); v=a.copy(); v[k==0]=(255,0,255); cv2.imwrite('docs/m.jpg',v[380:]); cv2.imwrite('docs/m0.jpg',a[380:])
