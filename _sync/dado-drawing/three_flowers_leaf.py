import cairosvg,re,cv2,numpy as np
s=open('leaf.svg').read();G,T='#68896c','#00574f';M=473.04;c=236.52
E1="M228.64 7.52C228.64 20.78 228.64 34.04 228.64 47.30C225.48 61.50 220.75 68.59 211.29 72.53C193.16 80.42 175.02 88.30 171.87 111.95C168.72 134.03 176.60 146.64 168.72 167.14C162.41 189.22 165.56 216.81 175.02 244.40C187.64 283.82 219.18 386.32 236.52 465.52"
nums=lambda d:[float(v) for v in re.findall(r'-?\d+\.?\d*',d)]
def seg(n):return [(n[0],n[1])]+[tuple(n[i:i+2]) for i in range(2,len(n),2)]
def path(p):return f'M{p[0][0]:.2f} {p[0][1]:.2f}'+''.join('C'+' '.join(f'{x:.2f} {y:.2f}' for x,y in p[i:i+3]) for i in range(1,len(p),3))
mir=lambda p:[(2*c-x,y) for x,y in p];flip=lambda p,a=M:[(x,a-y) for x,y in p]
# keep his lines, drop the old center leaf and its color shapes
base=re.sub(r'<path id="leaf_[^>]*/>','',s)
s1=seg(nums("M111.95 7.52C111.95 118.26 118.26 212.87 152.95 275.94C176.60 319.30 198.68 402.08 208.14 465.52"))
st=lambda w:f'stroke="#f7f4e6" stroke-width="{w}" fill="none" stroke-linecap="round" stroke-linejoin="round"'
def closed(l):r=mir(l)[::-1];return path(l)+'L'+path(r)[1:]+'Z'
hole=f'<path d="{closed(s1)}" fill="{T}"/>'
def tile(kind,w=2.6):
    x=hole
    if kind=='old':x+=f'<rect x="228.64" y="0" width="15.76" height="40" fill="{G}"/>'
    else:
        x+=f'<rect x="228.64" y="0" width="15.76" height="110" fill="{G}"/><path d="M228.64 7.5V110M244.4 7.5V110" {st(w)}/>'
    if kind=='old':L=seg(nums(E1));V=["M236.52 232.58C220.75 211.29 198.68 177.39 168.72 167.14","M236.52 323.24C220.75 299.59 201.04 260.17 175.02 244.40"];V=[seg(nums(v)) for v in V];R=(90.67,394.2)
    if kind=='flip':
        L=flip(seg(nums(E1)));V=[flip(seg(nums(v))) for v in("M236.52 232.58C220.75 211.29 198.68 177.39 168.72 167.14","M236.52 323.24C220.75 299.59 201.04 260.17 175.02 244.40")];R=(M-394.2,M-90.67)
        x+=f'<rect x="228.64" y="430" width="15.76" height="44" fill="{G}"/>'
    if kind=='new':
        L=[(236.52,52),(232,82),(180,104),(171.87,136),(168.5,148),(172,156),(168.72,167.14),(162.41,189.22),(165.56,216.81),(175.02,244.40),(187.64,283.82),(219.18,386.32),(236.52,465.52)]
        V=[seg(nums(v)) for v in("M236.52 232.58C220.75 211.29 198.68 177.39 168.72 167.14","M236.52 323.24C220.75 299.59 201.04 260.17 175.02 244.40")]+[[(236.52,158),(226,142),(212,123),(196,107.5)]];R=(80,394.2)
    x+=f'<path d="{closed(L)}" fill="{G}"/>'+f'<g {st(w)}>'+''.join(f'<path d="{path(v)}"/><path d="{path(mir(v))}"/>' for v in V)+f'<path d="M236.52 {R[0]}V{R[1]}"/><path d="{path(L)}"/><path d="{path(mir(L))}"/><path d="M7.5 7.5H465.5V465.5H7.5Z"/><path d="{path(s1)}"/><path d="{path(mir(s1))}"/></g>'
    t=base.replace('stroke="#fff" stroke-width="1"',f'stroke="#f7f4e6" stroke-width="{w}"');k=t.rindex('</svg>');k=t.index('</g>',t.index('RAISED_LINES'))+4
    return t[:k]+x+t[k:]
def png(t,n):cairosvg.svg2png(bytestring=t.encode(),write_to=n,output_width=700,output_height=700);return cv2.imread(n)
f=open('flower.svg').read().replace('stroke="#fff" stroke-width="1"','stroke="#f7f4e6" stroke-width="2.6"')
F=png(f,'f.png')
if __name__=='__main__':
    g=np.full((20,700,3),(200,216,222),np.uint8);o=[]
    for k in('old','flip','new'):open(k+'.svg','w').write(tile(k));o.append(np.vstack([F,g,png(tile(k),k+'.png')]))
    sp=np.full((1420,40,3),255,np.uint8);im=np.hstack([o[0],sp,o[1],sp,o[2]]);im=cv2.copyMakeBorder(im,64,0,0,0,cv2.BORDER_CONSTANT,value=(255,)*3)
    for i,t in enumerate(('Now','A: turned 180 degrees','B: point at the top, stem behind')):cv2.putText(im,t,(i*740+6,44),cv2.FONT_HERSHEY_SIMPLEX,1.15,(34,34,34),3,cv2.LINE_AA)
    cv2.imwrite('/mnt/user-data/outputs/three-flowers-leaf-turned.jpg',cv2.resize(im,None,fx=.8,fy=.8,interpolation=cv2.INTER_AREA),[1,92])
