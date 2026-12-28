# surfaces the tour's cameras see where the original shows nothing at all: by picture and height
import sys,os,json,numpy as np; H='/mnt/d/ClaudeCode/MGS-Ultimate/tests/room-tools'; st=sys.argv[1]; sys.argv=['x',st,'0,1,0,1,0,1']; g={'__file__':H+'/faces.py','__name__':'x'}
exec(open(H+'/faces.py').read().split('def show')[0],g); hr,new,old=g['hr'],g['new'],g['old']
C=[]
for l in open(f"{g['R']}builds/windows/tests/pose_to_{st}.txt",errors='replace'):
    w=l.split()
    if len(w)>19 and w[1]=='camera':
        v=np.array(list(map(float,w[4:20]))); M=v.reshape(4,4)[:3,:3].T
        if abs(np.linalg.det(M))>.2: C.append(np.r_[-np.linalg.solve(M,v[12:15]),M[2]/np.linalg.norm(M[2])])
C=np.unique(np.round(np.array(C),1),axis=0); P=np.ascontiguousarray(new[0],float); O=np.ascontiguousarray(old[0][:,[0,2,1]],float); dim=np.array([np.asarray(a)[...,:3].max()<8 for a in old[4]])[old[3]]
x,y=(a.reshape(-1,1) for a in np.meshgrid(np.linspace(-.48,.48,25),np.linspace(-.27,.27,15))); r=np.cross([0,1.,0],C[:,3:]); r/=np.maximum(np.linalg.norm(r,axis=1),1e-6)[:,None]; u=np.cross(C[:,3:],r)
D=(C[:,None,3:]+x*r[:,None]+y*u[:,None]).reshape(-1,3); D=np.ascontiguousarray(D/np.linalg.norm(D,axis=1)[:,None]); E=np.ascontiguousarray(np.repeat(C[:,:3],len(x),0)); a,b=np.zeros(len(D)),np.zeros(len(D)); i,j=np.full(len(D),-1,np.int64),np.full(len(D),-1,np.int64)
hr.DOWN.look(len(D),E.ctypes.data,D.ctypes.data,len(P),P.ctypes.data,a.ctypes.data,i.ctypes.data); hr.DOWN.look(len(D),E.ctypes.data,D.ctypes.data,len(O),O.ctypes.data,b.ctypes.data,j.ctypes.data)
lum=np.array([np.asarray(p)[...,:3].mean() for p in new[4]])[new[3]]*new[2].mean((1,2)); m=(i>=0)&((j<0)|dim[np.maximum(j,0)])&(lum[np.maximum(i,0)]>25)
print(st,len(C),'cameras',round(float(m.mean()),4)); t=i[m]; k,n=np.unique(t,return_counts=True); 
key={}
for q,c in zip(k,n): key.setdefault((int(new[3][q]),int(round(P[q][:,1].mean()/250)*250)),[0,[]]); key[(int(new[3][q]),int(round(P[q][:,1].mean()/250)*250))][0]+=c; key[(int(new[3][q]),int(round(P[q][:,1].mean()/250)*250))][1].append(q)
for kk,(c,qs) in sorted(key.items(),key=lambda z:-z[1][0])[:8]:
    q=P[qs].reshape(-1,3); print('  ',c,'rays, picture',kk[0],'height',kk[1],'light',lum[qs].mean().round(),'from',q.min(0).round().astype(int).tolist(),'to',q.max(0).round().astype(int).tolist(),'one:',P[qs[0]].round().astype(int).tolist())
