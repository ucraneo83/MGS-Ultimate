# contact sheet: two moments of every film, ours above the console's: cont.py out first count
import glob,re,sys; from PIL import Image,ImageDraw
D='/mnt/d/ClaudeCode/MGS-Ultimate/builds/windows/tests/'; L=open(__import__('os').path.expanduser('~/mgs/t/fa.txt')).read().split(); a,n=int(sys.argv[2]),int(sys.argv[3]); it=[]
for q in L[a:a+n]:
    P={int(re.findall(r'frame-(\d+)-',p)[0]):p for p in glob.glob(D+f'hd_{q}/gpu/*scanout.png')}; N={int(re.findall(r'(\d+)\.',z)[-1]):z for z in glob.glob(D+f'nd_{q}/*.ppm')}; V=sorted(P)
    for v in [V[int(len(V)*f)] for f in (.3,.5,.7,.95)] if len(V)>3 else V: it.append((q[6:-2],v,P[v],N[min(N,key=lambda z:abs(z-v))]))
W=228; H=128; S=Image.new('RGB',(W*8,(2*H+4)*((len(it)+7)//8))); d=ImageDraw.Draw(S)
for i,(q,v,p,o) in enumerate(it):
    x,y=i%8*W,i//8*(2*H+4); S.paste(Image.open(p).convert('RGB').resize((W-2,H)),(x,y)); S.paste(Image.open(o).convert('RGB').resize((W-2,H)),(x,y+H)); d.text((x+2,y+1),f'{q} {v}',fill=(255,255,0))
S.save(D+sys.argv[1])
