# seq.py <run> <from> <to> <cols> <out>
import glob,re,sys; from PIL import Image,ImageDraw
D='/mnt/d/ClaudeCode/MGS-Ultimate/builds/windows/tests/'; n,a,b,c,out=sys.argv[1],*map(int,sys.argv[2:5]),sys.argv[5]
P={int(re.findall(r'frame-(\d+)-',p)[0]):p for p in glob.glob(D+f'hd_{n}/gpu/*scanout.png')}; N={int(re.findall(r'(\d+)\.',q)[-1]):q for q in glob.glob(D+f'nd_{n}/*.ppm')}; F=[v for v in sorted(P) if a<=v<=b][::int((sys.argv+[1])[6]) if len(sys.argv)>6 else 1]; w=1600//c; h=w*9//16
S=Image.new('RGB',(1600,-(-len(F)//c)*2*h)); d=ImageDraw.Draw(S)
for k,v in enumerate(F):
    x,y=k%c*w,k//c*2*h; q=min(N,key=lambda z:abs(z-v)); S.paste(Image.open(P[v]).convert('RGB').resize((w-2,h)),(x,y)); S.paste(Image.open(N[q]).convert('RGB').resize((w-2,h)),(x,y+h-1)); d.text((x+3,y+3),str(v),fill=(255,255,0))
S.save(D+out); print(len(F),S.size)
