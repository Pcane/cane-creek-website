import numpy as np
from scipy.ndimage import gaussian_filter as G,distance_transform_edt as E,maximum_filter
PX=230
def feats(Z):
    h=G(Z,PX*.012)
    F=[G(h,PX*s)-h for s in(.03,.06,.12,.25)]
    F2=[np.maximum(f,0) for f in F]+[np.minimum(f,0) for f in F]
    return F2+[np.clip(.19-h,-.12,.2)]
if __name__=='__main__':
    Z=np.load('Z.npy');a=np.load('book_rect.npy');N=len(Z)
    lin=G(a,(4,4,0))**2.2;D=np.log((lin[...,1]+.005)/(lin[...,0]+.005));np.save('D.npy',D)
    c=(np.arange(N)+.5)/PX-3;X,Y=np.meshgrid(c,-c);m=(np.maximum(abs(X),abs(Y))<2.6)&(a.min(2)<.86)
    r=np.hypot(X,Y)
    F=feats(Z);A=np.stack([f[m] for f in F]+[np.ones(m.sum())],1);w,*_=np.linalg.lstsq(A,D[m],rcond=None);p=A@w
    print('R2',1-((D[m]-p)**2).sum()/((D[m]-D[m].mean())**2).sum(),'corr',np.corrcoef(p,D[m])[0,1]);np.save('w.npy',w)
    q=np.percentile(D[m],[5,25,50,75,95,99]);print('density pct',q.round(2))
    # low spots: how far below the surroundings
    low=maximum_filter(G(Z,PX*.01),size=int(.24*PX))-G(Z,PX*.012)      # below the highest point within 0.12in
    B=np.digitize(low,[0,.01,.02,.03,.04,.05,.06,.08,.10,.14,.2])
    flat=low<0
    print('drop below highest point within .12in -> density, rgb')
    for b in range(1,12):
        k=m&(B==b)
        if k.sum()>300: print(b,'%.3f'%low[k].mean(),'n',k.sum(),'den %.2f sd %.2f'%(D[k].mean(),D[k].std()),(a[k].mean(0)*255).round())
    # named zones
    bg=(Z<.10);wall=E(bg)/PX
    tri=(abs(X)>1.95)&(abs(Y)>1.95)&(np.minimum(3-abs(X)-.45,1)>0)
    from scipy.ndimage import label
    L,k=label(bg&m);
    print('background by distance from the nearest wall')
    for lo,hi in((.02,.06),(.06,.1),(.1,.15),(.15,.2),(.2,.3),(.3,.5)):
        k=m&bg&(wall>=lo)&(wall<hi)
        if k.sum()>200:print(lo,hi,k.sum(),'den %.2f'%D[k].mean(),(a[k].mean(0)*255).round())
    ids=[(i,(L==i).sum()/PX**2) for i in range(1,L.max()+1) if (L==i).sum()>2000]
    for i,s in ids:
        k=L==i;print('pocket',i,'%.2f in2'%s,'at',X[k].mean().round(1),Y[k].mean().round(1),'h %.3f'%Z[k].mean(),'den %.2f'%D[k].mean(),(a[k].mean(0)*255).round())
    rim=(np.maximum(abs(X),abs(Y))>2.72)&(np.maximum(abs(X),abs(Y))<2.9)&(a.min(2)<.86);print('flat rim',D[rim].mean(),(a[rim].mean(0)*255).round())
    b=r<.35;print('button top',D[b].mean(),(a[b].mean(0)*255).round())
