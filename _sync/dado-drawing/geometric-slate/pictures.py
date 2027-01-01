# Geometric dados from Peter's own slate blue and rust brown tile (photo squared up). Run from the repo root.
import cv2,numpy as np,sys
hx=lambda h:np.array([int(h[i:i+2],16) for i in(5,3,1)],np.float32)
G=lambda a,s:cv2.GaussianBlur(a.astype(np.float32),(0,0),s)
rng=np.random.default_rng(11);S=2;PX=32.32
P=cv2.imread('img/handmade-geometric-relief-tile-blue-green-rust.jpg')
c=np.float32([[166,190],[1216,160],[1244,1206],[186,1240]])
ART=cv2.warpPerspective(P,cv2.getPerspectiveTransform(c,np.float32([[0,0],[1000,0],[1000,1000],[0,1000]])),(1000,1000),flags=cv2.INTER_CUBIC).astype(np.float32)
L=ART.mean(2)
low=(G(L,170)+G(L,170)[:,::-1]+G(L,170)[::-1]+G(L,170)[::-1,::-1])/4; ART*=np.clip(low/G(L,170),.6,1.9)[...,None]   # even out the light from the photo
ART=np.clip(ART*.97,0,235)
def clean(A):
    # The white patches in the corner pockets are cement that got on the tile (Peter, Dec 31), not glaze. Tint them to the glaze around them, keeping the relief.
    A=np.clip(A,0,255).astype(np.float32);b,g,r=A[...,0],A[...,1],A[...,2];V=A.max(2)
    y,x=np.mgrid[0:1000,0:1000];X=np.minimum(x,999-x);Y=np.minimum(y,999-y)
    zone=G(((X<445)&(Y<445)&((X<172)|(Y<188))).astype(np.float32),5)
    w=np.clip((V-118)/45,0,1)*np.clip((95-(r-b))/45,0,1)*zone
    ys=(V>118)&(r-b>45); K=ys.astype(np.float32)[...,None]; near=G(A*K,16)/(G(K[...,0],16)[...,None]+.02)   # glaze color close by
    near=near*.75+hx('#85592c')*.25
    low=G(V,9); line=np.clip((V-low)/45,0,1)[...,None]                # narrow bright lines stay a little lighter
    t=near*(.80+.0*line)*(1-line)+hx('#b79a68')*line
    t*=np.clip(V/190,.75,1.05)[...,None]
    w=G(w,1.2)[...,None]; return A*(1-w)+t*w
RAW=ART;ART=clean(ART)
VAR=[ART,ART[:,::-1],ART[::-1,::-1],ART[::-1]]
SLATE,RUST,BROWN,OAT,GROUT='#6e7a74','#8a5626','#553216','#dccfb4','#a69c88'
def noise(w,h,s): n=G(rng.normal(0,1,(h//s+3,w//s+3)),1.8);return cv2.resize(n/n.std(),(w,h),interpolation=cv2.INTER_CUBIC)
def plain(w,h,col,brk=None,v=.03):
    y,x=np.mgrid[0:h,0:w].astype(np.float32);d=np.minimum(np.minimum(x,w-1-x),np.minimum(y,h-1-y))
    c=np.ones((h,w,3),np.float32)*hx(col)*(1+rng.normal(0,v))*(1+.02*noise(w,h,16))[...,None]
    if brk:   # the same glaze breaks to rust along the edges, as on the real tile
        m=np.clip(1-(d/S+2.2*noise(w,h,22)+1.3*noise(w,h,7))/11,0,1)**2*.62; c=c*(1-m[...,None])+hx(brk)*m[...,None]
    c*=(.84+.16*np.clip(d/(3*S),0,1))[...,None]
    hl=np.clip(1-np.abs(y-4*S)/(3*S),0,1)*.10;return c*(1-hl[...,None])+255*hl[...,None]
def art(w,i): return cv2.resize(VAR[i%2],(w,w),interpolation=cv2.INTER_AREA)*(1+rng.normal(0,.02))
def wall(rows,size=1600,grout=GROUT):
    W=size*S;I=np.ones((W,W,3),np.float32)*hx('#efe9dc');k=200*S;g=6*S;px=PX*S;sk=50*S;tw=k-g
    I[W-sk:]=hx('#7a5333');I[W-sk:W-sk+3*S]*=.75
    H=[tw if c=='art' else int(round(i*px)) for i,c,*_ in rows];y=W-sk-sum(H)-g*len(rows);I[y:W-sk]=hx(grout);j=0
    for (inch,col,off,*b),h in zip(rows,H):
        for i in range(-1,W//k+2):
            x=i*k+g//2-off*k//2;a,e=max(0,x),min(W,x+tw)
            if e>a: j+=1;T=art(tw,int(rng.integers(4))) if col=='art' else plain(tw,h,col,b[0] if b else None);I[y:y+h,a:e]=T[:,a-x:e-x]
        y+=h+g
    return cv2.resize(np.clip(I,0,255),(size,size),interpolation=cv2.INTER_AREA).round().astype(np.uint8)
F=lambda c,b=None:[(3,c,r%2,b) for r in range(6)]
OPT={'1':[(2,SLATE,0,RUST),(6,'art',0),(1,SLATE,0,RUST)]+F(SLATE,RUST)+[(6,SLATE,0,RUST)],
     '2':[(2,BROWN,0),(6,'art',0),(1,BROWN,0)]+F(SLATE)+[(6,BROWN,0)],
     '3':[(2,SLATE,0,RUST),(6,'art',0),(1,SLATE,0,RUST)]+F(OAT)+[(6,SLATE,0,RUST)]}
WARM='#67401f'   # brown like the strip at the bottom of the picture (Peter, Dec 31)
OPT['3A']=[(2,SLATE,0,RUST),(6,'art',0),(1,WARM,0)]+F(OAT)+[(6,SLATE,0,RUST)]
OPT['3B']=[(2,SLATE,0,RUST),(6,'art',0),(1,WARM,0)]+F(OAT)+[(6,SLATE,0,RUST),(1,WARM,0)]
def sheet(n,inch,col,brk=None):   # field tile card picture
    k=800;g=22;tw=k-g;px=tw/6;h=int(round(inch*px));I=np.ones((1584,1584,3),np.float32)*hx(GROUT);y=10;r=0
    while y<1584:
        for i in range(-1,3):
            x=i*k+g//2-(r%2)*(inch<6)*k//2;a,e=max(0,x),min(1584,x+tw)
            if e>a:
                u=int(6*PX*S);T=cv2.resize(plain(u,int(inch*PX*S),col,brk),(tw,h),interpolation=cv2.INTER_CUBIC);f=min(h,1584-y);I[y:y+f,a:e]=T[:f,a-x:e-x]
        y+=h+g;r+=1
    cv2.imwrite(f'img/{n}.jpg',cv2.resize(np.clip(I,0,255),(792,792),interpolation=cv2.INTER_AREA).round().astype(np.uint8),[1,90])
if __name__=='__main__':   # Peter chose 1 and 3B on Dec 31, 2026
    for n,k in (('geometric','1'),('geometric-oatmeal','3B')):
        w=wall(OPT[k]);cv2.imwrite(f'img/dado-{n}.jpg',w,[1,90]);cv2.imwrite(f'img/small-dado-{n}.jpg',cv2.resize(w[200:],(720,630),interpolation=cv2.INTER_AREA),[1,86])
    sheet('field-slate-3x6',3,SLATE,RUST);sheet('field-oatmeal-3x6',3,OAT);sheet('field-brown-1x6',1,WARM)
