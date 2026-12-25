# lum.py <run> <dump>: brightness of the film area in both, where either jumps
import sys,struct,re,glob,os,numpy as np
D='/mnt/d/ClaudeCode/MGS-Ultimate/builds/windows/tests/'; n,nd=sys.argv[1:3]
raw=np.memmap(D+n+'.rgb',np.uint8,'r'); w,h=struct.unpack_from('<2H',raw[4:8].tobytes()); r=8+w*h*3; A=raw[:len(raw)//r*r].reshape(-1,r); V=A[:,:4].copy().view('<u4')[:,0].astype(int)
O=np.array([A[i,8:].reshape(h,w,3)[int(h*.2):int(h*.6),int(w*.2):int(w*.8)].mean() for i in range(len(V))]); C={}
for p in glob.glob(D+nd+'/frame-*.ppm'):
    b=open(p,'rb').read(); m=re.match(rb'P6\s+(\d+)\s+(\d+)\s+(\d+)\s',b); W,H=int(m[1]),int(m[2]); c=np.frombuffer(b,np.uint8,W*H*3,m.end()).reshape(H,W,3); C[int(re.search(r'-(\d+)',os.path.basename(p))[1])]=c[int(H*.2):int(H*.6),int(W*.2):int(W*.8)].mean()
K=sorted(C); J=[k for a,k in zip(K,K[1:]) if abs(C[k]-C[a])>25]; J+=[int(V[i]) for i in range(1,len(V)) if V[i]>=K[0] and abs(O[i]-O[i-1])>25]; J=sorted(J); G=[]
for j in J:
    if not G or j-G[-1][1]>12: G.append([j,j])
    G[-1][1]=j
for a,b in G:
    t=range(a-4,b+14,2); print(a,'ours   ',*[f'{O[int(np.abs(V-x).argmin())]:4.0f}' for x in t]); print(' '*5,'console',*[f'{C[min(K,key=lambda k:abs(k-x))]:4.0f}' for x in t])
