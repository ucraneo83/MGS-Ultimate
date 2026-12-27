# owners.py <stage> ... : for rooms of several models: how much of the floor of each has a new floor of the same model within 260 units.
# The game hides models by zone; a new floor which belongs to a hidden one is a hole.
import sys,numpy as np; sys.path[:0]=['/mnt/d/ClaudeCode/MGS-Ultimate/shared/model-validator','/mnt/d/ClaudeCode/MGS-Ultimate/shared/asset-converter']; import room_view as rv,hd_rooms,pickle,struct; from pathlib import Path; from multiprocessing import get_context
R='/mnt/d/ClaudeCode/MGS-Ultimate/'
def go(st):
    try: old,own=rv.old_room(__import__('os').path.expanduser('~/mgs/mgsone-recomp/scripts'),Path(R+'assets-local/derived/mgs1-cache'),R+'builds/windows/tests',st); c,_=pickle.load(open(__import__('os').path.expanduser(f'~/mgs/rooms/{st}.pkl'),'rb'))
    except FileNotFoundError: return st,[]
    if len(c)<2: return st,[]
    out=[]; shade=np.array([a[...,:3].mean() for a in old[4]])
    for a,b,at,names in c:
        _,_,p,nv,nt,nx,_=struct.unpack_from('<8s6I',b); o=32+p*12; v=np.frombuffer(b,np.dtype([('p','<i2',3),('s','<i2'),('r','V20')]),nv,o); t=np.frombuffer(b,'<u4',nt*4,o+nv*28).reshape(-1,4); Q=(v['p']*np.where(v['s']>0,1./np.maximum(v['s'],1),np.where(v['s']<0,-v['s'],1/16))[:,None].astype(float))[t[:,:3]]
        m=own==a; P=old[0][m]; n=-np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); up=(n[:,1]>.9*np.linalg.norm(n,axis=1))&(shade[old[3][m]]>4); P=P[up]
        if not len(P): continue
        k,w,ar=hd_rooms.points(P,400.); x=np.einsum('ij,ijk->ik',w,P[k]); q=np.cross(Q[:,1]-Q[:,0],Q[:,2]-Q[:,0]); Q=Q[q[:,1]>.6*np.linalg.norm(q,axis=1)]
        h,d=hd_rooms.highest(x+[0,260,0],Q); out.append((a,round(float((ar*((h>=0)&(d<520))).sum()/ar.sum()),2),int(ar.sum()/1e6)))
    return st,out
if __name__=='__main__':
    with get_context('fork').Pool(3) as p:
        for s,o in p.imap(go,sys.argv[1:] or list(hd_rooms.STAGES)):
            if o: print(s,' '.join(f'{a}:{f}({m})' for a,f,m in o),flush=True)
