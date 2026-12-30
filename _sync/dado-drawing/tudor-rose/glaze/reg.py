import sys;sys.path.insert(0,'/home/claude/dado/rl')
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as G,map_coordinates as MC
from scipy.optimize import minimize
import swirl
Z=swirl.real();N=Z.shape[0];np.save('Z.npy',Z);PX=230
feat=G(Z,PX*.10)-G(Z,PX*.012);feat[:int(.3*PX)]=0;feat[-int(.3*PX):]=0;feat[:,:int(.3*PX)]=0;feat[:,-int(.3*PX):]=0
def H4(q,s=((-3,3),(3,3),(3,-3),(-3,-3))):
    A=[];b=[]
    for (x,y),(u,v) in zip(s,q): A+= [[x,y,1,0,0,0,-u*x,-u*y],[0,0,0,x,y,1,-v*x,-v*y]];b+=[u,v]
    return np.append(np.linalg.solve(A,b),1).reshape(3,3)
def run(f,q,rx=2.65):
    im=np.asarray(Image.open('/home/claude/photos/%s.jpg'%f).convert('RGB')).astype(float)/255
    lin=im**2.2;den=np.log((lin[...,1]+.01)/(lin[...,0]+.01));den=np.clip(den,-.2,2)
    i4=G(den,4);q=np.array(q,float)*4000/2351
    g=np.linspace(-2.6,2.6,230);X,Y=np.meshgrid(g,g);F=MC(feat,[(3-Y)*PX-.5,(X+3)*PX-.5],order=1)
    def samp(p,a,X,Y):
        M=H4(p.reshape(4,2),((-rx,rx),(rx,rx),(rx,-rx),(-rx,-rx)));w=M[2,0]*X+M[2,1]*Y+1
        return MC(a,[(M[1,0]*X+M[1,1]*Y+M[1,2])/w,(M[0,0]*X+M[0,1]*Y+M[0,2])/w],order=1,mode='nearest')
    cost=lambda p:-np.corrcoef(samp(p,i4,X,Y).ravel(),F.ravel())[0,1]
    p=q.ravel();print(f,'start',-cost(p))
    for st in(25,8,3):
        S=np.vstack([p]+[p+st*np.eye(8)[k] for k in range(8)]);p=minimize(cost,p,method='Nelder-Mead',options=dict(initial_simplex=S,maxiter=900,xatol=.2,fatol=1e-5)).x
    print('end',-cost(p),(p/4000*2351).round(0))
    c=(np.arange(N)+.5)/PX-3;XX,YY=np.meshgrid(c,-c)
    out=np.stack([samp(p,im[...,k],XX,YY) for k in range(3)],-1);np.save(f+'_rect.npy',out)
    Image.fromarray((out*255).clip(0,255).astype('uint8')).save(f+'_rect.png');return out
if __name__=='__main__':
    a=run('book',[(815,402),(1572,398),(1592,1190),(835,1207)])
    zz=(Z-Z.min())/np.ptp(Z);W=np.concatenate([a,np.repeat(zz[...,None],3,2)],1)
    Image.fromarray((W*255).clip(0,255).astype('uint8')).resize((1600,800)).save('chk.png')
