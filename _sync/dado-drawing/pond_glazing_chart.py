import re,cairosvg
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter,landscape
from reportlab.lib.colors import HexColor as X
from reportlab.lib.utils import ImageReader
W,H=landscape(letter)
C={'d':'#16384a','m':'#3f86a6','l':'#a9d2df'};T={'d':'#ffffff','m':'#ffffff','l':'#12303f'};GR='#0b5a30'
h1,h2,h3,h4='lddm','dmdd','ddml','dmdd'
src=open('/home/claude/work/lfsvg/leaf_flower_COLORED.svg').read()
tiles={}
for j in range(4):
    tiles[f'A{j+1}']=('d','d',h1[j],h1[(j+1)%4])
    tiles[f'B{j+1}']=(h2[j-1],h2[j],h3[j-1],h3[j])
def png(n):
    tl,tr,bl,br=tiles[n];sp={i:'d' for i in(1,3,5,8)};sp.update({12:tl,4:tl,6:tr,11:tr,9:bl,7:bl,2:br,10:br})
    t=re.sub(r'(id="petal_\d+" fill=")#\w+',r'\1#ece2c6',src)
    for i,c in sp.items():t=re.sub(r'(id="space_%d(?:_dark_blue)?" fill=")#\w+'%i,r'\g<1>'+C[c],t)
    t=t.replace('#c2b59b',C['d']).replace('#8d9748','#4f7a3a').replace('#bf8e25','#c29a35').replace('#231f20','#f3efdf').replace('stroke-width="1.32"','stroke-width="2.4"')
    cairosvg.svg2png(bytestring=t.encode(),write_to=n+'.png',output_width=900,output_height=900)
for n in tiles:png(n)
c=canvas.Canvas('/mnt/user-data/outputs/Leaf and Flower - pond glazing chart DRAFT.pdf',pagesize=(W,H));c.setTitle('Leaf and Flower - pond glazing chart (draft)')
def txt(x,y,s,z=11,b=False,col='#222222',a='l'):
    c.setFont('Helvetica-Bold' if b else 'Helvetica',z);c.setFillColor(X(col));{'l':c.drawString,'c':c.drawCentredString,'r':c.drawRightString}[a](x,y,s)
def head(p,t):
    txt(36,H-44,'Leaf & Flower pond',22,True);txt(258,H-44,t,14,col='#555555');txt(W-36,H-40,f'DRAFT  Dec 27, 2026   {p} of 2',11,col='#a04020',a='r')
# page 1
head(1,'Wall layout, one repeat')
k=104;g=3.25;x0=126;y=H-66
def rect(x,y,w,h,col):c.setFillColor(X(col));c.rect(x,y,w,h,0,1)
H6=k-g;H3=H6/2;H2=H6/3
rows=[('cap',0,None,H2),('A',0,None,H6),('h',1,h1,H3),('h',0,h2,H3),('B',1,None,H6),('h',0,h3,H3),('h',1,h4,H3),('base',0,None,H6)]
lab=['Cap 2x6','Art row A','3x6','3x6','Art row B','3x6','3x6','Base 6x6']
tot=sum(r[3]+g for r in rows);f=min(1,(y-34)/tot)
k*=f;g*=f
for (t,o,s,h),lb in zip(rows,lab):
    h*=f;y-=h
    txt(x0-k/2-6,y+h/2-4,lb,9.5,col='#555555',a='r')
    for j in range(4):
        x=x0+j*k-o*k/2;w=k-g
        if t in('cap','base'):rect(x,y,w,h,GR);txt(x+w/2,y+h/2-4,'Green',10,col='#ffffff',a='c')
        elif s:rect(x,y,w,h,C[s[j]]);txt(x+w/2,y+h/2-7,s[j].upper(),20,True,T[s[j]],'c')
        else:
            n=f'{t}{j+1}';c.drawImage(ImageReader(n+'.png'),x,y,w,h);c.setFillColor(X('#ffffff'));c.circle(x+w/2,y+h/2,14,0,1);txt(x+w/2,y+h/2-5,n,14,True,a='c')
    y-=g
rx=x0+4*k+22;yy=H-84
def line(s,z=11,b=False,d=16,col='#222222'):
    global yy;txt(rx,yy,s,z,b,col);yy-=d
line('Glazes',15,True,20)
for q,n,sub in[('d','Dark blue','T1S5 NEPK'),('m','Middle blue','to pick from the glaze tests'),('l','Light blue','to pick from the glaze tests')]:
    rect(rx,yy-7,24,20,C[q]);txt(rx+12,yy-2,q.upper(),13,True,T[q],'c');txt(rx+32,yy+3,n,11.5,True);txt(rx+32,yy-9,sub,9.5,col='#555555');yy-=28
for col,n,sub in[(GR,'Cap and base','Dark Green, T1S24v2 NEPK'),('#4f7a3a','Leaves, stems, leaflets','green, not chosen yet'),('#ece2c6','Petals','clear over your clay'),('#c29a35','Flower center','Corn Yellow, G29v3 on G2926B')]:
    rect(rx,yy-7,24,20,col);txt(rx+32,yy+3,n,11.5,True);txt(rx+32,yy-9,sub,9.5,col='#555555');yy-=28
yy-=8;line('Tile for one repeat',15,True,19)
n=''.join([h1,h2,h3,h4])
for s in['8 art tiles: A1 to A4, B1 to B4',f'16 of 3x6: {n.count("d")} dark, {n.count("m")} middle, {n.count("l")} light','4 green 6x6 and 4 green caps','Add about 15% for spares']:line(s,11,d=15)
yy-=10;line('Laying it',15,True,19)
for s in['Rows step over half a tile. Leave the','sides stepped and the next repeat','locks in.','','The repeat is 4 tiles wide, about 24 3/4 in.','Height is about 33 1/2 in with 3/16 in','grout.']:line(s,10.5,d=14)
c.showPage()
# page 2
head(2,'Art tiles: which blue goes where')
txt(36,H-62,'Only the spaces along the top and bottom edges change. Every other space behind the leaves is always dark blue (D).',11.5)
s=170;gx=14;xs=(W-4*s-3*gx)/2
pos=[(0,(478,214),(48,29)),(1,(474,62),(668,45)),(2,(192,656),(31,655)),(3,(262,492),(652,668))]
for r,row in enumerate('AB'):
    yt=H-82-(r*(s+52))
    for j in range(4):
        n=f'{row}{j+1}';x=xs+j*(s+gx);yb=yt-18-s
        nm={'d':'dark','m':'middle','l':'light'};tl,tr,bl,br=tiles[n]
        txt(x,yt-12,n,17,True)
        ch=[(p,q) for p,q in zip(('top left','top right','bottom left','bottom right'),tiles[n]) if q!='d']
        txt(x+30,yt-11,'all dark' if not ch else ', '.join(f'{p} {q.upper()}' for p,q in ch),8.8,True,'#333333')
        c.drawImage(ImageReader(n+'.png'),x,yb,s,s)
        for i,big,small in pos:
            q=tiles[n][i]
            for (px,py),z in((big,15),(small,8.5)):txt(x+px/700*s,yb+s-py/700*s-z*.35,q.upper(),z,True,T[q],'c')
y=66
for s_ in['1.  Mark the number and an arrow for TOP on the back in underglaze pencil (ordinary pencil burns off). Turned tiles look almost the same.','2.  Glaze the leaves, petals and center the same on all eight tiles. Then do the blues from this chart.','3.  Use the same light and middle glaze as the 3x6 tile, and fire them together if you can. Test one art tile beside one 3x6 first.']:
    txt(36,y,s_,10.5);y-=15
txt(W-36,22,'Blues are drawn brighter than the real glaze so you can tell them apart.',8.5,col='#777777',a='r')
c.save();print(tiles)
