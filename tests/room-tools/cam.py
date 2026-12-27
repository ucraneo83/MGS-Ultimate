# cam.py state stage out : where the film camera is (from the room's screen matrix), and the view from there, new | original; what is nearest
import sys; av=sys.argv[1:]; SP=(__import__('os').environ['MGS_TOOLS']+'/'); name,st,OUT=av
sys.argv=['x',st]; exec(open(SP+'gaps2.py').read().split('def go(')[0]); exec(open(SP+'rooms2.py').read()); import struct; from PIL import Image
r=open(R+f'builds/windows/tests/{name}/states/quick_slot_0.ps1s','rb').read()[476:476+2097152]; w=lambda a,f='I': struct.unpack_from('<'+f,r,a&0x1FFFFF)[0]
cams=[]
for i in range(w(0x800AE21C)):
    o=w(0x800B9FF8+i*4)&0x1FFFFF; 
    M=np.array(struct.unpack_from('<9h',r,o+72+32),float).reshape(3,3)/4096; t=np.array(struct.unpack_from('<3i',r,o+72+32+20),float); W=np.array(struct.unpack_from('<3i',r,o+72+20),float)
    if abs(np.linalg.det(M))<.2: continue
    if abs(W).max()<4: W=np.linalg.solve(M,t)
    cams.append((-W,M))
print(len(cams),'objects; stage',r[0xadb34:0xadb3c]); 
for c,M in cams[:4]: print('eye',c.round(),'rows',M.round(2).tolist())
eye,M=cams[0]; look=M[2]/np.linalg.norm(M[2])
new,old=both_rooms(st); S=Image.new('RGB',(1600,460))
for j,q in enumerate((new,old)): S.paste(Image.fromarray(rv.shot(q,eye,eye+look*1000,(796,456),1 if j else -1)),(j*800,0))
S.save(R+'builds/windows/tests/'+OUT)
for nm,(P,U,L,ix,pics) in (('new',new),('old',old)):
    for dx,dy in ((0,0),(0,-.25),(0,-.45),(-.5,-.3),(.5,-.3)):
        M1=M/np.linalg.norm(M,axis=1)[:,None]; d=look+M1[0]*dx-M1[1]*dy*1.0*np.sign(1); d/=np.linalg.norm(d); k,h=rv.hd_rooms.ray(P,eye,d,20000); print(nm,(dx,dy),'first surface',round(k),P[h].round().astype(int).tolist() if h>=0 else '')
