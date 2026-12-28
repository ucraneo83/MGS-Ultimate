# missing.py <folder of room files under ~/mgs> <stage> ... : from the cameras recorded in play and films, where the original shows something and the
# new room nothing until much farther: a thing which was lost. Pieces of 700 units, the largest first
import sys,os,json,numpy as np; os.environ['RD']=sys.argv[1]; H=os.path.dirname(os.path.abspath(__file__)); stages=sys.argv[2:]; sys.argv=['x','','0,1,0,1,0,1']
for st in stages:
    sys.argv[1]=st; g={'__file__':H+'/faces.py','__name__':'x'}
    try: exec(open(H+'/faces.py').read().split('def show')[0],g)
    except Exception as e: print(st,repr(e)[:90],flush=True); continue
    hr,new,old=g['hr'],g['new'],g['old']; C=np.array(json.load(open(g['R']+'assets-local/derived/cameras.json')).get(st,[]),float).reshape(-1,6)
    if not len(C): print(st,'no cameras',flush=True); continue
    dim=np.array([np.asarray(a)[...,:3].max()<8 for a in old[4]])[old[3]]; holes=np.array([(np.asarray(a)[...,3]<200).mean()>.03 for a in old[4]])[old[3]]
    P=np.ascontiguousarray(new[0],float); O=np.ascontiguousarray(old[0][~holes][:,[0,2,1]],float); dim=dim[~holes]
    x,y=(a.reshape(-1,1) for a in np.meshgrid(np.linspace(-.48,.48,13),np.linspace(-.27,.27,9))); r=np.cross([0,1.,0],C[:,3:]); r/=np.maximum(np.linalg.norm(r,axis=1),1e-6)[:,None]; u=np.cross(C[:,3:],r)
    D=(C[:,None,3:]+x*r[:,None]+y*u[:,None]).reshape(-1,3); D=np.ascontiguousarray(D/np.linalg.norm(D,axis=1)[:,None]); E=np.ascontiguousarray(np.repeat(C[:,:3],len(x),0)); a,b=np.zeros(len(D)),np.zeros(len(D)); i,j=np.full(len(D),-1,np.int64),np.full(len(D),-1,np.int64)
    hr.DOWN.look(len(D),E.ctypes.data,D.ctypes.data,len(P),P.ctypes.data,a.ctypes.data,i.ctypes.data); hr.DOWN.look(len(D),E.ctypes.data,D.ctypes.data,len(O),O.ctypes.data,b.ctypes.data,j.ctypes.data)
    bad=(j>=0)&~dim[np.maximum(j,0)]&(b<20000)&(a>b+700); hit=(E+D*b[:,None])[bad]; print(f'{st}: {len(C)} cameras, {bad.mean():.2%} of the picture lost',flush=True)
    if len(hit):
        k,n=np.unique(np.round(hit/700).astype(int),axis=0,return_counts=True)
        for q in np.argsort(-n)[:6]: print('    ',n[q],'rays at',(k[q]*700).tolist(),flush=True)
