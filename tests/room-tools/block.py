# block.py run... : moments where a large part of our picture is plain though the console shows detail there: something stands before the camera
import glob,re,sys; from PIL import Image; import numpy as np
D='/mnt/d/ClaudeCode/MGS-Ultimate/builds/windows/tests/'
def cells(p):
    a=np.asarray(Image.open(p).convert('L').resize((160,112),Image.BOX),float)[16:96].reshape(10,8,20,8); return a.std((1,3)),a.mean((1,3))
for n in sys.argv[1:]:
    P={int(re.findall(r'frame-(\d+)-',p)[0]):p for p in glob.glob(D+f'hd_{n}/gpu/*scanout.png')}; N={int(re.findall(r'(\d+)\.',q)[-1]):q for q in glob.glob(D+f'nd_{n}/*.ppm')}; r=[]
    if not P or not N: print(n,'no pictures',flush=True); continue
    for v in sorted(P):
        q=min(N,key=lambda z:abs(z-v))
        if abs(q-v)>6: continue
        s,m=cells(P[v]); t,c=cells(N[q]); hid=(s<2.5)&(t>6)&(m<235)
        if hid.sum()>=34: r.append((v,int(hid.sum())))
    print(n,len(P),'of 200 cells hidden:',r[:12],len(r),flush=True)
