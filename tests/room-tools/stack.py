# surfaces below a point, from above, old and new
import sys,os,numpy as np; exec(open(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/faces.py').read().split('def show')[0].replace("sys.argv[2]","'0,1,0,1,0,1'"))
for a in sys.argv[2:]:
    x,z=map(float,a.split(',')); 
    for nm,(P,U,L,w,pics) in (('old',old),('new',new)):
        n=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0])*(-1 if nm=='old' else 1); y=20000.; out=[]
        for _ in range(12):
            h,d=hr.highest(np.array([[x,y,z]]),P)
            if h[0]<0: break
            y-=d[0]; i=h[0]; out.append((round(y),'up' if n[i,1]>0 else 'down',np.asarray(pics[w[i]]).shape[:2],round(float(np.asarray(pics[w[i]])[...,:3].mean())),round(float(L[i].mean()),2),'OLD' if nm=='new' and key(P[i]) in S0 else ''))
        if nm=='old': S0={key(t) for t in P}
        print(nm,a,out)
