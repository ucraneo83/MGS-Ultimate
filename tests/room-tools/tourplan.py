# tourplan.py <stage> [most] : places on the walkable fields of a stage -> tour_<stage>.txt ; prints how many and the run length
import sys,struct; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__))); from zones import *
st=sys.argv[1]; most=int(sys.argv[2]) if len(sys.argv)>2 else 140; fr=sys.argv[3] if len(sys.argv)>3 else 'rs_'+st; wait=int(sys.argv[4]) if len(sys.argv)>4 else 180; r=load(T+f'{fr}/states/quick_slot_0.ps1s'); Z=zones(r)
P=[]
for q in Z[0][3]:
    x,z,y,w,h=q[:5]; nx,nz=max(1,round(2*w/3200)),max(1,round(2*h/3200))
    for i in range(nx):
        for j in range(nz): P.append((x-w+(2*i+1)*w//nx,y+600,z-h+(2*j+1)*h//nz))
gap=600
while True:
    K=[]
    for p in P:
        if all(abs(p[0]-k[0])+abs(p[2]-k[2])>gap or abs(p[1]-k[1])>700 for k in K): K.append(p)
    if len(K)<=most: break
    gap=int(gap*1.2)
o=[K.pop(0)]
while K: k=min(K,key=lambda p:abs(p[0]-o[-1][0])+3*abs(p[1]-o[-1][1])+abs(p[2]-o[-1][2])); K.remove(k); o.append(k)
s=wait
maps=(1<<len(Z))-1 if len(Z)>1 else 0
open(T+f'tour_{st}.txt','w').write(f'{s} 60 {maps}\n'+''.join('%d %d %d\n'%p for p in o)); print(len(o),len(o)*60+wait+9400,'gap',gap,'maps',len(Z))
