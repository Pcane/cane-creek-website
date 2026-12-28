import cv2,numpy as np,re
from r import hx,G
src=open('d.py').read();i=src.index('rng=');exec(src[i:src.index('def wall(')])
im=cv2.imread('/home/claude/cane-creek-website/img/thistle-band.jpg').astype(np.float32)
def rect(q):
    M=cv2.getPerspectiveTransform(np.float32([[x*1.0044,y*1.0044-700] for x,y in q]),np.float32([[0,0],[800,0],[800,800],[0,800]]))
    a=cv2.warpPerspective(im,M,(800,800),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE);return a
T=[rect([(706,933),(1024,915),(1034,1227),(717,1245)]),rect([(1049,918),(1367,905),(1375,1215),(1061,1231)])]
def tone(a):
    # even out the evening light: match the cream clay to the site's cream
    lab=a/255;s=lab.max(2)-lab.min(2);v=lab.max(2);m=((s<.24)&(v>.55)).astype(np.float32)
    b=np.stack([cv2.GaussianBlur(a[...,c]*m,(0,0),90)/(cv2.GaussianBlur(m,(0,0),90)+1e-3) for c in range(3)],2)
    o=a/np.maximum(b,1)*hx('#e7ddc8');g=o.mean(2,keepdims=True);return np.clip(g+(o-g)*1.12,0,255)
T=[tone(t) for t in T]
cv2.imwrite('th.png',np.hstack(T).astype(np.uint8))
K={'green':'#0b5a30','cream':'#e3d8bf','rasp':'#8e2340','brown':'#4a2814','amber':'#8a5a2a'}
def draw(fn,rows,grout='#a89c84'):
    size=1600;W=size*S;I=np.ones((W,W,3),np.float32)*hx('#efe9dc');k=200*S;g=6*S;tw=k-g;sk=50*S;I[W-sk:]=hx('#7a5333');I[W-sk:W-sk+3*S]*=.75
    ht=lambda n:int(n*PX*S);hs=[ht({'cap':2,'liner':1,'sub':3}.get(r[0],6)) for r in rows];y=W-sk-sum(hs)-g*len(hs);I[y:W-sk]=hx(grout);n=0
    for r,h in zip(rows,hs):
        o=0
        if r[0]=='sub':o=-(n%2==0)*k//2;n+=1
        for i in range(9):
            if r[0]=='art':t=cv2.resize(T[i%2],(tw,h),interpolation=cv2.INTER_AREA)*(1+rng.normal(0,.02));e=6;t=t.copy();
            else:t=plain(tw,h,K[r[1]],r[0]=='cap',.016 if r[1]=='cream' else .035)
            x=i*k+g//2+o;a,b=max(0,x),min(W,x+tw)
            if b>a:I[y:y+h,a:b]=t[:,a-x:b-x]
        y+=h+g
    o=cv2.resize(np.clip(I,0,255),(size,size),interpolation=cv2.INTER_AREA).round().astype(np.uint8);cv2.imwrite(fn,o,[1,90]);return o
A=draw('dado-thistle-green.jpg',[('cap','green'),('art',)]+[('sub','green')]*6+[('b','green')],'#7d7a66')
B=draw('dado-thistle-raspberry.jpg',[('cap','green'),('liner','rasp'),('art',),('liner','rasp')]+[('sub','cream')]*5+[('b','green')])
C=draw('dado-thistle-brown.jpg',[('cap','brown'),('art',)]+[('sub','cream')]*6+[('b','brown')])
import PIL.Image as P,PIL.ImageDraw as D,PIL.ImageFont as F
f=F.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',32);w=P.new('RGB',(2740,970),'white');d=D.Draw(w)
for i,(o,t) in enumerate([(A,'1: Thistle on dark green'),(B,'2: Raspberry lines, cream field'),(C,'3: Brown and cream')]):
    w.paste(P.fromarray(o[...,::-1]).crop((0,350,1250,1600)).resize((900,900),P.LANCZOS),(i*920,64));d.text((i*920+6,14),t,fill='#222',font=f)
w.save('/mnt/user-data/outputs/thistle-dados.jpg',quality=92)
