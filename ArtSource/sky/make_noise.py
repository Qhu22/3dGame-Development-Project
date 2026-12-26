"""Tiling noise for the sky. Output: Resources/Voyage/Sky/cloud3d.bytes (64^3 RG8: billows, fine erosion) and skymap.bytes (512^2 RGBA8: cloud cover, fog banks, cirrus, fine grain)."""
import numpy as np, os, sys
from PIL import Image
OUT=os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../Game/Assets/Voyage/Resources/Voyage/Sky')); rng=np.random.default_rng(1530)
def worley(n,cells):
    g=(np.stack(np.meshgrid(*[np.arange(n)]*3,indexing='ij'),-1)+.5)/n*cells; pts=rng.random((cells,)*3+(3,)); c=np.floor(g).astype(int); best=np.full(g.shape[:3],9.,np.float32)
    for dx in(-1,0,1):
        for dy in(-1,0,1):
            for dz in(-1,0,1):
                k=c+[dx,dy,dz]; q=pts[k[...,0]%cells,k[...,1]%cells,k[...,2]%cells]+k; best=np.minimum(best,((q-g)**2).sum(-1))
    return 1-np.clip(np.sqrt(best),0,1)
def perlin(n,cells):
    a=rng.normal(size=(cells,)*3+(3,)); a/=np.linalg.norm(a,axis=-1,keepdims=True); g=(np.stack(np.meshgrid(*[np.arange(n)]*3,indexing='ij'),-1)+.5)/n*cells; c=np.floor(g).astype(int); f=g-c; w=f**3*(f*(f*6-15)+10); r=0
    for i in(0,1):
        for j in(0,1):
            for k in(0,1):
                q=c+[i,j,k]; v=(a[q[...,0]%cells,q[...,1]%cells,q[...,2]%cells]*(f-[i,j,k])).sum(-1); r=r+v*(w[...,0] if i else 1-w[...,0])*(w[...,1] if j else 1-w[...,1])*(w[...,2] if k else 1-w[...,2])
    return r
def norm(x,lo=1,hi=99): a,b=np.percentile(x,[lo,hi]); return np.clip((x-a)/(b-a),0,1)
n=64; w=[worley(n,c) for c in(4,8,16)]; bill=w[0]*.625+w[1]*.25+w[2]*.125; p=sum(perlin(n,c)*a for c,a in((4,1),(8,.5),(16,.25))); base=norm(norm(p)*.55+norm(bill)*.75); w2=worley(n,8)*.6+worley(n,16)*.28+worley(n,24)*.12
np.stack([base,norm(w2)],-1).__mul__(255).astype(np.uint8).tofile(OUT+'/cloud3d.bytes')
def spec(n,p,lo,hi,sx=1,sy=1):
    fx=np.fft.fftfreq(n)*n; X,Yy=np.meshgrid(fx*sx,fx*sy); k=np.hypot(X,Yy); amp=np.where((k>=lo)&(k<=hi),np.maximum(k,1e-6)**(-p),0); return np.real(np.fft.ifft2(amp*np.exp(2j*np.pi*rng.random((n,n)))))
def warp(a,u,v,s):
    n=len(a); y,x=np.mgrid[0:n,0:n]; x=x+u*s; y=y+v*s; i=np.floor(x).astype(int); j=np.floor(y).astype(int); f=x-i; g=y-j; A=lambda q,r:a[q%n,r%n]; return (A(j,i)*(1-f)+A(j,i+1)*f)*(1-g)+(A(j+1,i)*(1-f)+A(j+1,i+1)*f)*g
def eq(x): r=np.argsort(np.argsort(x.ravel())).reshape(x.shape)/x.size; return r
N=512; z=lambda q:q/q.std(); c0=warp(z(spec(N,1.7,2,60)),z(spec(N,2,1,8)),z(spec(N,2,1,8)),7); cover=eq(c0); fog=eq(warp(z(spec(N,1.9,3,40)),z(spec(N,2,1,8)),z(spec(N,2,1,8)),6))
ci=z(spec(N,1.7,3,250,.3,1.3)); ci=warp(ci,z(spec(N,2.2,1,6)),z(spec(N,2.2,1,6)),13); band=eq(spec(N,2,1,6)); cirrus=np.clip(eq(ci)*1.15-.25,0,1)*np.clip(band*1.7-.45,0,1)
fine=eq(warp(z(spec(N,1.25,4,250)),z(spec(N,2,2,12)),z(spec(N,2,2,12)),2.5))
m=(np.stack([cover,fog,cirrus,fine],-1)*255).astype(np.uint8); m.tofile(OUT+'/skymap.bytes')
if len(sys.argv)>1: Image.fromarray(np.concatenate([m[...,0],m[...,1],m[...,2],m[...,3],np.kron((base[:,:,32]*255).astype(np.uint8),np.ones((8,8),np.uint8))],1)).resize((1280,256)).save(sys.argv[1])
