# pr2.py out gamma run:frame ... : ours left, console right
import glob,sys,re; from PIL import Image,ImageDraw
D='/mnt/d/ClaudeCode/MGS-Ultimate/builds/windows/tests/'; g=float(sys.argv[2]); L=sys.argv[3:]; S=Image.new('RGB',(1600,452*len(L))); f=lambda c:min(255,int((c/255)**g*255))
for j,a in enumerate(L):
    n,v=a.split(':'); v=int(v); P={int(re.findall(r'frame-(\d+)-',p)[0]):p for p in glob.glob(D+f'hd_{n}/gpu/*scanout.png')}; k=min(P,key=lambda x:abs(x-v)); N={int(re.findall(r'(\d+)\.',q)[0]):q for q in glob.glob(D+f'nd_{n}/*.ppm')}; q=min(N,key=lambda x:abs(x-k))
    for i,p in enumerate((P[k],N[q])): S.paste(Image.open(p).convert('RGB').resize((798,449)).point(f),(i*800,j*452))
    ImageDraw.Draw(S).text((4,j*452+4),f'{n} {k}/{q}',fill=(255,255,0))
S.save(D+sys.argv[1])
