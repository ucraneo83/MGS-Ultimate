# the finished room with its light from above, beside the original with its light
import sys,struct,numpy as np; from pathlib import Path; from PIL import Image
R='/mnt/d/ClaudeCode/MGS-Ultimate/'; sys.path[:0]=[R+'shared/model-validator',R+'shared/asset-converter',__import__('os').path.expanduser('~/mgs/mgsone-recomp/scripts')]; from draw_model import draw; import hd_rooms
b=open(R+f'assets-local/derived/hd/room-{sys.argv[1]}.bin','rb').read(); L=struct.unpack_from('<I',b,16)[0]; b=b[20:20+L]
_,a,p,nv,nt,nx,_=struct.unpack_from('<8s6I',b); o=32+p*12; v=np.frombuffer(b,np.dtype([('p','<i2',3),('s','<i2'),('uv','<f4',2),('n','u1',4),('b','u1',4),('w','u1',4)]),nv,o); o+=nv*28; t=np.frombuffer(b,'<u4',nt*4,o).reshape(-1,4); o+=nt*16; x=np.frombuffer(b,'<u4',nx*4,o).reshape(-1,4).astype(int); o+=nx*16
P=v['p']/np.where(v['s']>0,v['s'],16)[:,None].astype(float); im=[np.frombuffer(b,np.uint8,int(w*h*4),o+int(z)).reshape(h,w,4) for w,h,z,_ in x]
def view(T,UV,X,LT,cut,box,look):
    m=T.max(1)[:,1]<cut; T,UV,LT=T[m],UV[m],LT[m]; X=[q for q,k in zip(X,m) if k]; Y=[]
    for q,l in zip(X,LT.mean(1)): Y.append(q)
    V=T@look.T; img=np.zeros((box[3],box[2],3)); zb=np.full(img.shape[:2],-1e9); k=box[4]
    S=np.stack([(V[...,0]-box[0])*k,(V[...,1]-box[1])*k,V[...,2]],-1)
    for i in range(len(S)):
        (x0,y0,z0),(x1,y1,z1),(x2,y2,z2)=S[i]; d=(x1-x0)*(y2-y0)-(x2-x0)*(y1-y0)
        if abs(d)<1e-6: continue
        ax,bx,ay,by=max(0,int(min(x0,x1,x2))),min(box[2],int(max(x0,x1,x2))+2),max(0,int(min(y0,y1,y2))),min(box[3],int(max(y0,y1,y2))+2)
        if ax>=bx or ay>=by: continue
        yy,xx=np.mgrid[ay:by,ax:bx]+0.; B=((xx-x0)*(y2-y0)-(x2-x0)*(yy-y0))/d; G=((x1-x0)*(yy-y0)-(xx-x0)*(y1-y0))/d; A=1-B-G; z=A*z0+B*z1+G*z2; m=(A>=-1e-6)&(B>=-1e-6)&(G>=-1e-6)&(z>zb[ay:by,ax:bx])
        if not m.any(): continue
        t_=Y[i]; u=A[m]*UV[i,0,0]+B[m]*UV[i,1,0]+G[m]*UV[i,2,0]; w=A[m]*UV[i,0,1]+B[m]*UV[i,1,1]+G[m]*UV[i,2,1]; px=t_[(w*t_.shape[0]).astype(int)%t_.shape[0],(u*t_.shape[1]).astype(int)%t_.shape[1]]; l=A[m][:,None]*LT[i,0]+B[m][:,None]*LT[i,1]+G[m][:,None]*LT[i,2]; ok=px[:,3]>100; Yy,Xx=np.nonzero(m); Yy,Xx=Yy[ok]+ay,Xx[ok]+ax
        img[Yy,Xx]=np.clip(px[ok,:3]*l[ok]/128,0,255); zb[Yy,Xx]=z[m][ok]
    return Image.fromarray(img.astype(np.uint8))
S0=Path(__import__('os').path.expanduser('~/mgs/mgsone-recomp/scripts')); H=hd_rooms.ROOMS[sys.argv[1]]; O=hd_rooms.Original(S0,Path(R+'assets-local/derived/mgs1-cache'),Path(R+f'builds/windows/tests/{sys.argv[2]}/states/quick_slot_0.ps1s'),H['asset']); q=O.quads
pic={k:O.picture(k) for k in set(O.ids)}; T0=np.concatenate([q[:,[0,1,2]],q[:,[0,2,3]]]); U0=np.concatenate([O.uv[:,[0,1,2]],O.uv[:,[0,2,3]]]); L0=np.concatenate([O.light[:,[0,1,2]],O.light[:,[0,2,3]]]); X0=[pic[k] for k in O.ids]*2
T1=P[t[:,:3]]; U1=v['uv'][t[:,:3]].astype(float); L1=v['n'][:,:3][t[:,:3]]*2.; X1=[im[i] for i in t[:,3]]
look=np.array([[0,0,1],[1,0,0],[0,1,0.]]); lo,hi=q.reshape(-1,3).min(0),q.reshape(-1,3).max(0); k=min(1580/(hi[2]-lo[2]+1000),800/(hi[0]-lo[0]+1000)); box=(lo[2]-500,lo[0]-500,1580,int((hi[0]-lo[0]+1000)*k),k); cut=float(sys.argv[3])
A,B=view(T0,U0,X0,L0,cut,box,look),view(T1,U1,X1,L1,cut,box,look); I=Image.new('RGB',(1600,A.size[1]*2+10)); I.paste(A,(10,0)); I.paste(B,(10,A.size[1]+10)); I=I.point(lambda c:min(255,int((c/255)**.7*255))); I.save(R+'builds/windows/tests/roomtop.png'); print(I.size)
