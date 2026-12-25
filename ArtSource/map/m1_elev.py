from mapcommon import *
import time
from PIL import Image
from scipy import ndimage as ndi
t=time.time()
X0,X1,Y0,Y1=52,80,26,54
W=(X1-X0+1)*256; H=(Y1-Y0+1)*256
mos=np.empty((H,W),np.float32)
for y in range(Y0,Y1+1):
    for x in range(X0,X1+1):
        a=np.asarray(Image.open(os.path.join(DL,'terrarium',f'7_{x}_{y}.png')).convert('RGB')).astype(np.float32)
        mos[(y-Y0)*256:(y-Y0+1)*256,(x-X0)*256:(x-X0+1)*256]=a[...,0]*256+a[...,1]+a[...,2]/256-32768
print('mosaic',mos.shape,mos.min(),mos.max(),'%.0fs'%(time.time()-t))
mos=ndi.gaussian_filter(mos,0.55,output=np.float32)
c=np.arange(N); xw,zw=g2w(c,c)
lon=xw/MPD+LON0; md=zw/MPD+MERC0
px=(lon+180)/360*32768-0.5-X0*256; py=(0.5-md/360)*32768-0.5-Y0*256
out=np.empty((N,N),np.float32)
for r0 in range(0,N,512):
    yy,xx=np.meshgrid(py[r0:r0+512],px,indexing='ij')
    out[r0:r0+512]=ndi.map_coordinates(mos,[yy,xx],order=1,mode='nearest',output=np.float32)
np.save(os.path.join(M,'elev.npy'),out); print('elev',out.shape,out.min(),out.max(),'%.0fs'%(time.time()-t))
