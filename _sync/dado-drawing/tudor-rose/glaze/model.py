import numpy as np
from scipy.ndimage import gaussian_filter as G,maximum_filter as MX,distance_transform_edt as E
from sklearn.ensemble import HistGradientBoostingRegressor as HG
PX=230
def disk(s): 
    k=int(s*PX);y,x=np.mgrid[-k:k+1,-k:k+1];return x*x+y*y<=k*k
def F(Z):
    from PIL import Image
    h=G(Z,PX*.012);s=h[::4,::4];out=[]
    up=lambda a:np.asarray(Image.fromarray(a.astype('float32')).resize(h.shape[::-1],Image.BILINEAR)).astype(float)
    import scipy.ndimage as nd
    for w in(.06,.12,.22,.40):                      # how far below the highest thing within w inches
        k=int(round(w*PX/4));y,x=np.mgrid[-k:k+1,-k:k+1];out.append(np.clip(up(G(nd.maximum_filter(s,footprint=x*x+y*y<=k*k),PX*w/4*.45))-h,-.02,.13))
    for w in(.03,.06,.12,.25): out.append(np.clip(G(h,PX*w)-h,-.05,.05))
    return np.stack(out,-1)
Z=np.load('Z.npy');a=np.load('book_rect.npy');D=np.load('D.npy');N=len(Z);c=(np.arange(N)+.5)/PX-3;X,Y=np.meshgrid(c,-c)
M=np.maximum(abs(X),abs(Y))
m=((M<2.6)|((M>2.72)&(M<2.92)))&(a.min(2)<.86)&~((X>1.95)&(Y>1.95)&(X+Y>4.0))      # leave out the one corner that got too little glaze
ft=F(Z)
def fit(k,seed=0):
    i=np.flatnonzero(k);i=np.random.default_rng(seed).choice(i,min(300000,len(i)),False)
    return HG(max_iter=150,max_leaf_nodes=15,min_samples_leaf=2000,learning_rate=.08).fit(ft.reshape(-1,8)[i],D.ravel()[i])
# honest test: learn on the left half, predict the right half, and the other way round
P=np.zeros_like(D)
P[X>=0]=fit(m&(X<0)).predict(ft[X>=0]);P[X<0]=fit(m&(X>=0)).predict(ft[X<0])
print('held-out corr %.2f'%np.corrcoef(P[m],D[m])[0,1],'smoothed .05in %.2f'%np.corrcoef(G(P,11)[m],G(D,11)[m])[0,1])
mod=fit(m)
# colour of the real glaze at each density, from the photo
lev=np.linspace(0,.95,20);lut=np.array([np.median(a[m&(abs(D-v)<.03)],0) for v in lev])
print((lut*255).round())
def colour(D_):
    return np.stack([np.interp(D_,lev,lut[:,k]) for k in range(3)],-1)
import pickle;pickle.dump((mod,lev,lut),open('m.pkl','wb'));np.save('P.npy',P)
# depth/width table, from places on the real tile
h=G(Z,PX*.012);dr=ft[...,1]
r=np.hypot(X,Y);inn=m&(Z>.10)&(r<2.4)
for lo,hi in((0,.01),(.01,.02),(.02,.03),(.03,.04),(.04,.05),(.05,.07),(.07,.1)):
    k=inn&(dr>=lo)&(dr<hi);print('inside rose, drop %.2f-%.2f'%(lo,hi),k.sum(),'median den %.2f'%np.median(D[k]),'IQR',np.percentile(D[k],[25,75]).round(2),(np.median(a[k],0)*255).round())
