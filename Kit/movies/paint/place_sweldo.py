"""Thank God It's Sweldo: machine and crowd as two layers, so every face stays clear of the strip."""
import cv2,numpy as np
W,H=2048,1024; a=cv2.imread('meshy/sweldo.img').astype(np.float32); k=cv2.imread('meshy/crowd_mask.png',0); h,w=k.shape
k[415:484,820:848]=0                                # stray line above her hair
kk=cv2.dilate(k,np.ones((13,13),np.uint8)); bg=a.copy(); yy,xx=np.mgrid[0:h,0:w].astype(np.float32); cx,cy=1000.,270.
r=np.random.default_rng(3); nz=lambda x,y:cv2.resize(r.normal(size=(int(h/y)+2,int(w/x)+2)).astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC)
z=a[330:430,20:560].reshape(-1,3); _,lab,cen=cv2.kmeans(z,2,None,(3,30,.5),4,cv2.KMEANS_PP_CENTERS); cen=cen[np.argsort(cen.sum(1))]
ang=np.arctan2(yy-cy,xx-cx)+nz(300,300)*.006; e=np.clip((np.sin(ang*13+.5)*np.hypot(xx-cx,yy-cy)/13)/3+.5,0,1)[...,None]
ray=(cen[0]*(1-e)+cen[1]*e)*(1+.035*nz(60,5)+.03*nz(200,90))[...,None]
low=np.maximum(cv2.GaussianBlur(cv2.dilate(kk,np.ones((7,7),np.uint8)).astype(np.float32)/255,(0,0),2.5),np.clip((yy-520)/30,0,1))[...,None]; bg=bg*(1-low)+ray*low
# the machine keeps its own paint down to the cash slot, then its front and side carry on to the ground
F=np.array([[(838,425),(1079,425),(1079,h),(834,h)]]); G=np.array([[(1079,425),(1178,425),(1178,h),(1079,h)]])
fc=np.median(a[545:575,1000:1060].reshape(-1,3),0); sc_=np.median(a[470:520,1095:1125].reshape(-1,3),0)
for P,c in((F,fc),(G,sc_)):
    m=np.zeros((h,w),np.float32); cv2.fillPoly(m,P,1); clean=(cv2.dilate(kk,np.ones((19,19),np.uint8))==0)&(yy<516); m=m*(~clean); m=np.maximum(m,((m>0)*np.clip((yy-508)/8,0,1))); m=cv2.GaussianBlur(m,(0,0),1)[...,None]; bg=bg*(1-m)+(c*(1+.05*nz(16,120)+.03*nz(120,60))[...,None])*m
keep=np.zeros((h,w),np.float32); cv2.fillPoly(keep,np.array([[(872,440),(1072,440),(1072,520),(1030,528),(975,528),(965,570),(898,560),(905,505),(872,505)]]),1); keep=cv2.GaussianBlur(keep,(0,0),1.2)[...,None]; bg=bg*(1-keep)+a*keep
for x0,x1 in((835,834),(1079,1079),(1179,1179)): cv2.line(bg,(x0,470),(x1,h),(38,24,18),4,cv2.LINE_AA)
S=2048/w; o=cv2.resize(bg,(2048,round(h*S)),interpolation=cv2.INTER_CUBIC)[:1024]
rgba=np.dstack([a,cv2.GaussianBlur(cv2.erode(k,np.ones((2,2),np.uint8)),(0,0),.8).astype(np.float32)])
def crowd(x0,x1,sc,left=None,right=None,foot=1012):
    global o; q=rgba[400:h-3,x0:x1].copy(); q=cv2.resize(q,None,fx=S*sc,fy=S*sc,interpolation=cv2.INTER_CUBIC); qh,qw=q.shape[:2]; X=left if left is not None else right-qw; Y=foot-qh
    al=np.clip(q[...,3:]/255,0,1); s0,s1=max(0,-X),min(qw,W-X); y1=min(qh,H-Y); o[Y:Y+y1,X+s0:X+s1]=o[Y:Y+y1,X+s0:X+s1]*(1-al[:y1,s0:s1])+q[:y1,s0:s1,:3]*al[:y1,s0:s1]; print(X,Y,qw,qh)
crowd(955,w,.86,right=2056); crowd(0,953,.86,left=-4)
cv2.imwrite('art/sweldo.png',o.clip(0,255).astype(np.uint8))
