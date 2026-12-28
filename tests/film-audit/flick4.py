# flick4.py <run> <out> [from] [to] [rows]: places that jump back and forth in our pictures while the console's stay calm there
import sys,glob,re,numpy as np; from PIL import Image,ImageDraw; from concurrent.futures import ThreadPoolExecutor
D='/mnt/d/ClaudeCode/MGS-Ultimate/builds/windows/tests/'; n=sys.argv[1]; a=int(sys.argv[3]) if len(sys.argv)>3 else 0; b=int(sys.argv[4]) if len(sys.argv)>4 else 10**9; rows=int(sys.argv[5]) if len(sys.argv)>5 else 10
k=lambda p:int(re.findall(r'frame-(\d+)',p)[0]); kk=lambda q:int(re.findall(r'(\d+)\.ppm',q)[0])
F=sorted([p for p in glob.glob(D+f'hd_{n}/gpu/frame-*scanout.png') if a<=k(p)<=b],key=k); N=sorted([q for q in glob.glob(D+f'nd_{n}/*.ppm') if a-4<=kk(q)<=b+4],key=kk)
ours=lambda p:np.asarray(Image.open(p).convert('L').crop((160,0,1120,720)).resize((480,360),Image.BOX)).astype(np.int16)   # the middle 4:3
def cons(q):
    im=Image.open(q).convert('L'); w,h=im.size; return np.asarray(im.resize((480,360),Image.BOX)).astype(np.int16)
with ThreadPoolExecutor(4) as ex: S=list(ex.map(ours,F)); C=list(ex.map(cons,N))
B=24; H,W=360//B,480//B
def jumps(S):
    out=[]
    for i in range(1,len(S)-1):
        x,y,z=S[i-1],S[i],S[i+1]; f=(np.minimum(abs(y-x),abs(z-y))-2*abs(z-x)-14)>0
        whole=abs(float(y.mean())-(x.mean()+z.mean())/2); c=f.reshape(H,B,W,B).sum((1,3)); out.append(c if whole<2.5 else c*0)
    return np.array(out)
ho,hc=jumps(S),jumps(C); ko=np.array([k(p) for p in F][1:-1]); kc=np.array([kk(q) for q in N][1:-1]); win=60; best=[]   # ticks
for t in range(int(ko[0]),int(ko[-1]),win//2):
    o=ho[(ko>=t)&(ko<t+win)]; c=hc[(kc>=t)&(kc<t+win)]
    if len(o)<6 or len(c)<6: continue
    mo=(o>12).mean(0); mc=(c>6).mean(0); odd=mo-2*mc; j=np.unravel_index(odd.argmax(),odd.shape)
    if mo[j]>=.3 and mc[j]<=.1: best.append((float(mo[j]),float(mc[j]),t,j))
best.sort(reverse=True); used=[]
for q in best:
    if all(abs(q[2]-u[2])>win or abs(q[3][0]-u[3][0])+abs(q[3][1]-u[3][1])>3 for u in used): used.append(q)
print(len(F),'of ours,',len(N),'of the console;',k(F[0]),'-',k(F[-1]),'; places that jump only in ours:',len(used))
for mo,mc,t,j in used[:25]: print(f'  from tick {t}: x {160+j[1]*B*2} y {j[0]*B*2}: ours in {mo:.0%} of the pictures, console {mc:.0%}')
top=used[:rows]; I=Image.new('RGB',(5*324+2*244,max(1,len(top))*216)); d=ImageDraw.Draw(I)
for r,(mo,mc,t,j) in enumerate(top):
    cx,cy=160+j[1]*B*2+B,j[0]*B*2+B; x0=min(max(0,cx-160),1280-320); y0=min(max(0,cy-100),720-200); i=int(np.searchsorted(ko,t)); m=ho[i:i+win//2,j[0],j[1]]; q0=i+1+int(m.argmax()) if len(m) else i+1
    for c,q in enumerate(range(q0-2,q0+3)):
        if 0<=q<len(F): I.paste(Image.open(F[q]).convert('RGB').crop((x0,y0,x0+320,y0+200)),(c*324,r*216)); d.text((c*324+3,r*216+201),f'{k(F[q])}',fill=(255,255,0))
    if 0<=q0<len(F):
        v=k(F[q0]); I.paste(Image.open(F[q0]).convert('RGB').resize((240,135)),(5*324,r*216)); d.rectangle((5*324+x0*240//1280,r*216+y0*135//720,5*324+(x0+320)*240//1280,r*216+(y0+200)*135//720),outline=(255,0,0))
        if N: qq=min(N,key=lambda q:abs(kk(q)-v)); I.paste(Image.open(qq).convert('RGB').resize((240,180)),(5*324+244,r*216)); d.text((5*324+248,r*216+184),'console',fill=(0,255,255))
I.save(D+sys.argv[2])
