
import sys; sys.path.insert(0,'/workspace/mosaic2/v2')
from mlib2 import *
import time
rng=np.random.default_rng(7)
bp,Lm=pickle.load(open(D2+'layout_raw.pkl','rb'))
T0=np.load(D2+'target.npy'); M=np.load(D2+'Bfit_mask.npy')
# first 4: base tiles near face spaced apart
face=np.array([1000.,470.])
db=np.hypot(bp[:,0]-face[0],bp[:,1]-face[1]); cand=np.argsort(db)
first=[cand[0]]
for c in cand[1:]:
    if all(np.hypot(*(bp[c,:2]-bp[f,:2]))>=62 for f in first): first.append(c)
    if len(first)==4: break
first=np.array(first); print('first4',bp[first,:2].tolist())
restb=np.setdiff1d(np.arange(len(bp)),first); restb=restb[rng.permutation(len(restb))]
# last 3 main near cheek
cheek=np.array([950.,560.])
cm=np.where(Lm[:,2]>=26)[0]
Fi=cm[np.argmin(np.hypot(Lm[cm,0]-cheek[0],Lm[cm,1]-cheek[1]))]
dn=np.hypot(Lm[:,0]-Lm[Fi,0],Lm[:,1]-Lm[Fi,1]); dn[Fi]=1e9
nb=np.argsort(dn)[:2]
# make the two neighbours 35-70 apart from F and each other if possible
last3=[nb[1],nb[0],Fi]
restm=np.setdiff1d(np.arange(len(Lm)),last3); restm=restm[rng.permutation(len(restm))]
P=np.vstack([bp[first],bp[restb],Lm[restm],Lm[last3]]).astype(np.float32)
n=len(P); print('n',n)
tiles=dict(cx=P[:,0].copy(),cy=P[:,1].copy(),sz=P[:,2].copy(),ang=rng.uniform(-25,25,n).astype(np.float32))
tiles['order_bounds']=dict(first=4,base=len(bp),main_end=n-3)
tiles['F']=P[-1].copy(); tiles['last3']=P[-3:].copy()
lv,Mean,_,_=load_src()
blurs={s:(cv2.GaussianBlur(T0*M[...,None],(0,0),s)/np.maximum(cv2.GaussianBlur(M,(0,0),s)[...,None],1e-3)) for s in (3,5,8,12)}
def pick(imdict,sz,x,y,f):
    keys=sorted(imdict); res=np.zeros((len(x),3),np.float32)
    for i in range(len(x)):
        k=min(keys,key=lambda q:abs(q-sz[i]*f)); res[i]=imdict[k][min(W-1,int(y[i])),min(W-1,int(x[i]))]
    return res
tiles['T']=pick(blurs,tiles['sz'],tiles['cx'],tiles['cy'],0.35)
base=tiles['T'].copy()
OUT=1080
Ts=cv2.resize(T0,(OUT,OUT),interpolation=cv2.INTER_AREA); Ms=cv2.resize(M,(OUT,OUT),interpolation=cv2.INTER_AREA)
PAPER=BG
for it in range(10):
    img=render(tiles,lv,Mean,None,W/2,W/2,W,OUT)
    err=(Ts-img)*Ms[...,None]
    errs={}
    for s in (1.5,2.5,4,6):
        den=np.maximum(cv2.GaussianBlur(Ms,(0,0),s)[...,None],1e-3)
        errs[s*2*1.0]=cv2.resize(cv2.GaussianBlur(err,(0,0),s)/den,(W,W),interpolation=cv2.INTER_LINEAR)
    e=pick(errs,tiles['sz'],tiles['cx'],tiles['cy'],0.28)
    tiles['T']=np.clip(np.clip(tiles['T']+0.7*e,base-50,base+50),2,252)
    mae=np.abs(cv2.GaussianBlur(err,(0,0),3)).sum()/Ms.sum()/3
    print(it,'mae',mae,flush=True)
pickle.dump(tiles,open(D2+'tiles_v2.pkl','wb'))
t0=time.time()
big=render(tiles,lv,Mean,None,W/2,W/2,W,8640)
print('master',time.time()-t0,flush=True)
big8=np.clip(big,0,255).astype(np.uint8); del big
np.save(D2+'master8640.npy',big8)
sm=cv2.resize(big8,(2160,2160),interpolation=cv2.INTER_AREA)
cv2.imwrite(D2+'final2160.png',cv2.cvtColor(sm,cv2.COLOR_RGB2BGR))
print('done')
