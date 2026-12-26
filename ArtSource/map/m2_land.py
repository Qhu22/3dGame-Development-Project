from mapcommon import *
import time,shapefile
from PIL import Image,ImageDraw
from scipy import ndimage as ndi
t=time.time(); K=2; R=N*K
def rings(name):
    r=shapefile.Reader(os.path.join(DL,'ne',name+'.zip'))
    for s in r.iterShapes():
        p=np.asarray(s.points,np.float64); parts=list(s.parts)+[len(p)]
        for a,b in zip(parts[:-1],parts[1:]):
            q=p[a:b]
            if len(q)<4 or q[:,0].max()<-34 or q[:,0].min()>48 or q[:,1].max()<25 or q[:,1].min()>74: continue
            yield q
img=Image.new('L',(R,R),0); d=ImageDraw.Draw(img)
L=[]
for nm in ('ne_10m_land','ne_10m_minor_islands'):
    for q in rings(nm):
        lat=np.clip(q[:,1],-80,84); x,z=ll2w(q[:,0],lat)
        area=0.5*np.sum(x[:-1]*z[1:]-x[1:]*z[:-1]); L.append((abs(area),area,x,z))
L.sort(key=lambda e:-e[0]); print('rings',len(L),'%.0fs'%(time.time()-t))
for a,s,x,z in L:
    c=(x+HALF)/CELL*K-0.5; r=(z+HALF)/CELL*K-0.5
    d.polygon(list(zip(c.tolist(),r.tolist())),fill=1 if s<0 else 0)
    if s<0 and a<(CELL*1.6)**2*2:   # keep tiny islands visible
        cx,cz=c.mean(),r.mean(); d.ellipse([cx-1.2,cz-1.2,cx+1.2,cz+1.2],fill=1)
m=np.asarray(img,np.uint8); np.save(os.path.join(M,'land2x.npy'),m); print('land frac',m.mean(),'%.0fs'%(time.time()-t))
Image.fromarray((m[::-8,::8]*255)).save(os.path.join(M,'land_preview.png'))
