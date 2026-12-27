exec(open((__import__('os').environ['MGS_TOOLS']+'/objs2.py')).read().split('for f in sorted')[0])
import sys; sys.path.insert(0,R+'shared/asset-converter'); import hd_rooms
b=open(R+'builds/windows/tests/heliport/states/quick_slot_0.ps1s','rb').read()[476:]; print('# heliport',struct.unpack_from('<3h',b,0xae188),struct.unpack_from('<3h',b,0xb7520),struct.unpack_from('<h',b,0xb644a))
scan={s:L for s,_,L in pickle.load(open(__import__('os').path.expanduser('~/mgs/scan.pkl'),'rb'))}
for st,h in hd_rooms.STAGES.items():
    A=[2741] if st=='s01a' else list(h.get('zones',()))+[x[0] for x in scan.get(st,[]) if x[6] and x[3]>=60]
    q=np.concatenate([G(a) for a in dict.fromkeys(A)]); n=np.cross(q[:,2]-q[:,0],q[:,3]-q[:,1]); ar=np.linalg.norm(n,axis=1)/2; up=(-n[:,1]/np.maximum(ar*2,1e-9))>.97
    if ar[up].sum()<ar[(n[:,1]/np.maximum(ar*2,1e-9))>.97].sum()*.15: up=(n[:,1]/np.maximum(ar*2,1e-9))>.97
    c=q.mean(1); ok=up&(ar>4e5); H=np.round(c[ok,1]/250)*250; hs=np.unique(H); a=[ar[ok][H==x].sum() for x in hs]; best=hs[int(np.argmax(a))]; P=c[ok][H==best]; W=ar[ok][H==best]
    m=(P*W[:,None]).sum(0)/W.sum(); one=P[((P-m)**2).sum(1).argmin()]; two=P[(((P-one)**2).sum(1)*(W>np.median(W)*.7)).argmax()]*.6+one*.4; two=P[((P-two)**2).sum(1).argmin()]
    print(st,*[','.join(str(int(v)) for v in (p[0],p[1]+100,p[2])) for p in (one,two)])
