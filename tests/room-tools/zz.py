# zz.py out run gain frame x0 y0 x1 y1 (parts of the picture) ... : zoom, new left, console right
import glob,re,sys; from PIL import Image,ImageDraw,ImageEnhance
D='/mnt/d/ClaudeCode/MGS-Ultimate/builds/windows/tests/'; out,n,g=sys.argv[1:4]; A=sys.argv[4:]; A=[A[i:i+5] for i in range(0,len(A),5)]
P={int(re.findall(r'frame-(\d+)-',p)[0]):p for p in glob.glob(D+f'hd_{n}/gpu/*scanout.png')}; N={int(re.findall(r'(\d+)\.',q)[-1]):q for q in glob.glob(D+f'nd_{n}/*.ppm')}
S=Image.new('RGB',(1600,600*len(A))); d=ImageDraw.Draw(S)
for k,a in enumerate(A):
    v=int(a[0]); b=list(map(float,a[1:])); v=min(P,key=lambda x:abs(x-v)); q=min(N,key=lambda x:abs(x-v))
    for j,f in enumerate((P[v],N[q])):
        i=Image.open(f).convert('RGB'); w,h=i.size; S.paste(ImageEnhance.Brightness(i.crop((int(b[0]*w),int(b[1]*h),int(b[2]*w),int(b[3]*h))).resize((798,598),Image.LANCZOS)).enhance(float(g)),(j*800,k*600))
    d.text((4,k*600+4),str(v),fill=(255,255,0))
S.save(D+out)
