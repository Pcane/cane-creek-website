import cv2,numpy as np,cairosvg,sys
s=cv2.imread('src.png')[:,:,:3].astype(np.float32);K=8
u=cv2.resize(s,None,fx=K,fy=K,interpolation=cv2.INTER_CUBIC);g=np.array([57,104,5],np.float32);bg=np.array([202,200,199],np.float32)
t=((u-bg)@(g-bg))/((g-bg)@(g-bg));m=(cv2.GaussianBlur(t,(0,0),5)>.5).astype(np.uint8)
n,l,st,c=cv2.connectedComponentsWithStats(m)
L=[]
for i in range(1,n):
    x,y,w,h,a=st[i]/K
    if st[i][4]<K*K*6 or w>400 or x+w/2>256 or y>470:continue
    L.append((i,round(x),round(y),round(w),round(h)))
if __name__=='__main__':print(L)
def path(i):
    q=(l==i).astype(np.uint8);cs,_=cv2.findContours(q,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE);d=''
    for c in cs:
        if len(c)<60:continue
        p=c[:,0].astype(float)/K;p=p[::6]
        d+='M'+' L'.join(f'{246+(x-256)*.9:.2f} {(y-14)*.9+26:.2f}' for x,y in p)+'Z '
    return d
