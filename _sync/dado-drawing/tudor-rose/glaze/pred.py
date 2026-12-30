import sys;sys.path.insert(0,'/home/claude/dado/glz')
from model import *
from PIL import Image
def shade(Z):
    s=G(Z,PX*.016);gy,gx=np.gradient(s*PX);nz=1/np.sqrt(1+gx*gx+gy*gy);L=np.array([-.45,.55,.75]);L/=np.linalg.norm(L)
    nx,ny=-gx*nz,gy*nz;d=np.clip(nx*L[0]+ny*L[1]+nz*L[2],0,1)/L[2];ao=np.clip(1-2.2*np.maximum(G(Z,PX*.10)-Z,0),.6,1)
    Hh=L+[0,0,1];Hh/=np.linalg.norm(Hh);sp=np.clip(nx*Hh[0]+ny*Hh[1]+nz*Hh[2],0,1)**140
    return (.42+.58*d)*ao,sp
_p=G(mod.predict(ft.reshape(-1,8)).reshape(Z.shape),PX*.022)[m&(M<2.6)];_q=np.linspace(.5,99.5,60);QP=np.maximum.accumulate(np.percentile(_p,_q)+np.arange(60)*1e-6);QR=np.percentile(G(D,4)[m&(M<2.6)],_q)
def predict(Z,name,extra=0):
    D_=mod.predict(F(Z).reshape(-1,8)).reshape(Z.shape);D_=G(D_,PX*.022)+extra;D_=np.interp(D_,QP,QR)
    f,sp=shade(Z);im=colour(np.clip(D_,0,.95))*1.18*f[...,None]+.35*sp[...,None]
    Image.fromarray((im.clip(0,1)*255).astype('uint8')).save(name+'.png')
    M_=np.maximum(abs(X),abs(Y))<2.8
    print(name,'pale <.15: %.0f%%  soft .15-.35: %.0f%%  sweet >.35: %.0f%%'%tuple(100*k[M_].mean() for k in(D_<.15,(D_>=.15)&(D_<.35),D_>=.35)));return D_
if __name__=='__main__':
    dr=predict(Z,'p_rose');np.save('d_rose.npy',dr)
    k=m&(M<2.6);print('real rose measured: pale %.0f soft %.0f sweet %.0f'%tuple(100*q.mean() for q in((D[k]<.15),(D[k]>=.15)&(D[k]<.35),D[k]>=.35)))
    np.save('d_cup.npy',predict(np.load('/home/claude/dado/tudor/cup.npy'),'p_cup'));np.save('d_cup2.npy',predict(np.load('/home/claude/dado/tudor/cup2.npy'),'p_cup2'))
    W=Image.new('RGB',(1800,1800))
    for i,f in enumerate(('book_rect','p_rose','p_cup','p_cup2')):W.paste(Image.open(f+'.png').resize((895,895),Image.LANCZOS),(i%2*905,i//2*905))
    W.save('chk.png')
