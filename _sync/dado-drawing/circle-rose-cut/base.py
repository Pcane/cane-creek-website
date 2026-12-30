import re,math,numpy as np
from PIL import Image
from scipy.ndimage import zoom
G='/mnt/user-data/uploads/send to cnc/3 gcode/'
a=np.asarray(Image.open('/mnt/user-data/uploads/send to cnc/2 cleaned/CR3 side A v3 balloon - mold.png')).astype(float)
S0=-.6872+(a-1)/254*.2157
H=.005;M=3.40;n=int(round(2*M/H))+1;ax=np.linspace(-M,M,n)
def surf(dz):
    from scipy.ndimage import map_coordinates as MC
    X,Y=np.meshgrid(ax,ax);c=(X+3.285)*400-.5;r=(3.285-Y)*400-.5   # row 0 = top (Y+)
    Z=MC(S0,[r,c],order=1,mode='nearest')+dz
    Z[(abs(X)>3.285)|(abs(Y)>3.285)]=0
    return Z                                  # Z[iy,ix], iy increases with Y
def prof(kind):
    R={'M':.125,'W':.03937}[kind];sh={'M':.125,'W':.0625}[kind];k=int(sh/H)+1
    u=np.arange(-k,k+1)*H;U,V=np.meshgrid(u,u);r=np.hypot(U,V)
    if kind=='M':h=np.where(r<=R,R-np.sqrt(np.clip(R*R-r*r,0,None)),np.nan)
    else:
        t=math.radians(2.24);rt=R*math.cos(t);zt=R-R*math.sin(t)
        h=np.where(r<=rt,R-np.sqrt(np.clip(R*R-r*r,0,None)),zt+(r-rt)/math.tan(t));h[r>sh]=np.nan
    return k,h
def tipmap(Z,kind,fill=0.):
    """lowest tip height with no gouge"""
    k,h=prof(kind);P=np.pad(Z,k,constant_values=fill);o=np.full(Z.shape,-9.)
    for i in range(2*k+1):
        for j in range(2*k+1):
            if h[i,j]==h[i,j]:np.maximum(o,P[i:i+Z.shape[0],j:j+Z.shape[1]]-h[i,j],out=o)
    return o
def carve(cur,tip,mask,kind):
    """cut stock cur with tool at tip where mask"""
    k,h=prof(kind);T=np.where(mask,tip,9.);P=np.pad(T,k,constant_values=9.);o=cur.copy()
    for i in range(2*k+1):
        for j in range(2*k+1):
            if h[i,j]==h[i,j]:np.minimum(o,P[i:i+cur.shape[0],j:j+cur.shape[1]]+h[i,j],out=o)
    return o
def parse(f):
    x=y=z=0;m=0;out=[]
    for l in open(f,errors='replace'):
        for q in re.findall(r'G0*([0-3])(?![\d.])',l):m=int(q)
        d=dict(re.findall(r'([XYZ])\s*(-?[\d.]+)',l))
        if not d:continue
        x,y,z=(float(d.get(c,v)) for c,v in zip('XYZ',(x,y,z)));out.append((m,x,y,z))
    return np.array(out)
