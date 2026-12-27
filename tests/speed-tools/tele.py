# tele.py <from> <to> x y z : moves Snake inside a state (all copies of his place)
import struct,sys,os; sys.path[:0]=[__import__('os').path.expanduser('~/mgs/mgsone-recomp/scripts')]; from mgs_fixture import checkpoint_bytes
T='/mnt/d/ClaudeCode/MGS-Ultimate/builds/windows/tests/'; d=open(T+sys.argv[1]+'/states/quick_slot_0.ps1s','rb').read(); r=d[476:476+2097152]; n=bytearray(r); new=list(map(int,sys.argv[3:6]))
p=struct.unpack_from("<3h",r,0xae188); k=0
for q in {p}:
    for a in range(0,len(r)-6,2):
        v=struct.unpack_from('<3h',r,a)
        if abs(v[0]-q[0])<=3 and abs(v[2]-q[2])<=3 and abs(v[1]-q[1])<1200: struct.pack_into('<3h',n,a,new[0],v[1]-q[1]+new[1],new[2]); k+=1; print(hex(a),v,end=' ')
        elif a%4==0:
            w=struct.unpack_from('<3i',r,a) if a<len(r)-12 else (0,0,0)
            if abs(w[0]-q[0])<=3 and abs(w[2]-q[2])<=3 and abs(w[1]-q[1])<1200: struct.pack_into('<3i',n,a,new[0],w[1]-q[1]+new[1],new[2]); k+=1; print('int',hex(a),w,end=' ')
print('\nplayer',p,k); o=T+sys.argv[2]+'/states'; os.makedirs(o,exist_ok=True); open(o+'/quick_slot_0.ps1s','wb').write(checkpoint_bytes(d,r,bytes(n),'native'))
