from rose import *
import rose
from PIL import ImageDraw,ImageFont
def tri(H):
    """the four corner triangles: raised outline, hollow middle, arc on the long side"""
    m=np.maximum(np.abs(X),np.abs(Y));r=np.hypot(X,Y)
    d=np.minimum(2.55-m,r-3.0)
    line=.02+.15*ss(0,.05,d)*(1-ss(.085,.135,d))
    return np.where(d>0,np.maximum(line,.02),H)
def lf(th,r0,turn,L,W,base,tilt,bend=.35,teeth=6,peak=.39,blunt=.62):
    """one swirl leaf by itself; tilt lifts its leading side so it laps over the next one"""
    t=np.radians(th);Z=np.full(X.shape,-9.)
    return leaf(Z,r0*np.cos(t),r0*np.sin(t),th+turn,L,W,base,bend,.02,tilt,teeth,peak,blunt)
def ring(H,n,off,**k):
    Q=[lf(off+360/n*i,**k) for i in range(n)]
    # pinwheel: leaf i lies over leaf i+1 all the way round
    T=np.full(X.shape,-9.);own=np.full(X.shape,-1)
    for i,q in enumerate(Q):
        nxt=Q[(i+1)%n]; prev=Q[(i-1)%n]
        vis=(q>-1)&~(prev>-1)
        T=np.where(vis,q,T)
    allin=np.max(np.stack(Q),0); T=np.where((T<-1)&(allin>-1),allin,T)
    if rose.VALLEY:          # valley around the ring, as on the real rose, for the glaze to pool in
        from scipy.ndimage import distance_transform_edt as E_
        o=E_(~(T>-1))/PX;lo=H>.095
        H=np.where(lo,np.maximum(H-.034*np.exp(-(o/.13)**2),.085),H)
    return np.where(T>-1,np.maximum(T,.012),H)
def button(H,rb,b):
    r=np.hypot(X,Y);a=np.arctan2(Y,X);R=rb*(1+.035*np.cos(9*a))
    return over(H,b+.075*np.sqrt(np.clip(1-(r/R)**2,0,1))-.008*(.5+.5*np.cos(18*a))*ss(.35,.8,r/R),r<R)
def three(turn,bend):
    H=np.full(X.shape,.02);H=tri(H)
    c=np.cos(np.radians(turn))
    def R(H,n,off,r0,tip,W,base,tilt,teeth):
        L=-r0*c+np.sqrt((r0*c)**2+tip**2-r0**2)       # leaf length that lands the tip on the ring
        return ring(H,n,off,r0=r0,turn=turn,L=L,W=W,base=base,tilt=tilt,teeth=teeth,bend=bend)
    H=R(H,8,0,.85,2.56,.90,.075,.022,6)
    H=R(H,8,22.5,.52,1.80,.58,.165,.022,5)
    H=R(H,8,0,.25,1.14,.37,.255,.014,3)
    return frame(button(H,.42,.32),b=.36)
def straight():
    """tips square to the tile; heights kept close to the real rose (background 0.11 below the frame, button 0.08 above)"""
    H=np.full(X.shape,.08);H=np.maximum(tri(H),.08)
    q=dict(turn=0,bend=0,blunt=.80)
    if rose.BACK: H=ring(H,8,22.5,r0=.90,L=rose.BACK-.90,W=.86,base=.100,tilt=0,teeth=6,peak=.60,**q)   # Suzie's leaves, tucked behind
    H=ring(H,8,0,r0=.60,L=1.96,W=(.82 if rose.BACK else .96),base=.122,tilt=.012,teeth=6,peak=.565,**q)
    H=ring(H,8,22.5,r0=.38,L=1.44,W=.68,base=.139,tilt=.010,teeth=5,peak=.53,**q)
    H=ring(H,8,0,r0=.20,L=.97,W=.42,base=.152,tilt=.008,teeth=3,peak=.52,**q)
    # the real frame, corner triangles and button, straight from Peter's file
    Z=real();m=np.maximum(np.abs(X),np.abs(Y));r=np.hypot(X,Y)
    H=np.where(m>2.56,np.where(m>2.62,Z,np.maximum(np.minimum(Z,.19),H)),H)
    H=np.where((r>2.715)&(np.minimum(np.abs(X),np.abs(Y))>.80),Z,H)
    H=np.where(r<.56,np.maximum(Z,.19),H)
    return H
def real():
    z=np.load('/home/claude/cr6/CR3_v6_relief/inputs_and_results.npz')['balloon_h400'].astype(float)
    z=np.asarray(Image.fromarray(z.astype('float32')).resize((N,N),Image.LANCZOS)).astype(float)
    return z*.914+.19
if __name__=='__main__':
    T={'R':save(render(real()),'real.png')}
    rose.RIB='para';rose.LOOSE=.145
    T['L']=save(render(straight()),'loose.png')
    F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',58)
    s=1380;g=24;m=40;top=120
    W=Image.new('RGB',(2*s+3*g+2*m,top+s+800),(250,248,243));d=ImageDraw.Draw(W)
    d.rectangle((m,top,m+2*s+3*g,top+s+2*g),fill=(214,206,192))
    for i,(k,t) in enumerate([('R','Circle Rose (your real file)'),('L','Leaf tile B, looser edges')]):
        W.paste(T[k],(m+g+i*(s+g),top+g));d.text((m+g+i*(s+g),28),t,font=F,fill=(50,45,40))
    y=top+s+2*g+50;q=(2*s+3*g-6*12)//5
    d.rectangle((m,y,m+2*s+3*g,y+q+24),fill=(214,206,192))
    for i,k in enumerate(['R','L','R','L','R']): W.paste(T[k].resize((q,q),Image.LANCZOS),(m+12+i*(q+12),y+12))
    W=W.crop((0,0,W.width,y+q+24+40));W.save('circle-rose-leaf-loose-edges.jpg',quality=90);W.resize((W.width//2,W.height//2)).save('z.png')
