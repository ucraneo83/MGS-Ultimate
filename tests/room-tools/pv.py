# pv.py <out> <stage> ...: for each stage 3 moments, new above, console below
import glob,re,sys; from PIL import Image,ImageDraw; import numpy as np
D='/mnt/d/ClaudeCode/MGS-Ultimate/builds/windows/tests/'; L=sys.argv[2:]; n=int(__import__('os').environ.get('N','3')); w=1600//n; h=w*9//16; S=Image.new('RGB',(1600,len(L)*2*h)); d=ImageDraw.Draw(S)
for r,st in enumerate(L):
    P={int(re.findall(r'frame-(\d+)-',p)[0]):p for p in glob.glob(D+f'hd_v_{st}/gpu/*scanout.png')}; N={int(re.findall(r'(\d+)\.',q)[-1]):q for q in glob.glob(D+f'nd_v_{st}/*.ppm')}
    if not N or not P: print(st,'none'); continue
    c=[(np.asarray(Image.open(P[v]).convert('RGB').resize((64,36)),float).mean(),v) for v in sorted(P)]; ok=[v for m,v in c if m>4] or [v for m,v in c]; ok=[ok[int(round(i*(len(ok)-1)/max(1,n-1)))] for i in range(n)]
    for k,v in enumerate(ok):
        a=Image.open(P[v]).convert('RGB').resize((w-2,h)); q=min(N,key=lambda x:abs(x-v)); b=Image.open(N[q]).convert('RGB').resize((w-2,h)); S.paste(a,(k*w,r*2*h)); S.paste(b,(k*w,r*2*h+h-1)); d.text((k*w+4,r*2*h+4),f'{st} {v}',fill=(255,255,0))
S.save(D+sys.argv[1]); print(S.size)
