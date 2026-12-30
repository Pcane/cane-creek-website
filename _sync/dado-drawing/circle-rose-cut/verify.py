import sys
from base import *
from scipy.ndimage import map_coordinates as MC,minimum
name,rim=sys.argv[1],float(sys.argv[2]);dz=.6018-rim;Z=surf(dz);X,Y=np.meshgrid(ax,ax)
Zn=MC(Z,[(np.clip(Y,-3.28,3.28)+M)/H,(np.clip(X,-3.28,3.28)+M)/H],order=1)
lim={'M':tipmap(Z,'M'),'W':tipmap(Zn,'W',-.3)}
def cont(cur,kind):
    k,h=prof(kind);Q=np.where((abs(X)>3.285)|(abs(Y)>3.285),-9,cur) if kind=='W' else cur
    Pp=np.pad(Q,k,constant_values=-9 if kind=='W' else 0);o=np.full(cur.shape,-9.)
    for i in range(2*k+1):
        for j in range(2*k+1):
            if h[i,j]==h[i,j]:np.maximum(o,Pp[i:i+cur.shape[0],j:j+cur.shape[1]]-h[i,j],out=o)
    return o
cur=np.zeros(Z.shape);tot=0
for f,kd in(('1 pocket M02002','M'),('2 rough M02002','M'),('3 rough W01004','W'),('4 finish W01004','W')):
    raw=open(f'{name}/{f}.gcode').read();p=parse(f'{name}/{f}.gcode');fd=[float(v) for v in re.findall(r'F([\d.]+)',raw)]
    words=set(re.findall(r'[GM]\d+',raw));assert words<={'G0','G1','G17','G20','G90','M3','M5','M2'},words
    # timing with the Z speed limit ($112=300 mm/min = 11.8 in/min) 
    F=1;m=0;t=0;x=y=0;z=.3;q0=(0,0,.3)
    for l in raw.split('\n'):
        g=re.search(r'G([01])(?!\d)',l);m=int(g[1]) if g else m;q=re.search(r'F([\d.]+)',l);F=float(q[1]) if q else F
        d=dict(re.findall(r'([XYZ])(-?[\d.]+)',l))
        if d:
            q=tuple(float(d.get(c,v)) for c,v in zip('XYZ',q0));t+=max(math.dist(q,q0)/(F if m else 60),abs(q[2]-q0[2])/11.8);q0=q
    C=cont(cur,kd);new=np.full(Z.shape,9.);bad=0;worst=9;rb=9;bite=0
    pts=[];prev=np.array([0,0,.3])
    for mm,x,y,z in p:
        q=np.array([x,y,z]);n=max(1,int(np.abs(q-prev).max()/.004));u=np.linspace(0,1,n+1)[1:,None];pts.append(np.c_[np.full(n,mm),prev+(q-prev)*u]);prev=q
    P=np.vstack(pts);iy=(P[:,2]+M)/H;ix=(P[:,1]+M)/H
    L=MC(lim[kd],[iy,ix],order=1);S=MC(C,[iy,ix],order=1);r=P[:,0]==0
    # rapids: compare with stock before this file (safe side), only while moving sideways
    dxy=np.r_[0,np.hypot(*np.diff(P[:,1:3],axis=0).T)]>1e-6
    s=r&dxy;rb=(P[s,3]-S[s]).min() if s.any() else 9
    c=~r&(P[:,3]<0);g=(P[c,3]-L[c])
    a,b=np.round(iy[c]).astype(int),np.round(ix[c]).astype(int);np.minimum.at(new,(a,b),P[c,3])
    print(f'{f}: {t/60:.2f} h, lines {raw.count(chr(10))}, X {P[:,1].min():.4f}..{P[:,1].max():.4f} Y {P[:,2].min():.4f}..{P[:,2].max():.4f} Z {P[:,3].min():.4f}..{P[:,3].max():.4f}, feeds {sorted(set(fd))}, deepest below target {g.min():.4f} (0.1%: {np.percentile(g,.1):.4f}), sideways rapid clearance {rb:.3f}, bite max {(S[c]-P[c,3]).max():.3f}')
    tot+=t;cur=carve(cur,new,new<8,kd)
print('total h',round(tot/60,2))
ins=(abs(X)<3.2)&(abs(Y)<3.2);e=(cur-Zn)[ins];print('finished mold minus design: 0.1/50/99/99.9/max',np.percentile(e,[.1,50,99,99.9,100]).round(4))
np.save(name+'/final.npy',cur)
