import struct,glob,os,sys
T='D:/ClaudeCode/MGS-Ultimate/builds/windows/tests/'
def load(p): return open(p,'rb').read()[476:476+2097152]
def zones(r):
    W=lambda a: struct.unpack_from('<I',r,a&0x1fffff)[0]; H=lambda a: struct.unpack_from('<h',r,a&0x1fffff)[0]; ok=lambda p: 0x80010000<=p<0x801fffc0 and p%4==0; out=[]
    for i in range(8):
        e=0x800ba078+i*20; h=W(e+8)
        if not W(e) or not ok(h) or not ok(W(h)): continue
        c=W(h); ng,nz,nr=H(c+10),H(c+12),H(c+14); gp,zp,rp=W(c+16),W(c+20),W(c+24)
        if not(0<nz<=300 and ok(zp)): out.append((i,W(e+4),0,[])); continue
        out.append((i,W(e+4),nz,[struct.unpack_from('<6h12B',r,(zp&0x1fffff)+k*24) for k in range(nz)]))
    return out
if __name__=='__main__':
    tot=0
    for p in sorted(glob.glob(T+'rs_*/states/quick_slot_0.ps1s')):
        n=p.replace('\\','/').split('rs_')[1].split('/')[0]; r=load(p); z=zones(r); tot+=sum(c for _,_,c,_ in z); print(n,[(a,hex(b),c) for a,b,c,_ in z],'zone now',hex(struct.unpack_from('<I',r,0xae0e0)[0]))
        if n=='s00a': print('   ',[q[:5] for q in z[0][3][:8]])
    print(tot)
