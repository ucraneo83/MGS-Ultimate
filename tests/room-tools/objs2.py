# per state: the stage's own objects with world matrix and geometry
import sys,struct,json,glob,pickle; from pathlib import Path; import numpy as np
sys.path.insert(0,__import__('os').path.expanduser('~/mgs/mgsone-recomp/scripts')); from mgs_assets import kmd
exec(open((__import__('os').environ['MGS_TOOLS']+'/objs.py')).read().split('out={}')[0])
out={}; geo={}
def G(a):
    if a not in geo:
        parts=kmd(src(a),True)['models']; pl=[]; Q=[]
        for m,p in enumerate(parts):
            pl.append((pl[p['parent']] if 0<=p['parent']<m else np.zeros(3))+np.array(p['translation']))
            if p['faces']: Q.append((np.array([v[:3] for v in p['positions_i16']],float)+pl[-1])[np.array(p['corner_vertex_indices']).reshape(-1,4)])
        geo[a]=np.concatenate(Q)
    return geo[a]
for f in sorted(glob.glob(R+'builds/windows/tests/rs_*/states/*.ps1s')):
    try: ram=Path(f).read_bytes()[476:476+0x200000]
    except OSError: continue
    st=f.split('/')[-3][3:]; w=lambda a,t='I':struct.unpack_from('<'+t,ram,a&0x1FFFFF)[0]
    now=ram[0xADB34:0xADB3C].split(b'\0')[0].decode(); L=[]
    for i in range(min(w(0x800AE21C),64)):
        o=w(0x800B9FF8+i*4); d=w(o+36)&0x1FFFFF; n=w(o+46,'H'); c=[a for a in key.get((n,ram[d+8:d+32]),[]) if a in byst.get(now,{})]
        if not c: L.append((None,n,0,None)); continue
        M=struct.unpack_from('<9h',ram,o&0x1FFFFF); T=struct.unpack_from('<3i',ram,(o&0x1FFFFF)+20)
        light=sum(1 for m in range(n) if w(o+72+m*92+68)); G(c[0]); L.append((c[0],n,light,(M,T,w(o+40))))
    out[st]=(now,L); bad=c0=''
    print(f'{st:7}',now if now!=st else '',' '.join(f"{a}:{n}p{len(geo[a]) if a else 0}f"+('' if l==n else f'/{l}')+('' if x and x[0]==(4096,0,0,0,4096,0,0,0,4096) and x[1]==(0,0,0) else str(x)) for a,n,l,x in L))
pickle.dump((out,geo),open(__import__('os').path.expanduser('~/mgs/objs.pkl'),'wb'))
