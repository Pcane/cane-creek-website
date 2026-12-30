import re,math,json
s=open('src.svg').read()
def parse(d):
    t=re.findall(r'[A-Za-z]|-?\d*\.?\d+(?:e-?\d+)?',d);i=0;p=None;S=[];c=None;st=None
    while i<len(t):
        if t[i].isalpha(): c=t[i];i+=1
        if c=='Z':
            if math.dist(p,st)>.01:S.append(('L',p,st))
            p=st;continue
        f=lambda k:[(float(t[i+2*j]),float(t[i+2*j+1])) for j in range(k)]
        if c=='M':p=st=f(1)[0];i+=2;c='L'
        elif c=='L':q=f(1)[0];i+=2;S.append(('L',p,q)) if math.dist(p,q)>.01 else 0;p=q
        elif c=='C':a,b,q=f(3);i+=6;S.append(('C',p,a,b,q));p=q
        else: raise Exception(c)
    return S
def tan(seg,end):
    P=seg[1:] if not end else seg[1:][::-1]
    for q in P[1:]:
        if math.dist(P[0],q)>.02:
            a=math.atan2(q[1]-P[0][1],q[0]-P[0][0]);return a if not end else a+math.pi
    return 0
def turn(a,b):
    d=math.degrees(tan(b,0)-tan(a,1));return (d+180)%360-180
shapes={m[1]:parse(m[2]) for m in re.finditer(r"<path id=\"([^\"]+)\"[^>]*? d=\"([^\"]+)\"",s) if m[1]!="tile_edge_strip"}
if __name__=='__main__':
    for n,S in shapes.items():
        if n.startswith(('leaf','stem','petal','flower')):
            k=[(turn(S[i-1],S[i]),S[i][1],S[i][0]) for i in range(len(S))]
            print(n,len(S),'corners',[(round(a),tuple(round(v) for v in p)) for a,p,_ in k if abs(a)>25],'kinks',[(round(a),tuple(round(v) for v in p)) for a,p,_ in k if 3<abs(a)<=25],'short',sum(math.dist(x[1],x[-1])<4 for x in S))
