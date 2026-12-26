from mapcommon import *
import time,json
from scipy import ndimage as ndi
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
import ports_table
exec(open(os.path.join(S,'tools','m4_channels.py'),encoding='utf-8').read().split('def LL')[0].replace("'sdf0.npy'","'sdf1.npy'"))
t=time.time(); P=ports_table.load(M); el=np.load(os.path.join(M,'elev.npy'),mmap_mode='r')
def at(a,x,z):
    c,r=w2g(np.asarray(x,float),np.asarray(z,float)); return ndi.map_coordinates(a,[np.atleast_1d(r),np.atleast_1d(c)],order=1,mode='nearest')
def ocean(k=45.0):
    lab,n=ndi.label(s<-k); c,r=w2g(*ll2w(-20,45)); return lab==lab[int(r),int(c)]
oc=ocean(); print('ocean cells %.1f%%'%(100*oc.mean()),'%.0fs'%(time.time()-t))
WD=170.0
def route(px,pz,win):
    c,r=[int(round(float(v))) for v in w2g(px,pz)]; c0,c1,r0,r1=max(0,c-win),min(N,c+win+1),max(0,r-win),min(N,r+win+1)
    a=s[r0:r1,c0:c1]; o=oc[r0:r1,c0:c1]; e=np.clip(np.asarray(el[r0:r1,c0:c1]),0,3000)
    if not o.any(): return None
    cost=np.where(a<-WD*0.55,1.0,np.where(a<0,1.0+2.5*(a+WD*0.55)/(WD*0.55),5.0+e/12.0+np.clip(a,0,400)/60)); H,W=a.shape; idx=np.arange(H*W).reshape(H,W); I=[];J=[];V=[]
    for dr,dc,d in ((0,1,1),(1,0,1),(1,1,1.41421),(1,-1,1.41421)):
        A=idx[:H-dr,max(0,-dc):W-max(0,dc)]; B=idx[dr:,max(0,dc):W-max(0,-dc)]; w=(cost.ravel()[A]+cost.ravel()[B])*0.5*d; I+= [A.ravel(),B.ravel()]; J+=[B.ravel(),A.ravel()]; V+=[w.ravel()]*2
    G=coo_matrix((np.concatenate(V),(np.concatenate(I),np.concatenate(J))),shape=(H*W,H*W)).tocsr()
    src=idx[r-r0,c-c0]; D,pr=dijkstra(G,indices=src,return_predecessors=True); D2=np.where(o.ravel(),D,np.inf); k=int(D2.argmin())
    if not np.isfinite(D2[k]): return None
    p=[k]
    while p[-1]!=src: p.append(int(pr[p[-1]]))
    q=np.array([(i%W+c0,i//W+r0) for i in p],float); x,z=g2w(q[:,0],q[:,1]); return np.stack([x,z],1)
def smooth(p,n=3):
    if len(p)<4: return p
    k=max(1,len(p)//14); q=np.concatenate([p[:1],p[k:-k:k] if len(p)>2*k else p[1:-1],p[-1:]])
    for _ in range(n): a,b=q[:-1],q[1:]; m=np.empty((2*len(a),2)); m[0::2]=a*0.75+b*0.25; m[1::2]=a*0.25+b*0.75; q=np.concatenate([q[:1],m[1:-1],q[-1:]])
    return q
np.save(os.path.join(M,'dbg_ocean.npy'),oc)
rep=[]
for p in P:
    x,z=[float(v) for v in ll2w(p['lon'],p['lat'])]; p['cx'],p['cz']=x,z; p['carved']=0
    d0=float(at(s,x,z)[0]); c,r=[int(round(float(v))) for v in w2g(x,z)]; w=8; near=oc[max(0,r-w):r+w+1,max(0,c-w):c+w+1].any()
    if not near:
        for win in (70,150,300):
            q=route(x,z,win)
            if q is not None: break
        if q is None: rep.append((p['id'],'NO ROUTE')); continue
        q=smooth(q); L=float(np.hypot(*np.diff(q,axis=0).T).sum()); carve(q,WD,0.10); p['carved']=round(L); p['river']=[[round(a,1),round(b,1)] for a,b in q[::max(1,len(q)//10)]]+[[round(float(q[-1][0]),1),round(float(q[-1][1]),1)]]
        rep.append((p['id'],'carved %.0f m'%L,'inland %.0f'%d0))
print(len(P),'ports;',rep,'%.0fs'%(time.time()-t))
np.save(os.path.join(M,'sdf2.npy'),s); json.dump(P,open(os.path.join(M,'ports_a.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
