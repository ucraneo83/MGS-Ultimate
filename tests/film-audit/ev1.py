# ev1.py <film> <from> <to>: effects of a film with their first and last frame and their parameters
import sys,glob,struct
sys.path.insert(0,'D:/ClaudeCode/MGS-Ultimate/shared/cinematic-tools'); import mgs_stream,mgs_disc
disc,num=map(int,sys.argv[1].split('.')); a,z=int(sys.argv[2]),int(sys.argv[3])
d=mgs_disc.Disc(glob.glob(f'D:/ClaudeCode/MGS-Ultimate/assets-local/mgs-psx/disc{disc}/*.bin')[0]); data=d.read('/MGS/DEMO.DAT')
for n,(at,ch) in enumerate(mgs_stream.streams(data)):
    if n!=num: continue
    L={}
    for kind,p,size in [c for c in ch if c[0]==5][1:]:
        t,=struct.unpack_from('<i',data,p); c,=struct.unpack_from('<h',data,p+20); o,=struct.unpack_from('<I',data,p+24)
        for i in range(c):
            q=p-4+o+i*52; e,k=struct.unpack_from('<ii',data,q); L.setdefault(e,[t,t,k,struct.unpack_from('<8i',data,q+20)])[1]=t
    for e,(f,l,k,b) in sorted(L.items(),key=lambda x:x[1][0]):
        if a<=f<=z and k not in (64,): print(f,l,'kind',k,b)
