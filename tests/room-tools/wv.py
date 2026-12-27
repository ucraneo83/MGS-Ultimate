import sys; OUT_,st_,*r_=sys.argv[1:]; at_=list(map(float,r_[:3])); s_=float(r_[3]); sys.argv=['x','o',st_+':0:0']
SP=(__import__('os').environ['MGS_TOOLS']+'/')
exec(open(SP+'gaps2.py').read().split("def ray(")[0].replace("av=sys.argv[1:]","av=sys.argv[2:]; OUT=sys.argv[1]")); exec(open(SP+'rooms2.py').read())
from PIL import Image
rm=both_rooms(st_); at_=np.array(at_); S=Image.new('RGB',(1600,1360)); W_=[]
for e in D[st_]:
    if abs(np.array(e[4])-at_).max()<7000:
        q=GZ(int(e[2])); M=np.array(e[5],float).reshape(3,3)/4096; w=q@M.T+np.array(e[4],float); W_.append(w if w.shape[1]==3 else np.concatenate([w[:,[0,1,2]],w[:,[0,2,3]]]))
W_=np.concatenate(W_); red=np.full((4,4,4),255,np.uint8); red[...,1:3]=50
for i,(eye,cut) in enumerate([(at_+[s_,s_*.3,1],0),(at_+[-s_,s_*.3,1],0),(at_+[1,s_*1.8,1],1),(at_+[s_*.7,s_*1.1,s_*.7],1)]):
    for j,(P,U,L,w,pics) in enumerate(rm):
        if cut: k=P[:,:,1].max(1)<at_[1]+2400; P,U,L,w=P[k],U[k],L[k],w[k]
        n=len(W_); R2=(np.concatenate([P,W_,W_[:,[0,2,1]]]),np.concatenate([U,np.zeros((2*n,3,2))]),np.concatenate([L,np.ones((2*n,3,3))]),np.concatenate([w,np.full(2*n,len(pics))]),pics+[red])
        S.paste(Image.fromarray(rv.shot(R2,eye,at_+[0,0 if cut else 900,0],(396,676),1 if j else -1)),((i%2)*800+j*400,i//2*680))
S.save('/mnt/d/ClaudeCode/MGS-Ultimate/builds/windows/tests/'+OUT_)
