# tv.py out stage assets(comma) ex ey ez tx ty tz ... : pieces of a tile stage in their own measure, new | original
import sys; av=sys.argv[1:]; OUT,st,A=av[0],av[1],list(map(int,av[2].split(','))); E=np=None
import numpy as np, pickle, struct; from pathlib import Path; from PIL import Image
P0='/mnt/d/ClaudeCode/MGS-Ultimate/'; sys.path[:0]=[P0+'shared/model-validator',P0+'shared/asset-converter']; import room_view as rv, hd_rooms as h, os
chunks,own=pickle.load(open(__import__('os').path.expanduser('~/mgs/')+os.environ.get('RD','rooms')+f'/{st}.pkl','rb'))[:2]; chunks=[c for c in chunks if c[0] in A]
pickle.dump((chunks,own),open(__import__('os').path.expanduser('~/mgs/t/tvtmp/zz.pkl'),'wb')); new,_=rv.new_room(__import__('os').path.expanduser('~/mgs/t/tvtmp'),'zz')
o=h.Original(__import__('os').path.expanduser('~/mgs/mgsone-recomp/scripts'),Path(P0+'assets-local/derived/mgs1-cache'),Path(P0+f'builds/windows/tests/rs_{st}/states/quick_slot_0.ps1s'),tiles=A)
ids=sorted(set(o.ids)); both=lambda a: np.concatenate([a[:,[0,1,2]],a[:,[0,2,3]]]); old=(both(o.quads),both(o.uv),both(o.light)/128,np.array([ids.index(k) for k in o.ids]*2),[o.picture(i) for i in ids])
v=np.array(list(map(float,av[3:]))).reshape(-1,2,3); S=Image.new('RGB',(1600,460*len(v)))
for i,(e,t) in enumerate(v):
    for j,r in enumerate((new,old)): S.paste(Image.fromarray(rv.shot(r,e,t,(796,456),1 if j else -1)),(j*800,i*460))
S.save(P0+'builds/windows/tests/'+OUT)
