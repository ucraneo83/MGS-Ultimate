# filmcuts.py <film> [from] [to]: the camera's cuts of a film, straight from the disc's film data (film frames)
import sys,glob,struct,math
sys.path.insert(0,'D:/ClaudeCode/MGS-Ultimate/shared/cinematic-tools'); import mgs_stream,mgs_disc
disc,num=map(int,sys.argv[1].split('.')); a,z=(int(x) for x in (sys.argv[2:4] or (0,99999)))
d=mgs_disc.Disc(glob.glob(f'D:/ClaudeCode/MGS-Ultimate/assets-local/mgs-psx/disc{disc}/*.bin')[0]); data=d.read('/MGS/DEMO.DAT')
for n,(at,ch) in enumerate(mgs_stream.streams(data)):
    if n!=num: continue
    last=None
    for kind,p,size in [c for c in ch if c[0]==5][1:]:
        t,=struct.unpack_from('<i',data,p); v=struct.unpack_from('<8h',data,p+4)
        if last and (math.dist(v[:3],last[1][:3])>250 or math.dist(v[3:6],last[1][3:6])>900) and a<=t<=z: print(t,'camera',v[:3],'looks at',v[3:6],'lens',v[7])
        last=(t,v)
