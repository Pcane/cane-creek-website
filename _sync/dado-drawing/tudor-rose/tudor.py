from rose import *
import swirl
from scipy import ndimage as ND
from PIL import ImageDraw,ImageFont
E_=EDT
def soft(m,r): return G(m.astype(float),PX*r)>.5
def lay(H,h,m,valley=.03,vw=.10):
    """set a shape on top, with a soft valley pressed round it so overlaps read"""
    o=E_(~m)/PX;H=np.where(H>.10,np.maximum(H-valley*np.exp(-(o/vw)**2),.09),H)
    return np.where(m,h,H)
def tudor(H,cx,cy,R,lift,sep=True,rot=90,seed=1):
    s=R/2.1;g=np.random.default_rng(seed)
    r=np.hypot(X-cx,Y-cy);A=np.arctan2(Y-cy,X-cx)
    if sep:                                   # the little points between the petals
        for k in range(5):
            t=np.radians(rot+36+72*k);u=(X-cx)*np.cos(t)+(Y-cy)*np.sin(t);v=-(X-cx)*np.sin(t)+(Y-cy)*np.cos(t)
            w=.34*s*np.clip((1.17*R-u)/(.30*R),0,1)**.75
            m=soft((np.abs(v)<w)&(u>.6*R)&(u<1.17*R),.035);d=E_(m)/PX
            h=lift+.075-.04*(1-ss(0,.05,d))-.035*ss(.07*s,.16*s,d)
            H=lay(H,h,m,.02)
    M=np.zeros(X.shape,bool);T=np.zeros(X.shape)
    for k in range(5):
        a=(A-np.radians(rot+72*k)+np.pi)%(2*np.pi)-np.pi;t=a/np.radians(36);j=g.uniform(-1,1,3)
        edge=R*(1-.10*np.abs(t)**4+.012*np.sin(3*t+j[0]*2)-.022*np.exp(-((t-.15*j[1])/.22)**2))
        m=(r<edge)&(np.abs(t)<1)&((np.radians(36)-np.abs(a))*r>.012);m=soft(m,.075*s)
        d=E_(m)/PX
        side=(np.radians(36)-np.abs(a))*r;out=edge-r
        q=ss(.0,.30*s,side-.4*out)                       # 1 along the outer edge, 0 along the sides
        rw=(.085+.115*q)*s                                # rim half-width: fat outside, thin beside the neighbours
        rim=np.where(d<rw,np.sqrt(np.clip(1-((d-rw)/rw)**2,0,1)),1-ss(rw,rw*2.1,d))
        floor=lift+.034-.040*np.sin(np.pi*np.clip((r/R-.30)/.62,0,1))*np.cos(np.clip(t,-1,1)*np.pi/2)**.7
        q=G(q,PX*.05*s);rim=G(np.where(m,rim,0),PX*.028*s)
        h=floor+rim*(.066+.046*q)
        h-=.05*(1-ss(0,.04,d))
        T=np.where(m,h,T);M|=m
    H=lay(H,T,M,.045,.12)
    # berry centre: a dome of tight bumps
    rb=.385*R;dome=lift+.075+.095*np.sqrt(np.clip(1-(r/(rb*1.04))**2,0,1))
    P=[(0.0,0.0)]+[(.47*rb*np.cos(q),.47*rb*np.sin(q)) for q in np.arange(5)*2*np.pi/5+.3]+[(.86*rb*np.cos(q),.86*rb*np.sin(q)) for q in np.arange(10)*2*np.pi/10+.1]
    P=[(px+g.uniform(-.045,.045)*rb,py+g.uniform(-.045,.045)*rb) for px,py in P]
    D=np.stack([np.hypot(X-cx-a,Y-cy-b) for a,b in P]);D.sort(0);gap=(D[1]-D[0])/2
    m=soft(D[0]<.285*rb,.02)|(r<.72*rb)
    bump=np.sqrt(np.clip(1-(D[0]/(.31*rb))**2,0,1))*.65+.35*np.clip(gap/(.2*rb),0,1)**.5
    edge=E_(m)/PX
    h=dome-.050*s**.5+.062*s**.5*bump*np.minimum(1,ss(0,.07,edge)+.2)
    return lay(H,h,m,.035,.08)
# ---- Peter's drawing: outlines, and the white middles as the hollows
im=np.asarray(Image.open('/tmp/one.png')).astype(int);n=im.shape[0]
fg=abs(im-[48,88,80]).sum(2)>=70;lab,_=ND.label(fg);sz=ND.sum(fg,lab,range(1,lab.max()+1))
ids=[i+1 for i in range(len(sz)) if sz[i]>400]
wh=(im.min(2)>228)
S={}
for i in ids:
    m=lab==i;d=E_(m);w=ND.binary_opening(wh&m&(d>5),iterations=2)
    yy,xx=np.where(m);S[i]=(m,w,xx.mean()/n*6-3,3-yy.mean()/n*6)
def put(H,i,sc,ox=0,oy=0,base=.0,grow=.03,rim=.085,hol=.062,about=None):
    """his shape, scaled about a point, moved, fattened a touch, tips blunted"""
    m,w,cx,cy=S[i];ax,ay=about or (0,0)
    px=((X-ox-ax)/sc+ax+3)/6*n-.5;py=(3-((Y-oy-ay)/sc+ay))/6*n-.5
    f=lambda a:ND.map_coordinates(a.astype(float),[py,px],order=1,cval=0)>.5
    M=f(m);W=f(w);M=soft(E_(~M)/PX<grow,.035);d=E_(M)/PX
    W=G((W&(d>.07)).astype(float),PX*.035)
    h=base+rim-.055*(1-ss(0,.05,d))+.014*ss(.0,.09,d)-hol*ss(.15,.85,W)
    return lay(H,h,M,.02,.08)
def border(H,b,h=.19):
    e=3-np.maximum(np.abs(X),np.abs(Y));t=np.clip(e/b,0,1)
    f=h-.045*(1-ss(0,.06,e))-(h-.08)*ss(b-.05,b+.02,e)
    return np.where(e<b+.02,np.maximum(f,np.where(e<b-.05,0,H)),H)
def pt(px,py,k): return ((px/943*6-3)*k,(3-py/943*6)*k)
def two():
    H=np.full(X.shape,.08);k=.945
    c1=pt(402,362,k);c2=pt(586,553,k)
    fl={i for i in ids if np.hypot(S[i][2]*k-c1[0],S[i][3]*k-c1[1])<1.35 or np.hypot(S[i][2]*k-c2[0],S[i][3]*k-c2[1])<1.35}
    print('kept',[i for i in ids if i not in fl])
    for i in ids:
        if i not in fl: H=put(H,i,k,base=.085,grow=.045)
    H=tudor(H,*c1,1.50,.085,seed=4);H=tudor(H,*c2,1.50,.125,seed=9)
    return border(H,.13)
def one():
    H=np.full(X.shape,.08)
    for i in ids:
        cx,cy=S[i][2:]
        if abs(cx)>2 and abs(cy)>2:
            sx,sy=np.sign(cx),np.sign(cy);H=put(H,i,1.0,-.36*sx,-.36*sy,base=.085,grow=.05,about=(3*sx,3*sy))
    H=tudor(H,0,-.04,2.21,.10,seed=2)
    return border(H,.33)
if __name__=='__main__':
    m=np.maximum(abs(X),abs(Y))<2.6
    for nm,f in(('two',two),('one',one)):
        H=f();np.save('../tudor/%s.npy'%nm,H);save(render(H),'../tudor/%s.png'%nm);print(nm,'max',H.max().round(3),'open %.1f%%'%(100*((H<.092)&m).sum()/m.sum()))
    a=Image.new('RGB',(2780,1380));a.paste(Image.open('../tudor/two.png'),(0,0));a.paste(Image.open('../tudor/one.png'),(1400,0));a.resize((1390,690)).save('../tudor/z.png')
