# strip.py <out.png> <from> <to> <step> <name...>: rows of small pictures at the same ticks
import sys,struct; from PIL import Image,ImageDraw
D='/mnt/d/ClaudeCode/MGS-Ultimate/builds/windows/tests/'; out,a,b,st=sys.argv[1],*map(int,sys.argv[2:5]); N=sys.argv[5:]
at=list(range(a,b+1,st)); C=6; rows=(len(at)+C-1)//C; I=Image.new('RGB',(C*320,rows*len(N)*194)); d=ImageDraw.Draw(I)
for ni,n in enumerate(N):
    f=open(D+n+'.rgb','rb'); P=[]
    while (h:=f.read(8)) and len(h)==8:
        v,w,hh=struct.unpack('<IHH',h); o=f.tell(); P.append((v,o,w,hh)); f.seek(w*hh*3,1)
    print(n,len(P),P[0][0],P[-1][0])
    for i,t in enumerate(at):
        v,o,w,hh=min(P,key=lambda p:abs(p[0]-t)); f.seek(o); im=Image.frombytes('RGB',(w,hh),f.read(w*hh*3)); x,y=(i%C)*320,(i//C*len(N)+ni)*194
        I.paste(im,(x,y)); d.text((x+3,y+180),f'{n} {v}',fill=(255,255,0))
I.save(D+out)
