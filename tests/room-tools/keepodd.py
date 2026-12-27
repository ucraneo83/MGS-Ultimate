# keepodd.py run... : list all moments, keep the pictures of the 5 least alike (below .66) or half hidden ones in tests/odd
import sys,shutil,os; sys.path.insert(0,(__import__('os').environ['MGS_TOOLS']+'')); from odd import *
K=D+'odd/'; os.makedirs(K,exist_ok=True)
for n in sys.argv[1:]:
    r=moments(n); last=max([v for *_,v,_,_ in r],default=0); first=min([v for *_,v,_,_ in r],default=0); bad=sorted([x for x in r if x[0]<.66 or x[1]>=26]); keep=[]
    for x in bad:
        if all(abs(x[2]-y[2])>100 for y in keep): keep.append(x)
    for a,h,v,p,q in keep[:6]: shutil.copy(p,K+f'{n[6:]}-{v}-o.png'); shutil.copy(q,K+f'{n[6:]}-{v}-c.ppm')
    print(n[6:],len(r),'moments',first,'to',last,'worst',[(a,h,v) for a,h,v,_,_ in keep[:6]],flush=True)
