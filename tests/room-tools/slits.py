# slits.py: width of the strip beside (left, right) and above each closed door which is open when seen from the front / from behind
src=open((__import__('os').environ['MGS_TOOLS']+'/gaps2.py')).read().split("def go(st):")[0]; exec(src)
exec(open((__import__('os').environ['MGS_TOOLS']+'/rooms2.py')).read())
STEP=25
def open_strip(T,B,M,t,lo,hi,w,k,s,axis,back):
    """from the edge outwards: where the new surface lies much deeper than the original's; the width, and how deep the original's is before the door's face"""
    n=0; d=np.zeros(3); d[k]=-1 if back else 1; half=(hi[k]-lo[k])/2; at=[]
    for off in range(12,1300,STEP):
        free=0
        for f in (.2,.5,.8):
            p=(lo+hi)/2
            if axis=='side': p[w]=(hi[w]+off) if s>0 else (lo[w]-off); p[1]=lo[1]+f*(hi[1]-lo[1])
            else: p[w]=lo[w]+f*(hi[w]-lo[w]); p[1]=hi[1]+off
            o=M@(p-d*(500+half))+t; b=ray(B,o,M@d,900+2*half); c=ray(T,o,M@d,900+2*half)
            if b<520+2*half and c>max(b+2*half+60,530): free+=1; at.append(b-500)
        if free<2: break
        n=off+STEP//2
    return n,int(np.median(at)) if n else 0
def go(st):
    try: N,O=tile_rooms(st) if st in rv.hd_rooms.TILES else [x[0] for x in both_rooms(st)]
    except BaseException as e: return st,[repr(e)[:80]]
    out=[]; seen=set()
    for _,_,a,n,t,m in D[st]:
        if (a,*t) in seen: continue
        seen.add((a,*t)); q=GZ(a).reshape(-1,3); lo,hi=q.min(0),q.max(0); M=np.array(m,float).reshape(3,3)/4096; t=np.array(t,float); w=0 if hi[0]-lo[0]>=hi[2]-lo[2] else 2; k=2-w
        A=N[(np.abs(N.mean(1)-t)<7000).all(1)]; B=O[(np.abs(O.mean(1)-t)<7000).all(1)]
        r=[ [open_strip(A,B,M,t,lo,hi,w,k,-1,'side',b),open_strip(A,B,M,t,lo,hi,w,k,1,'side',b),open_strip(A,B,M,t,lo,hi,w,k,0,'top',b)] for b in (0,1)]
        out.append((a,t.astype(int).tolist(),'front l r top',r[0],'behind',r[1]))
    return st,out
if __name__=='__main__':
    with get_context('fork').Pool(6) as p:
        for st,o in p.imap(go,av or [s for s in D if s not in('s03c','s03d','s03e','s04br','s04c','s07c','s08br','s08cr','s10ar','s12b','s12c','s15c','s02c')]):
            print(st)
            for x in o:
                if isinstance(x,tuple): print('   ','##' if any(v[0]>30 for f in (x[3],x[5]) for v in f) else '  ',*x)
                else: print('  ',x)
