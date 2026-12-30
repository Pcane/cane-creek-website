import numpy as np
from pred import mod,F,colour,QP,QR
from scipy.ndimage import gaussian_filter as G,distance_transform_edt as E,zoom
from PIL import Image,ImageDraw,ImageFont
P=690;N=2*P;c=(np.arange(N)+.5)/P-1;X,Y=np.meshgrid(c,-c)
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def box(cx,cy,w,h,r=.03):            # signed distance, negative inside
    dx=np.abs(X-cx)-w/2+r;dy=np.abs(Y-cy)-h/2+r
    return np.hypot(np.maximum(dx,0),np.maximum(dy,0))+np.minimum(np.maximum(dx,dy),0)-r
H=np.zeros((N,N))
def well(cx,cy,w,h,dep):              # sloped wall, about 15 to 25 degrees of draft
    global H;H=np.minimum(H,-dep*ss(0,.012+.28*dep,-box(cx,cy,w,h)))
W=.30;gap=.085;hh_=.50;dep=[.01,.02,.03,.04,.05,.06,.07,.08,.09,.10]
xs=[-.92+W/2+(i%5)*(W+gap) for i in range(10)];ys=[.67]*5+[.085]*5
for x,y_,d in zip(xs,ys,dep): well(x,y_,W,hh_,d)
well(-.3275,-.57,1.185,.70,.035)      # wide flat floor, raised-line depth
well(.6275,-.57,.585,.70,.20)         # pocket with one soft rounded mound, for slopes
mr=np.hypot((X-.6275)/.235,(Y+.57)/.29);H=np.where(mr<1,np.maximum(H,-.20+.20*np.cos(np.clip(mr,0,1)*np.pi/2)**1.3),H)
e=1-np.maximum(np.abs(X),np.abs(Y));H=G(H,P*.005)-.03*(1-ss(0,.03,e));np.save('tablet.npy',H)
Z=np.pad(H[1::3,1::3]+.19,60,mode='edge');D=np.interp(G(mod.predict(F(Z).reshape(-1,8)).reshape(Z.shape),4),QP,QR)[60:-60,60:-60];D=zoom(D,3,order=1)[:N,:N]
gy,gx=np.gradient(H*P);nz=1/np.sqrt(1+gx**2+gy**2);L=np.array([-.45,.55,.75]);L/=np.linalg.norm(L)
s=np.clip(-gx*nz*L[0]+gy*nz*L[1]+nz*L[2],0,1)/L[2];hh=L+[0,0,1];hh/=np.linalg.norm(hh);sp=np.clip(-gx*nz*hh[0]+gy*nz*hh[1]+nz*hh[2],0,1)**140
im=colour(np.clip(D,0,.95))*1.18*(.42+.58*s)[...,None]+.3*sp[...,None];t=Image.fromarray((im.clip(0,1)*255).astype('uint8'));t.save('tab_t.png')
f=lambda n,b=0:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf'%('-Bold' if b else ''),n);C=(45,42,38)
Wd=Image.new('RGB',(2250,1700),(250,248,243));d=ImageDraw.Draw(Wd)
d.text((50,28),'Glaze step tablet, 2 x 2 inch test tile',font=f(58,1),fill=C)
d.text((50,104),'Celadon forecast. Depths are fired inches.',font=f(34),fill=C)
ox,oy=50,235;Wd.paste(t,(ox,oy))
for x,y_,v in zip(xs,ys,dep): d.text((ox+(x+1)*P,oy+(1-y_-hh_/2-.0425)*P),'%.2f"'%v,font=f(32,1),fill=C,anchor='mm')
d.text((ox+(-.3275+1)*P,oy+N+32),'Flat floor: 0.035"',font=f(36,1),fill=C,anchor='mm');d.text((ox+(.6275+1)*P,oy+N+32),'0 to 0.20" slope',font=f(36,1),fill=C,anchor='mm')
x0=1500;y=190;d.text((x0,y),'The mold, each side',font=f(42,1),fill=C);S=680;y+=65;u=S/7
d.rectangle((x0,y,x0+S,y+S),fill=(232,226,214),outline=C,width=3);q=int(2.19*u);o=(7-2*2.19-.6)/2
for i in range(4): Wd.paste(t.convert('L').convert('RGB').transpose(Image.FLIP_LEFT_RIGHT).resize((q,q),Image.LANCZOS),(int(x0+(o+i%2*(2.19+.6))*u),int(y+(o+i//2*(2.19+.6))*u)))
d.text((x0,y+S+14),'7 x 7 x 3" block. Four cavities, 2.19" each.',font=f(28),fill=C);d.text((x0,y+S+52),'About 1" of plaster outside, 0.6" between.',font=f(28),fill=C)
y+=S+130;d.text((x0,y),'Deep row from the side',font=f(42,1),fill=C);d.text((x0,y+56),'(height drawn 4 times bigger)',font=f(28),fill=C)
row=H[int((1-.085)*P)];k=S/2;pts=[(x0+(a+1)*k,y+150-v*k*4) for a,v in zip(c[::6],row[::6])]
d.polygon(pts+[(x0+S,y+340),(x0,y+340)],fill=(196,178,150),outline=C)
Wd.save('glaze-step-tablet.jpg',quality=92)
for x,y_,v in zip(xs,ys,dep): i=int((1-y_)*P);j=int((x+1)*P);print(v,'floor %.3f'%H[i,j],'dens %.2f'%D[i,j])
print('flat',H[int(1.57*P),int(.6725*P)],D[int(1.57*P),int(.6725*P)],H.min(),H.max())
v=15/(10.25**2*3.5);print('plaster 7x7x3',v*147,v*147*.7,'6.5',v*126.75,v*126.75*.7)
