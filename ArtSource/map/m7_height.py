# final height (m), coast distance, biome. Sea level = 0. Same zero line as the signed distance field.
from mapcommon import *
import json,time,zlib
from scipy import ndimage as ndi
t=time.time(); s=np.load(os.path.join(M,'sdf3.npy')); e=np.load(os.path.join(M,'elev.npy')); P=json.load(open(os.path.join(M,'ports_b.json'),encoding='utf-8'))
sm=lambda a,b,x:(lambda q:q*q*(3-2*q))(np.clip((x-a)/(b-a),0,1))
rng=np.random.default_rng(11)
def noise(cells,oct=4,seed=0):
    r=np.random.default_rng(100+seed); out=np.zeros((N,N),np.float32); a=1.0; tot=0
    for o in range(oct):
        k=cells*2**o; g=r.standard_normal((k+3,k+3)).astype(np.float32); z=ndi.zoom(g,N/k,order=1 if k>512 else 3)[:N,:N]; out+=a*z; tot+=a*a; a*=0.5
    return out/np.sqrt(tot)
n1=noise(48,5,1)
el=np.maximum(e,0); hill=1.15*el**0.66
# relief that survives the 1:70 squeeze: ridges stronger where the real land is high
hill=hill*(1+0.10*n1*sm(6,60,hill))+np.maximum(0,3.2+2.6*n1)*sm(150,520,s)
w=170-110*sm(18,85,hill); land=3.0*(1-np.exp(-np.maximum(s,0)/28))+hill*sm(0,1,np.clip(s,0,None)/w)
t_=np.maximum(-s,0); bath=np.clip(-e,0,4000); deep=12+35*(bath/4000)**0.35; dep=13*(1-np.exp(-t_/38))+deep*sm(110,1300,t_)*(1+0.08*n1)
h=np.where(s>0,land,-dep).astype(np.float32)
C,R=np.meshgrid(np.arange(N),np.arange(N))
for p in P:   # gentle base under every town so the fine runtime patch joins without a cliff
    hd=math.radians(p['heading']); hq,td=p['halfQuay'],p['depth']; rad=int((max(hq,td)+260)/CELL)+2; c,r=[int(round(float(v))) for v in w2g(p['x'],p['z'])]
    r0,r1,c0,c1=max(0,r-rad),min(N,r+rad+1),max(0,c-rad),min(N,c+rad+1); X,Z=np.meshgrid(*g2w(np.arange(c0,c1),np.arange(r0,r1))); dx,dz=X-p['x'],Z-p['z']
    v=dx*math.sin(hd)+dz*math.cos(hd); u=dx*math.cos(hd)-dz*math.sin(hd)
    g=2.4+p['hill']*26*sm(35,td+70,-v); k=(1-sm(hq+40,hq+190,np.abs(u)))*(1-sm(td+50,td+220,-v))*sm(6,30,-v); a=h[r0:r1,c0:c1]; h[r0:r1,c0:c1]=np.where(a>0,a*(1-k)+g*k,a)
print('land max %.0f  sea min %.0f  land %%.1f'%(h.max(),h.min())); np.save(os.path.join(M,'height.npy'),h)
HMIN,HMAX=-70.0,360.0; q=(np.clip(np.round((h-HMIN)/(HMAX-HMIN)*65535),0,65532).astype(np.uint16)+2)//4*4; q=q.astype(np.uint16)
# biome
lat=None; z=(np.arange(N)+0.5)*CELL-HALF; ml=z/MPD+MERC0; lat=np.degrees(2*np.arctan(np.exp(np.radians(ml)))-np.pi/2)[:,None]*np.ones((1,N)); lon=((np.arange(N)+0.5)*CELL-HALF)/MPD+LON0; lon=lon[None,:]*np.ones((N,1))
n2=noise(40,4,2); n3=noise(160,3,3)
arid=sm(44.5,34.0,lat)*0.75+0.45*sm(36.8,33.0,lat)*sm(-12,-4,lon)*(lat<37.4)+0.18*sm(43.5,39,lat)*((lon>-7)&(lon<-1))+0.25*sm(38,46,lon)*sm(48,44,lat)
arid=np.clip(arid-0.25*sm(-4,-9.5,lon)*(lat>41)-0.004*np.clip(el-300,0,900)*0.15+0.08*n2,0,1)
snowline=np.interp(lat,[28,36,42,47,55,60,64,68,72],[4200,3300,2700,2300,1500,1050,650,420,260]); snow=sm(-250,250,el-snowline+120*n3); snow=np.maximum(snow,0.55*sm(66.5,71.5,lat)*sm(40,260,el))
forest=np.clip(0.62-0.55*arid+0.22*n2+0.18*n3,0,1)*(1-sm(-500,-50,el-snowline)); forest*=np.where((lat>62.5)&(lon<-12),0.12,1); forest*=1-0.55*((lon>-11)&(lon<-5.3)&(lat>51)&(lat<55.6)); forest*=np.where((lat<33.5)&(lon>-6),0.10,1)
con=np.clip(sm(54,61,lat)+sm(900,1700,el)*0.8+0.15*n3,0,1)
def pool(a,k): return a.reshape(N//k,k,N//k,k).mean((1,3))
bio=np.stack([pool(a.astype(np.float32),4) for a in (arid,forest,con,snow)],-1); bio=np.clip(np.round(bio*255),0,255).astype(np.uint8)
co=np.clip(np.round(pool(s,2)/8),-127,127).astype(np.int8)
OUT=os.path.join(M,'out'); os.makedirs(OUT,exist_ok=True)
def pack(name,a):   # row delta, little endian, zlib
    b=a.astype(a.dtype.newbyteorder('<')); d=b.copy(); d[:,1:]=b[:,1:]-b[:,:-1]; raw=d.tobytes(); z_=zlib.compress(raw,9); open(os.path.join(OUT,name),'wb').write(z_); print(name,a.shape,a.dtype,'%.1f MB'%(len(z_)/1e6))
pack('height.bytes',q); pack('coast.bytes',co)
pack('biome.bytes',bio.reshape(1024,-1))
json.dump(dict(size=N,cell=CELL,half=HALF,lon0=LON0,merc0=MERC0,metresPerDegree=MPD,hMin=HMIN,hMax=HMAX,coastSize=2048,coastStep=8,biomeSize=1024),open(os.path.join(OUT,'map.json'),'w'),indent=1)
print('%.0fs'%(time.time()-t))
