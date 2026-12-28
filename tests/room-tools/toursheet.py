import sys,re,glob,os; from PIL import Image,ImageDraw
D='/mnt/d/ClaudeCode/MGS-Ultimate/builds/windows/tests/'; st=sys.argv[1]; n='to_'+st
L=[(int(a),int(v),(x,y,z)) for a,v,x,y,z in re.findall(r'\[Tour\] (\d+) at vblank (\d+): (\S+) (\S+) (\S+) from',open(D+f'hd_{n}/runtime.log',errors='replace').read())]
P=sorted((int(re.findall(r'frame-(\d+)-',p)[0]),p) for p in glob.glob(D+f'hd_{n}/gpu/*scanout.png')); 
def ok(p):
    try: Image.open(p).load(); return True
    except OSError: return False
P=[q for q in P[:-3]]+[q for q in P[-3:] if ok(q[1])]; N=sorted((int(re.findall(r'(\d+)\.',q)[-1]),q) for q in glob.glob(D+f'nd_{n}/*.ppm')); os.makedirs(D+'tours',exist_ok=True)
C=[]
for i,(a,v,p) in enumerate(L):
    e=L[i+1][1] if i+1<len(L) else v+60; c=[q for q in P if v+20<q[0]<=e+2]
    if c: f=c[-1]; m=min(N,key=lambda q:abs(q[0]-f[0])) if N else None; C.append((a,f,p,m))
k,per=4,28
os.makedirs(D+'tours/big',exist_ok=True)
for q in glob.glob(D+f'tours/big/{st}_*.jpg'): os.remove(q)
for a,(v,f),p,m in C:
    O=Image.new('RGB',(1920,720)); O.paste(Image.open(f).convert('RGB').resize((1280,720)),(0,0))
    if m: O.paste(Image.open(m[1]).convert('RGB').resize((640,480),Image.NEAREST),(1280,0))
    O.save(D+f'tours/big/{st}_{a:03d}.jpg',quality=88)
for s in range(0,len(C),per):
    B=C[s:s+per]; O=Image.new('RGB',(1920,(len(B)+k-1)//k*206)); d=ImageDraw.Draw(O)
    for i,(a,(v,f),p,m) in enumerate(B):
        x,y=i%k*480,i//k*206; O.paste(Image.open(f).convert('RGB').resize((330,186)),(x,y+18))
        if m: O.paste(Image.open(m[1]).convert('RGB').resize((146,110)),(x+332,y+18))
        d.text((x+2,y+3),f'{a}: {p[0]},{p[1]},{p[2]}',fill=(255,255,0))
    O.save(D+f'tours/{st}_{s//per}.png')
print(st,len(L),'places,',len(P),'pictures,',len(C),'pairs')
