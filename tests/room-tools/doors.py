# doors.py [stage...]: the doors alive in the saved state of each stage: name, asset, place, turn, box
import sys,struct,json; av=sys.argv[1:]; sys.argv=['x']; exec(open((__import__('os').environ['MGS_TOOLS']+'/zm.py')).read().split("if __name__")[0])
import os; out={}
for f in sorted(glob.glob(R+'builds/windows/tests/rs_*/states/quick_slot_0.ps1s')):
    st=f.split('/rs_')[1].split('/')[0]
    if av and st not in av: continue
    ram=open(f,'rb').read()[476:476+0x200000]; w=lambda a:struct.unpack_from('<I',ram,a&0x1FFFFF)[0]
    assets={o['asset'] for o in man['occurrences'] if o['stage']==st and man['assets'][o['asset']]['type']=='k'}; heads={}
    for a in assets:
        try: ms,h=parsed(a); heads.setdefault(h[8:32],(a,ms))
        except Exception: pass
    for l in range(9):
        h=0x800af390+l*68; a=w(h+4); g=0
        while a!=h+32 and a>>21==0x400 and g<400:
            g+=1; x=w(a+20)&0x1FFFFF; nm=ram[x:ram.index(b'\0',x)]
            if nm==b'door.c':
                for o4 in range(32,0x200,4):   # pointers to objects whose model is one of the stage's
                    o=w(a+o4)
                    if o>>21==0x400 and o&3==0:
                        d=w(o+36) if (o&0x1FFFFF)<0x1FFF00 else 0
                        if d>>21==0x400 and ram[(d&0x1FFFFF)+8:(d&0x1FFFFF)+32] in heads:
                            k,ms=heads[ram[(d&0x1FFFFF)+8:(d&0x1FFFFF)+32]]; m=struct.unpack_from('<9h',ram,o&0x1FFFFF); t=struct.unpack_from('<3i',ram,(o&0x1FFFFF)+20)
                            out.setdefault(st,[]).append((hex(a),o4,k,sum(p['faces'] for p in ms),t,m))
            a=w(a+4)
for s,l in out.items():
    print(s,len(l))
    for e in l[:6]: print('   ',*e)
json.dump(out,open(__import__('os').path.expanduser('~/mgs/t/doors.json'),'w'))
