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
W=.245;gap=.074;dep=[.01,.02,.03,.04,.06,.10];xs=[-.92+W/2+i*(W+gap) for i in range(6)]
for x,d in zip(xs,dep): well(x,.645,W,.55,d)
well(.62,-.39,.60,1.06,.06)           # wide well, same depth as step 5
well(-.32,-.39,1.20,1.06,.10)         # pocket the flower sits in
fx,fy=-.32,-.39;r=np.hypot(X-fx,Y-fy);A=np.arctan2(Y-fy,X-fx);R=.475
T=np.full_like(H,-.10);U=np.zeros_like(H,bool)
for k in range(5):
    a=(A-np.radians(90+72*k)+np.pi)%(2*np.pi)-np.pi;t=a/np.radians(36)
    m=(r<R*(1-.12*np.abs(t)**4))&(np.abs(t)<1)&((np.radians(36)-np.abs(a))*r>.008);m=G(m.astype(float),P*.018)>.5
    d=E(m)/P;rad=np.clip((r-.13)/(R-.13),0,1);h=-.085+.085*rad**1.3*(.8+.2*np.exp(-d/.05))
    for s in(-.20,.20): h-=.035*np.exp(-((a-s)*r/.017)**2)*ss(.03,.07,d)*ss(.14,.2,r)
    h-=.035*(1-ss(0,.022,d));T=np.where(m,np.maximum(h,-.10),T);U|=m
B=[(0,0)]+[(.092*np.cos(q),.092*np.sin(q)) for q in np.arange(6)*np.pi/3];b=np.min([np.hypot(X-fx-p,Y-fy-q) for p,q in B],0)
m=b<.056;T=np.where(m,-.055+.055*np.sqrt(np.clip(1-(b/.058)**2,0,1)),T);U|=m
H=np.where(U,T,H)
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
for x,v in zip(xs,dep): d.text((ox+(x+1)*P,oy-34),'%.2f"'%v,font=f(36,1),fill=C,anchor='mm')
d.text((ox+(fx+1)*P,oy+N+32),'Flower: how it breaks',font=f(36,1),fill=C,anchor='mm');d.text((ox+(.62+1)*P,oy+N+32),'Wide: 0.06"',font=f(36,1),fill=C,anchor='mm')
x0=1500;y=190;d.text((x0,y),'The mold, each side',font=f(42,1),fill=C);S=680;y+=65;u=S/7
d.rectangle((x0,y,x0+S,y+S),fill=(232,226,214),outline=C,width=3);q=int(2.19*u);o=(7-2*2.19-.6)/2
for i in range(4): Wd.paste(t.convert('L').convert('RGB').transpose(Image.FLIP_LEFT_RIGHT).resize((q,q),Image.LANCZOS),(int(x0+(o+i%2*(2.19+.6))*u),int(y+(o+i//2*(2.19+.6))*u)))
d.text((x0,y+S+14),'7 x 7 x 3" block. Four cavities, 2.19" each.',font=f(28),fill=C);d.text((x0,y+S+52),'About 1" of plaster outside, 0.6" between.',font=f(28),fill=C)
y+=S+130;d.text((x0,y),'The six steps from the side',font=f(42,1),fill=C);d.text((x0,y+56),'(height drawn 4 times bigger)',font=f(28),fill=C)
row=H[int((1-.645)*P)];k=S/2;pts=[(x0+(a+1)*k,y+150-v*k*4) for a,v in zip(c[::6],row[::6])]
d.polygon(pts+[(x0+S,y+340),(x0,y+340)],fill=(196,178,150),outline=C)
Wd.save('glaze-step-tablet.jpg',quality=92)
for x,v in zip(xs,dep): i=int((1-.645)*P);j=int((x+1)*P);print(v,'floor %.3f'%H[i,j],'dens %.2f'%D[i,j])
print('wide',H[int(1.39*P),int(1.62*P)],D[int(1.39*P),int(1.62*P)],H.min(),H.max())
v=15/(10.25**2*3.5);print('plaster 7x7x3',v*147,v*147*.7,'6.5',v*126.75,v*126.75*.7)
