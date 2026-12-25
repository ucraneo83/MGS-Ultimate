import glob,re,sys; from PIL import Image,ImageDraw
D='/mnt/d/ClaudeCode/MGS-Ultimate/builds/windows/tests/'; L=[]
g=lambda n:{int(re.findall(r'frame-(\d+)-',p)[0]):p for p in glob.glob(D+f'hd_{n}/gpu/*scanout.png')}
for a in sys.argv[2:]:
    x,y,*v=a.split(':'); A,B=g(x),g(y); K=sorted(set(A)&set(B)); print(x,K)
    for w in v: k=min(K,key=lambda q:abs(q-int(w))); L.append((A[k],B[k],f'{x} {k}'))
S=Image.new('RGB',(1600,452*len(L))); d=ImageDraw.Draw(S); f=lambda c:min(255,int((c/255)**.75*255))
for j,(a,b,t) in enumerate(L):
    for i,p in enumerate((a,b)): S.paste(Image.open(p).convert('RGB').resize((798,449)).point(f),(i*800,j*452))
    d.text((4,j*452+4),t,fill=(255,255,0))
S.save(D+sys.argv[1])
