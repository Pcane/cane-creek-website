from panel import *
def art(solid):
    W=10
    S=[('M166 139 L119 187',6),('M97 160 C103 173 113 186 148 215',6),('M122 287 C134 301 160 284 212 291',7),
       ('M160 338 C180 336 196 352 196 380 V424',W),('M178 244 C208 282 226 316 232 348 C236 366 237 390 237 424',W),
       ('M196 424 V379 H237 V424',W),('M100 484 V424 H237 V484',W)]
    lay=''.join(f'<path d="{p}" fill="none" stroke="{LN}" stroke-width="{w+4}"/>' for p,w in S)+''.join(f'<path d="{p}" fill="none" stroke="{GR}" stroke-width="{w}"/>' for p,w in S)
    sq=lambda cx,cy,a,c:f'<rect x="{cx-a/2}" y="{cy-a/2}" width="{a}" height="{a}" fill="{c}" stroke="{LN}" stroke-width="2.4"/>'
    half=f'<path d="{leaves}" fill="{GR}" stroke="{LN}" stroke-width="2.4" fill-rule="evenodd" stroke-linejoin="round"/>'+lay+f'<path d="{leaves}" fill="{GR}" fill-rule="evenodd"/>'+sq(216.5,401.5,19,solid)+''.join(sq(x,453,28,solid) for x in(127.5,168.5,209.5))
    F=f'<rect x="15" y="15" width="462" height="462" fill="none" stroke="{LN}" stroke-width="2.4"/><rect x="7" y="7" width="478" height="478" fill="none" stroke="{GR}" stroke-width="14"/>'
    foot=''.join(f'<rect x="{x-5}" y="470" width="10" height="12" fill="{GR}"/>' for x in(100,237))
    return f'<rect width="492" height="492" fill="{BG}"/>{half}<g transform="translate(492,0) scale(-1,1)">{half}</g>{F}{foot}<g transform="translate(492,0) scale(-1,1)">{foot}</g>'
A,B=ren(art(GR),1100),ren(art('#c29a35'),1100)
cv2.imwrite('a.png',A)
from PIL import Image,ImageDraw,ImageFont
f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',34)
o=Image.open('src.png').convert('RGB');o=o.resize((int(o.width*1100/o.height),1100),3)
W=Image.new('RGB',(o.width+2200+160,1180),'white');d=ImageDraw.Draw(W);x=20
for t,m in(('Your drawing',o),('A: stronger base, 12 x 12 panel',Image.fromarray(A[...,::-1])),('B: same, corn yellow squares',Image.fromarray(B[...,::-1]))):
    d.text((x,18),t,fill='#222',font=f);W.paste(m,(x,70));x+=m.width+60
W.save('/mnt/user-data/outputs/wagner-leaves-panel.jpg',quality=91)
open('wagner-leaves-panel.svg','w').write(svg(art(GR),False))
