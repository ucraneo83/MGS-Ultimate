# jumps.py <out> <run> <dump>: our pictures at the brightest single-picture jumps, with the console's below
import sys,struct,re,glob,os,numpy as np; from PIL import Image,ImageDraw
D='/mnt/d/ClaudeCode/MGS-Ultimate/builds/windows/tests/'; n,nd=sys.argv[2:4]
raw=np.memmap(D+n+'.rgb',np.uint8,'r'); w,h=struct.unpack_from('<2H',raw[4:8].tobytes()); r=8+w*h*3; A=raw[:len(raw)//r*r].reshape(-1,r); V=A[:,:4].copy().view('<u4')[:,0].astype(int); O=np.array([A[i,8:].mean() for i in range(len(V))])
C={int(re.search(r'-(\d+)',os.path.basename(p))[1]):p for p in glob.glob(D+nd+'/frame-*.ppm')}; K=np.array(sorted(C))
def con(t):
    b=open(C[int(K[np.abs(K-t).argmin()])],'rb').read(); m=re.match(rb'P6\s+(\d+)\s+(\d+)\s+(\d+)\s',b); W,H=int(m[1]),int(m[2]); return np.frombuffer(b,np.uint8,W*H*3,m.end()).reshape(H,W,3)
J=[]; 
for i in np.argsort(-(np.diff(O))):
    if V[i+1]>=K[0] and all(abs(V[i+1]-V[j])>12 for j in J): J.append(i+1)
    if len(J)==6: break
I=Image.new('RGB',(6*320,2*400)); d=ImageDraw.Draw(I)
for k,j in enumerate(sorted(J)):
    I.paste(Image.fromarray(np.array(A[j,8:]).reshape(h,w,3)).resize((318,179)),(k*320,0)); c=con(V[j]); I.paste(Image.fromarray(c).resize((318,220)),(k*320,200)); d.text((k*320+3,182),str(V[j]),fill=(255,255,0))
I.save(D+sys.argv[1])
