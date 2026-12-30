import sys,os,time
from base import *
from scipy.ndimage import map_coordinates as MC
name,rim=sys.argv[1],float(sys.argv[2]);dz=.6018-rim;os.makedirs(name,exist_ok=True)
Z=surf(dz);X,Y=np.meshgrid(ax,ax);top=-.4715+dz;P=round(-top-.0265,3) # flat pocket depth
fl=surf(dz);edge=(abs(X)>3.285)|(abs(Y)>3.285)
cx=np.clip(X,-3.28,3.28);cy=np.clip(Y,-3.28,3.28);Znw=MC(fl,[(cy+M)/H,(cx+M)/H],order=1)
LIFT=.3
HEAD=['G17','G20','G90','G0Z%.4f'%LIFT,'S18000M3']
END=['G0Z%.4f'%LIFT,'M5','G0X0.0000Y0.0000','M2']
def write(f,L):open(f'{name}/{f}.gcode','w').write('\n'.join(HEAD+L+END)+'\n')
F=lambda x,y,z:'X%.4fY%.4fZ%.4f'%(x,y,z)
def tm(L):
    x=y=0;z=LIFT;f=1;m=0;t=0
    for l in L:
        g=re.search(r'G([01])(?![\d])',l);m=int(g[1]) if g else m
        q=re.search(r'F([\d.]+)',l);f=float(q[1]) if q else f
        d=dict(re.findall(r'([XYZ])(-?[\d.]+)',l));a=[float(d.get(c,v)) for c,v in zip('XYZ',(x,y,z))]
        s=math.dist(a,(x,y,z))
        t+=s/(f if m else (60 if a[2]==z else 12));x,y,z=a
    return t
def simp(p,tol=.0006):
    """drop points on straight runs (XZ)"""
    keep=[0];i=0
    while i<len(p)-1:
        j=min(i+2,len(p)-1);best=i+1
        while j<len(p):
            q=p[i:j+1];s=(q[:,0]-q[0,0])/(q[-1,0]-q[0,0]) if q[-1,0]!=q[0,0] else 0*q[:,0]
            if np.abs(q[0,2]+(q[-1,2]-q[0,2])*s-q[:,2]).max()>tol or j-i>150:break
            best=j;j+=1
        keep.append(best);i=best
    return p[keep]
# 1 pocket: same path as the proven file, new depth, low lifts
src=open(G+'CR3 A 1 pocket M02002.gcode').read().split('S12000M3\n')[1].split('M5')[0].split('\n')
zs=sorted({float(v) for v in re.findall(r'G1Z(-[\d.]+)',' '.join(src))},reverse=True);nz=max(3,math.ceil(P/.1115));print('old layers',zs)
blocks=[];b=[]
for l in src:
    m=re.match(r'G1Z(-[\d.]+)',l)
    if m:cur0=float(m[1])
L1=[];lay=[]
# take first layer's path, repeat for each depth
i0=next(i for i,l in enumerate(src) if l.startswith('G1Z'))
i1=next((i for i in range(i0+1,len(src)) if src[i].startswith('G1Z') and float(re.match(r'G1Z(-[\d.]+)',src[i])[1])<zs[0]-1e-4),len(src))
first=src[:i1]
while first and not first[-1].startswith(('X','Y')):first.pop()
for k in range(1,nz+1):
    for l in first:
        l=re.sub(r'G1Z-[\d.]+','G1Z%.4f'%(-P*k/nz),l);l=re.sub(r'Z0?\.7500','Z%.4f'%LIFT,l);L1.append(l)
    L1.append('G0Z%.4f'%LIFT)
write('1 pocket M02002',L1);print('pocket',P,nz,'layers',round(tm(HEAD+L1),1),'min')
cur=np.where(edge,0,-P).astype(float)
base=np.where((abs(X)<=3.285)&(abs(Y)<=3.285),0,0.)
kM=.125
cM=(abs(X)<=3.16)&(abs(Y)<=3.16);cur=carve(np.zeros_like(Z),np.full(Z.shape,-P),cM,'M')
# 2 rough with the 1/4" ball
TM=tipmap(Z,'M')+.012;L2=[];st=.05
rows=[int(round((v+M)/H)) for v in np.linspace(-3.16,3.16,int(6.32/st)+1)]
col=np.where(abs(ax)<=3.16)[0];low=min(TM[cM].min(),-P);nl=max(1,math.ceil((-P-low)/.10));print('ball levels',nl,'to',low.round(3))
for k in range(1,nl+1):
    pl=-P+(low+P)*k/nl;T=np.maximum(TM,pl);T=np.minimum(T,-P+.0)
    d=1;firstpt=True
    for r in rows:
        p=np.c_[ax[col],np.full(len(col),ax[r]),T[r,col]][::d];d=-d;p=simp(p,.001)
        if firstpt:L2+=['G0X%.4fY%.4f'%tuple(p[0,:2]),'G0Z%.4f'%(-P+.05),'G1Z%.4fF25.0'%p[0,2],'G1F60.0'];firstpt=False
        else:L2.append('G1'+F(*p[0]))
        L2+=[F(*q) for q in p[1:]]
    mk=np.zeros(Z.shape,bool);mk[np.ix_(rows,col)]=True;cur=carve(cur,T,mk,'M');L2.append('G0Z%.4f'%LIFT)
write('2 rough M02002',L2);print('ball rough',round(tm(HEAD+L2),1),'min',len(L2))
# 3 rest rough with W01004
Tw=tipmap(Znw,'W',-P);cW=(abs(X)<=3.2457)&(abs(Y)<=3.2457);Tr=Tw+.005
def engage(cur,tip,kind='W'):
    k,h=prof(kind);Pp=np.pad(cur,k,constant_values=0);o=np.full(cur.shape,-9.)
    for i in range(2*k+1):
        for j in range(2*k+1):
            if h[i,j]==h[i,j]:np.maximum(o,Pp[i:i+cur.shape[0],j:j+cur.shape[1]]-h[i,j],out=o)
    return o-tip                       # how deep the tool bites, measured in Z
np.save(name+'/cur2.npy',cur)
np.savez(name+'/st.npz',Z=Z,Tw=Tw,Tr=Tr,cW=cW,P=P,dz=dz)
E0=engage(np.where(edge,-9,cur),Tr);E0[~cW]=0
print('left for small bit: median %.3f  95%% %.3f max %.3f; area >.035: %.0f%%  >.07 %.0f%%  >.105 %.0f%%'%(np.median(E0[cW]),np.percentile(E0[cW],95),E0[cW].max(),*(100*(E0[cW]>v).mean() for v in(.035,.07,.105))))
