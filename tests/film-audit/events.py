# in how many film frames is each effect listed? one listed in 1-3 frames only is lost when the film skips them
import sys,glob,struct,collections,json
sys.path.insert(0,'shared/cinematic-tools'); import mgs_stream,mgs_disc
NAMES={1:'explosion',3:'fade in',4:'fade out',5:'text',9:'blood',10:'bullet',13:'breath',16:'message',17:'ninja eye',23:'camouflage',24:'env map',25:'plasma',31:'stop',34:'blur',36:'mono',27:'sepia',42:'sword',56:'inverse light',65:'ghost',30:'gas mask',21:'thermal'}
T=collections.defaultdict(collections.Counter); bad=[]
for disc in (1,2):
    b=glob.glob(f'assets-local/mgs-psx/disc{disc}/*.bin')[0]; d=mgs_disc.Disc(b); data=d.read('/MGS/DEMO.DAT')
    for n,(at,ch) in enumerate(mgs_stream.streams(data)):
        life={}; k=0
        for kind,p,size in ch:
            if kind!=5: continue
            k+=1
            if k==1: continue
            t,=struct.unpack_from('<i',data,p); c,=struct.unpack_from('<h',data,p+20); o,=struct.unpack_from('<I',data,p+24)
            for i in range(c):
                e,kd=struct.unpack_from('<ii',data,p-4+o+i*52); L=life.setdefault(e,[kd,t,t,0,data[p-4+o+i*52+20:p-4+o+i*52+52]]); L[2]=t; L[3]+=1
        for e,(kd,a,z,c,buf) in life.items():
            T[kd][min(c,9)]+=1
            if kd==23 or (disc==1 and n==22 and c<4): bad.append((f'{disc}.{n}',NAMES.get(kd,kd),a,c,buf[:12].hex()))
for kd in sorted(T): print(NAMES.get(kd,kd),dict(sorted(T[kd].items())))
for x in bad:
    if x[1]=="camouflage": print(x)
