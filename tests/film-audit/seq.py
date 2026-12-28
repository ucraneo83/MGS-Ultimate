# seq.py <run> <out> <from> <to> [x0 y0 x1 y1]: every picture of a stretch, one after the other (cropped)
import sys,glob,re; from PIL import Image,ImageDraw
D='/mnt/d/ClaudeCode/MGS-Ultimate/builds/windows/tests/'; n,out,a,b=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); box=tuple(map(int,sys.argv[5:9])) if len(sys.argv)>8 else (0,0,1280,720)
k=lambda p:int(re.findall(r'frame-(\d+)',p)[0]); F=sorted([p for p in glob.glob(D+f'hd_{n}/gpu/frame-*scanout.png') if a<=k(p)<=b],key=k)[:24]
w,h=box[2]-box[0],box[3]-box[1]; s=min(1.,480/w); w2,h2=int(w*s),int(h*s); O=Image.new('RGB',(4*(w2+4),((len(F)+3)//4)*(h2+14))); d=ImageDraw.Draw(O)
for i,p in enumerate(F):
    try: O.paste(Image.open(p).convert('RGB').crop(box).resize((w2,h2)),(i%4*(w2+4),i//4*(h2+14)))
    except OSError: pass
    d.text((i%4*(w2+4)+2,i//4*(h2+14)+h2+1),str(k(p)),fill=(255,255,0))
O.save(D+out); print(len(F))
