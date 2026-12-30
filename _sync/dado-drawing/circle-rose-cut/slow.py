import re,os,math
os.makedirs('thinslow',exist_ok=True)
O='/mnt/user-data/outputs/Circle Rose thin SLOW/';os.makedirs(O,exist_ok=True)
ZM=6.
CUT={'1':30,'2':30,'3':18,'4':18};TR=40
def conv(src,cut):
    out=[];m=None;F=None;em=eF=None;pos=[0,0,.3];pts=[]
    for l in open(src).read().split('\n'):
        l=l.strip()
        if not l: continue
        if re.fullmatch(r'G17|G20|G90|M5|M2|S18000M3',l): out.append(l);continue
        g=re.search(r'G([01])(?!\d)',l)
        if g:m=int(g[1])
        f=re.search(r'F([\d.]+)',l)
        if f:F=float(f[1])
        d=dict(re.findall(r'([XYZ])(-?[\d.]+)',l))
        if not d:continue
        q=[float(d.get(c,v)) for c,v in zip('XYZ',pos)]
        side=q[:2]!=pos[:2]; vert=abs(q[2]-pos[2])>1e-9
        if m==0 and side:
            assert not vert,(l,pos); mm,ff=1,TR
        elif m==0: mm,ff=1,ZM
        else: mm,ff=1,(min(F,cut) if F>25 or F==18 else F)
        dd=math.dist(q,pos); dz=abs(q[2]-pos[2])
        if dd and dz/dd*ff>ZM: ff=max(math.floor(ZM/(dz/dd)*2)/2,ZM)
        s=''
        if mm!=em: s+=f'G{mm}'
        s+=''.join(c+d[c] for c in 'XYZ' if c in d)
        if mm==1 and (ff!=eF or em==0): s+=f'F{ff:g}'; eF=ff
        em=mm; out.append(s); pts.append((mm,*q)); pos=q
    return out,pts
for n in sorted(os.listdir('thin')):
    if not n.endswith('.gcode'):continue
    out,pts=conv('thin/'+n,CUT[n[0]])
    t='\n'.join(out)+'\n';open('thinslow/'+n,'w').write(t);open(O+'ROSE SLOW '+n,'w').write(t)
    # position lists must match the original
    from base import parse
    a=[tuple(round(v,4) for v in p[1:]) for p in parse('thin/'+n)];b=[tuple(round(v,4) for v in p[1:]) for p in parse('thinslow/'+n)]
    side0=sum(1 for i in range(1,len(pts)) if pts[i][0]==0 and pts[i][1:3]!=pts[i-1][1:3])
    print(n,'same path',a==b,len(a),len(b),'fast sideways moves left',side0)
    # check vertical speed on every move
    w=0;F=None;p0=[0,0,.3]
    for l in out:
        f=re.search(r'F([\d.]+)',l);F=float(f[1]) if f else F
        d=dict(re.findall(r'([XYZ])(-?[\d.]+)',l))
        if d:
            q=[float(d.get(c,v)) for c,v in zip('XYZ',p0)];D=math.dist(q,p0)
            if D:w=max(w,abs(q[2]-p0[2])/D*F)
            p0=q
    print('  fastest Z',round(w,3),'G0 left',sum('G0' in l for l in out),'top F',max(float(x) for x in re.findall(r'F([\d.]+)',t)),'lines',len(out))
