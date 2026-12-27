# front.py stage...: how much of the original's walls, where one can stand before them, is behind a new surface
import sys,numpy as np; R='/mnt/d/ClaudeCode/MGS-Ultimate/'; sys.path[:0]=[R+'shared/model-validator',R+'shared/asset-converter']
import room_view as rv,hd_rooms; from pathlib import Path; from multiprocessing import get_context
def go(st):
    try:
        N=rv.new_room(__import__('os').path.expanduser('~/mgs/rooms'),st)[0][0]; D=rv.old_room(__import__('os').path.expanduser('~/mgs/mgsone-recomp/scripts'),Path(R+'assets-local/derived/mgs1-cache'),R+'builds/windows/tests',st)[0][0]
    except (Exception,SystemExit) as e: return st,repr(e)[:60]
    def pts(T,step,sign):
        k,w,a=hd_rooms.points(T,step); n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9); return np.einsum('ij,ijk->ik',w,T[k]),sign*n[k],a
    p,n,a=pts(D,250.,-1); q,m,_=pts(N,110.,1)
    fl=n[:,1]>.9; F=p[fl]; W=np.abs(n[:,1])<.2; p,n,a=p[W],n[W],a[W]
    # a floor of the original 200 to 1500 below, 350 in front
    G={}
    for x in F: G.setdefault((int(x[0]//400),int(x[2]//400)),[]).append(x[1])
    ok=np.zeros(len(p),bool)
    for i,(x,v) in enumerate(zip(p,n)):
        z=x+v*350; ok[i]=any(200<x[1]-y<1500 for y in G.get((int(z[0]//400),int(z[2]//400)),()))
    p,n,a=p[ok],n[ok],a[ok]
    C={}
    for i,c in enumerate(map(tuple,np.floor(q/400).astype(int))): C.setdefault(c,[]).append(i)
    deep=np.zeros(len(p))
    for i,(x,v) in enumerate(zip(p,n)):
        ids=set()
        for d in (100,400,800):
            c=np.floor((x+v*d)/400).astype(int)
            for dx in (-1,0,1):
                for dy in (0,):
                    for dz in (-1,0,1): ids.update(C.get((c[0]+dx,c[1]+dy,c[2]+dz),()))
        if not ids: continue
        r=q[list(ids)]-x; d=r@v; s=np.linalg.norm(r-d[:,None]*v,axis=1); h=(s<100)&(d>120)&(d<900)&(m[list(ids)]@v>.6)
        if h.any(): deep[i]=d[h].min()
    bad=deep>0; w=np.argsort(-a*bad)
    spots={}
    for i in np.flatnonzero(bad): spots.setdefault(tuple((p[i]//2000*2000).astype(int)),[0,[]]); spots[tuple((p[i]//2000*2000).astype(int))][0]+=a[i]; spots[tuple((p[i]//2000*2000).astype(int))][1].append(deep[i])
    return st,round(float(a[bad].sum()/max(a.sum(),1)),3),'of',int(a.sum()/1e6),'median depth',int(np.median(deep[bad])) if bad.any() else 0,[(k,int(v[0]/1e4)/100,int(np.median(v[1]))) for k,v in sorted(spots.items(),key=lambda t:-t[1][0])[:3]]
if __name__=='__main__':
    with get_context('fork').Pool(6) as pool:
        for r in pool.imap_unordered(go,sys.argv[1:] or list(hd_rooms.STAGES)): print(*r,flush=True)
