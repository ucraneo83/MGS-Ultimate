"""How much of each HD body would vanish if faces turned away were not drawn, seen from 26 sides.

    python3 one_sided.py            (WSL: numpy and gcc; reads assets-local/derived/hd/characters.mgshd.parts)

Prints per body the mean and the largest loss in percent. Bodies below 3% (never more than 12%) are in hd_machines.ONE_SIDED.
"""
import os,glob,struct,ctypes,subprocess,numpy as np
os.chdir(__import__('pathlib').Path(__file__).resolve().parents[2]); C='/tmp/zb.c'
open(C,'w').write('''
#include <math.h>
void zb(const float*t,int n,int S,float*all,float*front){for(int i=0;i<S*S;i++)all[i]=front[i]=1e9f;
for(int k=0;k<n;k++){const float*a=t+k*9,*b=a+3,*c=a+6;float ar=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]);if(fabsf(ar)<1e-6f)continue;
int x0=fmaxf(0,floorf(fminf(a[0],fminf(b[0],c[0])))),x1=fminf(S-1,ceilf(fmaxf(a[0],fmaxf(b[0],c[0])))),y0=fmaxf(0,floorf(fminf(a[1],fminf(b[1],c[1])))),y1=fminf(S-1,ceilf(fmaxf(a[1],fmaxf(b[1],c[1]))));
for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){float px=x+.5f,py=y+.5f;float w0=((b[0]-px)*(c[1]-py)-(b[1]-py)*(c[0]-px))/ar,w1=((c[0]-px)*(a[1]-py)-(c[1]-py)*(a[0]-px))/ar,w2=1-w0-w1;if(w0<-1e-4f||w1<-1e-4f||w2<-1e-4f)continue;
float z=w0*a[2]+w1*b[2]+w2*c[2];int i=y*S+x;if(z<all[i])all[i]=z;if(ar<0&&z<front[i])front[i]=z;}}}''')
subprocess.check_call(['gcc','-O2','-shared','-fPIC','-o','/tmp/zb.so',C,'-lm']); L=ctypes.CDLL('/tmp/zb.so'); S=128; R=[]
D=[np.array(d,float) for d in np.ndindex(3,3,3)]; D=[(d-1)/np.linalg.norm(d-1) for d in D if (d-1).any()]
for fn in sorted(glob.glob('assets-local/derived/hd/characters.mgshd.parts/*.bin')):
    b=open(fn,'rb').read(); k=struct.unpack_from('<I',b)[0]; Z=struct.unpack_from('<I',b,4*(k+3))[0]; b=b[4*(k+4):4*(k+4)+Z]
    _,a,p,nv,nt,nx,_=struct.unpack_from('<8s6I',b); o=32+p*12; v=np.frombuffer(b,np.dtype([('p','<i2',3),('s','<i2'),('uv','<f4',2),('n','i1',4),('b','u1',4),('w','u1',4)]),nv,o); o+=nv*28; t=np.frombuffer(b,'<u4',nt*4,o).reshape(-1,4); o+=nt*16; x=np.frombuffer(b,'<u4',nx*4,o).reshape(-1,4)
    fl=x[t[:,3],3]; one=bool((x[:,3]&4).any()); P=v['p']/np.where(v['s']>0,v['s'],16)[:,None].astype(float); T=P[t[:,:3]]; T=T[(fl&(1|8|16))==0] if ((fl&(1|8|16))==0).any() else T
    c=(T.reshape(-1,3).min(0)+T.reshape(-1,3).max(0))/2; r=np.linalg.norm(T.reshape(-1,3)-c,axis=1).max()+1e-6; loss=[]
    for d in D:
        u=np.cross(d,[0,1,0] if abs(d[1])<.9 else [1,0,0]); u/=np.linalg.norm(u); w=np.cross(d,u); q=(T-c)/r; s=np.stack([(q@u+1)*S/2,(q@w+1)*S/2,q@d],-1).astype(np.float32)
        A,F=np.empty((S*S,),np.float32),np.empty((S*S,),np.float32); L.zb(s.copy().ctypes.data_as(ctypes.c_void_p),len(s),S,A.ctypes.data_as(ctypes.c_void_p),F.ctypes.data_as(ctypes.c_void_p)); m=A<1e8; bad=(F-A>.04)&m; loss.append(bad.sum()/max(m.sum(),1))
    R.append((np.mean(loss),max(loss),os.path.basename(fn)[:-4],one,len(T)))
R.sort(); print('one-sided already:',[r[2] for r in R if r[3]]); print('models with under 1% loss:',sum(r[0]<.01 for r in R)); print(' | '.join(f'{r[2]} {r[0]*100:.1f}/{r[1]*100:.0f}' for r in R))
