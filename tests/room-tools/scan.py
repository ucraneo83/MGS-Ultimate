# every object in memory which carries its own corner light: also zones not on show
exec(open((__import__('os').environ['MGS_TOOLS']+'/objs2.py')).read().split('for f in sorted')[0])
from multiprocessing import Pool
def one(f):
    st=f.split('/')[-3][3:]; ram=open(f,'rb').read()[476:476+0x200000]; W=np.frombuffer(ram,'<u4'); w=lambda a,t='I':struct.unpack_from('<'+t,ram,a&0x1FFFFF)[0]
    now=ram[0xADB34:0xADB3C].split(b'\0')[0].decode(); L=[]; shown={w(0x800B9FF8+i*4)&0x1FFFFF for i in range(min(w(0x800AE21C),64))}
    for a in byst.get(now,{}):
        s=src(a); n,=struct.unpack_from('<I',s)
        if not man['assets'][a]['faces'] : continue
        at=-1
        while (at:=ram.find(s[:32],at+1))>=0:
            if at%4: continue
            for i in np.flatnonzero((W&0x9FFFFFFF)==(0x80000000|at)):
                o=int(i)*4-36
                if o<0 or w(o+46,'H')!=n or o+72+n*92>len(ram): continue
                light=[w(o+72+m*92+68) for m in range(n)]; k=sum(1 for x in light if x>>24==0x80)
                if k and all(x==0 or x>>24==0x80 for x in light):
                    M=struct.unpack_from('<9h',ram,o); T=struct.unpack_from('<3i',ram,o+20); L.append((a,n,k,man['assets'][a]['faces'],M,T,o in shown,w(o+40)))
    return st,now,L
if __name__=='__main__':
    with Pool(6) as p: R=p.map(one,sorted(glob.glob(R+'builds/windows/tests/rs_*/states/quick_slot_0.ps1s')),1)
    pickle.dump(R,open(__import__('os').path.expanduser('~/mgs/scan.pkl'),'wb'))
    I=(4096,0,0,0,4096,0,0,0,4096)
    for st,now,L in R: print(f'{st:7}',now if now!=st else '',' '.join(f"{a}{'' if s else '-'}:{f}f"+('' if M==I and T==(0,0,0) else str((M,T))) for a,n,k,f,M,T,s,_ in L))
