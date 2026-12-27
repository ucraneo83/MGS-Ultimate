exec(open((__import__('os').environ['MGS_TOOLS']+'/objs2.py')).read().split('for f in sorted')[0])
from mgs_assets import zmd
def parsed(a):
    s=src(a)
    if s[:4]==b'KMDa' or struct.unpack_from('<I',s)[0]==0x61444d4b:
        e=man['assets'][a]['embedded_id']; m=next(x for x in zmd(s,True)['models'] if int(x['id'],16)==e); cur=16
        cnt=struct.unpack_from('<I',s,4)[0]
        for _ in range(cnt):
            i,=struct.unpack_from('<I',s,cur); p,t=struct.unpack_from('<2I',s,cur+4)
            if i==e: return m['parsed']['models'],s[cur+4:cur+36]
            cur+=36+t*88
    return kmd(s,True)['models'],s[:32]
def GZ(a):
    if a in geo: return geo[a]
    pl=[];Q=[]
    for m,p in enumerate(parsed(a)[0]):
        pl.append((pl[p['parent']] if 0<=p['parent']<m else np.zeros(3))+np.array(p['translation']))
        if p['faces']: Q.append((np.array([v[:3] for v in p['positions_i16']],float)+pl[-1])[np.array(p['corner_vertex_indices']).reshape(-1,4)])
    geo[a]=np.concatenate(Q); return geo[a]
if __name__=='__main__':
    for st in ('s11a','s11c','d11c'):
        print('==',st); ram=open(R+f'builds/windows/tests/rs_{st}/states/quick_slot_0.ps1s','rb').read()[476:476+0x200000]; W=np.frombuffer(ram,'<u4'); w=lambda a,t='I':struct.unpack_from('<'+t,ram,a&0x1FFFFF)[0]
        for a in sorted(byst[st]):
            if man['assets'][a]['faces']<30: continue
            q=GZ(a).reshape(-1,3); h=parsed(a)[1]; n=struct.unpack_from('<I',h)[0]; inst=[]
            at=-1
            while (at:=ram.find(h,at+1))>=0:
                for i in np.flatnonzero((W&0x9FFFFFFF)==(0x80000000|at)):
                    o=int(i)*4-36
                    if o>0 and w(o+46,'H')==n: inst.append((struct.unpack_from('<3i',ram,o+20),bool(w(o+72+68)),hex(w(o+40)),w(o+44,'H')))
            print(a,byst[st][a],hex(man['assets'][a]['embedded_id'] or 0),f"{len(q)//4}f {man['assets'][a]['models']}p",q.min(0).astype(int).tolist(),q.max(0).astype(int).tolist(),len(inst),inst[:5])
