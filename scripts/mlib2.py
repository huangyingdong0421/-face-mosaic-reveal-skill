
import numpy as np, cv2, math, os, pickle
from PIL import Image
D='/workspace/mosaic2/'
D2='/workspace/mosaic2/v2/'
W=2160
BG=np.array([250,248,246],np.float32)  # RGB background fill

def load_src():
    a=cv2.cvtColor(cv2.imread(D+'A_crop.jpg'),cv2.COLOR_BGR2RGB)
    cut=np.array(Image.open(D+'A_cut.png'))
    al=cut[...,3]
    al=cv2.erode(al,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(11,11)))
    x_=np.clip((al/255.0-0.55)/0.3,0,1); al=(x_*255).astype(np.uint8)
    nl,lab,st,_=cv2.connectedComponentsWithStats((al>128).astype(np.uint8)); keep=1+np.argmax(st[1:,4]); al=al*(lab==keep)
    al=cv2.GaussianBlur(al,(0,0),2.0)
    n=1024
    rgb=cv2.resize(a,(n,n),interpolation=cv2.INTER_LANCZOS4).astype(np.float32)
    bl=cv2.GaussianBlur(rgb,(0,0),1.6); rgb=np.clip(rgb+0.35*(rgb-bl),0,255)
    alf=cv2.resize(al,(n,n),interpolation=cv2.INTER_CUBIC).astype(np.float32)/255.
    alf=np.clip(alf,0,1)
    global TILE_ALF
    yy,xx=np.mgrid[0:n,0:n].astype(np.float32)/n
    dd=np.sqrt(((xx-0.5)/0.53)**2+((yy-0.42)/0.60)**2)
    mk=np.clip((1.0-dd)/0.12,0,1); mk=mk*mk*(3-2*mk)
    alt=alf*mk
    alf_full=alf; alf=alt; TILE_ALF=alt
    M=(rgb*alf[...,None]).sum((0,1))/alf.sum()
    lv=[]
    cur=np.dstack([rgb*alf[...,None],alf])
    while cur.shape[0]>=24:
        lv.append(cur)
        cur=cv2.resize(cur,(cur.shape[0]//2,cur.shape[0]//2),interpolation=cv2.INTER_AREA)
    return lv,M.astype(np.float32),rgb,alf_full

def cmat(cl=0.72,cc=0.5):
    w=np.array([0.299,0.587,0.114],np.float32)
    P=np.outer(np.ones(3,np.float32),w)
    return (cl*P+cc*(np.eye(3,dtype=np.float32)-P)).astype(np.float32)

def load_B():
    b=cv2.cvtColor(cv2.imread(D+'B.png'),cv2.COLOR_BGR2RGB)
    c=b[0:740,70:810]
    c=cv2.resize(c,(W,W),interpolation=cv2.INTER_LANCZOS4).astype(np.float32)
    bl=cv2.GaussianBlur(c,(0,0),10); c=c+1.0*(c-bl)
    bl2=cv2.GaussianBlur(c,(0,0),3); c=c+0.9*(c-bl2)
    c=255*(np.clip(c,0,255)/255.0)**1.18
    mean=c.mean((0,1)); c=mean+(c-mean)*1.32
    g=c.mean(2,keepdims=True); c=g+(c-g)*1.12
    return np.clip(c,0,255).astype(np.uint8)
CROP_Y0=280
MIX=0.5
MXLO=0.5
MXHI=0.28

def tone(prem,a,Tc,Mean,kappa=0.75):
    Tl=0.299*Tc[0]+0.587*Tc[1]+0.114*Tc[2]
    Ml=0.299*Mean[0]+0.587*Mean[1]+0.114*Mean[2]
    Tl=min(max(Tl,6.0),249.0)
    g=math.log(Tl/255.0)/math.log(Ml/255.0)
    g=min(max(g,0.25),6.0)
    ia=1.0/np.maximum(a,1e-4)
    x=np.clip(prem*ia/255.0,1e-4,1.0)
    y=cv2.pow(x,g)*255.0
    Mp=255.0*(Mean/255.0)**g
    gain=((np.maximum(Tc,3.0)/np.maximum(Mp,3.0))/(Tl/max(0.299*Mp[0]+0.587*Mp[1]+0.114*Mp[2],3.0)))**kappa
    y=np.minimum(y*gain.astype(np.float32),255.0)
    y=MIX*y+(1-MIX)*Tc.astype(np.float32)
    return y*a

_LOG=None
TILE_ALF=None
def _prep(lv):
    global _LOG
    _LOG=[]
    for l in lv:
        a=l[...,3:4]; x=np.clip(l[...,:3]/np.maximum(a,1e-4)/255.0,1e-4,1.0)
        _LOG.append((np.log(x).astype(np.float32),np.ascontiguousarray(a)))

def render(tiles,lv,Mean,cm,vcx,vcy,vw,out,idx=None,scale_i=None,img=None,bg=BG):
    if _LOG is None or len(_LOG)!=len(lv): _prep(lv)
    s=out/vw
    if img is None:
        img=np.empty((out,out,3),np.float32); img[:]=bg
    ox=vcx-vw/2; oy=vcy-vw/2
    cx=tiles['cx'];cy=tiles['cy'];sz=tiles['sz'];ang=tiles['ang'];T=tiles['T']
    if idx is None: idx=np.arange(len(cx))
    ext=sz[idx]*0.75
    m=(cx[idx]+ext>ox)&(cx[idx]-ext<ox+vw)&(cy[idx]+ext>oy)&(cy[idx]-ext<oy+vw)
    idx=idx[m]
    sc=None if scale_i is None else scale_i[m]
    Ml=0.299*Mean[0]+0.587*Mean[1]+0.114*Mean[2]
    lMl=math.log(Ml/255.0)
    kappa=0.75
    for j,i in enumerate(idx):
        z=sz[i]*(1 if sc is None else sc[j])
        if z<=0.01: continue
        px=z*s
        fx=(cx[i]-ox)*s; fy=(cy[i]-oy)*s
        R=px*0.7072+2
        x0=int(max(0,math.floor(fx-R))); x1=int(min(out,math.ceil(fx+R)))
        y0=int(max(0,math.floor(fy-R))); y1=int(min(out,math.ceil(fy+R)))
        if x1<=x0 or y1<=y0: continue
        L=0
        while L+1<len(lv) and lv[L+1].shape[0]>=px: L+=1
        n=lv[L].shape[0]
        Tc=T[i]
        Tl=min(max(0.299*Tc[0]+0.587*Tc[1]+0.114*Tc[2],6.0),249.0)
        g=min(max(math.log(Tl/255.0)/lMl,0.25),6.0)
        Mp=255.0*(Mean/255.0)**g
        Mpl=max(0.299*Mp[0]+0.587*Mp[1]+0.114*Mp[2],3.0)
        gain=((np.maximum(Tc,3.0)/np.maximum(Mp,3.0))/(Tl/Mpl))**kappa
        lg=np.log(gain*255.0).astype(np.float32)
        LX,A=_LOG[L]
        y=cv2.exp(LX*g+lg)
        np.minimum(y,255.0,out=y)
        mx=MXLO+MXHI*min(1.0,max(0.0,(sz[i]-14)/24.0))
        y*=mx; y+=((1-mx)*Tc).astype(np.float32)
        y*=A
        src=np.empty((n,n,4),np.float32); src[...,:3]=y; src[...,3:]=A
        k=px/n; th=math.radians(ang[i]); c=math.cos(th)*k; sn=math.sin(th)*k
        tx=fx-x0-(c*n/2-sn*n/2); ty=fy-y0-(sn*n/2+c*n/2)
        Mx=np.array([[c,-sn,tx],[sn,c,ty]],np.float32)
        roi=cv2.warpAffine(src,Mx,(x1-x0,y1-y0),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=(0,0,0,0))
        a=roi[...,3:4]
        d=img[y0:y1,x0:x1]
        d*=(1-a); d+=roi[...,:3]
    return img

def make_layout(seed=7):
    rng=np.random.default_rng(seed)
    B=load_B()
    g=cv2.cvtColor(B,cv2.COLOR_RGB2GRAY).astype(np.float32)
    g1=cv2.resize(g,(1080,1080),interpolation=cv2.INTER_AREA)
    g1=cv2.GaussianBlur(g1,(0,0),1.5)
    gx=cv2.Sobel(g1,cv2.CV_32F,1,0);gy=cv2.Sobel(g1,cv2.CV_32F,0,1)
    mag=np.hypot(gx,gy)
    mag=cv2.GaussianBlur(mag,(0,0),4.5)
    d=np.clip(mag/np.percentile(mag,93),0,1)
    d=cv2.resize(d,(W,W),interpolation=cv2.INTER_LINEAR)
    np.save(D+'detail.npy',d)
    def sample(n,smax,smin,gamma,wbase,wexp,spacing,jit=(0.85,1.2)):
        cell=40; grid={}
        pts=[]
        pw=(wbase+d**wexp).ravel(); pw/=pw.sum(); cdf=np.cumsum(pw)
        fac=1.0; tries=0
        while len(pts)<n:
            batch=2000
            u=rng.random(batch); ids=np.searchsorted(cdf,u).clip(0,W*W-1)
            ys=ids//W; xs=ids%W
            for yy,xx in zip(ys,xs):
                x=xx+rng.random()-0.5; y=yy+rng.random()-0.5
                dv=d[yy,xx]
                s=(smax+(smin-smax)*dv**gamma)*rng.uniform(*jit)
                ok=True
                gx0=int(x//cell); gy0=int(y//cell)
                for ax in (-2,-1,0,1,2):
                    for ay in (-2,-1,0,1,2):
                        for (px,py,ps) in grid.get((gx0+ax,gy0+ay),()):
                            if (px-x)**2+(py-y)**2 < (spacing*fac*(s+ps)/2)**2: ok=False;break
                        if not ok:break
                    if not ok:break
                if ok:
                    grid.setdefault((gx0,gy0),[]).append((x,y,s)); pts.append((x,y,s))
                    if len(pts)>=n: break
            tries+=1
            if tries%4==0: fac*=0.93
        return np.array(pts,np.float32)
    gg=21; step=W/gg
    gx_,gy_=np.meshgrid(np.arange(gg),np.arange(gg))
    xs=(gx_.ravel()+0.5)*step+rng.uniform(-0.28,0.28,gg*gg)*step; ys=(gy_.ravel()+0.5)*step+rng.uniform(-0.28,0.28,gg*gg)*step
    L1=np.stack([xs,ys,rng.uniform(205,235,gg*gg)],1).astype(np.float32)
    L2=sample(800,90,50,1,0.25,1.0,0.4)
    L3=sample(8759,36,9,0.6,0.12,1.5,0.5)
    return L1,L2,L3,d
