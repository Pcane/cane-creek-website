from PIL import Image,ImageDraw,ImageFont
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',54)
T={k:Image.open(f) for k,f in(('2','../tudor/two_c.png'),('1','../tudor/one_c.png'),('R','real.png'))}
s=1380;W=Image.new('RGB',(2*s+120,2700),(250,248,243));d=ImageDraw.Draw(W);C=(50,45,40)
for i,(k,t) in enumerate((('2','1. Your two-flower design'),('1','2. One big flower'))):
    x=40+i*(s+40);W.paste(T[k],(x,110));d.text((x,28),t,font=F,fill=C)
y=s+160;w=920
for i,(p,t) in enumerate((('2222','1, four together'),('R11R','2 with your Circle Rose'))):
    x=(40,W.width-40-w)[i];d.text((x,y),t,font=F,fill=C);d.rectangle((x,y+80,x+w,y+80+w),fill=(214,206,192));q=(w-24)//2
    for j,k in enumerate(p): W.paste(T[k].resize((q,q),Image.LANCZOS),(x+8+j%2*(q+8),y+88+j//2*(q+8)))
v=Image.open('../tudor/tilt.png').crop((0,70,900,545));gw=W.width-2*w-160;x=80+w;v=v.crop((60,0,60+int(475*gw/w),475)).resize((gw,w),Image.LANCZOS)
d.text((x,y),'1, tilted, low light',font=F,fill=C);W.paste(v,(x,y+80))
W=W.crop((0,0,W.width,y+80+w+40));W.save('../tudor/tudor-rose-relief-tiles-carved.jpg',quality=91);W.resize((W.width//2,W.height//2)).save('../tudor/z.png')
