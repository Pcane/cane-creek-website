import numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy.ndimage import gaussian_filter as G
import pickle
_,lev,lut=pickle.load(open('m.pkl','rb')) if 0 else (0,0,0)
f=lambda s,b=0:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf'%('-Bold' if b else ''),s)
C=(45,42,38);s=900;gp=40;W=Image.new('RGB',(3*s+4*gp,2520),(250,248,243));d=ImageDraw.Draw(W)
d.text((gp,30),'Celadon (G47) depth guide',font=f(64,1),fill=C)
d.text((gp,112),'Measured from the fired Circle Rose. "Low" means below the nearest high spot. Fired inches.',font=f(36),fill=C)
a=np.load('book_rect.npy');sw=[('0 to 0.02" low','cream, barely green',(160,165,150)),('0.02 to 0.03"','just starting',(152,159,143)),('0.03 to 0.04"','turns green',(130,147,127)),('0.04 to 0.07"','SWEET SPOT',(105,134,112)),('0.08"+, small pocket, full','deep blue-green',None)]
sw[4]=sw[4][:2]+((87,121,109),)
w=(W.width-2*gp-4*20)//5;y=190
for i,(t,u,c) in enumerate(sw):
    x=gp+i*(w+20);c2=tuple(min(255,int(v*1.18)) for v in c);d.rectangle((x,y,x+w,y+150),fill=c2);d.text((x,y+162),t,font=f(33,1),fill=C);d.text((x,y+206),u,font=f(33),fill=C)
def pan(im,i,y,t): x=gp+i*(s+gp);d.text((x,y),t,font=f(38,1),fill=C);W.paste(im.resize((s,s),Image.LANCZOS),(x,y+60))
y=490
pan(Image.open('book_rect.png'),0,y,'Your fired Circle Rose')
pan(Image.open('p_cup.png'),1,y,'New tile as last drawn (forecast)')
pan(Image.open('p_cup2.png'),2,y,'With carved creases (forecast)')
# paint plan
Z=np.load('/home/claude/dado/tudor/cup2.npy');h=G(Z,3.5);gy,gx=np.gradient(h*230);sh=np.clip(1+.35*(-gx*-.5+gy*.6),.45,1.35)
pl=np.array([240,232,205.]);nm=np.array([170,205,180.]);dk=np.array([20,110,105.])
D=np.load('d_cup2.npy');low=G(h,230*.11)-h;hi=G(h,230*.05)-h
t2=np.clip((np.maximum(np.maximum(hi-.006,(low-.016)*.8),np.where(h<.10,G(D,6)-.36,-1)*.05))/.004,0,1)[...,None];t2=G(t2,(2,2,0))
t1=np.clip((np.where(h<.115,1,0)+np.clip((G(D,8)-.10)/.08,0,1)),0,1);t1=G(t1.astype(float),4)[...,None]
im=((pl*(1-t1)+nm*t1)*(1-t2)+dk*t2)*sh[...,None];y=1500
pan(Image.fromarray(im.clip(0,255).astype('uint8')),0,y,'Where the glaze goes')
x=2*gp+s;yy=y+60
L=[((20,110,105),'Fill these','Extra glaze, dropped in with the syringe: around the balls, petal','creases, leaf center lines and veins, background pockets.'),
   ((170,205,180),'Normal coat','Same coat the Circle Rose got. No extra.',''),
   ((240,232,205),'Stays light','Tops of the balls, petal lips, leaf edges, border. The glaze runs','off these by itself. More glaze here just ends up in the lows.')]
for c,t,u,v in L:
    d.rectangle((x,yy,x+90,yy+90),fill=c,outline=C);d.text((x+115,yy-4),t,font=f(38,1),fill=C);d.text((x+115,yy+46),u,font=f(34),fill=C);d.text((x+115,yy+90),v,font=f(34),fill=C);yy+=165
d.text((x,yy+10),'Carving rules for this glaze',font=f(40,1),fill=C);yy+=75
for t in('Make every line you want green 0.04 to 0.06" deep, fired (0.045 to 0.065" in the mold).','No wide smooth areas: flat areas tend to go pale, even low ones.','Keep open background narrow. Past about 0.15" from a wall it fades.','Depth only works if it is filled: one Circle Rose corner is as deep as','the others but came out pale. Most likely it got less glaze.'):
    d.text((x,yy),('•  ' if not t.startswith('the others') else '    ')+t,font=f(34),fill=C);yy+=52
W.save('celadon-depth-guide.jpg',quality=91);W.resize((W.width//2,W.height//2),Image.LANCZOS).save('chk.png')
