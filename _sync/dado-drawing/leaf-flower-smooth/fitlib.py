import math,json,numpy as np
from scipy.optimize import least_squares
from scipy.spatial import cKDTree
from an import shapes,turn
def pts(seg,n=40):
    t=np.linspace(0,1,n)[:,None]
    P=[np.array(p) for p in seg[1:]]
    if len(P)==2:return P[0]*(1-t)+P[1]*t
    return P[0]*(1-t)**3+3*P[1]*t*(1-t)**2+3*P[2]*t*t*(1-t)+P[3]*t**3
def resample(P,h=.8):
    P=P[np.r_[True,np.hypot(*np.diff(P,axis=0).T)>1e-6]]
    s=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]
    n=max(12,int(s[-1]/h));u=np.linspace(0,s[-1],n)
    return np.c_[np.interp(u,s,P[:,0]),np.interp(u,s,P[:,1])],s[-1]
def build(x,N,A,B):
    K=[A]+[x[2*i:2*i+2] for i in range(N-1)]+[B];o=2*(N-1);th=x[o:o+N+1];h=np.exp(np.clip(x[o+N+1:],.7,4.9))
    out=[]
    for i in range(N):
        a,b=th[i],th[i+1]
        out.append(('C',K[i],K[i]+h[2*i]*np.array([math.cos(a),math.sin(a)]),K[i+1]-h[2*i+1]*np.array([math.cos(b),math.sin(b)]),K[i+1]))
    return out
def fit(Q,L,N):
    n=len(Q);ix=[round(i*(n-1)/N) for i in range(N+1)];d=np.gradient(Q,axis=0);ang=np.unwrap(np.arctan2(d[:,1],d[:,0]))
    x0=np.r_[Q[ix[1:-1]].ravel(),ang[ix],np.full(2*N,math.log(L/N/3))]
    T=np.linspace(0,1,max(12,n//N))
    tr=cKDTree(Q)
    def r(x):
        C=np.vstack([pts(s,len(T)) for s in build(x,N,Q[0],Q[-1])]);C,_=resample(C,L/n);
        m=min(len(C),n);C,_l=C,0
        a=tr.query(C)[0];b=cKDTree(C).query(Q)[0]
        q=np.linspace(0,1,n);c=np.linspace(0,1,len(C));C2=np.c_[np.interp(q,c,C[:,0]),np.interp(q,c,C[:,1])]
        return np.r_[(C2-Q).ravel()]
    S=least_squares(r,x0,max_nfev=120)
    b=build(S.x,N,Q[0],Q[-1]);C=np.vstack([pts(s) for s in b]);
    return b,max(tr.query(C)[0].max(),cKDTree(C).query(Q)[0].max())
