# Jonquil pictures. Run from the repo root after tile.py; then _sync/dado_parts.py and _sync/rooms.py.
import sys,cv2,numpy as np
sys.path.insert(0,'_sync/dado-drawing/geometric-slate');import pictures as GS
T=cv2.imread('_sync/dado-drawing/jonquil/tile.png').astype(np.float32)
GS.art=lambda w,i:cv2.resize(T,(w,w),interpolation=cv2.INTER_AREA)*(1+GS.rng.normal(0,.012))
GREEN,BLUE,GOLD='#697430','#126595','#c9ab60'
R=[(2,GREEN,0),(6,'art',0),(1,BLUE,0)]+[(3,GOLD,r%2) for r in range(6)]+[(6,GREEN,0)]
if __name__=='__main__':
    w=GS.wall(R);cv2.imwrite('img/dado-jonquil.jpg',w,[1,90]);cv2.imwrite('img/small-dado-jonquil.jpg',cv2.resize(w[200:],(720,630),interpolation=cv2.INTER_AREA),[1,86])
    t=cv2.resize(T,(1200,1200),interpolation=cv2.INTER_AREA);cv2.imwrite('img/jonquil-tile.jpg',t,[1,92]);cv2.imwrite('img/small-jonquil.jpg',cv2.resize(t,(700,700),interpolation=cv2.INTER_AREA),[1,88])
    # two tiles between the cap and the liner
    s=GS.S*GS.PX*1.45;g=int(s*.1875);a=int(s*6);B=np.ones((1200,1200,3),np.float32)*GS.hx(GS.GROUT);hs=[int(s*2),a,int(s)];y=(1200-sum(hs)-int(s*3)*2-g*4)//2;y=1200-(sum(hs)+g*3+int(s*3))
    f=lambda inch,c:cv2.resize(GS.plain(int(6*GS.S*GS.PX),int(inch*GS.S*GS.PX),c),(a,int(s*inch)))
    y=max(y,0)
    for inch,c in((2,GREEN),(6,None),(1,BLUE),(3,GOLD),(3,GOLD)):
        for i in(-1,0,1,2):
            tt=cv2.resize(T,(a,a),interpolation=cv2.INTER_AREA) if c is None else f(inch,c);x=600+(i-1)*(a+g)+g//2;x0,x1=max(x,0),min(x+a,1200);hh=min(tt.shape[0],1200-y)
            if x1>x0 and hh>0:B[y:y+hh,x0:x1]=tt[:hh,x0-x:x1-x]
        y+=int(s*inch)+g
    cv2.imwrite('img/jonquil-band.jpg',np.clip(B,0,255).astype(np.uint8),[1,90])
    GS.sheet('field-jonquil-gold-3x6',3,GOLD);GS.sheet('field-jonquil-green-6x6',6,GREEN);GS.sheet('field-jonquil-blue-1x6',1,BLUE)
