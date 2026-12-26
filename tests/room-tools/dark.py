# dark.py <run> ... : moments where blocks of the picture are black though the console shows something, or bright where it is black
import glob,re,sys,numpy as np; from PIL import Image
D='/mnt/d/ClaudeCode/MGS-Ultimate/builds/windows/tests/'
def lum(p):
    i=Image.open(p).convert('RGB'); a=np.asarray(i.resize((160,90),Image.BOX),float).mean(2); return a
for n in sys.argv[1:]:
    P={int(re.findall(r'frame-(\d+)-',p)[0]):p for p in glob.glob(D+f'hd_{n}/gpu/*scanout.png')}; N={int(re.findall(r'(\d+)\.',q)[-1]):q for q in glob.glob(D+f'nd_{n}/*.ppm')}; out=[]
    if not N: print(n,'no pictures'); continue
    for v in sorted(P):
        q=min(N,key=lambda z:abs(z-v)); 
        if abs(q-v)>8: continue
        a,b=lum(P[v]),lum(N[q]); a=a.reshape(9,10,16,10).mean((1,3)); b=b.reshape(9,10,16,10).mean((1,3)); lo=((b>14)&(a<b*.25)).sum(); hi=((a>30)&(b<a*.25)).sum(); out.append((int(lo),int(hi),v,a.mean(),b.mean()))
    bad=[o for o in out if o[0]>8 or o[1]>8]; print(n,len(out),'moments; mean new/console %.1f/%.1f'%(np.mean([o[3] for o in out]),np.mean([o[4] for o in out])),'odd:',' '.join(f'{v}(-{l},+{h})' for l,h,v,_,_ in bad[:12]),len(bad))
