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
W=.40;gap=.17;hh_=.42;dep=[.01*k for k in range(1,11)]
xs=[-1.34+W/2+(k%5)*(W+gap) for k in range(10)];ys=[1.5-.20-hh_/2]*5+[1.5-.20-hh_-.38-hh_/2]*5
for x,y_,d in zip(xs,ys,dep): H=np.maximum(H,d*ss(0,.012+.28*d,-box(x,y_,W,hh_,.02)))     # separate raised blocks, sloped sides
LH=.0475*.914;LC=.018/2;LB=.068/2                                                            # raised lines: 60 degree V, fired size
def cell(cx,cy,w,h):
    global H;q=np.abs(box(cx,cy,w,h,.05));H=np.maximum(H,LH*np.clip((LB-q)/(LB-LC),0,1))
CW=(-.56,-.80,1.56,1.06);CS=(.84,-1.03,.60,.60)
cell(*CW);cell(*CS)
e=1.5-np.maximum(np.abs(X),np.abs(Y));H=G(H,P*.005)-.03*(1-ss(0,.03,e));np.save('tablet.npy',H)
Z=np.pad(H[1::3,1::3]+.19,60,mode='edge');D=np.interp(G(mod.predict(F(Z).reshape(-1,8)).reshape(Z.shape),4),QP,QR)[60:-60,60:-60];D=zoom(D,3,order=1)[:N,:N]
gy,gx=np.gradient(H*P);nz=1/np.sqrt(1+gx**2+gy**2);L=np.array([-.45,.55,.75]);L/=np.linalg.norm(L)
s=np.clip(-gx*nz*L[0]+gy*nz*L[1]+nz*L[2],0,1)/L[2];hh=L+[0,0,1];hh/=np.linalg.norm(hh);sp=np.clip(-gx*nz*hh[0]+gy*nz*hh[1]+nz*hh[2],0,1)**140
im=colour(np.clip(D,0,.95))*1.18*(.42+.58*s)[...,None]+.3*sp[...,None];t=Image.fromarray((im.clip(0,1)*255).astype('uint8'));t.save('tab_t.png')
f=lambda n,b=0:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf'%('-Bold' if b else ''),n);C=(45,42,38)
Wd=Image.new('RGB',(2250,1700),(250,248,243));d=ImageDraw.Draw(Wd)
d.text((50,28),'Glaze step tablet, 3 x 3 inch test tile',font=f(58,1),fill=C)
d.text((50,104),'Everything rises out of one flat floor. Celadon forecast, fired inches.',font=f(34),fill=C)
ox,oy=50,190;Wd.paste(t.resize((NQ,NQ),Image.LANCZOS),(ox,oy));TX=lambda x,y:(ox+(x+1.5)*Q,oy+(1.5-y)*Q)
for x,y_,v in zip(xs,ys,dep): d.text(TX(x,y_+hh_/2+.068),'%.2f"'%v,font=f(31,1),fill=C,anchor='mm')
d.text(TX(CW[0],CW[1]),'Wide cell',font=f(33,1),fill=C,anchor='mm');d.text(TX(CS[0],CS[1]),'Small cell',font=f(30,1),fill=C,anchor='mm');d.text(TX(.84,-.42),'Open floor',font=f(33,1),fill=C,anchor='mm')
x0=1490;Sx=700
def sec(y,row,xa,xb,k,z,lab,sub):
    d.text((x0,y),lab,font=f(40,1),fill=C);d.text((x0,y+54),sub,font=f(28),fill=C)
    m_=(c>=xa)&(c<=xb);px=x0+(c[m_]-xa)*k;v=H[int((1.5-row)*P)][m_];b0=y+110+.10*z*k+20
    d.polygon([(a_,b0-h_*z*k) for a_,h_ in zip(px[::3],v[::3])]+[(px[-1],b0+70),(px[0],b0+70)],fill=(196,178,150),outline=C);return b0+110
yy=sec(200,ys[0],-1.45,1.45,Sx/2.9,4,'Steps 0.01 to 0.05 from the side','(height drawn 4 times bigger)')
yy=sec(yy,ys[5],-1.45,1.45,Sx/2.9,4,'Steps 0.06 to 0.10 from the side','(height drawn 4 times bigger)')
yy=sec(yy,CS[1],.44,1.24,Sx/.8,1.6,'Small raised-line cell','(lines 0.0475" deep in the mold, 60° bit)')
d.text((x0,yy+10),'Where to look',font=f(40,1),fill=C)
for k_,l in enumerate(('Foot of each step: color at that depth.','Top edges: how the glaze breaks.','Open floor: a plain flat coat, like field tile.','Cells: how it sits between raised lines.')): d.text((x0,yy+72+k_*48),l,font=f(30),fill=C)
Wd.save('glaze-step-tablet.jpg',quality=92)
for x,y_,v in zip(xs,ys,dep): j=int((x+W/2+gap/2+1.5)*P);i=int((1.5-y_)*P);print('%.2f'%v,'top dens %.2f'%D[i,int((x+1.5)*P)],'floor right of it',(round(float(D[i,min(j,N-9)]),2)))
print('open',D[int(1.92*P),int(2.34*P)],'wide',D[int(2.3*P),int(.94*P)],'small',D[int(2.53*P),int(2.34*P)],'max',H.max())
