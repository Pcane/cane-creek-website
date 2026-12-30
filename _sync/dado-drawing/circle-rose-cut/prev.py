from base import *
Zc=np.load('thin/final.npy');Zc=Zc[23:-23,23:-23][::-1]
def shade(h):
    gy,gx=np.gradient(h,H);nz=1/np.sqrt(1+gx*gx+gy*gy);L=np.array([-.5,-.55,.67]);return np.clip((-gx*L[0]-gy*L[1]+L[2])*nz,0,1.1)
tile=-Zc[:,::-1];tile=tile-.445
a=shade(tile);b=np.clip(.45+tile*2.2,0.2,1);im=(np.clip(a*.85+.12,0,1)*b*1.25)[...,None]*np.array([246,236,214]);Image.fromarray(np.clip(im,0,255).astype('uint8')).resize((1100,1100),3).save('tile.png')
c=tile.shape[0]//2;print('tile heights wet: frame',np.median(tile[60:80,200:-200])+.445,'button max',tile[c-60:c+60,c-60:c+60].max()+.445,'lowest',tile[90:-90,90:-90].min()+.445)
