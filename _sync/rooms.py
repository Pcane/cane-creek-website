"""Wide dado pictures and kitchen pictures for the tile pages. Run from the repo root: python3 _sync/rooms.py
Wide dados are made from img/dado-*.jpg (two more tiles added at the right). Kitchens use the same tiles in one fixed kitchen."""
import cv2, numpy as np, sys
sys.path.insert(0,'_sync'); import dado_parts as DP
hx=lambda h:np.array([int(h[i:i+2],16) for i in(5,3,1)],np.float32)
G=lambda a,s:cv2.GaussianBlur(a.astype(np.float32),(0,0),s)
rng=np.random.default_rng(7)
s=open('_sync/dado-drawing/kitchen.py').read(); exec(s[s.index('S=2;PX='):s.index("g=6.1875")])
sys.path.insert(0,'_sync/dado-drawing/geometric-slate'); import pictures as GS
flat=tileimg
def tileimg(w,h,col,v=.03):  # the Geometric slate glaze breaks to rust at the edges
    if col!=GS.SLATE: return flat(w,h,col,v)
    return cv2.resize(GS.plain(int(w*GS.PX*2),int(h*GS.PX*2),col,GS.RUST),(int(round(w*P)),int(round(h*P))),interpolation=cv2.INTER_AREA)
g=6.1875
PIC={'green':'poppy-green','cream':'poppy-cream','panel':'poppy-panel','dogwood':'dogwood-frames'}
def dado(k): return cv2.imread(f"img/dado-{PIC.get(k,k)}.jpg").astype(np.float32)
def rows(k):  # top of each row of tile, in picture pixels
    L=[(t,int(z[0]),n) for t,z,n in DP.D[k][2] if not isinstance(n,tuple)]; return L
def top(k):
    return dado(k).shape[0]-50-DP.height(DP.D[k][2])*32.32-6
def wide(k):
    A=dado(k); n=40
    if k=='leaf-flower': B=np.hstack([A,A[:,:400]])
    else:
        w=np.linspace(0,1,n)[None,:,None]; X=A.copy(); X[:,-n:]=A[:,-n:]*(1-w)+A[:,400-n:400]*w; B=np.hstack([X,A[:,400:800]])
    y=max(0,int(top(k))-150); cv2.imwrite(f"img/wide-dado-{PIC.get(k,k)}.jpg",np.clip(B[y:],0,255).round().astype(np.uint8),[1,86]); return B[y:].shape
def tiles(k,down,n=2):  # n art tiles from the row that starts 'down' inches (with joints) below the top of the dado
    A=dado(k); y=int(round(top(k)+down*32.32)); return [art(A[y+3:y+195,200*i+4:200*i+197]) for i in range(n)]
CREAM,PUTTY,TAN,SAGE='#e3d8bf','#c9bfa9','#c2b59b','#6c8a70'
GR,BR,GO,CO,OL='#0b5a30','#4a2814','#b07f09','#c29a35','#a3a669'
# name: (art rows top to bottom, liner, field color, grout, field rows under the band)
K={'thistle':([tiles('thistle',2.1875)],BR,CREAM,'#a89c84',2),
 'circle-rose':([tiles('circle-rose',2.1875)],CO,CREAM,'#a89c84',2),
 'poppy':([tiles('green',2.1875)],GR,CREAM,'#a89c84',2),
 'dogwood':([tiles('dogwood',2.1875)],'#178a48',PUTTY,'#d8d0c0',2),
 'compass-flower':([tiles('compass-flower',3.375)],GO,TAN,'#a89c84',2),
 'jonquil':([tiles('jonquil',2.1875)],('#697430','#126595'),CREAM,'#a89c84',2),
 'three-flowers':([tiles('three-flowers',2.1875),tiles('three-flowers',2.1875+g)],OL,SAGE,'#cfd0c2',0),
 'geometric':([tiles('geometric',2.1875)],GS.WARM,GS.SLATE,GS.GROUT,2),
 'vienna-leaf':([tiles('vienna-leaf',2.1875),tiles('vienna-leaf',2.1875+g)],GR,'#bdbaaf','#8f8a7c',0)}
def draw(k):
    R,liner,fc,gr,under=K[k]; lt,lb=liner if isinstance(liner,tuple) else (liner,liner); hb=len(R)*g+2*1.1875
    def fn(I,ct,t,h):
        y=ct-under*3.1875-hb; pk=lambda r,c:fc
        field(I,0,h,120,y,pk,gr,y+.19)
        if under: field(I,0,ct-under*3.1875,120,ct,pk,gr,ct)
        box(I,0,y-.19,120,hb+.19,gr)
        for i in range(-10,10):
            x=60+i*g+.09
            def cl(y,tt):
                X=int(round(x*P));a,b=max(0,X),min(W,X+tt.shape[1]);Y=int(round(y*P))
                if b>a:I[Y:Y+tt.shape[0],a:b]=tt[:,a-X:b-X]
            cl(y,tileimg(6,1,lt)); yy=y+1.1875
            for r in R: cl(yy,r[i%len(r)]*(1+rng.normal(0,.02))); yy+=g
            cl(yy,tileimg(6,1,lb))
    return kitchen(f'img/kitchen-{k}.jpg',fn,'#e9e2d2')
def panel(k,rows,frame,fc,gr,out):  # a framed panel between stove and hood; rows = list of rows of art tiles
    J=.1875;nx,ny=len(rows[0]),len(rows)
    def fn(I,ct,t,h):
        field(I,0,h,120,ct,lambda r,c:fc,gr,ct); w,hh=nx*g+2.375,ny*g+2.375; x0=60-w/2+J/2; y0=(18.7+ct-1)/2-hh/2; box(I,x0-J,y0-J,w+J,hh+J,gr)
        def put(tt,x,y): X,Y=int(round(x*P)),int(round(y*P)); I[Y:Y+tt.shape[0],X:X+tt.shape[1]]=tt
        r=y0+hh-1-J; c=x0+w-1-J
        for cx in (x0,c):
            for cy in (y0,r): put(tileimg(1,1,frame),cx,cy)
        for i in range(nx):
            for cy in (y0,r): put(tileimg(6,1,frame),x0+1+J+i*g,cy)
        for j in range(ny):
            for cx in (x0,c): put(tileimg(1,6,frame),cx,y0+1+J+j*g)
            for i in range(nx): put(rows[j][i]*(1+rng.normal(0,.02)),x0+1+J+i*g,y0+1+J+j*g)
    return kitchen(out,fn,'#e9e2d2')
def jonquil_panel(): t=tiles('jonquil',2.1875)[0]; return panel('jonquil',[[t]*4]*3,'#697430',CREAM,'#a89c84','img/kitchen-jonquil-panel.jpg')
if __name__=='__main__':
    jonquil_panel()
    for k in DP.D: print(k,wide(k))
    for k in K: draw(k)
