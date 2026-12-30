from carve import *
GROW=(.22,1.0);GM=np.zeros(X.shape);UM=np.zeros(X.shape,bool);TM=np.zeros(X.shape)
q_=lambda x,y:complex(*P(x,y))
# leaf outlines from Peter's drawing: number, base (notch) and tip, in drawing pixels
SRC={'a':(near(605,85),q_(712,95),q_(480,30)),'b':(near(345,80),q_(240,90),q_(455,28)),
     'c':(near(75,600),q_(95,705),q_(28,472)),'d':(near(880,630),q_(850,725),q_(922,512)),
     'UL':(near(118,103),q_(205,190),q_(12,10)),'UR':(near(828,125),q_(752,215),q_(928,18)),
     'LL':(near(118,815),q_(200,740),q_(22,920)),'LR':(near(822,838),q_(740,765),q_(935,934))}
Z_=X+1j*Y
def place(i,sb,st,db,dt):
    z=sb+(Z_-db)*(st-sb)/(dt-db);px=(z.real+3)/6*n-.5;py=(3-z.imag)/6*n-.5
    return ND.map_coordinates(S[i][0].astype(float),[py,px],order=1,cval=0)>.5
def veins(u,dm,d,L,n):
    sp=.36 if n==2 else .34;ph=(u-.75*dm)/sp;q=np.abs((ph+.5)%1-.5)*sp*.8
    return .058*np.exp(-(q/.052)**2)*ss(.05,.17,d)*ss(.03,.10,dm)
def cupleaf(H,k,db,dt,base=.085,rise=.105,grow=.03,bend=0):
    """edges high, centre line low, rising a little toward the tip"""
    db,dt=complex(*db),complex(*dt);i,sb,st=SRC[k];M=soft(E_(~place(i,sb,st,db,dt))/PX<grow,.03)
    L=abs(dt-db);w=(Z_-db)*np.conj(dt-db)/L;u,v=w.real,w.imag           # along / across
    U=np.round(u[M]*40).astype(int);lo=U.min();cnt=U.max()-lo+1
    mx=np.full(cnt,-9.);mn=np.full(cnt,9.);np.maximum.at(mx,U-lo,v[M]);np.minimum.at(mn,U-lo,v[M])
    mid=(mx+mn)/2;mid=ND.gaussian_filter1d(np.where(np.isfinite(mid),mid,0),9 if len(k)==1 else 22,mode='nearest')
    c=np.interp(u*40-lo,np.arange(cnt),mid);dm=np.abs(v-c)
    d=E_(M)/PX;t=dm/(dm+d+1e-6)                                         # 0 on the centre line, 1 on the outline
    t=np.clip(t,0,1);f=t**.95
    # starts low where it comes out from behind the flowers and climbs to the corner; one smooth wide channel, curving up to the edges
    g=ss(GROW[0],GROW[1],u/L);edge=.128+.072*g;floor=.064+.048*g;GM[M]=np.broadcast_to(g,M.shape)[M];TM[M]=np.clip(t,0,1)[M]
    h=floor+(edge-floor)*np.clip(t,0,1)**2.0
    h=np.where(M,h,0);h=np.where(M,G(h,PX*.02)/np.maximum(G(M.astype(float),PX*.02),.3),0)
    h-=(.018+.028*g)*(1-ss(0,.055,d))
    return lay(H,np.maximum(h,.05),M,.022,.07)
def cupflower(H,labs,berry,ctr,sc,at,lift,rise,grow,rbk,seed):
    A=[warp(i,sc,*ctr,*at) for i in labs];D=np.stack([E_(~m)/PX for m,_ in A]);o=D.argmin(0);s=np.sort(D,0)
    r=np.hypot(X-at[0],Y-at[1]);R=max((r*m).max() for m,_ in A);T=np.zeros(X.shape);U=np.zeros(X.shape,bool)
    for q,(m,_) in enumerate(A):
        ext=(o==q)&(D[q]<grow+.34*sc*ss(.66*R,.35*R,r))&(s[1]-s[0]>.022);M=soft(ext|m,.03)&~U
        l,k=ND.label(M)
        if k>1:M=l==1+np.argmax(ND.sum(M,l,range(1,k+1)))
        d=E_(M)/PX;rho=np.maximum(r-.30*R,0);rad=np.clip(rho/(.66*R),0,1);f=rad**1.9*(.70+.30*np.exp(-d/.20))+.10*np.exp(-d/.10)     # low under the balls, climbing all the way to the outside edge
        h=lift+rise*f-.030*ss(.075,.15,d)*rad      # a small step down inside the lip
        yc,xc=np.where(M);a0=np.arctan2(Y[yc,xc].mean()-at[1],X[yc,xc].mean()-at[0]);an=(np.arctan2(Y-at[1],X-at[0])-a0+np.pi)%(2*np.pi)-np.pi
        sa=.245;q2=np.abs((an/sa)%1-.5);q2=(.5-q2)*sa*r      # carved creases fanning out from under the balls
        h=h-.058*np.exp(-(q2/.052)**2)*ss(.08,.18,d)*(1-.20*ss(.62*R,.92*R,r));h=np.where(M,G(np.where(M,h,0),PX*.02)/np.maximum(G(M.astype(float),PX*.02),.3),0)
        h-=(.05*(1-ss(0,.065,d)));T=np.where(M,np.maximum(h,.05),T);U|=M
    cl=G(U.astype(float),PX*.11)>.42;H=np.where(cl&~U&(r<.75*R),np.minimum(H,.10),H)
    UM[U|(r<.42*R)]=True
    H=lay(H,T,U,.05,.11)
    g=np.random.default_rng(seed);rb=.35*R*rbk
    B0=[(0,0)]+[(.47*rb*np.cos(q),.47*rb*np.sin(q)) for q in np.arange(5)*2*np.pi/5+.3]+[(.86*rb*np.cos(q),.86*rb*np.sin(q)) for q in np.arange(10)*np.pi/5+.1]
    B0=[(p+g.uniform(-.05,.05)*rb,q+g.uniform(-.05,.05)*rb) for p,q in B0]
    B=np.stack([np.hypot(X-at[0]-a,Y-at[1]-b) for a,b in B0]);B.sort(0);gap=(B[1]-B[0])/2
    m=soft(B[0]<.285*rb,.02)|(r<.72*rb);e=E_(m)/PX;z=(rb/.55)**.5
    bump=np.sqrt(np.clip(1-(B[0]/(.31*rb))**2,0,1))*.65+.35*np.clip(gap/(.2*rb),0,1)**.5
    dome=lift+.085+.085*np.sqrt(np.clip(1-(r/(rb*1.04))**2,0,1))
    o=E_(~m)/PX;H=np.where(o<.3,np.maximum(H-.055*np.exp(-(o/.085)**2),.05),H)      # moat round the balls
    return lay(H,dome-.045*z+.060*z*bump*np.minimum(1,ss(0,.07,e)+.2),m,.025,.07)
def cup():
    global LEAFMASK,PETMASK
    H=np.full(X.shape,.08);k=.945;a=lambda c:(c[0]*k,c[1]*k)
    H0=H.copy()
    for nm,b,t in LEAVES: H=cupleaf(H,nm,b,t)
    LEAFMASK=np.abs(H-H0)>1e-9;H1=H.copy()
    H=cupflower(H,UP,b1,C1,k*1.04,a(C1),.082,.150,.085,.86,4)
    H=cupflower(H,LO,b2,C2,k*1.06,a(C2),.100,.165,.085,.94,12)
    PETMASK=ND.binary_closing(UM,iterations=6);LEAFMASK&=~PETMASK
    return border(H,.13)
LEAVES=[('a',(-.55,1.5),(-.95,2.78)),('b',(-1.35,.75),(-2.76,.62)),
 ('b',(.25,1.15),(.62,2.76)),('a',(1.25,.35),(2.76,.50)),
 ('a',(-1.05,-.25),(-2.76,-.62)),('b',(-.25,-1.15),(-.62,-2.76)),
 ('b',(1.5,-.75),(2.76,-1.05)),('a',(.75,-1.5),(1.0,-2.76)),
 ('UL',(-.95,1.05),(-2.74,2.74)),('UR',(.80,.80),(2.74,2.74)),('LL',(-.72,-.72),(-2.74,-2.74)),('LR',(1.25,-1.15),(2.74,-2.74))]
if __name__=='__main__':
    H=cup();np.savez('../tudor/masks4.npz',l=LEAFMASK,p=PETMASK,g=GM,t=TM);np.save('../tudor/cup4.npy',H);save(render(H),'../tudor/cup4.png');m=np.maximum(abs(X),abs(Y))<2.6
    print('max',H.max().round(3),'open %.1f%%'%(100*((H<.092)&m).sum()/m.sum()))
    save(tilt(H,render(H,light=(-.8,.35,.5)),420,380,1320,1180),'../tudor/tilt5.png')
