"""Tileable data textures of the sea. Output: Resources/Voyage/Ocean/OceanTex.bytes (1024x1024 RGBA8) and Spray.bytes (512x512 RGBA8, 2x2 puffs).
R foam lace (values spread evenly 0..1, so 'coverage' = threshold), G fine bubbles (even), B caustic web, A soft clouds (even)."""
import sys, numpy as np
N=1024; rng=np.random.default_rng(7); y,x=np.mgrid[0:N,0:N]/N
def worley(n,wx=0,wy=0,jit=0.95,seed=0):
    r=np.random.default_rng(seed); p=r.random((n,n,2))*jit+(1-jit)/2; u=((x+wx)%1)*n; v=((y+wy)%1)*n; ci=np.floor(u).astype(int); cj=np.floor(v).astype(int)
    f1=np.full((N,N),9.); f2=f1.copy()
    for dj in (-1,0,1):
        for di in (-1,0,1):
            i=ci+di; j=cj+dj; q=p[j%n,i%n]; d=np.hypot(i+q[...,0]-u,j+q[...,1]-v); m=d<f1; f2=np.where(m,f1,np.minimum(f2,d)); f1=np.where(m,d,f1)
    return f1,f2
def noise(beta,lo,hi,seed):
    r=np.random.default_rng(seed); f=np.fft.fftfreq(N)*N; k=np.hypot(*np.meshgrid(f,f)); a=np.where((k>=lo)&(k<=hi),np.maximum(k,1)**-beta,0); s=np.fft.ifft2(np.fft.fft2(r.standard_normal((N,N)))*a).real; return s/s.std()
def even(a): r=np.empty(N*N); r[np.argsort(a.ravel(),kind='stable')]=np.linspace(0,1,N*N); return r.reshape(N,N)
w=[noise(1.6,2,40,s) for s in range(1,5)]
def web(n,amp,seed): f1,f2=worley(n,w[0]*amp,w[1]*amp,seed=seed); return np.exp(-(f2-f1)*3.2)
lace=web(9,0.016,1)*0.9+web(21,0.010,2)*0.8+web(47,0.005,3)*0.45+0.22*noise(1.3,2,30,9)+0.05*noise(0.3,60,400,10)
fine=web(60,0.003,4)+web(120,0.002,5)*0.7+0.25*noise(1.0,6,90,11)
f1,f2=worley(11,w[2]*0.014,w[3]*0.014,seed=6); g1,g2=worley(17,w[1]*0.012,w[2]*0.012,seed=8); ca=np.exp(-(f2-f1)*6)*0.75+np.exp(-(g2-g1)*6)*0.45; ca=np.clip(ca/np.percentile(ca,99.7),0,1)**1.4
cloud=noise(1.7,1,60,12)
out=sys.argv[1]; t=np.stack([even(lace),even(fine),ca,even(cloud)],-1); (np.clip(t,0,1)*255+.5).astype(np.uint8).tofile(out+'/OceanTex.bytes')
# spray puffs: clusters of droplets and mist, premultiplied feel in alpha, RGB = lightness
M=256; yy,xx=np.mgrid[0:M,0:M]/M*2-1; S=np.zeros((512,512,4))
for q in range(4):
    r=np.random.default_rng(40+q); a=np.zeros((M,M))
    for i in range(420):
        an=r.random()*6.283; rad=abs(r.normal())*0.34; s=0.012+0.05*r.random()**3; cx,cy=rad*np.cos(an),rad*np.sin(an)
        if rad+s*3>0.95: continue
        a=np.maximum(a,np.exp(-((xx-cx)**2+(yy-cy)**2)/(s*s))*(0.5+0.5*r.random()))
    k=np.hypot(*np.meshgrid(np.fft.fftfreq(M)*M,np.fft.fftfreq(M)*M)); n=np.fft.ifft2(np.fft.fft2(r.standard_normal((M,M)))*np.where(k>0,np.maximum(k,1)**-1.5,0)).real; n=n/n.std()
    d=np.hypot(xx,yy); mist=np.clip(1-d*1.15+n*0.22,0,1)**1.6*0.55; al=np.clip(np.maximum(a,mist),0,1)*np.clip((1-d)*5,0,1); o=(q//2*M,q%2*M); S[o[0]:o[0]+M,o[1]:o[1]+M,:3]=np.clip(0.8+0.12*n,0,1)[...,None]; S[o[0]:o[0]+M,o[1]:o[1]+M,3]=al
(np.clip(S,0,1)*255+.5).astype(np.uint8).tofile(out+'/Spray.bytes')
if len(sys.argv)>2:
    from PIL import Image
    g=np.concatenate([t[:512,:512,i] for i in range(4)],1); Image.fromarray((np.clip(g,0,1)*255).astype(np.uint8)).resize((1600,400)).save(sys.argv[2])
