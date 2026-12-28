# tint.py <run> <from> <to>: how red each picture is, ours and the console's
import sys,glob,re,numpy as np; from PIL import Image
D='/mnt/d/ClaudeCode/MGS-Ultimate/builds/windows/tests/'; n=sys.argv[1]; a,b=int(sys.argv[2]),int(sys.argv[3]); k=lambda p:int(re.findall(r'frame-(\d+)',p)[0]); kk=lambda q:int(re.findall(r'(\d+)\.ppm',q)[0])
def red(p,crop):
    im=np.asarray(Image.open(p).convert('RGB').resize((64,36)),float)
    if crop: im=im[:,8:56]
    m=im.reshape(-1,3).mean(0); return m[0]/max(1,(m[1]+m[2])/2), m.mean()
F={k(p):p for p in glob.glob(D+f'hd_{n}/gpu/frame-*scanout.png') if a<=k(p)<=b}; N={kk(q):q for q in glob.glob(D+f'nd_{n}/*.ppm') if a<=kk(q)<=b}
print('tick: ours red, brightness | console red, brightness')
for v in sorted(set(F)|set(N)):
    o=red(F[v],True) if v in F else None; c=red(N[v],False) if v in N else None
    print(v, ('%.2f %3d'%o) if o else '   -    ', '|', ('%.2f %3d'%c) if c else '')
