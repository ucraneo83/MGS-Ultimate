# for every film: under which conditions on the story counter (variable 1100000a) its command runs, and which film/procedure leads to it
import sys,struct,re,json; sys.path.insert(0,(__import__('os').environ['MGS_TOOLS']+'')); from films6 import *
P=json.load(open('assets-local/derived/streams/film_procs.json')); F=json.load(open('assets-local/derived/streams/films.json'))
def L(b,p):
    k=b[p]; return 1+(struct.unpack_from('>H',b,p+1)[0] if k in(0x60,0x40) else b[p+1] if k in(0x70,0x30) else 0)
def procs(b):
    q=4; T=[]
    while struct.unpack_from('>I',b,q)[0]: T.append(struct.unpack_from('>HH',b,q)); q+=4
    q+=4; end=max([q+o+L(b,q+o) for _,o in T if b[q+o]==0x40] or [q]); return q,T,end
def path(b,lo,hit):  # enclosing 40/60 elements of a position, outermost first
    out=[]; p=lo
    for p in range(lo,hit):
        if b[p] in(0x60,0x40) and p+L(b,p)>hit and p+L(b,p)<=len(b) and (not out or p+L(b,p)<=out[-1][1]): out.append((p,p+L(b,p)))
    return out
if __name__=='__main__':
    n=int(sys.argv[1]); S=stages(n); R={}
    for k in [k for k in P if k.startswith(f'{n}.')]:
        sec=F[str(n)][int(k.split('.')[1])]; seen=set(); rows=[]
        for st in dict.fromkeys(a for a,_,_ in P[k]):
            for ident,ext,a,z in files(S[st]):
                if ext!=b'g': continue
                b=S[st][a:z]
                try: q,T,end=procs(b)
                except Exception: continue
                for m in re.finditer(re.escape(b'\x50\x73\x06\x0a'+struct.pack('>I',sec)),b):
                    h=m.start()
                    if h>=end:
                        st0=end; before=b[max(end,h-700):h]
                        c=[(x.start(),x.group()) for x in re.finditer(rb'\x30.\x11\x00\x00\x0a\x02(.)\x31(.)\x31',before,re.S)]
                        rows.append((st,'main',[f'{g[7]:02d}op{g[9]:x}' for _,g in c][-6:]))
                    else:
                        own=[(i,o) for i,o in T if q+o<=h<q+o+L(b,q+o)]; pid=own[-1][0] if own else 0
                        call=[x.start() for x in re.finditer(re.escape(struct.pack('>H',pid)),b) if x.start()>=q]
                        rows.append((st,f'proc {pid:x}',[('main' if c>=end else next((f'{i:x}' for i,o in T if q+o<=c<q+o+L(b,q+o)),'?'))+('/film' if b[c-3:c]==b'\x70\x04\x08' else '') for c in call][:6]))
        u=[]; [u.append(r) for r in rows if (r[1],tuple(r[2])) not in seen and not seen.add((r[1],tuple(r[2])))]
        print(k,u[:4])
