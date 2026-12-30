import numpy as np
from pred import mod,F,colour,QP,QR
from scipy.ndimage import gaussian_filter as G,distance_transform_edt as E,zoom
from PIL import Image,ImageDraw,ImageFont
P=690;N=3*P;Q=460;NQ=1380;c=(np.arange(N)+.5)/P-1.5;X,Y=np.meshgrid(c,-c)
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def box(cx,cy,w,h,r=.03):            # signed distance, negative inside
    dx=np.abs(X-cx)-w/2+r;dy=np.abs(Y-cy)-h/2+r
    return np.hypot(np.maximum(dx,0),np.maximum(dy,0))+np.minimum(np.maximum(dx,dy),0)-r
H=np.zeros((N,N))
def well(cx,cy,w,h,dep):              # sloped wall, about 15 to 25 degrees of draft
    global H;H=np.minimum(H,-dep*ss(0,.012+.28*dep,-box(cx,cy,w,h)))
W=.46;gap=.115;hh_=.60;dep=[.01,.02,.03,.04,.05,.06,.07,.08,.09,.10]
xs=[-1.38+W/2+(i%5)*(W+gap) for i in range(10)];ys=[1.08]*5+[.35]*5
for x,y_,d in zip(xs,ys,dep): well(x,y_,W,hh_,d)
cy_=-.7225;hy=1.315
FX=-.8625;well(FX,cy_,1.035,hy,.035)       # wide flat floor, raised-line depth
PXc=.575;well(PXc,cy_,1.61,hy,.20)
ANG=[14,19,37,56,26];DD=np.array([.20/np.tan(np.radians(a)) for a in ANG])
def poly(rot):
    q=np.radians(rot+72*np.arange(5));n_=np.stack([np.cos(q),np.sin(q)],1);V=[]
    for k in range(5): V.append(np.linalg.solve(np.stack([n_[k],n_[(k+1)%5]]),[DD[k],DD[(k+1)%5]]))
    return n_,np.array(V)
best=min(range(0,360,2),key=lambda a:max(np.ptp(poly(a)[1][:,0])/1.45,np.ptp(poly(a)[1][:,1])/1.15));nn,VV=poly(best)
sc=min(1,1.38/np.ptp(VV[:,0]),1.08/np.ptp(VV[:,1]));VV=VV*sc;pk=np.array([PXc,cy_])-(VV.max(0)+VV.min(0))/2;HT=.20*sc
print('rot',best,'scale %.2f'%sc,'bbox',np.ptp(VV,axis=0).round(2),'height %.3f'%HT)
pyr=HT-np.max([((X-pk[0])*a+(Y-pk[1])*b)*np.tan(np.radians(g)) for (a,b),g in zip(nn,ANG)],0);pyr=np.minimum(pyr,HT-.004)
H=np.where(pyr>0,np.maximum(H,-.20+pyr),H)
e=1.5-np.maximum(np.abs(X),np.abs(Y));H=G(H,P*.005)-.03*(1-ss(0,.03,e));np.save('tablet.npy',H)
Z=np.pad(H[1::3,1::3]+.19,60,mode='edge');D=np.interp(G(mod.predict(F(Z).reshape(-1,8)).reshape(Z.shape),4),QP,QR)[60:-60,60:-60];D=zoom(D,3,order=1)[:N,:N]
gy,gx=np.gradient(H*P);nz=1/np.sqrt(1+gx**2+gy**2);L=np.array([-.45,.55,.75]);L/=np.linalg.norm(L)
s=np.clip(-gx*nz*L[0]+gy*nz*L[1]+nz*L[2],0,1)/L[2];hh=L+[0,0,1];hh/=np.linalg.norm(hh);sp=np.clip(-gx*nz*hh[0]+gy*nz*hh[1]+nz*hh[2],0,1)**140
im=colour(np.clip(D,0,.95))*1.18*(.42+.58*s)[...,None]+.3*sp[...,None];t=Image.fromarray((im.clip(0,1)*255).astype('uint8'));t.save('tab_t.png')
f=lambda n,b=0:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf'%('-Bold' if b else ''),n);C=(45,42,38)
Wd=Image.new('RGB',(2250,1700),(250,248,243));d=ImageDraw.Draw(Wd)
d.text((50,28),'Glaze step tablet, 3 x 3 inch test tile',font=f(58,1),fill=C)
d.text((50,104),'Celadon forecast. Depths are fired inches.',font=f(34),fill=C)
ox,oy=50,235;Wd.paste(t.resize((NQ,NQ),Image.LANCZOS),(ox,oy))
for x,y_,v in zip(xs,ys,dep): d.text((ox+(x+1.5)*Q,oy+(1.5-y_-hh_/2-.058)*Q),'%.2f"'%v,font=f(32,1),fill=C,anchor='mm')
d.text((ox+(FX+1.5)*Q,oy+NQ+32),'Flat floor: 0.035"',font=f(33,1),fill=C,anchor='mm');d.text((ox+(PXc+1.5)*Q,oy+NQ+32),'Five slopes, 0.20" pocket',font=f(33,1),fill=C,anchor='mm')
x0=1500;y=190;d.text((x0,y),'On a full size block',font=f(42,1),fill=C);S=680;y+=65;u=S/10.25
d.rectangle((x0,y,x0+S,y+S),fill=(232,226,214),outline=C,width=3);q=int(3.28*u);o=(10.25-2*3.28-.7)/2
for i in range(4): Wd.paste(t.convert('L').convert('RGB').transpose(Image.FLIP_LEFT_RIGHT).resize((q,q),Image.LANCZOS),(int(x0+(o+i%2*(3.28+.7))*u),int(y+(o+i//2*(3.28+.7))*u)))
d.text((x0,y+S+14),'10 1/4" square. Four 3.28" cavities on one side.',font=f(28),fill=C);d.text((x0,y+S+52),'About 1 1/2" of plaster outside, 0.7" between.',font=f(28),fill=C)
y+=S+120;d.text((x0,y),'The five-sided peak',font=f(42,1),fill=C);d.text((x0,y+54),'Each side slopes at its own angle',font=f(28),fill=C)
k=300;ctr=np.array([x0+S/2,y+290]);mid=(VV.max(0)+VV.min(0))/2;T_=lambda p:(ctr[0]+(p[0]-mid[0])*k,ctr[1]-(p[1]-mid[1])*k)
o_=T_((0,0))
for i_ in range(5):
    p1,p2=VV[i_-1],VV[i_];g=(ANG[i_]-14)/42;d.polygon([o_,T_(p1),T_(p2)],fill=(int(226-70*g),int(212-80*g),int(186-88*g)),outline=C)
for i_ in range(5):
    p1,p2=VV[i_-1],VV[i_];m_=(p1+p2)/2;t_='%d\u00b0'%round(ANG[i_]);ins=ANG[i_]<40;q_=m_*.62 if ins else m_+nn[i_]*.11;d.text(T_(q_),t_,font=f(32,1),fill=C,anchor='mm')
Wd.save('glaze-step-tablet.jpg',quality=92)
for x,y_,v in zip(xs,ys,dep): i=int((1.5-y_)*P);j=int((x+1.5)*P);print(v,'floor %.3f'%H[i,j],'dens %.2f'%D[i,j])
print('min',H.min())
v=15/(10.25**2*3.5);print('lb',v*9.25**2*3,v*9.25**2*3*.7)
