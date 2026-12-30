import sys
src=open('verify.py').read().split("cur=np.zeros")[0];exec(src)
def samp(f):
    p=parse(f);pts=[];prev=np.array([0,0,.3])
    for mm,x,y,z in p:
        q=np.array([x,y,z]);n=max(1,int(np.abs(q-prev).max()/.004));u=np.linspace(0,1,n+1)[1:,None];pts.append(np.c_[np.full(n,mm),prev+(q-prev)*u]);prev=q
    return np.vstack(pts)
# stock after files 1,2 : from the generator check
cur=np.load(name+'/cur2.npy')
for f,kd,ch in(('3 rough W01004','W',22.),):
    P=samp(f'{name}/{f}.gcode');s=np.r_[0,np.cumsum(np.hypot(*np.diff(P[:,1:3],axis=0).T))];k=0;ws=0;wr=9
    while k*ch<s[-1]:
        i=(s>=k*ch)&(s<(k+1)*ch);Q=P[i];k+=1
        if not len(Q):continue
        C=cont(cur,kd);iy=(Q[:,2]+M)/H;ix=(Q[:,1]+M)/H;S=MC(C,[iy,ix],order=1);r=Q[:,0]==0;sw=r&(np.r_[0,np.hypot(*np.diff(Q[:,1:3],axis=0).T)]>1e-6)
        b=(S-Q[:,3])[~r];b=b[Q[~r,3]<0] if len(b) else b;rc=(Q[sw,3]-S[sw]).min() if sw.any() else 9
        bm=b.max() if len(b) else 0;ws=max(ws,bm);wr=min(wr,rc)
        if bm>.045 or rc<.005:
            j=np.argmax(b);print(k,'bite',round(bm,3),'at',Q[~r][Q[~r,3]<0][j].round(3) if len(b) else '','rapid',round(rc,3))
        if False:
            j=np.argmin(Q[r,3]-S[r]);print('   rapid at',Q[r][j].round(3))
        new=np.full(Z.shape,9.);a,c=np.round(iy[~r]).astype(int),np.round(ix[~r]).astype(int);np.minimum.at(new,(a,c),Q[~r,3]);cur=carve(cur,new,new<8,kd)
    print(f,'worst bite',ws.round(3),'worst rapid clearance',round(wr,3))
