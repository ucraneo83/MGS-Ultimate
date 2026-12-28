# contact.py <run> <out> <count> [from] [to]: evenly spaced pictures of a run
import sys,glob,re; from PIL import Image,ImageDraw
D='/mnt/d/ClaudeCode/MGS-Ultimate/builds/windows/tests/'; n,out,c=sys.argv[1],sys.argv[2],int(sys.argv[3]); k=lambda p:int(re.findall(r'frame-(\d+)',p)[0])
F=sorted(glob.glob(D+f'hd_{n}/gpu/frame-*scanout.png'),key=k); a=int(sys.argv[4]) if len(sys.argv)>4 else 0; b=int(sys.argv[5]) if len(sys.argv)>5 else 10**9; F=[p for p in F if a<=k(p)<=b]
F=[F[i*(len(F)-1)//(c-1)] for i in range(c)] if len(F)>c else F; O=Image.new('RGB',(6*320,((len(F)+5)//6)*194)); d=ImageDraw.Draw(O)
for i,p in enumerate(F):
    try: O.paste(Image.open(p).convert("RGB").resize((320,180)),(i%6*320,i//6*194))
    except OSError: pass
    d.text((i%6*320+3,i//6*194+181),str(k(p)),fill=(255,255,0))
O.save(D+out); print(len(F),k(F[0]),k(F[-1]))
