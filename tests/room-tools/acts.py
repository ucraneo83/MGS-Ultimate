# names of the actors alive in a state
import sys; r=open('/mnt/d/ClaudeCode/MGS-Ultimate/builds/windows/tests/'+sys.argv[1]+'/states/quick_slot_0.ps1s','rb').read()[476:476+0x200000]; import struct
w=lambda a:struct.unpack_from('<I',r,a&0x1FFFFF)[0]
for l in range(9):
    h=0x800af390+l*68; a=w(h+4); o=[]
    while a!=h+32 and a and len(o)<200:
        n=w(a+20)&0x1FFFFF; o.append(r[n:r.index(b'\0',n)].decode('latin1')); a=w(a+4)
    print(l,o)
