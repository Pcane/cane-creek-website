import re
src=open('draw2.py').read().split("if __name__")[0]
exec(src)
from an import shapes as SH
C=np.vstack([pts(s) for s in SH['flower_center_1']]);cc=(C.min(0)+C.max(0))/2;rr=(C.max(0)-C.min(0)).mean()/2;print(cc,rr*2/72)
src=src.replace("c=(236,226);r=19*Z","c=cc;r=rr*Z");exec(src)
a,ka=panel(0);b,kb=panel(1)
d=ImageDraw.Draw(a)
for p in [(369,19),(460,67),(103,452),(15,405),(18,101),(66,14),(456,371),(408,459)]:
    r=15*Z;d.ellipse([p[0]*Z-r,p[1]*Z-r,p[0]*Z+r,p[1]*Z+r],outline=(240,130,0),width=16)
import glob
fp=[f for f in glob.glob('/usr/share/fonts/**/*.ttf',recursive=True) if f.endswith('LiberationSans-Bold.ttf')][0]
H=330;o=Image.new('RGB',(W+120,2*(W+H)+60),'white');q=ImageDraw.Draw(o)
def head(y,t,u):q.text((60,y+40),t,font=F(130),fill=(25,25,25));q.text((60,y+200),u,font=F(82),fill=(90,90,90))
head(0,'Now: 121 points on the four pads','Red = can go.  Blue = keep.  Orange ring = bump.');o.paste(a,(60,H))
head(W+H+30,'Smoothed: 24 points on the pads','Every line moves .03" or less.');o.paste(b,(60,W+2*H+30))
o=o.resize((o.width*1500//o.width,o.height*1500//o.width),3);o.save('leaf-flower-fewer-points.jpg',quality=92);print(o.size,ka,kb)
print(max(r['e'] for n in R for r in R[n])/72)
