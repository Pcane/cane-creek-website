"""Recolor website pictures after a design's colors change in Adobe.
  python3 _sync/sync.py check  <key> <new.jpg>   compare the new Adobe preview with the saved baseline (writes nothing)
  python3 _sync/sync.py apply  <key> <new.jpg>   same, then update every website picture that shows the tile
Run from the website folder. Exit codes: 0 color change or no change, 3 the lines changed (nothing written).
apply does NOT touch state.json or the baseline; use `accept` after looking at the result:
  python3 _sync/sync.py accept <key> <new.jpg> <modifyDate>
Changed regions take the new Adobe color. Unchanged regions keep the website color (some are matched to fired glaze)."""
import sys,json,shutil,cv2,numpy as np
R='_sync/';S=json.load(open(R+'state.json'))
cmd,key,new=sys.argv[1:4];D=S['designs'][key]
lab=lambda im:cv2.cvtColor(im.astype(np.float32)/255,cv2.COLOR_BGR2LAB)
bgr=lambda L:np.clip(cv2.cvtColor(L.astype(np.float32),cv2.COLOR_LAB2BGR)*255,0,255)
def save():json.dump(S,open(R+'state.json','w'),indent=1)
if cmd=='accept':
    a=cv2.imread(new);cv2.imwrite(R+f'baseline/{key}.jpg',a,[1,97]);D['modifyDate']=sys.argv[4];save();print('baseline updated');sys.exit()
A=cv2.imread(R+f'baseline/{key}.jpg');B=cv2.imread(new)
if A.shape!=B.shape:B=cv2.resize(B,A.shape[1::-1],interpolation=cv2.INTER_AREA)
site=cv2.imread(f"img/{D['site']}.jpg");H=site.shape[0]
la,lb=lab(A),lab(B);dE=np.sqrt(((la-lb)**2).sum(2))
# regions = connected areas of near-flat color in the website tile
sm=cv2.bilateralFilter(site,9,25,9);g=lab(sm)
edge=sum(np.abs(cv2.Sobel(g[...,c],cv2.CV_32F,1,0))+np.abs(cv2.Sobel(g[...,c],cv2.CV_32F,0,1)) for c in range(3))
n,L=cv2.connectedComponents((edge<14).astype(np.uint8),connectivity=4)
x,y,w=[v*H for v in D['box']];h=A.shape[0]
M=np.float32([[w/h,0,x],[0,w/h,y]])
wa=cv2.warpAffine(la,M,(H,H),flags=cv2.INTER_AREA,borderMode=cv2.BORDER_REPLICATE);wb=cv2.warpAffine(lb,M,(H,H),flags=cv2.INTER_AREA,borderMode=cv2.BORDER_REPLICATE)
LINE=lab(np.uint8([[[int(D['line'][i:i+2],16) for i in(5,3,1)]]]))[0,0]
ls=lab(site);moved=[];out=ls.copy();ch=[];tgt=np.zeros((H,H,3),np.float32);mk=np.zeros((H,H),np.uint8);area=np.bincount(L.ravel(),minlength=n)
lx=slice(max(0,int(x)),min(H,int(x+w)))
for i in range(1,n):
    if area[i]<120:continue
    m=(L==i);
    if True:
        ys,xs=np.where(m)
        if xs.min()<3 and xs.max()>H-4 and ys.min()<3 and D['box'][0]>0:continue   # grout around the tile
    e=cv2.erode(m.astype(np.uint8),np.ones((5,5)))>0
    if e.sum()<40:e=m
    ca,cb=np.median(wa[e],0),np.median(wb[e],0)
    if np.linalg.norm(np.median(ls[e],0)-LINE)<14:continue   # the raised lines themselves
    if area[i]>1500:
        e2=cv2.erode(m.astype(np.uint8),np.ones((13,13)))>0
        if e2.sum()>200:
            bad=lambda W,c:(np.linalg.norm(W[e2]-c,axis=1)>12).mean()
            d=bad(wb,cb)-bad(wa,ca)
            if d>.02:moved.append(round(float(d)*100,1))
    if np.linalg.norm(ca-cb)>6:
        cs=np.median(ls[e],0);ch.append((int(area[i]),ca,cb));mk[m]=1;tgt[m]=cb-cs
hexs=lambda c:'#%02x%02x%02x'%tuple(int(v) for v in bgr(np.float32(c).reshape(1,1,3)).ravel()[::-1])
# lines-changed test: recolor the old preview by its own flat colors and see what is left over
pal={}
q=(la/6).round().astype(np.int32);keys,inv=np.unique(q.reshape(-1,3),axis=0,return_inverse=True);inv=inv.reshape(h,h)
pred=la.copy();flat=cv2.erode((np.abs(la-cv2.GaussianBlur(la,(0,0),1.2)).sum(2)<3).astype(np.uint8),np.ones((3,3)))>0
nc,LC=cv2.connectedComponents(flat.astype(np.uint8),connectivity=4)
left=np.zeros((h,h),bool)
for i in range(1,nc):
    m=LC==i
    if m.sum()<12:continue
    left|=m&(np.sqrt(((lb-np.median(lb[m],0))**2).sum(2))>9)
left=cv2.morphologyEx(left.astype(np.uint8),cv2.MORPH_OPEN,np.ones((2,2)))
frac=left.mean()*100
ea=cv2.Canny(cv2.GaussianBlur(A,(0,0),.8),40,90)
print(f'pixels different: {(dE>6).mean()*100:.2f}%  line movement score: {frac:.3f}%  recolored regions: {len(ch)}  shapes no longer one color: {moved}')
for a_,ca,cb in sorted(ch,key=lambda t:-t[0])[:20]:print(f'  area {a_}: {hexs(ca)} -> {hexs(cb)}')
if frac>.06 or moved:print('LINES CHANGED: needs the full drawing. Nothing written.');sys.exit(3)
if not ch:
    print('no color change found in the shapes'+('; look at it by eye' if (dE>6).mean()>.002 else ''));sys.exit()
if cmd!='apply':sys.exit()
L=np.where(area[L]>=120,L,0);LN=np.zeros(n,bool)
for i in range(1,n):
    if area[i]>=120:LN[i]=np.linalg.norm(np.median(ls[L==i],0)-LINE)<14
L[LN[L]]=0   # lines are filled from the shapes beside them, then weighted out
# grow each changed region out to the middle of its edge so no old color is left as a halo
dist,lbl=cv2.distanceTransformWithLabels((L==0).astype(np.uint8),cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL)
yy,xx=np.where(L>0);look=np.zeros(lbl.max()+1,np.int64);look[lbl[yy,xx]]=yy*H+xx;src=look[lbl]
T=tgt.reshape(-1,3)[src];K=mk.reshape(-1)[src]*(dist<12)
# in the edge band, share of region color versus neighbour color sets how much of the shift applies
base=ls.reshape(-1,3)[src];v=LINE-base
t=np.clip(((ls-base)*v).sum(2)/np.maximum((v*v).sum(2),1),0,1)
offl=np.linalg.norm(ls-base-t[...,None]*v,axis=2)
wgt=np.where(L>0,1,np.where(offl<16,1-t,0))*K
out=ls+T*wgt[...,None];newsite=bgr(out)
dl=(newsite-site.astype(np.float32))
cv2.imwrite(f"img/{D['site']}.jpg",newsite.round().astype(np.uint8),[1,92])
b=[int(round(v)) for v in (x,y,w)]
def crop(a):
    p=cv2.copyMakeBorder(a,60,60,60,60,cv2.BORDER_REPLICATE);return p[b[1]+60:b[1]+b[2]+60,b[0]+60:b[0]+b[2]+60]
tile=crop(dl);done=[D['site']]
for f,L_ in D['also'].items():
    im=cv2.imread(f'img/{f}.jpg').astype(np.float32);HH,WW=im.shape[:2]
    for X,Y,Z,*fl in L_:
        t=cv2.resize(tile,(Z,Z),interpolation=cv2.INTER_AREA)
        if fl and fl[0]:t=t[::-1]
        x1,y1=min(WW,X+Z),min(HH,Y+Z);im[Y:y1,X:x1]+=t[:y1-Y,:x1-X]
    cv2.imwrite(f'img/{f}.jpg',np.clip(im,0,255).round().astype(np.uint8),[1,90]);done.append(f)
print('updated: '+', '.join(done))
