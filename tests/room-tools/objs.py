import sys,struct,json,glob,pickle; from pathlib import Path; import numpy as np
sys.path.insert(0,__import__('os').path.expanduser('~/mgs/mgsone-recomp/scripts')); from mgs_assets import kmd
R='/mnt/d/ClaudeCode/MGS-Ultimate/'; C=Path(R+'assets-local/derived/mgs1-cache'); data=(C/'assets.mgsc').read_bytes(); man=json.loads((C/'manifest.json').read_text())
sec={struct.unpack_from('<4sI',data,16+i*16)[0].decode():struct.unpack_from('<4sI',data,16+i*16)[1] for i in range(9)}
byst={}
for o in man['occurrences']:
    if man['assets'][o['asset']]['type']=='k': byst.setdefault(o['stage'],{})[o['asset']]=o['id']
def src(a):
    r=struct.unpack_from('<8I',data,sec['ASST']+a*64+32); return data[sec['SRCE']+r[4]:][:r[5]]
key={}
for a,v in enumerate(man['assets']):
    if v['type']=='k':
        s=src(a); key.setdefault((struct.unpack_from('<I',s)[0],bytes(s[8:32])),[]).append(a)
out={}
for f in sorted(glob.glob(R+'builds/windows/tests/rs_*/states/*.ps1s')):
    st=f.split('/')[-3][3:]; ram=Path(f).read_bytes()[476:476+0x200000]; w=lambda a,t='I':struct.unpack_from('<'+t,ram,a&0x1FFFFF)[0]
    now=ram[0xADB34:0xADB3C].split(b'\0')[0].decode(); n=w(0x800AE21C); L=[]
    for i in range(min(n,64)):
        o=w(0x800B9FF8+i*4); d=w(o+36)&0x1FFFFF; k=(w(o+46,'H'),ram[d+8:d+32]); c=[a for a in key.get(k,[]) if a in byst.get(now,{})] or key.get(k,[])
        light=sum(1 for m in range(k[0]) if w(o+72+m*92+68)) if k[0]<400 else -1; L.append((c,k[0],light,o))
    out[st]=(now,L); print(st,now,n,' '.join(f"{c}:{p}p{'/'+str(l) if l!=p else ''}:{sum(man['assets'][c[0]]['faces'] for _ in [0]) if c else 0}f" for c,p,l,_ in L))
pickle.dump(out,open(__import__('os').path.expanduser('~/mgs/objs.pkl'),'wb'))
