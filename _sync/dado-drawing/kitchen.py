import cv2,numpy as np,re,cairosvg
from r import hx,G,geo,shade
src=open('d.py').read();i=src.index('rng=');exec(src[i:src.index('def wall(')])
s=open('tm.py').read();a=s.index('def lily(');exec("import cairosvg,re\nWATER='#16384a'\n"+s[a:s.index("GREEN=")])
s=open('thistle.py').read();exec(s[s.index('im=cv2'):s.index("cv2.imwrite('th.png'")])
S=2;PX=14*S/ S  # 14 px per inch in the final picture
P=14*S;W,H=int(120*P),int(87*P)
def box(I,x,y,w,h,col,sh=.0):
    x,y,w,h=[int(round(v*P)) for v in(x,y,w,h)];c=hx(col) if isinstance(col,str) else col
    g=np.linspace(1+sh,1-sh,max(h,1),dtype=np.float32)[:,None,None];I[max(y,0):y+h,max(x,0):x+w]=(c*g)
def tileimg(w,h,col,v=.03):
    global S
    w,h=int(round(w*P)),int(round(h*P));c=np.ones((h,w,3),np.float32)*hx(col)*(1+rng.normal(0,v))
    y,x=np.mgrid[0:h,0:w].astype(np.float32);d=np.minimum(np.minimum(x,w-1-x),np.minimum(y,h-1-y));e=np.clip(d/3.,0,1)
    n=G(rng.normal(0,1,(h//6+3,w//6+3)),2);n=cv2.resize(n/(n.std()+1e-6),(w,h),interpolation=cv2.INTER_CUBIC);c*=(1+.012*n)[...,None]
    c*=(.84+.16*e)[...,None];hl=np.clip(1-np.abs(y-3)/3,0,1)*.12;return c*(1-hl[...,None])+255*hl[...,None]
def put(I,x,y,t):
    x,y=int(round(x*P)),int(round(y*P));I[y:y+t.shape[0],x:x+t.shape[1]]=t
def field(I,x0,y0,x1,y1,pick,grout,base):
    # running bond from the counter up, centered on the stove
    M=np.ones_like(I)*hx(grout);r=0;y=base-3
    while y>y0-3.2:
        x=60-3-6.1875*12-(3.09375 if r%2 else 0);k=0
        while x<x1:
            if x+6>x0:
                t=tileimg(6,3,pick(r,k));X,Y=int(round(x*P)),int(round(y*P));a,b=max(X,0),min(X+t.shape[1],W);c=max(Y,0)
                if b>a and Y+t.shape[0]>c:M[c:Y+t.shape[0],a:b]=t[c-Y:,a-X:b-X]
            x+=6.1875;k+=1
        y-=3.1875;r+=1
    A=[int(round(v*P)) for v in(x0,y0,x1,y1)];I[A[1]:A[3],A[0]:A[2]]=M[A[1]:A[3],A[0]:A[2]]
def door(I,x,y,w,h,c):
    box(I,x,y,w,h,'#8f887a');box(I,x+.12,y+.12,w-.24,h-.24,c,.015);r=2.3
    if h>10:
        box(I,x+r,y+r,w-2*r,h-2*r,'#b3ab9b');box(I,x+r+.12,y+r+.2,w-2*r-.24,h-2*r-.32,np.array(hx(c))*.965,.015)
def kitchen(fn,tilefn,cab):
    I=np.ones((H,W,3),np.float32)*hx('#efe9dc');ct=48.;T0=30.;hood=18.
    # ct = counter height line (36in off floor), uppers end 18in above it, hood 30in above
    tilefn(I,ct,T0,hood)
    for x,w in((0,21),(21,21),(78,21),(99,21)):door(I,x,0,w,30,cab)
    sh=np.linspace(.72,1,int(2.2*P))[:,None,None]
    for x0,x1,y in((0,42,30),(78,120,30),(42,78,hood)):
        a,b,c=int(x0*P),int(x1*P),int(y*P);I[c:c+len(sh),a:b]*=sh
    # hood
    pts=(np.array([[49,0],[71,0],[78,14],[42,14]])*P).astype(np.int32);cv2.fillPoly(I,[pts],[float(v) for v in hx('#c9c3b6')],cv2.LINE_AA);box(I,42,14,36,4,'#d6d0c3',.05);box(I,42,17.7,36,.3,'#77705f')
    # counter, base cabinets, range
    for x in(0,78):
        box(I,x,ct,42,1.5,'#5b4030',.08);box(I,x,ct+1.5,42,.35,'#8d8678')
        for k in(0,21):door(I,x+k,ct+1.8,21,6.5,cab);door(I,x+k,ct+8.4,21,23.4,cab)
        box(I,x,ct+31.8,42,4.2,'#6b6458')
        for k in(10.5,31.5):
            for yy in(ct+5,ct+10):cv2.circle(I,(int((x+k+(8.5 if k<20 else -8.5)*(yy>ct+8))*P),int(yy*P)),int(.55*P),(60.,82.,105.),-1,cv2.LINE_AA)
    for x in(18.8,23.2,96.8,101.2):cv2.circle(I,(int(x*P),int(27*P)),int(.5*P),(60.,82.,105.),-1,cv2.LINE_AA)
    box(I,42,ct+31.8,36,4.2,'#3b362f');box(I,42.2,ct-.6,35.6,33.6,'#2f2e2c',.05);box(I,42.2,ct-.9,35.6,.9,'#1d1c1b')
    for x in(46,56,66):box(I,x,ct-1.7,8,.8,'#191817')
    for k in range(6):cv2.circle(I,(int((46+k*5.6)*P),int((ct+3)*P)),int(1.05*P),(150.,160.,168.),-1,cv2.LINE_AA)
    box(I,45,ct+7,30,.8,'#a8a296');box(I,45,ct+10,30,16,'#3a3936',.05);box(I,49,ct+13,22,9,'#171615',.1);box(I,45,ct+31.8,3,4,'#1d1c1b');box(I,72,ct+31.8,3,4,'#1d1c1b')
    box(I,0,ct+36,120,3,'#8a6242',.1)
    o=cv2.resize(np.clip(I,0,255),(W//S,H//S),interpolation=cv2.INTER_AREA).round().astype(np.uint8);o=o[14*4:14*66];cv2.imwrite(fn,o,[1,91]);return o
def art(a):return cv2.resize(a,(int(6*P),int(6*P)),interpolation=cv2.INTER_AREA).astype(np.float32)
g=6.1875
def panel(I,nx,ny,cy,get,liner,grout):
    w=nx*g-.1875;h=ny*g-.1875;x=60-w/2;y=cy-h/2;m=1.375 if liner else .1875
    box(I,x-m,y-m,w+2*m,h+2*m,grout)
    if liner:
        for yy in(y-1.1875,y+h+.1875):
            for i in range(nx):put(I,x+i*g,yy,tileimg(6,1,liner))
        for xx in(x-1.1875,x+w+.1875):
            for j in range(ny):put(I,xx,y+j*g,tileimg(1,6,liner))
            for yy in(y-1.1875,y+h+.1875):put(I,xx,yy,tileimg(1,1,liner))
    for j in range(ny):
        for i in range(nx):put(I,x+i*g,y+j*g,get(i,j)*(1+rng.normal(0,.025)))
cream=lambda r,k:'#e3d8bf'
gg=shade(geo(),'#14392f','#4d8a70','#b98f55',.9);cv2.imwrite('/home/claude/work/kitchen/geo-green.png',np.clip(gg,0,255).astype(np.uint8));gg=art(gg)
def k1(I,ct,t,h):
    field(I,0,h,120,ct,cream,'#a89c84',ct)
    panel(I,4,3,33.2,lambda i,j:gg,'#0b5a30','#8b826c')
D,M='#16384a','#234f63'
def tl(sp,i):return art(lily(WATER,{n:M for n in sp},seed=i))
TL=[tl([],0),tl([9,7],1),tl([2,10],2),tl([12,4,2,10],3),tl([6,11],4)]
def k2(I,ct,t,h):
    pk=lambda r,k:M if (k*5+r*3)%11 in(0,1,4) else D
    field(I,0,h,120,ct,pk,'#6f7770',ct)
    panel(I,4,3,33.2,lambda i,j:TL[(i*2+j*3)%5],'#0b5a30','#6f7770')
TT=[art(t) for t in T]
def k3(I,ct,t,h):
    y=ct-3.1875-1.1875-6.1875-1.1875+.1875
    field(I,0,h,120,y-.1875,cream,'#a89c84',y-.1875);field(I,0,ct-3.1875,120,ct,cream,'#a89c84',ct)
    box(I,0,y-.1875,120,1+.1875+6+.1875+1+.375,'#a89c84');n=0
    for i in range(-10,10):
        x=60+i*g+.09
        def cl(y,tt):
            X=int(round(x*P));a,b=max(0,X),min(W,X+tt.shape[1]);Y=int(round(y*P))
            if b>a:I[Y:Y+tt.shape[0],a:b]=tt[:,a-X:b-X]
        cl(y,tileimg(6,1,'#4a2814'));cl(y+1.1875,TT[i%2]*(1+rng.normal(0,.02)));cl(y+7.375,tileimg(6,1,'#4a2814'))
def k4(I,ct,t,h):
    # pond as one long band, like the thistle band
    gr='#6f7770';y=ct-2*3.1875-1.1875-6.1875-1.1875+.1875
    pk=lambda r,k:M if (k*5+r*3)%11 in(0,1,4) else D
    field(I,0,h,120,y-.1875,pk,gr,y-.1875);field(I,0,ct-2*3.1875,120,ct,pk,gr,ct)
    box(I,0,y-.1875,120,8.75,gr)
    for i in range(-10,10):
        x=60+i*g+.09
        def cl(y,tt):
            X=int(round(x*P));a,b=max(0,X),min(W,X+tt.shape[1]);Y=int(round(y*P))
            if b>a:I[Y:Y+tt.shape[0],a:b]=tt[:,a-X:b-X]
        cl(y,tileimg(6,1,'#0b5a30'));cl(y+1.1875,TL[(i*2)%5]*(1+rng.normal(0,.02)));cl(y+7.375,tileimg(6,1,'#0b5a30'))
if __name__=='__main__':
    K='/home/claude/work/kitchen/'
    R=[kitchen(K+'k1.jpg',k1,'#e9e2d2'),kitchen(K+'k2.jpg',k2,'#e9e2d2'),kitchen(K+'k3.jpg',k3,'#e9e2d2')]
    print(R[0].shape)
    import PIL.Image as PI,PIL.ImageDraw as D,PIL.ImageFont as F
    f=F.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',34);w=PI.new('RGB',(1680,3*940),'white');d=D.Draw(w)
    for i,(o,t) in enumerate(zip(R,('1: Framed panel - Geometric in green','2: Pond panel - Leaf & Flower','3: Band all around - Thistle'))):w.paste(PI.fromarray(o[...,::-1]),(0,i*940+58));d.text((8,i*940+10),t,fill='#222',font=f)
    w.save('/mnt/user-data/outputs/kitchen-walls.jpg',quality=91)
