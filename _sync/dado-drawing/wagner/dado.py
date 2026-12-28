import w,cairosvg,cv2,numpy as np
from w import L,l,K
GR,BG,LN,GT,AU='#0b5a30','#bdbaaf','#efe8d6','#8f8a7c','#c29a35'
def path(i):
    q=(l==i).astype(np.uint8);d=''
    for c in cv2.findContours(q,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE)[0]:
        if len(c)>=60:d+='M'+' L'.join(f'{x-10:.2f} {y+4:.2f}' for x,y in (c[:,0].astype(float)/K)[::6])+'Z '
    return d
leaves=''.join(path(i[0]) for i in L if i[0] not in(40,41))
T=242.2;J=7.6;P=T+J   # 6 in tile, 3/16 grout
def lines(S):return ''.join(f'<path d="{p}" fill="none" stroke="{LN}" stroke-width="{a+4.5}"/>' for p,a in S)+''.join(f'<path d="{p}" fill="none" stroke="{GR}" stroke-width="{a}" stroke-linecap="{"round" if a<10 or p.startswith("M146") else "butt"}"/>' for p,a in S)
def sq(cx,cy,a,c):return f'<rect x="{cx-a/2}" y="{cy-a/2}" width="{a}" height="{a}" fill="{c}" stroke="{LN}" stroke-width="2.6"/>'
def half(rows,au):
    B=(2+rows)*P;Q=B+150;W=10   # B = top of base row
    S=[('M157 143 L107 195',6),('M80 167 C87 181 98 196 137 228',6),('M110 312 C124 327 152 308 207 316',7),
       (f'M146 366 C174 360 196 378 196 420 V{B+70}',W),(f'M170 256 C200 298 222 345 228 395 C230 420 230 440 230 470 V{Q}',W),
       (f'M230 {B+70} H146 V{Q}',W)]
    o=f'<path d="{leaves}" fill="{GR}" stroke="{LN}" stroke-width="2.6" fill-rule="evenodd" stroke-linejoin="round"/>'+lines(S)+f'<path d="{leaves}" fill="{GR}" fill-rule="evenodd"/>'
    o+=sq(188,B+111,42,au)
    o+=lines([(f'M-2 {Q} H246',W+2)])+f'<rect x="-2" y="{B+T-12}" width="250" height="14" fill="{GR}"/><rect x="-2" y="{B+T-14.5}" width="250" height="2.6" fill="{LN}"/>'
    for x in(146,230):o+=f'<rect x="{x-5}" y="{Q-10}" width="10" height="8" fill="{GR}"/>'
    return o+''.join(sq(x,B+193,44,au) for x in(38,121,204))
def dado(rows=2,au=AU,rep=4,cap=81,above=430,floor=60,Z=1):
    H=(3+rows)*P;WW=rep*2*P;y0=above+cap+J
    s=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WW} {y0+H+floor}"><rect width="{WW}" height="{y0+H+floor}" fill="#efe8da"/><rect y="{above}" width="{WW}" height="{cap+J+H}" fill="{GT}"/>'
    s+=''.join(f'<rect x="{i*P+J/2}" y="{above}" width="{T}" height="{cap}" fill="{GR}"/>' for i in range(rep*2))
    s+=f'<rect y="{y0}" width="{WW}" height="{H-J}" fill="{BG}"/>'
    h=half(rows,au)
    for r in range(rep):
        x=r*2*P;s+=f'<g transform="translate({x+J/2},{y0})">{h}</g><g transform="translate({x+2*P-J/2},{y0}) scale(-1,1)">{h}</g>'
    s+=''.join(f'<rect x="{i*P-J/2}" y="{y0}" width="{J}" height="{H}" fill="{GT}"/>' for i in range(rep*2+1))+''.join(f'<rect y="{y0+j*P-J}" width="{WW}" height="{J}" fill="{GT}"/>' for j in range(4+rows))
    s+=f'<rect y="{y0+H-J+2}" width="{WW}" height="{floor+20}" fill="#7a5233"/></svg>'
    im=cv2.imdecode(np.frombuffer(cairosvg.svg2png(bytestring=s.encode(),scale=Z),np.uint8),1).astype(np.float32)
    rng=np.random.default_rng(3)
    def shade(x,y,w,h):
        a,b,c,d=int(x*Z),int((x+w)*Z),int(y*Z),int((y+h)*Z);yy,xx=np.mgrid[0:d-c,0:b-a].astype(np.float32);e=np.minimum(np.minimum(xx,b-a-1-xx),np.minimum(yy,d-c-1-yy))
        n=cv2.resize(rng.normal(0,1,(5,5)).astype(np.float32),(b-a,d-c),interpolation=cv2.INTER_CUBIC)
        im[c:d,a:b]*=((1+rng.normal(0,.02)+.012*n)*(.86+.14*np.clip(e/6/Z,0,1)))[...,None]
    for i in range(rep*2):
        shade(i*P+J/2,above,T,cap)
        for j in range(3+rows):shade(i*P+J/2,y0+j*P,T,T)
    return np.clip(im,0,255).astype(np.uint8),(cap+J+H)/40.37
if __name__=='__main__':
    a,h=dado();print(a.shape,h);cv2.imwrite('/mnt/user-data/outputs/wagner-leaves-dado.jpg',a,[1,91])
