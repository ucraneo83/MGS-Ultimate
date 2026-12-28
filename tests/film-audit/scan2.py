# scan2.py <name>: flashes, and places where our picture shows something else than the console's
import sys,os,shutil,subprocess,struct,glob,re,numpy as np; from PIL import Image,ImageDraw; from concurrent.futures import ThreadPoolExecutor
D='/mnt/d/ClaudeCode/MGS-Ultimate/builds/windows/tests/'; o=sys.argv[1]; L=os.path.expanduser(f'~/scan_{o}/'); shutil.rmtree(L,True); os.makedirs(L); subprocess.run(['cp',D+o+'.rgb',L],check=True); subprocess.run(f"ls {D}natv_{o} | grep ppm | xargs -P4 -n60 sh -c 'cd {D}natv_{o} && cp \"$@\" {L}' _",shell=True)
raw=np.memmap(L+o+'.rgb',np.uint8,'r'); w,h=struct.unpack_from('<2H',raw[4:8].tobytes()); rec=8+w*h*3; n=len(raw)//rec; A=raw[:n*rec].reshape(n,rec)
V=A[:,:4].copy().view('<u4')[:,0].astype(int); keep=[i for i in range(n) if V[i]>=int(V.min())+4]; pic=lambda q:A[keep[q],8:].reshape(h,w,3); K=np.array([V[i] for i in keep])
small=lambda q:pic(q)[:h//4*4,:w//4*4].reshape(h//4,4,w//4,4,3).mean((1,3)).astype(np.int16)
with ThreadPoolExecutor(3) as ex: sm=np.stack(list(ex.map(small,range(len(keep))))); P=[]
for q in range(1,len(keep)-1):
    for j in(1,2):
        if q+j>=len(keep): break
        a,b,c=sm[q-1],sm[q],sm[q+j]; f=np.minimum(abs(b-a),abs(c-b)).max(2)-1.5*abs(c-a).max(2); f=np.maximum(f-10,0); k=int((f>0).sum())
        if k>40: P.append((int(f.sum()),k,q,j)); break
P.sort(reverse=True); U=[]
for x in P:
    if all(abs(x[2]-u[2])>6 for u in U): U.append(x)
bad=[u for u in U if u[0]>4000][:14]; print(f'pictures {len(keep)} vblanks {K[0]}-{K[-1]}; flashes',[(int(K[q]),s) for s,k,q,j in bad])
def grey(im): # 40x22 brightness of the middle 4:3 of ours, or the whole console picture
    return np.asarray(im.convert('L').resize((40,28),Image.BOX)).astype(float)
R=[]
def one(p):
    v=int(re.findall(r'(\d+)\.ppm',p)[0]); q=int(np.searchsorted(K,v,'right'))-1
    if q<0 or v-K[q]>4: return None
    try: im=Image.open(p); im.load()
    except Exception: return None
    b=grey(im); best=(-2,0)
    for z in(q-1,q,q+1):
        if 0<=z<len(keep):
            a=grey(Image.fromarray(pic(z))); sa,sb=a[3:25].std(),b[3:25].std()
            if sb<3 and sa<3: best=(1,0); break
            c=float(np.corrcoef(a[3:25].ravel(),b[3:25].ravel())[0,1]) if sa>.2 and sb>.2 else 0.; best=max(best,(c,z))
    return (v,best[0],q,p,b[3:25].std())
with ThreadPoolExecutor(3) as ex: R=[r for r in ex.map(one,glob.glob(L+'*.ppm')) if r]
R.sort(); low=[r for r in R if r[1]<.5 and r[4]>=4]; G=[]
for r in low:
    if G and r[0]-G[-1][-1][0]<=30: G[-1].append(r)
    else: G.append([r])
G=[g for g in G if len(g)>=2]; print(f'compared {len(R)} median {np.median([r[1] for r in R]) if R else 0:.2f}; unlike the console:',[(g[0][0],g[-1][0],round(min(r[1] for r in g),2)) for g in G])
def cell(I,d,x,y,im,t): I.paste(im,(x,y)); d.text((x+3,y+180),t,fill=(255,255,0))
G.sort(key=lambda g:-len(g)); rows=len(G[:14])
if rows:
    I=Image.new('RGB',(6*320,rows*192)); d=ImageDraw.Draw(I)
    for y,g in enumerate(G[:14]):
        for x,r in enumerate([g[0],g[len(g)//2],g[-1]]): cell(I,d,x*640,y*192,Image.fromarray(pic(r[2])),f'{r[0]} ours {r[1]:.2f}'); cell(I,d,x*640+320,y*192,Image.open(r[3]).convert('RGB').resize((240,180)),'console')
    I.save(D+f'films3/{o}-unlike.png')
if bad:
    I=Image.new('RGB',(7*320,len(bad)*192)); d=ImageDraw.Draw(I); CP=sorted((int(re.findall(r'(\d+)\.ppm',p)[0]),p) for p in glob.glob(L+'*.ppm'))
    for y,(s,k,q,j) in enumerate(bad):
        if CP:
            cv,cp=min(CP,key=lambda c:abs(c[0]-int(K[q])))
            try: cell(I,d,6*320,y*192,Image.open(cp).convert('RGB').resize((240,180)),f'console {cv}')
            except Exception: pass
        for x in range(6):
            if 0<=q-2+x<len(keep): cell(I,d,x*320,y*192,Image.fromarray(pic(q-2+x)),str(K[q-2+x]))
    I.save(D+f'films3/{o}-flash.png')
m=60; W=[int(x) for x in np.linspace(0,len(keep)-1,min(len(keep),m*max(1,len(keep)//2400+1)))]; I=Image.new('RGB',(10*192,((len(W)+9)//10)*120)); d=ImageDraw.Draw(I)
for i,q in enumerate(W): I.paste(Image.fromarray(pic(q)).resize((190,107)),(i%10*192,i//10*120)); d.text((i%10*192+2,i//10*120+107),str(K[q]),fill=(255,255,0))
I.save(D+f'films3/{o}-all.png')
shutil.rmtree(L,True)
