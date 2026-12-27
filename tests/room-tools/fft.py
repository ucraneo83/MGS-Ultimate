import pickle,sys,numpy as np; import multiprocessing; Pool=multiprocessing.get_context('fork').Pool
sys.path.insert(0,'/mnt/d/ClaudeCode/MGS-Ultimate/shared/asset-converter'); import os; os.environ['OPENBLAS_NUM_THREADS']='1'
exec(open((__import__('os').environ['MGS_TOOLS']+'/objs2.py')).read().split('for f in sorted')[0])
I=(4096,0,0,0,4096,0,0,0,4096); N=64; C=1000.
def pts(tri,step=400.,seed=1):
    c=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]); a=np.linalg.norm(c,axis=1); n=np.clip(np.ceil(a/2/step**2).astype(int),1,600); w=np.repeat(np.arange(len(tri)),n); r=np.random.default_rng(seed).random((len(w),2)); r[r.sum(1)>1]=1-r[r.sum(1)>1]
    p=tri[w,0]+r[:,:1]*(tri[w,1]-tri[w,0])+r[:,1:]*(tri[w,2]-tri[w,0]); return p,(c/np.maximum(a,1e-9)[:,None])[w],(a/2/n)[w]
def vox(p,n):
    v=np.zeros((3,N,N,N),np.float32); i=np.floor(p/C).astype(int)%N; k=np.abs(n).argmax(1); v[k,i[:,0],i[:,1],i[:,2]]=1; return v
def rot(p,k):
    for _ in range(k): p=np.stack([p[:,2],p[:,1],-p[:,0]],1)
    return p
S={}
for st,now,L in pickle.load(open(__import__('os').path.expanduser('~/mgs/scan.pkl'),'rb')):
    if st in('s01a','vr01'): continue
    A=sorted({a for a,n,k,f,M,T,s,_ in L if tuple(M)==I and not any(T) and f>=60}); 
    if A: S.setdefault(tuple(A),[]).append(st)
S[(2741,)]=['s01a']
T={}
for g,o,t in pickle.load(open(__import__('os').path.expanduser('~/mgs/tts_rooms.pkl'),'rb')):
    for i,e,b,n,V,a in o:
        if n>=400 and V is not None and np.ptp(V.reshape(-1,3).astype(int),axis=0).max()>7000: T.setdefault(i,(V.astype(float),set()))[1].add(g[2:])
def tt(i):
    p,n,_=pts(T[i][0]); return i,[np.fft.rfftn(vox(rot(p,k),rot(n,k)),axes=(1,2,3)).astype(np.complex64) for k in range(4)],int(vox(p,n).sum())
def job(k):
    A=k; q=np.concatenate([G(a) for a in A]); t=np.concatenate([q[:,[0,1,2]],q[:,[0,2,3]]]); p,n,_=pts(t); v=vox(p,n); F=np.fft.rfftn(v,axes=(1,2,3)).astype(np.complex64); tot=v.sum(); R=[]
    for i,X,m in TT:
        best=[]
        for r in range(4):
            c=np.fft.irfftn((F*np.conj(X[r])).sum(0),s=(N,N,N),axes=(0,1,2)); z=c[0,0,0]; at=np.unravel_index(c.argmax(),c.shape); best.append((float(c.max()/min(tot,m)),r,tuple(int(x if x<N//2 else x-N) for x in at),float(z/(tot*m)**.5),float(c.max()/tot)))
        b=max(best); R.append((round(b[4]*(tot/m)**.5,2),f'{i:08X}',b[1],b[2],round(best[0][3],2),round(b[4],2),m))
    return A,int(tot),sorted(R,reverse=True)[:4]
if __name__=='__main__':
    print(len(S),len(T)); TT=[tt(i) for i in T]
    with Pool(6) as p:
        for A,tot,R in p.imap(job,list(S)): print(','.join(S[A]),tot,' '.join(f"{i}:{s}{'' if r==0 and not any(o) else f' r{r}{o} zero {z}'} [{c}] {'/'.join(sorted(T[int(i,16)][1])[:3])};" for s,i,r,o,z,c,m in R))
