# px.py <stage> <pose file> <frame> x,y ... : what the new room shows at these pixels of a 1280x720 picture (film: 896 high with bars), and a render from there
import sys,os,numpy as np; H='/mnt/d/ClaudeCode/MGS-Ultimate/tests/room-tools'; a=sys.argv[:]; st=a[1]; sys.argv=['x',st,'0,1,0,1,0,1']; g={'__file__':H+'/faces.py','__name__':'x'}
exec(open(H+'/faces.py').read().split('def show')[0],g); new,old,hr=g['new'],g['old'],g['hr']; import room_view as rv; from PIL import Image
best=None
for l in open(g['R']+'builds/windows/tests/'+a[2],errors='replace'):
    w=l.split()
    if len(w)>19 and w[1]=='camera' and int(w[0])<=int(a[3]):
        v=np.array(list(map(float,w[4:20]))); M=v.reshape(4,4)[:3,:3].T
        if abs(np.linalg.det(M))>.2: best=(int(w[0]),float(w[2]),M,v[12:15])
f,h,M,t=best; e=-np.linalg.solve(M,t); D=M/np.linalg.norm(M,axis=1)[:,None]; print(f,'h',h,e.round(),D[2].round(2)); P=np.ascontiguousarray(new[0],float)
im=rv.shot(new,e,e+D[2]*1000,(1280,720),-1); Image.fromarray(np.clip(im.astype(float)*3,0,255).astype(np.uint8)).save(g['R']+'builds/windows/tests/tours/k.png')
for s in a[4:]:
    x,y=map(float,s.split(',')); r=np.cross([0,1.,0],D[2]); r/=np.linalg.norm(r); u=np.cross(D[2],r); d=D[2]+r*(x-640)/(1280*.95)-u*(y-360)/(1280*.95); d/=np.linalg.norm(d); o,k=e.copy(),0
    print(s)
    while k<6:
        q,i=hr.ray(P,o,d,25000)
        if i<0: break
        T=P[i]; n=np.cross(T[1]-T[0],T[2]-T[0]); im=np.asarray(new[4][new[3][i]]); print('   ',i,round(q),T.round().astype(int).tolist(),'front' if n@d<0 else 'back',im.shape,im[...,:3].mean((0,1)).round().tolist(),'soft' if (im[...,3]<232).mean()>.04 else ''); o=o+d*(q+3); k+=1
