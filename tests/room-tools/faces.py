# near.py <stage> x0,x1,y0,y1,z0,z1 : faces of the original in a box, and which of them stay
import sys,os,numpy as np; R='/mnt/d/ClaudeCode/MGS-Ultimate/'; sys.path[:0]=[R+'shared/model-validator',R+'shared/asset-converter']; import room_view as rv,hd_rooms as hr
from pathlib import Path
st=sys.argv[1]; b=np.array(list(map(float,sys.argv[2].split(',')))).reshape(3,2); new,g=rv.new_room(os.path.expanduser('~/mgs/')+os.environ.get('RD','rooms-w'),st); old,ow=rv.old_room(os.path.expanduser('~/mgs/mgsone-recomp/scripts'),Path(R+'assets-local/derived/mgs1-cache'),R+'builds/windows/tests',st)
key=lambda t: tuple(sorted(map(tuple,np.round(t/4).astype(int).tolist()))); S={key(t) for t in new[0]}
def show(P,w,name,mark):
    k=((P>b[:,0])&(P<b[:,1])).all((1,2)); n=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); n/=np.maximum(np.linalg.norm(n,axis=1),1e-9)[:,None]; print(name,k.sum())
    for i in np.flatnonzero(k)[:40]: print('   ',P[i].min(0).astype(int).tolist(),P[i].max(0).astype(int).tolist(),'n',n[i].round(1).tolist(),mark(i))
show(old[0],old[3],'old',lambda i:(int(ow[i]),ow[i] in g,'STAYS' if key(old[0][i]) in S else '')); show(new[0],new[3],'new',lambda i:'')
