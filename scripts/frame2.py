
import sys; sys.path.insert(0,'/workspace/mosaic2/v2')
import numpy as np, cv2, math, pickle
from PIL import Image, ImageDraw
from scipy.interpolate import PchipInterpolator
import mlib2
from mlib2 import load_src, D, D2, BG, W as _W
import ui2
from ui2 import *

S=2160; FPS=60
tiles=pickle.load(open(D2+'tiles_v2.pkl','rb'))
NT=len(tiles['cx']); assert NT==10000
_tg=[(950,430),(1058,440),(948,540),(1062,548)]
for _k,(_x,_y) in enumerate(_tg):
    _d=np.hypot(tiles['cx'][:1129]-_x,tiles['cy'][:1129]-_y); _d[:_k]=1e9
    for _kk in range(_k): _d[_kk]=1e9
    _j=int(np.argmin(_d))
    for _key in ('cx','cy','sz','ang','T'):
        _a=tiles[_key]; _tmp=_a[_k].copy(); _a[_k]=_a[_j]; _a[_j]=_tmp

lv,Mean,rgbA,alf=load_src()
mlib2._prep(lv)
master=np.load(D2+'master8640.npy',mmap_mode='r')
acrop=cv2.cvtColor(cv2.imread(D+'A_crop.jpg'),cv2.COLOR_BGR2RGB)
BGu=np.array(BG,np.uint8)

# ---- alpha geometry
a8=(alf>0.5).astype(np.uint8)
cs,_=cv2.findContours(a8,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
cnt=max(cs,key=cv2.contourArea)[:,0,:].astype(np.float32)
alT=mlib2.TILE_ALF
csT,_=cv2.findContours((alT>0.5).astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
cntT=max(csT,key=cv2.contourArea)[:,0,:].astype(np.float32)
ys_,xs_=np.nonzero(alT>0.1)
BB=(xs_.min()/1024-0.5,xs_.max()/1024-0.5,ys_.min()/1024-0.5,ys_.max()/1024-0.5)
am=alT.sum(); CEN=((alT.sum(0)*np.arange(1024)).sum()/am/1024-0.5,(alT.sum(1)*np.arange(1024)).sum()/am/1024-0.5)
# smooth contour polygon for tile outlines (normalized)
def resample(c,n):
    d=np.r_[0,np.cumsum(np.hypot(*np.diff(np.vstack([c,c[:1]]),axis=0).T))]
    u=np.linspace(0,d[-1],n,endpoint=False); cc=np.vstack([c,c[:1]])
    return np.stack([np.interp(u,d,cc[:,0]),np.interp(u,d,cc[:,1])],1)
CN=resample(cntT,160)/1024-0.5
# ---- source doc geometry
DX,DY,DS=279,500,1278
def src_pt(p): return (DX+p[0]*DS/1024.0, DY+p[1]*DS/1024.0)
P0t=np.array([540,1245.0])
cd=resample(cnt,400); cdd=np.array([src_pt(p) for p in cd])
i0=int(np.argmin(np.hypot(cdd[:,0]-P0t[0],cdd[:,1]-P0t[1])))
cdd=np.roll(cdd,-i0,axis=0)
if cdd[5,1]>cdd[0,1]: cdd=np.vstack([cdd[:1],cdd[1:][::-1]])
KA=34
anch=np.array([cdd[int(round(i*len(cdd)/KA))%len(cdd)] for i in range(KA)])
# source image on dark bg (full viewport-sized later)
srcimg=cv2.resize(acrop,(DS,DS),interpolation=cv2.INTER_CUBIC)
cutA=cv2.resize(alf,(DS,DS),interpolation=cv2.INTER_CUBIC)
# ---- constants
T_PEN=0.604; T_CLOSE=1.486
DRAGS=[(4.737,4.95,'s'),(5.735,5.97,'g'),(6.676,6.97,'s'),(7.732,7.85,'g')]
CNT_T=[(0,0),(1.533,1),(1.933,2),(2.183,3),(2.383,4),(2.633,4)]
popI=PchipInterpolator([2.633,2.7,2.8,2.9,3.0,3.1,3.2,3.3,3.4,3.5,3.6,3.7,3.8,3.9,3.97],[4,200,843,1570,2413,3343,4331,5349,6366,7326,8198,8953,9535,9942,9997])
def count(t):
    if t<1.533: return 0
    if t<1.933: return 1
    if t<2.183: return 2
    if t<2.383: return 3
    if t<2.633: return 4
    if t<3.97: return int(min(9997,max(4,popI(t))))
    if t<8.333 and t<4.0: return 9997
    if t<8.333: return 9997
    if t<8.917: return 9998
    if t<9.533: return 9999
    return 10000
TA=[8.0,8.7,9.2]; TP=[8.333,8.917,9.533]
last3=[9997,9998,9999]
F_i=9999
l3=np.array([[tiles['cx'][i],tiles['cy'][i]] for i in last3])
C3=l3.mean(0)
sp=np.abs(l3-C3).max(0)
VW8=float(max(92,2*max(sp[0]*1.0+30, sp[1]*(VW/VH)+30)))
CAM8=(float(C3[0]),float(C3[1]),VW8)
FSZ=float(tiles['sz'][F_i]); FPOS=(float(tiles['cx'][F_i]),float(tiles['cy'][F_i]))
VWDIVE=1.85*FSZ
print('CAM8',CAM8,'F',FPOS,FSZ,flush=True)
def ease(u): u=min(1,max(0,u)); return u*u*(3-2*u)
CAMS=[(4.0,5.0,(1380.,330.,190.),'355%'),(5.0,6.0,(1000.,880.,175.),'326%'),(6.0,7.0,(1040.,470.,150.),'257%'),(7.0,8.0,(1500.,1260.,160.),'265%')]
_f4=np.array([[tiles['cx'][i],tiles['cy'][i]] for i in range(4)]); _c4=(_f4.max(0)+_f4.min(0))/2
_ex=(_f4.max(0)-_f4.min(0))/2+36
VW1=float(max(210,2*_ex[0]*1.15,2*_ex[1]*(VW/VH)*1.15))
CAM1=(float(_c4[0]),float(_c4[1]),VW1)
print('CAM1',CAM1,flush=True)
vwI=PchipInterpolator([2.633,3.0,3.1,3.5,4.0],[VW1,VW1*1.167,VW1*1.276,VW1*1.48,VW1*1.69])
def cam_ui(t):
    if t<2.633: return CAM1
    if t<4.0: return (CAM1[0],CAM1[1],float(vwI(t)))
    for a,b,c,_ in CAMS:
        if a<=t<b: return c
    return CAM8
def zoom_label(t):
    if t<1.75: return '213%'
    if t<2.633: return '671%'
    if t<4.0: return f"{int(round(671*VW1/float(vwI(t))))}%"
    for a,b,c,l in CAMS:
        if a<=t<b: return l
    return '888%'
def s_of(vw): return VW/vw
def w2s(x,y,cam):
    s=s_of(cam[2]); return (VX0+VW/2+(x-cam[0])*s, VY0+VH/2+(y-cam[1])*s)
def tcen(i):
    th=math.radians(tiles['ang'][i]); sz=tiles['sz'][i]; c,s_=math.cos(th),math.sin(th)
    ox,oy=CEN[0]*sz,CEN[1]*sz
    return (tiles['cx'][i]+ox*c-oy*s_, tiles['cy'][i]+ox*s_+oy*c)
rng=np.random.default_rng(11)
# ---- segment keyframes (selection+cursor) for 4..8
ONS=[0.337,0.418,0.604,0.778,0.964,1.138,1.184,1.324,1.486,1.881,2.125,2.194,2.241,2.345,2.403,2.473,2.577,2.67,2.717,2.833,3.239,3.483,4.191,4.238,4.365,4.481,4.644,4.737,5.178,5.236,5.352,5.48,5.608,5.654,5.735,6.223,6.362,6.478,6.676,7.175,7.233,7.477,7.663,7.732,7.964,8.278,8.348,8.475,8.707,8.87,8.94,9.242,9.485,9.555,9.961]
seg_keys=[]  # (t, tile index)
SZ=tiles['sz']
for a,b,cm,_ in CAMS:
    cx0,cy0,vw=cm
    hw=vw/2*0.8; hh=vw*VH/VW/2*0.8
    ids=np.where((np.arange(NT)>=1129)&(np.arange(NT)<9997)&(np.abs(tiles['cx']-cx0)<hw)&(np.abs(tiles['cy']-cy0)<hh)&(SZ>=20))[0]
    d=np.hypot(tiles['cx'][ids]-cx0,tiles['cy'][ids]-cy0); ids=ids[np.argsort(d)][:14]
    r_=np.random.default_rng(int(a*10)); ids=ids[r_.permutation(len(ids))]
    ts=[a]+[o for o in ONS if a+0.06<o<b-0.03]
    for j,tt in enumerate(ts): seg_keys.append((tt,int(ids[j%len(ids)]),(a,b,cm)))
def seg_of(t):
    for a,b,cm,_ in CAMS:
        if a<=t<b: return (a,b,cm)
    return None
def sel_key(t):
    best=None
    for tt,i,sg in seg_keys:
        if tt<=t and sg[0]<=t<sg[1]: best=(tt,i,sg)
    return best
# ---- cursor waypoints
def build_cursor():
    wp=[]
    def add(t,x,y,kind='arrow'): wp.append((t,float(x),float(y),kind))
    add(0,527,747); add(0.337,527,747); add(0.418,34,465); add(T_PEN,*anch[0])
    for k in range(1,KA):
        add(T_PEN+(T_CLOSE-0.05-T_PEN)*k/KA,*anch[k])
    add(T_CLOSE,*anch[0]); add(1.533,*anch[0])
    cam=cam_ui(1.8); p0=w2s(*tcen(0),cam)
    add(1.74,*p0,'dup'); add(1.80,*p0,'dup')
    for (ta,tb,i) in ((1.80,1.933,1),(1.97,2.183,2),(2.21,2.383,3)):
        p=w2s(*tcen(i),cam); add(tb,*p,'dup'); add(tb+0.035,*p,'dup')
    add(2.633,1507,113); add(2.8,1507,113); add(2.95,1350,760); add(3.99,1350,760)
    # segments
    last=None
    for a,b,cm,_ in CAMS:
        ks=[(tt,i) for tt,i,sg in seg_keys if sg[0]==a]
        for j,(tt,i) in enumerate(ks):
            p=w2s(*tcen(i),cm)
            if j==0:
                add(a-0.001,*(wp[-1][1:3])); add(a,*p)
            else:
                add(tt-0.09,*wp[-1][1:3]); add(tt,*p)
            for (da,db,_m) in DRAGS:
                if abs(tt-da)<1e-6: add(db,p[0]-70,p[1]+55)
        add(b-0.002,*wp[-1][1:3])
    # place phase
    cam=CAM8
    oc=[w2s(*tcen(i),cam) for i in last3]
    add(8.0-0.001,*wp[-1][1:3]); add(8.0,oc[0][0]+260,oc[0][1]+300,'dup'); add(8.25,oc[0][0],oc[0][1],'dup'); add(8.333,oc[0][0],oc[0][1],'dup')
    for k in (1,2):
        add(TP[k-1]+0.06,*oc[k-1],'dup'); add(TP[k]-0.10,*oc[k],'dup'); add(TP[k],*oc[k],'dup')
    add(9.78,oc[2][0]+10,oc[2][1]+8,'dup'); add(9.99,oc[2][0]+10,oc[2][1]+8,'dup')
    return wp
WP=build_cursor()
WPT=np.array([w[0] for w in WP])
def cursor(t):
    j=int(np.searchsorted(WPT,t,side='right'))
    if j==0: return WP[0][1:]
    if j>=len(WP): return WP[-1][1:]
    a=WP[j-1]; b=WP[j]
    if b[0]-a[0]<1e-6: return b[1:]
    u=ease((t-a[0])/(b[0]-a[0]))
    k=b[3] if t>=a[0] else a[3]
    return (a[1]+(b[1]-a[1])*u,a[2]+(b[2]-a[2])*u,a[3] if u<1 else b[3])
CLICKS=[0.337,0.418,T_PEN]+[T_PEN+(T_CLOSE-0.05-T_PEN)*k/KA for k in range(1,KA)]+[T_CLOSE,1.486,1.933,2.183,2.383,2.633]+[tt for tt,i,sg in seg_keys]+TP
# ---- thumbs
def tile_thumb(i):
    T=tiles['T'][i]; g=(T/np.maximum(Mean,1))
    h=np.clip(rgbA*g,0,255)
    im=np.clip(h*alT[...,None]+np.array([70,72,78])*(1-alT[...,None]),0,255).astype(np.uint8)
    return Image.fromarray(cv2.resize(im,(48,52),interpolation=cv2.INTER_AREA))
SRCTH=Image.fromarray(cv2.resize(acrop,(48,52),interpolation=cv2.INTER_AREA))
PAPTH=Image.new('RGB',(48,52),(250,248,246))
_th={}
def thumb(i):
    if i not in _th: _th[i]=tile_thumb(i)
    return _th[i]
# ---- scene
def render_rect(ox,oy,s,outw,outh,N):
    img=np.empty((outh,outw,3),np.float32); img[:]=BG
    cx=tiles['cx'];cy=tiles['cy'];sz=tiles['sz'];ang=tiles['ang'];T=tiles['T']
    vwC=outw/s; vhC=outh/s
    idx=np.arange(N)
    ext=sz[idx]*0.75
    m=(cx[idx]+ext>ox)&(cx[idx]-ext<ox+vwC)&(cy[idx]+ext>oy)&(cy[idx]-ext<oy+vhC)
    idx=idx[m]
    Ml=0.299*Mean[0]+0.587*Mean[1]+0.114*Mean[2]; lMl=math.log(Ml/255.0); kappa=0.75
    for i in idx:
        z=sz[i]; px=z*s
        fx=(cx[i]-ox)*s; fy=(cy[i]-oy)*s
        R=px*0.7072+2
        x0=int(max(0,math.floor(fx-R))); x1=int(min(outw,math.ceil(fx+R)))
        y0=int(max(0,math.floor(fy-R))); y1=int(min(outh,math.ceil(fy+R)))
        if x1<=x0 or y1<=y0: continue
        L=0
        while L+1<len(lv) and lv[L+1].shape[0]>=px: L+=1
        n=lv[L].shape[0]; Tc=T[i]
        Tl=min(max(0.299*Tc[0]+0.587*Tc[1]+0.114*Tc[2],6.0),249.0)
        g=min(max(math.log(Tl/255.0)/lMl,0.25),6.0)
        Mp=255.0*(Mean/255.0)**g
        Mpl=max(0.299*Mp[0]+0.587*Mp[1]+0.114*Mp[2],3.0)
        gain=((np.maximum(Tc,3.0)/np.maximum(Mp,3.0))/(Tl/Mpl))**kappa
        lg=np.log(gain*255.0).astype(np.float32)
        LX,A=mlib2._LOG[L]
        y=cv2.exp(LX*g+lg); np.minimum(y,255.0,out=y)
        mx=mlib2.MXLO+mlib2.MXHI*min(1.0,max(0.0,(sz[i]-14)/24.0))
        y*=mx; y+=((1-mx)*Tc).astype(np.float32); y*=A
        src=np.empty((n,n,4),np.float32); src[...,:3]=y; src[...,3:]=A
        k=px/n; th=math.radians(ang[i]); c=math.cos(th)*k; sn=math.sin(th)*k
        tx_=fx-x0-(c*n/2-sn*n/2); ty_=fy-y0-(sn*n/2+c*n/2)
        Mx=np.array([[c,-sn,tx_],[sn,c,ty_]],np.float32)
        roi=cv2.warpAffine(src,Mx,(x1-x0,y1-y0),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=(0,0,0,0))
        a=roi[...,3:4]; d=img[y0:y1,x0:x1]; d*=(1-a); d+=roi[...,:3]
    return np.clip(img,0,255).astype(np.uint8)

def scene(cx,cy,s,ax,ay,outw,outh,N):
    ox=cx-ax/s; oy=cy-ay/s
    if N>=10000 and s<4.0:
        x0=ox*4; y0=oy*4; wm=outw/s*4; hm=outh/s*4
        # affine sample from master
        sc=outw/wm
        M=np.array([[sc,0,-x0*sc],[0,sc,-y0*sc]],np.float32)
        xi0=int(max(0,math.floor(x0))); xi1=int(min(8640,math.ceil(x0+wm))); yi0=int(max(0,math.floor(y0))); yi1=int(min(8640,math.ceil(y0+hm)))
        out=np.empty((outh,outw,3),np.uint8); out[:]=BGu
        if xi1>xi0 and yi1>yi0:
            crop=np.asarray(master[yi0:yi1,xi0:xi1])
            dw=max(1,int(round((xi1-xi0)*sc))); dh=max(1,int(round((yi1-yi0)*sc)))
            rs=cv2.resize(crop,(dw,dh),interpolation=cv2.INTER_AREA)
            px=int(round((xi0-x0)*sc)); py=int(round((yi0-y0)*sc))
            ax0=max(0,px); ay0=max(0,py); ax1=min(outw,px+dw); ay1=min(outh,py+dh)
            if ax1>ax0 and ay1>ay0: out[ay0:ay1,ax0:ax1]=rs[ay0-py:ay1-py,ax0-px:ax1-px]
        return out
    return render_rect(ox,oy,s,outw,outh,N)

def checker(h,w,q=36):
    yy,xx=np.mgrid[0:h,0:w]; m=((yy//q+xx//q)%2==0)
    out=np.empty((h,w,3),np.uint8); out[m]=(236,236,238); out[~m]=(196,196,200); return out

def src_scene(t):
    vp=np.empty((VH,VW,3),np.uint8); vp[:]=C_CVBG
    x0=DX-VX0; y0=DY-VY0
    cut=t>=1.533
    # shadow
    sh=np.zeros((VH,VW),np.float32); sh[y0+10:y0+DS+10,x0+10:x0+DS+10]=1; sh=cv2.GaussianBlur(sh,(0,0),14)
    vp[:]=(vp*(1-0.35*sh[...,None])).astype(np.uint8)
    reg=vp[y0:y0+DS,x0:x0+DS]
    if not cut:
        reg[:]=srcimg
    else:
        ck=checker(DS,DS); al=cutA[...,None]
        reg[:]=(srcimg*al+ck*(1-al)).astype(np.uint8)
    return vp,x0,y0

def draw_src_overlays(vp,t,x0,y0):
    # selection box on whole doc (t<0.337+), path, cut outline
    if t<0.4:
        pts=[(x0,y0),(x0+DS/2,y0),(x0+DS,y0),(x0+DS,y0+DS/2),(x0+DS,y0+DS),(x0+DS/2,y0+DS),(x0,y0+DS),(x0,y0+DS/2)]
        cv2.rectangle(vp,(x0,y0),(x0+DS,y0+DS),BLUE,3,cv2.LINE_AA)
        for p in pts: sq_handle(vp,*p)
    if T_PEN<=t<1.533:
        # anchors placed
        tk=(t-T_PEN)/(T_CLOSE-0.05-T_PEN)*KA
        n=int(min(KA,math.floor(tk)+1))
        pts=[(a[0]-VX0,a[1]-VY0) for a in anch[:n]]
        cx_,cy_,_=cursor(t)
        if t<T_CLOSE-0.02 and n>=1:
            pts2=pts+[(cx_-VX0,cy_-VY0)]
            poly(vp,pts2,BLUE,3,False)
        elif n>=1:
            poly(vp,pts,BLUE,3,True,fill=(90,140,255),alpha=0.18)
        for p in pts: sq_handle(vp,p[0],p[1],7)
    if t>=1.533:
        poly(vp,[(a[0]-VX0,a[1]-VY0) for a in cdd],BLUE,3,True)
        b=(DX-VX0,DY-VY0)
        # bbox handles of cutout
        bx0=DX+ (BB[0]+0.5)*1024*DS/1024-VX0; bx1=DX+(BB[1]+0.5)*DS-VX0; by0=DY+(BB[2]+0.5)*DS-VY0; by1=DY+(BB[3]+0.5)*DS-VY0
        poly(vp,[(bx0,by0),(bx1,by0),(bx1,by1),(bx0,by1)],BLUE,2,True)
        for p in [(bx0,by0),(bx1,by0),(bx1,by1),(bx0,by1),((bx0+bx1)/2,by0),((bx0+bx1)/2,by1),(bx0,(by0+by1)/2),(bx1,(by0+by1)/2)]: sq_handle(vp,*p)
        label_box(vp,x0+DS-350-100+330-120,y0+DS-70,'Mask applied',21)

def tile_poly(i,cam,k=1.0,off=(0,0)):
    s=s_of(cam[2]); th=math.radians(tiles['ang'][i]); c,sn=math.cos(th),math.sin(th)
    sx,sy=w2s(tiles['cx'][i],tiles['cy'][i],cam); sz=tiles['sz'][i]*s*k
    pts=[]
    for u,v in CN:
        x=u*sz; y=v*sz; pts.append((sx-VX0+x*c-y*sn+off[0],sy-VY0+x*sn+y*c+off[1]))
    return pts
def tile_box(vp,i,cam,off=(0,0)):
    s=s_of(cam[2]); sz=tiles['sz'][i]*s
    bw=(BB[1]-BB[0])*sz*1.02; bh=(BB[3]-BB[2])*sz*1.02
    ccx=(BB[0]+BB[1])/2*sz; ccy=(BB[2]+BB[3])/2*sz
    th=math.radians(tiles['ang'][i]); c,sn=math.cos(th),math.sin(th)
    sx,sy=w2s(tiles['cx'][i],tiles['cy'][i],cam)
    bx=sx-VX0+ccx*c-ccy*sn+off[0]; by=sy-VY0+ccx*sn+ccy*c+off[1]
    rot_box(vp,bx,by,bw,bh,tiles['ang'][i])

def fmt_tf(i):
    return (str(int(tiles['cx'][i]*4)),str(int(tiles['cy'][i]*4)),str(int(tiles['sz'][i]*3.1)),str(int(tiles['sz'][i]*4.0)),f"{tiles['ang'][i]:.1f}°",'100%')

def state(t):
    st={}
    n=count(t); st['count']=n
    st['zoom']=zoom_label(t)
    ui_phase='src' if t<1.75 else 'cv'
    if t<0.418: tool=(0,'Move')
    elif t<1.75: tool=(5,'Pen')
    elif t<2.633: tool=(11,'Duplicate')
    elif t<4.0: tool=(12,'Repeat')
    elif t<8.0: tool=(0,'Move')
    else: tool=(11,'Duplicate')
    st['tool']=tool
    st['snap']=t>=0.40
    st['pop']=2.633<=t<4.0
    if t<0.418: st['status']='Select object'
    elif t<1.533: st['status']='Draw path'
    elif t<1.75: st['status']='Layer mask'
    elif t<2.633: st['status']='Duplicate'
    elif t<4.0: st['status']='Populate'
    elif t<8.0: st['status']='Move'
    else: st['status']='Place instance'
    # selected tile
    seli=None
    if 1.75<=t<2.633: seli=min(3,max(0,n-1))
    elif 2.633<=t<4.0: seli=3
    elif 4.0<=t<8.0:
        k=sel_key(t); seli=k[1] if k else None
    elif t>=8.0:
        seli=None
        for k in range(3):
            if t>=TP[k]: seli=last3[k]
        if seli is None: seli=last3[0]
    st['sel']=seli
    cam=cam_ui(t) if t>=1.75 else None
    st['cam']=cam
    if ui_phase=='src':
        st['nav']='doc'; st['nav_xy']=(0.5,0.5); st['nav_w']=0.5
        st['tf']=('0','0','700','700','0.0°','100%')
        st['layers']=[('folder','Portrait  01',False,False,None),('thumb','Source',True,False,SRCTH),('thumb','Paper',False,True,PAPTH)]
        st['ruler']=(DX,DY,1.6,0,0)
    else:
        st['nav']='grid'; st['nav_xy']=(cam[0]/2160,cam[1]/2160); st['nav_w']=cam[2]/2160
        i=seli if seli is not None else 3
        st['tf']=fmt_tf(i)
        st['layers']=[('folder','Portrait  01',False,False,None),('thumb','Face  %05d'%(i+1),True,False,thumb(i)),('folder','Instances',False,False,None),('thumb','Source',False,True,SRCTH),('thumb','Paper',False,True,PAPTH)]
        s=s_of(cam[2]); st['ruler']=(VX0+VW/2,VY0+VH/2,s/4.0,cam[0]*4,cam[1]*4)
    return st

ZI=PchipInterpolator([10.0,10.25,10.75,11.25,11.75,12.25,12.75,12.97],np.log([VWDIVE,VWDIVE*1.12,VWDIVE*2.0,420.,950.,1450.,2000.,2160.]))
def full_cam(t):
    # returns (cx,cy,vw)
    if t<9.78: return CAM8
    if t<10.0:
        u=ease((t-9.78)/0.22)
        return (CAM8[0]+(FPOS[0]-CAM8[0])*u,CAM8[1]+(FPOS[1]-CAM8[1])*u,math.exp(math.log(CAM8[2])+(math.log(VWDIVE)-math.log(CAM8[2]))*u))
    if t<12.97:
        vw=float(math.exp(ZI(t)))
        q=ease((t-11.4)/(12.97-11.4))
        return (FPOS[0]+(1080-FPOS[0])*q,FPOS[1]+(1080-FPOS[1])*q,vw)
    return (1080.,1080.,2160.)

def render_frame(k):
    t=k/FPS
    if t>=9.78:
        w=ease((t-9.78)/0.07)
        cx,cy,vw=full_cam(t)
        s_ui=VW/vw; s_full=S/vw
        s=s_ui+(s_full-s_ui)*w
        ax=(VX0+VW/2)+(S/2-(VX0+VW/2))*w; ay=(VY0+VH/2)+(S/2-(VY0+VH/2))*w
        sc=scene(cx,cy,s,ax,ay,S,S,10000)
        if w>=1.0 and t>=9.85: return sc
        # UI frame
        st=state(9.7699); st['count']=10000; st['status']='Place instance'
        base=static_chrome(*st['tool'],st['snap'],st['pop'])
        # keep ui static during fade
        ch=dynamic_chrome(base,st)
        ui=ch.copy(); ui[VY0:VY1,VX0:VX1]=sc[VY0:VY1,VX0:VX1]
        a=1-min(1,(t-9.78)/0.07)
        return (ui.astype(np.float32)*a+sc.astype(np.float32)*(1-a)).astype(np.uint8)
    st=state(t)
    cam=st['cam']
    if t<1.75:
        vp,x0,y0=src_scene(t); draw_src_overlays(vp,t,x0,y0)
    else:
        s=s_of(cam[2])
        vp=scene(cam[0],cam[1],s,VW/2,VH/2,VW,VH,st['count'])
        i=st['sel']
        if t<2.633:
            tile_box(vp,i,cam)
            cxx,cyy,_=cursor(t); label_box(vp,cxx-VX0+55,cyy-VY0+40,'Alt  +  Drag',20)
        elif t<4.0:
            popup(vp,st['count']/100.0,VW//2,VH-125)
        elif t<8.0:
            kk=sel_key(t)
            off=(0,0); mode=None
            for (da,db,_m) in DRAGS:
                if kk and abs(kk[0]-da)<1e-6 and t>=da: u=ease((t-da)/(db-da)); off=(-70*u,55*u); mode=_m
            if mode=='g':
                px,py_=w2s(*tcen(i),cam)
                gx,gy=px-VX0+off[0],py_-VY0+off[1]
                cv2.line(vp,(int(gx),0),(int(gx),VH),(255,90,210),2,cv2.LINE_AA); cv2.line(vp,(0,int(gy)),(VW,int(gy)),(255,90,210),2,cv2.LINE_AA)
                label_box(vp,gx+60,gy+70,'X: %+.1f   Y: %+.1f'%(off[0]*0.75,off[1]*0.78),20)
                tile_box(vp,i,cam,off)
            elif mode=='s':
                poly(vp,tile_poly(i,cam,1.0,off),BLUE,4,True)
                px,py_=w2s(*tcen(i),cam)
                cv2.circle(vp,(int(px-VX0+off[0]),int(py_-VY0+off[1])),26,BLUE,3,cv2.LINE_AA)
                label_box(vp,px-VX0+off[0]+30,py_-VY0+off[1]+10,'Snapped',20)
            else:
                tile_box(vp,i,cam,off)
        else:
            for kx in range(3):
                if TA[kx]<=t<TP[kx]:
                    pts=tile_poly(last3[kx],cam,1.0)
                    poly(vp,pts,BLUE,4,True,fill=(255,250,245),alpha=0.55)
                    cxx,cyy,_=cursor(t); label_box(vp,cxx-VX0+55,cyy-VY0+40,'Place copy',20)
    st_=static_chrome(st['tool'][0],st['tool'][1],st['snap'],st['pop'])
    ch=dynamic_chrome(st_,st)
    ch[VY0:VY1,VX0:VX1]=vp
    cx_,cy_,kind=cursor(t)
    # ripples & pen ring
    for tc in CLICKS:
        u=(t-tc)/0.30
        if 0<=u<1:
            px,py,_=cursor(tc)
            ov=ch.copy(); cv2.circle(ov,(int(px),int(py)),int(14+56*u),(130,190,255),4,cv2.LINE_AA)
            al=(1-u)*0.9; ch[:]=(ch*(1-al)+ov*al).astype(np.uint8)
    if 0.43<=t<1.533:
        cv2.circle(ch,(int(cx_),int(cy_)),20,BLUE,3,cv2.LINE_AA)
    draw_cursor(ch,cx_,cy_,kind)
    return ch
