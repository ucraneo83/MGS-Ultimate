# list of (disc, stage, story) worth trying: all values the main script of a film's stage compares the story counter with
import sys,re,struct,json; sys.path.insert(0,(__import__('os').environ['MGS_TOOLS']+'')); from cond import *
O=[]
for n in(1,2):
    S=stages(n); L={}
    for k in P:
        if k.startswith(f'{n}.'):
            for st in [([a for a,i,_ in P[k] if i==0xa242] or [a for a,_,_ in P[k]])[0]]: L.setdefault(st,[]).append(k)
    for st in L:
        V=set()
        for ident,ext,a,z in files(S[st]):
            if ext!=b'g': continue
            b=S[st][a:z]
            for m in re.finditer(rb'\x11\x00\x00\x0a\x02(.)\x31(.)',b,re.S):
                v,op=m.group(1)[0],m.group(2)[0]
                if op==0x14: V|={v,v+1}; continue
                if op not in(9,10,11,12,13,14,15): continue
                V|={9:{v},10:{v},11:{v-1},12:{v},13:{v+1},14:{v}}.get(op,{v})
        for v in sorted(V-{23,49,136,152}) or [0]: O.append((n,st,v))
print(len(O),file=sys.stderr)
for o in O: print(*o)
