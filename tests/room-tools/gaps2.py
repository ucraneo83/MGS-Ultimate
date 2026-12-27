# gaps2.py: free space beside each closed door, new room and original: left, right, top; at several heights
import sys,os,json,numpy as np; av=sys.argv[1:]; sys.argv=['x']; exec(open((__import__('os').environ['MGS_TOOLS']+'/zm.py')).read().split("if __name__")[0])
sys.path[:0]=[R+'shared/model-validator',R+'shared/asset-converter']; import room_view as rv; from pathlib import Path; from multiprocessing import get_context
D=json.load(open(__import__('os').path.expanduser('~/mgs/t/doors.json')))
def ray(T,o,d,far=1500.):
    e1,e2=T[:,1]-T[:,0],T[:,2]-T[:,0]; p=np.cross(d,e2); q=(e1*p).sum(1); ok=np.abs(q)>1e-6; q=np.where(ok,q,1); s=o-T[:,0]; u=(s*p).sum(1)/q; r=np.cross(s,e1); v=(r@d)/q; t=(e2*r).sum(1)/q
    h=ok&(u>=-1e-4)&(v>=-1e-4)&(u+v<=1.0001)&(t>0)&(t<far); return float(t[h].min()) if h.any() else far
def go(st):
    try: N=rv.new_room(__import__('os').path.expanduser('~/mgs/rooms'),st)[0][0]; O=rv.old_room(__import__('os').path.expanduser('~/mgs/mgsone-recomp/scripts'),Path(R+'assets-local/derived/mgs1-cache'),R+'builds/windows/tests',st)[0][0]
    except BaseException as e: return st,[repr(e)[:80]]
    out=[]; seen=set()
    for _,_,a,n,t,m in D[st]:
        if (a,*t) in seen: continue
        seen.add((a,*t)); q=GZ(a).reshape(-1,3); lo,hi=q.min(0),q.max(0); M=np.array(m,float).reshape(3,3)/4096; t=np.array(t,float); w=0 if hi[0]-lo[0]>=hi[2]-lo[2] else 2; k=2-w; mid=(lo+hi)/2
        side=np.zeros(3); side[w]=1; res=[]
        A=N[(np.abs(N.mean(1)-t)<9000).all(1)]; B=O[(np.abs(O.mean(1)-t)<9000).all(1)]
        for T in (A,B):
            r=[]
            for s,e in ((-1,lo[w]),(1,hi[w])):
                g=[]
                for y in (.15,.4,.65,.9):
                    p=mid.copy(); p[w]=e-s*15; p[1]=lo[1]+y*(hi[1]-lo[1]); g.append(ray(T,M@p+t,M@(side*s))-15)
                r.append(int(np.median(g)))
            g=[]
            for x in (.2,.5,.8):
                p=mid.copy(); p[w]=lo[w]+x*(hi[w]-lo[w]); p[1]=hi[1]-15; g.append(ray(T,M@p+t,np.array([0,1.,0]))-15)
            r.append(int(np.median(g))); res.append(r)
        out.append((a,t.astype(int).tolist(),'size',(hi-lo).astype(int).tolist(),'new l/r/top',res[0],'old',res[1]))
    return st,out
if __name__=='__main__':
    with get_context('fork').Pool(6) as p:
        for st,o in p.imap(go,av or list(D)):
            print(st); [print('   ',*x) if isinstance(x,tuple) else print('  ',x) for x in o]
