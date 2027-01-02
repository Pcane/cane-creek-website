# Jonquil (working name): Peter's flower tile redrawn clean, Jan 2, 2027, and its companion, where the flowers climb with no blue bar.
import numpy as np,cairosvg
# shapes
import numpy as np, cairosvg
from shapely.geometry import Polygon, LineString, Point, box, MultiPolygon
from shapely.ops import unary_union
from shapely import affinity as A
def spl(P,n=24,closed=False):
    P=np.array(P,float);N=len(P);o=[]
    g=(lambda i:P[i%N]) if closed else (lambda i:P[i] if 0<=i<N else (2*P[0]-P[1] if i<0 else 2*P[-1]-P[-2]))
    for i in range(N if closed else N-1):
        a,b,c,d=g(i-1),g(i),g(i+1),g(i+2);ts=[0]
        for u,v in((a,b),(b,c),(c,d)):ts.append(ts[-1]+max(np.hypot(*(v-u)),1e-6)**.5)
        for t in np.linspace(ts[1],ts[2],n,endpoint=False):
            f=lambda p,q,s,e:((e-t)*p+(t-s)*q)/(e-s)
            A1,A2,A3=f(a,b,ts[0],ts[1]),f(b,c,ts[1],ts[2]),f(c,d,ts[2],ts[3]);o.append(f(f(A1,A2,ts[0],ts[2]),f(A2,A3,ts[1],ts[3]),ts[1],ts[2]))
    if not closed:o.append(P[-1])
    return np.array(o)
def smooth(P,sg):   # evenly spaced points, kinks taken out, ends kept
    c=spl(P);L=np.r_[0,np.cumsum(np.hypot(*np.diff(c,axis=0).T))];n=max(int(L[-1]/.035),12);u=np.linspace(0,L[-1],n);c=np.c_[np.interp(u,L,c[:,0]),np.interp(u,L,c[:,1])]
    k=max(int(sg/(L[-1]/n)),1);r=3*k;q=np.r_[2*c[0]-c[r:0:-1] if n>r else np.repeat(c[:1],r,0),c,2*c[-1]-c[-2:-r-2:-1] if n>r+1 else np.repeat(c[-1:],r,0)]
    g=np.exp(-.5*(np.arange(-r,r+1)/k)**2);g/=g.sum();return np.c_[np.convolve(q[:,0],g,'valid'),np.convolve(q[:,1],g,'valid')][:n]
def ribbon(P,w,sg=.3):
    c=smooth(P,sg);d=np.gradient(c,axis=0);d/=np.hypot(*d.T)[:,None]+1e-9;n=np.c_[-d[:,1],d[:,0]]
    t=np.linspace(0,1,len(c));h=np.array([max(w(v),.01) for v in t])/2
    return unary_union([unary_union([Point(*c[i]).buffer(h[i],12),Point(*c[i+1]).buffer(h[i+1],12)]).convex_hull for i in range(len(c)-1)])
def stem(P,a=.3,b=None): b=a if b is None else b;return ribbon(P,lambda t:a+(b-a)*t)
def leaf(P,W,s=.2): return ribbon(P,lambda t:s*(1-t)**1.5+W*np.sin(np.pi*t**.85)**1.25*(1-.15*t),.22)
def curl(P,a=.3):
    r=ribbon(P,lambda t:a*(1-.5*t),.22);return r.union(Point(*smooth(P,.22)[-1]).buffer(a*.5))
W=1888.;H=1888.;CX=W/2;OX,OY=21,18
GOLD,GREEN,TEAL,BLUE,RUST,WH='#c6a65b','#697430','#315c64','#126595','#c46c48','#ffffff'
pol=lambda *L:[(q*np.sin(np.radians(t)),-q*np.cos(np.radians(t))) for q,t in L]
def bz(a,b,c,d,n=40):
    t=np.linspace(0,1,n)[:,None];a,b,c,d=[np.array(pol(v)[0]) for v in(a,b,c,d)];return (1-t)**3*a+3*t*(1-t)**2*b+3*t*t*(1-t)*c+t**3*d
def side(o,sg):   # the swirl line shared with the next petal, then out to the tip
    return np.vstack([bz((40,26+o),(150,12+o),(235,15+o),(325,27+o)),bz((325,27+o),(405,36+o if o==0 else -34),(480,11*sg),(535,0))])
pet1=Polygon(np.vstack([side(-60,-1),side(0,1)[::-1]])).buffer(0)
six=[A.rotate(pet1,60*i,origin=(0,0)) for i in range(6)]
flower=lambda x,y,s=1:[(A.translate(A.scale(p,s,s,origin=(0,0)),x,y),RUST) for p in six]+[(Point(x,y).buffer(84*s),TEAL)]
def rd(g,r,y0,y1):   # round the tip that lies between y0 and y1
    b=box(-3000,y0-OY,5000,y1-OY);return g.difference(b).union(g.intersection(b.buffer(80)).buffer(-r).buffer(r).intersection(b))
P=lambda *a:[(x-966+CX,y-OY) for x,y in a]          # picture -> tile, centred
SH=lambda *a,closed=True:Polygon(spl(P(*a),closed=True)).buffer(0)
PL=lambda *parts:Polygon(np.vstack([spl(P(*q)) if len(q)>2 else np.array(P(*q)) for q in parts])).buffer(0)
mir=lambda g:A.scale(g,-1,1,origin=(CX,0))
def both(L):return [x for g,c in L for x in((g,c),(mir(g),c))]
def wrap(L):return [(A.translate(g,d,0),c) for g,c in L for d in(0,W)]   # things centred on the left edge appear on the right too
big=[(rd(PL([(75,186),(26,215),(24,300),(95,490),(215,745),(470,1190),(815,1730),(852,1790)],[(852,1790),(905,1640),(868,1612)],[(868,1612),(805,1440),(705,900),(600,600),(440,420),(250,255),(130,193),(75,186)]),36,100,420),GREEN),
     (PL([(122,292),(108,305),(150,385),(360,700),(560,1070),(708,1450)],[(708,1450),(700,1200),(590,850),(500,690),(350,490),(200,345),(122,292)]).buffer(-5).buffer(5),TEAL)]
cen=[(PL([(690,840),(700,900),(805,1440),(868,1625)],[(868,1625),(920,1480),(966,1300)],[(966,1300),(966,840)]),GREEN)]
qq=lambda *L:[(x+CX-966,y-OY) for x,y in L]
stem=[(ribbon(qq((950,1060),(948,1330),(893,1620),(785,1940),(705,2130),(650,2300),(610,2500)),lambda t:60,60).buffer(2).simplify(1),GREEN)]
arch=[(PL([(-60,1560),(300,1650),(620,1738),(800,1812),(966,1915),(966,2500)],[(966,2500),(700,2160),(420,1990),(-60,1900)]),GREEN)]
Y=1325-OY
sm=[(A.translate(p,-(CX-966),0),c) for p,c in[
   (rd(PL([(21,1320),(21,905),(110,835),(250,745),(370,698)],[(370,698),(425,725),(415,800),(385,1010),(230,1210),(21,1320)]),42,660,860),GREEN),
   (PL([(21,1320),(60,980),(130,905),(292,812)],[(292,812),(215,945),(130,1085),(21,1320)]),TEAL),
   (rd(PL([(21,1320),(180,1400),(330,1560),(430,1670),(495,1800)],[(495,1800),(470,1860),(400,1872),(250,1835),(120,1775),(21,1690),(21,1320)]),38,1740,1950),GREEN),
   (PL([(21,1320),(170,1570),(260,1700),(365,1795)],[(365,1795),(255,1755),(130,1705),(60,1600),(21,1320)]),TEAL)]]
fx=lambda L:[(A.translate(g,-21,0),c) for g,c in L]
SMALL=fx(sm);SMALL=SMALL+[(A.scale(g,-1,1,origin=(0,0)),c) for g,c in SMALL]   # both sides of the joint
blue=[(Polygon(np.vstack([np.array([(21-25,62-OY),(800,76-OY),(722,202-OY),(413,210-OY),(413,292-OY)]),spl([(413,292-OY),(230,185-OY),(-25,128-OY)])])).buffer(0),BLUE)]
def build(bluebar=True,below=(),flowers=True,bottom=True):
    L=[]
    if bluebar:L+=both(blue)
    L+=list(below)
    if bottom:L+=both(arch)
    L+=both(cen)+both(big)+both(stem)+wrap(SMALL)+wrap(flower(0,Y,.965))
    if flowers:L+=flower(CX,560-OY,.965)
    return L
LW=18
def flat(L):   # what you really see: one list of closed cells
    R0=box(0,0,W,H);R=box(-70,-70,W+70,H+70);top=None;o=[]
    for g,c in reversed(L):
        v=g.intersection(R)
        q=v.buffer(-LW/2) if top is None else v.buffer(-LW/2).difference(top.buffer(LW/2))
        o+=[(p.buffer(-3).buffer(3),c) for p in (q.geoms if hasattr(q,'geoms') else [q]) if p.geom_type=='Polygon' and p.area>1200]
        top=v if top is None else top.union(v)
    bg=R.buffer(0).difference(top.buffer(LW/2));o+=[(p.buffer(-3).buffer(3),GOLD) for p in (bg.geoms if hasattr(bg,'geoms') else [bg]) if p.area>1200]
    o=[[q,c] for p,c in o for q in (p.geoms if hasattr(p,'geoms') else [p]) if q.area>MINA]
    for _ in range(2):   # spots too small to glaze are given to the cell next to them
        gap=R.difference(unary_union([p for p,_ in o]).buffer(LW*.62))
        for q in (gap.geoms if hasattr(gap,'geoms') else [gap]):
            if q.area<420:continue
            z=q.buffer(LW*.9);i=max(range(len(o)),key=lambda j:(o[j][0].buffer(LW*.7).intersection(z).area)*(.02 if o[j][1] in(RUST,TEAL) else 1))
            oth=unary_union([p for j,(p,_) in enumerate(o) if j!=i]).buffer(LW)
            n_=o[i][0].union(q.buffer(LW*1.1).intersection(R)).buffer(LW*.6).buffer(-LW*.6).difference(oth).buffer(-5).buffer(5);o[i][0]=max(getattr(n_,'geoms',[n_]),key=lambda g:g.area)
    o=[(q,c) for p,c in o for q in (lambda g:getattr(g,'geoms',[g]))(p.intersection(R0)) if q.area>900]
    return o
MINA=2600
def body(F,s=1.,x=0,y=0):
    d=lambda p:''.join('M'+'L'.join(f'{a*s+x:.2f} {b*s+y:.2f}' for a,b in r.simplify(.8).coords)+'Z' for r in[p.exterior,*p.interiors])
    return f'<rect x="{x}" y="{y}" width="{W*s}" height="{H*s}" fill="{WH}"/>'+''.join(f'<path d="{d(p)}" fill="{c}" fill-rule="evenodd"/>' for p,c in F)
def png(F,fn,w=1200):cairosvg.svg2png(bytestring=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}">{body(F)}</svg>'.encode(),write_to=fn,output_width=w)

# ---- companion: the flowers climb, no blue bar. What runs off the bottom of a tile comes in at the top of this one.
up=lambda L,d=-H:[(A.translate(g,0,d),c) for g,c in L]
stem2=[(ribbon([(785+CX-966,1940-OY),(700+CX-966,2130-OY),(640+CX-966,2300-OY),(600+CX-966,2500-OY)],lambda t:60),GREEN)]
arch2=[(PL([(-60,1560),(300,1650),(620,1738),(800,1812),(966,1915),(966,2260)],[(966,2260),(820,2130),(640,2085),(420,2150),(200,2110),(-60,2030)]),GREEN)]
def companion():
    vein=[(PL([(120,2015),(300,1975),(520,1965),(715,2000)],[(715,2000),(520,2035),(330,2055),(120,2015)]).buffer(6),TEAL)]
    low=up(both(arch2+vein))+up(both(stem))+up(wrap(SMALL))
    return build(False,low)
if __name__=='__main__':
    import os;here=os.path.dirname(os.path.abspath(__file__))
    for n,F in(('tile',flat(build())),('companion',flat(companion()))):
        print(n,'cells',len(F),'smallest sq in',round(min(p.area for p,_ in F)/314.7**2,3));png(F,f'{here}/{n}.png',1888)
        open(f'{here}/jonquil-{n}.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" width="6in" height="6in" viewBox="0 0 {W} {H}">{body(F)}</svg>')
