
import sys; sys.path.insert(0,'/workspace/mosaic2/v2')
from mlib2 import *
import time
rng=np.random.default_rng(42)
Bc=np.load(D2+'Bfit_rgb.npy').astype(np.float32); M=np.load(D2+'Bfit_mask.npy')
Mb=(M>0.5)
# masked fill for target (extend colours outwards)
def mblur(img,s):
    num=cv2.GaussianBlur(img*M[...,None],(0,0),s); den=cv2.GaussianBlur(M,(0,0),s)[...,None]
    return num/np.maximum(den,1e-3)
T0=Bc.copy()
bl=cv2.GaussianBlur(T0*M[...,None],(0,0),2)/np.maximum(cv2.GaussianBlur(M,(0,0),2)[...,None],1e-3)
T0=np.where(Mb[...,None],T0,bl)
bl2=mblur(T0,6); T0=T0+0.8*(T0-bl2)
mean=(T0*M[...,None]).sum((0,1))/M.sum(); T0=mean+(T0-mean)*1.12
T0=np.clip(T0,0,255)
np.save(D2+'target.npy',T0.astype(np.float32))
g=cv2.cvtColor(T0.astype(np.uint8),cv2.COLOR_RGB2GRAY).astype(np.float32)
g1=cv2.GaussianBlur(g,(0,0),2.0)
mag=np.hypot(cv2.Sobel(g1,cv2.CV_32F,1,0),cv2.Sobel(g1,cv2.CV_32F,0,1))
mag=cv2.GaussianBlur(mag,(0,0),5)
d=np.clip(mag/np.percentile(mag[Mb],90),0,1)
dist=cv2.distanceTransform(Mb.astype(np.uint8),cv2.DIST_L2,5)
ys_,xs_=np.where(Mb)
def sample_main(n,smax,smin,gam,wbase,wexp,spacing,inset):
    cell=40; grid={}; pts=[]
    pw=np.zeros((W,W),np.float64); pw[Mb]=(wbase+d[Mb]**wexp); pw=pw.ravel(); pw/=pw.sum(); cdf=np.cumsum(pw)
    fac=1.0; tries=0
    while len(pts)<n:
        u=rng.random(3000); ids=np.searchsorted(cdf,u).clip(0,W*W-1); yy_=ids//W; xx_=ids%W
        for yy,xx in zip(yy_,xx_):
            dv=d[yy,xx]; s=(smax+(smin-smax)*dv**gam)*rng.uniform(0.92,1.08)
            if dist[yy,xx]<inset*s: continue
            x=xx+rng.random()-0.5; y=yy+rng.random()-0.5
            ok=True; gx0=int(x//cell); gy0=int(y//cell)
            for ax in (-1,0,1):
                for ay in (-1,0,1):
                    for (px,py,ps) in grid.get((gx0+ax,gy0+ay),()):
                        if (px-x)**2+(py-y)**2<(spacing*fac*(s+ps)/2)**2: ok=False;break
                    if not ok:break
                if not ok:break
            if ok:
                grid.setdefault((gx0,gy0),[]).append((x,y,s)); pts.append((x,y,s))
                if len(pts)>=n: break
        tries+=1
        if tries%3==0: fac*=0.95
    print('main fac',fac,flush=True)
    return np.array(pts,np.float32)
NB=1200; NM=10000-NB
# base layer: jittered grid inside mask
step=38; bp=[]
for gy in np.arange(step/2,W,step):
    for gx in np.arange(step/2,W,step):
        x=gx+rng.uniform(-0.3,0.3)*step; y=gy+rng.uniform(-0.3,0.3)*step
        xi,yi=int(np.clip(x,0,W-1)),int(np.clip(y,0,W-1))
        if dist[yi,xi]>=14: bp.append((x,y,rng.uniform(54,62)))
bp=np.array(bp,np.float32); print('base grid candidates',len(bp))
if len(bp)>NB: bp=bp[rng.permutation(len(bp))[:NB]]
else: NB=len(bp); NM=10000-NB
Lm=sample_main(NM,32,15,0.7,0.2,1.3,0.58,0.30)
print('base',len(bp),'main',len(Lm))
pickle.dump((bp,Lm),open(D2+'layout_raw.pkl','wb'))
cv2.imwrite(D2+'detail.png',(d*255).astype(np.uint8))
print('done')
