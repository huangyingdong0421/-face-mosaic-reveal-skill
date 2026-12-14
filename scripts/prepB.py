
import cv2,numpy as np
from PIL import Image
D='/workspace/mosaic2/v2/'
B=cv2.cvtColor(cv2.imread('/workspace/mosaic2/B.png'),cv2.COLOR_BGR2RGB)
o=np.array(Image.open(D+'B_cut_isnet-general-use.png'))
al=o[...,3].astype(np.float32)/255
m=np.clip((al-0.12)/0.5,0,1)
mb=(m>0.5).astype(np.uint8)
mb=cv2.morphologyEx(mb,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(21,21)))
# fill holes
h,w=mb.shape; ff=np.zeros((h+40,w+40),np.uint8); ff[20:20+h,20:20+w]=mb; pad=np.zeros((h+42,w+42),np.uint8)
cv2.floodFill(ff,pad,(0,0),2)
holes=(ff[20:20+h,20:20+w]==0); mb[holes]=1
m=np.maximum(m*mb, mb.astype(np.float32)*0.0+ (mb>0)*np.clip(m*1.0,0,1))
m=cv2.GaussianBlur(mb.astype(np.float32),(0,0),1.5)
ys,xs=np.where(mb>0); x0,x1,y0,y1=xs.min(),xs.max(),ys.min(),ys.max(); print('bbox',x0,x1,y0,y1)
# fit into 2160 with margin
W=2160; mg=56
sc=min((W-2*mg)/(y1-y0+1),(W-2*mg)/(x1-x0+1)); print('scale',sc)
nw,nh=int((x1-x0+1)*sc),int((y1-y0+1)*sc)
crop=B[y0:y1+1,x0:x1+1]; mc=m[y0:y1+1,x0:x1+1]
crop=cv2.resize(crop,(nw,nh),interpolation=cv2.INTER_LANCZOS4); mc=cv2.resize(mc,(nw,nh),interpolation=cv2.INTER_LINEAR)
ox=(W-nw)//2; oy=(W-nh)//2
canvas=np.zeros((W,W,3),np.float32); M=np.zeros((W,W),np.float32)
canvas[oy:oy+nh,ox:ox+nw]=crop; M[oy:oy+nh,ox:ox+nw]=mc
PAPER=np.array([250,248,246],np.float32)
comp=canvas*M[...,None]+PAPER*(1-M[...,None])
cv2.imwrite(D+'Bfit.png',cv2.cvtColor(np.clip(comp,0,255).astype(np.uint8),cv2.COLOR_RGB2BGR))
np.save(D+'Bfit_rgb.npy',canvas.astype(np.uint8)); np.save(D+'Bfit_mask.npy',M)
cv2.imwrite(D+'Bfit_small.jpg',cv2.cvtColor(cv2.resize(np.clip(comp,0,255).astype(np.uint8),(720,720),interpolation=cv2.INTER_AREA),cv2.COLOR_RGB2BGR))
print('bbox in canvas',ox,oy,nw,nh,'area frac',(M>0.5).mean())
