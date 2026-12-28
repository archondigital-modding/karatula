import cv2,numpy as np
a=cv2.imread('meshy/boy_v2_raw.img'); h,w=a.shape[:2]; k=2; a=cv2.resize(a,None,fx=k,fy=k,interpolation=cv2.INTER_LANCZOS4)
def bulge(im,cx,cy,rx,ry,s,dx=0,dy=0):
    """s>0 swells, s<0 pinches; dx,dy push the swelling."""
    cx,cy,rx,ry,dx,dy=[v*k for v in(cx,cy,rx,ry,dx,dy)]; H,W=im.shape[:2]; yy,xx=np.mgrid[0:H,0:W].astype(np.float32); u,v=(xx-cx)/rx,(yy-cy)/ry; t=np.clip(1-(u*u+v*v),0,1)**1.5
    return cv2.remap(im,cx+(xx-cx)*(1-s*t)-dx*t,cy+(yy-cy)*(1-s*t)-dy*t,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
a=bulge(a,572,378,112,88,.52,10,2)      # bust
a=bulge(a,535,452,80,42,-.28)           # waist
a=bulge(a,515,505,120,80,.16,-6,0)      # hips
a=bulge(a,560,140,190,150,.10,0,-6)     # hair
cv2.imwrite('meshy/boy.img.png',a); cv2.imwrite('meshy/boy_big.png',a); cv2.imwrite('docs/c.jpg',a[40*k:720*k,330*k:800*k])
