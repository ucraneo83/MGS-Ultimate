# flo.py stage: connected new pieces which touch nothing else (by boxes, 40 units) and hang more than 300 over the floor
import sys; ST=sys.argv[1]; SP=(__import__('os').environ['MGS_TOOLS']+'/')
sys.argv=['x',ST]; exec(open(SP+'gaps2.py').read().split('def go(')[0]); exec(open(SP+'rooms2.py').read()); H=rv.hd_rooms
new,old=both_rooms(ST); P=new[0]; g=H.together(P); K,ix=np.unique(g,return_inverse=True); lo=np.full((len(K),3),1e9); hi=-lo
np.minimum.at(lo,ix,P.min(1)); np.maximum.at(hi,ix,P.max(1)); pt=P.mean(1)
m=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); fl=P[m[:,1]>.7*np.linalg.norm(m,axis=1)]
for i in range(len(K)):
    s=hi[i]-lo[i]
    if s.max()<200 or s.max()>4500: continue
    near=((lo<hi[i]+40)&(hi>lo[i]-40)).all(1); near[i]=False
    others=P[near[ix]]; touch=((others.min(1)<hi[i]+40)&(others.max(1)>lo[i]-40)).all(1).any() if len(others) else False
    if touch: continue
    h,d=H.highest(np.array([[(lo[i,0]+hi[i,0])/2,lo[i,1]-5,(lo[i,2]+hi[i,2])/2]]),fl)
    if h[0]<0 or d[0]>300: print(ST,lo[i].round().astype(int).tolist(),hi[i].round().astype(int).tolist(),(ix==i).sum(),'over the floor',round(float(d[0])) if h[0]>=0 else 'nothing below')
