
import numpy as np, cv2, math
from PIL import Image, ImageDraw, ImageFont
S=2160
VX0,VX1,VY0,VY1=90,1746,181,2102
VW,VH=VX1-VX0,VY1-VY0
FP='/usr/share/fonts/truetype/sand-box/google/Noto Sans/NotoSans-VariableFont_wdth,wght.ttf'
_fc={}
def F(sz,w=400):
    k=(sz,w)
    if k not in _fc:
        f=ImageFont.truetype(FP,sz); f.set_variation_by_axes([w,100]); _fc[k]=f
    return _fc[k]
C_MENU=(30,31,34); C_OPT=(38,39,42); C_PANEL=(38,39,42); C_DIV=(20,21,24); C_FIELD=(30,31,34)
C_BLUE=(62,140,246); C_BTN=(50,123,220); C_SELROW=(51,72,102); C_SELICON=(47,79,118)
C_TXT=(222,224,228); C_DIM=(150,152,158); C_CVBG=(55,56,59)
ICON=(214,215,219)

def tx(d,xy,s,f,fill=C_TXT,anchor='lm'):
    d.text(xy,s,font=f,fill=fill,anchor=anchor)

def icon(d,i,cx,cy,col=ICON,sc=1.0):
    k=sc; w=max(2,int(round(3*k)))
    def P(*pts): return [(cx+x*k,cy+y*k) for x,y in pts]
    if i==0:
        d.polygon(P((-11,-15),(-11,13),(-4,7),(1,18),(6,16),(1,6),(10,6)),fill=col)
    elif i==1:
        d.line(P((0,-16),(0,16)),fill=col,width=w); d.line(P((-16,0),(16,0)),fill=col,width=w)
        for a,b in ((0,-16),(0,16)): d.polygon(P((a-6,b*0.62),(a+6,b*0.62),(a,b)),fill=col)
        for a,b in ((-16,0),(16,0)): d.polygon(P((a*0.62,b-6),(a*0.62,b+6),(a,b)),fill=col)
    elif i==2:
        d.ellipse([cx-14*k,cy-14*k,cx+14*k,cy+6*k],outline=col,width=w); d.line(P((-6,6),(-9,15),(-4,17)),fill=col,width=w)
    elif i==3:
        d.line(P((-7,-16),(-7,8),(16,8)),fill=col,width=w); d.line(P((-16,-7),(7,-7),(7,16)),fill=col,width=w)
    elif i==4:
        d.polygon(P((-2,-16),(8,-6),(10,6),(-10,16),(-10,2)),outline=col,width=w); d.line(P((-10,16),(-2,4)),fill=col,width=w)
    elif i==5:
        d.line(P((-13,10),(-2,-6),(13,2)),fill=col,width=w)
        for x,y in ((-13,10),(-2,-6),(13,2)): d.ellipse([cx+(x-4)*k,cy+(y-4)*k,cx+(x+4)*k,cy+(y+4)*k],fill=col)
    elif i==6:
        d.line(P((-12,14),(10,-14)),fill=col,width=int(5*k)); d.line(P((-14,17),(-9,10)),fill=col,width=w)
    elif i==7:
        d.line(P((-12,14),(2,0)),fill=col,width=w); d.ellipse([cx-2*k,cy-14*k,cx+14*k,cy+2*k],outline=col,width=w)
    elif i==8:
        d.line(P((-14,-13),(14,-13)),fill=col,width=w); d.line(P((0,-13),(0,15)),fill=col,width=w)
    elif i==9:
        d.rectangle([cx-14*k,cy-12*k,cx+14*k,cy+12*k],outline=col,width=w)
    elif i==10:
        d.ellipse([cx-15*k,cy-6*k,cx+1*k,cy+10*k],outline=col,width=w); d.rectangle([cx-4*k,cy-12*k,cx+15*k,cy+8*k],outline=col,width=w)
    elif i==11:
        d.rounded_rectangle([cx-14*k,cy-8*k,cx+6*k,cy+14*k],radius=4,outline=col,width=w); d.rounded_rectangle([cx-6*k,cy-15*k,cx+14*k,cy+7*k],radius=4,outline=col,width=w)
    elif i==12:
        for a in (-1,1):
            for b in (-1,1): d.rounded_rectangle([cx+(a*7-6)*k,cy+(b*7-6)*k,cx+(a*7+6)*k,cy+(b*7+6)*k],radius=2,outline=col,width=w)
    elif i==13:
        d.ellipse([cx-13*k,cy-14*k,cx+6*k,cy+5*k],outline=col,width=w); d.line(P((4,4),(14,15)),fill=col,width=int(4*k))
    elif i==14:
        for x in (-10,0,10): d.ellipse([cx+(x-2)*k,cy-2*k,cx+(x+2)*k,cy+2*k],fill=col)

def stack(d,x,y,h):
    d.polygon([(x-h,y-4),(x,y-h+2),(x+h,y-4),(x,y+h-8)],outline=ICON,width=2)
    d.line([(x-h,y+3),(x,y+h-1),(x+h,y+3)],fill=ICON,width=2); d.line([(x-h,y+9),(x,y+h+5),(x+h,y+9)],fill=ICON,width=2)

def checkbox(d,cx,cy,on):
    r=[cx-12,cy-12,cx+12,cy+12]
    if on:
        d.rounded_rectangle(r,radius=5,fill=C_BLUE)
        d.line([(cx-6,cy+0),(cx-2,cy+5),(cx+7,cy-6)],fill=(255,255,255),width=3,joint='curve')
    else:
        d.rounded_rectangle(r,radius=5,fill=(62,63,68))

_static={}
def static_chrome(toolidx,optname,snap,popon):
    key=(toolidx,optname,snap,popon)
    if key in _static: return _static[key]
    im=Image.new('RGB',(S,S),C_PANEL); d=ImageDraw.Draw(im)
    d.rectangle([0,0,S,79],fill=C_MENU)
    d.rectangle([0,79,S,149],fill=C_OPT)
    d.line([(0,79),(S,79)],fill=C_DIV,width=2); d.line([(0,149),(S,149)],fill=C_DIV,width=2)
    # ruler bars
    d.rectangle([71,150,1746,181],fill=C_MENU); d.rectangle([71,150,90,2102],fill=C_MENU)
    # left toolbar
    d.rectangle([0,150,70,2160],fill=C_MENU); d.line([(71,150),(71,2160)],fill=C_DIV,width=2)
    # status
    d.rectangle([0,2102,S,2160],fill=C_PANEL); d.line([(0,2102),(S,2102)],fill=C_DIV,width=2)
    # right panel
    d.rectangle([1747,150,S,2102],fill=C_PANEL); d.line([(1746,150),(1746,2160)],fill=C_DIV,width=3)
    # traffic lights
    for x,c in ((35,(255,95,87)),(72,(254,188,46)),(110,(40,200,64))): d.ellipse([x-13,27,x+13,53],fill=c)
    mf=F(27,400)
    for x,s_ in ((292,'File'),(366,'Edit'),(447,'Object'),(558,'Select'),(660,'View'),(751,'Window'),(881,'Help')):
        tx(d,(x,41),s_,mf)
    tx(d,(173,41),'Mosaic',F(27,700),(235,236,240))
    # title
    tx(d,(1180,41),'Portrait  01.mosaic',F(26,700),(235,236,240)); d.ellipse([1422,35,1434,47],fill=(160,162,168))
    # undo & fullscreen icons
    cx,cy=1838,40
    d.line([(cx+10,cy-6),(cx-6,cy-6)],fill=C_DIM,width=3); d.line([(cx-6,cy-6),(cx-6,cy-6)],fill=C_DIM)
    d.polygon([(cx-18,cy-6),(cx-6,cy-16),(cx-6,cy+4)],fill=C_DIM)
    d.arc([cx-14,cy-14,cx+16,cy+14],-90,90,fill=C_DIM,width=3)
    cx=1921
    for sx in (-1,1):
        for sy in (-1,1):
            d.line([(cx+sx*15,40+sy*5),(cx+sx*15,40+sy*15),(cx+sx*5,40+sy*15)],fill=(205,206,210),width=3)
    d.rounded_rectangle([1980,13,2135,65],radius=8,fill=C_BTN); tx(d,(2057,40),'Export',F(27,600),(255,255,255),'mm')
    # options bar
    icon(d,toolidx if toolidx!=12 else 12,37,114,sc=0.95)
    tx(d,(86,114),optname,F(27,700),(235,236,240))
    d.line([(251,106),(262,114),(273,106)],fill=C_DIM,width=3)
    d.line([(292,92),(292,136)],fill=(80,82,88),width=2)
    of=F(26,400)
    checkbox(d,340,114,True); tx(d,(368,114),'Auto-select',of)
    checkbox(d,584,114,True); tx(d,(612,114),'Show controls',of)
    checkbox(d,882,114,snap); tx(d,(911,114),'Snap',of,(205,206,210) if snap else C_DIM)
    icon(d,11,1191,114,sc=0.78); tx(d,(1225,114),'Duplicate',of)
    if popon: d.rounded_rectangle([1445,92,1650,136],radius=7,fill=(46,118,214))
    icon(d,12,1473,114,sc=0.75,col=(240,244,250) if popon else ICON); tx(d,(1507,114),'Populate',of,(240,244,250) if popon else C_TXT)
    tx(d,(1990,114),'Align',of,C_DIM); d.line([(2060,108),(2068,116),(2076,108)],fill=C_TXT,width=3)
    # toolbar icons
    for i in range(15):
        y=198+66.9*i
        if i==toolidx: d.rounded_rectangle([8,y-26,62,y+26],radius=8,fill=C_SELICON)
        icon(d,i,35,int(y),col=(240,244,250) if i==toolidx else ICON,sc=0.9)
    # swatches
    d.rectangle([30,1254,62,1286],fill=(24,25,28),outline=(235,236,240),width=2)
    d.rectangle([12,1238,44,1270],fill=(250,248,246),outline=(24,25,28),width=2)
    # right panel static
    tx(d,(1780,188),'Design',F(26,600),(240,242,246)); tx(d,(1913,188),'Library',F(26,400),C_DIM)
    d.rounded_rectangle([1777,227,1867,233],radius=3,fill=(110,170,250))
    for x in (2100,2113,2126): d.ellipse([x-3,187,x+3,193],fill=ICON)
    # Instances header
    stack(d,1798,286,14)
    tx(d,(1836,286),'Instances',F(25,500),(205,207,212))
    d.line([(1747,492),(S,492)],fill=C_DIV,width=3)
    tx(d,(1782,542),'Navigator',F(26,500),(205,207,212))
    for dx,dy in ((0,0),):
        x,y=2116,542
        for sx in (-1,1):
            for sy in (-1,1): d.line([(x+sx*12,y+sy*4),(x+sx*12,y+sy*12),(x+sx*4,y+sy*12)],fill=ICON,width=3)
    d.rounded_rectangle([1778,593,2122,945],radius=14,fill=(22,23,26))
    tx(d,(1782,982),'Zoom',F(21,400),C_DIM)
    d.line([(1747,1023),(S,1023)],fill=C_DIV,width=3)
    tx(d,(1782,1077),'Transform',F(26,500),(205,207,212))
    for x in (2101,2115,2129): d.ellipse([x-3,1074,x+3,1080],fill=C_DIM)
    for (x0,x1,yc,lab) in ((1777,1940,1154,'X'),(1959,2122,1154,'Y'),(1777,1940,1236,'W'),(1959,2122,1236,'H'),(1777,1940,1318,'R'),(1959,2122,1318,'α')):
        d.rounded_rectangle([x0,yc-28,x1,yc+28],radius=10,fill=C_FIELD); tx(d,(x0+24,yc),lab,F(22,400),C_DIM)
    d.line([(1747,1398),(S,1398)],fill=C_DIV,width=3)
    tx(d,(1783,1445),'Layers',F(26,500),(205,207,212))
    d.line([(2046,1445),(2070,1445)],fill=ICON,width=3); d.line([(2058,1433),(2058,1457)],fill=ICON,width=3)
    for x in (2100,2113,2126): d.ellipse([x-3,1442,x+3,1448],fill=C_DIM)
    d.rounded_rectangle([1775,1495,2126,1550],radius=10,fill=C_FIELD); tx(d,(1793,1523),'Normal',F(22,400),C_TXT)
    d.line([(1922,1516),(1930,1524),(1938,1516)],fill=C_TXT,width=3); tx(d,(2105,1523),'100%',F(22,400),C_TXT,'rm')
    d.line([(1747,1574),(S,1574)],fill=C_DIV,width=3)
    d.line([(1747,2030),(S,2030)],fill=C_DIV,width=3)
    for i,x in enumerate((1805,1880,1960,2039,2117)):
        y=2070
        if i==0:
            stack(d,x,y,15)
        elif i==1: d.rounded_rectangle([x-15,y-10,x+15,y+12],radius=3,outline=ICON,width=3)
        elif i==2: d.line([(x-11,y),(x+11,y)],fill=ICON,width=3); d.line([(x,y-11),(x,y+11)],fill=ICON,width=3)
        elif i==3: d.rounded_rectangle([x-8,y-4,x+8,y+12],radius=3,outline=ICON,width=3); d.arc([x-6,y-14,x+6,y+0],180,360,fill=ICON,width=3)
        else:
            for dx in (-10,0,10): d.ellipse([x+dx-2,y-2,x+dx+2,y+2],fill=C_DIM)
    # status
    sf=F(22,400)
    tx(d,(1942,2130),'sRGB IEC61966-2.1',sf,C_DIM)
    tx(d,(264,2130),'RGB / 8',F(22,500),C_DIM)
    tx(d,(402,2130),'8,640 × 8,640 px',sf,C_DIM)
    arr=np.array(im)
    _static[key]=arr
    return arr

NAV_X0,NAV_Y0=1800,618
def dynamic_chrome(base,st):
    im=Image.fromarray(base.copy()); d=ImageDraw.Draw(im)
    # count
    cnt=st['count']; cs=f"{cnt:,}"
    done=cnt>=10000
    tx(d,(1780,366),cs,F(62,500),(255,255,255))
    tx(d,(2118,380),'/ 10,000',F(28,400),C_DIM,'rm')
    d.rounded_rectangle([1778,434,2122,442],radius=4,fill=(63,64,69))
    fw=int(344*min(1,cnt/10000.0))
    if fw>=6: d.rounded_rectangle([1778,434,1778+fw,442],radius=4,fill=(80,205,120) if done else (62,140,246))
    if done:
        cx,cy=2090,360
        d.ellipse([cx-17,cy-17,cx+17,cy+17],fill=(60,190,110)); d.line([(cx-8,cy),(cx-2,cy+7),(cx+9,cy-7)],fill=(255,255,255),width=4)
    # zoom label
    tx(d,(2118,982),st['zoom'],F(22,500),(235,236,240),'rm')
    # navigator
    if st['nav']=='doc':
        d.rectangle([1800,618,2100,918],fill=(58,59,64)); d.rectangle([1800,618,2100,918],outline=(86,88,94),width=3)
        d.rectangle([1811,630,2087,905],fill=(56,80,115),outline=(110,170,250),width=3)
        d.line([(1949,950-340),(1949,950-340)],fill=(255,255,255)); d.line([(1944,759),(1954,759)],fill=(235,236,240),width=2); d.line([(1949,754),(1949,764)],fill=(235,236,240),width=2)
    else:
        d.rectangle([1800,618,2100,918],fill=(46,47,52),outline=(92,94,100),width=3)
        for i in range(1,8):
            q=1800+37.5*i; d.line([(q,618),(q,918)],fill=(58,60,66),width=2); d.line([(1800,618+37.5*i),(2100,618+37.5*i)],fill=(58,60,66),width=2)
        mx=NAV_X0+st['nav_xy'][0]*300; my=NAV_Y0+st['nav_xy'][1]*300; hw=max(13,st['nav_w']*150)
        d.rectangle([mx-hw,my-hw,mx+hw,my+hw],fill=(40,60,90),outline=(110,170,250),width=3)
        d.line([(mx-6,my),(mx+6,my)],fill=(235,236,240),width=2); d.line([(mx,my-6),(mx,my+6)],fill=(235,236,240),width=2)
    # transform values
    tv=st['tf']
    for (x0,yc,val) in ((1777,1154,tv[0]),(1959,1154,tv[1]),(1777,1236,tv[2]),(1959,1236,tv[3]),(1777,1318,tv[4]),(1959,1318,tv[5])):
        tx(d,(x0+66,yc),val,F(22,400),(228,229,233))
    # layers
    rows=st['layers']  # list of (kind,label,selected,locked,thumb)
    for i,(kind,label,sel,lock,thumb) in enumerate(rows):
        y=1621+83*i
        if sel: d.rectangle([1747,y-41,S,y+41],fill=C_SELROW)
        # eye
        d.ellipse([1768,y-6,1790,y+6],outline=(225,226,230),width=3); d.ellipse([1774,y-3,1784,y+3],fill=(225,226,230))
        if kind=='folder':
            d.rounded_rectangle([1833,y-11,1862,y+11],radius=3,outline=ICON,width=3); d.line([(1833,y-4),(1862,y-4)],fill=ICON,width=2)
        else:
            im.paste(thumb,(1823,y-26))
        tx(d,(1891,y),label,F(22,700 if label=='Portrait  01' else 400),(235,236,240) if sel or label.startswith('Portrait') else (215,217,221))
        if lock:
            d.rounded_rectangle([2102,y-3,2122,y+13],radius=3,outline=ICON,width=3); d.arc([2105,y-14,2119,y+2],180,360,fill=ICON,width=3)
    # status text
    tx(d,(908,2130),st['status'],F(22,400),(200,202,207),'mm')
    tx(d,(37,2130),st['zoom'],F(22,500),(225,226,230))
    # rulers
    ruler(d,st['ruler'])
    return np.array(im)

def ruler(d,r):
    # r: (origin_screen_x, origin_screen_y, px_per_unit, unit0_x, unit0_y)
    ox,oy,ppu,ux,uy=r
    # nice step
    for stp in (1,2,5,10,20,50,100,200,500,1000,2000,5000):
        if stp*ppu>=130: break
    mi=stp/5.0
    u=math.floor((VX0-ox)/ppu/mi+ux/mi)*mi - 0
    lf=F(16,400)
    n=0
    x0=ux+(VX0-ox)/ppu; x1=ux+(VX1-ox)/ppu
    v=math.floor(x0/mi)*mi
    while v<=x1:
        x=ox+(v-ux)*ppu
        if VX0<=x<=VX1:
            major=abs(v/stp-round(v/stp))<1e-6
            d.line([(x,181),(x,181-(12 if major else 6))],fill=(150,152,158),width=1)
            if major: tx(d,(x+5,160),f"{int(round(v)):d}",lf,(190,192,197))
        v+=mi
    y0=uy+(VY0-oy)/ppu; y1=uy+(VY1-oy)/ppu
    v=math.floor(y0/mi)*mi
    while v<=y1:
        y=oy+(v-uy)*ppu
        if VY0<=y<=VY1:
            major=abs(v/stp-round(v/stp))<1e-6
            d.line([(90,y),(90-(12 if major else 6),y)],fill=(150,152,158),width=1)
        v+=mi

def thumb_img(rgbtile,bg=(70,72,78)):
    im=Image.new('RGB',(48,52),bg)
    im.paste(rgbtile,(0,0))
    return im

# ---------- overlays on the viewport array (local coords) -------------
BLUE=(74,158,255)
def sq_handle(img,x,y,r=7):
    cv2.rectangle(img,(int(x-r),int(y-r)),(int(x+r),int(y+r)),(255,255,255),-1,cv2.LINE_AA)
    cv2.rectangle(img,(int(x-r),int(y-r)),(int(x+r),int(y+r)),BLUE,3,cv2.LINE_AA)

def rot_box(img,cx,cy,w,h,ang,handles=True):
    th=math.radians(ang); c,s=math.cos(th),math.sin(th)
    def R(x,y): return (cx+x*c-y*s,cy+x*s+y*c)
    pts=[R(-w/2,-h/2),R(w/2,-h/2),R(w/2,h/2),R(-w/2,h/2)]
    p=np.array(pts,np.float32)
    cv2.polylines(img,[np.round(p*16).astype(np.int32)],True,BLUE,3,cv2.LINE_AA,shift=4)
    if handles:
        mids=[R(0,-h/2),R(w/2,0),R(0,h/2),R(-w/2,0)]
        for q in pts+mids: sq_handle(img,*q)

def poly(img,pts,color,th=3,closed=True,fill=None,alpha=0.25):
    p=np.round(np.array(pts,np.float32)*16).astype(np.int32)
    if fill is not None:
        ov=img.copy(); cv2.fillPoly(ov,[np.round(np.array(pts)).astype(np.int32)],fill,cv2.LINE_AA)
        img[:]=(img*(1-alpha)+ov*alpha).astype(np.uint8)
    cv2.polylines(img,[p],closed,color,th,cv2.LINE_AA,shift=4)

def label_box(img,x,y,text,size=21,pad=(14,8),fillc=(28,29,32),txt=(240,241,244),anchor='l'):
    im=Image.fromarray(img); d=ImageDraw.Draw(im)
    f=F(size,500); w=d.textlength(text,font=f)
    x0=x if anchor=='l' else x-w/2-pad[0]
    d.rounded_rectangle([x0,y,x0+w+2*pad[0],y+size+2*pad[1]+4],radius=7,fill=fillc,outline=(70,72,78))
    d.text((x0+pad[0],y+pad[1]+size/2+2),text,font=f,fill=txt,anchor='lm')
    img[:]=np.array(im)

def popup(img,pct,cxm,y):
    im=Image.fromarray(img); d=ImageDraw.Draw(im)
    x0=cxm-297; x1=cxm+297
    d.rounded_rectangle([x0,y,x1,y+98],radius=12,fill=(28,29,32),outline=(66,68,74),width=2)
    d.text((x0+30,y+36),'Populating canvas',font=F(26,500),fill=(240,241,244),anchor='lm')
    d.text((x1-30,y+36),f"{int(pct)}%",font=F(26,500),fill=(110,170,250),anchor='rm')
    d.rounded_rectangle([x0+30,y+68,x1-30,y+74],radius=3,fill=(63,64,69))
    fw=int((x1-x0-60)*pct/100.0)
    if fw>6: d.rounded_rectangle([x0+30,y+68,x0+30+fw,y+74],radius=3,fill=(62,140,246))
    img[:]=np.array(im)

def draw_cursor(img,x,y,kind='arrow'):
    k=1.0
    pts=np.array([(0,0),(0,50),(12,39),(21,59),(30,55),(21,36),(37,36)],np.float32)*k+np.array([x,y],np.float32)
    sh=pts+np.array([3,4],np.float32)
    ov=img.copy(); cv2.fillPoly(ov,[np.round(sh*16).astype(np.int32)],(0,0,0),cv2.LINE_AA,shift=4)
    img[:]=(img*0.72+ov*0.28).astype(np.uint8)
    cv2.fillPoly(img,[np.round(pts*16).astype(np.int32)],(255,255,255),cv2.LINE_AA,shift=4)
    cv2.polylines(img,[np.round(pts*16).astype(np.int32)],True,(20,20,22),3,cv2.LINE_AA,shift=4)
    if kind=='dup':
        bx,by=x+40,y+46
        cv2.rectangle(img,(int(bx-14),int(by-10)),(int(bx+5),int(by+12)),(255,255,255),-1,cv2.LINE_AA)
        cv2.rectangle(img,(int(bx-14),int(by-10)),(int(bx+5),int(by+12)),(20,20,22),2,cv2.LINE_AA)
        cv2.rectangle(img,(int(bx-6),int(by-16)),(int(bx+14),int(by+4)),(255,255,255),-1,cv2.LINE_AA)
        cv2.rectangle(img,(int(bx-6),int(by-16)),(int(bx+14),int(by+4)),(20,20,22),2,cv2.LINE_AA)
