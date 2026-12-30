from PIL import Image,ImageDraw,ImageFont
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',44);C=(50,45,40)
t=Image.open('../tudor/cup.png');R=Image.open('real.png');v=Image.open('../tudor/tilt2.png');print(v.size)
W=Image.new('RGB',(2130,1500),(250,248,243));d=ImageDraw.Draw(W)
d.text((40,24),'Two flowers, leaves from behind, everything cupped',font=F,fill=C);W.paste(t,(40,90))
x=1460;q=630
d.text((x,24),'Tilted, low light',font=F,fill=C);a=v.crop((60,90,60+500,90+500));W.paste(a.resize((q,q),Image.LANCZOS),(x,90))
y=770;d.text((x,y),'Four together',font=F,fill=C);d.rectangle((x,y+70,x+q,y+70+q),fill=(214,206,192));k=(q-24)//2
for j in range(4): W.paste(t.resize((k,k),Image.LANCZOS),(x+8+j%2*(k+8),y+78+j//2*(k+8)))
W.save('../tudor/two-flower-tile-cupped.jpg',quality=92)
