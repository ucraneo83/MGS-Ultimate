import sys; sys.argv=['x']; exec(open((__import__('os').environ['MGS_TOOLS']+'/zm.py')).read().split("if __name__")[0])
from multiprocessing import get_context
T={}
for g,o,t in pickle.load(open(__import__('os').path.expanduser('~/mgs/tts_rooms.pkl'),'rb')):
    if g[2:] in ('area18a','area17a','area27b','area18b'):
        for i,e,b,n,V,a in o:
            if V is not None and n>=40 and np.ptp(V.reshape(-1,3).astype(int),axis=0).max()>3500: T.setdefault(i,(V.astype(float),set()))[1].add(g[2:])
def pts(tri,step=150.):
    c=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]); a=np.linalg.norm(c,axis=1); n=np.clip(np.ceil(a/2/step**2).astype(int),1,300); w=np.repeat(np.arange(len(tri)),n); r=np.random.default_rng(1).random((len(w),2)); r[r.sum(1)>1]=1-r[r.sum(1)>1]
    return tri[w,0]+r[:,:1]*(tri[w,1]-tri[w,0])+r[:,1:]*(tri[w,2]-tri[w,0]),(c/np.maximum(a,1e-9)[:,None])[w]
def code(x,k,wide):
    out=[]
    for o in (np.array(np.meshgrid(*[(-1,0,1)]*3)).reshape(3,-1).T if wide else [(0,0,0)]):
        c=[np.floor((x[:,u]+40000)/(60 if u==k else 300)).astype(np.int64)+o[u] for u in range(3)]; out.append(c[0]+c[1]*4000+c[2]*16000000)
    return np.unique(np.concatenate(out)) if wide else out[0]
def rot(p,k):
    for _ in range(k): p=np.stack([p[:,2],p[:,1],-p[:,0]],1)
    return p
def job(a):
    q=GZ(a); t=np.concatenate([q[:,[0,1,2]],q[:,[0,2,3]]]); p,n=pts(t); K=np.abs(n).argmax(1); R_=[]
    for i,(V,gs) in T.items():
        v,m=pts(V,200.)
        for r in ((0,1,2,3) if 'area27b' in gs else (0,)):
            v2,m2=rot(v,r),rot(m,r); B=np.abs(m2).argmax(1); occ=[np.unique(code(v2[B==k],k,True)) if (B==k).any() else np.zeros(0) for k in range(3)]
            for dy in ((0,) if 'area27b' in gs else (0,-4000,-8000,-12000)):
                h=np.array([0.,0.,0.]); tot=0
                for k in range(3):
                    s=p[K==k]-[0,dy,0]; tot+=np.isin(code(s,k,False),occ[k]).sum()
                R_.append((round(tot/len(p),2),f'{i:08X}',len(V),r,dy))
    return a,sorted(R_,reverse=True)[:5]
if __name__=='__main__':
    L=[9843,9844,9845,9846,9847,9848,9849]+list(range(10219,10230))+[10432,1187]+list(range(15392,15405))
    with get_context('fork').Pool(6) as p:
        for a,r in p.imap(job,L): print(a,r)
