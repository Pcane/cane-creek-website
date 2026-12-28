import cv2,numpy as np
G=lambda a,s:cv2.GaussianBlur(a.astype(np.float32),(0,0),s)
hx=lambda h:np.array([int(h[i:i+2],16) for i in(5,3,1)],np.float32)
def shade(h,deep,mid,light,relief=1.,N=1200):
    """h: height 0..1. glaze pools dark in the low places, breaks light on edges"""
    pool=G(h,N/60)-h; edge=h-G(h,N/170); 
    t=np.clip(.42+.55*(h-h.mean())-1.5*pool,0,1)[...,None]
    c=hx(deep)*(1-t)+hx(mid)*t
    e=np.clip(edge*4.2,0,.62)[...,None];c=c*(1-e)+hx(light)*e
    g=np.clip(-edge*3.4,0,.7)[...,None];c=c*(1-g)+hx(deep)*.55*g
    s=G(h,2.2);gx=cv2.Sobel(s,cv2.CV_32F,1,0)*N/1200*relief;gy=cv2.Sobel(s,cv2.CV_32F,0,1)*N/1200*relief
    L=np.clip((gx*.8+gy*1.25)*4.2,-.42,.36)[...,None]
    c=c*(1+L*.75)
    sp=np.clip(-(gx+gy)*0-.35,0,1)[...,None]*.35
    c=c*(1-sp)+255*sp
    y,x=np.mgrid[0:N,0:N]/N;c*=(1.05-.1*(x+y)/2)[...,None]
    return np.clip(c,0,255)
def rose(N=1200):
    m=cv2.imread('/mnt/user-data/uploads/send to cnc/2 cleaned/CR3 side A v3 balloon - mold.png',0).astype(np.float32)/255
    S=m.shape[0];a,b=int(S*.066),int(S*.938);h=1-m[a:b,a:b];h=h[:,::-1]
    n=int(N*.93);h=cv2.resize(h,(n,n),interpolation=cv2.INTER_AREA)
    lo,hi=np.percentile(h,2),np.percentile(h,99.7);h=np.clip((h-lo)/(hi-lo),0,1.05)
    H=np.full((N,N),.30,np.float32);o=(N-n)//2;H[o:o+n,o:o+n]=h
    return rim(H,.045,.36)
def rim(H,w,v):
    N=H.shape[0];y,x=np.mgrid[0:N,0:N];d=np.minimum(np.minimum(x,N-1-x),np.minimum(y,N-1-y))/N
    k=np.clip((w-d)/.008+.5,0,1);R=v*np.clip(np.sqrt(np.clip(d/.02,0,1)),0,1)
    return (H*(1-k)+R*k).astype(np.float32)
def geo(N=1200):
    s=2;M=N*s;U=M/2/1.125                      # half tile inside the rim = 1
    P=lambda q:np.round((np.array(q,float)*U+M/2)*16).astype(np.int32)
    H=np.zeros((M,M),np.float32)
    def put(polys,v):
        for q in polys:
            k=np.zeros((M,M),np.uint8);cv2.fillPoly(k,[P(q)],255,cv2.LINE_AA,4)
            k=cv2.erode(k,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(int(.009*M)|1,)*2))   # groove between pieces
            d=cv2.distanceTransform((k>127).astype(np.uint8),cv2.DIST_L2,5)/(.011*M)
            r=np.sqrt(np.clip(1-(1-np.clip(d,0,1))**2,0,1))*v;np.maximum(H,r,out=H)
    th=np.linspace(0,2*np.pi,200);put([np.c_[.35*np.cos(th),.35*np.sin(th)]],.8)
    from scipy.interpolate import splprep,splev
    def sp(p,n=50):
        t,_=splprep(np.array(p,float).T,s=0,k=min(3,len(p)-1));return np.array(splev(np.linspace(0,1,n),t)).T
    A=sp([(.705,.16),(.706,.29),(.745,.46),(.85,.68),(1,.90)]);C=sp([(.84,.145),(.90,.26),(.975,.42)])
    a45=A[np.argmin(abs(A[:,1]-.455))]
    ar=np.linspace(-np.pi/2+.02,-np.pi-.02,80);arc=np.c_[.69+.53*np.cos(ar),.69+.53*np.sin(ar)]
    top=A[A[:,1]<=.455];bot=A[A[:,1]>=.455]
    sw=lambda q:np.array(q)[:,::-1]
    Q=[np.vstack([arc,sw(A),[(1,1)],A[::-1]]),                       # big petal
       np.vstack([top,[(.985,.455)],C[::-1],[(.72,.145)]]),          # small shield
       np.vstack([C,[(1,.42),(1,.145)]]),
       np.vstack([bot,[(1,.90),(1,.475),(.75,.475)]])]
    Q+= [sw(q) for q in Q[1:]]
    arrow=np.array([(.58,-.125),(1,-.125),(1,.125),(.58,.125),(.70,0)])
    for i in range(4):
        c,s_=[(1,0),(0,1),(-1,0),(0,-1)][i];R=np.array([[c,-s_],[s_,c]])
        put([q@R.T for q in Q],.72);put([arrow@R.T],.85)
    H=cv2.resize(H,(N,N),interpolation=cv2.INTER_AREA);return rim(H,.056,.8)
if __name__=='__main__':
    r=shade(rose(),'#94691a','#cba340','#ecdcaa',.8);g=shade(geo(),'#6b440c','#ad7826','#dcc285');g2=shade(geo(),'#12402a','#1d6b45','#a9b98a')
    r,g,g2=[i.round().astype(np.uint8) for i in(r,g,g2)];cv2.imwrite('rose.png',r);cv2.imwrite('geo.png',g);cv2.imwrite('geog.png',g2)
    cv2.imwrite('z.png',np.hstack([cv2.resize(i,(660,660),interpolation=cv2.INTER_AREA) for i in(r,g,g2)]))
