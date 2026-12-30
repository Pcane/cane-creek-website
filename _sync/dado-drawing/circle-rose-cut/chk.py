from base import *
from scipy.ndimage import map_coordinates as MC
Z=surf(0);Tw=tipmap(Z,'W');p=parse(G+'CR3 A 3 finish W01004.gcode')
c=p[(p[:,0]==1)&(p[:,3]<-.3)]
for nm,s in(('as is',(1,1)),('flipX',(-1,1)),('flipY',(1,-1))):
    t=MC(Tw,[(s[1]*c[:,2]+M)/H,(s[0]*c[:,1]+M)/H],order=1);d=c[:,3]-t;print(nm,np.percentile(d,[0,1,5,50,95,99,100]).round(4))
np.save('Tw0.npy',Tw)
