# dview.py out stage:asset:n[:b] ... : a door from the front (or behind), new room and original, door in magenta-free grey
src=open((__import__('os').environ['MGS_TOOLS']+'/gaps2.py')).read().split("def ray(")[0].replace("av=sys.argv[1:]","av=sys.argv[2:]; OUT=sys.argv[1]"); exec(src)
from PIL import Image,ImageDraw
exec(open((__import__('os').environ['MGS_TOOLS']+'/rooms2.py')).read())
S=Image.new('RGB',(1600,340*((len(av)+1)//2))); G=ImageDraw.Draw(S); C={}
for i,a in enumerate(av):
    st,asset,n,*b=a.split(':'); b=bool(b)
    if st not in C: C[st]=both_rooms(st,__import__('os').path.expanduser('~/mgs/')+os.environ.get('RD','rooms'))
    e=[x for x in D[st] if x[2]==int(asset)][int(n)]; q=GZ(int(asset)); M=np.array(e[5],float).reshape(3,3)/4096; t=np.array(e[4],float); W=q@M.T+t; lo,hi=q.reshape(-1,3).min(0),q.reshape(-1,3).max(0); k=2 if hi[0]-lo[0]>=hi[2]-lo[2] else 0
    d=np.zeros(3); d[k]=1 if b else -1; mid=(lo+hi)/2; look=M@mid+t; eye=look+M@d*3000*max(1,(hi-lo).max()/2500)+[0,150,0]
    tri=np.concatenate([W[:,[0,1,2]],W[:,[0,2,3]]])
    for j,(P,U,L,w,pics) in enumerate(C[st]):
        near=(np.abs(P.mean(1)-look)<12000).all(1)
        P2=np.concatenate([P[near],tri,tri[:,::-1]]); U2=np.concatenate([U[near],np.zeros((2*len(tri),3,2))]); L2=np.concatenate([L[near],np.ones((2*len(tri),3,3))*L[near].mean()*1.2]); w2=np.concatenate([w[near],np.full(2*len(tri),len(pics))]); pc=list(pics)+[np.full((2,2,4),(200,60,60,255),np.uint8)]
        x,y=i%2*800+j*400,i//2*340; S.paste(Image.fromarray(rv.shot((P2,U2,L2,w2,pc),eye,look,(396,320),1 if j else -1)),(x,y+16))
    G.text((i%2*800+4,i//2*340+2),a+'  new | original',fill=(255,255,0))
S.save(R+'builds/windows/tests/'+OUT)
