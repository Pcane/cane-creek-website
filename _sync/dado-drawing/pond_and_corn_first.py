import cv2,numpy as np,cairosvg,re
from r import hx,G,geo,shade
src=open('d.py').read().split('R=[wall(')[0];exec(src)
WATER='#16384a'
def lily(water,pad='#4f7a3a',flower='#ece2c6',seed=1):
    t=open('/home/claude/work/lfsvg/leaf_flower_COLORED.svg').read()
    # petals become flower color, everything behind is one sheet of water
    t=re.sub(r'(id="petal_\d+" fill=")#\w+',r'\1'+flower,t);t=re.sub(r'(id="space_\w+" fill=")#\w+',r'\1'+water,t)
    t=t.replace('#c2b59b',water).replace('#8d9748',pad).replace('#bf8e25','#c29a35').replace('#231f20','#d9d6bd').replace('stroke-width="1.32"','stroke-width="2.3"')
    cairosvg.svg2png(bytestring=t.encode(),write_to='p.png',output_width=1200,output_height=1200)
    a=cv2.imread('p.png').astype(np.float32);r=np.random.default_rng(seed)
    n=G(r.normal(0,1,(75,75)),5);n=cv2.resize(n/n.std(),(1200,1200),interpolation=cv2.INTER_CUBIC)
    a*=(1+.055*n)[...,None]
    # glaze pools darker beside the raised lines
    ln=(np.abs(a-hx('#d9d6bd')).sum(2)<60).astype(np.float32);p=np.clip(G(ln,16)*1.5,0,.3);a*=(1-p*(1-ln))[...,None]
    return np.clip(a,0,255).astype(np.uint8)
L=[lily(WATER,seed=i) for i in range(4)]
rot=lambda a,k:np.rot90(a,k).copy()
def water(w,h,c=WATER,v=.05):return plain(w,h,c,v=v)
def frame(rows,fn,capc=None):
    size=1600;W=size*S;I=np.ones((W,W,3),np.float32)*hx('#efe9dc');k=200*S;g=6*S;tw=k-g;H6=int(6*PX*S);H2=int(2*PX*S);H3=int(3*PX*S)
    sk=50*S;I[W-sk:]=hx('#7a5333');I[W-sk:W-sk+3*S]*=.75
    hs=[{'cap':H2,'h':H3}.get(r[0],H6) for r in rows];y=W-sk-sum(hs)-g*len(hs);I[y:W-sk]=hx('#6f7770')
    for r,h in zip(rows,hs):
        for i in range(9):
            o=0
            if r[0]=='cap':t=plain(tw,h,r[1],True,.03)
            elif r[0]=='h':o=-k//2 if r[2] else 0;t=plain(tw,h,rng.choice(r[1],p=r[3]),v=.04)
            else:
                m=r[1][i%8]
                t=water(tw,h) if m=='.' else cv2.resize(L[(i*3+len(fn))%4],(tw,h),interpolation=cv2.INTER_AREA).astype(np.float32)*(1+rng.normal(0,.03))
                if m=='.' and r[0]=='deep':t*=.88
            x=i*k+g//2+o;a,b=max(0,x),min(W,x+tw)
            if b>a:I[y:y+h,a:b]=t[:,a-x:b-x]
        y+=h+g
    o=cv2.resize(np.clip(I,0,255),(size,size),interpolation=cv2.INTER_AREA).round().astype(np.uint8);cv2.imwrite(fn,o,[1,90]);return o
A=frame([('cap','#0b5a30'),('art','xxxxxxxx'),('art','xx.xxx.x'),('art','.x.x..x.'),('art','..x....x'),('deep','........')],'pond-drift.jpg')
mix=[WATER,'#234f63','#3d6f80'];pr=[.55,.3,.15]
B=frame([('cap','#0b5a30'),('art','xxxxxxxx')]+[('h',mix,(j+1)%2,pr) for j in range(6)]+[('deep','........')],'pond-band.jpg')
gc=shade(geo(),'#94691a','#cba340','#ecdcaa',.9).round().astype(np.uint8);cv2.imwrite('geo-corn.png',gc)
C=wall('dado-geometric-corn.jpg',gc,'#16384a','#16384a','#16384a')
import PIL.Image as P,PIL.ImageDraw as D,PIL.ImageFont as F
w=P.new('RGB',(2440,870),'white');d=D.Draw(w);f=F.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',30)
for i,(o,t) in enumerate([(A,'Pond 1: drifting lily pads'),(B,'Pond 2: band over water'),(C,'Geometric in corn yellow')]):
    im=P.fromarray(o[...,::-1]).crop((0,350,1250,1600)).resize((800,800));w.paste(im,(i*820,60));d.text((i*820+6,14),t,fill='#222',font=f)
w.save('/mnt/user-data/outputs/pond-and-corn-dados.jpg',quality=92)
cv2.imwrite('L.png',cv2.resize(L[0],(700,700)))
