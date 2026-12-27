# tk.py stage...: kept faces of the original which are see-through there
import sys,pickle,struct; from pathlib import Path; import numpy as np
P0='/mnt/d/ClaudeCode/MGS-Ultimate/'; sys.path[:0]=[P0+'shared/asset-converter',P0+'shared/model-validator']; import hd_rooms as h, room_view as rv
S=__import__('os').path.expanduser('~/mgs/mgsone-recomp/scripts'); C=Path(P0+'assets-local/derived/mgs1-cache')
for st in sys.argv[1:]:
    n=0; k=0; ids={}
    for tiles in ([a for a,_ in h.TILES[st]] if st in h.TILES else [()]):
        try: o=h.Original(S,C,Path(P0+f'builds/windows/tests/rs_{st}/states/quick_slot_0.ps1s'),h.STAGES[st].get('zones',()) if not tiles else (),tiles)
        except SystemExit: continue
        ch=pickle.load(open(__import__('os').path.expanduser(f'~/mgs/rooms/{st}.pkl'),'rb'))[0]; new=set()
        for c in ch:
            if tiles and c[0] not in tiles: continue
            b=c[1]; _,_,parts,nv,nt,nx,_=struct.unpack_from('<8s6I',b); e=32+parts*12
            v=np.frombuffer(b,np.dtype([('p','<i2',3),('s','<i2'),('r','u1',20)]),nv,e); t=np.frombuffer(b,'<u4',nt*4,e+nv*28).reshape(-1,4).astype(int)
            p=v['p']*np.where(v['s']>0,1./np.maximum(v['s'],1),np.where(v['s']<0,-v['s'].astype(float),1/16))[:,None]; new|={tuple(x) for x in np.round(np.sort(p[t[:,:3]].reshape(-1,9)[:, [0,3,6]],1).round()).astype(int).tolist()} if 0 else {tuple(sorted(map(tuple,x))) for x in p[t[:,:3]].round().astype(int).tolist()}
        for i in np.flatnonzero(o.clear):
            q=o.quads[i].round().astype(int).tolist(); n+=1
            if tuple(sorted((tuple(q[0]),tuple(q[2]),tuple(q[1])))) in new: k+=1; ids[hex(o.ids[i])]=ids.get(hex(o.ids[i]),0)+1
    print(st,n,'see-through,',k,'kept',ids,flush=True)
