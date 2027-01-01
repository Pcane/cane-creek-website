# Website pictures for Compass Flower. Run from the repo root: python3 _sync/dado-drawing/compass-flower/pictures.py
import cv2,numpy as np,cairosvg,os
D=os.path.dirname(os.path.abspath(__file__));IMG=os.path.join(D,'../../../img/')
hx=lambda h:np.array([int(h[i:i+2],16) for i in(5,3,1)],np.float32)
G=lambda a,s:cv2.GaussianBlur(a.astype(np.float32),(0,0),s)
GREEN,GOLD,TAN,GROUT='#0b5a30','#b07f09','#c2b59b','#a89c84'
t=open(D+'/Compass Flower - color, no border.svg').read().replace('#056839',GREEN).replace('#ffffff','#f6f1e6')
art=cv2.imdecode(np.frombuffer(cairosvg.svg2png(bytestring=t.encode(),output_width=1600),np.uint8),1).astype(np.float32)
rng=np.random.default_rng(7);S=2;PX=32.32
def finish(c,s,soft):
    h,w=c.shape[:2];y,x=np.mgrid[0:h,0:w].astype(np.float32);d=np.minimum(np.minimum(x,w-1-x),np.minimum(y,h-1-y))
    n=G(rng.normal(0,1,(h//8+2,w//8+2)),2.2);n=cv2.resize(n/n.std(),(w,h),interpolation=cv2.INTER_CUBIC)
    return c*(1+.008*n)[...,None]*(.87+.13*np.clip(d/(soft*s),0,1))[...,None]
def plain(w,h,col,s=S,v=.025):return finish(np.ones((h,w,3),np.float32)*hx(col)*(1+rng.normal(0,v)),s,3.2)
def tile(w,s=S):return finish(cv2.resize(art,(w,w),interpolation=cv2.INTER_AREA)*(1+rng.normal(0,.015)),s,3.2)
def save(n,I,size=None):
    o=np.clip(I,0,255)
    if size:o=cv2.resize(o,size,interpolation=cv2.INTER_AREA)
    cv2.imwrite(IMG+n,o.round().astype(np.uint8),[1,90])
def stack(I,y,rows,k,g,px,s):
    W=I.shape[1];tw=k-g
    for inch,col,off in rows:
        h=tw if col=='art' else int(round(inch*px))
        for i in range(-1,W//k+2):
            x=i*k+g//2-off*k//2;a,b=max(0,x),min(W,x+tw)
            if b>a:
                T=tile(tw,s) if col=='art' else plain(tw,h,col,s);e=min(h,I.shape[0]-y)
                if e>0:I[y:y+e,a:b]=T[:e,a-x:b-x]
        y+=h+g
    return y
DADO=[(2,GREEN,0),(1,GOLD,0),(6,'art',0),(1,GOLD,0)]+[(3,TAN,r%2) for r in range(6)]+[(1,GOLD,0),(3,GREEN,0)]
def dado():
    W=1600*S;I=np.ones((W,W,3),np.float32)*hx('#efe9dc');k=200*S;g=6*S;px=PX*S;sk=50*S
    I[W-sk:]=hx('#7a5333');I[W-sk:W-sk+3*S]*=.75
    tot=sum((k-g) if c=='art' else int(round(i*px)) for i,c,_ in DADO)+g*len(DADO)
    y=W-sk-tot;I[y:W-sk]=hx(GROUT);stack(I,y,DADO,k,g,px,S);save('dado-compass-flower.jpg',I,(1600,1600))
def single():
    I=np.ones((1200,1200,3),np.float32)*hx(GROUT);I[20:1180,20:1180]=tile(1160,2);save('compass-flower-tile.jpg',I)
def band():
    # two tiles wide, between the gold bands
    k=1200;g=36;px=(k-g)/6;rows=[(2,GREEN,0),(1,GOLD,0),(6,'art',0),(1,GOLD,0),(3,TAN,0)]
    I=np.ones((2400,2400,3),np.float32)*hx(GROUT);stack(I,18,rows,k,g,px,4);save('compass-flower-band.jpg',I,(1200,1200))
def field(n,inch,col):
    k=800;g=22;px=(k-g)/6;I=np.ones((1584,1584,3),np.float32)*hx(GROUT);stack(I,10,[(inch,col,r%2) for r in range(12)],k,g,px,3);save(n,I,(792,792))
dado();single();band();field('field-tan-3x6.jpg',3,TAN);field('field-gold-1x6.jpg',1,GOLD)
