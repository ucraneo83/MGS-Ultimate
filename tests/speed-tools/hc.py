# hc.py <run> <from> <to> <step> <cols> <out>: final pictures (cropped to the film) with the console's below
import glob,re,sys; from PIL import Image,ImageDraw
D='/mnt/d/ClaudeCode/MGS-Ultimate/builds/windows/tests/'; n,a,b,st,c,out=sys.argv[1],*map(int,sys.argv[2:6]),sys.argv[6]
g=lambda p:int(re.findall(r'frame-(\d+)',p)[0]); F=[p for p in sorted(glob.glob(D+f'hd_{n}/gpu/*ordinary-scanout.png'),key=g) if a<=g(p)<=b][::st]; N={g(p):p for p in glob.glob(D+f'nd_{n}/*.ppm')}
w=1600//c; h=w*720//1280; S=Image.new('RGB',(1600,(len(F)+c-1)//c*(2*h+14))); d=ImageDraw.Draw(S)
for k,p in enumerate(F):
    x,y=k%c*w,k//c*(2*h+14); q=min(N,key=lambda v:abs(v-g(p))); i=Image.open(N[q]).convert('RGB'); H=i.size[1]
    S.paste(Image.open(p).convert('RGB').crop((0,0,1280,720)).resize((w-2,h-1)),(x,y)); S.paste(i.crop((0,0,i.size[0],H)).resize((w-2,h-1)),(x,y+h)); d.text((x+4,y+2*h),f'{g(p)} / {q}',fill=(255,255,0))
S.save(D+out); print(len(F))
