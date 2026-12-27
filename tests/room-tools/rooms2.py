import os
def both_rooms(st,rooms=__import__('os').path.expanduser('~/mgs/')+os.environ.get('RD','rooms')):
    """the new room with the original's models which stay, and the original"""
    old,owner=rv.old_room(__import__('os').path.expanduser('~/mgs/mgsone-recomp/scripts'),Path(R+'assets-local/derived/mgs1-cache'),R+'builds/windows/tests',st); new,gone=rv.new_room(rooms,st); stay=~np.isin(owner,list(gone))
    new=[np.concatenate([n,o[stay][:,[0,2,1]] if o.ndim>1 else o[stay]+len(new[4])]) for n,o in zip(new[:4],old[:4])]+[new[4]+old[4]]; return new,old

def tile_rooms(st):
    """a stage of repeated pieces, every piece in all its places: new and original triangles"""
    import pickle
    hr=rv.hd_rooms; old,new=[],[]; both=lambda a: np.concatenate([a[:,[0,1,2]],a[:,[0,2,3]]])
    full,_=rv.new_room.__globals__,0
    import types
    chunks,pics=pickle.load(open(__import__('os').path.expanduser('~/mgs/')+os.environ.get('RD','rooms')+f'/{st}.pkl','rb'))[:2]
    rd={}
    for c in chunks: rd.setdefault(c[0],[]).append(c[1])
    import struct
    for assets,_ in hr.TILES[st]:
        for a in assets:
            try: o=hr.Original(__import__('os').path.expanduser('~/mgs/mgsone-recomp/scripts'),Path(R+'assets-local/derived/mgs1-cache'),Path(R+f'builds/windows/tests/rs_{st}/states/quick_slot_0.ps1s'),tiles=(a,))
            except SystemExit: continue
            q=both(o.quads); n=[]
            for b in rd.get(a,[]):
                _,_,parts,nv,nt,nx,_=struct.unpack_from('<8s6I',b); e=32+parts*12
                v=np.frombuffer(b,np.dtype([('p','<i2',3),('s','<i2'),('r','u1',20)]),nv,e); t=np.frombuffer(b,'<u4',nt*4,e+nv*28).reshape(-1,4).astype(int)
                p=v['p']*np.where(v['s']>0,1./np.maximum(v['s'],1),np.where(v['s']<0,-v['s'].astype(float),1/16))[:,None]; n.append(p[t[:,:3]])
            for M,at in o.objects[a]:
                old.append(q@M.T+at); new+=[x@M.T+at for x in (n or [q[:,[0,2,1]]])]
    return np.concatenate(new),np.concatenate(old)
