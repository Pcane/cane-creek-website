import re,math,numpy as np
D="/mnt/user-data/outputs/Test pocket raised line/"
S=.25
def head(t,m):return [f"({t})","(ZERO: X0 Y0 block center, Z0 on the faced top, this bit)",f"(BIT: SpeTool M02002. Router ON by hand first. About {m} min)","G20 G90 G54 G17 G94",f"G1 Z{S:.4f} F6"]
def tail():return [f"G1 Z{S:.4f} F6","G1 X0.0000 Y0.0000 F40","M5","M2"]
def raster(z,h,n,f):
    o=[f"G1 X{-h:.4f} Y{-h:.4f} F40",f"G1 Z{z:.4f} F6"];s=1
    for i in range(n+1):
        y=-h+2*h*i/n
        if i:o.append(f"G1 Y{y:.4f} F{f}")
        o.append(f"G1 X{s*h:.4f} F{f}");s=-s
    return o+[f"G1 Z{S:.4f} F6"]
def ring(z,h,f):return [f"G1 X{h:.4f} Y{-h:.4f} F{f}",f"G1 X{h:.4f} Y{h:.4f} F{f}",f"G1 X{-h:.4f} Y{h:.4f} F{f}",f"G1 X{-h:.4f} Y{-h:.4f} F{f}"]
a=[]
for z in(-.109,-.218,-.327,-.435):
    a+=[f"(layer {z:.3f})"]+raster(z,3.16,64,30)
b=["(walls)"]
for z in(-.109,-.218,-.327,-.435):
    b+=[f"G1 X-3.1000 Y-3.1000 F40",f"G1 Z{z:.4f} F6","G1 X-3.2360 Y-3.2360 F30"]+ring(z,3.236,30)+["G1 X-3.1000 Y-3.1000 F30"]
b+=[f"G1 Z{S:.4f} F6","(floor)"]
r=raster(-.445,3.236,260,40); b+=r[:-1]
last=[l for l in r if 'X' in l][-1]
# final lap round the edge from wherever the raster stopped
b+=["(last lap)","G1 X-3.2360 F30","G1 Y-3.2360 F30"]+ring(-.445,3.236,30)
def run(L):
    p=[0,0,S];f=6;t=0;out=[]
    for l in L:
        l=re.sub(r'\(.*?\)','',l)
        if not l.startswith('G1'):continue
        q=p[:]
        for i,c in enumerate('XYZ'):
            m=re.search(c+r'(-?[\d.]+)',l)
            if m:q[i]=float(m[1])
        m=re.search(r'F(\d+)',l); f=float(m[1]) if m else f
        t+=math.dist(p,q)/f; out.append((p,q,f)); p=q
    return t,out
N=0.02;ax=np.arange(-3.6,3.6+N/2,N);X,Y=np.meshgrid(ax,ax);H=np.zeros_like(X)
for name,body in(("POCKET 1 rough M02002",a),("POCKET 2 finish M02002",b)):
    t,_=run(head('',0)+body+tail()); L=head(f"{name}. 6.72 square, 0.445 deep",round(t+1))+body+tail()
    open(D+name+".gcode","w").write("\n".join(L)+"\n")
    t,mv=run(L)
    for p,q,f in mv:
        assert abs(q[0])<=3.2361 and abs(q[1])<=3.2361 and -.4451<=q[2]<=S
        dz=abs(p[2]-q[2]);dxy=math.dist(p[:2],q[:2]); assert not(dz>1e-6 and dxy>1e-6); assert dz<1e-6 or f==6; assert dxy<1e-6 or f<=40
        if dxy>1e-6 and max(p[2],q[2])<0: pass
        elif dxy>1e-6: assert p[2]==S
        x0,x1=sorted((p[0],q[0]));y0,y1=sorted((p[1],q[1]));z=q[2]
        if z>=0:continue
        i0,i1=np.searchsorted(ax,[x0-.13,x1+.13]);j0,j1=np.searchsorted(ax,[y0-.13,y1+.13])
        xs=X[j0:j1,i0:i1];ys=Y[j0:j1,i0:i1]
        d=q[0]-p[0],q[1]-p[1];n=d[0]**2+d[1]**2
        u=np.clip(((xs-p[0])*d[0]+(ys-p[1])*d[1])/n,0,1) if n else 0
        r2=(xs-p[0]-u*d[0])**2+(ys-p[1]-u*d[1])**2
        h=np.where(r2<=.125**2,z+.125-np.sqrt(np.maximum(.125**2-r2,0)),9)
        H[j0:j1,i0:i1]=np.minimum(H[j0:j1,i0:i1],h)
    c=(abs(X)<3.2)&(abs(Y)<3.2)
    print(name,round(t),'min lines',len(L),'floor',H[c].min().round(4),H[c].max().round(4),'opening',(ax[(H[len(ax)//2]<-.001)][[0,-1]]).round(3))
