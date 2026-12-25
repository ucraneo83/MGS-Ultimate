# gaps.py <audit file>...: frames in which an original shows although it has an HD model
import sys,collections
for f in sys.argv[1:]:
    ready,drawn=collections.defaultdict(set),collections.defaultdict(set); other=collections.defaultdict(list)
    for l in open(f):
        v,a,w,x,y=l.split(); v=int(v)
        if w=='ready': ready[v].add(a)
        elif w=='drawn': drawn[v].add(a)
        else: other[a,w,y,x if w!='changed' else ''].append(v)
    part=collections.defaultdict(list)
    for v in drawn:
        for a in ready[v]-drawn[v]: part[a].append(v)
    print('==',f.replace('aud_','').replace('.txt',''),'frames drawn',len(drawn),'of',len(ready),'models',len(set().union(*ready.values())) if ready else 0)
    for a,v in part.items(): print(f'   {a} left out alone: {len(v)} x {v[:8]}')
    for (a,w,y,x),v in sorted(other.items(),key=lambda k:-len(k[1])): print(f'   {a} {w} {x}/{y}: {len(v)} x, {v[0]}..{v[-1]}')
