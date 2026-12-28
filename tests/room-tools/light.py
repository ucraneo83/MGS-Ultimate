# light.py <folder of room files under ~/mgs> <stage> ... : from the recorded cameras, where the new room shows light and the original is black,
# and where the original shows light and the new room is black. The worst cameras of each, as pairs in <stage>_light.png beside the tours with SAVE=<folder>
import sys,os,json,numpy as np; os.environ['RD']=sys.argv[1]; H=os.path.dirname(os.path.abspath(__file__)); stages=sys.argv[2:]; sys.argv=['x','','0,1,0,1,0,1']
from PIL import Image
for st in stages:
    sys.argv[1]=st; g={'__file__':H+'/faces.py','__name__':'x'}
    try: exec(open(H+'/faces.py').read().split('def show')[0],g)
    except Exception as e: print(st,repr(e)[:90],flush=True); continue
    new,old=g['new'],g['old']; import room_view as rv
    C=np.array(json.load(open(g['R']+'assets-local/derived/cameras.json')).get(st,[]),float).reshape(-1,6)
    if not len(C): print(st,'no cameras',flush=True); continue
    C=C[np.unique(np.linspace(0,len(C)-1,min(len(C),int(os.environ.get('N',90)))).astype(int))]
    rows=[]
    for c in C:
        if abs(c[4])>.98*np.linalg.norm(c[3:]): c=c+[0,0,0,.05,0,.05]
        a,b=(rv.shot(r,c[:3],c[:3]+c[3:]*1000,(96,54),k).astype(float) for r,k in ((old,1),(new,-1)))
        void=[(x[...,0]>250)&(x[...,1]<5)&(x[...,2]>250) for x in (a,b)]
        a[void[0]]=0; b[void[1]]=0
        blur=lambda x: sum(np.roll(x.mean(2),(i,j),(0,1)) for i in (-1,0,1) for j in (-1,0,1))/9
        a,b=blur(a),blur(b); rows.append((((a<3)&(b>14)&~void[0]).mean(),((a>14)&(b<3)).mean()))
    rows=np.array(rows); print(f'{st}: {len(C)} cameras, light where the original is black {rows[:,0].mean():.1%} (worst {rows[:,0].max():.0%}), black where it has light {rows[:,1].mean():.1%} (worst {rows[:,1].max():.0%})',flush=True)
    if os.environ.get('SAVE'):
        pick=list(dict.fromkeys(np.argsort(-rows[:,0])[:3].tolist()+np.argsort(-rows[:,1])[:3].tolist())); out=Image.new('RGB',(1280,360*len(pick)))
        for n,i in enumerate(pick):
            c=C[i]+([0,0,0,.05,0,.05] if abs(C[i][4])>.98*np.linalg.norm(C[i][3:]) else 0)
            for m,(r,k) in enumerate(((old,1),(new,-1))): out.paste(Image.fromarray(np.clip(rv.shot(r,c[:3],c[:3]+c[3:]*1000,(640,360),k).astype(float)*1.8,0,255).astype(np.uint8)),(m*640,n*360))
            print('   ',C[i].round(2).tolist(),rows[i].round(2).tolist())
        out.save(os.path.join(os.environ['SAVE'],st+'_light.png'))
