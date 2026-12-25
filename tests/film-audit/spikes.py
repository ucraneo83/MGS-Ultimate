# spikes.py <run> <ndir>: pictures of ours which stand out for one or two pictures, with the console's of the same ticks
import sys,struct,glob,re,numpy as np; from PIL import Image,ImageDraw
D='/mnt/d/ClaudeCode/MGS-Ultimate/builds/windows/tests/'; n,nd=sys.argv[1:3]
raw=np.memmap(D+n+'.rgb',np.uint8,'r'); w,h=struct.unpack_from('<2H',raw[4:8].tobytes()); r=8+w*h*3; A=raw[:len(raw)//r*r].reshape(-1,r); V=A[:,:4].copy().view('<u4')[:,0].astype(int)
F={int(re.findall(r'(\d+)\.ppm',p)[0]):p for p in glob.glob(D+nd+'/*.ppm')}; lo,hi=min(F),max(F); L=[i for i in range(len(V)) if lo<=V[i]<=hi]
sm={i:A[i,8:].reshape(h,w,3)[::6,::6].astype(int) for i in L}; S=[]
for k in range(1,len(L)-1):
    a,b,c=sm[L[k-1]],sm[L[k]],sm[L[k+1]]; f=np.minimum(abs(b-a),abs(c-b)).max(2)-1.5*abs(c-a).max(2); s=int(np.maximum(f-10,0).sum())
    if s>1500: S.append((s,L[k]))
S.sort(reverse=True); print([(int(V[i]),s) for s,i in S[:20]]); S=S[:8]; I=Image.new('RGB',(5*320,max(1,len(S))*380)); d=ImageDraw.Draw(I)
for y,(s,i) in enumerate(S):
    for x,q in enumerate(range(i-2,i+3)):
        I.paste(Image.fromarray(A[q,8:].reshape(h,w,3)),(x*320,y*380)); k=[t for t in F if t<=V[q]+1]; k=max(k) if k else lo; I.paste(Image.open(F[k]).convert('RGB').resize((240,180)),(x*320,y*380+194)); d.text((x*320+3,y*380+181),f'{V[q]} / console {k}',fill=(255,255,0))
I.save(D+'sp.png')
