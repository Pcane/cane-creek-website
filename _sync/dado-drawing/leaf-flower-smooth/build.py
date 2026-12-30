import json,math,re,numpy as np,subprocess
from shapely.geometry import Polygon,LineString,Point,box,MultiPolygon
from shapely.ops import unary_union
from an import shapes,turn
from fitlib import pts,resample,fit
R2=json.load(open('fit2.json'))
poly=lambda n:np.vstack([pts(s) for s in shapes[n]])
def runs(n,th=25,minL=0):
    S=shapes[n];m=len(S);c=[i for i in range(m) if abs(turn(S[i-1],S[i]))>th];o=[]
    for a,b in zip(c,c[1:]+[c[0]+m]):o.append(resample(np.vstack([pts(S[i%m]) for i in range(a,b)])))
    return o
def seg(f):return [[list(map(float,p)) for p in s[1:]] for s in f]
def fitmin(Q,tol=1.5,Ns=(1,2,3)):
    L=np.hypot(*np.diff(Q,axis=0).T).sum()
    for N in Ns:
        f,e=fit(resample(Q)[0],L,N)
        if e<tol:break
    return seg(f),e
line=lambda a,b:[list(map(float,a)),list(map(float,b))]
near=lambda P,q:int(np.argmin(np.hypot(*(P-np.array(q)).T)))
out={};err={}
cc=np.vstack([pts(s) for s in shapes['flower_center_1']]);cc=(cc.min(0)+cc.max(0))/2;rc=20.45
# pads
for i in range(1,5):
    o=[]
    for Q,L in runs(f'leaf_{i}',60):
        f,e=fit(Q,L,3);o+=seg(f);err[f'pad_{i}_{round(L)}']=(e/72,)
    out[f'pad_{i}']=o
# stems
OUT={};widths={}
for k in range(1,9):
    r=runs(f'stem_{k}');P=Polygon(poly(f'stem_{k}')).buffer(0)
    r=sorted(r,key=lambda x:-x[1]);A,B=r[0][0],r[1][0]
    if k in(3,4,5,6):
        # edge stem: end on frame
        fr=lambda q:min(abs(q[0]-10.8),abs(q[0]-462.2),abs(q[1]-10.8),abs(q[1]-462.2))
        if fr(A[0])<fr(A[-1]):A=A[::-1]
        if k==5: # side broken by leaflet: join the two pieces
            B=np.vstack([x[0] for x in runs('stem_5') if x[1]>20 and x is not None and np.abs(x[0]-A[len(A)//2]).max()>0 and not np.allclose(x[0][0],r[0][0][0])and not (abs(x[0][:,0]-462.2)<.5).all()]) if False else r[1][0]
        # pad end = start, frame end = last
    else:
        # flower stem: pad end = start
        pads=[Polygon(poly(f'leaf_{i}')) for i in range(1,5)]
        d=lambda q:min(p.exterior.distance(Point(q)) for p in pads)
        if d(A[0])>d(A[-1]):A=A[::-1]
    n=60;u=np.linspace(0,1,n);s=np.linspace(0,1,len(A));A=np.c_[np.interp(u,s,A[:,0]),np.interp(u,s,A[:,1])]
    T=np.gradient(A,axis=0);T/=np.hypot(*T.T)[:,None];N=np.c_[-T[:,1],T[:,0]]
    if not P.buffer(.3).contains(Point(A[25]+N[25]*3)):N=-N
    side=LineString(B)if k!=5 else unary_union([LineString(x[0]) for x in r[1:] if x[1]>20 and not(abs(x[0][:,0]-462.2)<.6).all()])
    w=np.full(n,np.nan)
    for i in range(n):
        g=LineString([A[i]-N[i]*.0,A[i]+N[i]*30]).intersection(side)
        if not g.is_empty:w[i]=Point(A[i]).distance(g)
    ok=~np.isnan(w)&(w>.5);i0=np.where(ok)[0]
    c=np.polyfit(u[ok],w[ok],3);ws=np.polyval(c,np.clip(u,u[i0[0]],u[i0[-1]]))
    F=10.8;wn=(ws**4+F**4)**.25;e=wn-ws
    widths[k]=(ws.min()/72,ws.max()/72,wn.min()/72,wn.max()/72)
    a=A-N*(e/2)[:,None];b=A+N*(ws+e/2)[:,None]
    ext=lambda q,m:np.vstack([q[0]-(q[1]-q[0])/np.hypot(*(q[1]-q[0]))*m,q])
    a,b=ext(a,7),ext(b,7)
    if k not in(3,4,5,6):a,b=ext(a[::-1],11)[::-1],ext(b[::-1],11)[::-1]
    if k in(3,4,5,6):
        a0,b0=a.copy(),b.copy()
        for q in(a,b):
            j=0 if k in(3,5) else 1;q[-1,j]={3:10.805,5:462.245,4:462.245,6:10.805}[k]
        cen={3:216.7,5:216.7,4:232.3,6:232.3}[k];j=1 if k in(3,5) else 0
        for q,o in((a,b),(b,a)):
            q[-1,j]=cen+math.copysign(9.55,q[-1,j]-cen)
        for q,q0 in((a,a0),(b,b0)):
            D=q[-1]-q0[-1];m=26;q[-m:]=q0[-m:]+D*(np.linspace(0,1,m)**2*(3-2*np.linspace(0,1,m)))[:,None]
    fa,ea=fitmin(a,1.6,(1,2,3));fb,eb=fitmin(b[::-1],1.6,(1,2,3));err[f'stem_{k}']=(ea/72,eb/72)
    out[f'stem_{k}']=fa+[line(fa[-1][-1],fb[0][0])]+fb+[line(fb[-1][-1],fa[0][0])]
# leaflets
for k in range(1,9):
    S=shapes[f'leaflet_{k}'];cs=[np.array(S[i][1]) for i in range(len(S)) if abs(turn(S[i-1],S[i]))>25]
    stems=unary_union([Polygon(poly(f'stem_{j}')).buffer(0) for j in range(1,9)])
    tip=max(cs,key=lambda q:stems.distance(Point(q)))
    r=[x[0] for x in sorted(runs(f'leaflet_{k}'),key=lambda x:-x[1])[:2]]
    r=[q if math.dist(q[0],tip)<.01 else q[::-1] for q in r]
    ex=lambda q:np.vstack([q,q[-1]+(q[-1]-q[-4])/math.dist(q[-1],q[-4])*4])
    fa,ea=fitmin(ex(r[0]),1.5,(1,2));fb,eb=fitmin(ex(r[1])[::-1],1.5,(1,2))
    out[f'leaflet_{k}']=fa+[line(fa[-1][-1],fb[0][0])]+fb;err[f'leaflet_{k}']=(ea/72,eb/72)
# petals
name={1:'E',5:'N',6:'W',7:'S',2:'NW',3:'SW',4:'NE',8:'SE'}
for k in(2,3,4,8,1,5,6,7):
    S=shapes[f'petal_{k}'];P=resample(poly(f'petal_{k}'),.5)[0][:-1]
    tip=max((np.array(s[1]) for s in S),key=lambda q:math.dist(q,cc));P=np.roll(P,-near(P,tip),axis=0);P[0]=tip
    if k in(1,5,6,7): # full petal to the disc
        lim=rc+1.5
        ia=next(i for i in range(len(P)) if math.dist(P[i],cc)<lim);ib=next(i for i in range(len(P)-1,0,-1) if math.dist(P[i],cc)<lim)
        a,b=P[:ia],P[ib+1:]
    else:
        # visible until it reaches a neighbouring front petal
        fr=unary_union([Polygon(poly(f'petal_{j}')).buffer(0) for j in(1,5,6,7)])
        ia=next(i for i in range(5,len(P)) if fr.distance(Point(P[i]))<.7);ib=next(i for i in range(len(P)-5,0,-1) if fr.distance(Point(P[i]))<.7)
        a,b=P[:ia],P[ib+1:]
    a=a[:-1] if len(a)>9 else a;b=np.vstack([b,tip])[::-1]
    if k in(1,5,6,7):
        ex=lambda q:np.vstack([q,q[-1]+(cc-q[-1])/math.dist(cc,q[-1])*6]);tail=0
    else: ex=lambda q:q;tail=1
    fa,ea=fitmin(ex(a),1.8,(1,));fb,eb=fitmin(ex(b)[::-1],1.8,(1,));err[f'petal_{k}']=(ea/72,eb/72)
    out[f'petal_{name[k]}']=fa+([line(fa[-1][-1],cc),line(cc,fb[0][0])] if tail else [line(fa[-1][-1],fb[0][0])])+fb
json.dump(out,open('out.json','w'))
def P2(n):return np.vstack([pts(['x']+s,60) for s in out[n]])
if __name__=='__main__':
    print({k:tuple(round(x,3) for x in v) for k,v in widths.items()});print({k:tuple(round(float(x),3) for x in v) for k,v in err.items()})
