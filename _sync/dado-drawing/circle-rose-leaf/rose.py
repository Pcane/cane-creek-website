import numpy as np
from scipy.ndimage import gaussian_filter as G, distance_transform_edt as EDT
from PIL import Image
PX=230;N=6*PX
y,x=np.mgrid[0:N,0:N]; X=(x+.5)/PX-3; Y=3-(y+.5)/PX   # inches, Y up
def ss(a,b,t): t=np.clip((t-a)/(b-a),0,1);return t*t*(3-2*t)
def over(H,h,mask):            # lay a shape on top where it is inside its outline
    return np.where(mask,np.maximum(h,0),H)
def petal(H,cx,cy,ang,r0,r1,hw,base,rise,seed,s):
    """one ruffled petal: low at the heart, curling up to a rolled outer edge, sides falling away"""
    dx,dy=X-cx,Y-cy;r=np.hypot(dx,dy);a=(np.arctan2(dy,dx)-ang+np.pi)%(2*np.pi)-np.pi
    t=a/hw; rng=np.random.default_rng(seed);j=rng.uniform(-1,1,4)
    edge=r1*(1.02-.17*np.abs(t)**5-.10*np.exp(-((t-.10*j[0])/.20)**2)+.020*np.cos(t*np.pi*2.6+.5*j[1])+.012*j[2]*t)
    f=np.clip((r-r0)/(edge-r0),0,1.2)
    side=hw*(.70+.24*ss(0,.7,f)-.05*np.sin(np.pi*np.clip(f,0,1)*2)*ss(.3,.6,f))
    ins=(r<edge)&(np.abs(a)<side)&(r>r0*.6)
    d=np.minimum(edge-r,(side-np.abs(a))*r)          # inches in from the outline
    h=base+rise*(.12+.88*f**1.5)*(1-.30*(a/side)**2)
    h-=.022*(.5+.5*np.cos(a/hw*np.pi*7))*ss(.08*s,.25*s,d)*(1-.35*f)   # soft ribs
    h+=.018*np.exp(-((d-.05*s)/(.045*s))**2)*ss(.3,.75,f)                 # rolled lip
    h-=.05*(1-ss(0,.05*s,d))
    return over(H,h,ins)
def rose(H,cx,cy,R,rot=0,lift=0.):
    s=R/2.55
    for n,r0,r1,b,ri,o,sd in[(8,.50,1.0,.085,.075,0,1),(8,.27,.69,.155,.075,.5,20),(7,.15,.43,.225,.065,.2,40)]:
        order=list(range(0,n,2))+list(range(1,n,2))
        for q,k in enumerate(order):
            H=petal(H,cx,cy,rot+(k+o)*2*np.pi/n,r0*R*.75,r1*R,np.pi/n*1.05,lift+b+0,ri,sd+k,s)
    r=np.hypot(X-cx,Y-cy);a=np.arctan2(Y-cy,X-cx);rb=.185*R*(1+.035*np.cos(9*a))
    dome=lift+.24+.075*np.sqrt(np.clip(1-(r/rb)**2,0,1))-.008*(.5+.5*np.cos(18*a))*ss(.35,.8,r/rb)
    return over(H,dome,r<rb)
RIB='vein'
LOOSE=0
VALLEY=1
BACK=0
def leaf(H,x0,y0,ang,L,W,base,bend=0.,tip=.05,twist=.03,teeth=9,peak=.39,blunt=.62):
    """rose leaf: pointed oval, toothed edge, sunk midrib, side veins, one half tilted up"""
    ang=np.radians(ang);dx,dy=X-x0,Y-y0;u=(dx*np.cos(ang)+dy*np.sin(ang))/L;v=(-dx*np.sin(ang)+dy*np.cos(ang))/L
    v=v-bend*(u*u-u)*1.0-0*bend
    uu=np.clip(u,0,1);w=W/L*np.sin(np.pi*uu**(np.log(.5)/np.log(peak)))**blunt*(1-.12*uu)
    if not LOOSE:
        w=w*(1-.040*(.5+.5*np.cos(2*np.pi*uu*teeth))*ss(.08,.25,uu)*(1-ss(.85,.97,uu)))
    else:                   # hand-carved edge: a few soft, uneven waves, different on every leaf and each side
        g=np.random.default_rng(int(abs(np.degrees(ang))*7+L*1000)%99991);J=g.uniform(-1,1,(2,5))
        wob=0
        for q,sg in enumerate((1,-1)):
            a1={6:3.3,5:3.0,3:2.2}[teeth]+.35*J[q,0];a2=a1*1.75
            f=(.85+.15*J[q,4])*np.sin(2*np.pi*(a1*uu+.22*J[q,2]))+.10*np.sin(2*np.pi*(a2*uu+.5*J[q,3]))
            wob=np.where(np.sign(v)==sg,f,wob)
        w=w*(1+LOOSE*wob*ss(.10,.30,uu)*(1+.5*ss(.6,.85,uu)))
    av=np.abs(v);ins=(u>0)&(u<1)&(av<w)
    k=np.where(w>1e-3,av/np.maximum(w,1e-3),1);ins=(G(ins.astype(float),PX*.07)>.5) if LOOSE else ins; d=EDT(ins)/PX; inner=ss(.09,.15,d)      # true distance in from the outline
    h=base+.055*np.sin(np.pi*np.clip(uu*.92+.06,0,1))+tip*uu**2
    h+=twist*np.sign(v)*k*1.0
    h+=.022*np.sin(np.pi*np.clip(k,0,1))                          # each half pillowed
    if RIB=='vein':
        h-=.034*np.exp(-(av*L/.028)**2)*(1-.6*uu)*inner                     # midrib groove
        ph=(uu-.42*k*w*1.6)*teeth*.72;q=np.abs((ph+.5)%1-.5)/(teeth*.72)*L
        h-=.016*np.exp(-(q/.020)**2)*ss(.02,.12,k)*inner   # side veins
    elif RIB=='long':      # same ribs as the petals: up and down from left to right, running heart to tip
        nr={6:7,5:7,3:5}.get(teeth,7)
        h-=.025*(.5+.5*np.cos(np.sign(v)*k*np.pi*nr))*ss(.06,.13,d)*(1-.5*ss(.75,.97,uu))
    elif RIB in('fan','para'):
        if RIB=='fan':       # dead straight, all aimed at the middle of the tile, as on the real rose
            ph=((np.arctan2(Y,X)-ang+np.pi)%(2*np.pi)-np.pi)/np.radians({6:5.0,5:5.6,3:9.0}[teeth])
        else:                # dead straight and exactly parallel inside each leaf
            ph=v*L/{6:.185,5:.150,3:.125}[teeth]
        h-=.019*(.5+.5*np.cos(2*np.pi*ph))*ss(.055,.13,d)
    else:                   # same ribs, slanted out from the middle like a leaf
        nr=teeth*1.15
        ph=(uu-.42*k*w*1.9)*nr
        h-=.026*(.5+.5*np.cos(2*np.pi*ph))*ss(.06,.13,d)*ss(.02,.16,k)
        h-=.030*np.exp(-(av*L/.035)**2)*inner
    h+=.040*np.exp(-((d-.050)/.045)**2)-.012*inner       # rolled rim, same width as the petals
    h-=.045*(1-ss(0,.045,d))
    return over(H,np.maximum(h,.012),ins)
def stem(H,pts,w,base):
    p=np.array(pts,float);t=np.linspace(0,1,60)[:,None];c=(1-t)**2*p[0]+2*t*(1-t)*p[1]+t*t*p[2]
    D=np.full(X.shape,9.)
    for q in c: D=np.minimum(D,np.hypot(X-q[0],Y-q[1]))
    return over(H,base+.05*np.sqrt(np.clip(1-(D/w)**2,0,1)),D<w)
def frame(H,b=.33,h=.19):
    m=np.maximum(np.abs(X),np.abs(Y));e=3-m
    f=h*(1-ss(b-.045,b+.02,e))
    f=f-.05*(1-ss(0,.06,e))
    return np.where(e<b+.02,np.maximum(f,np.where(e<b-.01,0,H)),H)
def render(H,kind='celadon',light=(-.55,.62,.62),smooth=.0085,seed=3):
    h=G(H,PX*smooth)
    pool=np.maximum(G(h,PX*.05),h); pool=.45*pool+.55*np.maximum(G(h,PX*.02),h)
    curv=np.clip(G(h,PX*.045)-h,-.05,.08)
    thick=np.clip(.0125+.95*np.maximum(curv,-.012)+.17*np.clip(.17-h,0,.2)**1.15,.0022,.075)
    surf=G(h,PX*.016)
    gy,gx=np.gradient(surf*PX);nz=1/np.sqrt(1+gx*gx+gy*gy);nx,ny=-gx*nz,gy*nz
    L=np.array(light)/np.linalg.norm(light);dif=np.clip(nx*L[0]+ny*L[1]+nz*L[2],0,1)
    ao=np.clip(1-3.2*np.maximum(G(h,PX*.11)-h,0),.45,1)
    clay=np.array([.90,.865,.80])
    rng=np.random.default_rng(seed);n=G(rng.normal(size=h.shape),1.1);n/=n.std()
    n2=G(rng.normal(size=h.shape),40);n2/=n2.std();thick=thick*(1+.035*n2)
    K={'celadon':np.array([25.,6.6,12.0]),'amber':np.array([6.,20.,62.])}[kind]
    c=clay*np.exp(-thick[...,None]*K)
    if kind=='celadon': c+=np.clip(thick-.045,0,.05)[...,None]*np.array([-.3,.3,1.6])*(1+.35*n[...,None])
    c=c*((.34+.86*dif/L[2]*.62)*ao)[...,None]*(1+.008*n[...,None])
    Hh=(L+np.array([0,0,1]));Hh/=np.linalg.norm(Hh);sp=np.clip(nx*Hh[0]+ny*Hh[1]+nz*Hh[2],0,1)
    c+=(.50*sp**160)[...,None]*np.array([1,1,.98])*.8+(.05*sp**18)[...,None]
    return np.clip(c,0,1)
def save(c,f): 
    im=Image.fromarray((c**(1/1.12)*255).astype('uint8'));im.save(f);return im
def tileA():
    H=np.full(X.shape,.0)+.02
    c,s_=np.cos,np.sin
    for k in range(4):
        a=45+90*k
        for da,rr,turn,L,W,b,bd,tw in[(45,1.05,4,1.60,.62,.03,.30,.03),(0,1.10,2,2.45,.80,.075,.20,.03)]:
            t=np.radians(a+da);H=leaf(H,rr*c(t),rr*s_(t),a+da+turn,L,W,b,bd,.03,tw,8)
    H=rose(H,0,0,1.86,rot=np.radians(22.5),lift=.035)
    return frame(H)
def tileB():
    H=np.full(X.shape,.0)+.02
    cx,cy=.62,-.60
    # angle around the rose, start radius, turn, length, width, base, bend
    L=[(172,1.15,14,2.35,.62,.03,-.25),(112,1.15,-12,2.25,.62,.03,.25),(20,1.2,16,1.6,.55,.03,.3),(250,1.2,-6,1.25,.50,.03,.3),
       (322,1.2,-4,1.8,.55,.03,.3),(205,1.2,8,2.2,.66,.06,.25),(74,1.2,-14,2.3,.66,.06,-.25),
       (142,1.1,-3,3.05,.84,.09,.18),(48,1.15,2,2.2,.60,.085,.2)]
    for th,rr,turn,l,w,b,bd in L:
        t=np.radians(th);H=leaf(H,cx+rr*np.cos(t),cy+rr*np.sin(t),th+turn,l,w,b,bd,.03,.03*(1 if bd>0 else -1),8)
    H=rose(H,cx,cy,1.86,rot=.25,lift=.035)
    return frame(H)
def plain():
    H=np.full(X.shape,.0)+.02
    H=rose(H,0,0,2.50,rot=np.radians(22.5))
    return frame(H)
if __name__=='__main__':
    for n,f in[('A',tileA),('B',tileB),('P',plain)]:
        H=f();np.save(n+'.npy',H);save(render(H),n+'.png')
    W=Image.new('RGB',(2800,1400));[W.paste(Image.open(n+'.png'),(10+i*1390,10)) for i,n in enumerate('AB')];W.save('v.jpg')
