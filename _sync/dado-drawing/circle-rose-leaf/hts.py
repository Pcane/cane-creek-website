from rose import *
import swirl,rose
rose.RIB='para';rose.LOOSE=0
Z=swirl.real()-.19;H=swirl.straight()-.19
np.save('/tmp/H.npy',H)
r=np.hypot(X,Y)
for n,a,b in[('button',0,.45),('inner',.62,1.05),('middle',1.2,1.75),('outer',1.95,2.4)]:
    m=(r>=a)&(r<b)
    f=lambda A:'avg %+.3f  p90 %+.3f'%(A[m].mean(),np.percentile(A[m],90))
    print(n,'rose',f(Z),'| leaf',f(H))
bgm=(r>2.5)&(np.maximum(abs(X),abs(Y))<2.5);print('bg p10',np.percentile(Z[bgm],10),np.percentile(H[bgm],10))
