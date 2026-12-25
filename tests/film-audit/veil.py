import sys,struct,numpy as np,glob,re,os
D='/mnt/d/ClaudeCode/MGS-Ultimate/builds/windows/tests/'; n,nd=sys.argv[1:3]
raw=np.memmap(D+n+'.rgb',np.uint8,'r'); w,h=struct.unpack_from('<2H',raw[4:8].tobytes()); r=8+w*h*3; A=raw[:len(raw)//r*r].reshape(-1,r); V=A[:,:4].copy().view('<u4')[:,0].astype(int)
def ppm(p):
    b=open(p,'rb').read(); m=re.match(rb'P6\s+(\d+)\s+(\d+)\s+(\d+)\s',b); W,H=int(m[1]),int(m[2]); return np.frombuffer(b,np.uint8,W*H*3,m.end()).reshape(H,W,3)
for t in range(int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5])):
    F=[(abs(int(re.search(r'-(\d+)',os.path.basename(p))[1])-t),p) for p in glob.glob(D+nd+f'/frame-{str(t)[:-2]}*.ppm')]
    if not F: continue
    c=ppm(min(F)[1]); i=int(np.abs(V-t).argmin()); o=np.array(A[i,8:]).reshape(h,w,3); H=c.shape[0]
    f=lambda x,a,b: [int(v) for v in np.percentile(x[int(x.shape[0]*a):int(x.shape[0]*b)].reshape(-1,3),1,axis=0)]
    print(t,V[i],'darkest ours',f(o,.2,.55),'console',f(c,.2,.55),c.shape,'mean',o[int(h*.2):int(h*.55)].reshape(-1,3).mean(0).round().astype(int),c[int(H*.2):int(H*.55)].reshape(-1,3).mean(0).round().astype(int))
