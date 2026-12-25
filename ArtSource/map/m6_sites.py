from mapcommon import *
import time,json
from scipy import ndimage as ndi
src=open(os.path.join(S,'tools','m5_ports.py'),encoding='utf-8').read()
exec(open(os.path.join(S,'tools','m4_channels.py'),encoding='utf-8').read().split('def LL')[0].replace("'sdf0.npy'","'sdf2.npy'"))
exec(src[src.index('from scipy.sparse import'):src.index('import ports_table')]); exec(src[src.index('def at('):src.index("oc=ocean()")]); WD=170.0
el=np.load(os.path.join(M,'elev.npy'),mmap_mode='r'); exec(src[src.index('def route('):src.index("np.save(os.path.join(M,'dbg_ocean.npy')")])
P=json.load(open(os.path.join(M,'ports_a.json'),encoding='utf-8')); t=time.time()
HQ={1:130,2:160,3:190}; TD={1:165,2:195,3:235}; BD=200
OV={ # hand hints: preferred sea-facing direction (deg clockwise from north)
 'lisbon':170,'venice':150,'istanbul':60,'genoa':200,'naples':170,'alexandria':340,'london':180,'seville':250,'cadiz':60,'amsterdam':20,'stockholm':120,'copenhagen':90,'bergen':270,'barcelona':130,'algiers':80,'valencia':90,'marseille':250,'reval':340,'danzig':30,'athens':230,'rhodes':20,'candia':10,'palermo':50,'messina':90,'trabzon':0,'beirut':340}
def smst(a,b,x): q=np.clip((x-a)/(b-a),0,1); return q*q*(3-2*q)
sites=[]
def pick(p):
    cx,cz=p['cx'],p['cz']; Rr=330 if not p['carved'] else 230
    g=np.arange(-Rr,Rr+1,22.0); X,Z=np.meshgrid(cx+g,cz+g); v=at(s,X.ravel(),Z.ravel()); near=np.abs(v)<16
    if near.sum()<4: near=np.argsort(np.abs(v))[:24]; X=X.ravel()[near]; Z=Z.ravel()[near]
    else: X=X.ravel()[near]; Z=Z.ravel()[near]
    ang=np.radians(np.arange(0,360,11.25)); best=(-9,)
    fr=np.array([(d,a) for d in (30,70,120,180,230) for a in (-55,-30,0,30,55)]); bk=np.array([(d,a) for d in (30,80,140,190) for a in (-60,-30,0,30,60)])
    for th in ang:
        def sec(q,th): a=th+np.radians(q[:,1]); return X[:,None]+np.sin(a)*q[:,0],Z[:,None]+np.cos(a)*q[:,0]
        fx,fz=sec(fr,th); bx,bz=sec(bk,th+np.pi)
        w=(at(s,fx.ravel(),fz.ravel()).reshape(fx.shape)<-8).mean(1); l=(at(s,bx.ravel(),bz.ravel()).reshape(bx.shape)>0).mean(1)
        sc=1.5*w+0.9*l-np.hypot(X-cx,Z-cz)/520
        if p['id'] in OV: dd=(np.degrees(th)-OV[p['id']]+180)%360-180; sc=sc-abs(dd)/110
        for q in sites: sc=sc-3*np.clip(1-np.hypot(X-q['x'],Z-q['z'])/720,0,1)
        k=int(sc.argmax())
        if sc[k]>best[0]: best=(float(sc[k]),float(X[k]),float(Z[k]),float(np.degrees(th)),float(w[k]),float(l[k]))
    return best
def stamp(q):
    x,z,h=q['x'],q['z'],math.radians(q['heading']); hq,td=q['halfQuay'],q['depth']; R=int((max(hq,td)+330)/CELL)+2; c,r=[int(round(float(v))) for v in w2g(x,z)]
    r0,r1,c0,c1=max(0,r-R),min(N,r+R+1),max(0,c-R),min(N,c+R+1); X,Z=np.meshgrid(*g2w(np.arange(c0,c1),np.arange(r0,r1))); dx,dz=X-x,Z-z
    v=dx*math.sin(h)+dz*math.cos(h); u=dx*math.cos(h)-dz*math.sin(h)
    w=(1-smst(hq,hq+100,np.abs(u)))*(1-smst(td,td+120,-v))*(1-smst(BD,BD+110,v)); a=s[r0:r1,c0:c1]; s[r0:r1,c0:c1]=a*(1-w)+np.clip(-v,-240,240)*w
for p in sorted(P,key=lambda p:-p['size']):
    b=pick(p); q=dict(id=p['id'],x=round(b[1],2),z=round(b[2],2),heading=round(b[3],2),halfQuay=HQ[p['size']],depth=TD[p['size']],score=round(b[0],2),water=round(b[4],2),land=round(b[5],2),off=round(math.hypot(b[1]-p['cx'],b[2]-p['cz'])))
    sites.append(q); stamp(q)
print('sites','%.0fs'%(time.time()-t)); D=[]
for i,a in enumerate(sites):
    for b in sites[:i]:
        d=math.hypot(a['x']-b['x'],a['z']-b['z'])
        if d<1100: D.append((a['id'],b['id'],round(d)))
print('close pairs',D); print('weak',[(q['id'],q['score'],q['water'],q['land'],q['off']) for q in sites if q['score']<1.6])
fix=[]
for it in range(3):
    oc=ocean(45.0); bad=[]
    for q in sites:
        h=math.radians(q['heading']); bx,bz=q['x']+math.sin(h)*95,q['z']+math.cos(h)*95; c,r=[int(round(float(v))) for v in w2g(bx,bz)]
        if not oc[r-1:r+2,c-1:c+2].any(): bad.append((q,bx,bz))
    print('pass',it,'unreachable',[b[0]['id'] for b in bad])
    if not bad: break
    for q,bx,bz in bad:
        for win in (60,150,320):
            pth=route(bx,bz,win)
            if pth is not None: break
        if pth is None: print('  no route',q['id']); continue
        carve(smooth(pth),WD,0.06); fix.append(q['id'])
np.save(os.path.join(M,'sdf3.npy'),s); by={q['id']:q for q in sites}
for p in P: p.update({k:by[p['id']][k] for k in ('x','z','heading','halfQuay','depth')})
json.dump(P,open(os.path.join(M,'ports_b.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1); print('fixed',fix,'%.0fs'%(time.time()-t))
