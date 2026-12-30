import json,numpy as np
from an import shapes,turn
from fitlib import *
R=json.load(open('fit.json'))
def curv(S):
    P,_=resample(np.vstack([pts(s) for s in S]),1);d=np.gradient(P,axis=0);a=np.unwrap(np.arctan2(d[:,1],d[:,0]));return P,a
for n in ('leaf_1','leaf_2','leaf_3','leaf_4'):
    S=shapes[n];m=len(S);c=[i for i in range(m) if abs(turn(S[i-1],S[i]))>60];runs=[]
    for a,b in zip(c,c[1:]+[c[0]+m]):
        seg=[S[i%m] for i in range(a,b)];Q,L=resample(np.vstack([pts(s) for s in seg]))
        o=[]
        for N in(2,3,4):
            f,e=fit(Q,L,N);o.append((N,f,e));print(n,round(L/72,2),N,round(e/72,3))
        N,f,e=o[1]
        runs.append(dict(old=[],new=[[list(map(float,p)) for p in s[1:]] for s in f],e=e,L=L,N=N))
        A=np.vstack([pts(s) for s in f]);print('  bbox',A.min(0).round(1),A.max(0).round(1),'old',Q.min(0).round(1),Q.max(0).round(1))
    R[n]=runs
json.dump(R,open('fit2.json','w'))
