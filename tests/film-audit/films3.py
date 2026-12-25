import sys,json,struct,glob,re
sys.path.insert(0,'shared/cinematic-tools'); import mgs_disc
films=json.load(open('assets-local/derived/streams/films.json'))
def stages(n):
    b=glob.glob(f'assets-local/mgs-psx/disc{n}/*.bin')[0]; d=mgs_disc.Disc(b); lba,size=d.files['/MGS/STAGE.DIR']
    raw=b''.join(d.sector(lba+i) for i in range((size+2047)//2048)); cnt=struct.unpack_from('<I',raw)[0]//12
    T=[(raw[4+i*12:12+i*12].rstrip(b'\0').decode(),struct.unpack_from('<I',raw,12+i*12)[0]) for i in range(cnt)]; T=sorted([x for x in T if x[0]],key=lambda x:x[1])
    return {name:raw[sec*2048:(T[k+1][1]*2048 if k+1<len(T) else len(raw))] for k,(name,sec) in enumerate(T)}
if __name__=='__main__':
    S=stages(1); D=S['s11h']; f=films['1'][75]; print('sector',hex(f),len(D))
    for w in (struct.pack('>I',f)[1:],struct.pack('>I',f)[2:],struct.pack('<I',f)[:3],struct.pack('<H',f&0xffff)):
        print(w.hex(),[ (p.start(),D[max(0,p.start()-16):p.start()+12].hex()) for p in re.finditer(re.escape(w),D)][:4])
    h=0
    for c in b'demo': h=((h<<5|h>>11)+c)&0xffff
    print('demo id',hex(h)); 
    for st in('s11h','d00a','s00a','d01a'):
        D=S[st]; print(st,[(p.start(),D[p.start()-4:p.start()+40].hex()) for p in re.finditer(re.escape(struct.pack('>H',h)),D)][:6])
