exec(open('gen.py').read().split('# 1 pocket')[0])
from scipy.ndimage import binary_dilation,label
s=np.load(name+'/st.npz');Tw,Tr,cW,P,dz=s['Tw'],s['Tr'],s['cW'],float(s['P']),float(s['dz']);cur=np.load(name+'/cur2.npy')
def contact(cur):
    k,h=prof('W');Q=np.where(edge,-9,cur);Pp=np.pad(Q,k,constant_values=-9);o=np.full(cur.shape,-9.)
    for i in range(2*k+1):
        for j in range(2*k+1):
            if h[i,j]==h[i,j]:np.maximum(o,Pp[i:i+cur.shape[0],j:j+cur.shape[1]]-h[i,j],out=o)
    return o
TR=-P+.12
cX=np.clip(abs(X)-3.1597,0,None);cY=np.clip(abs(Y)-3.1597,0,None);cW=np.hypot(cX,cY)<=.0855;L=[]
at=lambda A,x,y:MC(A,[(np.asarray(y)+M)/H,(np.asarray(x)+M)/H],order=1)
# A: around the edge, stepping down
C=contact(cur)
def loop(o):
    r=o-3.1597;st=.02;pts_=[]
    for sx,sy,a0 in((1,-1,-90),(1,1,0),(-1,1,90),(-1,-1,180)):
        A=np.radians(np.linspace(a0,a0+90,9));pts_.append(np.c_[sx*3.1597+r*np.cos(A),sy*3.1597+r*np.sin(A)])
    q=np.vstack([[0,-o]]+pts_+[[0,-o]]);d=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))]
    u=np.unique(np.r_[np.arange(0,d[-1],st),d]);return np.c_[np.interp(u,d,q[:,0]),np.interp(u,d,q[:,1])]
z=-.16
first=True
while True:
    z-=.035;did=False
    for o in(3.215,3.245):
        q=loop(o);t=np.maximum(at(Tr,q[:,0],q[:,1]),z);c=at(C,q[:,0],q[:,1])
        if (c-t).max()<.004:continue
        did=True
        p=np.c_[q,t]
        if first:L+=['G0X%.4fY%.4f'%tuple(p[0,:2]),'G0Z-0.0500','G1Z%.4fF9.0'%p[0,2],'G1F18.0'];first=False
        else:L.append('G1'+F(*p[0]))
        # keep corners, thin the straights
        i=0
        while i<len(p)-1:
            j=i+1
            while j+1<len(p) and j-i<120:
                q3=p[i:j+2];w=(q3[-1]-q3[0]);t_=((q3-q3[0])@w)/(w@w)
                if np.abs(q3[0]+t_[:,None]*w-q3).max()>.0008:break
                j+=1
            L.append(F(*p[j]));i=j
        mk=np.zeros(Z.shape,bool);iy=np.round((q[:,1]+M)/H).astype(int);ix=np.round((q[:,0]+M)/H).astype(int);mk[iy,ix]=True;TT=np.full(Z.shape,9.);TT[iy,ix]=t
        cur=carve(cur,TT,mk,'W')
    if z<Tr[cW].min():break
L.append('G0Z%.4f'%TR);tA=tm(HEAD+L);print('edge',round(tA,1))
# B: inside spots the ball could not reach
C=contact(cur);E=C-Tr;E[~cW]=0;print('after edge: max',E.max().round(3),'area>.03',(E[cW]>.03).mean().round(4))
reg=binary_dilation(E>.028,iterations=4)&cW;nk=math.ceil((E.max()-.004)/.035);print('levels',nk)
ro=list(range(int(round((-3.245+M)/H)),int(round((3.245+M)/H))+1,5))
for k in range(1,nk+1):
    T=np.maximum(Tr,C-.035*k);act=reg&(C-.035*(k-1)>Tr+.002);act=binary_dilation(act,iterations=2)&cW;mk=np.zeros(Z.shape,bool);d=1
    lab,nl=label(binary_dilation(act,iterations=4))
    for g in range(1,nl+1):
        prev=None
        for r in ro:
            w=np.where(act[r]&(lab[r]==g))[0]
            if not len(w):continue
            runs=np.split(w,np.where(np.diff(w)>8)[0]+1)
            if d<0:runs=[q[::-1] for q in runs[::-1]]
            d=-d
            for q in runs:
                if len(q)<2:continue
                q=np.arange(q[0],q[-1]+(1 if q[-1]>q[0] else -1),1 if q[-1]>q[0] else -1)
                p=simp(np.c_[ax[q],np.full(len(q),ax[r]),T[r,q]],.001)
                near=prev is not None and math.dist(prev[:2],p[0,:2])<.09
                if near:
                    zz=max(prev[2],p[0,2])+0.0
                    m=np.linspace(0,1,12);za=at(T,prev[0]+(p[0,0]-prev[0])*m,prev[1]+(p[0,1]-prev[1])*m).max();zz=max(zz,za)
                    if zz>prev[2]+.0005:L.append('G1Z%.4f'%zz)
                    L.append('G1X%.4fY%.4f'%tuple(p[0,:2]));L.append('Z%.4f'%p[0,2])
                else:
                    L+=['G0Z%.4f'%TR,'G0X%.4fY%.4f'%tuple(p[0,:2]),'G0Z%.4f'%min(TR,at(contactC,p[0,0],p[0,1])+.02) if False else 'G0Z%.4f'%TR,'G1Z%.4fF9.0'%p[0,2],'G1F18.0']
                L+=[('G1' if i==0 else '')+F(*v) for i,v in enumerate(p[1:])];prev=p[-1];mk[r,q]=True
    cur=carve(cur,T,mk,'W');L.append('G0Z%.4f'%TR)
write('3 rough W01004',L);print('small rough total',round(tm(HEAD+L),1),'min',len(L))
C=contact(cur);E=C-Tw;E[~cW]=0;print('left for finish: 50/95/99.9/max',np.percentile(E[cW],[50,95,99.9,100]).round(3));np.save(name+'/cur3.npy',cur)
# 4 finish: proven path moved up
out=[];src=open(G+'CR3 A 3 finish W01004.gcode').read().split('S18000M3\n')[1].split('M5')[0].split('\n')
for l in src:
    if not l.strip():continue
    def f(m):
        v=float(m[1]);return 'Z%.4f'%(LIFT if v>.5 else v+dz)
    out.append(re.sub(r'Z(-?[\d.]+)',f,l))
while out[-1].startswith('G0'):out.pop()
write('4 finish W01004',out);print('finish',round(tm(HEAD+out)/60,2),'h')
