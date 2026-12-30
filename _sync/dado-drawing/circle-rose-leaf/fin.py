from rose import *
import swirl,rose
from PIL import ImageDraw,ImageFont
rose.RIB='para';rose.LOOSE=0
H=swirl.straight();np.save('leaf_final_sketch.npy',H);save(render(H),'final.png')
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',58)
s=1380;g=24;m=40;top=120
W=Image.new('RGB',(2*s+3*g+2*m,top+s+800),(250,248,243));d=ImageDraw.Draw(W);T={'R':Image.open('real.png'),'L':Image.open('final.png')}
d.rectangle((m,top,m+2*s+3*g,top+s+2*g),fill=(214,206,192))
for i,(k,t) in enumerate([('R','Circle Rose (your real file)'),('L','Leaf tile, your pick, heights matched')]):
    W.paste(T[k],(m+g+i*(s+g),top+g));d.text((m+g+i*(s+g),28),t,font=F,fill=(50,45,40))
y=top+s+2*g+50;q=(2*s+3*g-72)//5
d.rectangle((m,y,m+2*s+3*g,y+q+24),fill=(214,206,192))
for i,k in enumerate('RLRLR'): W.paste(T[k].resize((q,q),Image.LANCZOS),(m+12+i*(q+12),y+12))
W=W.crop((0,0,W.width,y+q+64));W.save('circle-rose-and-leaf-tile-pick.jpg',quality=90);W.resize((W.width//2,W.height//2)).save('z.png')
