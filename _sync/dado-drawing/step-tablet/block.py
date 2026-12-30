import numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy.ndimage import gaussian_filter as G,zoom
p=110;C=(45,42,38);f=lambda n,b=0:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf'%('-Bold' if b else ''),n)
tab=np.load('tablet.npy');tw=np.load('/home/claude/dado/tudor/cup4.npy')-.19       # tile heights, fired, rim = 0
def cav(h,wet): q=int(round(wet*p));return zoom(h,q/h.shape[0],order=1)[:q,:q][:,::-1]/.914
def face(B,items):
    n=int(B*p);Z=np.zeros((n,n))
    for h,wet,cx,cy in items:
        c=cav(h,wet);q=c.shape[0];y=int(cy*p-q/2);x=int(cx*p-q/2);Z[y:y+q,x:x+q]=-.445-c
    s=G(Z,.8);gy,gx=np.gradient(s*p);nz=1/np.sqrt(1+gx**2+gy**2);L=np.array([-.45,.55,.75]);L/=np.linalg.norm(L)
    d=np.clip(-gx*nz*L[0]+gy*nz*L[1]+nz*L[2],0,1)/L[2];ao=np.where(Z<-.2,.93,1)
    return Image.fromarray((np.array([238,232,221.])*((.45+.55*d)*ao)[...,None]).clip(0,255).astype('uint8')),Z
B=10.25;m=B/2;o=(3.28+.7)/2
four=[(tab,3.28,m+a*o,m+b*o) for a in(-1,1) for b in(-1,1)]
a,Za=face(B,four);b,Zb=face(B,[(tw,6.57,m,m)])
W=Image.new('RGB',(2*a.width+150,a.height+900),(250,248,243));d=ImageDraw.Draw(W)
d.text((50,24),'One full size block, both sides used',font=f(54,1),fill=C);d.text((50,92),'10 1/4 x 10 1/4 x 3 1/2", drawn to scale. This is the mold, so everything is reversed.',font=f(32),fill=C)
y=215
for i,(im,t) in enumerate(((a,'Side A: four 3" step tablets'),(b,'Side B: the two-flower tile'))):
    x=50+i*(a.width+50);d.text((x,y-58),t,font=f(38,1),fill=C);W.paste(im,(x,y));d.rectangle((x,y,x+im.width,y+im.height),outline=C,width=3)
y+=a.height+70;d.text((50,y),'Cut through the middle of the cavities',font=f(38,1),fill=C);y+=70
top=Za[int((m-o)*p)];bot=Zb[int(m*p)];n=len(top);x0=50;hh=3.5*p
P=[(x0+i,y-top[i]*p) for i in range(n)]+[(x0+i,y+hh+bot[i]*p) for i in range(n-1,-1,-1)]
d.polygon(P,fill=(226,216,200),outline=C)
gap=(3.5+top.min()+bot.min());d.text((x0+n+45,y+20),'Side A cavities at the top,',font=f(32),fill=C);d.text((x0+n+45,y+64),'side B cavity at the bottom.',font=f(32),fill=C)
d.text((x0+n+45,y+130),'At least %.1f" of plaster between'%gap,font=f(32,1),fill=C);d.text((x0+n+45,y+174),'them, for the air tube and frame.',font=f(32),fill=C)
d.text((x0+n+45,y+240),'1 1/2" outside the tablets,',font=f(32),fill=C);d.text((x0+n+45,y+284),'0.7" between them.',font=f(32),fill=C)
W=W.crop((0,0,W.width,int(y+hh+50)));W.save('step-tablet-block.jpg',quality=92);print(W.size,'gap',gap,top.min(),bot.min())
for n_,(w,h,t,k) in dict(own=(9.25,9.25,3,8),strip=(9.25,5.25,3,4),two=(7,7,3,8)).items(): v=15/367.7*w*h*t;print(n_,round(v,1),round(v*.7,1),'per tile',round(v/k,2),'used %.0f%%'%(100*(3.28 if n_!='two' else 2.19)**2*k/2/(w*h)))
