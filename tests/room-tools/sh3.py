# sh3.py run from step : ours (top of each pair) and the console's nearest picture
import glob,re,sys; from PIL import Image,ImageDraw
D='/mnt/d/ClaudeCode/MGS-Ultimate/builds/windows/tests/'; n=sys.argv[1]; a,st=int(sys.argv[2]),int(sys.argv[3]); S=Image.new('RGB',(1600,1380)); d=ImageDraw.Draw(S)
P={int(re.findall(r'frame-(\d+)-',p)[0]):p for p in glob.glob(D+f'hd_{n}/gpu/*scanout.png')}; N={int(re.findall(r'(\d+)\.',q)[-1]):q for q in glob.glob(D+f'nd_{n}/*.ppm')}
for i,v in enumerate([v for v in sorted(P) if v>=a][::st][:12]):
    q=min(N,key=lambda x:abs(x-v)); x,y=i%4*400,i//4*460; S.paste(Image.open(P[v]).convert('RGB').resize((396,226)),(x,y)); S.paste(Image.open(N[q]).convert('RGB').resize((396,226)),(x,y+228)); d.text((x+4,y+4),f'{v} / {q}',fill=(255,255,0))
S.save(D+'p2.png')
