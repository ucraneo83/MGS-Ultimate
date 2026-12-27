# tele2.py <from> <to> x y z group
import struct,sys,os; sys.path[:0]=[__import__('os').path.expanduser('~/mgs/mgsone-recomp/scripts')]; from mgs_fixture import checkpoint_bytes
T='/mnt/d/ClaudeCode/MGS-Ultimate/builds/windows/tests/'; d=open(T+sys.argv[1]+'/states/quick_slot_0.ps1s','rb').read(); r=d[476:476+2097152]; n=bytearray(r); new=list(map(int,sys.argv[3:6])); p=struct.unpack_from('<3h',r,0xae188); print('player',p,struct.unpack_from('<3h',r,0xb7520),'group',hex(struct.unpack_from('<I',r,0xae0e0)[0]),'stage',r[0xadb34:0xadb3c]); k=0
for a in range(0,len(r)-12,2):
    v=struct.unpack_from('<3h',r,a)
    if v!=(0,0,0) and abs(v[0]-p[0])<=3 and abs(v[2]-p[2])<=3 and abs(v[1]-p[1])<1300: struct.pack_into('<3h',n,a,new[0],max(-32768,min(32767,v[1]-p[1]+new[1])),new[2]); k+=1
    elif a%4==0:
        w=struct.unpack_from('<3i',r,a)
        if w!=(0,0,0) and abs(w[0]-p[0])<=3 and abs(w[2]-p[2])<=3 and abs(w[1]-p[1])<1300: struct.pack_into('<3i',n,a,new[0],w[1]-p[1]+new[1],new[2]); k+=1

if len(sys.argv)>6:
    q={1:0,2:1,4:2}[int(sys.argv[6])]; j=0; pb=r[0xae188:0xae18e]; i=-1
    while (i:=r.find(pb,i+1))>=0:
        if i%4==0 and 0x800ba078<=struct.unpack_from('<I',r,i+8)[0]<0x800ba100: struct.pack_into('<I',n,i+8,0x800ba078+q*20); j+=1
    print('map pointers',j)
print(k,'places'); struct.pack_into('<I',n,0xae0e0,int(sys.argv[6])) if len(sys.argv)>6 else 0
o=T+sys.argv[2]+'/states'; os.makedirs(o,exist_ok=True); open(o+'/quick_slot_0.ps1s','wb').write(checkpoint_bytes(d,r,bytes(n),'native'))
