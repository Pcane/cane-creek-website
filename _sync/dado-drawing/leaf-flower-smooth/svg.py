import json,re,subprocess,numpy as np
from shapely.geometry import Polygon,box,LineString,MultiPolygon,Point
from shapely.ops import unary_union
from an import shapes
from blib import P2,poly,cc,rc,out
def d(n):
    S=out[n];s='M%.3f,%.3f'%tuple(S[0][0])
    for q in S:s+=('L%.3f,%.3f'%tuple(q[1]) if len(q)==2 else 'C%.3f,%.3f %.3f,%.3f %.3f,%.3f'%tuple(np.ravel(q[1:])))
    return s+'Z'
G={n:Polygon(P2(n)).buffer(0) for n in out};disc=Point(cc).buffer(rc)
allg=unary_union(list(G.values())+[disc])
frame=box(10.805,10.805,462.245,462.245)
free=frame.difference(allg)
old={n:Polygon(poly(n)).buffer(0) for n in shapes if n.startswith('space')}
src=open('src.svg').read()
reg=[g for g in getattr(free,'geoms',[free])]
print('spaces',len(reg),[round(g.area/5184,3) for g in reg])
sp='';k=0
for g in reg:
    if g.area<3:print('sliver',g.centroid,g.area);
    o=max(old,key=lambda n:old[n].intersection(g).area);dark='dark' in o;k+=1
    q=g.buffer(1.2).intersection(frame).simplify(.15)
    q=max(getattr(q,'geoms',[q]),key=lambda z:z.area)
    sp+=f'<path id="space_{k}_{"dark" if dark else "light"}_blue" fill="{"#2e3192" if dark else "#7ea196"}" d="M'+'L'.join('%.2f,%.2f'%c for c in q.exterior.coords[:-1])+'Z"/>\n'
LW='stroke="#231f20" stroke-width="2.448" stroke-linejoin="round"' # .034" groove
def grp(id,ns,f):return f'<g id="{id}" fill="{f}" {LW}>\n'+''.join(f'<path id="{n}" d="{d(n)}"/>\n' for n in ns)+'</g>\n'
pet=['NW','SW','NE','SE','N','E','S','W']
def svg(line=LW,col=1):
    s='<?xml version="1.0" encoding="UTF-8"?>\n<svg xmlns="http://www.w3.org/2000/svg" width="6.57in" height="6.57in" viewBox="0 0 473.04 473.04">\n'
    s+='<g id="Tile_edge"><rect width="473.04" height="473.04" fill="#c2b59b"/></g>\n<g id="Blue_spaces">\n'+sp+'</g>\n'
    s+=f'<g id="Border_line"><rect x="10.805" y="10.805" width="451.44" height="451.44" fill="none" {LW}/></g>\n'
    s+=grp('Small_leaves',[f'leaflet_{i}' for i in range(1,9)],'#8d9748')+grp('Stems',[f'stem_{i}' for i in range(1,9)],'#8d9748')
    s+=grp('Lily_pads',[f'pad_{i}' for i in range(1,5)],'#8d9748')+grp('Petals',['petal_'+i for i in pet],'#8d9748')
    s+=f'<g id="Flower_center"><circle cx="{cc[0]:.3f}" cy="{cc[1]:.3f}" r="{rc}" fill="#bf8e25" {LW}/></g>\n</svg>\n'
    return s
open('leaf_flower_v6_smooth_EDIT.svg','w').write(svg())
w=svg().replace('#231f20','#efe6d2').replace('#8d9748','#4b5f2c').replace('#2e3192','#232f5c').replace('#7ea196','#38606f').replace('#bf8e25','#c08a26').replace('#c2b59b','#e6dcc4')
open('w.svg','w').write(w)
subprocess.run('rsvg-convert -w 1500 w.svg -o w.png; rsvg-convert -w 1500 leaf_flower_v6_smooth_EDIT.svg -o e.png',shell=True,check=True)
print('points',sum(len(v) for v in out.values()))
