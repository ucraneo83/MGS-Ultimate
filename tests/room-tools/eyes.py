# eyes.py <stage> <pose file name> : from the game's own cameras, which new pieces stand before what the original shows
import sys,os,numpy as np; exec(open(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/faces.py').read().split('def show')[0].replace("sys.argv[2]","'0,1,0,1,0,1'"))
import re; st=sys.argv[1]; E={}
for l in open(R+'builds/windows/tests/'+sys.argv[2],errors='replace'):
    w=l.split()
    if len(w)>19 and w[1]=='camera':
        v=np.array(list(map(float,w[4:20]))); M=v.reshape(4,4)[:3,:3].T; t=v[12:15]
        if abs(np.linalg.det(M))<.2: continue
        e=-np.linalg.solve(M,t); k=tuple((e/250).round())+tuple((M[2]*4).round())
        E.setdefault(k,[float(w[2]),e,M,0])[3]+=1
P,O=new[0],old[0]; NN=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); ON=-np.cross(O[:,1]-O[:,0],O[:,2]-O[:,0]); g=hr.together(P); bad=0
for h,e,M,n in E.values():
    D=np.array([[x,y,h] for y in range(-90,91,20) for x in range(-150,151,25)],float)@M; D/=np.linalg.norm(D,axis=1)[:,None]; H={}; tot=0
    A=P[(NN*(e-P[:,0])).sum(1)>0]; gi=np.flatnonzero((NN*(e-P[:,0])).sum(1)>0); B=O[(ON*(e-O[:,0])).sum(1)>0]
    for d in D:
        a,i=hr.ray(A,e,d,25000); b,j=hr.ray(B,e,d,25000)
        if i>=0 and j>=0 and a<b*.6-150: H.setdefault(int(g[gi[i]]),[]).append((a,gi[i])); tot+=1
    if tot>.2*len(D):
        bad+=1; print(st,'eye',e.round().astype(int).tolist(),'look',M[2].round(2).tolist(),'blocked %d%%'%(100*tot/len(D)))
        for k,v in sorted(H.items(),key=lambda z:-len(z[1]))[:3]: q=P[[i for _,i in v]].reshape(-1,3); print('    piece of',(g==k).sum(),'rays',len(v),'nearest',round(min(v)[0]),'faces',q.min(0).astype(int).tolist(),q.max(0).astype(int).tolist())
print(st,len(E),'cameras,',bad,'with a fifth of the view blocked')
