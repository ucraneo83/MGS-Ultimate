# both.py <out> <run> <ndir> <from> <to> <step>: ours above, the console's picture of the same tick below
import sys,struct,glob,re,numpy as np; from PIL import Image,ImageDraw
D='/mnt/d/ClaudeCode/MGS-Ultimate/builds/windows/tests/'; out,n,nd=sys.argv[1:4]; a,b,st=map(int,sys.argv[4:7])
raw=np.memmap(D+n+'.rgb',np.uint8,'r'); w,h=struct.unpack_from('<2H',raw[4:8].tobytes()); r=8+w*h*3; A=raw[:len(raw)//r*r].reshape(-1,r); V=A[:,:4].copy().view('<u4')[:,0].astype(int)
F={int(re.findall(r'(\d+)\.ppm',p)[0]):p for p in glob.glob(D+nd+'/*.ppm')}; K=sorted(k for k in F if a<=k<=b)[::st]; C=8; I=Image.new('RGB',(C*240,(len(K)+C-1)//C*330)); d=ImageDraw.Draw(I)
for i,k in enumerate(K):
    q=int(np.searchsorted(V,k,'right'))-1; x,y=i%C*240,i//C*330; I.paste(Image.fromarray(A[q,8:].reshape(h,w,3)).resize((238,134)),(x,y)); I.paste(Image.open(F[k]).convert('RGB').resize((220,165)),(x,y+150)); d.text((x+3,y+136),f'{V[q]} / console {k}',fill=(255,255,0))
I.save(D+out); print(len(K))
