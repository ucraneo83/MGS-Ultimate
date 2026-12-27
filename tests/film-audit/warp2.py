# warp.py <stage> [addr=value...]: a test state that asks the game to load another stage (synthetic, for looking at characters)
import sys,struct,os; sys.path[:0]=[__import__('os').path.expanduser('~/mgs/mgsone-recomp/scripts')]; from mgs_fixture import checkpoint_bytes
T='/mnt/d/ClaudeCode/MGS-Ultimate/builds/windows/tests/'
d=open(T+'wreckfilm/states/quick_slot_0.ps1s','rb').read(); r=d[476:476+2097152]; n=bytearray(r)
if len(sys.argv)<2:
    i=0x116c10+12*0; i=r.rfind(b's00a\0',0,0x116c20)
    while r[i-12:i-8].isalnum(): i-=12
    L=[]
    while r[i:i+3].isalnum(): L.append(r[i:i+8].rstrip(b'\0').decode('ascii','replace')); i+=12
    print(' '.join(L)); sys.exit()
name=sys.argv[1]; n[0xadb34:0xadb3c]=name.encode().ljust(8,b'\0'); struct.pack_into('<I',n,0xadb40,0x11)
h=0
for c in name.encode(): h=((h<<5|h>>11)+c)&0xffff
print('was',hex(struct.unpack_from('<H',r,0xae138)[0]),'now',hex(h)); struct.pack_into('<H',n,0xae138,h); struct.pack_into('<H',n,0xb7fc8,h)
tag=name
for x in sys.argv[2:]:
    if x.startswith('tag='): tag=x[4:]; continue
    a,v=x.split('='); a=int(a,0); struct.pack_into('<h',n,a&0x1fffff,int(v,0))
o=T+f'wp_{tag}/states'; os.makedirs(o,exist_ok=True); open(o+'/quick_slot_0.ps1s','wb').write(checkpoint_bytes(d,r,bytes(n),'native')); print(o)
