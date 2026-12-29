# Flashes after WCAG 2.3.1: pairs of opposite changes of 10 % or more of relative luminance, three a second allowed.
import sys
rows=[list(map(float,l.split())) for l in open(sys.argv[1])]
assert rows,'the filter did not run'
def lum(rgb):
    v=[x/255 for x in rgb]; v=[x/12.92 if x<=.03928 else ((x+.055)/1.055)**2.4 for x in v]; return .2126*v[0]+.7152*v[1]+.0722*v[2]
def flashes(seq):
    turns=[];ext=seq[0];way=0
    for i,x in enumerate(seq):
        if way>=0 and x>ext or way<=0 and x<ext:
            if way==0 and abs(x-ext)<.1: continue
            if way==0: way=1 if x>ext else -1; turns.append(i)
            ext=x
        elif abs(x-ext)>=.1 and min(x,ext)<.8: way=-way if way else (1 if x>ext else -1); ext=x; turns.append(i)
    worst=max((sum(1 for t in turns if a<=t<a+60) for a in turns),default=0)
    return len(turns),worst/2
drawn=[r[1:4] for r in rows]; shown=[r[5:8] for r in rows]
step=lambda s:max(max(abs(a-b) for a,b in zip(x,y)) for x,y in zip(s,s[1:]))
cut=sum(1 for r in rows if r[8]<1)
same=sum(1 for r in rows if r[8]==1 and max(abs(a-b) for a,b in zip(r[1:4],r[5:8]))>1e-3)
print(f'{len(rows)} pictures, softened {cut}; biggest step drawn {step(drawn):.0f}, shown {step(shown):.0f} of 255')
for n,s in (('drawn',drawn),('shown',shown)):
    t,w=flashes([lum(x) for x in s]); print(f'  {n}: changes of 10 % or more {t}, most flashes in one second {w:.1f}')
print('  untouched pictures that differ:',same)
