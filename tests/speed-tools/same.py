# same.py <A> <B> <out>: for every picture of A the likest one of B within 12 ticks; lists where none is alike
import sys,struct,numpy as np; from PIL import Image,ImageDraw
D='/mnt/d/ClaudeCode/MGS-Ultimate/builds/windows/tests/'
def rd(n):
    raw=np.memmap(D+n+'.rgb',np.uint8,'r'); w,h=struct.unpack_from('<2H',raw[4:8].tobytes()); r=8+w*h*3; A=raw[:len(raw)//r*r].reshape(-1,r); V=A[:,:4].copy().view('<u4')[:,0].astype(int); return V,A[:,8:].reshape(-1,h,w,3)
Va,A=rd(sys.argv[1]); Vb,B=rd(sys.argv[2]); sm=lambda X:np.stack([x[:180,:320].reshape(45,4,80,4,3).mean((1,3)) for x in X]).astype(np.float32); a,b=sm(A),sm(B)
best=(0,None); off=0
# the film may start some ticks apart: take the shift which fits best
for s in range(-60,61,1):
    q=[i for i in range(0,len(Va),max(1,len(Va)//60))]; j=np.clip(np.searchsorted(Vb,Va[q]+s),0,len(Vb)-1); d=np.abs(a[q]-b[j]).mean()
    if best[1] is None or d<best[0]: best=(d,s)
off=best[1]; R=[]
for i in range(len(Va)):
    lo,hi=np.searchsorted(Vb,[Va[i]+off-12,Va[i]+off+13]); 
    if lo>=hi: continue
    e=np.abs(b[lo:hi]-a[i]); k=int(e.mean((1,2,3)).argmin()); R.append((float(e[k].mean()),float((e[k].max(-1)>40).mean()),i,lo+k))
M=np.array([r[:2] for r in R]); print(sys.argv[1],sys.argv[2],'shift',off,'pictures',len(R),'median difference %.2f of 255, 99%% below %.2f, worst %.2f'%(np.median(M[:,0]),np.percentile(M[:,0],99),M[:,0].max()))
W=sorted(R,key=lambda r:-r[0]); U=[]
for r in W:
    if all(abs(r[2]-u[2])>20 for u in U): U.append(r)
    if len(U)==9: break
I=Image.new('RGB',(6*320,3*192)); d=ImageDraw.Draw(I)
for q,(m,f,i,j) in enumerate(U):
    x,y=q%3*640,q//3*192; I.paste(Image.fromarray(A[i]),(x,y)); I.paste(Image.fromarray(B[j]),(x+320,y)); d.text((x+3,y+180),f'{Va[i]} full picture | left out {Vb[j]}  diff {m:.1f}',fill=(255,255,0))
I.save(D+sys.argv[3])
