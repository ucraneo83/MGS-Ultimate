# holes.py <stage> [views on the sheet] : from the walkable spots, what is seen from behind (red) or missing (magenta) in the new room
import sys,os,numpy as np,struct; R='/mnt/d/ClaudeCode/MGS-Ultimate/'; T=R+'builds/windows/tests/'; sys.path[:0]=[R+'shared/model-validator',R+'shared/asset-converter',os.path.dirname(os.path.abspath(__file__))]
import room_view as rv,hd_rooms as hr; from pathlib import Path; from PIL import Image,ImageDraw
src=open(R+'tests/room-tools/rooms2.py').read().split('def tile_rooms')[0]; exec(src)
import inspect
s=inspect.getsource(rv.shot).replace('def shot(','def deep(').replace('return out','return out,z'); exec(s,rv.__dict__)
st=sys.argv[1]; n=int(sys.argv[2]) if len(sys.argv)>2 else 12; new,old=both_rooms(st)
zsrc=open(os.path.dirname(os.path.abspath(__file__))+'/zones.py').read().split("if __name__")[0].replace('D:/ClaudeCode',"/mnt/d/ClaudeCode"); exec(zsrc)
fr=hr.STAGES.get(st,{}).get('state','rs_'+st); Z=zones(load(T+fr+'/states/quick_slot_0.ps1s')); P=[]
for q in (Z[0][3] if Z else []):
    x,z,y,w,h=q[:5]
    for i in range(max(1,round(w/1000))):
        for j in range(max(1,round(h/1000))):
            a,b=max(1,round(w/1000)),max(1,round(h/1000)); P.append((x-w+(2*i+1)*w/a,y,z-h+(2*j+1)*h/b))
if not P: P=[tuple(p) for p in rv.places(old,24)]
P=np.array(P,float); step=max(1,len(P)//60); P=P[::step]
F,U,L,W,pics=new; m=len(F); red=np.full((4,4,4),255,np.uint8); red[...,1:3]=0
back=(np.concatenate([F,F[:,[0,2,1]]]),np.concatenate([U,U[:,[0,2,1]]]),np.concatenate([L,np.ones_like(L)]),np.concatenate([W,np.full(m,len(pics))]),pics+[red])
hole=np.array([not isinstance(a,type(None)) and (np.asarray(a)[...,3]<100).mean()>.03 for a in pics])
has2=set(); K=[tuple(sorted(map(tuple,x.tolist()))) for x in np.round(F).astype(int)]; NN=np.cross(F[:,1]-F[:,0],F[:,2]-F[:,0]); SG=np.sign(NN[np.arange(m),np.abs(NN).argmax(1)]); has2={(k,s) for k,s in zip(K,SG)}
two=np.array([(k,-s) in has2 for k,s in zip(K,SG)]); keep=np.concatenate([np.ones(m,bool),~hole[W]&~two]); back=(back[0][keep],back[1][keep],back[2][keep],back[3][keep],back[4]); V=[]; BL=[]; INV=True
for p in P:
    c=[(p+[0,1300,0],p+[np.sin(a)*2000,1100,np.cos(a)*2000]) for a in np.radians([10,100,190,280])]+[(p+[0,6500,4200],p+[0,400,0])]
    for n_,(eye,to) in enumerate(c):
        a,za=rv.deep(old,eye,to,(160,100),1); g,zg=rv.deep(new,eye,to,(160,100),-1)
        da,dg=(1/np.maximum(z,1e-9) if INV else np.where(z>0,z,1e9) for z in (za,zg)); see=np.abs(a.astype(int)-[255,0,255]).sum(2)>4
        v=(see&(dg>da*1.25+900)).mean(); b=0
        if n_==4: BL.append(((see&(dg<da*.8-300)).mean(),eye,to))
        if n_<4: q=rv.shot(back,eye,to,(160,100),-1).astype(int); b=((q[...,0]>250)&(q[...,1]<3)&(q[...,2]<3)&see&(dg>da*1.1+400)).mean()
        V.append((b,b,v,eye,to))
BL.sort(key=lambda v:-v[0]); V=[(x+1,x,0.,e,t_) for x,e,t_ in BL if x>.12][:6]+V; print(st,'camera blocked by more than 12%%: %d of %d'%(sum(x>.12 for x,_,_ in BL),len(BL)))
V.sort(key=lambda v:-v[0]); print(st,len(P),'spots; views with >2%% from behind: %d, missing: %d of %d'%(sum(v[1]>.02 for v in V),sum(v[2]>.02 for v in V),len(V)))
pick=[]; 
for v in V:
    if v[0]>.02 and all(np.linalg.norm(v[3]-u[3])>1500 or (v[4]-v[3])@(u[4]-u[3])<0 for u in pick): pick.append(v)
    if len(pick)==n: break
if pick:
    O=Image.new('RGB',(1920,-(-len(pick)//3)*214)); d=ImageDraw.Draw(O)
    for k,(s,b,v,eye,to) in enumerate(pick):
        third=new if eye[1]-to[1]>1000 else back
        x,y=k%3*640,k//3*214
        for j,(r,c) in enumerate(((old,1),(third,-1))): O.paste(Image.fromarray(np.clip(rv.shot(r,eye,to,(318,200),c).astype(float)*2,0,255).astype(np.uint8)),(x+j*320,y+12))
        d.text((x+2,y),'%s eye %d,%d,%d to %d,%d,%d  behind %.0f%% missing %.0f%%'%(st,*eye,*to,b*100,v*100),fill=(255,255,0))
    O.save(T+f'tours/holes_{st}.png')
