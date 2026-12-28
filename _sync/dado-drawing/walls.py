# Builds "On the wall" and "Field tile to go with it" on each design page from tiles/dados.html
import re,cv2,numpy as np,kitchen as k
R='/home/claude/cane-creek-website/';I=R+'img/';d=open(R+'tiles/dados.html').read()
D={}
for m in re.finditer(r'    <div class="product dado" id="([^"]+)">(.*?)\n    </div>',d,re.S):
    b=m.group(2);D[m.group(1)]=dict(img=re.search(r'<img src="([^"]+)" alt="([^"]*)"',b).groups(),h=re.search(r'<h3>(.*?)</h3>',b).group(1),p=re.search(r'<p>(.*?)</p>',b).group(1),s=[x for x in re.findall(r'<dt>(.*?)</dt><dd>(.*?)</dd>',b) if x[0]!='Art tile'])
def top(f):
    g=cv2.imread(R+f[3:]).astype(int);bg=g[5,800];r=np.abs(g-bg).max(2).mean(1);return int(np.argmax(r>18))
def med(f,y0,y1):
    g=cv2.imread(I+f);v=np.median(g[y0:y1].reshape(-1,3),0);return '#%02x%02x%02x'%tuple(int(x) for x in v[::-1])
t=top('../img/dado-three-flowers.jpg');q=top('../img/dado-dogwood-leaves.jpg');print(t,q)
C=dict(green='#0b5a30',blue='#16384a',corn='#c29a35',brown='#4a2814',olive=med('dado-three-flowers.jpg',t+15,t+50),sage=med('dado-three-flowers.jpg',1130,1210),teal=med('dado-three-flowers.jpg',1400,1500),putty=med('dado-dogwood-leaves.jpg',1130,1210),cream=med('dado-dogwood-leaves.jpg',1400,1500));print(C)
def sw(fn,col,h):
    k.P=64;n=int(12.375*64);A=np.ones((n,n,3),np.float32)*k.hx('#6f7770' if col in('green','blue') else '#a89c84');step=(12.375)/(12//h)
    for r in range(12//h):
        for c in range(-1,3):
            T=k.tileimg(6,step-.1875,C[col],.02);x=int((c*6.1875+(3.09 if r%2 and h<6 else 0)+.09)*64);y=int((r*step+.09)*64);a,b=max(0,x),min(n,x+T.shape[1])
            if b>a:hh=min(T.shape[0],n-y);A[y:y+hh,a:b]=T[:hh,a-x:b-x]
    cv2.imwrite(I+fn,np.clip(A,0,255).astype(np.uint8),[1,90])
def f(col,h):
    n=f'field-{col}-{h}x6.jpg';sw(n,col,h);return n
w=cv2.imread(I+'thistle-band.jpg')[92:885];cv2.imwrite(I+'thistle-bathroom.jpg',w,[1,91])
DR=' · design rendering'
P={'circle-rose':([('circle-rose','Dado','Dado')],[('Cream','3×6 field tile','field-cream.jpg'),('Corn yellow base','6×6 base tile'+DR,f('corn',6)),('Corn yellow cap','2×6 cap'+DR,f('corn',2))]),
'geometric':([('geometric','Amber and green','Dado in amber and green'),('geometric-corn','Corn yellow and blue','Dado in corn yellow and blue')],[('Dark green','3×6 field tile'+DR,f('green',3)),('Dark blue','3×6 field tile'+DR,f('blue',3)),('Green base','6×6 base tile'+DR,f('green',6))]),
'thistle':([('bath','Bathroom','Bathroom'),('thistle','Dado','Dado')],[('Cream','3×6 field tile','field-cream.jpg'),('Dark brown base','6×6 base tile'+DR,f('brown',6)),('Dark brown cap','2×6 cap'+DR,f('brown',2))]),
'poppy':([('panel','Tall panels','Tall panels'),('green','Green field','Band with green field'),('cream','Cream field','Band with cream field')],[('Dark green','3×6 field tile'+DR,'field-green-3x6.jpg'),('Cream','3×6 field tile','field-cream.jpg'),('Corn yellow liner','1×6 liner'+DR,'field-liner-gold.jpg')]),
'dogwood':([('dogwood','Tall frames','Tall frames'),('dogwood-leaves','Flower and leaf','Flower and leaf'),('dogwood-checkerboard','Checkerboard','Checkerboard')],[('Putty','3×6 field tile'+DR,f('putty',3)),('Dark green','6×6 tile'+DR,'field-green-6x6.jpg'),('Cream base','6×6 base tile'+DR,f('cream',6))]),
'three-flowers':([('three-flowers','Dado','Dado')],[('Sage','3×6 field tile'+DR,f('sage',3)),('Teal base','6×6 base tile'+DR,f('teal',6)),('Olive cap','2×6 cap'+DR,f('olive',2))])}
D['bath']=dict(img=('../img/thistle-bathroom.jpg','Glazed thistle tiles set as a band between rows of cream subway tile in a bathroom'),h='',p='The two Thistle tiles as a border band in a bathroom, with our cream field tile above and below. Photographed before grouting.',s=[('Band','One row of 6 × 6 in art tile'),('Field','Cream 3×6 field tile')])
for n,(walls,fields) in P.items():
    s=open(R+f'tiles/{n}.html').read()
    s=re.sub(r'<button data-src="../img/dado-[^"]+">.*?</button>','',s)
    s=re.sub(r'        <p class="render-note" style="margin:18px 0"><a href="dados.*?</p>\n','',s)
    s=s.replace('<section class="alt">\n  <div class="wrap">\n    <h2>The set</h2>','<section>\n  <div class="wrap">\n    <h2>The set</h2>')
    s=re.sub(r' See them on a wall in our <a href="dados.html.*?</a>\.','',s)
    L='        <div class="wall-links">\n'+''.join(f'          <a href="#wall-{i}"><img src="{D[i]["img"][0]}" alt=""><span>{a} ↓</span></a>\n' for i,a,_ in walls)+'        </div>\n'
    b='        <a class="btn" href="../index.html#contact">Enquire about this tile</a>';assert s.count(b)==1;s=s.replace(b,L+b)
    note='Drawings are design renderings, to scale.' if n=='thistle' else 'These are design renderings, drawn to scale.'
    W=f'\n<section class="alt" id="walls">\n  <div class="wrap">\n    <h2>On the wall</h2>\n    <p class="render-note">{note} Every installation is made to order and can be fitted to your room.</p>\n'
    for i,_,h in walls:
        x=D[i];st=''
        if i!='bath':
            H=min(1600,1600-top(x['img'][0])+70);st=f' style="aspect-ratio:1600/{H}"'
        W+=f'''    <div class="product dado" id="wall-{i}">
      <img src="{x['img'][0]}" alt="{x['img'][1]}" loading="lazy"{st}>
      <div>
        <h3>{h}</h3>
        <p>{x['p']}</p>
        <dl class="specs">{''.join(f'<div><dt>{a}</dt><dd>{c}</dd></div>' for a,c in x['s'])}</dl>
        <a class="btn" href="../index.html#contact">Enquire about this layout</a>
      </div>
    </div>
'''
    W+='  </div>\n</section>\n\n<section id="field">\n  <div class="wrap">\n    <h2>Field tile to go with it</h2>\n    <div class="grid">\n'
    for a,c,g in fields:W+=f'      <a class="card" href="field-tile.html#sizes"><div class="img"><img src="../img/{g}" alt="{a} field tile" loading="lazy"></div><h3>{a}</h3><div class="sub">{c}</div></a>\n'
    W+='    </div>\n  </div>\n</section>\n'
    z=s.index('\n<footer');s=s[:z]+W+s[z:];open(R+f'tiles/{n}.html','w').write(s)
