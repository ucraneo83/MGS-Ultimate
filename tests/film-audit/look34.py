# like look27, but only pictures with a console picture beside them, bigger, at most n
import sys,struct,glob,re,numpy as np; from PIL import Image,ImageDraw
D='/mnt/d/ClaudeCode/MGS-Ultimate/builds/windows/tests/'; f,nd,lo,hi,st,out=sys.argv[1],sys.argv[2],*map(int,sys.argv[3:6]),sys.argv[6]; raw=np.memmap(D+f,np.uint8,'r'); w,h=struct.unpack_from('<2H',raw[4:8].tobytes()); rec=8+w*h*3; A=raw[:len(raw)//rec*rec].reshape(-1,rec); V=A[:,:4].copy().view('<u4')[:,0].astype(int)
N={int(re.findall(r'(\d+)\.ppm',p)[0]):p for p in glob.glob(D+nd+'/*.ppm')}; L=[i for i in range(len(V)) if lo<=V[i]<=hi and any(V[i]+k in N for k in(0,1))][::st][:24]
I=Image.new('RGB',(6*320,((len(L)+5)//6)*290)); d=ImageDraw.Draw(I)
for q,i in enumerate(L):
    x,y=q%6*320,q//6*290; I.paste(Image.fromarray(A[i,8:].reshape(h,w,3)[14:150]),(x,y)); k=0 if V[i] in N else 1; I.paste(Image.open(N[V[i]+k]).convert('RGB').resize((316,178)).crop((0,14,316,150)),(x,y+138)); d.text((x+3,y+276),str(V[i]),fill=(255,255,0))
I.save(D+out); print(len(L))
