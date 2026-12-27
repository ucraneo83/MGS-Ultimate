# ovw.py stage group ids... : original from high above and each raw model beside it
import sys,numpy as np,glob; sys.path[:0]=['/mnt/d/ClaudeCode/MGS-Ultimate/shared/model-validator','/mnt/d/ClaudeCode/MGS-Ultimate/shared/asset-converter']; import room_view as rv,tts_extract,tts_model; from PIL import Image,ImageDraw; from pathlib import Path
R='/mnt/d/ClaudeCode/MGS-Ultimate/'; d=tts_extract.Discs(glob.glob(R+'assets-local/twin-snakes/disc1/*.iso')[0],R+'assets-local/derived/twin-snakes-disc2.iso')
old,_=rv.old_room(__import__('os').path.expanduser('~/mgs/mgsone-recomp/scripts'),Path(R+'assets-local/derived/mgs1-cache'),R+'builds/windows/tests',sys.argv[1]); f=d.group(sys.argv[2]); L=[(sys.argv[1],old,1)]
for a in sys.argv[3:]:
    m=tts_model.Model(f[int(a,16)]); im=tts_model.textures(f[0x13000000|m.archive]); P,U,w,pics,num=[],[],[],[],{}
    for g in m.groups:
        t=g['textures'][1]
        if t not in num: W,H,px,_=im.get(t,(1,1,b'\x80\x80\x80\xff',0)); num[t]=len(pics); pics.append(np.frombuffer(px,np.uint8).reshape(H,W,4))
        for x in g['triangles']: P.append([g['corners'][k]['p'] for k in x]); U.append([g['corners'][k]['uv'] for k in x]); w.append(num[t])
    P=np.array(P,float); L.append((a,(P,np.array(U,float),np.ones_like(P),np.array(w),pics),-1))
c=np.array([(old[0].reshape(-1,3).min(0)+old[0].reshape(-1,3).max(0))/2]).ravel(); c=np.array([0,0,0.]) if 'zero' in sys.argv else c; S=Image.new('RGB',(1600,800*((len(L)+1)//2)))
for k,(n,r,cu) in enumerate(L): i=Image.fromarray(rv.shot(r,np.array([0,60000,-1.]),np.array([0,0,0.]),(798,798),cu)); ImageDraw.Draw(i).text((5,5),n,fill=(255,255,0)); S.paste(i,(k%2*800,k//2*800))
S.save(R+'builds/windows/tests/v3.png')
