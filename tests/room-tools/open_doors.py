# od.py : states with all doors told to open (state 2, counter 1) and Snake beside one of them: name stage asset n side distance along
import json,struct,sys,os; sys.path[:0]=[__import__('os').path.expanduser('~/mgs/mgsone-recomp/scripts'),'/mnt/d/ClaudeCode/MGS-Ultimate/shared/asset-converter']; from mgs_fixture import checkpoint_bytes; import numpy as np
T='/mnt/d/ClaudeCode/MGS-Ultimate/builds/windows/tests/'
LIST='''og_07a_f s07a 7878 4 1 1300 0
og_07a_b s07a 7878 4 -1 1300 0
og_08b s08b 9045 0 -1 1100 0
og_11c_f s11c 1194 0 1 1400 0
og_11c_b s11c 1194 0 -1 1400 0'''
J=json.load(open(__import__('os').path.expanduser('~/mgs/t/doors.json')))
for l in LIST.split('\n'):
    name,st,asset,n,side,dist,al=l.split(); d=open(T+f'hd_gs_{st}/states/quick_slot_0.ps1s','rb').read(); r=d[476:476+2097152]; m=bytearray(r); w=lambda a,f='I': struct.unpack_from('<'+f,r,a&0x1FFFFF)[0]
    acts=[]; good=lambda p: p>>21==0x400 and p&3==0
    for lv in range(9):
        head=0x800AF390+lv*68; a=w(head+4); g=0
        while a!=head+32 and good(a) and g<1024:
            nm=w(a+20)&0x1FFFFF
            if r[nm:nm+7]==b'door.c\0' and good(w(a+156)):
                o=w(a+156)&0x1FFFFF; acts.append((a&0x1FFFFF,struct.unpack_from('<3i',r,o+20),np.array(struct.unpack_from('<9h',r,o),float).reshape(3,3)/4096))
            a=w(a+4); g+=1
    e=[x for x in J[st] if x[2]==int(asset)][int(n)]; at=tuple(int(v) for v in e[4]); hit=[x for x in acts if x[1]==at]
    for a,_,_ in acts: m[a+226]=2; struct.pack_into('<h',m,a+242,1)
    a,_,M=hit[0]; where=w(a+224,'h')&7; way=M@np.array([0,0,1.])*int(side); wide=M@np.array([1.,0,0])
    import importlib
    new=[int(at[0]+way[0]*int(dist)+wide[0]*600),at[1]+100,int(at[2]+way[2]*int(dist)+wide[2]*600)]; p=struct.unpack_from('<3h',r,0xae188); k=0
    for q in range(0,len(r)-12,2):
        v=struct.unpack_from('<3h',r,q)
        if v!=(0,0,0) and abs(v[0]-p[0])<=3 and abs(v[2]-p[2])<=3 and abs(v[1]-p[1])<1300: struct.pack_into('<3h',m,q,new[0],max(-32768,min(32767,v[1]-p[1]+new[1])),new[2]); k+=1
        elif q%4==0:
            v=struct.unpack_from('<3i',r,q)
            if v!=(0,0,0) and abs(v[0]-p[0])<=3 and abs(v[2]-p[2])<=3 and abs(v[1]-p[1])<1300: struct.pack_into('<3i',m,q,new[0],v[1]-p[1]+new[1],new[2]); k+=1
    zone=next((z for z in (1,2,4) if where&z),1); pb=r[0xae188:0xae18e]; i=-1; j=0
    while (i:=r.find(pb,i+1))>=0:
        if i%4==0 and 0x800ba078<=struct.unpack_from('<I',r,i+8)[0]<0x800ba100: struct.pack_into('<I',m,i+8,0x800ba078+{1:0,2:1,4:2}[zone]*20); j+=1
    struct.pack_into('<I',m,0xae0e0,zone); o=T+name+'/states'; os.makedirs(o,exist_ok=True); open(o+'/quick_slot_0.ps1s','wb').write(checkpoint_bytes(d,r,bytes(m),'native'))
    print(name,st,len(acts),'doors; door at',at,'where',hex(w(a+224,'h')),'zone',zone,'was',w(0xae0e0),'Snake',p,'->',new,k,'places',j,'pointers')
