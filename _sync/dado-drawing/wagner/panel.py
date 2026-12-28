from w import L,path
import cairosvg,cv2,numpy as np
GR,BG,LN,GT='#0b5a30','#b9b7ae','#efe8d6','#8f8a7c'
leaves=''.join(path(i[0]) for i in L if i[0] not in(40,41))
def art(cross,solid):
    # one half, mirrored; W = stem/bar width, chunkier than the original
    W=10
    top=['M136 129 L90 184','M83 165 C98 184 112 198 134 214']            # side branches, thickened
    arch=['M101 300 C108 312 124 303 142 297 C166 289 190 286 214 296']   # new stem for the loose arch
    outer='M158 336 C176 340 185 354 185 378 L185 424'
    if cross: inner='M187 256 C212 288 226 318 236 348 C246 378 251 420 253 474'
    else:     inner='M187 256 C212 288 226 318 232 348 C236 366 237 390 237 424'
    r=236.5
    x1=229 if cross else 237
    bars=[f'M185 379 H{x1} V424',f'M100 424 H{x1}',f'M100 419 V479', f'M95 474 H{r+(2 if cross else 5)}']
    if cross: pass
    else: bars.append('M237 420 V479')
    sq=lambda x,y,w,h,c:f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}" stroke="{LN}" stroke-width="2"/>'
    st=[(top,5),(arch,6),([outer],W),([inner],W)]
    def lay():
        o=''
        for ps,w in st+[(bars,W)]:
            for p in ps:o+=f'<path d="{p}" fill="none" stroke="{LN}" stroke-width="{w+4}" stroke-linejoin="miter"/>'
        for ps,w in st+[(bars,W)]:
            for p in ps:o+=f'<path d="{p}" fill="none" stroke="{GR}" stroke-width="{w}" stroke-linejoin="miter"/>'
        return o
    cx=(185+x1)/2
    blocks=sq(cx-12,389.5,24,24,solid)+''.join(sq(x,437,24,24,solid) for x in(114,152,190 if not cross else 190))
    half=f'<path d="{leaves}" fill="{GR}" stroke="{LN}" stroke-width="2.4" fill-rule="evenodd" stroke-linejoin="round"/>'+lay()+f'<path d="{leaves}" fill="{GR}" fill-rule="evenodd"/>'+blocks
    F=f'<rect x="7" y="7" width="478" height="478" fill="none" stroke="{GR}" stroke-width="14"/><rect x="15" y="15" width="462" height="462" fill="none" stroke="{LN}" stroke-width="2"/>'
    return f'<rect width="492" height="492" fill="{BG}"/>{half}<g transform="translate(492,0) scale(-1,1)">{half}</g>{F}'
def svg(a,joints=True):
    j=f'<path d="M246 0V492M0 246H492" stroke="{GT}" stroke-width="7"/>' if joints else ''
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-6 -6 504 504"><rect x="-6" y="-6" width="504" height="504" fill="{GT}"/>{a}{j}</svg>'
def ren(a,n):return cv2.imdecode(np.frombuffer(cairosvg.svg2png(bytestring=svg(a).encode(),output_width=n),np.uint8),1)
if __name__=='__main__':
    A=ren(art(True,GR),1000);B=ren(art(False,GR),1000);cv2.imwrite('ab.png',np.hstack([A,np.full((1000,30,3),255,np.uint8),B]))
