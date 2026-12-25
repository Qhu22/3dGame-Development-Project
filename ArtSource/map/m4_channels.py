from mapcommon import *
import time,json
from scipy import ndimage as ndi
t=time.time(); s=np.load(os.path.join(M,'sdf0.npy'))
rng=np.random.default_rng(7)
nz=ndi.zoom(rng.standard_normal((257,257)).astype(np.float32),16,order=3)[:N,:N]; nz/=nz.std()
def segdist(px,pz,pts):
    best=np.full(px.shape,1e9,np.float32)
    for (ax,az),(bx,bz) in zip(pts[:-1],pts[1:]):
        dx,dz=bx-ax,bz-az; L=dx*dx+dz*dz+1e-9; u=np.clip(((px-ax)*dx+(pz-az)*dz)/L,0,1)
        best=np.minimum(best,np.hypot(px-(ax+u*dx),pz-(az+u*dz)))
    return best
def carve(pts,width,rough=0.12):
    global s
    P=np.asarray(pts,float); hw=width/2; pad=hw+260
    c0,r0=w2g(P[:,0].min()-pad,P[:,1].min()-pad); c1,r1=w2g(P[:,0].max()+pad,P[:,1].max()+pad)
    c0,r0,c1,r1=max(0,int(c0)),max(0,int(r0)),min(N,int(c1)+1),min(N,int(r1)+1)
    X,Z=np.meshgrid(*g2w(np.arange(c0,c1),np.arange(r0,r1))); d=segdist(X.astype(np.float32),Z.astype(np.float32),[tuple(p) for p in P])
    v=d-hw*(1+rough*nz[r0:r1,c0:c1]); a=s[r0:r1,c0:c1]
    k=30.0; q=np.clip(0.5+0.5*(a-v)/k,0,1); s[r0:r1,c0:c1]=np.minimum(a,v*q+a*(1-q)-k*q*(1-q))
def LL(pts): x,z=ll2w([p[0] for p in pts],[p[1] for p in pts]); return list(zip(x.tolist(),z.tolist()))
STR=[
 ('bosporus','보스포루스 해협',190,[(28.90,40.93),(28.99,41.02),(29.04,41.07),(29.06,41.11),(29.07,41.15),(29.11,41.20),(29.16,41.25)]),
 ('goldenhorn','금각만',120,[(29.00,41.015),(28.955,41.028),(28.93,41.045)]),
 ('dardanelles','다르다넬스 해협',200,[(26.05,39.98),(26.20,40.04),(26.38,40.13),(26.37,40.20),(26.55,40.30),(26.72,40.42),(26.95,40.52)]),
 ('messina','메시나 해협',210,[(15.58,37.95),(15.60,38.12),(15.62,38.20),(15.67,38.29)]),
 ('oresund','외레순 해협',210,[(12.72,55.40),(12.72,55.62),(12.68,55.85),(12.63,56.02),(12.55,56.15)]),
 ('greatbelt','대벨트 해협',240,[(10.95,54.70),(10.95,55.10),(11.02,55.35),(10.93,55.60),(10.85,55.85)]),
 ('corinth','코린토스만 어귀',200,[(21.55,38.28),(21.78,38.32),(22.00,38.34),(22.30,38.25)]),
 ('kerch','케르치 해협',220,[(36.50,45.05),(36.58,45.25),(36.62,45.38),(36.80,45.50)]),
 ('gibraltar','지브롤터 해협',230,[(-6.0,35.92),(-5.6,35.96),(-5.3,36.0)]),
 ('northchannel','노스 해협',300,[(-5.7,55.0),(-5.9,55.25)]),
 ('euripos','에우보이아 해협',150,[(24.05,38.15),(23.65,38.42),(23.58,38.50),(23.35,38.66),(23.0,38.85)]),
 ('kalmar','칼마르 해협',190,[(16.25,56.20),(16.42,56.60),(16.60,57.00),(16.85,57.35)]),
 ('irbe','이르베 해협',240,[(21.6,57.75),(22.2,57.78),(22.7,57.85)]),
 ('lido','베네치아 리도 어귀',170,[(12.60,45.40),(12.45,45.425),(12.36,45.43)]),
 ('fehmarn','페마른 해협',230,[(11.6,54.35),(11.2,54.58),(10.9,54.66)]),
 ('minch','노스민치 해협',260,[(-6.6,57.3),(-6.2,57.9),(-5.7,58.4)]),
 ('chioschannel','키오스 해협',190,[(26.20,38.15),(26.22,38.38),(26.22,38.58)]),
 ('rhodeschannel','로도스 해협',200,[(28.0,36.55),(28.30,36.52),(28.55,36.45)]),
]
meta=[]
for i,n,w,p in STR:
    P=LL(p); carve(P,w); meta.append({'id':i,'name':n,'width':w,'path':[[round(a,1),round(b,1)] for a,b in P]})
json.dump(meta,open(os.path.join(M,'straits.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
np.save(os.path.join(M,'sdf1.npy'),s); print('straits',len(STR),'%.0fs'%(time.time()-t))
