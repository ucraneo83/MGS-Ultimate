# odd.py run... : how alike ours and the console's picture are at each moment (light in 20 x 10 cells, and where the edges are); the least alike first
import glob,re,sys,os; from PIL import Image; import numpy as np
D=os.environ.get('DIR','/mnt/d/ClaudeCode/MGS-Ultimate/builds/windows/tests/')
def cells(p,narrow=False):
    i=Image.open(p).convert('L')
    if narrow:  # Codec, videos: we show them in 4:3, in the middle
        w=int(i.size[0]*.75); j=Image.new('L',i.size); j.paste(i.resize((w,i.size[1])),((i.size[0]-w)//2,0)); i=j
    a=np.asarray(i.resize((160,112),Image.BOX),float)[16:96]; b=a.reshape(10,8,20,8); return b.mean((1,3)),b.std((1,3))
def alike(x,y):
    x=np.sqrt(x+4); y=np.sqrt(y+4); x=x-x.mean(); y=y-y.mean(); return float((x*y).sum()/max(np.sqrt((x*x).sum()*(y*y).sum()),1e-6))
def moments(n):
    P={int(re.findall(r'frame-(\d+)-',p)[0]):p for p in glob.glob(D+f'hd_{n}/gpu/*scanout.png')}; N={int(re.findall(r'(\d+)\.',q)[-1]):q for q in glob.glob(D+f'nd_{n}/*.ppm')}; r=[]
    for v in sorted(P):
        if not N: break
        q=min(N,key=lambda z:abs(z-v))
        if abs(q-v)>7: continue
        m,s=cells(P[v]); c,t=cells(N[q])
        if c.mean()<9 or c.std()<4 or c.mean()>225: continue
        hid=int(((s<2.5)&(t>6)&(m<235)).sum()); like=alike(m,c)
        if like<.7 or hid>20:
            c2,t2=cells(N[q],True); l2=alike(m,c2)
            if l2>like and l2>.75: like,hid=l2,int(((s<2.5)&(t2>6)&(m<235)).sum())
        r.append((round(like,2),hid,v,P[v],N[q]))
    return r
if __name__=='__main__':
    for n in sys.argv[1:]:
        r=moments(n); print(n,len(r),[(a,h,v) for a,h,v,_,_ in sorted(r)[:6]],flush=True)
