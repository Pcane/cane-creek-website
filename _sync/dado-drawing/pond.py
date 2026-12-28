import cv2,numpy as np,cairosvg,re
from r import hx,G,geo,shade
src=open('d.py').read().split('R=[wall(')[0];exec(src)
WATER='#16384a'
def lily(water,sp={},pad='#4f7a3a',flower='#ece2c6',seed=1):
    t=open('/home/claude/work/lfsvg/leaf_flower_COLORED.svg').read()
    # petals become flower color, everything behind is one sheet of water
    t=re.sub(r'(id="petal_\d+" fill=")#\w+',r'\1'+flower,t);t=re.sub(r'(id="space_\w+" fill=")#\w+',r'\1'+water,t)
    for n,c in sp.items():t=re.sub(r'(id="space_%d(?:_dark_blue)?" fill=")#\w+'%n,r'\g<1>'+c,t)
    t=t.replace('#c2b59b',water).replace('#8d9748',pad).replace('#bf8e25','#c29a35').replace('#231f20','#d9d6bd').replace('stroke-width="1.32"','stroke-width="2.3"')
    cairosvg.svg2png(bytestring=t.encode(),write_to='p.png',output_width=1200,output_height=1200)
    a=cv2.imread('p.png').astype(np.float32);r=np.random.default_rng(seed)
    n=G(r.normal(0,1,(75,75)),5);n=cv2.resize(n/n.std(),(1200,1200),interpolation=cv2.INTER_CUBIC)
    a*=(1+.055*n)[...,None]
    # glaze pools darker beside the raised lines
    ln=(np.abs(a-hx('#d9d6bd')).sum(2)<60).astype(np.float32);p=np.clip(G(ln,16)*1.5,0,.3);a*=(1-p*(1-ln))[...,None]
    return np.clip(a,0,255).astype(np.uint8)

GREEN='#0b5a30';C={'d':WATER,'m':'#234f63','l':'#3d6f80'}
# subway rows, left to right. h1,h4 are shifted half a tile left
h1='lddmddldd';h2='dmdddmldd';h3='ddmldddmd';h4='dmddddlmd'
def tile(al,ar,bl,br,i):
    sp={12:al,4:al,6:ar,11:ar,9:bl,7:bl,2:br,10:br}
    return lily(WATER,{n:C[c] for n,c in sp.items()},seed=i%4)
def draw(fn,flow=True):
    size=1600;W=size*S;I=np.ones((W,W,3),np.float32)*hx('#efe9dc');k=200*S;g=6*S;tw=k-g;H6=int(6*PX*S);H2=int(2*PX*S);H3=int(3*PX*S)
    sk=50*S;I[W-sk:]=hx('#7a5333');I[W-sk:W-sk+3*S]*=.75
    hs=[H2,H6,H3,H3,H6,H3,H3,H6];y=W-sk-sum(hs)-g*len(hs);I[y:W-sk]=hx('#6f7770')
    q=lambda c:c if flow else 'd'
    def art(j,a):return cv2.resize(tile(*map(q,a),j),(tw,H6),interpolation=cv2.INTER_AREA).astype(np.float32)*(1+rng.normal(0,.02))
    rows=[(0,lambda j:plain(tw,H2,GREEN,True,.03)),
      (0,lambda j:art(j,('d','d',h1[j%9],h1[(j+1)%9]))),
      (1,lambda j:plain(tw,H3,C[h1[j]],v=.03)),(0,lambda j:plain(tw,H3,C[h2[j]],v=.03)),
      (1,lambda j:art(j,(h2[(j-1)%9],h2[j],h3[(j-1)%9],h3[j]))),
      (0,lambda j:plain(tw,H3,C[h3[j]],v=.03)),(1,lambda j:plain(tw,H3,C[h4[j]],v=.03)),
      (0,lambda j:plain(tw,H6,GREEN,v=.05)*.94)]
    for (o,f),h in zip(rows,hs):
        for i in range(9):
            x=i*k+g//2-o*k//2;a,b=max(0,x),min(W,x+tw)
            if b>a:t=f(i);I[y:y+h,a:b]=t[:,a-x:b-x]
        y+=h+g
    o=cv2.resize(np.clip(I,0,255),(size,size),interpolation=cv2.INTER_AREA).round().astype(np.uint8);cv2.imwrite(fn,o,[1,90]);return o
import PIL.Image as P
A=draw('dado-pond-final.jpg')
P.fromarray(A[...,::-1]).crop((0,400,1600,1600)).save('/mnt/user-data/outputs/pond-final-dado.jpg',quality=92)
cv2.imwrite('lf-pond.png',tile('m','d','d','l',1))
