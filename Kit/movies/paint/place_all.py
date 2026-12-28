"""meshy/<id>.img -> art/<id>.png, each set where its lettering leaves room."""
import cv2,numpy as np
W,H=2048,1024; rd=lambda k:cv2.imread(f'meshy/{k}.img')
def put(k,sc=1.,x0=0,y0=None,trim=.006,centre=None,stretch=0,src=None):
    a=rd(k) if src is None else src; h,w=a.shape[:2]; t=int(w*trim); a=a[t:h-t,t:w-t]; h,w=a.shape[:2]; bw,bh=2048*sc,1152*.94*sc; y0=(H-bh)/2 if y0 is None else y0
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32); u,v=(xx-x0)/bw*w,(yy-y0)/bh*h
    if stretch:                                     # open sky: pull the top strip upwards
        s=stretch*h; v0=-y0/bh*h; v=np.where(v<s,(v-v0)/(s-v0)*s,v)
    if centre:                                      # sunburst: carry the rays outwards past the picture
        cx,cy=centre[0]*w,centre[1]*h; m=5; dx,dy=u-cx,v-cy
        f=np.minimum.reduce([np.where(dx>0,(w-m-cx)/np.maximum(dx,1e-3),1e9),np.where(dx<0,(m-cx)/np.minimum(dx,-1e-3),1e9),np.where(dy>0,(h-m-cy)/np.maximum(dy,1e-3),1e9),np.where(dy<0,(m-cy)/np.minimum(dy,-1e-3),1e9)]); f=np.minimum(f,1); u,v=cx+dx*f,cy+dy*f
    cv2.imwrite(f'art/{k}.png',cv2.remap(a,u.astype(np.float32),v.astype(np.float32),cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REFLECT))
put('tagulan',src=rd('rico'),trim=.008); put('balete',trim=.02); put('verdict')
put('ligaya',y0=128,stretch=.12)
# sweldo is built by cut.py and place_sweldo.py
put('itlog',sc=.80,x0=205,y0=172,centre=(.49,.5))
put('kamao',sc=.93,x0=0,y0=42,centre=(.68,.45))
# crocodile: quilt hide over the stray arm
d=rd('dambuhala'); h,w=d.shape[:2]; r=np.random.default_rng(2); X0,Y0=1030,205; tw,th=w-X0,h-Y0
S=[d[int(.045*h):int(.19*h),int(.30*w):int(.70*w)],d[int(.86*h):int(.995*h),int(.30*w):int(.74*w)]]; P,O=92,26; q=np.zeros((th+P,tw+P,3),np.float32)
for i,y in enumerate(range(0,th,P-O)):
    for j,x in enumerate(range(0,tw,P-O)):
        best=None
        for _ in range(260):
            s=S[0] if y<th*.45 else S[1]; a,b=r.integers(0,s.shape[0]-P+1),r.integers(0,s.shape[1]-P+1); p=s[a:a+P,b:b+P].astype(np.float32); c=q[y:y+P,x:x+P]; e=(np.abs(p-c)[:,:O].mean() if j else 0)+(np.abs(p-c)[:O].mean() if i else 0)
            if best is None or e<best[0]: best=(e,p)
        m=np.ones((P,P,1),np.float32)
        if j: m[:,:O,0]*=np.linspace(0,1,O)
        if i: m[:O,:,0]*=np.linspace(0,1,O)[:,None]
        q[y:y+P,x:x+P]=q[y:y+P,x:x+P]*(1-m)+best[1]*m
q=q[:th,:tw]*np.linspace(.82,.62,tw)[None,:,None]
mask=np.zeros((h,w),np.uint8); cv2.fillPoly(mask,[np.array([(1196,218),(1300,205),(1376,215),(1376,768),(1036,768),(1062,690),(1120,560),(1160,470),(1192,400),(1212,330),(1176,262)])],255)
m=cv2.GaussianBlur(mask,(0,0),7).astype(np.float32)[...,None]/255; f=d.astype(np.float32); f[Y0:,X0:]=f[Y0:,X0:]*(1-m[Y0:,X0:])+q*m[Y0:,X0:]; f=f.astype(np.uint8)
z=f[430:612,288:326]; hsv=z.astype(int); w_=((hsv.min(2)>150)&(np.ptp(hsv,2)<60)).astype(np.uint8)*255; mm=np.zeros((h,w),np.uint8); mm[430:612,288:326]=cv2.dilate(w_,np.ones((7,9),np.uint8)); f[mm>0]=f[430:612,340:360].reshape(-1,3).mean(0)   # gap Meshy left unpainted
cv2.imwrite('meshy/dambuhala_fixed.png',f); put('dambuhala',src=f)
# diwata: two crops for the komiks panels
g=rd('diwata'); cv2.imwrite('meshy/dA.png',cv2.resize(g[6:762,112:634],None,fx=1.4,fy=1.4,interpolation=cv2.INTER_LANCZOS4)); R_=g[:,648:1370]
cv2.imwrite('meshy/dB.png',cv2.resize(R_[2:292,95:],None,fx=1.8,fy=1.8,interpolation=cv2.INTER_LANCZOS4)); cv2.imwrite('meshy/dC.png',cv2.resize(R_[362:738],None,fx=1.2,fy=1.2,interpolation=cv2.INTER_LANCZOS4))
