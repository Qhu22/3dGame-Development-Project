# signed distance to coast in game metres: >0 inland, <0 at sea. Then widen straits, open rivers and the old Zuiderzee.
from mapcommon import *
import time,json
from PIL import Image,ImageDraw
from scipy import ndimage as ndi
t=time.time()
m=np.load(os.path.join(M,'land2x.npy')).astype(bool); R=m.shape[0]; h=CELL/2; CAP=1400.0
def poly(mask,pts,v):
    im=Image.fromarray(mask.astype(np.uint8)); d=ImageDraw.Draw(im)
    x,z=ll2w([p[0] for p in pts],[p[1] for p in pts]); d.polygon(list(zip(((x+HALF)/h-0.5).tolist(),((z+HALF)/h-0.5).tolist())),fill=v); return np.asarray(im).astype(bool)
# Zuiderzee was open sea until 1932
m=poly(m,[(4.93,52.40),(5.07,52.50),(5.03,52.63),(5.12,52.66),(5.28,52.71),(5.12,52.77),(5.20,52.85),(5.06,52.93),(4.98,53.02),(5.25,53.12),(5.42,53.08),(5.40,52.98),(5.37,52.88),(5.55,52.84),(5.72,52.84),(5.86,52.70),(5.96,52.62),(5.88,52.50),(5.70,52.40),(5.52,52.31),(5.30,52.29),(5.08,52.33)],0)
def sdf(mask):   # tiled exact EDT with a margin wider than the cap
    out=np.empty((N,N),np.float32); T=2048; g=int(CAP/h)+4
    for r in range(0,R,T):
        for c in range(0,R,T):
            r0,r1,c0,c1=max(0,r-g),min(R,r+T+g),max(0,c-g),min(R,c+T+g); s=mask[r0:r1,c0:c1]
            a=ndi.distance_transform_edt(s).astype(np.float32); b=ndi.distance_transform_edt(~s).astype(np.float32)
            d=np.where(s,a-0.5,-(b-0.5))*h; d=np.clip(d,-CAP,CAP)[r-r0:r-r0+T,c-c0:c-c0+T]
            out[r//2:(r+T)//2,c//2:(c+T)//2]=d.reshape(T//2,2,T//2,2).mean((1,3))
    return out
s=sdf(m); print('sdf','%.0fs'%(time.time()-t))
np.save(os.path.join(M,'sdf0.npy'),s)
