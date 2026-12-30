from rose import *
import swirl,rose
from PIL import ImageDraw,ImageFont
rose.RIB='para';rose.LOOSE=0
Z=swirl.real();H0=swirl.straight();rose.BACK=2.56;H=swirl.straight();np.save('leaf_suzie.npy',H);save(render(H),'suzie.png')
m=np.maximum(abs(X),abs(Y))<2.6
for n,A in(('rose',Z),('before',H0),('suzie',H)): print(n,'open background %.1f%% of the field'%(100*((A<.115)&m).sum()/m.sum()))
from scipy.ndimage import distance_transform_edt as E_
c=np.minimum(abs(X),abs(Y));tri_=(np.hypot(X,Y)>2.715)&(c>.80)&(Z>.125)&(np.maximum(abs(X),abs(Y))<2.56)
base=swirl.real();lv=(np.hypot(X,Y)<2.70)&(H>.125);print('gap leaf to triangle in',(E_(~tri_)[lv].min()/PX).round(3))
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',58)
s=1380;W=Image.new('RGB',(2*s+120,2*(s+150)+700),(250,248,243));d=ImageDraw.Draw(W);T={k:Image.open(f) for k,f in(('R','real.png'),('L','final.png'),('S','suzie.png'))}
for i,(k,t) in enumerate([('L','Before: 8 outside leaves'),('S',"Suzie's idea: 8 more tucked behind"),('R','Circle Rose (your real file)'),('S',"Suzie's idea, beside the rose")]):
    x=40+(i%2)*(s+40);y=(i//2)*(s+150);W.paste(T[k],(x,y+120));d.text((x,y+28),t,font=F,fill=(50,45,40))
y=2*(s+150)+20;w=2*s+40;q=(w-72)//5
d.rectangle((40,y,40+w,y+q+24),fill=(214,206,192))
for i,k in enumerate('RSRSR'): W.paste(T[k].resize((q,q),Image.LANCZOS),(52+i*(q+12),y+12))
W=W.crop((0,0,W.width,y+q+64));W.save('leaf-tile-suzies-idea.jpg',quality=90);W.resize((W.width//2,W.height//2)).save('z.png')
