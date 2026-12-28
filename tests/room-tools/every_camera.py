# every_camera.py <folder of room files under ~/mgs> <stage> ... : all cameras of the films and of play (cameras.json), what the new room puts before
# what the original shows; per stage the share of cameras with a fifth of the view blocked, and the pieces which do it.
# SKY=<reach>: instead, what stands nearer than this where the original shows nothing at all, the sky, over the width of our picture
import sys,os,json,numpy as np; os.environ['RD']=sys.argv[1]; H=os.path.dirname(os.path.abspath(__file__)); stages=sys.argv[2:]
sys.argv=['x',stages[0],'0,1,0,1,0,1']
def load_(st):
    sys.argv[1]=st; g={'__file__':H+'/faces.py','__name__':'x'}; exec(open(H+'/faces.py').read().split('def show')[0],g); return g
import multiprocessing; SKY=float(os.environ.get('SKY',0)); WIDE=.66 if SKY else .48
def go(st):
    try: g=load_(st)
    except Exception as e: return f'{st}: {e!r}'
    hr,new,old=g['hr'],g['new'],g['old']; C=np.array(json.load(open(g['R']+'assets-local/derived/cameras.json')).get(st,[]),float).reshape(-1,6)
    if not len(C): return f'{st}: no cameras'
    clear=np.array([(np.asarray(a)[...,3]<200).mean()>.03 for a in new[4]])[new[3]]; P=np.ascontiguousarray(new[0][~clear],float); O=np.ascontiguousarray(old[0][:,[0,2,1]],float)
    gx,gy=np.meshgrid(np.linspace(-WIDE,WIDE,11),np.linspace(-.27,.27,7)); D=[]; E=[]
    for c in C:
        f=c[3:]; r=np.cross([0,1,0],f); r=r/max(np.linalg.norm(r),1e-6); u=np.cross(f,r); d=f+gx.reshape(-1,1)*r+gy.reshape(-1,1)*u; D.append(d/np.linalg.norm(d,axis=1)[:,None]); E.append(np.repeat(c[None,:3],len(d),0))
    D,E=np.ascontiguousarray(np.concatenate(D)),np.ascontiguousarray(np.concatenate(E)); a,b,c_=np.zeros(len(D)),np.zeros(len(D)),np.zeros(len(D),np.int64)
    hr.DOWN.look(len(D),E.ctypes.data,D.ctypes.data,len(P),P.ctypes.data,a.ctypes.data,c_.ctypes.data); hr.DOWN.look(len(D),E.ctypes.data,D.ctypes.data,len(O),O.ctypes.data,b.ctypes.data,c_.ctypes.data)
    bad=(a<SKY)&(b>=25000) if SKY else (a<b*.6-150)&(b<25000); share=bad.reshape(len(C),-1).mean(1); out=[f'{st}: {len(C)} cameras, {(share>.2).sum()} with a fifth blocked, {(share>.5).sum()} with half']
    hit=(E+D*a[:,None])[bad&np.repeat(share>.2,77)]
    if len(hit):
        k=np.round(hit/1500).astype(int); u,n=np.unique(k,axis=0,return_counts=True)
        for i in np.argsort(-n)[:5]:
            q=hit[(k==u[i]).all(1)]; w=np.flatnonzero(share>.2); out.append(f'    {n[i]} rays at {q.min(0).round().astype(int).tolist()} .. {q.max(0).round().astype(int).tolist()}')
        w=np.argsort(-share)[:2]; out+=[f'    worst: {share[i]:.0%} from {C[i].tolist()}' for i in w]
    return '\n'.join(out)
if __name__=='__main__':
    with multiprocessing.get_context('fork').Pool(int(os.environ.get('JOBS',2))) as p:
        for o in p.imap(go,stages): print(o,flush=True)
