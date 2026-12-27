# odsh.py out from count : the kept moments, ours above the console's, films in order of their files' time
import glob,re,sys,os; from PIL import Image,ImageDraw
D='/mnt/d/ClaudeCode/MGS-Ultimate/builds/windows/tests/'; L=sorted(glob.glob(D+'odd/*-o.png'),key=lambda p:(os.path.getmtime(p.rsplit('-',2)[0]) if 0 else 0,p)); a,n=int(sys.argv[2]),int(sys.argv[3]); L=L[a:a+n]
W,H=228,128; S=Image.new('RGB',(W*8,(2*H+4)*((len(L)+7)//8))); d=ImageDraw.Draw(S)
for i,p in enumerate(L):
    x,y=i%8*W,i//8*(2*H+4); S.paste(Image.open(p).convert('RGB').resize((W-2,H)),(x,y)); S.paste(Image.open(p[:-5]+'c.ppm').convert('RGB').resize((W-2,H)),(x,y+H)); d.text((x+2,y+1),re.sub(r'_x-|-o.png','  ',os.path.basename(p)).strip('_'),fill=(255,255,0))
S.save(D+sys.argv[1]); print(len(L),'of',len(glob.glob(D+'odd/*-o.png')))
