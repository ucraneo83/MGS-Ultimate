# double.py <stage> ... : new surfaces in the very same place with different pictures: they would flicker
import sys,pickle,numpy as np,collections; sys.path[:0]=['/mnt/d/ClaudeCode/MGS-Ultimate/shared/model-validator','/mnt/d/ClaudeCode/MGS-Ultimate/shared/asset-converter']; import room_view as rv,hd_rooms; from multiprocessing import get_context
def go(st):
    try: (P,UV,L,w,pics),_=rv.new_room(__import__('os').path.expanduser('~/mgs/rooms'),st)
    except FileNotFoundError: return st,'none',[]
    soft=np.array([((a[...,3]>24)&(a[...,3]<232)).mean()>.04 for a in pics]); m=~soft[w]; P,w=P[m],w[m]; n=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); a=np.linalg.norm(n,axis=1); ok=a>1; P,w,n,a=P[ok],w[ok],n[ok]/a[ok][:,None],a[ok]/2
    c=P.mean(1); C=collections.Counter(); bad=0
    for s in range(0,len(P),64):
        d=np.abs(np.einsum('ijk,jk->ij',c[s:s+64][:,None]-P[None,:,0],n)); i,j=np.nonzero((d<1.5)&(n[s:s+64]@n.T>.99)&(w[s:s+64][:,None]!=w[None]))
        ins=np.ones(len(i),bool)
        for k in range(3): ins&=np.einsum('ij,ij->i',np.cross(P[j,(k+1)%3]-P[j,k],c[s+i]-P[j,k]),n[j])>=0
        for x,y in zip(s+i[ins],j[ins]): C[(int(w[x]),int(w[y]))]+=a[x]
        bad+=a[np.unique(s+i[ins])].sum()
    return st,round(float(bad/a.sum()),3),[(k,int(v/1e6),pics[k[0]].shape[:2],pics[k[1]].shape[:2]) for k,v in C.most_common(3)]
if __name__=='__main__':
    with get_context('fork').Pool(4) as p:
        for x in p.imap(go,sys.argv[1:] or list(hd_rooms.STAGES)): print(*x,flush=True)
