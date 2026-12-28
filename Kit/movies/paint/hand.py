"""Takes the third arm out of the Boy Bastos painting; the notepad stays, flying along."""
import cv2,numpy as np
K=4; b=cv2.imread('meshy/boy_big.png'); x0,y0,x1,y1=1100,740,1420,980
c=b[y0:y1,x0:x1].astype(np.float32); h,w=c.shape[:2]
P=lambda pts:np.round((np.array(pts,np.float32)-(x0,y0))*K*16).astype(np.int32)
def mask(pts):
    m=np.zeros((h*K,w*K),np.uint8); cv2.fillPoly(m,[P(pts)],255,cv2.LINE_AA,4); return cv2.resize(m,(w,h),interpolation=cv2.INTER_AREA).astype(np.float32)/255
def line(im,pts,col,t,a=1):
    m=np.zeros((h*K,w*K),np.uint8); cv2.polylines(m,[P(pts)],False,255,int(t*K),cv2.LINE_AA,4); m=cv2.resize(m,(w,h),interpolation=cv2.INTER_AREA).astype(np.float32)[...,None]/255*a
    return im*(1-m)+np.array(col,np.float32)*m
# the arm, everything between the underside of the bust, the sash and the notepad
arm=[(1131,889),(1146,882),(1160,873),(1172,866),(1184,861),(1196,859.5),(1206,857),(1212,857.5),(1240,864),(1254,864),(1268,855),(1278,847),(1290,846),(1300,850),(1306,862),(1306,868),(1296,878),(1274,880),(1240,903),(1229,904),(1200,906),(1160,903),(1140,897)]
bez=lambda p,q,r,n=24:[tuple((1-u)**2*np.array(p)+2*u*(1-u)*np.array(q)+u*u*np.array(r)) for u in np.linspace(0,1,n)]
edge=bez((1229,908),(1284,857),(1306.8,828.5)); page=edge+[(1306,846),(1311,866),(1299,884),(1282,890),(1240,909)]
ma=mask(arm); 
hole=((ma>.01)|(mask(page)>.01)).astype(np.uint8)*255
# colour from the ochre round it only: figures and pad count as unknown too
hsv=cv2.cvtColor(c.astype(np.uint8),cv2.COLOR_BGR2HSV); med=np.array([98,184,226]); 
och=(np.abs(c-cv2.GaussianBlur(c,(0,0),3)).max(2)<14)&(np.abs(hsv[...,0].astype(int)-20)<5)&(hsv[...,1]>110)&(hsv[...,1]<175)&(c[...,2]>195)
och=cv2.erode(och.astype(np.uint8),np.ones((5,5)))*(hole==0); W=cv2.GaussianBlur(och.astype(np.float32),(0,0),14); low=cv2.GaussianBlur(c*och[...,None],(0,0),14)/np.maximum(W,1e-4)[...,None]
t=b[300:300+h,1395:1395+170].astype(np.float32); t=np.concatenate([t,t[:,::-1]],1)[:,:w]; hi=t-cv2.GaussianBlur(t,(0,0),9)
fill=low+hi; o=c*(1-ma[...,None])+fill*ma[...,None]
mp=mask(page)*(1-0)
near=mask([(1230,908),(1322,808),(1385,850),(1310,950)]); pap=((c.min(2)>178)&(near>.9)&(np.ptp(c,2)<48)&(ma<.01)).astype(np.float32); pap=cv2.erode(pap,np.ones((3,3)))
wp=cv2.GaussianBlur(pap,(0,0),9); pcol=cv2.GaussianBlur(c*pap[...,None],(0,0),9)/np.maximum(wp,1e-5)[...,None]
keep=np.clip((c.min(2)-165)/25,0,1)*(cv2.GaussianBlur(ma,(0,0),1.5)<.02); keep=np.maximum(keep,mask([(1299.5,851.5),(1309,829),(1335,842),(1330,868),(1311,860)]))   # clean paper and the word stay as painted
mp=(mp*(1-keep))[...,None]
pn=cv2.GaussianBlur(np.random.default_rng(2).normal(size=(h,w)).astype(np.float32),(0,0),1.2)[...,None]*4
o=o*(1-mp)+(pcol+pn)*mp
for a,z in(((1288,870),(1303,879)),((1297.5,862.5),(1310,870.5)),((1279,877.5),(1294,887)),((1269.5,886),(1281,893))): o=line(o,[a,z],(96,132,166),1.3,.9)
o=line(o,edge,(14,16,20),2.6)
# little strokes behind it, as the painting has at the shoes
for s in([(1216,874),(1209,884),(1206,895)],[(1231,868),(1222,879),(1218,889)]):
    pts=[tuple((1-u)**2*np.array(s[0])+2*u*(1-u)*np.array(s[1])+u*u*np.array(s[2])) for u in np.linspace(0,1,20)]; o=line(o,pts,(30,45,62),1.8,.85)
b[y0:y1,x0:x1]=o.clip(0,255).astype(np.uint8); cv2.imwrite('meshy/boy_big_nohand.png',b)
cv2.imwrite('/tmp/z.png',cv2.resize(b[740:980,1100:1480],None,fx=4,fy=4,interpolation=cv2.INTER_CUBIC))
