# how much of the original's floor has a new floor at the same height, and how much new floor lies where the original has none near its floors
import sys,numpy as np; sys.path[:0]=['/mnt/d/ClaudeCode/MGS-Ultimate/shared/model-validator','/mnt/d/ClaudeCode/MGS-Ultimate/shared/asset-converter']; import room_view as rv,hd_rooms; from pathlib import Path; from multiprocessing import get_context
R='/mnt/d/ClaudeCode/MGS-Ultimate/'
def go(st):
    try: old,own=rv.old_room(__import__('os').path.expanduser('~/mgs/mgsone-recomp/scripts'),Path(R+'assets-local/derived/mgs1-cache'),R+'builds/windows/tests',st); new,gone=rv.new_room(__import__('os').path.expanduser('~/mgs/rooms'),st)
    except FileNotFoundError: return st,None
    m=np.isin(own,list(gone)); P=old[0][m]; n=-np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); l=np.linalg.norm(n,axis=1); shade=np.array([a[...,:3].mean() for a in old[4]])[old[3][m]]; up=(n[:,1]>.9*l)&(shade>4); P=P[up]
    k,w,a=hd_rooms.points(P,400.); p=np.einsum('ij,ijk->ik',w,P[k]); Q=new[0]; q=np.cross(Q[:,1]-Q[:,0],Q[:,2]-Q[:,0]); Q=Q[q[:,1]>.6*np.linalg.norm(q,axis=1)]
    h,d=hd_rooms.highest(p+[0,260,0],Q); d=d-260; ok=(h>=0)&(np.abs(d)<260); void=(h<0)|(d>1500)
    # new floor without an old one, close to an old floor's height
    k2,w2,a2=hd_rooms.points(Q,400.); p2=np.einsum('ij,ijk->ik',w2,Q[k2]); h2,d2=hd_rooms.highest(p2+[0,300,0],P); levels=np.unique(np.round(p[:,1]/250)); at=np.isin(np.round(p2[:,1]/250),levels); near=np.array([((p[:,[0,2]]-x[[0,2]])**2).sum(1).min()<1000**2 for x in p2]) if len(p2)<30000 else True
    extra=at&near&((h2<0)|(d2>1500)); return st,round(float((a*ok).sum()/a.sum()),2),round(float((a*void).sum()/a.sum()),2),round(float((a2*extra).sum()/a.sum()),2)
if __name__=='__main__':
    with get_context('fork').Pool(4) as p:
        for x in p.imap(go,sys.argv[1:] or list(hd_rooms.STAGES)): print(*x,end=' | ',flush=True)
