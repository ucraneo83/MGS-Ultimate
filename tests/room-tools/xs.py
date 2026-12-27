# xs.py stage... : EXTRA = connected new pieces standing in the room where the original has nothing near; LOST = objects of the original which the new room does not have
import sys; ST=sys.argv[1:]; SP=(__import__('os').environ['MGS_TOOLS']+'/')
sys.argv=['x','s03a']; exec(open(SP+'gaps2.py').read().split('def go(')[0]); exec(open(SP+'rooms2.py').read()); H=rv.hd_rooms
from collections import defaultdict
def far(p,cloud,c):  # share of points with nothing of the cloud within about c
    code=lambda k: (k[:,0]+4096)*(1<<40)+(k[:,1]+4096)*(1<<20)+(k[:,2]+4096)
    g=np.unique(code(np.floor(cloud/c).astype(np.int64))); k=np.floor(p/c).astype(np.int64); hit=np.zeros(len(p),bool)
    for a in (-1,0,1):
        for b in (-1,0,1):
            for e in (-1,0,1): hit|=np.isin(code(k+[a,b,e]),g)
    return ~hit
for st in ST:
    try: new,old=both_rooms(st)
    except Exception as x: print(st,repr(x)[:60]); continue
    P,O=new[0],old[0]; pn=lambda T,s: (lambda k,w,a:(k,(T[k]*w[:,:,None]).sum(1)))(*H.points(T,s))
    kn,qn=pn(P,200.); ko,qo=pn(O,200.); m=-np.cross(O[:,1]-O[:,0],O[:,2]-O[:,0]); fl=O[(m[:,1]>.8*np.linalg.norm(m,axis=1))]
    # extra
    f=far(qn,qo,300.); sh=np.bincount(kn,f,len(P))/np.maximum(np.bincount(kn,minlength=len(P)),1); cand=np.flatnonzero(sh>.6)
    if len(cand):
        g=H.together(P[cand]); 
        for k in np.unique(g):
            t=P[cand[g==k]]; q=t.reshape(-1,3); lo,hi=q.min(0),q.max(0); s=hi-lo
            if s[1]<350 or max(s[0],s[2])<250: continue
            h,d=H.highest(((lo+hi)/2)[None]*[1,0,1]+[0,lo[1]+400,0],fl)
            if h[0]<0 or d[0]>1200: continue  # stands on the original's floor
            print(st,'EXTRA',lo.round().astype(int).tolist(),hi.round().astype(int).tolist(),len(t),flush=True)
    # lost
    g=H.together(O); f=far(qo,qn,90.); gk=g[ko]
    for k in np.unique(g):
        mine=gk==k; 
        if mine.sum()<6: continue
        t=O[g==k]; q=t.reshape(-1,3); s=np.ptp(q,axis=0); r=f[mine].mean()
        if len(t)>=24 and r>.5 and s.max()<3500 and s.min()>120: print(st,'LOST',q.min(0).round().astype(int).tolist(),q.max(0).round().astype(int).tolist(),len(t),f'{r:.2f}',flush=True)
