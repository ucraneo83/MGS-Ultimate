# big.py out run gain frame...: new left, console right, enlarged
import glob,re,sys; from PIL import Image,ImageDraw,ImageEnhance
D='/mnt/d/ClaudeCode/MGS-Ultimate/builds/windows/tests/'; out,n,g=sys.argv[1:4]; V=list(map(int,sys.argv[4:]))
P={int(re.findall(r'frame-(\d+)-',p)[0]):p for p in glob.glob(D+f'hd_{n}/gpu/*scanout.png')}; N={int(re.findall(r'(\d+)\.',q)[-1]):q for q in glob.glob(D+f'nd_{n}/*.ppm')}
S=Image.new('RGB',(1600,450*len(V))); d=ImageDraw.Draw(S)
for k,v in enumerate(V):
    v=min(P,key=lambda x:abs(x-v)); q=min(N,key=lambda x:abs(x-v)); S.paste(ImageEnhance.Brightness(Image.open(P[v]).convert('RGB').resize((798,449))).enhance(float(g)),(0,k*450)); S.paste(ImageEnhance.Brightness(Image.open(N[q]).convert('RGB').resize((798,449))).enhance(float(g)),(800,k*450)); d.text((4,k*450+4),f'{v} / {q}',fill=(255,255,0))
S.save(D+out)
