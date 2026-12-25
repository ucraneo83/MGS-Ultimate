import os,sys; from PIL import Image,ImageDraw
D='/mnt/d/ClaudeCode/MGS-Ultimate/builds/windows/tests/films3/'; I=[(n,Image.open(D+n+'.png')) for n in sys.argv[2:] if os.path.exists(D+n+'.png')]; W=1920; H=sum(int(i.height*W/i.width)+16 for _,i in I); S=Image.new('RGB',(W,H)); y=0
for n,i in I: S.paste(i.resize((W,int(i.height*W/i.width))),(0,y+16)); ImageDraw.Draw(S).text((4,y+2),n,fill=(255,120,120)); y+=int(i.height*W/i.width)+16
S.save(D+sys.argv[1])
