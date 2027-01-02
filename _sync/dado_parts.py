"""Parts lists for every dado. Edit the rows here, then run from the repo root: python3 _sync/dado_parts.py
It rewrites the list and the height in both places each dado appears (Dados page and its tile page).
Each line: tile, size, rows high. Listed top to bottom. 10 feet of wall takes 20 tiles to a row (6 in tile + 3/16 in joint)."""
import re, html
PER = 20; J = 3/16
D = {
 # id on dados.html: (tile page, id there, lines)
 'green': ('poppy','wall-green',[('Dark green cap','2 × 6',1),('Poppy','6 × 6',1),('Dark green field','3 × 6',8),('Dark blue base','6 × 6',1)]),
 'cream': ('poppy','wall-cream',[('Dark green cap','2 × 6',1),('Poppy','6 × 6',1),('Corn yellow liner','1 × 6',1),('Cream field','3 × 6',8),('Dark green base','6 × 6',1)]),
 'panel': ('poppy','wall-panel',[('Dark green cap','2 × 6',1),('Poppy','6 × 6',1),('Blue center line','6 × 6',3),('Poppy leaf','6 × 6',1),('Dark green base','6 × 6',1)]),
 'leaf-flower': ('leaf-flower','dado',[('Dark green cap','2 × 6',1),('Leaf & Flower','6 × 6',2),('Blue field, in two blues','3 × 6',4),('Dark green base','6 × 6',1)]),
 'thistle': ('thistle','wall-thistle',[('Dark brown cap','2 × 6',1),('Thistle, upright','6 × 6',.5),('Thistle, bending','6 × 6',.5),('Cream field','3 × 6',6),('Dark brown base','6 × 6',1)]),
 'circle-rose': ('circle-rose','wall-circle-rose',[('Corn yellow cap','2 × 6',1),('Circle Rose','6 × 6',1),('Cream field','3 × 6',6),('Corn yellow base','6 × 6',1)]),
 'geometric': ('geometric','wall-geometric',[('Slate cap','2 × 6',1),('Geometric, slate and rust','6 × 6',1),('Slate liner','1 × 6',1),('Slate field','3 × 6',6),('Slate base','6 × 6',1)]),
 'geometric-oatmeal': ('geometric','wall-geometric-oatmeal',[('Slate cap','2 × 6',1),('Geometric, slate and rust','6 × 6',1),('Brown liner','1 × 6',2),('Oatmeal field','3 × 6',6),('Slate base','6 × 6',1)]),
 'three-flowers': ('three-flowers','wall-three-flowers',[('Olive cap','2 × 6',1),('Three Flowers','6 × 6',1),('Three Flowers leaf','6 × 6',1),('Flower center','2 × 2',1),('Teal band pieces','2 × 1 13/16',(2,)),('Sage field','3 × 6',4),('Teal base','6 × 6',1)]),
 'dogwood': ('dogwood','wall-dogwood',[('Cream cap','2 × 6',1),('Dogwood','6 × 6',1),('Frame end','6 × 6',2),('Frame middle','6 × 6',1),('Green liner','1 × 6',1),('Cream base','6 × 6',1)]),
 'dogwood-leaves': ('dogwood','wall-dogwood-leaves',[('Cream cap','2 × 6',1),('Dogwood','6 × 6',1),('Dogwood leaf','6 × 6',1),('Green liner','1 × 6',1),('Putty field','3 × 6',4),('Cream base','6 × 6',1)]),
 'dogwood-checkerboard': ('dogwood','wall-dogwood-checkerboard',[('Dogwood','6 × 6',1),('Green','6 × 6',1),('Putty field','3 × 6',4),('Cream base','6 × 6',1)]),
 'vienna-leaf': ('vienna-leaf','wall-vienna-leaf',[('Dark green cap','2 × 6',1),('Upper leaf, left and right','6 × 6',1),('Lower leaf, left and right','6 × 6',1),('Trunk, left and right','6 × 6',2),('Base, left and right','6 × 6',1)]),
 'jonquil': ('jonquil','wall-jonquil',[('Green cap','2 × 6',1),('Jonquil','6 × 6',1),('Blue liner','1 × 6',1),('Gold field','3 × 6',6),('Green base','6 × 6',1)]),
 'compass-flower': ('compass-flower','wall-compass-flower',[('Dark green cap','2 × 6',1),('Compass Flower','6 × 6',1),('Gold liner','1 × 6',3),('Tan field','3 × 6',6),('Dark green base','3 × 6',1)]),
}
def height(lines):  # a tuple means "this many per tile, sharing another row", so it adds no height
    return sum((int(s[0])+J)*n for _,s,n in lines if not isinstance(n,tuple)) - J
def table(lines):
    r = ''.join(f'<tr><td>{html.escape(t)}</td><td>{s} in</td><td>{int(PER*(n[0] if isinstance(n,tuple) else n))}</td></tr>' for t,s,n in lines)
    return ('<!--parts--><div class="need"><table class="parts"><caption>What you need for 10 feet of wall</caption><thead><tr><th>Tile</th><th>Size</th><th>Tiles</th></tr></thead><tbody>'
            + r + '</tbody></table><p class="parts-note">These counts include no extras. Order about 15% more for cuts, breakage and repairs.</p></div><!--/parts-->')
if __name__ == '__main__':
    for k,(pg,wid,lines) in D.items():
        for f,i in (('dados',k),(pg,wid)):
            p=f'tiles/{f}.html'; s=open(p).read(); a=re.search(rf'<div class="product dado[^"]*" id="{i}">',s).start(); m=re.compile(r'<div class="product dado|</section>').search(s,a+10); b=s[a:m.start()]
            b=re.sub(r'<!--parts-->.*?<!--/parts-->\s*','',b,flags=re.S)
            b=re.sub(r'<div><dt>Tiles</dt><dd>.*?</dd></div>','',b,count=1)
            said=re.search(r'About (\d+)(½?) in, as drawn',b); said=int(said[1])+(.5 if said[2] else 0); h=height(lines)
            if abs(said-h)>.6: print('HEIGHT CHANGED',f,i,'page',said,'rows',round(h,2)); n=round(h*2)/2; b=re.sub(r'About \d+½? in, as drawn',f'About {int(n)}{"½" if n%1 else ""} in, as drawn',b)
            if f=='dados': j=b.index('</dl>')+5; b=b[:j]+'\n        '+table(lines)+b[j:]
            else: j=re.search(r'      </div>\s*</div>',b).start()+13; b=b[:j]+'      '+table(lines)+'\n'+b[j:]
            s=s[:a]+b+s[m.start():]; open(p,'w').write(s)
        print(k,round(height(lines),2))
