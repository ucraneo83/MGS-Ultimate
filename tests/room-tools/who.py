# who.py state stage : connected new pieces between the film camera and what the original shows there
import sys; name,st=sys.argv[1:3]; SP=(__import__('os').environ['MGS_TOOLS']+'/')
sys.argv=['x',st]; exec(open(SP+'gaps2.py').read().split('def go(')[0]); exec(open(SP+'rooms2.py').read()); import struct; H=rv.hd_rooms
r=open(R+f'builds/windows/tests/{name}/states/quick_slot_0.ps1s','rb').read()[476:476+2097152]; w=lambda a,f='I': struct.unpack_from('<'+f,r,a&0x1FFFFF)[0]
c=[]
for i in range(w(0x800AE21C)):
    o=w(0x800B9FF8+i*4)&0x1FFFFF; t=struct.unpack_from('<3i',r,o+72+20); M=np.array(struct.unpack_from('<9h',r,o+72+32),float).reshape(3,3)/4096
    if not any(abs(v)>3 for v in t) and abs(np.linalg.det(M))>.2: t=tuple(np.linalg.solve(M,np.array(struct.unpack_from('<3i',r,o+124),float)))
    if any(abs(v)>3 for v in t) and abs(np.linalg.det(M))>.2: c.append((t,M))
print('stage',r[0xadb34:0xadb3c],len(c),'cameras',sorted({x[0] for x in c})[:4])
if not c: raise SystemExit
M=c[0][1]; eye=-np.array(c[0][0],float); f=300.
new,old=both_rooms(st); P,O=new[0],old[0]; g=H.together(P); hit={}
Mi=np.linalg.inv(M)
for y in range(-76,77,12):
    for x in range(-150,151,15):
        d=Mi@np.array([x,y,struct.unpack_from('<h',r,0)[0]*0+320.]); d/=np.linalg.norm(d); a,i=H.ray(P,eye,d,15000); b,j=H.ray(O,eye,d,15000)
        if i>=0 and a<b*.7-60: hit.setdefault(int(g[i]),[]).append(round(a))
print(st,'eye',eye)
for k,v in sorted(hit.items(),key=lambda z:-len(z[1]))[:8]:
    q=P[g==k].reshape(-1,3); print('  piece',len(P[g==k]),'triangles',q.min(0).round().astype(int).tolist(),q.max(0).round().astype(int).tolist(),'in',len(v),'of 273 rays, nearest',min(v))
