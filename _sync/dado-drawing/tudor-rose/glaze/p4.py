from pred import *
from PIL import ImageDraw,ImageFont
z=np.load('/home/claude/dado/tudor/cup4.npy');q=np.load('/home/claude/dado/tudor/masks4.npz');pet=q['p'];leaf=q['l'];D3=predict(z,'p_cup4')
bg=~leaf&~pet&(M<2.86)&(z<.13)
w=G(bg.astype(float),18)+1e-6;Ds=G(np.where(bg,.35*D3+.65*G(np.where(bg,D3,0),18)/w,D3),3)
def pic(D_,n):
    sh,sp=shade(z);im=colour(np.clip(D_,0,.95))*1.18*sh[...,None]+.35*sp[...,None];Image.fromarray((im.clip(0,1)*255).astype('uint8')).save(n)
pic(Ds,'c4_one.png')
# extra glaze lies in the channel, deepest where the channel is lowest
g=q['g'];t=q['t'];fill=(1-t**2.4)*(.76-.36*g)+.03;Df=np.where(leaf,fill,Ds);Df=np.where(leaf,G(np.where(leaf,fill,0),3)/np.maximum(G(leaf.astype(float),3),.4),Ds);Df=G(Df,1.5);pic(Df,'c4_fill.png');r_=np.hypot(X,Y)
far=leaf&(r_>2.9);nr=leaf&(r_<2.1)
print('leaf one coat %.2f filled %.2f petals %.2f | filled near flowers %.2f, at corners %.2f'%(Ds[leaf].mean(),Df[leaf].mean(),Ds[pet].mean(),Df[nr].mean(),Df[far].mean()))
f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',44);C=(50,45,40);s=1380
W=Image.new('RGB',(2130,1500),(250,248,243));d=ImageDraw.Draw(W);a=Image.open('c4_fill.png');b=Image.open('c4_one.png')
d.text((40,24),'Leaves climb to the corners (extra glaze in channels)',font=f,fill=C);W.paste(a.resize((s,s)),(40,90))
q=630;x=1460
d.text((x,24),'Same tile, one plain coat',font=f,fill=C);W.paste(b.resize((q,q),Image.LANCZOS),(x,90))
y=770;d.text((x,y),'Four together',font=f,fill=C);d.rectangle((x,y+70,x+q,y+70+q),fill=(214,206,192));k=(q-24)//2
for j in range(4):W.paste(a.resize((k,k),Image.LANCZOS),(x+8+j%2*(k+8),y+78+j//2*(k+8)))
W.save('two-flower-tile-climbing-leaves.jpg',quality=92)
