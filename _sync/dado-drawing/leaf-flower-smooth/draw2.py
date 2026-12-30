import json,math,numpy as np
from PIL import Image,ImageDraw,ImageFont
from an import shapes,turn
from fitlib import pts
R=json.load(open('fit2.json'));Z=6;W=473*Z
import glob
fp=[f for f in glob.glob('/usr/share/fonts/**/*.ttf',recursive=True) if 'Bold' in f and ('Inter' in f or 'DejaVuSans-' in f or 'Liberation' in f)][0]
F=lambda k:ImageFont.truetype(fp,k)
def newpoly(n):
    P=[]
    for r in R[n]:
        for s in r['new']:P.append(pts(['x']+s))
    return np.vstack(P)
def oldpoly(n):return np.vstack([pts(s) for s in shapes[n]])
order=[n for n in R if n.startswith('stem')]+[n for n in R if n.startswith('leaflet')]+[n for n in R if n.startswith('leaf_')]+[n for n in R if n.startswith('petal')]
col=lambda n:(214,226,190) if n.startswith('leaf') else (196,208,170) if n.startswith('stem') else (226,232,205)
def panel(new):
    im=Image.new('RGB',(W,W),(232,238,243));d=ImageDraw.Draw(im)
    d.rectangle([10.8*Z,10.8*Z,462.2*Z,462.2*Z],outline=(150,140,120),width=5)
    for n in order:
        P=(newpoly if new else oldpoly)(n)*Z;d.polygon([tuple(p) for p in P],fill=col(n));d.line([tuple(p) for p in P]+[tuple(P[0])],fill=(35,31,32),width=9,joint='curve')
    c=(236,226);r=19*Z;d.ellipse([c[0]*Z-r,c[1]*Z-r,c[0]*Z+r,c[1]*Z+r],fill=(240,205,110),outline=(35,31,32),width=9)
    def dot(p,c,r):d.ellipse([p[0]*Z-r,p[1]*Z-r,p[0]*Z+r,p[1]*Z+r],fill=c,outline='white',width=4)
    k=0
    for n in order:
        if new:
            for r in R[n]:
                for s in r['new']:dot(s[0],(20,90,170),21);k+=1
        else:
            S=shapes[n]
            for i in range(len(S)):
                t=abs(turn(S[i-1],S[i]))>25;dot(S[i][1],(20,90,170) if t else (214,40,40),21);k+=1
    return im,k
if __name__=='__main__':
    a,ka=panel(0);b,kb=panel(1);print(ka,kb,fp)
    for g in ('leaf_','leaflet','stem','petal'):print(g,sum(len(shapes[n]) for n in R if n.startswith(g)),sum(len(r['new']) for n in R if n.startswith(g) for r in R[n]))
    a.save('a.png');b.save('b.png')
    c=Image.new('RGB',(W*2+60,W),'white');c.paste(a,(0,0));c.paste(b,(W+60,0));c.resize((1880,930),3).save('ab.png')
    o=Image.new('RGB',(1400,1400),'white');d=ImageDraw.Draw(o);q=5.6
    for i,n in enumerate(['leaf_1','leaf_2','leaf_3','leaf_4']):
        O=oldpoly(n);m=O.min(0);off=np.array([30+(i%2)*690,30+(i//2)*690])
        for P,cc in((O,(214,40,40)),(newpoly(n),(20,20,20))):
            d.line([tuple((p-m)*q*.88+off) for p in P],fill=cc,width=3)
    o.save('ov.png')
    o=Image.new('RGB',(1880,1880),'white');d=ImageDraw.Draw(o);q=6.9
    for i,n in enumerate(['leaf_3','leaf_1','leaf_2','leaf_4']):
        O=oldpoly(n);m=O.min(0);off=np.array([40+(i%2)*930,40+(i//2)*930])
        for P,cc,w in((O,(214,40,40),4),(newpoly(n),(20,20,20),4)):
            d.line([tuple((p-m)*q*.93+off) for p in P],fill=cc,width=w)
    o.resize((1300,1300),3).save('ov.png')
