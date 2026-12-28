# side.py <out> <vblank> <run>... : the picture nearest to a tick from each run, and the console's of the first
import sys,glob,re; from PIL import Image,ImageDraw
D='/mnt/d/ClaudeCode/MGS-Ultimate/builds/windows/tests/'; out=sys.argv[1]; V=[int(x) for x in sys.argv[2].split(',')]; R=sys.argv[3:]
k=lambda p:int(re.findall(r'frame-(\d+)',p)[0]); O=Image.new('RGB',(640*(len(R)+1),382*len(V))); d=ImageDraw.Draw(O)
for y,v in enumerate(V):
    for x,n in enumerate(R):
        F=glob.glob(D+f'hd_{n}/gpu/frame-*scanout.png'); p=min(F,key=lambda p:abs(k(p)-v)); O.paste(Image.open(p).convert('RGB').resize((640,360)),(x*640,y*382)); d.text((x*640+4,y*382+362),f'{n} {k(p)}',fill=(255,255,0))
    N=glob.glob(D+f'nd_{R[0]}/*.ppm'); kk=lambda q:int(re.findall(r'(\d+)\.ppm',q)[0])
    if N: q=min(N,key=lambda q:abs(kk(q)-v)); O.paste(Image.open(q).convert('RGB').resize((480,360)),(len(R)*640,y*382)); d.text((len(R)*640+4,y*382+362),f'console {kk(q)}',fill=(0,255,255))
O.save(D+out)
