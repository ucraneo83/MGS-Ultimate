import sys; from PIL import Image,ImageDraw
D='/mnt/d/ClaudeCode/MGS-Ultimate/builds/windows/tests/odd/'; L=sys.argv[2:]; S=Image.new('RGB',(1600,254*((len(L)+1)//2)//1)); d=ImageDraw.Draw(S)
for i,n in enumerate(L):
    x,y=i%2*800,i//2*254
    for j,e in enumerate(('o.png','c.ppm')): im=Image.open(D+n+'-'+e).convert('RGB'); w,h=im.size; S.paste(im.crop((0,0,w,int(h*.8))).resize((398,250)),(x+j*400,y))
    d.text((x+4,y+4),n,fill=(255,255,0))
S.save('/mnt/d/ClaudeCode/MGS-Ultimate/builds/windows/tests/'+sys.argv[1])
