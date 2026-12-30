import tudor
from tudor import *
for i in ids: print(i,int(S[i][0].sum()),round(S[i][2],2),round(S[i][3],2),end=' | ')
print()
def warp(i,sc,ax,ay,ox,oy):
    """shape i, scaled about its drawing point (ax,ay), which lands on (ox,oy)"""
    m,w,_,_=S[i];px=((X-ox)/sc+ax+3)/6*n-.5;py=(3-((Y-oy)/sc+ay))/6*n-.5
    f=lambda a:ND.map_coordinates(a.astype(float),[py,px],order=1,cval=0)>.5
    return f(m),f(w)
def crown(M,W,base,rise,foot=.02):
    """whittled: a straight carved slope from the outline up to the white area, a soft ridge line, then a crown that keeps swelling to the middle"""
    d=E_(M)/PX;W=W&(d>.05)
    W=soft(W,.03)&M if W.any() else W
    if W.sum()<200: # a plain stem: ridge all the way down its middle
        loc=ND.maximum_filter(d,int(.34*PX));W=M&(d>.80*np.maximum(loc,.03))
    else:            # a stem joined to a leaf: carry the ridge along it
        far=E_(~W)/PX>.30;loc=ND.maximum_filter(d,int(.34*PX));q=M&far&(d>.80*np.maximum(loc,.03))&(loc<.23)
        if q.sum()>600: W=W|q
    a=E_(~W)/PX;t=d/(d+a+1e-6)                        # 0 on the outline, 1 on the edge of the white
    w=E_(W)/PX;c=np.clip(w/max(w.max(),1e-3),0,1)
    h=foot+rise*(.62*t**.85+.38*np.sqrt(np.clip(1-(1-c)**2,0,1)))
    h=np.where(M,h,0);k=G(M.astype(float),PX*.022)
    h=np.where(M,G(h,PX*.022)/np.maximum(k,.3),0)      # knife edges eased a little
    return base+h
def flower(H,labs,berry,ctr,sc,at,lift,rise,grow,rbk=1.,seed=1):
    A=[warp(i,sc,*ctr,*at) for i in labs];D=np.stack([E_(~m)/PX for m,_ in A])
    bm,_=warp(berry,sc,*ctr,*at);yy,xx=np.where(bm);
    o=D.argmin(0);s=np.sort(D,0);T=np.zeros(X.shape);U=np.zeros(X.shape,bool)
    r=np.hypot(X-at[0],Y-at[1]);R=max((r*m).max() for m,_ in A)
    for q,(m,w) in enumerate(A):
        # let each petal grow until it almost meets its neighbours, and run in under the berries
        ext=(o==q)&(D[q]<grow+.30*sc*ss(.62*R,.35*R,r))&(s[1]-s[0]>.022)
        M=soft(ext|m,.03);M&=~U;l,_n=ND.label(M);
        if _n>1: M=l==1+np.argmax(ND.sum(M,l,range(1,_n+1)))
        T=np.where(M,crown(M,w,lift,rise),T);U|=M
    cl=G(U.astype(float),PX*.11)>.42;H=np.where(cl&~U&(r<.75*R),np.minimum(H,.10),H)      # clean floor in the notches between petals
    H=lay(H,T,U,.045,.10)
    g=np.random.default_rng(seed);rb=.36*R*rbk
    P=[(0,0)]+[(.47*rb*np.cos(q),.47*rb*np.sin(q)) for q in np.arange(5)*2*np.pi/5+.3]+[(.86*rb*np.cos(q),.86*rb*np.sin(q)) for q in np.arange(10)*np.pi/5+.1]
    P=[(p+g.uniform(-.05,.05)*rb,q+g.uniform(-.05,.05)*rb) for p,q in P]
    B=np.stack([np.hypot(X-at[0]-a,Y-at[1]-b) for a,b in P]);B.sort(0);gap=(B[1]-B[0])/2
    m=soft(B[0]<.285*rb,.02)|(r<.72*rb);e=E_(m)/PX;z=(rb/.55)**.5
    bump=np.sqrt(np.clip(1-(B[0]/(.31*rb))**2,0,1))*.65+.35*np.clip(gap/(.2*rb),0,1)**.5
    dome=lift+.085+.085*np.sqrt(np.clip(1-(r/(rb*1.04))**2,0,1))
    return lay(H,dome-.045*z+.060*z*bump*np.minimum(1,ss(0,.07,e)+.2),m,.05,.09)
def leafy(H,i,sc,ax,ay,ox,oy,base,rise,grow):
    m,w=warp(i,sc,ax,ay,ox,oy);M=soft(E_(~m)/PX<grow,.035)
    return lay(H,crown(M,w,base,rise),M,.02,.07)
P=lambda x,y:(x/943*6-3,3-y/943*6)
def near(px,py):
    return min(ids,key=lambda i:np.hypot(S[i][2]-P(px,py)[0],S[i][3]-P(px,py)[1]))
UP=[near(*p) for p in((402,200),(558,255),(262,318),(292,510))];LO=[near(*p) for p in((580,388),(750,498),(710,690),(485,690),(430,498))]
b1=near(402,360);b2=near(588,552);C2=P(588,552);C1=P(402,358)
print(UP,LO,b1,b2)
FL=set(UP+LO+[b1,b2])
def two():
    H=np.full(X.shape,.08);k=.945
    for i in ids:
        if i not in FL: H=leafy(H,i,k,0,0,0,0,.08,.105,.04)
    a=lambda c:(c[0]*k,c[1]*k)
    H=flower(H,UP,b1,C1,k*1.04,a(C1),.085,.105,.085,.86,4)
    H=flower(H,LO,b2,C2,k*1.06,a(C2),.105,.125,.085,.94,9)
    return border(H,.13)
def one():
    H=np.full(X.shape,.08)
    for i in ids:
        cx,cy=S[i][2:]
        if abs(cx)>2 and abs(cy)>2:
            sx,sy=np.sign(cx),np.sign(cy);H=leafy(H,i,1.08,3*sx,3*sy,2.63*sx,2.63*sy,.08,.105,.05)
    H=flower(H,LO,b2,C2,1.47,(-.02,-.05),.095,.14,.12,.94,2)
    return border(H,.33)
def tilt(H,c,x0,y0,x1,y1,f=1.3,ang=48):
    """look across the surface at an angle"""
    A=c[y0:y1,x0:x1];h=H[y0:y1,x0:x1]*PX*f;q=np.radians(ang);hh,ww=h.shape
    yy=np.arange(hh)[:,None]*np.sin(q)-h*np.cos(q)+.35*PX;out=np.full((int(hh*np.sin(q)+.35*PX),ww,3),.95)
    for j in range(hh-1):
        a0=yy[j].astype(int);a1=np.maximum(yy[j+1].astype(int),a0)
        for z in range(0,(a1-a0).max()+2):
            k=z<=(a1-a0)+1;t=np.clip(a0+z,0,out.shape[0]-1);out[t[k],np.arange(ww)[k]]=A[j][k]
    return out
if __name__=='__main__':
    m=np.maximum(abs(X),abs(Y))<2.6
    for nm,f in(('two',two),('one',one)):
        H=f();np.save('../tudor/%s_c.npy'%nm,H);c=render(H);save(c,'../tudor/%s_c.png'%nm);print(nm,'max',H.max().round(3),'open %.1f%%'%(100*((H<.092)&m).sum()/m.sum()))
        if nm=='two': save(tilt(H,render(H,light=(-.8,.35,.5)),330,430,1230,1150),'../tudor/tilt.png')
    a=Image.new('RGB',(2780,1380));a.paste(Image.open('../tudor/two_c.png'),(0,0));a.paste(Image.open('../tudor/one_c.png'),(1400,0));a.resize((1668,828)).save('../tudor/z.png')
