import cv2,numpy as np,cairosvg,re
from r import hx,G
# Leaf & Flower tile in the site's glaze colors, cream raised lines
t=open('/home/claude/work/lfsvg/leaf_flower_COLORED.svg').read()
for a,b in {'#2e3192':'#16384a','#c2b59b':'#0b5a30','#8d9748':'#7f9a45','#7ea196':'#7fa3ae','#bf8e25':'#c29a35','#231f20':'#ece6d8'}.items():t=t.replace(a,b)
t=t.replace('stroke-width="1.32"','stroke-width="2.7"')
cairosvg.svg2png(bytestring=t.encode(),write_to='lf.png',output_width=1200,output_height=1200)
rng=np.random.default_rng(7);PX=32.32;S=2
def plain(w,h,col,cap=False,v=.035):
    c=np.ones((h,w,3),np.float32)*hx(col)*(1+rng.normal(0,v))
    y,x=np.mgrid[0:h,0:w].astype(np.float32);d=np.minimum(np.minimum(x,w-1-x),np.minimum(y,h-1-y))
    c*=(1+.05*np.clip(d/(26*S),0,1)-.03)[...,None]
    n=G(rng.normal(0,1,(h//8+2,w//8+2)),2.2);n=cv2.resize(n/n.std(),(w,h),interpolation=cv2.INTER_CUBIC);c*=(1+.006*n)[...,None]
    if cap:c*=(1.22-.62*(y/h)**1.3)[...,None]
    e=np.clip(d/(3.2*S),0,1);c=c*(.86+.14*e)[...,None]
    hl=np.clip(1-np.abs(y-3.5*S)/(3*S),0,1)*.10;c=c*(1-hl[...,None])+255*hl[...,None]
    return c
def wall(fn,art,field,cap,base,grout='#a89c84',size=1600,vf=.028):
    W=size*S;I=np.ones((W,W,3),np.float32)*hx('#efe9dc');k=200*S;g=6*S;tw=k-g
    sk=50*S;I[W-sk:]=hx('#7a5333');I[W-sk:W-sk+3*S]*=.75
    H2,H3,H6=int(2*PX*S),int(3*PX*S),int(6*PX*S);tot=H2+H6+6*H3+H6+9*g
    y=W-sk-tot;I[y:W-sk]=hx(grout);y+=0
    def put(x,y,t):
        a,b=max(0,x),min(W,x+t.shape[1])
        if b<=a:return
        I[y:y+t.shape[0],a:b]=t[:,a-x:b-x]
    top=y
    for i in range(8):put(i*k+g//2,y,plain(tw,H2,cap,True,.03))
    y+=H2+g;A=cv2.resize(art,(tw,H6),interpolation=cv2.INTER_AREA).astype(np.float32)
    for i in range(8):put(i*k+g//2,y,A*(1+rng.normal(0,.025)))
    y+=H6+g
    for r in range(6):
        o=0 if r%2 else -k//2
        for i in range(9):put(i*k+g//2+o,y,plain(tw,H3,field,v=vf))
        y+=H3+g
    for i in range(8):put(i*k+g//2,y,plain(tw,H6,base))
    o=cv2.resize(np.clip(I,0,255),(size,size),interpolation=cv2.INTER_AREA).round().astype(np.uint8)
    cv2.imwrite(fn,o,[1,88]);return o
R=[wall('dado-leaf-flower.jpg',cv2.imread('lf.png'),'#16384a','#0b5a30','#0b5a30'),
   wall('dado-circle-rose.jpg',cv2.imread('rose.png'),'#e3d8bf','#c29a35','#c29a35',vf=.016),
   wall('dado-geometric.jpg',cv2.imread('geo.png'),'#0b5a30','#0b5a30','#0b5a30')]
cv2.imwrite('w.png',np.hstack([cv2.resize(r[380:],(660,503),interpolation=cv2.INTER_AREA) for r in R]))
cv2.imwrite('z.png',np.hstack([cv2.resize(cv2.imread(i),(660,660),interpolation=cv2.INTER_AREA) for i in('lf.png','rose.png','geo.png')]))
cv2.imwrite('v.png',np.vstack([cv2.imread('w.png'),cv2.imread('z.png')]))
