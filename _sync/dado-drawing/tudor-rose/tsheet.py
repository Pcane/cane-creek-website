from PIL import Image,ImageDraw,ImageFont
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',54)
T={k:Image.open(f) for k,f in(('2','../tudor/two.png'),('1','../tudor/one.png'),('R','real.png'))}
s=1380;W=Image.new('RGB',(2*s+120,s+130+1080),(250,248,243));d=ImageDraw.Draw(W);C=(50,45,40)
for i,(k,t) in enumerate((('2','1. Your two-flower design'),('1','2. One big rose, your corner leaves'))):
    x=40+i*(s+40);W.paste(T[k],(x,110));d.text((x,28),t,font=F,fill=C)
y=s+160;w=(W.width-160)//3
for i,(p,t) in enumerate((('2222','1, four together'),('1111','2, four together'),('R11R','2 with your Circle Rose'))):
    x=40+i*(w+40);d.text((x,y),t,font=F,fill=C);d.rectangle((x,y+80,x+w,y+80+w),fill=(214,206,192));q=(w-24)//2
    for j,k in enumerate(p): W.paste(T[k].resize((q,q),Image.LANCZOS),(x+8+j%2*(q+8),y+88+j//2*(q+8)))
W=W.crop((0,0,W.width,y+80+w+40));W.save('../tudor/tudor-rose-relief-tiles.jpg',quality=91);W.resize((W.width//2,W.height//2)).save('../tudor/z.png')
