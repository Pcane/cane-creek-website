import cairosvg,cv2,numpy as np
from w import L,l,K
GR,BG,LN,GT,AU='#0b5a30','#bdbaaf','#efe8d6','#8f8a7c','#c29a35'
U=40.37;T=6*U;J=.1875*U;P=T+J
DROP={40,41,8,23,26,27,29,33,35}
def path(i):
    dy=4+(24 if i in(34,39,43) else 14 if i in(45,47,50,51,54,57,58) else 0);q=(l==i).astype(np.uint8);d=''
    for c in cv2.findContours(q,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE)[0]:
        if len(c)>=60:d+='M'+' L'.join(f'{x-10:.2f} {y+dy:.2f}' for x,y in (c[:,0].astype(float)/K)[::6])+'Z '
    return d
leaves=''.join(path(i[0]) for i in L if i[0] not in DROP)
S=[('M157 143 C140 163 124 178 116 206',7),('M80 167 C92 196 128 214 160 250 C196 292 226 370 234 500',11),('M112 327 C130 333 160 319 203 322',8),('M152 375 C182 374 204 398 230 462',10)]
stem=''.join(f'<path d="{p}" fill="none" stroke="{LN}" stroke-width="{a+5}"/>' for p,a in S)+f'<path d="M214 500 C222 476 226 450 226 425 C234 415 240 392 247 350 L260 350 V500Z" fill="{GR}" stroke="{LN}" stroke-width="2.6"/>'+''.join(f'<path d="{p}" fill="none" stroke="{GR}" stroke-width="{a}"/>' for p,a in S)
half=f'<path d="{leaves}" fill="{GR}" stroke="{LN}" stroke-width="2.6" fill-rule="evenodd" stroke-linejoin="round"/>'+stem+f'<path d="{leaves}" fill="{GR}" fill-rule="evenodd"/><path d="M100 188 L122 178 L122 206Z" fill="{GR}"/>'
def dado(rep=4,above=430,floor=60,ground=BG):
    WW=rep*2*P;pcs=[];y=above
    def row(h,xs,col):      # plain tile: (x, w) in inches from the left of a repeat
        for r in range(rep+1):
            for (x,w),c in zip(xs,col if isinstance(col,list) else [col]*len(xs)):pcs.append((r*2*P+x*U,y,w*U,h*U,c))
    g=.1875;R=12.375
    row(2,[(g/2,6),(g*1.5+6,6)],GR);y+=2*U+J;yc=y;y+=2*P
    c=R/2;t=1.0;gw=(R-t-3*g)/2
    for k in range(2):
        row(6,[(g/2,gw),(c-t/2,t),(c+t/2+g,gw)],[ground,GR,ground]);y+=P
    b=1.875;rest=(R-t-2*b-5*g)/2
    row(b,[(g/2,rest),(g*1.5+rest,b),(c-t/2,t),(c+t/2+g,b),(c+t/2+2*g+b,rest)],[ground,AU,GR,AU,ground]);y+=b*U+J
    row(1,[(g/2,6),(g*1.5+6,6)],GR);y+=U+J
    row(b,[(g/2+i*(b+g),b) for i in range(6)],[AU,ground]*3);y+=b*U+J
    row(2,[(g/2,6),(g*1.5+6,6)],GR);y+=2*U+J
    H=y;s=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WW} {H+floor}"><rect width="{WW}" height="{H+floor}" fill="#efe8da"/><rect y="{above}" width="{WW}" height="{H-above}" fill="{GT}"/>'
    s+=f'<rect y="{yc}" width="{WW}" height="{2*P-J}" fill="{ground}"/>'
    for r in range(rep):
        x=r*2*P;s+=f'<svg x="{x+J/2}" y="{yc}" width="{T}" height="{2*P-J}" viewBox="0 0 {T} {2*P-J}">{half}</svg><g transform="translate({x+2*P-J/2},{yc}) scale(-1,1)"><svg width="{T}" height="{2*P-J}" viewBox="0 0 {T} {2*P-J}">{half}</svg></g>'
    s+=''.join(f'<rect x="{i*P-J/2}" y="{yc}" width="{J}" height="{2*P}" fill="{GT}"/>' for i in range(rep*2+1))+f'<rect y="{yc+T}" width="{WW}" height="{J}" fill="{GT}"/>'
    s+=''.join(f'<rect x="{x}" y="{a}" width="{w}" height="{h}" fill="{c}"/>' for x,a,w,h,c in pcs)+f'<rect y="{H-J+2}" width="{WW}" height="{floor+20}" fill="#7a5233"/></svg>'
    im=cv2.imdecode(np.frombuffer(cairosvg.svg2png(bytestring=s.encode()),np.uint8),1).astype(np.float32);rng=np.random.default_rng(4)
    for x,a,w,h,_ in pcs+[(i*P+J/2,yc+j*P,T,T,0) for i in range(rep*2) for j in(0,1)]:
        x0,x1,y0,y1=max(0,int(x)),min(im.shape[1],int(x+w)),int(a),int(a+h)
        if x1-x0<4:continue
        yy,xx=np.mgrid[0:y1-y0,0:x1-x0].astype(np.float32);e=np.minimum(np.minimum(xx,x1-x0-1-xx),np.minimum(yy,y1-y0-1-yy));n=cv2.resize(rng.normal(0,1,(5,5)).astype(np.float32),(x1-x0,y1-y0),interpolation=cv2.INTER_CUBIC)
        im[y0:y1,x0:x1]*=((1+rng.normal(0,.02)+.012*n)*(.86+.14*np.clip(e/6,0,1)))[...,None]
    print('height in',(H-J-above)/U);return np.clip(im,0,255).astype(np.uint8)
if __name__=='__main__':cv2.imwrite('d4.jpg',dado(),[1,91])
